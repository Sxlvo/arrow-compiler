# parser.py - Dal testo del programma all'AST.
#
# Due passi, come nelle slide (09_kaleidoscope_ast.pdf, "Kaleidoscope con Lark"):
#   1. Lark legge grammar.lark e costruisce l'albero di parsing (Tree generico);
#   2. il Transformer ToAST lo visita dal basso verso l'alto e sostituisce ogni
#      nodo con il valore restituito dal metodo che ha lo stesso nome
#      dell'alias (add, int_lit, ...). Il risultato e' il nostro AST (ast_nodes.py).
#
# Qui facciamo anche le due trasformazioni "di comodo" (fase 6):
#   - pipeline:  e |> f(a, b)                 diventa  Call("f", [e, a, b])
#   - elseif:    if a {X} elseif b {Y} else {Z} diventa  If(a, X, [If(b, Y, Z)])
# Cosi' semantic.py e codegen.py non devono sapere nulla di |> e di elseif.

import os
from lark import Lark, Transformer
from ast_nodes import Assign, BinaryOp, Function, IntLiteral, Let, Name, Print, Program, Return, While


class ToAST(Transformer):
    # Ogni metodo riceve "c", la lista dei figli GIA' trasformati.
    # Le parole fisse ("fn", "(", "+", ...) non compaiono in c: Lark le scarta.
    # I token (ID, INTEGER_CONST, ...) arrivano come oggetti Token:
    # str(token) da' il testo, token.line la riga.

    # ---------- programma e funzioni ----------

    def start(self, c):
        return Program(c)                       # c = lista di Function

    def short_function(self, c):
        name, params, return_type, expr = c
        if params is None:
            params = []
        return Function(str(name), params, return_type, [Return(expr, line=name.line)], line=name.line)

    def block_function(self, c):
        name, params, return_type, block = c
        if params is None:
            params = []
        return Function(str(name), params, return_type, block, line=name.line)

    def block(self, c):
        return c                                # c = lista di istruzioni

    # TODO: params e param (-> Param).

    # ---------- tipi ----------

    def int_type(self, c):
        return "int"

    def real_type(self, c):
        return "real"

    def bool_type(self, c):
        return "bool"

    def string_type(self, c):
        return "string"

    # ---------- istruzioni ----------

    def let_stmt(self, c):
        name, var_type, value = c
        return Let(str(name), var_type, value, line=name.line)

    def assign_stmt(self, c):
        name, value = c
        return Assign(str(name), value, line=name.line)

    def while_stmt(self, c):
        condition, body = c
        return While(condition, body, line=condition.line)

    def print_stmt(self, c):
        value = c[0]
        return Print(value, line=value.line)

    def return_stmt(self, c):
        value = c[0]
        return Return(value, line=value.line)

    # TODO: if_stmt. I figli arrivano cosi':
    #   [cond, blocco, cond2, blocco2, ..., blocco_else oppure None]
    # Suggerimento: partite dalla fine e costruite gli If dall'ultimo al primo,
    # mettendo ogni If nell'else_body di quello precedente.

    # ---------- espressioni ----------

    def int_lit(self, c):
        return IntLiteral(int(c[0]), line=c[0].line)

    def var(self, c):
        return Name(str(c[0]), line=c[0].line)

    def add(self, c):
        return BinaryOp("+", c[0], c[1], line=c[0].line)

    def sub(self, c):
        return BinaryOp("-", c[0], c[1], line=c[0].line)

    # TODO: mul, div, lt, le, gt, ge, eq, ne, and_op, or_op (tutti BinaryOp),
    #       not_op (UnaryOp), if_expr (IfExpr), real_lit, string_lit
    #       (togliete i doppi apici), true_lit, false_lit, call, args.
    # TODO (fase 6): pipe. c = [valore_a_sinistra, Call]
    #       -> restituite una Call con valore_a_sinistra come PRIMO argomento.
    #       (Esercizio d'esame tipico: metterlo come ULTIMO argomento.)


# Il parser si crea una volta sola, all'import del modulo.
# grammar.lark si cerca nella stessa cartella di questo file.
_grammar_path = os.path.join(os.path.dirname(__file__), "grammar.lark")
_lark_parser = Lark(open(_grammar_path).read(), parser="lalr", propagate_positions=True)


def parse_program(text):
    """Testo del programma -> Program. Errore di sintassi -> eccezione di Lark."""
    tree = _lark_parser.parse(text)
    return ToAST().transform(tree)
