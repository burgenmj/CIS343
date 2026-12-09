from errors import EezeeRuntimeError 

class Enviroment:
    # --- start AI code ---
    def __init__(self, enclosing=None):
        self.values = {}
        self.enclosing = enclosing
    # --- end AI code ---
    
    def define(self, name, value):
        if name.lexeme in self.values:
            raise EezeeRuntimeError(name, f"Variable '{name.lexeme}' is already declared in this scope.")
        
        self.values[name.lexeme] = value 
        
    def get(self, name):
        env = self
        
        while env is not None:
            if name.lexeme in env.values:
                return env.values[name.lexeme]
            
            # --- start AI code ---
            env = env.enclosing
            # --- end AI code ---
            
        raise EezeeRuntimeError(name, f"Undefined variable '{name.lexeme}'.")
    
    def assign(self, name, value):
        env = self
        
        while env is not None:
            if name.lexeme in env.values:
                env.values[name.lexeme] = value 
                return
            
            # --- start AI code ---
            env = env.enclosing
            # --- end AI code ---
            
        raise EezeeRuntimeError(name, f"Undefined variable '{name.lexeme}'. Declare it with 'let' first.")