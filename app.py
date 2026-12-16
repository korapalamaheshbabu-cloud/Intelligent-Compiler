import os
import sys
from flask import Flask, render_template, request, jsonify, send_file
import io

# Ensure parent directory is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from database.db import init_db, save_analysis_record, get_dashboard_stats, get_analysis_by_id, clear_all_history
from modules.module1_input.handler import get_preset_samples, parse_code_metadata, detect_language_from_filename
from modules.module2_syntax.lexer import tokenize_code
from modules.module2_syntax.parser_c_cpp import analyze_c_cpp_syntax
from modules.module2_syntax.parser_python import analyze_python_syntax
from modules.module2_syntax.symbol_table import get_symbol_table
from modules.module3_memory.memory_analyzer import analyze_memory_usage
from modules.module4_optimizer.optimizer import optimize_source_code
from modules.module5_performance.safe_runner import run_sandboxed_program
from modules.module5_performance.benchmark import benchmark_code_comparison
from modules.module5_performance.reporter import generate_pdf_report

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB upload limit

# Public deployment safety: arbitrary user code execution is disabled by default.
# Enable only after moving execution into a properly isolated container/service.
ENABLE_CODE_EXECUTION = os.environ.get('ENABLE_CODE_EXECUTION', 'false').lower() == 'true'

# Initialize database
init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/presets', methods=['GET'])
def api_presets():
    return jsonify({
        "status": "success",
        "presets": get_preset_samples()
    })

@app.route('/api/upload', methods=['POST'])
def api_upload():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file uploaded"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "Empty filename"}), 400
        
    try:
        content = file.read().decode('utf-8')
        detected_lang = detect_language_from_filename(file.filename)
        metadata = parse_code_metadata(content, detected_lang, file.filename)
        return jsonify({
            "status": "success",
            "filename": file.filename,
            "language": detected_lang,
            "code": content,
            "metadata": metadata
        })
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to read file: {str(e)}"}), 500

@app.route('/api/syntax', methods=['POST'])
def api_syntax():
    data = request.get_json() or {}
    code = data.get('code', '')
    language = data.get('language', 'c').lower()
    
    if not code.strip():
        return jsonify({"status": "error", "message": "Source code is empty"}), 400
        
    tokens, token_summary = tokenize_code(code, language)
    
    if language == 'python':
        syntax_res = analyze_python_syntax(code)
    else:
        syntax_res = analyze_c_cpp_syntax(code, language)
        
    symbols = get_symbol_table(code, language)
    
    return jsonify({
        "status": "success",
        "language": language,
        "is_valid": syntax_res["is_valid"],
        "error_count": syntax_res["error_count"],
        "errors": syntax_res["errors"],
        "bracket_analysis": syntax_res.get("bracket_analysis", {}),
        "token_summary": token_summary,
        "tokens": tokens[:200],  # Return up to 200 tokens for performance
        "total_tokens_count": len(tokens),
        "symbols": symbols
    })

@app.route('/api/memory', methods=['POST'])
def api_memory():
    data = request.get_json() or {}
    code = data.get('code', '')
    language = data.get('language', 'c').lower()
    
    if not code.strip():
        return jsonify({"status": "error", "message": "Source code is empty"}), 400
        
    mem_analysis = analyze_memory_usage(code, language)
    return jsonify({
        "status": "success",
        "language": language,
        "memory": mem_analysis
    })

@app.route('/api/optimize', methods=['POST'])
def api_optimize():
    data = request.get_json() or {}
    code = data.get('code', '')
    language = data.get('language', 'c').lower()
    
    if not code.strip():
        return jsonify({"status": "error", "message": "Source code is empty"}), 400
        
    opt_result = optimize_source_code(code, language)
    return jsonify({
        "status": "success",
        "language": language,
        "optimization": opt_result
    })

@app.route('/api/run', methods=['POST'])
def api_run():
    if not ENABLE_CODE_EXECUTION:
        return jsonify({"status": "error", "message": "Code execution is disabled on this public deployment for security."}), 503
    data = request.get_json() or {}
    code = data.get('code', '')
    language = data.get('language', 'c').lower()
    
    if not code.strip():
        return jsonify({"status": "error", "message": "Source code is empty"}), 400
        
    run_res = run_sandboxed_program(code, language)
    return jsonify({
        "status": "success",
        "result": run_res
    })

@app.route('/api/benchmark', methods=['POST'])
def api_benchmark():
    if not ENABLE_CODE_EXECUTION:
        return jsonify({"status": "error", "message": "Benchmark execution is disabled on this public deployment for security."}), 503
    data = request.get_json() or {}
    orig_code = data.get('original_code', '')
    opt_code = data.get('optimized_code', '')
    language = data.get('language', 'c').lower()
    runs = data.get('runs', 2)
    
    if not orig_code.strip() or not opt_code.strip():
        return jsonify({"status": "error", "message": "Both original and optimized code are required"}), 400
        
    benchmark_res = benchmark_code_comparison(orig_code, opt_code, language, runs)
    return jsonify({
        "status": "success",
        "benchmark": benchmark_res
    })

