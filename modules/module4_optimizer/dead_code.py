import re

def eliminate_dead_code(code: str, language: str = 'c'):
    """Eliminates dead code:
    1. Unreachable statements after a return/break statement before end of block
    2. Dead conditional branches like 'if (0) { ... }' or 'if False:'
    """
    lines = code.splitlines()
    optimizations = []
    language = language.lower()
    is_python = (language == 'python')
    
    new_lines = []
    i = 0
    
    if not is_python:
        # C/C++ Dead Code Elimination
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            # Check for if (0) or if (false) dead branches
            dead_branch_match = re.match(r'if\s*\(\s*(0|false)\s*\)\s*\{?', stripped)
            if dead_branch_match:
                start_line = i + 1
                dead_block = [line]
                brace_count = line.count('{') - line.count('}')
                
                # Consume until matching closing brace
                i += 1
                while i < len(lines) and brace_count > 0:
                    brace_count += (lines[i].count('{') - lines[i].count('}'))
                    dead_block.append(lines[i])
                    i += 1
                    
                optimizations.append({
                    "line": start_line,
                    "type": "DEAD_BRANCH_ELIMINATION",
                    "title": "Dead Branch Elimination (if (0) / if (false))",
                    "explanation": f"Removed unreachable conditional branch ({len(dead_block)} lines) that can never execute.",
                    "original": '\n'.join([d.strip() for d in dead_block[:3]]) + ("..." if len(dead_block) > 3 else ""),
                    "optimized": "// [Dead branch eliminated by compiler]"
                })
                continue
                
            # Check for unreachable code after return
            if re.match(r'return\b[^;]*;', stripped):
                new_lines.append(line)
                i += 1
                
                # Check lines following return until closing brace '}' of the function/block
                dead_statements = []
                dead_start_line = i + 1
                
                while i < len(lines):
                    next_line = lines[i]
                    next_stripped = next_line.strip()
                    
                    if next_stripped == '}':
                        # End of block reached
                        new_lines.append(next_line)
                        i += 1
                        break
                    elif not next_stripped or next_stripped.startswith('//'):
                        # empty line or comment
                        i += 1
                        continue
                    else:
                        dead_statements.append(next_line)
                        i += 1
                        
                if dead_statements:
                    optimizations.append({
                        "line": dead_start_line,
                        "type": "UNREACHABLE_CODE_ELIMINATION",
                        "title": "Unreachable Code Elimination After Return",
                        "explanation": f"Removed {len(dead_statements)} unreachable statement(s) appearing after return.",
                        "original": '\n'.join([s.strip() for s in dead_statements]),
                        "optimized": "// [Unreachable code removed]"
                    })
                continue
                
            new_lines.append(line)
            i += 1
    else:
        # Python Dead Code Elimination
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            # Check for if False: dead branch
            if re.match(r'if\s+False\s*:', stripped):
                start_line = i + 1
                indent_level = len(line) - len(line.lstrip())
                dead_block = [line]
                i += 1
                
                while i < len(lines):
                    current_line = lines[i]
                    if not current_line.strip():
                        dead_block.append(current_line)
                        i += 1
                        continue
                    current_indent = len(current_line) - len(current_line.lstrip())
                    if current_indent > indent_level:
                        dead_block.append(current_line)
                        i += 1
                    else:
                        break
                        
                optimizations.append({
                    "line": start_line,
                    "type": "DEAD_BRANCH_ELIMINATION",
                    "title": "Dead Branch Elimination (if False:)",
                    "explanation": f"Removed constant false branch block ({len(dead_block)} lines).",
                    "original": '\n'.join([d.strip() for d in dead_block[:3]]) + ("..." if len(dead_block) > 3 else ""),
                    "optimized": "# [Dead branch eliminated]"
                })
                continue
                
            # Check for unreachable code after return in Python
            if re.match(r'return\b', stripped):
                new_lines.append(line)
                indent_level = len(line) - len(line.lstrip())
                i += 1
                dead_statements = []
                dead_start_line = i + 1
                
                while i < len(lines):
                    current_line = lines[i]
                    if not current_line.strip():
                        i += 1
                        continue
                    current_indent = len(current_line) - len(current_line.lstrip())
                    if current_indent == indent_level:
                        dead_statements.append(current_line)
                        i += 1
                    else:
                        break
                        
                if dead_statements:
                    optimizations.append({
                        "line": dead_start_line,
                        "type": "UNREACHABLE_CODE_ELIMINATION",
                        "title": "Unreachable Code Elimination After Return",
                        "explanation": f"Removed {len(dead_statements)} unreachable statement(s) directly following return.",
                        "original": '\n'.join([s.strip() for s in dead_statements]),
                        "optimized": "# [Unreachable code removed]"
                    })
                continue
                
            new_lines.append(line)
            i += 1
            
    return '\n'.join(new_lines), optimizations
