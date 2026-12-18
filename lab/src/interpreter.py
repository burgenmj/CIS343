import json

from expr import ExprVisitor, Variable
from stmt import StmtVisitor
from tokens import TokenType as TT

# --- start AI code ---
from fractions import Fraction
# --- end AI code ---

from errors import EezeeRuntimeError, BreakSignal
from enviroment import Enviroment

from errors import GiveSignal
# --- start AI code ---
import re
from functions import EezeeFunction, NativeFunction, native_functions
# --- end AI code ---

def conv_string(value, quote=False):
    match value:
        case None:
            return "null"
        case True:
            return "true" 
        case False:
            return "false"
    
    if isinstance(value, str):
        # --- start AI code ---
        return json.dumps(value) if quote else value
        # --- end AI code ---
    
    if isinstance(value, list):
        return "[" + ", ".join(conv_string(v, True) for v in value) + "]"
    
    return str(value)

def operand_text(value):
    # --- start AI code ---
    if isinstance(value, Fraction) and value.denominator != 1: 
    # --- end AI code ---
        return f"({value})"
    
    return conv_string(value, True)


class Interpreter(ExprVisitor, StmtVisitor): 
    def __init__(self):
        self.steps = []
        self.results = {}
        self.tracing = False
        
        self.enviroment = Enviroment()
        
        for native in native_functions():
            self.enviroment.values[native.name] = native
        
    def interpret(self, expr):
        self.steps = []
        self.results = {}
        self.tracing = True
        
        return self.evaluate(expr) 
    
    def interpret_program(self, statements):
        self.tracing = False
        
        for statement in statements:
            statement.accept(self)
            
    def evaluate(self, expr):
        # --- start AI code ---
        value = expr.accept(self)
        self.results[id(expr)] = value
        # --- end AI code ---
        
        return value
    
    # helpers
    # --- start AI code ---
    def _number(self, token, value):
        if isinstance(value, bool):
            return Fraction(int(value))
        if isinstance(value, Fraction):
            return value
        raise EezeeRuntimeError(token, "Operands must be numbers (true and false count as 1 and 0).")
    # --- end AI code ---
    
    def _truthy(self, value):
        if value is None:
            return False
        
        if isinstance(value, bool):
            return value 
        
        if isinstance(value, Fraction):
            return value != 0
        
        if isinstance(value, (EezeeFunction, NativeFunction)):
            return True 
        
        return len(value) > 0
    
    def _equal(self, a, b):
        # --- start AI code ---
        if isinstance(a, (bool, Fraction)) and isinstance(b, (bool, Fraction)):
            return Fraction(a) == Fraction(b)
        # --- end AI code ---
        
        return a == b
    
    def _step(self, text):
        if self.tracing:
            self.steps.append(text)
        
    def _unsupported(self, token, message):
          raise EezeeRuntimeError(token, f"{message} not supported yet.") 
    
    # visitors
    def visit_literal_expr(self, expr):
        value = expr.value
        
        # --- start AI code ---
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return Fraction(str(value))
        # --- end AI code ---
        
        return value
    
    def visit_grouping_expr(self, expr):
        return self.evaluate(expr.expression) 
    
    def visit_unary_expr(self, expr):
        right = self.evaluate(expr.right)
        op = expr.operator
        
        if op.type == TT.MINUS: 
            result = -self._number(op, right)
        else:
            result = not self._truthy(right)
            
        # --- start AI code ---
        spacer = " " if op.lexeme.isalpha() else ""
        self._step(f"{op.lexeme}{spacer}{operand_text(right)} = {conv_string(result, True)}")
        # --- end AI code ---
        
        return result
    
    def visit_binary_expr(self, expr):
        left = self.evaluate(expr.left) 
        right = self.evaluate(expr.right)
        op = expr.operator
        kind = op.type
        
        if kind == TT.EQUAL_EQUAL:
            result = self._equal(left, right) 
        elif kind == TT.BANG_EQUAL:
            result = not self._equal(left, right)
        elif kind == TT.PLUS and isinstance(left, str) and isinstance(right, str): 
            result = left + right
        else:
            a = self._number(op, left)
            b = self._number(op, right)
            
            match kind:
                case TT.PLUS:
                    result = a + b
                case TT.MINUS:
                    result = a - b
                case TT.STAR:
                    result = a * b 
                case TT.SLASH:
                    if b == 0:
                        raise EezeeRuntimeError(op, "Division by zero.") 
                    
                    result = a / b 
                case TT.PERCENT:
                    if b == 0:
                        raise EezeeRuntimeError(op, "Modulo by zero.")
                    
                    result = a % b
                case TT.GREATER:
                    result = a > b
                case TT.GREATER_EQUAL: 
                    result = a >= b
                case TT.LESS:
                    result = a < b
                case TT.LESS_EQUAL:
                    result = a <= b
                case _:
                    raise EezeeRuntimeError(op, f"Unsupported binary operator '{op.lexeme}'.")
            
        # --- start AI code ---        
        self._step(f"{operand_text(left)} {op.lexeme} {operand_text(right)} = {conv_string(result, True)}")
        # --- end AI code ---
        
        return result 
    
    def visit_logical_expr(self, expr):
        left = self.evaluate(expr.left)
        op = expr.operator
        
        skip = self._truthy(left) if op.type == TT.OR else not self._truthy(left)
        
        if skip:
            self._step(f"{operand_text(left)} {op.lexeme} (right side skipped) = {conv_string(left, True)}")
            return left 
        
        right = self.evaluate(expr.right)
        self._step(f"{operand_text(left)} {op.lexeme} {operand_text(right)} = {conv_string(right, True)}")
        return right
    
    def visit_list_literal_expr(self, expr):
        return [self.evaluate(element) for element in expr.elements]
    
    def visit_variable_expr(self, expr):
        return self.enviroment.get(expr.name)

    def visit_assign_expr(self, expr):
        value = self.evaluate(expr.value)
        self.enviroment.assign(expr.name, value)
        
        # --- start AI code ---
        self._step(f"{expr.name.lexeme} = {conv_string(value, True)}")
        # --- end AI code ---
        
        return value

    
    def visit_postfix_expr(self, expr):
        if not isinstance(expr.target, Variable):
            self._unsupported(expr.operator, "Postfix operators on list elements are")

        old = self.evaluate(expr.target)
        number = self._number(expr.operator, old)
        # --- start AI code ---
        new = number + 1 if expr.operator.type == TT.PLUS_PLUS else number - 1
        self.enviroment.assign(expr.target.name, new)
        # --- end AI code ---
        
        return old

    # --- start AI code ---
    def visit_call_expr(self, expr):
        callee = self.evaluate(expr.callee)
        arguments = [self.evaluate(argument) for argument in expr.arguments]

        if not isinstance(callee, (EezeeFunction, NativeFunction)):
            raise EezeeRuntimeError(expr.paren, "Can only call functions.")

        if len(arguments) != callee.arity():
            raise EezeeRuntimeError(expr.paren, f"Expected {callee.arity()} arguments but got {len(arguments)}.")

        return callee.call(self, arguments)

    def visit_read_expr(self, expr):
        try:
            line = input().strip()
        except EOFError:
            return None

        if re.fullmatch(r"[+-]?\d+(\.\d+)?([eE][+-]?\d+)?", line):
            return Fraction(line)
        if len(line) >= 2 and line[0] == '"' and line[-1] == '"':
            return line[1:-1]
        return {"true": True, "false": False, "null": None}.get(line, line)

    def visit_index_expr(self, expr):
        self._unsupported(expr.bracket, "Indexing is")
    # --- end AI code ---
        
    def visit_expression_stmt(self, stmt):
        self.evaluate(stmt.expression)
        
    def visit_print_stmt(self, stmt):
        print(conv_string(self.evaluate(stmt.expression)))
        
    def visit_var_stmt(self, stmt):
        # --- start AI code ---
        value = None if stmt.initializer is None else self.evaluate(stmt.initializer)
        self.enviroment.define(stmt.name, value)
        # --- end AI code ---
        
    def visit_block_stmt(self, stmt):
        self.execute_block(stmt.statements, Enviroment(self.enviroment))
        
    def execute_block(self, statements, enviroment):
        prev = self.enviroment
        
        try:
            self.enviroment = enviroment
            
            for statement in statements: 
                statement.accept(self)
                
        finally:
            self.enviroment = prev
            
    def visit_if_stmt(self, stmt):
        if self._truthy(self.evaluate(stmt.condition)):
            stmt.then_branch.accept(self)
        elif stmt.else_branch is not None: 
            stmt.else_branch.accept(self)
            
    def visit_while_stmt(self, stmt):
        try:
            while self._truthy(self.evaluate(stmt.condition)):
                stmt.body.accept(self)
        except BreakSignal:
            pass
        
    def visit_break_stmt(self, stmt):
        raise BreakSignal()
    
    # --- start AI code ---
    def visit_function_stmt(self, stmt):
        self.enviroment.define(stmt.name, EezeeFunction(stmt, self.enviroment))

    def visit_give_stmt(self, stmt):
        value = None if stmt.value is None else self.evaluate(stmt.value)
        raise GiveSignal(value)
    # --- end AI code ---