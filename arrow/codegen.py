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
        self.scopes = []                        # pila di dizionari nome -> alloca
        self.printf = None                      # dichiarata in visit_Program
        self.string_counter = 0                 # nomi univoci per le stringhe globali
        self.string_globals = {}                # cache testo -> GlobalVariable

    def visit(self, node):                      # visitor con riflessione
        method = getattr(self, "visit_" + type(node).__name__)
        return method(node)

    # ---------- helper ----------

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise KeyError(f"variabile non trovata: {name}")

    def create_entry_alloca(self, llvm_type, name):
        """Alloca sempre all'inizio del blocco entry (sicuro anche dentro while/if)."""
        entry_block = self.builder.function.entry_basic_block
        entry_builder = ir.IRBuilder()
        entry_builder.position_at_start(entry_block)
        alloca = entry_builder.alloca(llvm_type, name=name)
        if self.builder.block is entry_block:
            self.builder.position_at_end(entry_block)
        return alloca

    def make_string_constant(self, text):
        """Restituisce un puntatore i8* a una stringa globale terminata da '\\0'."""
        if text not in self.string_globals:
            data = bytearray((text + "\0").encode("utf-8"))
            const = ir.Constant(ir.ArrayType(ir.IntType(8), len(data)), data)
            global_var = ir.GlobalVariable(
                self.module, const.type, name=f".str.{self.string_counter}"
            )
            self.string_counter += 1
            global_var.linkage = "internal"
            global_var.global_constant = True
            global_var.initializer = const
            self.string_globals[text] = global_var
        zero = ir.Constant(LLVM_TYPES["int"], 0)
        return self.string_globals[text].gep([zero, zero])

    def visit_block(self, body):
        self.scopes.append({})
        try:
            for statement in body:
                if self.builder.block.is_terminated:
                    break
                self.visit(statement)
        finally:
            self.scopes.pop()

    # ---------- programma e funzioni ----------

    def visit_Program(self, node):
        printf_type = ir.FunctionType(
            LLVM_TYPES["int"], [LLVM_TYPES["string"]], var_arg=True
        )
        self.printf = ir.Function(self.module, printf_type, name="printf")
        for function in node.functions:
            self.visit(function)

    def visit_Function(self, node):
        param_types = [LLVM_TYPES[p.param_type] for p in node.params]
        function_type = ir.FunctionType(LLVM_TYPES[node.return_type], param_types)
        # "printf" e' gia' il nome della funzione del C usata da print
        llvm_name = "arrow.printf" if node.name == "printf" else node.name
        llvm_function = ir.Function(self.module, function_type, name=llvm_name)
        self.functions[node.name] = llvm_function
        entry = llvm_function.append_basic_block("entry")
        self.builder = ir.IRBuilder(entry)
        self.scopes = [{}]
        for param, arg in zip(node.params, llvm_function.args):
            alloca = self.create_entry_alloca(LLVM_TYPES[param.param_type], param.name)
            self.builder.store(arg, alloca)
            self.scopes[-1][param.name] = alloca
        for statement in node.body:
            if self.builder.block.is_terminated:  # dopo un return non si scrive altro
                break
            self.visit(statement)
        if not self.builder.block.is_terminated:
            if node.return_type == "int":
                self.builder.ret(ir.Constant(LLVM_TYPES["int"], 0))
            elif node.return_type == "real":
                self.builder.ret(ir.Constant(LLVM_TYPES["real"], 0.0))
            elif node.return_type == "bool":
                self.builder.ret(ir.Constant(LLVM_TYPES["bool"], 0))
            elif node.return_type == "string":
                self.builder.ret(self.make_string_constant(""))

    # ---------- istruzioni ----------

    def visit_Return(self, node):
        value = self.visit(node.value)
        self.builder.ret(value)

    def visit_Let(self, node):
        value = self.visit(node.value)
        alloca = self.create_entry_alloca(LLVM_TYPES[node.var_type], node.name)
        self.builder.store(value, alloca)
        self.scopes[-1][node.name] = alloca

    def visit_Assign(self, node):
        value = self.visit(node.value)
        alloca = self.lookup(node.name)
        self.builder.store(value, alloca)

    def visit_Print(self, node):
        value = self.visit(node.value)
        value_type = node.value.type
        if value_type == "int":
            fmt = self.make_string_constant("%d\n")
            self.builder.call(self.printf, [fmt, value])
        elif value_type == "real":
            fmt = self.make_string_constant("%f\n")
            self.builder.call(self.printf, [fmt, value])
        elif value_type == "string":
            fmt = self.make_string_constant("%s\n")
            self.builder.call(self.printf, [fmt, value])
        elif value_type == "bool":
            fmt = self.make_string_constant("%s\n")
            true_str = self.make_string_constant("true")
            false_str = self.make_string_constant("false")
            text = self.builder.select(value, true_str, false_str)
            self.builder.call(self.printf, [fmt, text])

    def visit_If(self, node):
        condition = self.visit(node.condition)
        function = self.builder.function
        then_block = function.append_basic_block("if.then")
        else_block = function.append_basic_block("if.else")
        merge_block = function.append_basic_block("if.merge")
        self.builder.cbranch(condition, then_block, else_block)

        has_merge = False

        self.builder.position_at_end(then_block)
        self.visit_block(node.then_body)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
            has_merge = True

        self.builder.position_at_end(else_block)
        self.visit_block(node.else_body)
        if not self.builder.block.is_terminated:
            self.builder.branch(merge_block)
            has_merge = True

        if has_merge:
            self.builder.position_at_end(merge_block)
        else:
            function.blocks.remove(merge_block)

    def visit_While(self, node):
        function = self.builder.function
        cond_block = function.append_basic_block("while.cond")
        body_block = function.append_basic_block("while.body")
        end_block = function.append_basic_block("while.end")

        self.builder.branch(cond_block)

        self.builder.position_at_end(cond_block)
        condition = self.visit(node.condition)
        self.builder.cbranch(condition, body_block, end_block)

        self.builder.position_at_end(body_block)
        self.visit_block(node.body)
        if not self.builder.block.is_terminated:
            self.builder.branch(cond_block)

        self.builder.position_at_end(end_block)

    # ---------- espressioni: ogni visit_ restituisce un valore LLVM ----------

    def visit_IntLiteral(self, node):
        return ir.Constant(LLVM_TYPES["int"], node.value)

    def visit_RealLiteral(self, node):
        return ir.Constant(LLVM_TYPES["real"], node.value)

    def visit_BoolLiteral(self, node):
        return ir.Constant(LLVM_TYPES["bool"], int(node.value))

    def visit_StringLiteral(self, node):
        return self.make_string_constant(node.value)

    def visit_Name(self, node):
        return self.builder.load(self.lookup(node.name))

    def visit_BinaryOp(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        is_real = node.left.type == "real"      # i due operandi hanno lo stesso tipo
        if node.op == "+":
            return self.builder.fadd(left, right) if is_real else self.builder.add(left, right)
        if node.op == "-":
            return self.builder.fsub(left, right) if is_real else self.builder.sub(left, right)
        if node.op == "*":
            return self.builder.fmul(left, right) if is_real else self.builder.mul(left, right)
        if node.op == "/":
            return self.builder.fdiv(left, right) if is_real else self.builder.sdiv(left, right)
        if node.op == "and":
            return self.builder.and_(left, right)
        if node.op == "or":
            return self.builder.or_(left, right)
        # restano i confronti: < <= > >= == !=
        if is_real:
            return self.builder.fcmp_ordered(node.op, left, right)
        return self.builder.icmp_signed(node.op, left, right)

    def visit_UnaryOp(self, node):              # solo "not"
        return self.builder.not_(self.visit(node.operand))

    def visit_IfExpr(self, node):
        condition = self.visit(node.condition)
        function = self.builder.function
        then_block = function.append_basic_block("ifexpr.then")
        else_block = function.append_basic_block("ifexpr.else")
        merge_block = function.append_basic_block("ifexpr.merge")
        self.builder.cbranch(condition, then_block, else_block)

        self.builder.position_at_end(then_block)
        then_value = self.visit(node.then_expr)
        then_end = self.builder.block           # un if annidato puo' aver cambiato blocco
        self.builder.branch(merge_block)

        self.builder.position_at_end(else_block)
        else_value = self.visit(node.else_expr)
        else_end = self.builder.block
        self.builder.branch(merge_block)

        self.builder.position_at_end(merge_block)
        phi = self.builder.phi(LLVM_TYPES[node.type])
        phi.add_incoming(then_value, then_end)
        phi.add_incoming(else_value, else_end)
        return phi

    def visit_Call(self, node):
        args = [self.visit(arg) for arg in node.args]
        return self.builder.call(self.functions[node.name], args)


def generate_ir(program):
    """AST controllato -> testo LLVM IR."""
    generator = CodeGenerator()
    generator.visit(program)
    return str(generator.module)
