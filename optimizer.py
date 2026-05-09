# optimizer.py — Query Optimizer for MQL
# Phase 5: Applies two optimizations to the IR list:
#   1. Filter Pushdown  — move FILTER before PROJECT and SORT
#   2. Dead Column Elim — ensure sort/filter columns survive projection

from ir import IRLoad, IRFilter, IRProject, IRSort, IRPrint


class Optimizer:
    def __init__(self, ir_list):
        self.ir_list = ir_list

    def optimize(self):
        ir = list(self.ir_list)
        ir = self._filter_pushdown(ir)
        ir = self._dead_column_elimination(ir)
        return ir

    def _filter_pushdown(self, ir):
        """
        Reorder ops to: LOAD → FILTER → PROJECT → SORT → PRINT
        This means filtering happens on full rows before projection narrows columns.
        """
        load_ops    = [op for op in ir if isinstance(op, IRLoad)]
        filter_ops  = [op for op in ir if isinstance(op, IRFilter)]
        project_ops = [op for op in ir if isinstance(op, IRProject)]
        sort_ops    = [op for op in ir if isinstance(op, IRSort)]
        print_ops   = [op for op in ir if isinstance(op, IRPrint)]
        return load_ops + filter_ops + project_ops + sort_ops + print_ops

    def _dead_column_elimination(self, ir):
        """
        If PROJECT lists specific columns, make sure columns needed by
        FILTER and SORT are kept through projection.
        They are added temporarily and not surfaced to the user — executor
        handles final column output based on active_columns.
        """
        project = next((op for op in ir if isinstance(op, IRProject)), None)
        sort_op = next((op for op in ir if isinstance(op, IRSort)),    None)
        flt_op  = next((op for op in ir if isinstance(op, IRFilter)),  None)

        if project and project.columns != ['*']:
            needed = set(project.columns)
            if flt_op and flt_op.column not in needed:
                needed.add(flt_op.column)
            if sort_op and sort_op.column not in needed:
                needed.add(sort_op.column)
            project.columns = list(needed)

        return ir

    @staticmethod
    def display(ir_list):
        print(f"\n{'='*45}")
        print(f"{'OPTIMIZED IR':^45}")
        print(f"{'='*45}")
        for i, op in enumerate(ir_list):
            print(f'  {i+1}. {op}')
        print(f"{'='*45}\n")