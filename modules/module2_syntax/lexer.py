import re

C_CPP_KEYWORDS = {
    # Data types
    'int': 'DATA_TYPE', 'float': 'DATA_TYPE', 'double': 'DATA_TYPE', 'char': 'DATA_TYPE',
    'void': 'DATA_TYPE', 'long': 'DATA_TYPE', 'short': 'DATA_TYPE', 'unsigned': 'DATA_TYPE',
    'signed': 'DATA_TYPE', 'bool': 'DATA_TYPE', 'auto': 'DATA_TYPE', 'size_t': 'DATA_TYPE',
    'string': 'DATA_TYPE',
    # Control flow
    'if': 'CONTROL_FLOW', 'else': 'CONTROL_FLOW', 'switch': 'CONTROL_FLOW', 'case': 'CONTROL_FLOW',
    'default': 'CONTROL_FLOW', 'while': 'CONTROL_FLOW', 'do': 'CONTROL_FLOW', 'for': 'CONTROL_FLOW',
    'break': 'CONTROL_FLOW', 'continue': 'CONTROL_FLOW', 'return': 'CONTROL_FLOW', 'goto': 'CONTROL_FLOW',
    # Storage / Modifiers
    'const': 'MODIFIER', 'static': 'MODIFIER', 'extern': 'MODIFIER', 'register': 'MODIFIER',
    'volatile': 'MODIFIER', 'inline': 'MODIFIER', 'virtual': 'MODIFIER', 'constexpr': 'MODIFIER',
    # OOP & Structs
    'struct': 'STRUCTURE', 'class': 'STRUCTURE', 'union': 'STRUCTURE', 'enum': 'STRUCTURE',
    'typedef': 'STRUCTURE', 'namespace': 'STRUCTURE', 'using': 'STRUCTURE', 'template': 'STRUCTURE',
    'public': 'ACCESS_SPECIFIER', 'private': 'ACCESS_SPECIFIER', 'protected': 'ACCESS_SPECIFIER',
    'new': 'MEMORY', 'delete': 'MEMORY', 'sizeof': 'OPERATOR_KEYWORD',
    'true': 'BOOLEAN_LITERAL', 'false': 'BOOLEAN_LITERAL', 'nullptr': 'LITERAL', 'NULL': 'LITERAL'
}

PYTHON_KEYWORDS = {
    'def': 'FUNCTION_DEF', 'class': 'CLASS_DEF', 'return': 'CONTROL_FLOW',
    'if': 'CONTROL_FLOW', 'elif': 'CONTROL_FLOW', 'else': 'CONTROL_FLOW',
    'for': 'LOOP', 'while': 'LOOP', 'break': 'CONTROL_FLOW', 'continue': 'CONTROL_FLOW',
    'import': 'MODULE', 'from': 'MODULE', 'as': 'MODULE',
    'try': 'EXCEPTION', 'except': 'EXCEPTION', 'finally': 'EXCEPTION', 'raise': 'EXCEPTION',
    'with': 'CONTEXT', 'yield': 'GENERATOR', 'lambda': 'ANONYMOUS_FN',
    'pass': 'STATEMENT', 'assert': 'STATEMENT', 'del': 'STATEMENT',
    'global': 'SCOPE', 'nonlocal': 'SCOPE',
    'and': 'LOGICAL_OP', 'or': 'LOGICAL_OP', 'not': 'LOGICAL_OP', 'in': 'MEMBERSHIP_OP', 'is': 'IDENTITY_OP',
    'True': 'BOOLEAN_LITERAL', 'False': 'BOOLEAN_LITERAL', 'None': 'NULL_LITERAL'
}

class Token:
    def __init__(self, type_: str, value: str, line: int, col: int, category: str = ""):
        self.type = type_
        self.value = value
        self.line = line
        self.col = col
        self.category = category

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value,
            "line": self.line,
            "col": self.col,
            "category": self.category
        }

