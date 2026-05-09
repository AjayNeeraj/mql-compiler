# semantic.py — Semantic Analyzer for MQL
# Phase 3: Validates the AST against the real CSV schema.
# Builds the symbol table, infers column types, enforces type rules.

import csv


class SemanticError(Exception):
    pass


# ── Symbol Table ──────────────────────────────────────────────────────────────

class SymbolTable:
    def __init__(self):
        self.entries = {}   # col_name → dict

    def declare(self, name, typ, source, line_declared):
        self.entries[name] = {
            'type':          typ,
            'scope':         'global',
            'source':        source,
            'referenced':    False,
            'line_declared': line_declared,
            'line_used':     None,
        }

    def lookup(self, name):
        return self.entries.get(name)

    def mark_used(self, name, line):
        if name in self.entries:
            self.entries[name]['referenced'] = True
            self.entries[name]['line_used']  = line

    def display(self):
        print(f"\n{'='*75}")
        print(f"{'SYMBOL TABLE':^75}")
        print(f"{'='*75}")
        print(f"{'Name':<20} {'Type':<10} {'Scope':<10} {'Source':<20} {'Ref':<5} {'Decl':<6} {'Used'}")
        print('-' * 75)
        for name, e in self.entries.items():
            print(
                f"{name:<20} {e['type']:<10} {e['scope']:<10} {e['source']:<20} "
                f"{'YES' if e['referenced'] else 'NO':<5} "
                f"{str(e['line_declared']):<6} "
                f"{e['line_used'] or '-'}"
            )
        print(f"{'='*75}\n")


# ── Type inference ────────────────────────────────────────────────────────────

def infer_type(value: str) -> str:
    """Scan a raw CSV string value → 'NUMERIC' or 'STRING'."""
    try:
        float(value)
        return 'NUMERIC'
    except (ValueError, TypeError):
        return 'STRING'


# ── Semantic Analyzer ─────────────────────────────────────────────────────────

class SemanticAnalyzer:
    def __init__(self, ast):
        self.ast          = ast
        self.symbol_table = SymbolTable()
        self.loaded_file  = None

    def analyze(self):
        for stmt in self.ast.statements:
            self._check(stmt)
        return self.symbol_table

    def _check(self, stmt):
        from parser import LoadNode, SelectNode, WhereNode, SortNode, PrintNode
        if   isinstance(stmt, LoadNode):   self._check_load(stmt)
        elif isinstance(stmt, SelectNode): self._check_select(stmt)
        elif isinstance(stmt, WhereNode):  self._check_where(stmt)
        elif isinstance(stmt, SortNode):   self._check_sort(stmt)
        elif isinstance(stmt, PrintNode):  pass   # nothing to validate

    def _check_load(self, stmt):
        try:
            with open(stmt.filename, 'r') as f:
                reader   = csv.reader(f)
                headers  = next(reader)
                first_row = next(reader, None)
        except FileNotFoundError:
            raise SemanticError(
                f'SemanticError — Line {stmt.line}: '
                f'file "{stmt.filename}" not found'
            )
        except StopIteration:
            raise SemanticError(
                f'SemanticError — Line {stmt.line}: '
                f'"{stmt.filename}" is empty'
            )

        self.loaded_file = stmt.filename
        headers = [h.strip() for h in headers]

        for i, col in enumerate(headers):
            if first_row and i < len(first_row):
                typ = infer_type(first_row[i].strip())
            else:
                typ = 'UNKNOWN'
            self.symbol_table.declare(col, typ, stmt.filename, stmt.line)

    def _require_loaded(self, line):
        if not self.loaded_file:
            raise SemanticError(
                f'SemanticError — Line {line}: statement before LOAD'
            )

    def _require_column(self, col, line):
        entry = self.symbol_table.lookup(col)
        if not entry:
            raise SemanticError(
                f'SemanticError — Line {line}: '
                f'column "{col}" does not exist in {self.loaded_file}'
            )
        return entry

    def _check_select(self, stmt):
        self._require_loaded(stmt.line)
        if stmt.columns == ['*']:
            return
        for col in stmt.columns:
            self._require_column(col, stmt.line)
            self.symbol_table.mark_used(col, stmt.line)

    def _check_where(self, stmt):
        self._require_loaded(stmt.line)
        entry = self._require_column(stmt.column, stmt.line)
        self.symbol_table.mark_used(stmt.column, stmt.line)

        # type-check: value type must match column type
        val_type = 'NUMERIC' if isinstance(stmt.value, (int, float)) else 'STRING'
        if entry['type'] == 'NUMERIC' and val_type == 'STRING':
            raise SemanticError(
                f'SemanticError — Line {stmt.line}: '
                f'cannot compare NUMERIC column "{stmt.column}" with STRING value'
            )
        if entry['type'] == 'STRING' and val_type == 'NUMERIC':
            raise SemanticError(
                f'SemanticError — Line {stmt.line}: '
                f'cannot compare STRING column "{stmt.column}" with NUMERIC value'
            )

    def _check_sort(self, stmt):
        self._require_loaded(stmt.line)
        self._require_column(stmt.column, stmt.line)
        self.symbol_table.mark_used(stmt.column, stmt.line)