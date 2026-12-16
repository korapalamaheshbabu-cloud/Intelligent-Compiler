import re
import ast

def extract_symbols_c_cpp(code: str):
    """Extracts symbol table from C/C++ source code: variables, functions, scopes."""
    symbols = []
    
    # Strip comments and strings for accurate identification
    clean = re.sub(r'/\*[\s\S]*?\*/|//[^\r\n]*', ' ', code)
    clean_no_str = re.sub(r'(\'([^\'\\\n]|(\\.))*\'|"([^"\\\n]|(\\.))*")', '""', clean)
    
    lines = code.splitlines()
    
    # Track current function/scope
    current_scope = "global"
    brace_depth = 0
    scope_stack = [("global", 0)]
    
    # Regex patterns for function definitions and variable declarations
    # Function definition: int main(...) {
    func_pattern = re.compile(r'\b([A-Za-z_][A-Za-z0-9_]*\s+)+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*\{')
    
    # Basic data types in C/C++
    types_regex = r'\b(int|float|double|char|long|short|unsigned\s+int|unsigned\s+long|signed\s+int|bool|size_t|std::string|string|auto|const\s+int|const\s+float|const\s+double)\b'
    # Variable declaration: int a, b = 10, arr[100];
    decl_pattern = re.compile(rf'(?<!\w)({types_regex})\s+([^;{{}}]+);')
    
    for idx, raw_line in enumerate(lines):
        line_num = idx + 1
        line = clean_no_str.splitlines()[idx] if idx < len(clean_no_str.splitlines()) else ""
        
        # Check function entry
        func_match = func_pattern.search(line)
        if func_match:
            func_name = func_match.group(2)
            current_scope = func_name
            scope_stack.append((func_name, brace_depth + 1))
            
            # Register function in symbol table
            symbols.append({
                "name": func_name,
                "kind": "function",
                "type": func_match.group(1).strip(),
                "scope": "global",
                "line": line_num,
                "is_array": False,
                "array_size": 1,
                "is_used": True  # entry point or callable
            })
            
            # Parse parameters
            params_str = func_match.group(3)
            if params_str.strip() and params_str.strip() != "void":
                for param in params_str.split(','):
                    parts = param.strip().split()
                    if len(parts) >= 2:
                        p_name = parts[-1].lstrip('*&')
                        p_type = ' '.join(parts[:-1])
                        symbols.append({
                            "name": p_name,
                            "kind": "parameter",
                            "type": p_type,
                            "scope": func_name,
                            "line": line_num,
                            "is_array": '[' in p_name,
                            "array_size": 1,
                            "is_used": True
                        })
                        
        # Track brace depth for scope
        open_braces = line.count('{')
        close_braces = line.count('}')
        brace_depth += (open_braces - close_braces)
        
        while len(scope_stack) > 1 and brace_depth < scope_stack[-1][1]:
            scope_stack.pop()
            current_scope = scope_stack[-1][0]
            
        # Check variable declarations
        decl_matches = decl_pattern.finditer(line)
        for dm in decl_matches:
            data_type = dm.group(1).strip()
            vars_part = dm.group(len(dm.groups()))
            
            # Split comma-separated declarations (e.g. x = 10, y, arr[50])
            var_entries = vars_part.split(',')
            for entry in var_entries:
                entry = entry.strip()
                if not entry:
                    continue
                # Extract array dimension if any
                array_match = re.search(r'([A-Za-z_][A-Za-z0-9_]*)\s*\[\s*(\d+)\s*\]', entry)
                is_array = False
                arr_size = 1
                if array_match:
                    var_name = array_match.group(1)
                    is_array = True
                    arr_size = int(array_match.group(2))
                else:
                    name_match = re.search(r'([A-Za-z_][A-Za-z0-9_]*)', entry)
                    if not name_match:
                        continue
                    var_name = name_match.group(1)
                    
                # Skip if var_name is a keyword or type
                if var_name in ('int', 'float', 'double', 'char', 'void', 'return'):
                    continue
                    
                # Check usage: count references in the rest of the code (after declaration)
                rest_of_code = '\n'.join(lines[idx:])
                # Replace the declaration occurrence itself in rest_of_code
                pattern_var = rf'\b{re.escape(var_name)}\b'
                occurrences = len(re.findall(pattern_var, rest_of_code))
                # If it occurs more than 1 time in rest of code, it is used
                # Also check if it's printed or assigned
                is_used = occurrences > 1
                
                symbols.append({
                    "name": var_name,
                    "kind": "variable",
                    "type": data_type,
                    "scope": current_scope,
                    "line": line_num,
                    "is_array": is_array,
                    "array_size": arr_size,
                    "is_used": is_used,
                    "occurrences": occurrences
                })
                
    return symbols

def extract_symbols_python(code: str):
    """Extracts symbol table from Python AST."""
    symbols = []
    try:
        tree = ast.parse(code)
    except Exception:
        return []
        
    class SymbolVisitor(ast.NodeVisitor):
        def __init__(self):
            self.current_scope = "global"
            self.name_references = {}
            
        def visit_FunctionDef(self, node):
            symbols.append({
                "name": node.name,
                "kind": "function",
                "type": "def",
                "scope": self.current_scope,
                "line": node.lineno,
                "is_array": False,
                "array_size": 1,
                "is_used": True
            })
            
            old_scope = self.current_scope
            self.current_scope = node.name
            
            # Parameters
            for arg in node.args.args:
                symbols.append({
                    "name": arg.arg,
                    "kind": "parameter",
                    "type": "any",
                    "scope": node.name,
                    "line": node.lineno,
                    "is_array": False,
                    "array_size": 1,
                    "is_used": True
                })
                
            self.generic_visit(node)
            self.current_scope = old_scope
            
        def visit_Assign(self, node):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    var_name = target.id
                    # Guess type from value
                    val_type = "object"
                    is_array = False
                    arr_size = 1
                    if isinstance(node.value, ast.Constant):
                        val_type = type(node.value.value).__name__
                    elif isinstance(node.value, ast.List):
                        val_type = "list"
                        is_array = True
                        arr_size = len(node.value.elts)
                    elif isinstance(node.value, ast.Dict):
                        val_type = "dict"
                    elif isinstance(node.value, ast.BinOp):
                        # Detect list multiplication like [0] * 5000
                        if isinstance(node.value.left, ast.List) and isinstance(node.value.right, ast.Constant):
                            val_type = "list"
                            is_array = True
                            arr_size = node.value.right.value
                            
                    symbols.append({
                        "name": var_name,
                        "kind": "variable",
                        "type": val_type,
                        "scope": self.current_scope,
                        "line": node.lineno,
                        "is_array": is_array,
                        "array_size": arr_size,
                        "node": node
                    })
            self.generic_visit(node)
            
        def visit_Name(self, node):
            if isinstance(node.ctx, ast.Load):
                self.name_references[node.id] = self.name_references.get(node.id, 0) + 1
            self.generic_visit(node)

    visitor = SymbolVisitor()
    visitor.visit(tree)
    
    # Mark usage
    for s in symbols:
        if s["kind"] == "variable":
            var_name = s["name"]
            refs = visitor.name_references.get(var_name, 0)
            s["is_used"] = (refs > 0)
            s["occurrences"] = refs + 1
            if "node" in s:
                del s["node"]
                
    return symbols

def get_symbol_table(code: str, language: str = 'c'):
    if language.lower() == 'python':
        return extract_symbols_python(code)
    else:
        return extract_symbols_c_cpp(code)
