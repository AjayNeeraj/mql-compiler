# MQL — Mini Query Language Compiler

## Setup
Python 3.8+ required. No external dependencies.

## Usage
python compiler.py tests/test1.mql
python compiler.py tests/test1.mql --debug
python compiler.py --interactive

## File Extensions
Source files use .mql extension.

## Running All Tests
python compiler.py tests/test1.mql
python compiler.py tests/test2.mql
python compiler.py tests/test3.mql
python compiler.py tests/test4.mql
python compiler.py tests/test5.mql   ← should print SemanticError

## Compiler Phases
1. Lexer      → lexer.py
2. Parser     → parser.py
3. Semantic   → semantic.py
4. IR Builder → ir.py
5. Optimizer  → optimizer.py
6. Executor   → executor.py
7. CLI Entry  → compiler.py