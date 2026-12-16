import re

def remove_unused_variables(code: str, unused_vars: list, language: str = 'c'):
    """Safely eliminates unused variables from the source code."""
    if not unused_vars:
        return code, []
        
    lines = code.splitlines()
    optimizations = []
    language = language.lower()
    is_python = (language == 'python')
    
    unused_names = {v["name"] for v in unused_vars}
    new_lines = []
    
    for idx, line in enumerate(lines):
        line_num = idx + 1
        stripped = line.strip()
        
        # Check if line declares or assigns any unused variable
        matched_unused = None
        for u in unused_vars:
            name = u["name"]
            if is_python:
                # Python: name = ...
                if re.match(rf'^\s*{re.escape(name)}\s*=', line):
                    matched_unused = u
                    break
            else:
                # C/C++: type name = ...; or type name[...];
                pattern = rf'\b(int|float|double|char|long|short|unsigned|signed|bool|auto|std::string|string)\s+[^;]*\b{re.escape(name)}\b[^;]*;'
                if re.search(pattern, line):
                    matched_unused = u
                    break
                    
        if matched_unused:
            # Check for side effects in the line (e.g. function calls, user input)
            has_side_effect = any(func in line for func in ('scanf', 'printf', 'cin', 'cout', 'malloc', 'input(', 'open('))
            if not has_side_effect:
                optimizations.append({
                    "line": line_num,
                    "type": "UNUSED_VARIABLE_REMOVAL",
                    "title": f"Removed Unused Variable '{matched_unused['name']}'",
                    "explanation": f"Eliminated declaration of unreferenced variable '{matched_unused['name']}' ({matched_unused.get('size_bytes', 4)} bytes saved).",
                    "original": stripped,
                    "optimized": "// [Removed unused variable to save memory]" if not is_python else "# [Removed unused variable]"
                })
                # Skip line or replace with clean comment
                continue
                
        new_lines.append(line)
        
    return '\n'.join(new_lines), optimizations
