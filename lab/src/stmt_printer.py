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
    
    def visit_if_stmt(self, stmt):
        out = f"(if {AstPrinter().print(stmt.condition)} {self.print(stmt.then_branch)}"
        
        if stmt.else_branch is not None:
            out += f" {self.print(stmt.else_branch)}" 
            
        return out + ")"
    
    def visit_while_stmt(self, stmt):
        return f"(while {AstPrinter().print(stmt.condition)} {self.print(stmt.body)})"
    
    def visit_break_stmt(self, stmt): 
        return "(break)"
    
    # --- start AI code ---
    def visit_function_stmt(self, stmt):
        params = " ".join(p.lexeme for p in stmt.params)
        return f"(fn {stmt.name.lexeme} ({params}) {self.print(stmt.body)})"

    def visit_give_stmt(self, stmt):
        if stmt.value is None:
            return "(give)"
        return f"(give {AstPrinter().print(stmt.value)})"
    # --- end AI code ---