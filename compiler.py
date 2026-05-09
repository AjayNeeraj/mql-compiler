#!/usr/bin/env python3
# compiler.py — MQL Compiler Entry Point
# Usage:
#   python compiler.py input.mql
#   python compiler.py input.mql --debug
#   python compiler.py --interactive

import sys
import os

from lexer     import Lexer,            LexerError
from parser    import Parser,           ParseError
from semantic  import SemanticAnalyzer, SemanticError
from ir        import IRBuilder
from optimizer import Optimizer
from executor  import Executor,         ExecutorError


def run(source: str, debug: bool = False):
    print("\n── MQL Compiler ──\n")

    # ── Phase 1: Lexing ───────────────────────────────────────────────────────
    try:
        tokens = Lexer(source).tokenize()
    except LexerError as e:
        print(e); return

    if debug:
        print("TOKEN STREAM")
        print("=" * 45)
        for tok in tokens:
            print(f"  {tok}")
        print()

    # ── Phase 2: Parsing ──────────────────────────────────────────────────────
    try:
        ast = Parser(tokens).parse()
    except ParseError as e:
        print(e); return

    if debug:
        print("AST: parsed successfully\n")

    # ── Phase 3: Semantic Analysis ────────────────────────────────────────────
    try:
        analyzer     = SemanticAnalyzer(ast)
        symbol_table = analyzer.analyze()
    except SemanticError as e:
        print(e); return

    if debug:
        symbol_table.display()

    # ── Phase 4: IR Building ──────────────────────────────────────────────────
    ir = IRBuilder(ast).build()
    if debug:
        IRBuilder.display(ir)

    # ── Phase 5: Optimization ─────────────────────────────────────────────────
    optimized = Optimizer(ir).optimize()
    if debug:
        Optimizer.display(optimized)

    # ── Phase 6: Execution ────────────────────────────────────────────────────
    try:
        Executor(optimized).execute()
    except ExecutorError as e:
        print(f'ExecutionError: {e}')


def repl():
    print("MQL Interactive REPL  (type END to run, exit to quit)\n")
    while True:
        lines = []
        print("mql> ", end='', flush=True)
        while True:
            line = input()
            if line.strip().lower() == 'exit':
                print("Goodbye."); return
            if line.strip().upper() == 'END':
                break
            lines.append(line)
        run('\n'.join(lines))
        print()


def main():
    args = sys.argv[1:]

    if not args:
        print("Usage:")
        print("  python compiler.py input.mql")
        print("  python compiler.py input.mql --debug")
        print("  python compiler.py --interactive")
        return

    if '--interactive' in args:
        repl(); return

    filepath = args[0]
    debug    = '--debug' in args

    if not os.path.exists(filepath):
        print(f'Error: file "{filepath}" not found'); return

    with open(filepath, 'r') as f:
        source = f.read()

    run(source, debug=debug)


if __name__ == '__main__':
    main()