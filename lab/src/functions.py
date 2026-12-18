# --- start AI code ---
from fractions import Fraction

from enviroment import Enviroment
from errors import GiveSignal


class NativeFunction:
    def __init__(self, name, arity, fn):
        self.name = name
        self._arity = arity
        self.fn = fn

    def arity(self):
        return self._arity

    def call(self, interpreter, arguments):
        return self.fn(*arguments)

    def __str__(self):
        return f"<native fn {self.name}>"


class EezeeFunction:
    def __init__(self, declaration, closure):
        self.declaration = declaration
        self.closure = closure

    def arity(self):
        return len(self.declaration.params)

    def call(self, interpreter, arguments):
        env = Enviroment(self.closure)

        for param, argument in zip(self.declaration.params, arguments):
            env.define(param, argument)

        try:
            interpreter.execute_block(self.declaration.body.statements, env)
        except GiveSignal as signal:
            return signal.value

        return None

    def __str__(self):
        return f"<fn {self.declaration.name.lexeme}>"


def type_name(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, Fraction):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "list"
    return "function"


def is_int(value):
    return isinstance(value, Fraction) and not isinstance(value, bool) and value.denominator == 1


def native_functions():
    return [
        NativeFunction("typeof", 1, type_name),
        NativeFunction("is_int", 1, is_int),
    ]
# --- end AI code ---