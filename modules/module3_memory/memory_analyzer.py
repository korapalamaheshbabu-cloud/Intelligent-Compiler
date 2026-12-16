from .data_types import estimate_c_type_size, estimate_python_type_size
from ..module2_syntax.symbol_table import get_symbol_table

def analyze_memory_usage(code: str, language: str = 'c'):
    language = language.lower()
    symbols = get_symbol_table(code, language)
    
    variables = []
    unused_variables = []
    total_allocated_bytes = 0
    wasted_bytes = 0
    
    # Categorization by type for chart
    type_memory_breakdown = {}
    segment_breakdown = {
        "Stack": 0,
        "Static / Global": 0,
        "Heap / Dynamic": 0
    }
    
    for s in symbols:
        if s["kind"] not in ("variable", "parameter"):
            continue
            
        data_type = s["type"]
        is_array = s.get("is_array", False)
        arr_size = s.get("array_size", 1)
        
        if language == 'python':
            size_in_bytes = estimate_python_type_size(data_type, arr_size)
            segment = "Heap / Dynamic"
        else:
            size_in_bytes = estimate_c_type_size(data_type, arr_size)
            if s["scope"] == "global":
                segment = "Static / Global"
            elif 'malloc' in code or 'new ' in code:
                segment = "Heap / Dynamic"
            else:
                segment = "Stack"
                
        is_used = s.get("is_used", True)
        
        # Check if oversized / unnecessary allocation
        is_oversized = is_array and arr_size > 100 and not is_used
        
        var_entry = {
            "name": s["name"],
            "type": data_type,
            "scope": s["scope"],
            "line": s["line"],
            "is_array": is_array,
            "elements_count": arr_size,
            "size_bytes": size_in_bytes,
            "segment": segment,
            "is_used": is_used,
            "occurrences": s.get("occurrences", 1),
            "status": "In Use" if is_used else "UNUSED - Wasted Memory",
            "potential_saving_bytes": size_in_bytes if not is_used else 0
        }
        
        variables.append(var_entry)
        total_allocated_bytes += size_in_bytes
        segment_breakdown[segment] += size_in_bytes
        
        type_memory_breakdown[data_type] = type_memory_breakdown.get(data_type, 0) + size_in_bytes
        
        if not is_used:
            unused_variables.append(var_entry)
            wasted_bytes += size_in_bytes

    waste_percentage = round((wasted_bytes / total_allocated_bytes * 100), 2) if total_allocated_bytes > 0 else 0.0
    optimized_estimated_bytes = max(0, total_allocated_bytes - wasted_bytes)
    
    # Generate actionable memory recommendations
    recommendations = []
    if unused_variables:
        recommendations.append({
            "severity": "HIGH",
            "title": f"Eliminate {len(unused_variables)} Unused Variable(s)",
            "description": f"Removing unreferenced variables will instantly free {wasted_bytes} bytes ({wasted_bytes/1024:.2f} KB) of memory.",
            "variables": [v["name"] for v in unused_variables]
        })
        
    large_buffers = [v for v in variables if v["is_array"] and v["elements_count"] >= 100 and not v["is_used"]]
    for lb in large_buffers:
        recommendations.append({
            "severity": "CRITICAL",
            "title": f"Unused Large Buffer: '{lb['name']}'",
            "description": f"Buffer of {lb['elements_count']} elements allocates {lb['size_bytes']} bytes on the {lb['segment']} with zero reads.",
            "variables": [lb["name"]]
        })
        
    if not unused_variables and total_allocated_bytes > 0:
        recommendations.append({
            "severity": "INFO",
            "title": "Clean Variable Allocation",
            "description": "All identified variables have references. Consider stack variable reuse for further micro-optimization."
        })

    # Prepare Chart.js datasets
    chart_by_type = {
        "labels": list(type_memory_breakdown.keys()),
        "data": list(type_memory_breakdown.values())
    }
    
    chart_by_var = {
        "labels": [v["name"] for v in variables[:10]],  # top 10 variables
        "data": [v["size_bytes"] for v in variables[:10]],
        "is_used": [v["is_used"] for v in variables[:10]]
    }
    
    chart_segment = {
        "labels": list(segment_breakdown.keys()),
        "data": list(segment_breakdown.values())
    }
    
    return {
        "total_allocated_bytes": total_allocated_bytes,
        "wasted_bytes": wasted_bytes,
        "optimized_estimated_bytes": optimized_estimated_bytes,
        "waste_percentage": waste_percentage,
        "variable_count": len(variables),
        "unused_count": len(unused_variables),
        "variables": variables,
        "unused_variables": unused_variables,
        "recommendations": recommendations,
        "charts": {
            "by_type": chart_by_type,
            "by_variable": chart_by_var,
            "by_segment": chart_segment,
            "comparison": {
                "labels": ["Original Code", "After Optimization"],
                "data": [total_allocated_bytes, optimized_estimated_bytes]
            }
        }
    }
