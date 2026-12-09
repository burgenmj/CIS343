from expr import ExprVisitor
from ast_printer import AstPrinter
# --- start AI code ---
from interpreter import conv_string
# --- end AI code ---

# TREE FORMATTING
TREE_LAST_BRANCH = "`-- "
TREE_MID_BRANCH = "|-- "
TREE_LAST_INDENT = "    "
TREE_MID_INDENT = "|   "


class TreePrinter(ExprVisitor):
    def __init__(self, results=None):
        self.results = results or {}
        
    def render(self, expr):
        lines = []
        self._walk(expr, "", "", lines)
        
        return "\n".join(lines)
        
    def _walk(self, expr, first_prefix, rest_prefix, lines):
        label, children = expr.accept(self)
        
        if children and id(expr) in self.results:
            # --- start AI code ---
            label += f" -> {conv_string(self.results[id(expr)], True)}"
            # --- end AI code ---
        
        lines.append(first_prefix + label)
        
        for i, child in enumerate(children):
            last = i == len(children) - 1
            
            self._walk(
                child, 
                rest_prefix + (TREE_LAST_BRANCH if last else TREE_MID_BRANCH),
                rest_prefix + (TREE_LAST_INDENT if last else TREE_MID_INDENT), 
                lines,
            )

    # visitor methods
    def visit_literal_expr(self, expr):
        # --- start AI code ---
        return f"Literal ({AstPrinter().visit_literal_expr(expr)})", []
        # --- end AI code ---
        
    def visit_variable_expr(self, expr):
        return f"Variable ({expr.name.lexeme})", [] 
    
    def visit_grouping_expr(self, expr):
        return "Grouping", [expr.expression]
    
    def visit_unary_expr(self, expr):
        return f"Unary ({expr.operator.lexeme})", [expr.right] 
    
    def visit_binary_expr(self, expr):
        return f"Binary ({expr.operator.lexeme})", [expr.left, expr.right]
    
    def visit_logical_expr(self, expr):
        return f"Logical ({expr.operator.lexeme})", [expr.left, expr.right] 
    
    def visit_postfix_expr(self, expr): 
        return f"Postfix ({expr.operator.lexeme})", [expr.target]
    
    def visit_call_expr(self, expr):
        return "Call", [expr.callee, *expr.arguments]
    
    def visit_read_expr(self, expr):
        return "Read", []
    
    def visit_list_literal_expr(self, expr):
        return "List", expr.elements
    
    def visit_index_expr(self, expr):
        return "Index", [expr.collection, expr.index]
    
    # --- start AI code ---
    def visit_assign_expr(self, expr):
        return f"Assign ({expr.name.lexeme})", [expr.value]
    # --- end AI code ---