# semantic.py - Analisi semantica: scoping e controllo dei tipi.
#
# Regole: specifiche/proposta_arrow_v2.pdf, sezione "Semantica".
# Schema: lo stesso dell'analisi semantica di Toy2 (materiale_corso/toy2/):
#   - tabelle dei simboli per gli scope (azioni A e B di Toy2);
#   - a ogni espressione si assegna un tipo (node.type), controllando le regole
#     IF-THEN del type system (azioni C, D, E di Toy2).
# Visita dell'AST: Visitor con riflessione (02_visitor_pattern.pdf):
#   visit(node) chiama il metodo visit_<NomeDellaClasse>(node).
#
# Basta UNA visita: una funzione e' visibile solo dopo la sua definizione.

from ast_nodes import If, Return, While


class SemanticError(Exception):
    """Errore semantico, con il numero di riga nel messaggio."""
    def __init__(self, message, line):
        super().__init__(f"riga {line}: {message}")


class SemanticChecker:
    def __init__(self):
        # Funzioni gia' definite: nome -> nodo Function (scope del programma).
        self.functions = {}
        # Pila degli scope delle variabili: lista di dizionari nome -> tipo.
        # self.scopes[-1] e' lo scope corrente (il piu' interno).
        self.scopes = []
        self.parameters = set()
        # La funzione che stiamo controllando (serve per il tipo dei return).
        self.current_function = None

    # ---------- visitor con riflessione ----------

    def visit(self, node):
        method = getattr(self, "visit_" + type(node).__name__)
        return method(node)

    # ---------- scope ----------

    def declare(self, name, var_type, line):
        if name in self.scopes[-1]:
            raise SemanticError(f"variabile {name} gia' dichiarata", line)
        self.scopes[-1][name] = var_type

    def lookup(self, name, line, *, assigning=False):
        for scope in reversed(self.scopes):
            var_type = scope.get(name)
            if var_type is not None:
                if assigning and scope is self.scopes[0] and name in self.parameters:
                    raise SemanticError(f"non si puo' assegnare al parametro {name}", line)
                return var_type
        raise SemanticError(f"variabile {name} non dichiarata", line)

    def visit_block(self, body):
        self.scopes.append({})
        try:
            for statement in body:
                self.visit(statement)
        finally:
            self.scopes.pop()

    # ---------- programma e funzioni ----------

    def visit_Program(self, node):
        for function in node.functions:
            self.visit(function)
        if "main" not in self.functions:
            raise SemanticError("funzione main mancante", 0)
        if self.functions["main"].params:
            raise SemanticError("funzione main non deve avere parametri", 0)
        if self.functions["main"].return_type != "int":
            raise SemanticError("funzione main deve restituire un intero", 0)

    def visit_Function(self, node):
        if node.name in self.functions:
            raise SemanticError(f"funzione {node.name} gia' dichiarata", node.line)
        self.current_function = node
        self.scopes = [{}]                      # nuovo scope della funzione
        self.parameters = {param.name for param in node.params}
        for param in node.params:
            self.declare(param.name, param.param_type, param.line)
        if not self.contains_return(node.body):
            raise SemanticError(f"funzione {node.name} non contiene return", node.line)
        self.check_after_return(node.body)
        for statement in node.body:
            self.visit(statement)
        self.functions[node.name] = node        # visibile solo da ora in poi

    def contains_return(self, body):
        for statement in body:
            if isinstance(statement, Return):
                return True
            if isinstance(statement, If):
                if self.contains_return(statement.then_body) or self.contains_return(statement.else_body):
                    return True
            elif isinstance(statement, While) and self.contains_return(statement.body):
                return True
        return False

    def check_after_return(self, body):
        for i in range(len(body)):
            statement = body[i]
            if isinstance(statement, Return) and i < len(body) - 1:
                raise SemanticError("istruzione dopo un return", body[i + 1].line)
            if isinstance(statement, If):
                self.check_after_return(statement.then_body)
                self.check_after_return(statement.else_body)
            elif isinstance(statement, While):
                self.check_after_return(statement.body)

    # ---------- istruzioni ----------

    def visit_Return(self, node):
        value_type = self.visit(node.value)
        if self.current_function is None:
            raise SemanticError("return fuori da una funzione", node.line)
        expected = self.current_function.return_type
        if value_type != expected:
            raise SemanticError(f"return di tipo {value_type}, la funzione restituisce {expected}", node.line)

    def visit_Let(self, node):
        value_type = self.visit(node.value)
        if value_type != node.var_type:
            raise SemanticError(f"inizializzazione di {node.name}: atteso {node.var_type}, trovato {value_type}", node.line)
        self.declare(node.name, node.var_type, node.line)

    def visit_Assign(self, node):
        expected = self.lookup(node.name, node.line, assigning=True)
        value_type = self.visit(node.value)
        if value_type != expected:
            raise SemanticError(f"assegnazione a {node.name}: atteso {expected}, trovato {value_type}", node.line)

    def visit_If(self, node):
        if self.visit(node.condition) != "bool":
            raise SemanticError("la condizione di if deve essere bool", node.line)
        self.visit_block(node.then_body)
        self.visit_block(node.else_body)

    def visit_While(self, node):
        if self.visit(node.condition) != "bool":
            raise SemanticError("la condizione di while deve essere bool", node.line)
        self.visit_block(node.body)

    def visit_Print(self, node):
        self.visit(node.value)

    # ---------- espressioni: ogni visit_ restituisce il tipo e lo salva in node.type ----------

    def visit_IntLiteral(self, node):           # GIA' FATTO
        # TODO: errore se node.value > 2147483647.
        node.type = "int"
        return node.type

    def visit_Name(self, node):                 # TODO: usare lookup
        raise SemanticError("visit_Name non ancora scritto", node.line)

    def visit_BinaryOp(self, node):             # GIA' FATTO solo per + e - tra int
        left = self.visit(node.left)
        right = self.visit(node.right)
        if node.op in ("+", "-"):
            if left == "int" and right == "int":
                node.type = "int"
                return node.type
            # TODO: real con real -> real (int con real e' un errore).
            raise SemanticError(f"'{node.op}' non si applica a {left} e {right}", node.line)
        # TODO: * /, confronti (-> bool), == !=, and / or
        raise SemanticError(f"operatore '{node.op}' non ancora gestito", node.line)

    # TODO: visit_RealLiteral, visit_StringLiteral, visit_BoolLiteral,
    #       visit_UnaryOp, visit_IfExpr, visit_Call
    #       (Call: funzione gia' definita? numero di argomenti? stessi tipi dei parametri?)


def check_program(program):
    """Controlla l'AST. Se trova un errore solleva SemanticError."""
    SemanticChecker().visit(program)
