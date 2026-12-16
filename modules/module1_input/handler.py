import os
from .presets import PRESETS

ALLOWED_EXTENSIONS = {
    'c': ['.c', '.h'],
    'cpp': ['.cpp', '.cc', '.cxx', '.hpp', '.h'],
    'python': ['.py', '.pyw']
}

def detect_language_from_filename(filename: str) -> str:
    _, ext = os.path.splitext(filename.lower())
    if ext in ['.c']:
        return 'c'
    elif ext in ['.cpp', '.cc', '.cxx', '.hpp']:
        return 'cpp'
    elif ext in ['.py', '.pyw']:
        return 'python'
    return 'c'  # Default fallback

def parse_code_metadata(code: str, language: str, filename: str = "untitled"):
    lines = code.splitlines()
    line_count = len(lines)
    char_count = len(code)
    non_empty_lines = sum(1 for line in lines if line.strip())
    
    return {
        "filename": filename,
        "language": language,
        "line_count": line_count,
        "non_empty_lines": non_empty_lines,
        "char_count": char_count,
        "size_bytes": len(code.encode('utf-8'))
    }

def get_preset_samples():
    return PRESETS