@app.route('/api/full-analysis', methods=['POST'])
def api_full_analysis():
    data = request.get_json() or {}
    code = data.get('code', '')
    language = data.get('language', 'c').lower()
    title = data.get('title', 'Project Code Analysis')
    run_benchmarks = data.get('run_benchmarks', True) and ENABLE_CODE_EXECUTION
    
    if not code.strip():
        return jsonify({"status": "error", "message": "Source code is empty"}), 400
        
    # 1. Lexical and Syntax Analysis
    tokens, token_summary = tokenize_code(code, language)
    if language == 'python':
        syntax_res = analyze_python_syntax(code)
    else:
        syntax_res = analyze_c_cpp_syntax(code, language)
    symbols = get_symbol_table(code, language)
    
    # 2. Memory Analysis
    mem_analysis = analyze_memory_usage(code, language)
    
    # 3. Intelligent Optimization
    opt_res = optimize_source_code(code, language)
    optimized_code = opt_res["optimized_code"]
    
    # 4. Benchmark if valid or requested
    benchmark_res = None
    if run_benchmarks:
        benchmark_res = benchmark_code_comparison(code, optimized_code, language, runs=2)
        
    # Aggregate data for persistence and report
    record_data = {
        "project_title": title,
        "language": language,
        "original_code": code,
        "optimized_code": optimized_code,
        "loc_before": opt_res["stats"]["loc_before"],
        "loc_after": opt_res["stats"]["loc_after"],
        "char_reduction_pct": opt_res["stats"]["char_reduction_pct"],
        "syntax_errors_count": syntax_res["error_count"],
        "tokens_count": token_summary["total_tokens"],
        "memory_allocated_before": mem_analysis["total_allocated_bytes"],
        "memory_allocated_after": mem_analysis["optimized_estimated_bytes"],
        "memory_saved_bytes": mem_analysis["wasted_bytes"],
        "exec_time_orig": benchmark_res["original"]["avg_time_ms"] if benchmark_res else 0.0,
        "exec_time_opt": benchmark_res["optimized"]["avg_time_ms"] if benchmark_res else 0.0,
        "time_reduction_pct": benchmark_res["improvements"]["time_reduction_pct"] if benchmark_res else 0.0,
        "speedup_factor": benchmark_res["improvements"]["speedup_factor"] if benchmark_res else 1.0,
        "peak_mem_orig": benchmark_res["original"]["avg_memory_kb"] if benchmark_res else 0.0,
        "peak_mem_opt": benchmark_res["optimized"]["avg_memory_kb"] if benchmark_res else 0.0,
        "mem_reduction_pct": benchmark_res["improvements"]["memory_reduction_pct"] if benchmark_res else 0.0,
        "optimizations_count": opt_res["optimizations_count"],
        "syntax_errors": syntax_res["errors"],
        "optimizations": opt_res["optimizations"],
        "memory_analysis": mem_analysis,
        "benchmark": benchmark_res
    }
    
    record_id = save_analysis_record(record_data)
    record_data["id"] = record_id
    
    return jsonify({
        "status": "success",
        "id": record_id,
        "syntax": {
            "is_valid": syntax_res["is_valid"],
            "error_count": syntax_res["error_count"],
            "errors": syntax_res["errors"],
            "bracket_analysis": syntax_res.get("bracket_analysis", {}),
            "token_summary": token_summary,
            "tokens": tokens[:150],
            "symbols": symbols
        },
        "memory": mem_analysis,
        "optimization": opt_res,
        "benchmark": benchmark_res,
        "metadata": parse_code_metadata(code, language)
    })

@app.route('/api/download-zip', methods=['GET'])
def api_download_zip():
    zip_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Intelligent_Compiler_College_Project.zip'))
    if os.path.exists(zip_path):
        return send_file(zip_path, as_attachment=True, download_name='Intelligent_Compiler_College_Project.zip')
    return jsonify({"status": "error", "message": "ZIP package not found"}), 404

@app.route('/api/dashboard/stats', methods=['GET'])
def api_dashboard_stats():
    stats = get_dashboard_stats()
    return jsonify({
        "status": "success",
        "stats": stats
    })

@app.route('/api/history/<int:record_id>', methods=['GET'])
def api_get_history(record_id):
    rec = get_analysis_by_id(record_id)
    if not rec:
        return jsonify({"status": "error", "message": "Record not found"}), 404
    return jsonify({
        "status": "success",
        "record": rec
    })

@app.route('/api/history/clear', methods=['POST'])
def api_clear_history():
    clear_all_history()
    return jsonify({"status": "success", "message": "History cleared"})

@app.route('/api/report/pdf/<int:record_id>', methods=['GET'])
def api_download_pdf(record_id):
    rec = get_analysis_by_id(record_id)
    if not rec:
        return jsonify({"status": "error", "message": "Record not found"}), 404
        
    analysis_data = rec.get("full_data") or rec
    pdf_buffer = generate_pdf_report(analysis_data)
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f"Compiler_Analysis_Report_{record_id}.pdf",
        mimetype="application/pdf"
    )

@app.route('/api/report/pdf', methods=['POST'])
def api_generate_custom_pdf():
    data = request.get_json() or {}
    pdf_buffer = generate_pdf_report(data)
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="Intelligent_Compiler_Report.pdf",
        mimetype="application/pdf"
    )

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5050))
    print(f"Starting Intelligent Compiler Server on port {port}")
    app.run(host='0.0.0.0', port=port, debug=False)
