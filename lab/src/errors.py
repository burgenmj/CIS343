class EezeeRuntimeError(Exception):
    def __init__(self, token, message): 
        # --- start AI code ---
        super().__init__(message)
        # --- end AI code ---
        self.token = token
        self.message = message
        
    def __str__(self):
        t = self.token
        # --- start AI code ---
        loc = f"line {t.line}" if t.column is None else f"line {t.line}, col {t.column}"
        # --- end AI code ---
        
        return f"[{loc}] Runtime error at '{t.lexeme}': {self.message}" 
    
class BreakSignal(Exception):
    pass

class GiveSignal(Exception):
    def __init__(self, value):
        super().__init__()
        self.value = value 