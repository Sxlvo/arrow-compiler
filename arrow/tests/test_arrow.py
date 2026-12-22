# tests/test_arrow.py - Test del compilatore (unittest, libreria standard).
# Uso, dalla cartella arrow/:   python -m unittest discover tests -v

import os
import sys
import unittest

ARROW_DIR = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ARROW_DIR)                   # per importare parser, semantic, ...

from parser import parse_program
from semantic import check_program
from codegen import generate_ir
from arrowc import run_main


def compile_and_run(file_name):
    """Compila examples/<file_name> ed esegue main; restituisce il risultato."""
    text = open(os.path.join(ARROW_DIR, "examples", file_name)).read()
    program = parse_program(text)
    check_program(program)
    return run_main(generate_ir(program))


class TestValidPrograms(unittest.TestCase):

    def test_minimo(self):                      # GIA' FATTO
        self.assertEqual(compile_and_run("valid/minimo.arrow"), 12)

    # TODO (fase 10):
    #  - pipeline.arrow e pipeline_annidata.arrow restituiscono entrambi 30;
    #  - completo.arrow restituisce 100.


class TestInvalidPrograms(unittest.TestCase):
    # TODO (fase 10): per ogni file in examples/invalid/
    #  - sintassi_*.arrow  -> parse_program solleva un'eccezione di Lark
    #    (self.assertRaises(LarkError) ...);
    #  - semantica_*.arrow -> parse_program funziona, check_program solleva SemanticError.
    pass


if __name__ == "__main__":
    unittest.main()
