# ast_nodes.py - I nodi dell'AST di Arrow. Li crea parser.py.
# Il tipo definitivo ("type") lo scrive semantic.py; "line" serve per i messaggi di errore.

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


@dataclass
class Param:
    name: str
    param_type: str
    line: int = 0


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


@dataclass
class If:
    condition: object
    then_body: list
    else_body: list
    line: int = 0


# ---------------- Espressioni ----------------

@dataclass
class IntLiteral:
    value: int
    type: str = "int"
    line: int = 0


@dataclass
class Name:                    # uso di una variabile o di un parametro
    name: str
    type: str = "unknown"
    line: int = 0




@dataclass
class BinaryOp:                # tutti gli operatori a due operandi
    op: str                    # "+", "-", "*", "/", "<", "==", "and", ...
    left: object
    right: object
    type: str = "unknown"
    line: int = 0



@dataclass
class RealLiteral:
    value: float
    type: str = "real"
    line: int = 0


@dataclass
class StringLiteral:
    value: str
    type: str = "string"
    line: int = 0


@dataclass
class BoolLiteral:
    value: bool
    type: str = "bool"
    line: int = 0


@dataclass
class UnaryOp:                 # tutti gli operatori a un operando
    op: str                    # "not"
    operand: object
    type: str = "bool"
    line: int = 0


@dataclass
class IfExpr:
    condition: object
    then_expr: object
    else_expr: object
    type: str = "unknown"
    line: int = 0


@dataclass
class Call:
    name: str
    args: list                 # lista di espressioni
    type: str = "unknown"
    line: int = 0