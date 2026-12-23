# ast_nodes.py - I nodi dell'AST (albero sintattico astratto) di Arrow.
#
# Ogni costrutto del linguaggio ha una classe con campi dai nomi chiari
# (node.left, non tree.children[0]). Come nell'esercizio 6 di
# 07_lark_sintattica_transformer.pdf usiamo le dataclass: Python scrive da solo
# __init__ e __repr__ (cosi' print(nodo) mostra tutto l'albero).
#
# Nessuna logica qui dentro: i nodi li crea parser.py, li controlla semantic.py,
# li traduce codegen.py.
#
# Il campo "type" delle espressioni vale None dopo il parsing; semantic.py lo
# riempie con "int", "real", "bool" o "string".
# Il campo "line" serve per i messaggi di errore (lo riempie parser.py).

from dataclasses import dataclass


# ---------------- Programma e funzioni ----------------

@dataclass
class Program:
    functions: list            # lista di Function, nell'ordine del sorgente


@dataclass
class Function:
    name: str
    params: list               # lista di Param (vuota per main)
    return_type: str           # "int", "real", "bool" o "string"
    body: list                 # lista di istruzioni; la forma breve "= e" diventa [Return(e)]
    line: int = 0


# TODO: Param con campi name, param_type, line


# ---------------- Istruzioni ----------------

@dataclass
class Return:
    value: object              # l'espressione restituita
    line: int = 0


@dataclass
class Let:
    name: str
    var_type: str
    value: object
    line: int = 0


@dataclass
class Assign:
    name: str
    value: object
    line: int = 0


@dataclass
class While:
    condition: object
    body: list
    line: int = 0


@dataclass
class Print:
    value: object
    line: int = 0


# TODO: If(condition, then_body, else_body, line: int = 0)
#        then_body e else_body sono liste di istruzioni (else_body vuota se manca).
#        Non serve una classe per elseif: parser.py trasforma
#        "if a {..} elseif b {..} else {..}" in If(a, [..], [If(b, [..], [..])]).


# ---------------- Espressioni ----------------

@dataclass
class IntLiteral:
    value: int
    type: str = None
    line: int = 0


@dataclass
class Name:                    # uso di una variabile o di un parametro
    name: str
    type: str = None
    line: int = 0


@dataclass
class BinaryOp:                # tutti gli operatori a due operandi
    op: str                    # "+", "-", "*", "/", "<", "==", "and", ...
    left: object
    right: object
    type: str = None
    line: int = 0

# TODO: scrivete queste classi (con "type: str = None" e "line: int = 0" in fondo):
#   RealLiteral(value)       value e' un float
#   StringLiteral(value)     value senza i doppi apici
#   BoolLiteral(value)       value e' True o False
#   UnaryOp(op, operand)     per "not"
#   IfExpr(condition, then_expr, else_expr)
#   Call(name, args)         args e' una lista di espressioni.
#        Non serve una classe per la pipeline: parser.py trasforma
#        "e |> f(a)" in Call("f", [e, a]).
