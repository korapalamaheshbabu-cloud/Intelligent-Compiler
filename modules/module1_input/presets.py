"""Preset sample source codes for demonstration in C, C++, and Python.
Each sample demonstrates unused variables, dead code, constant folding opportunities,
and redundant calculations for memory & performance optimization.
"""

PRESETS = {
    "c": {
        "memory_leak_and_dead_code": {
            "title": "C: Unused Buffers & Dead Code",
            "description": "Contains oversized unused array buffers, constant arithmetic, and unreachable statements.",
            "code": """#include <stdio.h>

int main() {
    // Unused variables and buffers consuming stack memory
    int unused_buffer[500];
    int dead_counter = 0;
    float unused_rate = 9.81;
    
    // Constant folding opportunities
    int seconds_in_day = 24 * 60 * 60;
    int base_offset = 100 + 250 * 2;
    
    // Used calculations
    int total = 0;
    int iterations = 10000;
    
    for (int i = 0; i < iterations; i++) {
        // Redundant operations (identity addition)
        int step = i + 0;
        total = total + step;
    }
    
    printf("Computed Total: %d\\n", total);
    printf("Seconds per Day: %d\\n", seconds_in_day);
    
    return 0;
    
    // Dead code after return
    int unreachable_val = 999;
    printf("This will never print: %d\\n", unreachable_val);
}
"""
        },
        "redundant_calculations": {
            "title": "C: Repeated Calculations & Identity Ops",
            "description": "Repeated subexpression inside loops and unused metrics.",
            "code": """#include <stdio.h>

int main() {
    int cache_size = 1024 * 4;
    int unused_metric = 42;
    int x = 15;
    int y = 25;
    int sum = 0;
    
    // Inefficient loop with repeated subexpression
    for (int i = 0; i < 50000; i++) {
        int factor = x * y;
        sum += (factor + i) * 1;
    }
    
    if (0) {
        // Dead branch
        printf("Unreachable debug message\\n");
    }
    
    printf("Calculated Sum: %d\\n", sum);
    return 0;
}
"""
        }
    },
    "cpp": {
        "matrix_and_dead_branches": {
            "title": "C++: Memory Allocation & Constant Folding",
            "description": "Unused arrays, constant folding, and redundant operations.",
            "code": """#include <iostream>

int main() {
    // Unnecessary memory footprint
    int backup_storage[1000];
    int unused_temp_flag = 0;
    double unreferenced_scale = 3.14159;
    
    // Constant folding
    const int batch_count = 50 * 20;
    const int timeout_ms = 1000 * 60 * 5;
    
    long long accumulator = 0;
    int limit = 20000;
    
    for (int k = 0; k < limit; ++k) {
        int redundant = k + 0;
        accumulator += (redundant * 2);
    }
    
    std::cout << "Accumulator: " << accumulator << std::endl;
    std::cout << "Batch Count: " << batch_count << std::endl;
    
    return 0;
    
    // Dead code
    std::cout << "Unreachable code" << std::endl;
}
"""
        }
    },
    "python": {
        "inefficient_processing": {
            "title": "Python: Memory Waste, Dead Code & Constants",
            "description": "Unused lists, unreferenced variables, compile-time constants, and dead branch.",
            "code": """def process_data():
    # Unused variables allocating memory
    unused_buffer = [0] * 5000
    temp_cache_id = 9999
    unused_flag = "DEBUG_MODE_ACTIVE"
    
    # Constant folding opportunities
    seconds_in_year = 365 * 24 * 60 * 60
    initial_offset = 10 + 20 * 5
    
    # Active computation
    total_score = 0
    items_count = 50000
    
    for i in range(items_count):
        # Identity operations and calculations
        val = i + 0
        total_score += val * 2
    
    # Dead code branch
    if False:
        print("This debug log is completely dead code")
        dead_var = 12345
        
    print(f"Total Score: {total_score}")
    print(f"Seconds in Year: {seconds_in_year}")
    return total_score

if __name__ == "__main__":
    process_data()
"""
        },
        "math_and_repeated_ops": {
            "title": "Python: Repeated Subexpressions & Redundant Ops",
            "description": "Demonstrates repeated calculations and unused variables in loop algorithms.",
            "code": """def calculate_metrics():
    unused_alpha = 1.414
    unused_beta = 2.718
    large_unused_list = list(range(1000))
    
    width = 120
    height = 80
    
    # Constant evaluation
    aspect_ratio_scaled = 1920 / 1080
    
    total = 0
    for step in range(25000):
        # Repeated subexpression (width * height)
        area = width * height
        total += area + (step * 1)
        
    print(f"Metrics total: {total}")
    return total

if __name__ == "__main__":
    calculate_metrics()
"""
        }
    }
}
