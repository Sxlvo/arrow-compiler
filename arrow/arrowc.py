# arrowc.py - Il compilatore Arrow: esegue tutte le fasi in ordine.
#
# Uso:   python arrowc.py examples/valid/minimo.arrow
# Fa:    testo -> AST (parser.py) -> controlli (semantic.py) -> LLVM IR (codegen.py)
#        -> salva il file .ll accanto al sorgente -> esegue main con il JIT
#        -> stampa il valore restituito da main.

import sys
from ctypes import CFUNCTYPE, c_int32

import llvmlite.binding as llvm
from lark.exceptions import LarkError

from parser import parse_program
from semantic import check_program, SemanticError
from codegen import generate_ir


def run_main(llvm_ir):
    """Compila l'IR in codice macchina con il JIT di LLVM ed esegue main.
    Stessi passi di codice_esempio/kaleidoscope_cap3e4.py, tranne
    llvm.initialize(), che nelle versioni recenti di llvmlite non serve piu'."""
    llvm.initialize_native_target()                 # il processore di questo computer
    llvm.initialize_native_asmprinter()             # e il suo codice macchina
    module = llvm.parse_assembly(llvm_ir)           # dal testo IR a un modulo LLVM
    module.verify()                                 # controlla che l'IR sia corretto
    target_machine = llvm.Target.from_default_triple().create_target_machine()
    with llvm.create_mcjit_compiler(module, target_machine) as engine:
        engine.finalize_object()                    # genera il codice macchina
        address = engine.get_function_address("main")
        main_function = CFUNCTYPE(c_int32)(address)  # main(): int  ->  funzione C senza argomenti che restituisce int32
        return main_function()


def main():
    source_path = sys.argv[1]
    text = open(source_path).read()
    try:
        program = parse_program(text)
        check_program(program)
    except LarkError as error:
        print("Errore di sintassi:", error)
        sys.exit(1)
    except SemanticError as error:
        print("Errore semantico:", error)
        sys.exit(1)

    llvm_ir = generate_ir(program)
    ll_path = source_path.replace(".arrow", ".ll")
    open(ll_path, "w").write(llvm_ir)                # da leggere e spiegare all'orale
    result = run_main(llvm_ir)
    print("main ha restituito", result)


if __name__ == "__main__":
    main()
