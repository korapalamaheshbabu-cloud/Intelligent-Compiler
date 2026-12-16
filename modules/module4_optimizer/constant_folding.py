import re
import ast

def evaluate_constant_expr(expr_str: str):
    """Safely evaluates a pure arithmetic expression string using AST."""
    try:
        parsed = ast.parse(expr_str, mode='eval')
        # Ensure only numbers and basic binary operations are present
        for node in ast.walk(parsed):
            if not isinstance(node, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
                                    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv,
                                    ast.Mod, ast.USub, ast.UAdd)):
                return None
        # Evaluate safely
        res = eval(compile(parsed, filename="<ast>", mode="eval"))
        return res
    except Exception:
        return None

def apply_constant_folding(code: str, language: str = 'c'):
    """Performs compile-time constant folding and identity reductions."""
    lines = code.splitlines()
    new_lines = []
    optimizations = []
    
    # Pattern for constant arithmetic like 24 * 60 * 60, 100 + 250 * 2
    # Match sequences of numbers separated by operators
    const_arith_pattern = re.compile(r'(?<![A-Za-z0-9_])(\d+\s*[\+\-\*\/%]\s*\d+(?:\s*[\+\-\*\/%]\s*\d+)*)(?![A-Za-z0-9_])')
    
    # Identity operation patterns
    # x + 0 or 0 + x
    id_add_pattern1 = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*\+\s*0(?!\d)')
    id_add_pattern2 = re.compile(r'(?<!\d)0\s*\+\s*([A-Za-z_][A-Za-z0-9_]*)')
    # x - 0
    id_sub_pattern = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*-\s*0(?!\d)')
    # x * 1 or 1 * x
    id_mul_pattern1 = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*\*\s*1(?!\d)')
    id_mul_pattern2 = re.compile(r'(?<!\d)1\s*\*\s*([A-Za-z_][A-Za-z0-9_]*)')
    # x / 1
    id_div_pattern = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*\/\s*1(?!\d)')
    
    for idx, line in enumerate(lines):
        line_num = idx + 1
        original_line = line
        modified_line = line
        
        # Don't touch preprocessor lines or comments
        stripped = line.strip()
        if stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('/*'):
            new_lines.append(line)
            continue
            
        # 1. Identity Reductions
        if id_add_pattern1.search(modified_line):
            match = id_add_pattern1.search(modified_line)
            modified_line = id_add_pattern1.sub(r'\1', modified_line)
            optimizations.append({
                "line": line_num,
                "type": "IDENTITY_REDUCTION",
                "title": "Algebraic Identity Reduction (x + 0)",
                "explanation": f"Simplified '{match.group(0)}' to '{match.group(1)}', removing unnecessary CPU addition cycles.",
                "original": line.strip(),
                "optimized": modified_line.strip()
            })
            
        if id_add_pattern2.search(modified_line):
            match = id_add_pattern2.search(modified_line)
            modified_line = id_add_pattern2.sub(r'\1', modified_line)
            optimizations.append({
                "line": line_num,
                "type": "IDENTITY_REDUCTION",
                "title": "Algebraic Identity Reduction (0 + x)",
                "explanation": f"Simplified '{match.group(0)}' to '{match.group(1)}'.",
                "original": line.strip(),
                "optimized": modified_line.strip()
            })
            
        if id_sub_pattern.search(modified_line):
            match = id_sub_pattern.search(modified_line)
            modified_line = id_sub_pattern.sub(r'\1', modified_line)
            optimizations.append({
                "line": line_num,
                "type": "IDENTITY_REDUCTION",
                "title": "Algebraic Identity Reduction (x - 0)",
                "explanation": f"Simplified '{match.group(0)}' to '{match.group(1)}'.",
                "original": line.strip(),
                "optimized": modified_line.strip()
            })
            
        if id_mul_pattern1.search(modified_line):
            match = id_mul_pattern1.search(modified_line)
            modified_line = id_mul_pattern1.sub(r'\1', modified_line)
            optimizations.append({
                "line": line_num,
                "type": "IDENTITY_REDUCTION",
                "title": "Algebraic Identity Reduction (x * 1)",
                "explanation": f"Simplified '{match.group(0)}' to '{match.group(1)}', removing unnecessary multiplication.",
                "original": line.strip(),
                "optimized": modified_line.strip()
            })
            
        if id_mul_pattern2.search(modified_line):
            match = id_mul_pattern2.search(modified_line)
            modified_line = id_mul_pattern2.sub(r'\1', modified_line)
            optimizations.append({
                "line": line_num,
                "type": "IDENTITY_REDUCTION",
                "title": "Algebraic Identity Reduction (1 * x)",
                "explanation": f"Simplified '{match.group(0)}' to '{match.group(1)}'.",
                "original": line.strip(),
                "optimized": modified_line.strip()
            })
            
        if id_div_pattern.search(modified_line):
            match = id_div_pattern.search(modified_line)
            modified_line = id_div_pattern.sub(r'\1', modified_line)
            optimizations.append({
                "line": line_num,
                "type": "IDENTITY_REDUCTION",
                "title": "Algebraic Identity Reduction (x / 1)",
                "explanation": f"Simplified '{match.group(0)}' to '{match.group(1)}'.",
                "original": line.strip(),
                "optimized": modified_line.strip()
            })

        # 2. Constant Folding
        # Find matches for constant arithmetic
        matches = list(const_arith_pattern.finditer(modified_line))
        for m in reversed(matches):
            raw_expr = m.group(1)
            # Evaluate
            val = evaluate_constant_expr(raw_expr)
            if val is not None:
                # Format integer or float
                val_str = str(val) if isinstance(val, int) else f"{val:.6g}"
                start, end = m.span(1)
                before_fold = modified_line
                modified_line = modified_line[:start] + val_str + modified_line[end:]
                optimizations.append({
                    "line": line_num,
                    "type": "CONSTANT_FOLDING",
                    "title": "Constant Expression Folding",
                    "explanation": f"Evaluated constant expression '{raw_expr}' at compile time to '{val_str}', avoiding runtime computation.",
                    "original": raw_expr,
                    "optimized": val_str
                })
                
        new_lines.append(modified_line)
        
    return '\n'.join(new_lines), optimizations
