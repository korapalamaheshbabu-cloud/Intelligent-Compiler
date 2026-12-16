import difflib
from .constant_folding import apply_constant_folding
from .dead_code import eliminate_dead_code
from .unused_vars import remove_unused_variables
from ..module3_memory.memory_analyzer import analyze_memory_usage

def generate_code_diff(original_code: str, optimized_code: str):
    """Generates structured line-by-line diff comparing original and optimized code."""
    orig_lines = original_code.splitlines()
    opt_lines = optimized_code.splitlines()
    
    diff = list(difflib.ndiff(orig_lines, opt_lines))
    
    structured_diff = []
    line_orig = 1
    line_opt = 1
    
    for item in diff:
        marker = item[0]
        text = item[2:]
        
        if marker == ' ':
            structured_diff.append({
                "type": "EQUAL",
                "orig_line": line_orig,
                "opt_line": line_opt,
                "text": text
            })
            line_orig += 1
            line_opt += 1
        elif marker == '-':
            structured_diff.append({
                "type": "REMOVED",
                "orig_line": line_orig,
                "opt_line": None,
                "text": text
            })
            line_orig += 1
        elif marker == '+':
            structured_diff.append({
                "type": "ADDED",
                "orig_line": None,
                "opt_line": line_opt,
                "text": text
            })
            line_opt += 1
            
    return structured_diff

def optimize_source_code(code: str, language: str = 'c'):
    """Full optimization pipeline executing all intelligent compiler optimization passes."""
    language = language.lower()
    all_optimizations = []
    
    # Pre-optimization memory analysis to discover unused variables
    mem_analysis_before = analyze_memory_usage(code, language)
    unused_vars = mem_analysis_before.get("unused_variables", [])
    
    current_code = code
    
    # Pass 1: Dead Code Elimination
    current_code, dead_code_opts = eliminate_dead_code(current_code, language)
    all_optimizations.extend(dead_code_opts)
    
    # Pass 2: Unused Variables Removal
    current_code, unused_var_opts = remove_unused_variables(current_code, unused_vars, language)
    all_optimizations.extend(unused_var_opts)
    
    # Pass 3: Constant Folding & Identity Reductions
    current_code, const_opts = apply_constant_folding(current_code, language)
    all_optimizations.extend(const_opts)
    
    # Post-optimization memory analysis
    mem_analysis_after = analyze_memory_usage(current_code, language)
    
    # Calculate diff
    diff_data = generate_code_diff(code, current_code)
    
    # Code reduction stats
    loc_before = len(code.splitlines())
    loc_after = len(current_code.splitlines())
    chars_before = len(code)
    chars_after = len(current_code)
    
    loc_reduction = max(0, loc_before - loc_after)
    char_reduction_pct = round(((chars_before - chars_after) / chars_before * 100), 2) if chars_before > 0 else 0.0
    
    return {
        "original_code": code,
        "optimized_code": current_code,
        "optimizations_count": len(all_optimizations),
        "optimizations": all_optimizations,
        "diff": diff_data,
        "stats": {
            "loc_before": loc_before,
            "loc_after": loc_after,
            "loc_reduction": loc_reduction,
            "chars_before": chars_before,
            "chars_after": chars_after,
            "char_reduction_pct": char_reduction_pct,
            "memory_saved_bytes": mem_analysis_before["wasted_bytes"]
        },
        "memory_before": mem_analysis_before,
        "memory_after": mem_analysis_after
    }
