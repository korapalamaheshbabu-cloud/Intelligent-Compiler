"""Type sizing standards for C/C++ and Python."""

C_SIZES = {
    'char': 1,
    'bool': 1,
    'int8_t': 1,
    'uint8_t': 1,
    'short': 2,
    'int16_t': 2,
    'uint16_t': 2,
    'int': 4,
    'float': 4,
    'unsigned int': 4,
    'signed int': 4,
    'int32_t': 4,
    'uint32_t': 4,
    'long': 4, # 4 on Windows x64, 8 on Linux x64
    'long long': 8,
    'double': 8,
    'int64_t': 8,
    'uint64_t': 8,
    'size_t': 8,
    'pointer': 8,
    'string': 32,
    'std::string': 32,
    'default': 4
}

PYTHON_SIZES = {
    'int': 28,
    'float': 24,
    'str': 49,
    'list_overhead': 56,
    'list_elem_pointer': 8,
    'dict_overhead': 64,
    'bool': 28,
    'object': 32,
    'default': 28
}

def estimate_c_type_size(type_str: str, array_size: int = 1) -> int:
    type_clean = type_str.lower().strip()
    # Check for pointers
    if '*' in type_clean:
        unit_size = C_SIZES['pointer']
    else:
        # Match type
        unit_size = C_SIZES.get('default', 4)
        for k, v in C_SIZES.items():
            if k in type_clean:
                unit_size = v
                break
    return unit_size * max(1, array_size)

def estimate_python_type_size(type_str: str, array_size: int = 1) -> int:
    type_clean = type_str.lower().strip()
    if type_clean == 'list':
        return PYTHON_SIZES['list_overhead'] + (PYTHON_SIZES['list_elem_pointer'] * array_size)
    elif type_clean == 'dict':
        return PYTHON_SIZES['dict_overhead'] + (16 * max(1, array_size))
    elif type_clean == 'str':
        return PYTHON_SIZES['str'] + max(1, array_size)
    elif type_clean in PYTHON_SIZES:
        return PYTHON_SIZES[type_clean]
    return PYTHON_SIZES['default']