def tokenize_code(code: str, language: str = 'c'):
    language = language.lower()
    is_python = (language == 'python')
    keywords_dict = PYTHON_KEYWORDS if is_python else C_CPP_KEYWORDS
    
    tokens = []
    lines = code.splitlines(keepends=True)
    
    # Combined regex pattern for lexical scanning
    if is_python:
        token_specification = [
            ('COMMENT',       r'#[^\r\n]*'),
            ('DOCSTRING',     r'(\'\'\'[\s\S]*?\'\'\'|"""[\s\S]*?""")'),
            ('STRING',        r'(\'([^\'\\\n]|(\\.))*\'|"([^"\\\n]|(\\.))*")'),
            ('FLOAT',         r'\b\d+\.\d+([eE][+-]?\d+)?\b'),
            ('HEX',           r'\b0[xX][0-9a-fA-F]+\b'),
            ('INTEGER',       r'\b\d+\b'),
            ('IDENTIFIER',    r'\b[A-Za-z_][A-Za-z0-9_]*\b'),
            ('OPERATOR',      r'(\*\*|//|==|!=|<=|>=|<<|>>|\+=|-=|\*=|/=|%=|:=|\+|-|\*|/|%|<|>|=|&|\||\^|~|@)'),
            ('DELIMITER',     r'[:,;.]'),
            ('BRACKET',       r'[()\[\]{}]'),
            ('WHITESPACE',    r'[ \t]+'),
            ('NEWLINE',       r'\n|\r\n'),
            ('MISMATCH',      r'.'),
        ]
    else:
        token_specification = [
            ('BLOCK_COMMENT', r'/\*[\s\S]*?\*/'),
            ('LINE_COMMENT',  r'//[^\r\n]*'),
            ('PREPROCESSOR',  r'#[ \t]*[a-zA-Z_][a-zA-Z0-9_]*(\s+[^\r\n]*)?'),
            ('STRING',        r'"([^"\\]|\\.)*"'),
            ('CHAR',          r'\'([^\'\\]|\\.)*\''),
            ('FLOAT',         r'\b\d+\.\d+([eE][+-]?\d+)?[fFlL]?\b'),
            ('HEX',           r'\b0[xX][0-9a-fA-F]+[uUlL]*\b'),
            ('INTEGER',       r'\b\d+[uUlL]*\b'),
            ('IDENTIFIER',    r'\b[A-Za-z_][A-Za-z0-9_]*\b'),
            ('OPERATOR',      r'(->|::|==|!=|<=|>=|&&|\|\||\+\+|--|\+=|-=|\*=|/=|%=|<<=|>>=|&=|\|=|\^=|\+|-|\*|/|%|<|>|=|!|&|\||\^|~)'),
            ('DELIMITER',     r'[:,;.]'),
            ('BRACKET',       r'[()\[\]{}]'),
            ('WHITESPACE',    r'[ \t]+'),
            ('NEWLINE',       r'\n|\r\n'),
            ('MISMATCH',      r'.'),
        ]
    
    tok_regex = '|'.join('(?P<%s>%s)' % pair for pair in token_specification)
    compiled_regex = re.compile(tok_regex)
    
    line_num = 1
    line_start = 0
    
    for match in compiled_regex.finditer(code):
        kind = match.lastgroup
        value = match.group(kind)
        start_pos = match.start()
        col = start_pos - line_start + 1
        
        if kind == 'NEWLINE':
            line_num += 1
            line_start = match.end()
            continue
        elif kind == 'WHITESPACE':
            continue
        elif kind in ('COMMENT', 'LINE_COMMENT', 'BLOCK_COMMENT', 'DOCSTRING'):
            tokens.append(Token('COMMENT', value, line_num, col, 'Documentation'))
            # Handle multi-line comments
            newlines_in_comment = value.count('\n')
            if newlines_in_comment > 0:
                line_num += newlines_in_comment
                last_newline = value.rfind('\n')
                line_start = start_pos + last_newline + 1
            continue
        elif kind == 'PREPROCESSOR':
            tokens.append(Token('PREPROCESSOR', value.strip(), line_num, col, 'Macro/Directive'))
            continue
        elif kind == 'IDENTIFIER':
            if value in keywords_dict:
                category = keywords_dict[value]
                tokens.append(Token('KEYWORD', value, line_num, col, category))
            else:
                tokens.append(Token('IDENTIFIER', value, line_num, col, 'Variable/Function'))
            continue
        elif kind in ('FLOAT', 'INTEGER', 'HEX'):
            tokens.append(Token('NUMBER', value, line_num, col, 'Numeric Literal'))
        elif kind in ('STRING', 'CHAR'):
            tokens.append(Token('STRING_LITERAL', value, line_num, col, 'Text Literal'))
        elif kind == 'OPERATOR':
            tokens.append(Token('OPERATOR', value, line_num, col, 'Arithmetic/Logic'))
        elif kind == 'DELIMITER':
            tokens.append(Token('DELIMITER', value, line_num, col, 'Punctuation'))
        elif kind == 'BRACKET':
            tokens.append(Token('BRACKET', value, line_num, col, 'Enclosure'))
        elif kind == 'MISMATCH':
            tokens.append(Token('UNKNOWN', value, line_num, col, 'Illegal Character'))
            
    # Calculate token statistics
    summary = {
        "total_tokens": len(tokens),
        "keywords": sum(1 for t in tokens if t.type == 'KEYWORD'),
        "identifiers": sum(1 for t in tokens if t.type == 'IDENTIFIER'),
        "operators": sum(1 for t in tokens if t.type == 'OPERATOR'),
        "delimiters": sum(1 for t in tokens if t.type == 'DELIMITER'),
        "literals": sum(1 for t in tokens if t.type in ('NUMBER', 'STRING_LITERAL')),
        "brackets": sum(1 for t in tokens if t.type == 'BRACKET'),
        "comments": sum(1 for t in tokens if t.type == 'COMMENT'),
    }
    
    return [t.to_dict() for t in tokens], summary
