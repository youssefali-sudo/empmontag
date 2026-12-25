"""Tree-walk interpreter for the Empmontag 0.1 core."""
from dataclasses import dataclass
from .parser import parse

class RuntimeErrorEmp(Exception): pass
class ReturnSignal(Exception):
    def __init__(self, value): self.value = value

@dataclass
class Cell:
    value: object
    constant: bool = False

class Environment:
    def __init__(self, parent=None): self.parent, self.values = parent, {}
    def define(self, name, value, constant=False):
        if name in self.values: raise RuntimeErrorEmp(f"'{name}' is already defined in this scope")
        self.values[name] = Cell(value, constant)
    def get(self, name):
        if name in self.values: return self.values[name].value
        if self.parent: return self.parent.get(name)
        raise RuntimeErrorEmp(f"Undefined name '{name}'")
    def assign(self, name, value):
        if name in self.values:
            cell = self.values[name]
            if cell.constant: raise RuntimeErrorEmp(f"Cannot reassign constant '{name}'")
            cell.value = value; return
        if self.parent: self.parent.assign(name, value); return
        raise RuntimeErrorEmp(f"Undefined name '{name}'")

@dataclass
class Function:
    name: str
    params: list
    body: tuple
    closure: Environment
    def call(self, runtime, args):
        if len(args) != len(self.params): raise RuntimeErrorEmp(f"{self.name} expects {len(self.params)} argument(s), got {len(args)}")
        env = Environment(self.closure)
        for name, value in zip(self.params, args): env.define(name, value)
        try: runtime.execute(self.body, env)
        except ReturnSignal as signal: return signal.value
        return None

@dataclass
class NativeFunction:
    name: str
    function: object

