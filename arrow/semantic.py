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
        # La funzione che stiamo controllando (serve per il tipo dei return).
        self.current_function = None

    # ---------- visitor con riflessione (GIA' FATTO) ----------

    def visit(self, node):
        method = getattr(self, "visit_" + type(node).__name__)
        return method(node)

    # ---------- scope (TODO) ----------
    # Scrivete tre metodi piccoli:
    #   declare(name, var_type, line): errore se name e' gia' in self.scopes[-1],
    #       altrimenti lo aggiunge (azione B di Toy2);
    #   lookup(name, line): cerca name dalla cima della pila verso il basso e
    #       restituisce il tipo; se non c'e', "variabile non dichiarata" (azione C);
    #   per aprire/chiudere un blocco: self.scopes.append({}) / self.scopes.pop()
    # Ricordate: i parametri non si possono assegnare (servira' sapere se un nome
    # e' un parametro: per esempio salvate i parametri in un set a parte).

    # ---------- programma e funzioni ----------

    def visit_Program(self, node):              # GIA' FATTO (manca il controllo di main)
        for function in node.functions:
            self.visit(function)
        # TODO: errore se main manca, ha parametri o non restituisce int.

    def visit_Function(self, node):             # GIA' FATTO in parte
        # TODO: errore se node.name e' gia' in self.functions.
        self.current_function = node
        self.scopes = [{}]                      # nuovo scope della funzione
        # TODO: dichiarare i parametri (errore se due hanno lo stesso nome).
        for statement in node.body:
            self.visit(statement)
        # TODO: errore se il corpo non contiene nessun return (come Toy2);
        #       errore se c'e' un'istruzione dopo un return nello stesso blocco.
        self.functions[node.name] = node        # visibile solo da ora in poi

    # ---------- istruzioni ----------

    def visit_Return(self, node):               # GIA' FATTO (solo tipi uguali)
        value_type = self.visit(node.value)
        expected = self.current_function.return_type
        # TODO: accettare anche int dove serve real (scrivete una funzione
        #       compatible(actual, expected) e usatela anche per let, assegnazione
        #       e argomenti delle chiamate).
        if value_type != expected:
            raise SemanticError(f"return di tipo {value_type}, la funzione restituisce {expected}", node.line)

    # TODO: visit_Let, visit_Assign, visit_If, visit_While, visit_Print
    #       (If e While aprono un nuovo scope per ogni blocco).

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
            # TODO: tabella di compatibilita' int/real del PDF (int,real -> real ...)
            raise SemanticError(f"'{node.op}' non si applica a {left} e {right}", node.line)
        # TODO: * /, confronti (-> bool), == !=, and / or
        raise SemanticError(f"operatore '{node.op}' non ancora gestito", node.line)

    # TODO: visit_RealLiteral, visit_StringLiteral, visit_BoolLiteral,
    #       visit_UnaryOp, visit_IfExpr, visit_Call
    #       (Call: funzione gia' definita? numero di argomenti? tipi compatibili?)


def check_program(program):
    """Controlla l'AST. Se trova un errore solleva SemanticError."""
    SemanticChecker().visit(program)
