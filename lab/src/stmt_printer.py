from stmt import StmtVisitor
from ast_printer import AstPrinter

class StmtPrinter(StmtVisitor):
    def print(self, stmt):
        return stmt.accept(self)
    
    def visit_expression_stmt(self, stmt):
        return f"(expression {AstPrinter().print(stmt.expression)})"
    
    def visit_print_stmt(self, stmt):
        return f"(print {AstPrinter().print(stmt.expression)})"