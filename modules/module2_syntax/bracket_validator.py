import re

def validate_brackets(code: str, language: str = 'c'):
    """Validates balanced brackets (), {}, [] ignoring occurrences within strings and comments.
    Returns:
        {
            "is_valid": bool,
            "errors": [
                {
                    "line": int,
                    "col": int,
                    "expected": str,
                    "found": str,
                    "message": str,
                    "snippet": str
                }
            ],
            "stats": {
                "parentheses_pairs": int,
                "braces_pairs": int,
                "brackets_pairs": int
            }
        }
    """
    is_python = (language.lower() == 'python')
    lines = code.splitlines()
    
    # Clean code of comments and strings while keeping exact line & column offsets
    clean_chars = list(code)
    
    # Strip single line comments
    if is_python:
        # replace # comments with spaces
        code_without_comments = re.sub(r'#[^\r\n]*', lambda m: ' ' * len(m.group(0)), code)
    else:
        # replace // and /* */ with spaces
        code_without_comments = re.sub(r'/\*[\s\S]*?\*/|//[^\r\n]*', lambda m: ' ' * len(m.group(0)), code)
        
    # replace string literals with spaces
    string_pattern = r'(\'([^\'\\\n]|(\\.))*\'|"([^"\\\n]|(\\.))*")'
    clean_code = re.sub(string_pattern, lambda m: ' ' * len(m.group(0)), code_without_comments)
    
    stack = []
    errors = []
    
    pairs = {')': '(', '}': '{', ']': '['}
    names = {'(': 'parenthesis', '{': 'brace', '[': 'square bracket'}
    
    line_num = 1
    col_num = 1
    
    counts = {"parentheses_pairs": 0, "braces_pairs": 0, "brackets_pairs": 0}
    
    for i, char in enumerate(clean_code):
        if char == '\n':
            line_num += 1
            col_num = 1
            continue
            
        if char in '({[':
            snippet = lines[line_num - 1].strip() if line_num - 1 < len(lines) else ""
            stack.append({
                "char": char,
                "line": line_num,
                "col": col_num,
                "snippet": snippet
            })
        elif char in ')}]':
            matching_open = pairs[char]
            if not stack:
                snippet = lines[line_num - 1].strip() if line_num - 1 < len(lines) else ""
                errors.append({
                    "line": line_num,
                    "col": col_num,
                    "expected": "None",
                    "found": char,
                    "message": f"Unexpected closing '{char}' without matching opening bracket.",
                    "snippet": snippet
                })
            else:
                top = stack.pop()
                if top["char"] != matching_open:
                    snippet = lines[line_num - 1].strip() if line_num - 1 < len(lines) else ""
                    errors.append({
                        "line": line_num,
                        "col": col_num,
                        "expected": f"'{top['char']}' (from line {top['line']})",
                        "found": char,
                        "message": f"Mismatched bracket: expected closing for '{top['char']}' (line {top['line']}), found '{char}'.",
                        "snippet": snippet
                    })
                else:
                    if char == ')': counts["parentheses_pairs"] += 1
                    elif char == '}': counts["braces_pairs"] += 1
                    elif char == ']': counts["brackets_pairs"] += 1
                    
        col_num += 1
        
    # Check for unclosed brackets left on stack
    while stack:
        unclosed = stack.pop()
        bracket_name = names.get(unclosed["char"], "bracket")
        errors.append({
            "line": unclosed["line"],
            "col": unclosed["col"],
            "expected": f"closing matching '{unclosed['char']}'",
            "found": "EOF",
            "message": f"Unclosed {bracket_name} '{unclosed['char']}' opened on line {unclosed['line']}:{unclosed['col']}.",
            "snippet": unclosed["snippet"]
        })
        
    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "stats": counts
    }
