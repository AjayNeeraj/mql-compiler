# executor.py — IR Executor for MQL
# Phase 6: Walks optimized IR, applies each operation to in-memory CSV data.
# Prints formatted tabular output to terminal.

import csv
import operator

from ir import IRLoad, IRFilter, IRProject, IRSort, IRPrint

RELOP_MAP = {
    '>':  operator.gt,
    '<':  operator.lt,
    '=':  operator.eq,
    '>=': operator.ge,
    '<=': operator.le,
    '!=': operator.ne,
}


class ExecutorError(Exception):
    pass


class Executor:
    def __init__(self, ir_list):
        self.ir_list        = ir_list
        self.data           = []      # list of dicts (one per CSV row)
        self.headers        = []      # original CSV headers
        self.active_columns = []      # columns to display at PRINT time

    def execute(self):
        for op in self.ir_list:
            if   isinstance(op, IRLoad):    self._exec_load(op)
            elif isinstance(op, IRFilter):  self._exec_filter(op)
            elif isinstance(op, IRProject): self._exec_project(op)
            elif isinstance(op, IRSort):    self._exec_sort(op)
            elif isinstance(op, IRPrint):   self._exec_print()

    # ── operations ────────────────────────────────────────────────────────────

    def _exec_load(self, op):
        try:
            with open(op.filename, 'r') as f:
                reader       = csv.DictReader(f)
                self.headers = [h.strip() for h in reader.fieldnames]
                self.data    = [
                    {k.strip(): v.strip() for k, v in row.items()}
                    for row in reader
                ]
            self.active_columns = list(self.headers)
        except FileNotFoundError:
            raise ExecutorError(f'File not found: {op.filename}')

    def _exec_filter(self, op):
        col      = op.column
        fn       = RELOP_MAP[op.relop]
        expected = op.value

        def matches(row):
            cell = row.get(col, '')
            try:
                return fn(float(cell), float(expected))
            except (ValueError, TypeError):
                return fn(str(cell), str(expected))

        self.data = [row for row in self.data if matches(row)]

    def _exec_project(self, op):
        if op.columns == ['*']:
            return
        # active_columns = user-requested columns only (excludes helper cols)
        user_cols = [c for c in op.columns if c in self.headers]
        self.active_columns = user_cols
        self.data = [
            {col: row[col] for col in op.columns if col in row}
            for row in self.data
        ]

    def _exec_sort(self, op):
        col     = op.column
        reverse = (op.order == 'DESC')

        def key(row):
            val = row.get(col, '')
            try:
                return (0, float(val))
            except (ValueError, TypeError):
                return (1, str(val))

        self.data.sort(key=key, reverse=reverse)

    def _exec_print(self):
        if not self.data:
            print("(no results)")
            return

        cols = self.active_columns
        widths = {
            col: max(len(col), max((len(str(row.get(col, ''))) for row in self.data), default=0))
            for col in cols
        }

        header = '  '.join(col.ljust(widths[col]) for col in cols)
        sep    = '  '.join('-' * widths[col]      for col in cols)
        print(header)
        print(sep)
        for row in self.data:
            print('  '.join(str(row.get(col, '')).ljust(widths[col]) for col in cols))
        print(f'\n({len(self.data)} row(s))')