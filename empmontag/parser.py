"""Parser for Empmontag 0.1."""
from .lexer import tokenize

class ParseError(Exception): pass

class Parser:
    PRECEDENCE = {"OR":1, "AND":2, "==":3, "!=":3, "<":4, "<=":4, ">":4, ">=":4, "+":5, "-":5, "*":6, "/":6, "%":6}
    def __init__(self, source):
        self.tokens, self.i = tokenize(source), 0
    def current(self): return self.tokens[self.i]
    def check(self, *kinds): return self.current().kind in kinds
    def advance(self):
        t = self.current()
        if t.kind != "EOF": self.i += 1
        return t
    def match(self, *kinds):
        if self.check(*kinds): return self.advance()
        return None
    def expect(self, kind, message=None):
        if self.check(kind): return self.advance()
        t = self.current()
        raise ParseError(message or f"Expected {kind}, got {t.kind} at {t.line}:{t.column}")
    def separators(self):
        while self.match("NEWLINE"): pass
    def parse(self):
        body = []
        self.separators()
        while not self.check("EOF"):
            body.append(self.statement())
            if not self.check("EOF", "}"):
                self.expect("NEWLINE", "Expected end of statement")
                self.separators()
        return ("program", body)
    def statement(self):
        if self.match("LET"): return self.variable(False)
        if self.match("CONST"): return self.variable(True)
        if self.match("FN"): return self.function()
        if self.match("RETURN"):
            value = None if self.check("NEWLINE", "}", "EOF") else self.expression()
            return ("return", value)
        if self.match("IF"):
            cond, yes = self.expression(), self.block()
            no = None
            # Allow the else branch on the same line or the following line.
            self.separators()
            if self.match("ELSE"):
                self.separators()
                no = self.block() if self.check("{") else self.statement()
            return ("if", cond, yes, no)
        if self.match("WHILE"): return ("while", self.expression(), self.block())
        if self.match("FOR"):
            name = self.expect("IDENT", "Expected loop variable").value
            self.expect("IN", "Expected 'in' after loop variable")
            return ("for", name, self.expression(), self.block())
        if self.check("{"): return self.block()
        expr = self.expression()
        if self.match("="):
            if expr[0] != "variable": raise ParseError("Assignment target must be a variable")
            return ("assign", expr[1], self.expression())
        return ("expression", expr)
    def variable(self, constant):
        name = self.expect("IDENT", "Expected variable name").value
        self.expect("=", "Expected '=' after variable name")
        return ("declare", name, self.expression(), constant)
    def function(self):
        name = self.expect("IDENT", "Expected function name").value
        self.expect("("); params = []
        if not self.check(")"):
            params.append(self.expect("IDENT").value)
            while self.match(","): params.append(self.expect("IDENT").value)
        self.expect(")")
        return ("function", name, params, self.block())
    def block(self):
        self.expect("{"); body = []; self.separators()
        while not self.check("}", "EOF"):
            body.append(self.statement())
            if not self.check("}"):
                self.expect("NEWLINE", "Expected newline between statements")
                self.separators()
        self.expect("}")
        return ("block", body)
    def expression(self, min_prec=0):
        left = self.prefix()
        while self.PRECEDENCE.get(self.current().kind, -1) >= min_prec:
            op = self.advance().kind
            right = self.expression(self.PRECEDENCE[op] + 1)
            left = ("binary", op, left, right)
        return left
    def prefix(self):
        if self.match("NUMBER", "STRING"):
            return ("literal", self.tokens[self.i-1].value)
        if self.match("TRUE"): return ("literal", True)
        if self.match("FALSE"): return ("literal", False)
        if self.match("NULL"): return ("literal", None)
        if self.match("-", "!", "NOT"):
            return ("unary", self.tokens[self.i-1].kind, self.expression(7))
        if self.match("["):
            items = []
            if not self.check("]"):
                items.append(self.expression())
                while self.match(","):
                    if self.check("]"): break
                    items.append(self.expression())
            self.expect("]")
            return self.postfix(("array", items))
        if self.match("("):
            expr = self.expression(); self.expect(")")
            return self.postfix(expr)
        if self.match("IDENT"):
            return self.postfix(("variable", self.tokens[self.i-1].value))
        t = self.current()
        raise ParseError(f"Expected expression at {t.line}:{t.column}")
    def postfix(self, expr):
        while True:
            if self.match("("):
                args = []
                if not self.check(")"):
                    args.append(self.expression())
                    while self.match(","): args.append(self.expression())
                self.expect(")")
                expr = ("call", expr, args)
            elif self.match("["):
                index = self.expression(); self.expect("]")
                expr = ("index", expr, index)
            else: break
        return expr

def parse(source): return Parser(source).parse()
