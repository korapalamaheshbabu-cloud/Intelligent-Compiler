import os
import sys

# Ensure project path is accessible
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from database.db import init_db, save_analysis_record, get_dashboard_stats, get_analysis_by_id
from modules.module1_input.presets import PRESETS
from modules.module1_input.handler import parse_code_metadata, detect_language_from_filename
from modules.module2_syntax.lexer import tokenize_code
from modules.module2_syntax.bracket_validator import validate_brackets
from modules.module2_syntax.parser_c_cpp import analyze_c_cpp_syntax, check_missing_semicolons
from modules.module2_syntax.parser_python import analyze_python_syntax
from modules.module2_syntax.symbol_table import get_symbol_table
from modules.module3_memory.memory_analyzer import analyze_memory_usage
from modules.module4_optimizer.optimizer import optimize_source_code
from modules.module5_performance.safe_runner import run_sandboxed_program
from modules.module5_performance.benchmark import benchmark_code_comparison
from modules.module5_performance.reporter import generate_pdf_report

def run_tests():
    print("==================================================")
    print("RUNNING COMPREHENSIVE COMPILER TEST SUITE")
    print("==================================================")
    
    # 1. Test Database
    print("\n[TEST 1] Initializing SQLite Database...")
    init_db()
    stats = get_dashboard_stats()
    print(f" Database connected. Total analyzed in DB: {stats['total_analyzed']}")
    
    # 2. Test Presets & Handler
    print("\n[TEST 2] Testing Module 1 (Input & Presets)...")
    c_sample = PRESETS['c']['memory_leak_and_dead_code']['code']
    meta = parse_code_metadata(c_sample, 'c', 'sample.c')
    assert meta['line_count'] > 10, "Failed to count lines"
    assert meta['size_bytes'] > 100, "Failed to compute size"
    print(f" Module 1 OK. Parsed sample: {meta['line_count']} lines, {meta['size_bytes']} bytes.")

    # 3. Test Module 2 (Lexical & Syntax)
    print("\n[TEST 3] Testing Module 2 (Lexical, Bracket & Syntax)...")
    tokens, summary = tokenize_code(c_sample, 'c')
    assert summary['total_tokens'] > 20, "Tokenizer produced too few tokens"
    assert summary['keywords'] > 0, "No keywords found"
    print(f" Lexer OK. Total tokens: {summary['total_tokens']}, Keywords: {summary['keywords']}, Identifiers: {summary['identifiers']}")
    
    # Test Bracket Validator with valid code
    bracket_ok = validate_brackets(c_sample, 'c')
    assert bracket_ok['is_valid'] == True, "Valid code flagged with bracket error"
    print(" Bracket validator OK on balanced code.")
    
    # Test Bracket Validator with intentional mismatch
    bad_bracket_code = "int main() { return 0; )"
    bracket_bad = validate_brackets(bad_bracket_code, 'c')
    assert bracket_bad['is_valid'] == False, "Failed to catch bracket mismatch"
    print(f" Bracket validator caught deliberate error: '{bracket_bad['errors'][0]['message']}'")
    
    # Test Missing Semicolon
    missing_semi_code = "int main() {\n    int a = 10\n    return 0;\n}"
    semi_errs = check_missing_semicolons(missing_semi_code)
    assert len(semi_errs) > 0, "Failed to catch missing semicolon"
    print(f" Semicolon detector caught: '{semi_errs[0]['message']}' at line {semi_errs[0]['line']}")
    
    # Test Symbol Table
    symbols = get_symbol_table(c_sample, 'c')
    assert len(symbols) > 0, "Failed to extract symbols"
    print(f" Symbol table extracted {len(symbols)} symbols. Example: {[s['name'] for s in symbols]}")

    # 4. Test Module 3 (Memory Analysis)
    print("\n[TEST 4] Testing Module 3 (Memory Profiler)...")
    mem_res = analyze_memory_usage(c_sample, 'c')
    assert mem_res['total_allocated_bytes'] > 0, "No memory allocated"
    assert len(mem_res['unused_variables']) > 0, "Failed to detect unused buffer/variables"
    print(f" Memory analyzer OK. Allocated: {mem_res['total_allocated_bytes']} B, Wasted: {mem_res['wasted_bytes']} B ({mem_res['waste_percentage']}%)")
    print(f" Detected Unused Variables: {[u['name'] for u in mem_res['unused_variables']]}")

    # 5. Test Module 4 (Intelligent Code Optimization)
    print("\n[TEST 5] Testing Module 4 (Code Optimization Engine)...")
    opt_res = optimize_source_code(c_sample, 'c')
    assert opt_res['optimizations_count'] > 0, "Zero optimizations applied to sample!"
    assert len(opt_res['diff']) > 0, "Diff generator produced empty diff"
    print(f" Optimization Engine OK. Applied {opt_res['optimizations_count']} optimizations:")
    for opt in opt_res['optimizations']:
        print(f"   * [{opt['type']}] {opt['title']} - {opt['explanation']}")
    print(f" LOC reduced from {opt_res['stats']['loc_before']} to {opt_res['stats']['loc_after']}")

    # 6. Test Module 5 (Safe Execution & Sandbox Runner)
    print("\n[TEST 6] Testing Module 5 (Safe Runner & GCC Sandbox)...")
    # Test simple C program execution
    simple_c = '#include <stdio.h>\nint main() { printf("GCC Sandbox Test Passed!\\n"); return 0; }'
    run_res = run_sandboxed_program(simple_c, 'c', timeout_seconds=3.0)
    print(f" Sandbox Run Success: {run_res['success']}")
    print(f" Execution Time: {run_res['execution_time_ms']} ms, Peak Memory: {run_res['peak_memory_kb']} KB")
    print(f" STDOUT: {run_res['stdout'].strip()}")
    assert run_res['success'] == True, f"C execution failed: {run_res.get('stderr')}"
    
    # Test Python execution
    simple_py = 'print("Python Sandbox Test Passed!")'
    py_run_res = run_sandboxed_program(simple_py, 'python', timeout_seconds=3.0)
    print(f" Python Sandbox Success: {py_run_res['success']}, STDOUT: {py_run_res['stdout'].strip()}")
    assert py_run_res['success'] == True, f"Python execution failed: {py_run_res.get('stderr')}"
    
    # Test Timeout Protection on Infinite Loop
    print(" Testing infinite loop timeout safety watchdog...")
    infinite_loop = 'int main() { while(1); return 0; }'
    loop_res = run_sandboxed_program(infinite_loop, 'c', timeout_seconds=1.5)
    assert loop_res['success'] == False, "Watchdog failed to stop infinite loop"
    print(f" Watchdog successfully terminated process: '{loop_res['error']}'")

    # 7. Test Benchmarking
    print("\n[TEST 7] Testing Module 5 Benchmarking...")
    bench = benchmark_code_comparison(c_sample, opt_res['optimized_code'], 'c', runs=2)
    print(f" Benchmark OK. Orig Time: {bench['original']['avg_time_ms']} ms, Opt Time: {bench['optimized']['avg_time_ms']} ms")
    print(f" Speedup factor: {bench['improvements']['speedup_factor']}x, Time Reduction: {bench['improvements']['time_reduction_pct']}%")

    # 8. Test PDF Report Generation
    print("\n[TEST 8] Testing ReportLab PDF Generation...")
    pdf_payload = {
        "language": "c",
        "loc_before": opt_res['stats']['loc_before'],
        "loc_after": opt_res['stats']['loc_after'],
        "char_reduction_pct": opt_res['stats']['char_reduction_pct'],
        "syntax_errors_count": 0,
        "optimizations_count": opt_res['optimizations_count'],
        "exec_time_orig": bench['original']['avg_time_ms'],
        "exec_time_opt": bench['optimized']['avg_time_ms'],
        "time_reduction_pct": bench['improvements']['time_reduction_pct'],
        "speedup_factor": bench['improvements']['speedup_factor'],
        "memory_saved_bytes": mem_res['wasted_bytes'],
        "optimizations": opt_res['optimizations']
    }
    pdf_buf = generate_pdf_report(pdf_payload)
    pdf_bytes = pdf_buf.getvalue()
    assert len(pdf_bytes) > 1000, "PDF buffer is empty or corrupted"
    print(f" PDF Report Generated Successfully! Buffer size: {len(pdf_bytes)} bytes.")

    # 9. Test Saving to Database
    print("\n[TEST 9] Testing Database Persistence...")
    rec_id = save_analysis_record(pdf_payload)
    saved_rec = get_analysis_by_id(rec_id)
    assert saved_rec is not None, "Failed to retrieve saved record"
    print(f" Analysis record #{rec_id} saved and retrieved from SQLite successfully.")

    print("\n==================================================")
    print("ALL TESTS PASSED WITH 100% SUCCESS!")
    print("==================================================")

if __name__ == '__main__':
    run_tests()
