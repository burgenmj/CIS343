import json

from expr import ExprVisitor, Binary, Unary, Grouping, Literal 
from tokens import Token, TokenType

class AstPrinter(ExprVisitor):
    def print(self, expr):
        return expr.accept(self)
    
    def visit_literal_expr(self, expr):
        v = expr.value
        
        if v is None:
            return "null" 
        
        if v is True:
            return "true"
        
        if v is False:
            return "false"
        
        if isinstance(v, str): 
            # --- start AI code ---
            return json.dumps(v)
            # --- end AI code ---
        
        return str(v)
    
    def visit_variable_expr(self, expr):
        return expr.name.lexeme
    
    def visit_grouping_expr(self, expr):
        return self.par("group", expr.expression)
    
    def visit_unary_expr(self, expr):
        return self.par(expr.operator.lexeme, expr.right)
    
    def visit_binary_expr(self, expr):
        return self.par(expr.operator.lexeme, expr.left, expr.right)
    
    def visit_logical_expr(self, expr):
        return self.par(expr.operator.lexeme, expr.left, expr.right)
    
    def visit_postfix_expr(self, expr): 
        return self.par("post" + expr.operator.lexeme, expr.target)
    
    def visit_call_expr(self, expr):
        # --- start AI code ---
        return self.par("call", expr.callee, *expr.arguments)
        # --- end AI code ---
    
    def visit_read_expr(self, expr): # use expr?
        return self.par("read")
    
    def visit_list_literal_expr(self, expr):
        return self.par("list", *expr.elements)
    
    def visit_index_expr(self, expr):
        return self.par("index", expr.collection, expr.index)
    
    def visit_assign_expr(self, expr):
        return self.par("assign", expr.name.lexeme, expr.value)
    
    def par(self, name, *parts):
        out = "(" + name
        
        for p in parts:
            if isinstance(p, str):
                out += " " + p
            else:
                out += " " + p.accept(self)
        
        return out + ")"
    
def main():
    expression = Binary(
        Unary(Token(TokenType.MINUS, "-", None, 1), Literal(123)),
        Token(TokenType.STAR, "*", None, 1),
        Grouping(Literal(45.67)),
    )
    
    print(AstPrinter().print(expression))
    
if __name__ == "__main__": 
    main()