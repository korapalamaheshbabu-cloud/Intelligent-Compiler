import ast
from .bracket_validator import validate_brackets

def analyze_python_syntax(code: str):
    """Analyzes Python code syntax using AST parser and bracket validator."""
    errors = []
    bracket_res = validate_brackets(code, 'python')
    
    # Check bracket errors first
    for be in bracket_res["errors"]:
        errors.append({
            "line": be["line"],
            "col": be["col"],
            "type": "BRACKET_MISMATCH",
            "severity": "ERROR",
            "message": be["message"],
            "snippet": be.get("snippet", ""),
            "fix": f"Check bracket pair at line {be['line']}"
        })
        
    tree = None
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        snippet = e.text.strip() if e.text else ""
        errors.append({
            "line": e.lineno or 1,
            "col": e.offset or 1,
            "type": "SYNTAX_ERROR",
            "severity": "ERROR",
            "message": f"SyntaxError: {e.msg}",
            "snippet": snippet,
            "fix": "Correct the syntax error at specified location."
        })
    except Exception as e:
        errors.append({
            "line": 1,
            "col": 1,
            "type": "PARSE_ERROR",
            "severity": "ERROR",
            "message": f"Parser error: {str(e)}",
            "snippet": "",
            "fix": "Review code formatting"
        })
        
    return {
        "is_valid": len(errors) == 0,
        "error_count": len(errors),
        "errors": errors,
        "bracket_analysis": bracket_res,
        "ast_parsed": tree is not None
    }
