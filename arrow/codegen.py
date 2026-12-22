# codegen.py - Generazione del codice LLVM IR con llvmlite.
#
# Riceve l'AST GIA' controllato da semantic.py (ogni espressione ha node.type),
# quindi qui non si controllano errori.
# Stesso schema del code generator di Kaleidoscope (01_llvm_e_llvmlite.pdf,
# codice_esempio/kaleidoscope_cap3e4.py), con il Visitor con riflessione.
#
# Corrispondenza tra tipi Arrow e tipi LLVM:
#   int -> i32    real -> double    bool -> i1    string -> i8* (puntatore a caratteri)

from llvmlite import ir

LLVM_TYPES = {
    "int": ir.IntType(32),
    "real": ir.DoubleType(),
    "bool": ir.IntType(1),
    "string": ir.IntType(8).as_pointer(),
}


class CodeGenerator:
    def __init__(self):
        self.module = ir.Module(name="arrow")   # contiene tutte le funzioni
        self.builder = None                     # scrive le istruzioni nel blocco corrente
        self.functions = {}                     # nome Arrow -> ir.Function
        # TODO: pila di scope nome -> indirizzo (alloca) delle variabili,
        #       come la pila di semantic.py.

    def visit(self, node):                      # GIA' FATTO: visitor con riflessione
        method = getattr(self, "visit_" + type(node).__name__)
        return method(node)

    # ---------- programma e funzioni ----------

    def visit_Program(self, node):              # GIA' FATTO
        # TODO: dichiarare printf (serve per print), vedi le slide su llvmlite:
        #   ir.Function(self.module, ir.FunctionType(i32, [i8*], var_arg=True), "printf")
        for function in node.functions:
            self.visit(function)

    def visit_Function(self, node):             # GIA' FATTO in parte
        param_types = [LLVM_TYPES[p.param_type] for p in node.params]
        function_type = ir.FunctionType(LLVM_TYPES[node.return_type], param_types)
        llvm_function = ir.Function(self.module, function_type, name=node.name)
        self.functions[node.name] = llvm_function
        entry = llvm_function.append_basic_block("entry")
        self.builder = ir.IRBuilder(entry)
        # TODO: per ogni parametro: alloca + store del valore llvm_function.args[i],
        #       e aggiungerlo allo scope (stesso trattamento delle variabili let).
        for statement in node.body:
            if self.builder.block.is_terminated:  # dopo un return non si scrive altro
                break
            self.visit(statement)
        # TODO: se il blocco finale non e' terminato (nessun return eseguito),
        #       restituire il valore predefinito del tipo (0, 0.0, false, "").

    # ---------- istruzioni ----------

    def visit_Return(self, node):               # GIA' FATTO
        value = self.visit(node.value)
        # TODO: se la funzione restituisce real e value e' int, convertire con sitofp.
        self.builder.ret(value)

    # TODO: visit_Let     (alloca + store, e aggiungere allo scope)
    #       visit_Assign  (store all'indirizzo trovato nello scope)
    #       visit_Print   (chiamata a printf con un formato diverso per tipo)
    #       visit_If      (blocchi then / else / merge e cbranch, come nelle slide)
    #       visit_While   (blocchi cond / body / end)
    # Attenzione: un ramo che termina con return e' gia' "terminated":
    # aggiungete il salto al blocco merge solo se non lo e'.

    # ---------- espressioni: ogni visit_ restituisce un valore LLVM ----------

    def visit_IntLiteral(self, node):           # GIA' FATTO
        return ir.Constant(LLVM_TYPES["int"], node.value)

    def visit_BinaryOp(self, node):             # GIA' FATTO solo + e - tra int
        left = self.visit(node.left)
        right = self.visit(node.right)
        if node.type == "int" and node.op == "+":
            return self.builder.add(left, right)
        if node.type == "int" and node.op == "-":
            return self.builder.sub(left, right)
        # TODO: mul, sdiv (int); fadd fsub fmul fdiv (real, con sitofp se un
        #       operando e' int); icmp_signed / fcmp_ordered per i confronti;
        #       and_ / or_ per i booleani.
        raise NotImplementedError(node.op)

    # TODO: visit_Name (load), visit_RealLiteral, visit_BoolLiteral,
    #       visit_StringLiteral (variabile globale con il testo + '\0'),
    #       visit_UnaryOp (not -> xor con 1), visit_IfExpr (phi), visit_Call.


def generate_ir(program):
    """AST controllato -> testo LLVM IR."""
    generator = CodeGenerator()
    generator.visit(program)
    return str(generator.module)
