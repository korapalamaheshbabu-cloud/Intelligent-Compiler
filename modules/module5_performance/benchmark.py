from .safe_runner import run_sandboxed_program

def benchmark_code_comparison(orig_code: str, opt_code: str, language: str = 'c', runs: int = 2):
    """Executes original and optimized programs to evaluate runtime speed and peak memory consumption."""
    runs = max(1, min(runs, 5))
    
    orig_times = []
    opt_times = []
    orig_mems = []
    opt_mems = []
    
    last_orig_res = None
    last_opt_res = None
    
    for r in range(runs):
        res_orig = run_sandboxed_program(orig_code, language)
        last_orig_res = res_orig
        if res_orig["success"]:
            orig_times.append(res_orig["execution_time_ms"])
            orig_mems.append(res_orig["peak_memory_kb"])
            
        res_opt = run_sandboxed_program(opt_code, language)
        last_opt_res = res_opt
        if res_opt["success"]:
            opt_times.append(res_opt["execution_time_ms"])
            opt_mems.append(res_opt["peak_memory_kb"])

    # Average metrics or fallback to last results
    avg_orig_time = round(sum(orig_times) / len(orig_times), 3) if orig_times else (last_orig_res.get("execution_time_ms", 0.0) if last_orig_res else 0.0)
    avg_opt_time = round(sum(opt_times) / len(opt_times), 3) if opt_times else (last_opt_res.get("execution_time_ms", 0.0) if last_opt_res else 0.0)
    
    avg_orig_mem = round(sum(orig_mems) / len(orig_mems), 2) if orig_mems else (last_orig_res.get("peak_memory_kb", 0.0) if last_orig_res else 0.0)
    avg_opt_mem = round(sum(opt_mems) / len(opt_mems), 2) if opt_mems else (last_opt_res.get("peak_memory_kb", 0.0) if last_opt_res else 0.0)
    
    # Calculate performance gains
    # Time improvement percentage
    if avg_orig_time > 0 and avg_opt_time <= avg_orig_time:
        time_improvement_pct = round(((avg_orig_time - avg_opt_time) / avg_orig_time * 100), 2)
    elif avg_orig_time > 0:
        time_improvement_pct = round(-((avg_opt_time - avg_orig_time) / avg_orig_time * 100), 2)
    else:
        time_improvement_pct = 0.0
        
    speedup_factor = round(avg_orig_time / max(0.001, avg_opt_time), 2) if avg_opt_time > 0 else 1.0
    
    # Memory improvement percentage
    if avg_orig_mem > 0 and avg_opt_mem <= avg_orig_mem:
        mem_improvement_pct = round(((avg_orig_mem - avg_opt_mem) / avg_orig_mem * 100), 2)
    elif avg_orig_mem > 0:
        mem_improvement_pct = round(-((avg_opt_mem - avg_orig_mem) / avg_orig_mem * 100), 2)
    else:
        mem_improvement_pct = 0.0
        
    chart_data = {
        "execution_time": {
            "labels": ["Original Code", "Optimized Code"],
            "data": [avg_orig_time, avg_opt_time],
            "unit": "ms"
        },
        "memory_usage": {
            "labels": ["Original Code", "Optimized Code"],
            "data": [avg_orig_mem, avg_opt_mem],
            "unit": "KB"
        }
    }
    
    return {
        "success": bool(last_orig_res and last_orig_res.get("success", False) and last_opt_res and last_opt_res.get("success", False)),
        "runs_count": runs,
        "original": {
            "avg_time_ms": avg_orig_time,
            "avg_memory_kb": avg_orig_mem,
            "stdout": last_orig_res.get("stdout", "") if last_orig_res else "",
            "stderr": last_orig_res.get("stderr", "") if last_orig_res else "",
            "error": last_orig_res.get("error", "") if last_orig_res else ""
        },
        "optimized": {
            "avg_time_ms": avg_opt_time,
            "avg_memory_kb": avg_opt_mem,
            "stdout": last_opt_res.get("stdout", "") if last_opt_res else "",
            "stderr": last_opt_res.get("stderr", "") if last_opt_res else "",
            "error": last_opt_res.get("error", "") if last_opt_res else ""
        },
        "improvements": {
            "time_reduction_pct": time_improvement_pct,
            "speedup_factor": speedup_factor,
            "memory_reduction_pct": mem_improvement_pct,
            "faster": (avg_opt_time < avg_orig_time)
        },
        "charts": chart_data
    }
