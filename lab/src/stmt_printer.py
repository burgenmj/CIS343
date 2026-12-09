from stmt import StmtVisitor
from ast_printer import AstPrinter

class StmtPrinter(StmtVisitor):
    def print(self, stmt):
        return stmt.accept(self)
    
    def visit_expression_stmt(self, stmt):
        return f"(expression {AstPrinter().print(stmt.expression)})"
    
    def visit_print_stmt(self, stmt):
        return f"(print {AstPrinter().print(stmt.expression)})"
    
    # --- start AI code ---
    def visit_var_stmt(self, stmt):
        if stmt.initializer is None:
            return f"(var {stmt.name.lexeme})"

        return f"(var {stmt.name.lexeme} {AstPrinter().print(stmt.initializer)})"

    def visit_block_stmt(self, stmt):
        return "(block " + " ".join(self.print(s) for s in stmt.statements) + ")"
    # --- end AI code ---