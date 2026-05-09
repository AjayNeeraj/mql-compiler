# lexer.py — Lexical Analyzer for MQL
# Phase 1: Converts raw source text into a flat list of tokens.
# Implements the combined DFA: branches on first character, accepts into named token types.

class TokenType:
    LOAD       = 'LOAD'
    SELECT     = 'SELECT'
    WHERE      = 'WHERE'
    SORT       = 'SORT'
    BY         = 'BY'
    PRINT      = 'PRINT'
    ASC        = 'ASC'
    DESC       = 'DESC'
    STAR       = 'STAR'
    COMMA      = 'COMMA'
    RELOP      = 'RELOP'
    NUMBER     = 'NUMBER'
    STRING_LIT = 'STRING_LIT'
    FILENAME   = 'FILENAME'
    IDENTIFIER = 'IDENTIFIER'
    EOF        = 'EOF'

KEYWORDS = {'LOAD', 'SELECT', 'WHERE', 'SORT', 'BY', 'PRINT', 'ASC', 'DESC'}


class Token:
    def __init__(self, type_, value, line, col):
        self.type  = type_
        self.value = value
        self.line  = line
        self.col   = col

    def __repr__(self):
        return f'Token({self.type}, {self.value!r}, line={self.line}, col={self.col})'


class LexerError(Exception):
    pass


class Lexer:
    def __init__(self, source):
        self.source = source
        self.pos    = 0
        self.line   = 1
        self.col    = 1
        self.tokens = []

    # ── helpers ──────────────────────────────────────────────────────────────

    def error(self, msg):
        raise LexerError(f'LexerError — Line {self.line}, Col {self.col}: {msg}')

    def peek(self):
        return self.source[self.pos] if self.pos < len(self.source) else None

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def skip_whitespace(self):
        while self.peek() in (' ', '\t', '\r', '\n'):
            self.advance()

    # ── DFA branches ─────────────────────────────────────────────────────────

    def read_word(self):
        """DFA branch: letter/underscore → keyword or identifier or filename."""
        start_line, start_col = self.line, self.col
        word = ''
        while self.peek() and (self.peek().isalnum() or self.peek() in ('_', '.')):
            word += self.advance()
        # filename check: contains dot and ends with .csv
        if '.' in word and word.endswith('.csv'):
            return Token(TokenType.FILENAME, word, start_line, start_col)
        # keyword check
        upper = word.upper()
        if upper in KEYWORDS:
            return Token(upper, upper, start_line, start_col)
        return Token(TokenType.IDENTIFIER, word, start_line, start_col)

    def read_number(self):
        """DFA branch: digit → integer or float."""
        start_line, start_col = self.line, self.col
        num = ''
        while self.peek() and self.peek().isdigit():
            num += self.advance()
        if self.peek() == '.':
            num += self.advance()
            if not self.peek() or not self.peek().isdigit():
                self.error("Expected digit after decimal point")
            while self.peek() and self.peek().isdigit():
                num += self.advance()
            return Token(TokenType.NUMBER, float(num), start_line, start_col)
        return Token(TokenType.NUMBER, int(num), start_line, start_col)

    def read_string(self):
        """DFA branch: quote → string literal."""
        start_line, start_col = self.line, self.col
        self.advance()          # consume opening "
        s = ''
        while self.peek() and self.peek() != '"':
            s += self.advance()
        if not self.peek():
            self.error("Unterminated string literal")
        self.advance()          # consume closing "
        return Token(TokenType.STRING_LIT, s, start_line, start_col)

    def read_relop(self):
        """DFA branch: > < = ! → relational operator."""
        start_line, start_col = self.line, self.col
        ch = self.advance()
        if ch == '=':
            return Token(TokenType.RELOP, '=', start_line, start_col)
        if ch == '!':
            if self.peek() == '=':
                self.advance()
                return Token(TokenType.RELOP, '!=', start_line, start_col)
            self.error("Expected '=' after '!'")
        if ch == '>':
            if self.peek() == '=':
                self.advance()
                return Token(TokenType.RELOP, '>=', start_line, start_col)
            return Token(TokenType.RELOP, '>', start_line, start_col)
        if ch == '<':
            if self.peek() == '=':
                self.advance()
                return Token(TokenType.RELOP, '<=', start_line, start_col)
            return Token(TokenType.RELOP, '<', start_line, start_col)

    # ── main tokenizer ────────────────────────────────────────────────────────

    def tokenize(self):
        while self.pos < len(self.source):
            self.skip_whitespace()
            if self.pos >= len(self.source):
                break

            ch = self.peek()
            start_line, start_col = self.line, self.col

            if ch.isalpha() or ch == '_':
                self.tokens.append(self.read_word())
            elif ch.isdigit():
                self.tokens.append(self.read_number())
            elif ch == '"':
                self.tokens.append(self.read_string())
            elif ch in ('>', '<', '=', '!'):
                self.tokens.append(self.read_relop())
            elif ch == '*':
                self.advance()
                self.tokens.append(Token(TokenType.STAR, '*', start_line, start_col))
            elif ch == ',':
                self.advance()
                self.tokens.append(Token(TokenType.COMMA, ',', start_line, start_col))
            else:
                self.error(f"Unexpected character '{ch}'")

        self.tokens.append(Token(TokenType.EOF, None, self.line, self.col))
        return self.tokens