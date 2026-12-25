"""Tokenizer for the Empmontag 0.1 language core."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Token:
    kind: str
    value: object
    line: int
    column: int

KEYWORDS = {"let", "const", "fn", "return", "if", "else", "while", "for", "in", "true", "false", "null", "and", "or", "not"}

class LexError(Exception):
    pass

class Lexer:
    def __init__(self, source):
        self.source, self.i, self.line, self.column = source, 0, 1, 1
        self.tokens = []

    def peek(self, offset=0):
        p = self.i + offset
        return self.source[p] if p < len(self.source) else "\0"

    def advance(self):
        ch = self.peek()
        if ch == "\0": return ch
        self.i += 1
        if ch == "\n": self.line, self.column = self.line + 1, 1
        else: self.column += 1
        return ch

    def emit(self, kind, value, line, column):
        self.tokens.append(Token(kind, value, line, column))

    def string(self, quote, line, column):
        self.advance()
        out = []
        escapes = {"n":"\n", "r":"\r", "t":"\t", "\\":"\\", '"':'"', "'":"'"}
        while self.peek() not in (quote, "\0"):
            ch = self.advance()
            if ch == "\n": raise LexError(f"Unterminated string at {line}:{column}")
            if ch == "\\":
                esc = self.advance()
                if esc not in escapes: raise LexError(f"Unknown escape at {self.line}:{self.column}")
                out.append(escapes[esc])
            else: out.append(ch)
        if self.peek() == "\0": raise LexError(f"Unterminated string at {line}:{column}")
        self.advance()
        self.emit("STRING", "".join(out), line, column)

    def scan(self):
        while self.peek() != "\0":
            ch = self.peek()
            if ch in " \t\r": self.advance(); continue
            if ch == "\n" or ch == ";":
                line, col = self.line, self.column
                self.advance(); self.emit("NEWLINE", "\n", line, col); continue
            if ch == "/" and self.peek(1) == "/":
                while self.peek() not in ("\n", "\0"): self.advance()
                continue
            line, col = self.line, self.column
            if ch in ('"', "'"): self.string(ch, line, col); continue
            if ch.isdigit():
                start = self.i
                while self.peek().isdigit(): self.advance()
                if self.peek() == "." and self.peek(1).isdigit():
                    self.advance()
                    while self.peek().isdigit(): self.advance()
                raw = self.source[start:self.i]
                self.emit("NUMBER", float(raw) if "." in raw else int(raw), line, col); continue
            if ch.isalpha() or ch == "_" or ord(ch) > 127:
                start = self.i
                while self.peek().isalnum() or self.peek() == "_" or ord(self.peek()) > 127: self.advance()
                word = self.source[start:self.i]
                self.emit(word.upper() if word in KEYWORDS else "IDENT", word, line, col); continue
            pair = ch + self.peek(1)
            if pair in ("==", "!=", "<=", ">="):
                self.advance(); self.advance(); self.emit(pair, pair, line, col); continue
            if ch in "+-*/%=<>!(){}[],.":
                self.advance(); self.emit(ch, ch, line, col); continue
            raise LexError(f"Unexpected character {ch!r} at {line}:{col}")
        self.emit("EOF", None, self.line, self.column)
        return self.tokens

def tokenize(source):
    return Lexer(source).scan()
