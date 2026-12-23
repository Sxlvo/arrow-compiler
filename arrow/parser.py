# parser.py - Dal testo del programma all'AST: Lark crea l'albero, ToAST lo trasforma nei nodi di ast_nodes.py.

import os
from lark import Lark, Transformer, v_args
from ast_nodes import Assign, BinaryOp, Function, IntLiteral, Let, Name, Print, Program, Return, While, If, IfExpr, Param, RealLiteral, StringLiteral, BoolLiteral, UnaryOp, Call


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

    # ---------- parametri ----------
    def params(self, c):
        return c                                # c = lista di Param

    def param(self, c):
        name, param_type = c
        return Param(str(name), param_type, line=name.line)
    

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

    def if_stmt(self, c):
        else_body = c[-1] if c[-1] is not None else []
        for i in range(len(c) - 3, -1, -2):
            condition = c[i]
            then_body = c[i + 1]
            else_body = [If(condition, then_body, else_body, line=condition.line)]
        return else_body[0]


    # ---------- espressioni ----------

    def int_lit(self, c):
        return IntLiteral(int(c[0]), line=c[0].line)

    def var(self, c):
        return Name(str(c[0]), line=c[0].line)

    def add(self, c):
        return BinaryOp("+", c[0], c[1], line=c[0].line)

    def sub(self, c):
        return BinaryOp("-", c[0], c[1], line=c[0].line)

    def mul(self, c):
        return BinaryOp("*", c[0], c[1], line=c[0].line)

    def div(self, c):
        return BinaryOp("/", c[0], c[1], line=c[0].line)
    
    def lt(self, c):
        return BinaryOp("<", c[0], c[1], line=c[0].line)

    def le(self, c):
        return BinaryOp("<=", c[0], c[1], line=c[0].line)

    def gt(self, c):
        return BinaryOp(">", c[0], c[1], line=c[0].line)

    def ge(self, c):
        return BinaryOp(">=", c[0], c[1], line=c[0].line)

    def eq(self, c):
        return BinaryOp("==", c[0], c[1], line=c[0].line)

    def ne(self, c):
        return BinaryOp("!=", c[0], c[1], line=c[0].line)

    def and_op(self, c):
        return BinaryOp("and", c[0], c[1], line=c[0].line)

    def or_op(self, c):
        return BinaryOp("or", c[0], c[1], line=c[0].line)

    def not_op(self, c):
        return UnaryOp("not", c[0], line=c[0].line)

    def if_expr(self, c):
        condition, then_expr, else_expr = c
        return IfExpr(condition, then_expr, else_expr, line=condition.line)

    def real_lit(self, c):
        return RealLiteral(float(c[0]), line=c[0].line)

    def string_lit(self, c):
        return StringLiteral(str(c[0])[1:-1], line=c[0].line)

    @v_args(meta=True)
    def true_lit(self, meta, c):
        return BoolLiteral(True, line=meta.line)

    @v_args(meta=True)
    def false_lit(self, meta, c):
        return BoolLiteral(False, line=meta.line)


    def call(self, c):
        name, args = c
        if args is None:
            args = []
        return Call(str(name), args, line=name.line)

    def args(self, c):
        return c                                # c = lista di espressioni

    def pipe(self, c):
        value, call = c
        call.args.insert(0, value)
        return call


# Il parser si crea una volta sola, all'import del modulo.
_grammar_path = os.path.join(os.path.dirname(__file__), "grammar.lark")
_lark_parser = Lark(open(_grammar_path).read(), parser="lalr", propagate_positions=True)


def parse_program(text):
    """Testo del programma -> Program. Errore di sintassi -> eccezione di Lark."""
    tree = _lark_parser.parse(text)
    return ToAST().transform(tree)
