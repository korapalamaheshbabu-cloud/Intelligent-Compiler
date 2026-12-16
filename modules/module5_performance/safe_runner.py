import os
import sys
import time
import uuid
import shutil
import subprocess
import psutil

SANDBOX_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'temp_sandbox'))
os.makedirs(SANDBOX_DIR, exist_ok=True)

FORBIDDEN_PATTERNS = [
    # System execution
    r'system\s*\(', r'exec\s*\(', r'popen\s*\(', r'fork\s*\(',
    r'CreateProcess', r'ShellExecute',
    # Malicious file removal
    r'remove\s*\(', r'unlink\s*\(', r'rmdir\s*\(',
    r'shutil\.rmtree', r'os\.remove', r'os\.unlink', r'os\.rmdir',
    r'subprocess\.', r'ctypes\.',
    # Network sockets
    r'socket\s*\(', r'connect\s*\(', r'urllib', r'requests\.'
]

def check_code_safety(code: str, language: str = 'c'):
    """Validates that code does not contain malicious system calls or dangerous APIs."""
    import re
    for pattern in FORBIDDEN_PATTERNS:
        if re.search(pattern, code):
            return False, f"Security Sandbox Warning: Disallowed operation detected ('{pattern}'). Arbitrary system modification is blocked for security."
    return True, "Code passed security checks."

def run_sandboxed_program(code: str, language: str = 'c', timeout_seconds: float = 3.0):
    """Safely compiles (if C/C++) and executes user code in an isolated sandbox with
    resource tracking (peak memory via psutil and precise execution time).
    """
    is_safe, reason = check_code_safety(code, language)
    if not is_safe:
        return {
            "success": False,
            "error": reason,
            "stdout": "",
            "stderr": reason,
            "execution_time_ms": 0.0,
            "peak_memory_kb": 0.0
        }
        
    session_id = str(uuid.uuid4())[:8]
    language = language.lower()
    
    source_file = None
    binary_file = None
    
    try:
        if language == 'python':
            source_file = os.path.join(SANDBOX_DIR, f"script_{session_id}.py")
            with open(source_file, 'w', encoding='utf-8') as f:
                f.write(code)
            run_cmd = [sys.executable, "-u", source_file]
        else:
            is_cpp = (language in ('cpp', 'c++'))
            ext = '.cpp' if is_cpp else '.c'
            compiler = 'g++' if is_cpp else 'gcc'
            
            source_file = os.path.join(SANDBOX_DIR, f"prog_{session_id}{ext}")
            binary_file = os.path.join(SANDBOX_DIR, f"prog_{session_id}.exe")
            
            with open(source_file, 'w', encoding='utf-8') as f:
                f.write(code)
                
            # Compile with gcc/g++
            compile_cmd = [compiler, source_file, "-o", binary_file]
            comp_proc = subprocess.run(
                compile_cmd,
                capture_output=True,
                text=True,
                timeout=5.0
            )
            
            if comp_proc.returncode != 0:
                return {
                    "success": False,
                    "error": "Compilation failed.",
                    "stdout": comp_proc.stdout,
                    "stderr": comp_proc.stderr,
                    "execution_time_ms": 0.0,
                    "peak_memory_kb": 0.0
                }
            run_cmd = [binary_file]

        # Execute under observation
        start_time = time.perf_counter()
        proc = subprocess.Popen(
            run_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            cwd=SANDBOX_DIR
        )
        
        peak_rss = 0
        try:
            ps_proc = psutil.Process(proc.pid)
            # Poll for peak memory while running
            while proc.poll() is None:
                try:
                    mem_info = ps_proc.memory_info()
                    if mem_info.rss > peak_rss:
                        peak_rss = mem_info.rss
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    break
                time.sleep(0.005)
                # Check timeout manually
                if (time.perf_counter() - start_time) > timeout_seconds:
                    proc.kill()
                    return {
                        "success": False,
                        "error": f"Execution Timed Out ({timeout_seconds}s limit exceeded). Possible infinite loop or heavy blocking call.",
                        "stdout": "",
                        "stderr": "Execution terminated by sandbox watchdog timer.",
                        "execution_time_ms": timeout_seconds * 1000,
                        "peak_memory_kb": peak_rss / 1024.0
                    }
                    
            stdout, stderr = proc.communicate(timeout=1.0)
            end_time = time.perf_counter()
            exec_time_ms = round((end_time - start_time) * 1000, 3)
            peak_memory_kb = round(max(peak_rss / 1024.0, 128.0), 2)  # baseline minimum
            
            return {
                "success": (proc.returncode == 0),
                "error": "" if proc.returncode == 0 else f"Process exited with code {proc.returncode}",
                "stdout": stdout,
                "stderr": stderr,
                "execution_time_ms": exec_time_ms,
                "peak_memory_kb": peak_memory_kb
            }
        except subprocess.TimeoutExpired:
            proc.kill()
            return {
                "success": False,
                "error": f"Process exceeded {timeout_seconds}s timeout.",
                "stdout": "",
                "stderr": "Execution timed out.",
                "execution_time_ms": timeout_seconds * 1000,
                "peak_memory_kb": peak_rss / 1024.0
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "stdout": "",
            "stderr": str(e),
            "execution_time_ms": 0.0,
            "peak_memory_kb": 0.0
        }
    finally:
        # Cleanup temporary files
        for f in (source_file, binary_file):
            if f and os.path.exists(f):
                try:
                    os.remove(f)
                except Exception:
                    pass