class Interpreter:
    def __init__(self, output=print):
        self.output, self.globals = output, Environment()
        builtins = {
            "print": self._print, "str": lambda x: self.stringify(x),
            "len": self._length, "type": self._type, "range": self._range,
            "append": self._append, "abs": abs, "min": min, "max": max,
            "int": int, "float": float
        }
        for name, fn in builtins.items(): self.globals.define(name, NativeFunction(name, fn), True)
    def stringify(self, value):
        if value is None: return "null"
        if value is True: return "true"
        if value is False: return "false"
        if isinstance(value, list): return "[" + ", ".join(self.stringify(x) for x in value) + "]"
        return str(value)
    def _print(self, *values):
        self.output(" ".join(self.stringify(v) for v in values)); return None
    def _length(self, value):
        if not isinstance(value, (str, list)): raise RuntimeErrorEmp("len() expects a string or array")
        return len(value)
    def _type(self, value):
        if value is None: return "null"
        if isinstance(value, bool): return "boolean"
        if isinstance(value, (int, float)): return "number"
        if isinstance(value, str): return "string"
        if isinstance(value, list): return "array"
        if isinstance(value, Function): return "function"
        return "native-function"
    def _range(self, *args):
        if not 1 <= len(args) <= 3 or any(isinstance(x, bool) or not isinstance(x, int) for x in args):
            raise RuntimeErrorEmp("range() expects 1 to 3 integer arguments")
        try:
            sequence = range(*args)
            if len(sequence) > 100000: raise RuntimeErrorEmp("range() result exceeds 100000 items")
            return list(sequence)
        except ValueError as exc: raise RuntimeErrorEmp(str(exc)) from exc
        except OverflowError as exc: raise RuntimeErrorEmp("range() result is too large") from exc
    def _append(self, array, value):
        if not isinstance(array, list): raise RuntimeErrorEmp("append() expects an array")
        array.append(value); return array
    def execute(self, node, env=None):
        env = env or self.globals
        kind = node[0]
        if kind == "program":
            for stmt in node[1]: self.execute(stmt, env)
        elif kind == "block":
            scope = Environment(env)
            for stmt in node[1]: self.execute(stmt, scope)
        elif kind == "declare": env.define(node[1], self.evaluate(node[2], env), node[3])
        elif kind == "assign": env.assign(node[1], self.evaluate(node[2], env))
        elif kind == "expression": self.evaluate(node[1], env)
        elif kind == "function": env.define(node[1], Function(node[1], node[2], node[3], env), True)
        elif kind == "return": raise ReturnSignal(None if node[1] is None else self.evaluate(node[1], env))
        elif kind == "if":
            if self.truthy(self.evaluate(node[1], env)): self.execute(node[2], env)
            elif node[3] is not None: self.execute(node[3], env)
        elif kind == "while":
            loops = 0
            while self.truthy(self.evaluate(node[1], env)):
                self.execute(node[2], env); loops += 1
                if loops > 1_000_000: raise RuntimeErrorEmp("Loop safety limit exceeded")
        elif kind == "for":
            iterable = self.evaluate(node[2], env)
            if not isinstance(iterable, (list, str)): raise RuntimeErrorEmp("for loop expects an array or string")
            if len(iterable) > 1_000_000: raise RuntimeErrorEmp("Loop safety limit exceeded")
            for value in iterable:
                scope = Environment(env); scope.define(node[1], value, True)
                self.execute(node[3], scope)
        else: raise RuntimeErrorEmp(f"Unknown statement '{kind}'")
    def evaluate(self, node, env):
        kind = node[0]
        if kind == "literal": return node[1]
        if kind == "variable": return env.get(node[1])
        if kind == "array": return [self.evaluate(item, env) for item in node[1]]
        if kind == "index":
            target, index = self.evaluate(node[1], env), self.evaluate(node[2], env)
            if not isinstance(index, int) or isinstance(index, bool): raise RuntimeErrorEmp("Array index must be an integer")
            if not isinstance(target, (list, str)): raise RuntimeErrorEmp("Only arrays and strings can be indexed")
            try: return target[index]
            except IndexError: raise RuntimeErrorEmp("Index out of range")
        if kind == "unary":
            value = self.evaluate(node[2], env)
            if node[1] == "-": return -self.number(value)
            return not self.truthy(value)
        if kind == "binary":
            op, left = node[1], self.evaluate(node[2], env)
            if op == "AND": return self.truthy(left) and self.truthy(self.evaluate(node[3], env))
            if op == "OR": return self.truthy(left) or self.truthy(self.evaluate(node[3], env))
            right = self.evaluate(node[3], env)
            if op == "+":
                if isinstance(left, str) or isinstance(right, str): return self.stringify(left) + self.stringify(right)
                if isinstance(left, list) and isinstance(right, list): return left + right
                return self.number(left) + self.number(right)
            if op == "-": return self.number(left) - self.number(right)
            if op == "*": return self.number(left) * self.number(right)
            if op == "/":
                if self.number(right) == 0: raise RuntimeErrorEmp("Division by zero")
                return self.number(left) / self.number(right)
            if op == "%":
                if self.number(right) == 0: raise RuntimeErrorEmp("Division by zero")
                return self.number(left) % self.number(right)
            if op == "==": return left == right
            if op == "!=": return left != right
            if op == "<": return left < right
            if op == "<=": return left <= right
            if op == ">": return left > right
            if op == ">=": return left >= right
        if kind == "call":
            callee = self.evaluate(node[1], env)
            args = [self.evaluate(arg, env) for arg in node[2]]
            if isinstance(callee, (Function, NativeFunction)):
                try: return callee.call(self, args) if isinstance(callee, Function) else callee.function(*args)
                except (TypeError, ValueError) as exc: raise RuntimeErrorEmp(str(exc)) from exc
            raise RuntimeErrorEmp("Only functions can be called")
        raise RuntimeErrorEmp(f"Unknown expression '{kind}'")
    def number(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)): raise RuntimeErrorEmp("Expected a number")
        return value
    def truthy(self, value): return not (value is None or value is False or value == 0 or value == "")
    def run(self, source): self.execute(parse(source))

def run(source, output=print): Interpreter(output=output).run(source)
