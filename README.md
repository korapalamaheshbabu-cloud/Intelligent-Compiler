# Intelligent Compiler for Memory-Efficient Code Analysis and Performance Enhancement

An automated, intelligent compiler dashboard and optimization engine developed for college capstone projects. The platform accepts source code in **C**, **C++**, and **Python**, identifies lexical tokens and syntax errors, profiles static and dynamic memory consumption, detects unused variables, eliminates dead code and unreachable branches, performs compile-time constant folding, safely benchmarks execution runtime in a sandboxed environment, and generates downloadable academic project PDF reports.

---

## 🚀 Key Features & Modules

### Module 1: Source Code Input Buffer
* **Code Editor**: CodeMirror integration with Dracula dark theme, line numbers, automatic bracket matching, and syntax highlighting.
* **File Upload**: Direct drag-and-drop or file upload supporting `.c`, `.cpp`, `.cc`, `.h`, `.py`, and `.txt` files.
* **Preloaded Presets**: Real-world benchmarks for C, C++, and Python with intentional memory leaks, dead code, and unoptimized expressions.
* **Metadata Parsing**: Immediate line count, non-empty line count, character count, and byte size telemetry.

### Module 2: Lexical & Syntax Diagnostic Engine
* **Token Classification**: Categorizes tokens into Keywords, Identifiers, Operators, Delimiters, Literals, and Comments with exact line and column numbers.
* **Bracket & Delimiter Validation**: Stack-based validator verifying balanced `()`, `{}`, and `[]` while ignoring characters inside string literals and comments.
* **Missing Semicolon Detection**: Real-time detection of missing statement terminators `;` before closing braces or subsequent statements.
* **Compiler Diagnostics**: Integrated MinGW GCC/G++ `-fsyntax-only` diagnostic parsing alongside Python AST parsing.
* **Symbol Table**: Complete symbol table tracking variable identifiers, data types, scoping (global vs function local), declaration line, and usage status.

### Module 3: Memory Footprint & Allocation Profiler
* **Type Sizing**: Architecture-aware byte size calculation for primitive types (`int`, `double`, `float`, `char`, pointers, arrays) and Python data structures.
* **Unused Variable Detection**: Identifies variables declared or initialized with zero subsequent read references.
* **Stack vs. Heap Profiling**: Differentiates stack memory from global static and dynamic heap allocations.
* **Interactive Chart.js Visualizations**:
  * Doughnut chart: Memory distribution by data type
  * Horizontal bar chart: Memory consumption per variable (flagging unused buffers in red)
  * Bar chart: Total memory before vs. after optimization
* **Actionable Recommendations**: Flags oversized arrays and unreferenced variables with estimated byte savings.

### Module 4: Intelligent Code Optimization Engine
* **Dead Code Elimination**: Removes unreachable statements after `return` or `break`, as well as dead constant branches like `if (0)` / `if False:`.
* **Constant Folding**: Evaluates constant arithmetic (e.g. `24 * 60 * 60` ➔ `86400`, `100 + 250 * 2` ➔ `600`) at compile time.
* **Algebraic Identity Reduction**: Simplifies unnecessary CPU operations (`x + 0` ➔ `x`, `x * 1` ➔ `x`, `x - 0` ➔ `x`, `x / 1` ➔ `x`).
* **Unused Variable Removal**: Safely removes unreferenced declarations and allocations with no side-effects.
* **Side-by-Side Diff Viewer**: Split-pane view comparing original and optimized source code side-by-side with line-by-line diff tracking.

### Module 5: Performance Evaluation & Report Generation
* **Sandboxed Execution**: Isolated compilation and execution with strict 3-second watchdog timer to neutralize infinite loops or heavy blocking calls.
* **Resource Monitoring**: Tracks execution runtime (in milliseconds via `time.perf_counter()`) and peak memory RSS (in KB via `psutil`).
* **Comparative Benchmarking**: Multi-iteration benchmark calculating speedup multipliers (e.g. 1.35x faster) and memory reduction percentages.
* **PDF Report Generation**: Built-in ReportLab engine generating downloadable, printable college project documentation complete with metadata, tables, and performance verdict.

---

## 🛠 Technology Stack

* **Frontend**: HTML5, CSS3, JavaScript (ES6+), CodeMirror 5, Chart.js 4, FontAwesome 6.
* **Backend**: Python Flask 3.1, SQLite 3 database.
* **Analysis & Profiling**: Python AST, Regular Expressions, `psutil` memory telemetry, MinGW GCC/G++ 12.2.
* **Reporting**: ReportLab 4.4 PDF engine.

---

## 📂 Project Directory Structure

```
intelligent_compiler/
├── app.py                     # Main Flask server entrypoint & REST API routes
├── config.py                  # Server configuration
├── compiler_database.sqlite   # SQLite database storing analysis history
├── requirements.txt           # Python dependency specification
├── test_compiler.py           # Comprehensive automated unit & integration tests
├── test_api.py                # REST API endpoint verification tests
├── run.bat                    # Windows batch launcher
├── database/
│   ├── __init__.py
│   └── db.py                  # SQLite schema initialization and CRUD helper
├── modules/
│   ├── module1_input/         # File uploads, presets, and code metadata
│   ├── module2_syntax/        # Lexer, bracket validator, C/Python parsers, symbol table
│   ├── module3_memory/        # Type sizing, memory profiler, and chart data generator
│   ├── module4_optimizer/     # Constant folding, dead code elimination, diff viewer
│   └── module5_performance/   # Safe sandbox runner, benchmarking, and PDF generator
├── static/
│   ├── css/
│   │   ├── dashboard.css      # Dark theme, gradients, animations, responsive layout
│   │   └── editor.css         # CodeMirror customization, diff viewer, terminal console
│   └── js/
│       ├── api.js             # REST API client
│       ├── app.js             # Tab navigation, state coordinator, toast notifications
│       ├── editor.js          # CodeMirror controller and preset manager
│       ├── syntax_view.js     # Token explorer, syntax error table, bracket checklist
│       ├── memory_view.js     # Chart.js memory charts and allocation registry
│       ├── optimizer_view.js  # Side-by-side diff viewer and optimization log
│       ├── benchmark_view.js  # Performance charts and program output verification
│       └── reports_view.js    # Report preview and PDF download trigger
└── templates/
    └── index.html             # Single-page developer dashboard with 7 tab views
```

---

## ⚡ Quick Start Guide

### 1. Requirements
Ensure Python 3.9+ and GCC/G++ are installed on your machine.
Verify with:
```bash
python --version
gcc --version
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
From the `intelligent_compiler` directory:
```bash
python app.py
```
Or double-click `run_compiler.bat` from the root folder.

### 4. Access the Dashboard
Open your web browser and navigate to:
```
http://127.0.0.1:5050
```

---

## 🧪 Running the Automated Test Suite

Run the full compiler verification test suite:
```bash
python test_compiler.py
```

Run the REST API endpoint tests:
```bash
python test_api.py
```
All 9 core compiler tests and 8 REST API endpoint tests will execute and confirm 100% test passage.
