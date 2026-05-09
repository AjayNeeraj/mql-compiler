# parser.py — Recursive Descent Parser for MQL
# Phase 2: Consumes token list, produces an AST.
# One function per grammar non-terminal — maps directly to the CFG.

from lexer import TokenType


class ParseError(Exception):
    pass


# ── AST Node definitions ──────────────────────────────────────────────────────

class ProgramNode:
    def __init__(self, statements):
        self.statements = statements   # list of statement nodes

class LoadNode:
    def __init__(self, filename, line):
        self.filename = filename
        self.line     = line

class SelectNode:
    def __init__(self, columns, line):
        self.columns = columns         # ['*']  or  ['name', 'marks', ...]
        self.line    = line

class WhereNode:
    def __init__(self, column, relop, value, line):
        self.column = column
        self.relop  = relop
        self.value  = value            # int | float | str
        self.line   = line

class SortNode:
    def __init__(self, column, order, line):
        self.column = column
        self.order  = order            # 'ASC' | 'DESC'
        self.line   = line

class PrintNode:
    def __init__(self, line):
        self.line = line


# ── Parser ────────────────────────────────────────────────────────────────────

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos    = 0

    # ── helpers ───────────────────────────────────────────────────────────────

    def current(self):
        return self.tokens[self.pos]

    def peek_type(self):
        return self.current().type

    def consume(self, expected_type=None):
        tok = self.current()
        if expected_type and tok.type != expected_type:
            raise ParseError(
                f'ParseError — Line {tok.line}: '
                f'expected {expected_type}, got {tok.type} ({tok.value!r})'
            )
        self.pos += 1
        return tok

    # ── grammar rules ─────────────────────────────────────────────────────────

    def parse(self):
        # program → statement_list
        statements = []
        while self.peek_type() != TokenType.EOF:
            statements.append(self.parse_statement())
        return ProgramNode(statements)

    def parse_statement(self):
        # statement → load | select | where | sort | print
        t = self.peek_type()
        if   t == 'LOAD':   return self.parse_load()
        elif t == 'SELECT': return self.parse_select()
        elif t == 'WHERE':  return self.parse_where()
        elif t == 'SORT':   return self.parse_sort()
        elif t == 'PRINT':  return self.parse_print()
        else:
            tok = self.current()
            raise ParseError(
                f'ParseError — Line {tok.line}: '
                f'unexpected token {tok.type} ({tok.value!r})'
            )

    def parse_load(self):
        # load_stmt → LOAD FILENAME
        tok  = self.consume('LOAD')
        ftok = self.consume(TokenType.FILENAME)
        return LoadNode(ftok.value, tok.line)

    def parse_select(self):
        # select_stmt → SELECT col_list | SELECT *
        tok = self.consume('SELECT')
        if self.peek_type() == TokenType.STAR:
            self.consume(TokenType.STAR)
            return SelectNode(['*'], tok.line)
        return SelectNode(self.parse_col_list(), tok.line)

    def parse_col_list(self):
        # col_list → IDENTIFIER | IDENTIFIER COMMA col_list
        cols = [self.consume(TokenType.IDENTIFIER).value]
        while self.peek_type() == TokenType.COMMA:
            self.consume(TokenType.COMMA)
            cols.append(self.consume(TokenType.IDENTIFIER).value)
        return cols

    def parse_where(self):
        # where_stmt → WHERE IDENTIFIER RELOP value
        tok  = self.consume('WHERE')
        col  = self.consume(TokenType.IDENTIFIER)
        rop  = self.consume(TokenType.RELOP)
        vtok = self.current()
        if vtok.type == TokenType.NUMBER:
            self.consume(TokenType.NUMBER)
            val = vtok.value
        elif vtok.type == TokenType.STRING_LIT:
            self.consume(TokenType.STRING_LIT)
            val = vtok.value
        else:
            raise ParseError(
                f'ParseError — Line {vtok.line}: '
                f'expected NUMBER or STRING_LIT, got {vtok.type}'
            )
        return WhereNode(col.value, rop.value, val, tok.line)

    def parse_sort(self):
        # sort_stmt → SORT BY IDENTIFIER order
        tok = self.consume('SORT')
        self.consume('BY')
        col = self.consume(TokenType.IDENTIFIER)
        otok = self.current()
        if otok.type not in ('ASC', 'DESC'):
            raise ParseError(
                f'ParseError — Line {otok.line}: expected ASC or DESC, got {otok.type}'
            )
        self.consume(otok.type)
        return SortNode(col.value, otok.value, tok.line)

    def parse_print(self):
        # print_stmt → PRINT
        tok = self.consume('PRINT')
        return PrintNode(tok.line)