import re
import subprocess
import shutil

def check_missing_semicolons(code: str):
    """Rule-based detection of missing semicolons in C/C++ statements."""
    lines = code.splitlines()
    errors = []
    
    # Strip comments and strings for analysis
    in_block_comment = False
    
    for idx, raw_line in enumerate(lines):
        line_num = idx + 1
        line = raw_line.strip()
        
        if not line:
            continue
            
        # Handle block comments
        if '/*' in line and '*/' not in line:
            in_block_comment = True
            continue
        if in_block_comment:
            if '*/' in line:
                in_block_comment = False
            continue
            
        # Strip line comment
        if '//' in line:
            line = line[:line.find('//')].strip()
            if not line:
                continue
                
        # Skip preprocessor directives
        if line.startswith('#'):
            continue
            
        # Skip control statements that naturally do not end with a semicolon on this line
        if re.match(r'^(if|else|for|while|switch|case|default|struct|class|union|namespace|enum)\b', line):
            # Check if it's a single line do-while or loop with semicolon
            if line.startswith('case') or line.startswith('default'):
                if not line.endswith(':'):
                    errors.append({
                        "line": line_num,
                        "type": "SYNTAX_ERROR",
                        "message": "Missing colon ':' after case or default label.",
                        "snippet": raw_line.strip(),
                        "fix": f"{raw_line.strip()}:"
                    })
            continue
            
        # Skip braces
        if line in ('{', '}', '};') or line.endswith('{') or line.endswith('}'):
            continue
            
        # Skip function signatures e.g. int main(), void compute(int a)
        if re.search(r'\b[A-Za-z_][A-Za-z0-9_]*\s+[A-Za-z_][A-Za-z0-9_]*\s*\([^;]*\)\s*$', line):
            continue
            
        # Check standard statements: assignments, declarations, function calls, return
        needs_semicolon_patterns = [
            r'^(int|float|double|char|long|short|unsigned|signed|bool|auto|void|string|std::\w+)\s+[A-Za-z_]',
            r'^[A-Za-z_][A-Za-z0-9_]*\s*(=|\+=|-=|\*=|/=|%=|\+\+|--)',
            r'^(return|goto|break|continue)\b',
            r'^(printf|scanf|std::cout|std::cin|puts|memset|memcpy|free|malloc)\s*\(?',
            r'^[A-Za-z_][A-Za-z0-9_]*\s*\([^;{}]*\)\s*$' # standard standalone function call
        ]
        
        matches_statement = any(re.search(p, line) for p in needs_semicolon_patterns)
        
        if matches_statement and not line.endswith(';'):
            # Look ahead to see if the next line is an operator or continuing expression
            if idx + 1 < len(lines):
                next_line = lines[idx + 1].strip()
                if next_line.startswith(('+', '-', '*', '/', '?', ':', '&&', '||', '<<', '>>', '.')):
                    continue
                    
            errors.append({
                "line": line_num,
                "type": "MISSING_SEMICOLON",
                "message": f"Missing terminating semicolon ';' at the end of statement.",
                "snippet": raw_line.strip(),
                "fix": f"{raw_line.strip()};"
            })
            
    return errors

def run_gcc_syntax_check(code: str, language: str = 'c'):
    """Runs gcc or g++ with -fsyntax-only to get actual compiler diagnostic errors."""
    compiler = 'g++' if language.lower() in ('cpp', 'c++') else 'gcc'
    if not shutil.which(compiler):
        return []
        
    try:
        cmd = [compiler, '-fsyntax-only', f'-x{language.lower()}', '-']
        proc = subprocess.run(
            cmd,
            input=code,
            text=True,
            capture_output=True,
            timeout=3
        )
        
        compiler_errors = []
        stderr = proc.stderr
        
        # Parse gcc error lines: <stdin>:line:col: error: message
        pattern = re.compile(r'<stdin>:(\d+):(\d+):\s*(error|warning|note):\s*(.+)')
        for line in stderr.splitlines():
            match = pattern.search(line)
            if match:
                lineno = int(match.group(1))
                col = int(match.group(2))
                severity = match.group(3).upper()
                msg = match.group(4).strip()
                
                # Fetch snippet from code
                lines = code.splitlines()
                snippet = lines[lineno - 1] if 0 <= lineno - 1 < len(lines) else ""
                
                compiler_errors.append({
                    "line": lineno,
                    "col": col,
                    "type": f"COMPILER_{severity}",
                    "severity": severity,
                    "message": msg,
                    "snippet": snippet.strip(),
                    "source": "GCC_COMPILER"
                })
        return compiler_errors
    except Exception:
        return []

def analyze_c_cpp_syntax(code: str, language: str = 'c'):
    """Performs comprehensive C/C++ syntax analysis combining bracket validation,
    semicolon checks, lexical checks, and compiler diagnostics."""
    from .bracket_validator import validate_brackets
    
    bracket_res = validate_brackets(code, language)
    semicolon_errors = check_missing_semicolons(code)
    compiler_errors = run_gcc_syntax_check(code, language)
    
    all_errors = []
    
    # Add bracket errors
    for be in bracket_res["errors"]:
        all_errors.append({
            "line": be["line"],
            "col": be["col"],
            "type": "BRACKET_MISMATCH",
            "severity": "ERROR",
            "message": be["message"],
            "snippet": be.get("snippet", ""),
            "fix": f"Check bracket pair matching at line {be['line']}"
        })
        
    # Add semicolon errors
    for se in semicolon_errors:
        all_errors.append({
            "line": se["line"],
            "col": len(se["snippet"]),
            "type": "MISSING_SEMICOLON",
            "severity": "ERROR",
            "message": se["message"],
            "snippet": se["snippet"],
            "fix": se["fix"]
        })
        
    # Deduplicate compiler errors that may match semicolon or bracket errors
    for ce in compiler_errors:
        # Check if already caught by semicolon or bracket
        already_caught = any(
            e["line"] == ce["line"] and (
                ('semicolon' in ce["message"].lower() and e["type"] == 'MISSING_SEMICOLON') or
                ('bracket' in ce["message"].lower() or 'brace' in ce["message"].lower() and e["type"] == 'BRACKET_MISMATCH')
            )
            for e in all_errors
        )
        if not already_caught:
            all_errors.append({
                "line": ce["line"],
                "col": ce["col"],
                "type": ce["type"],
                "severity": ce.get("severity", "ERROR"),
                "message": ce["message"],
                "snippet": ce.get("snippet", ""),
                "fix": "Review compiler diagnostic"
            })
            
    # Sort by line number
    all_errors.sort(key=lambda x: (x.get("line", 0), x.get("col", 0)))
    
    return {
        "is_valid": len(all_errors) == 0,
        "error_count": len(all_errors),
        "errors": all_errors,
        "bracket_analysis": bracket_res
    }
