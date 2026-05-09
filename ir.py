# ir.py — Intermediate Representation for MQL
# Phase 4: Converts the validated AST into a flat list of relational algebra ops.
# IR is: LOAD → FILTER → PROJECT → SORT → PRINT

from parser import LoadNode, SelectNode, WhereNode, SortNode, PrintNode


# ── IR Node definitions ───────────────────────────────────────────────────────

class IRLoad:
    def __init__(self, filename):
        self.filename = filename
    def __repr__(self):
        return f'IR_LOAD({self.filename})'

class IRFilter:
    def __init__(self, column, relop, value):
        self.column = column
        self.relop  = relop
        self.value  = value
    def __repr__(self):
        return f'IR_FILTER({self.column} {self.relop} {self.value!r})'

class IRProject:
    def __init__(self, columns):
        self.columns = columns    # ['*'] or list of column names
    def __repr__(self):
        return f'IR_PROJECT({self.columns})'

class IRSort:
    def __init__(self, column, order):
        self.column = column
        self.order  = order
    def __repr__(self):
        return f'IR_SORT({self.column} {self.order})'

class IRPrint:
    def __repr__(self):
        return 'IR_PRINT()'


# ── IR Builder ────────────────────────────────────────────────────────────────

class IRBuilder:
    def __init__(self, ast):
        self.ast = ast

    def build(self):
        ir = []
        for stmt in self.ast.statements:
            if   isinstance(stmt, LoadNode):   ir.append(IRLoad(stmt.filename))
            elif isinstance(stmt, SelectNode): ir.append(IRProject(stmt.columns))
            elif isinstance(stmt, WhereNode):  ir.append(IRFilter(stmt.column, stmt.relop, stmt.value))
            elif isinstance(stmt, SortNode):   ir.append(IRSort(stmt.column, stmt.order))
            elif isinstance(stmt, PrintNode):  ir.append(IRPrint())
        return ir

    @staticmethod
    def display(ir_list):
        print(f"\n{'='*45}")
        print(f"{'INTERMEDIATE REPRESENTATION':^45}")
        print(f"{'='*45}")
        for i, op in enumerate(ir_list):
            print(f'  {i+1}. {op}')
        print(f"{'='*45}\n")