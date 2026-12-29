# tests/test_arrow.py - Test del compilatore (unittest, libreria standard).
# Uso, dalla cartella arrow/:   python -m unittest discover tests -v

import os
import subprocess
import sys
import unittest

ARROW_DIR = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ARROW_DIR)                   # per importare parser, semantic, ...

from parser import parse_program
from semantic import check_program
from codegen import generate_ir
from arrowc import run_main


def run_text(text):
    """Compila il testo di un programma ed esegue main; restituisce il risultato."""
    program = parse_program(text)
    check_program(program)
    return run_main(generate_ir(program))


def compile_and_run(file_name):
    """Come run_text, ma il programma e' in examples/<file_name>."""
    with open(os.path.join(ARROW_DIR, "examples", file_name)) as file:
        return run_text(file.read())


class TestValidPrograms(unittest.TestCase):

    def test_minimo(self):
        self.assertEqual(compile_and_run("valid/minimo.arrow"), 12)

    def test_pipeline(self):
        self.assertEqual(compile_and_run("valid/pipeline.arrow"), 30)

    def test_pipeline_annidata(self):
        self.assertEqual(compile_and_run("valid/pipeline_annidata.arrow"), 30)

    def test_completo(self):
        self.assertEqual(compile_and_run("valid/completo.arrow"), 100)

    def test_output_di_completo(self):
        command = [sys.executable, "arrowc.py", "examples/valid/completo.arrow"]
        result = subprocess.run(command, cwd=ARROW_DIR, capture_output=True, text=True)
        self.assertIn("fattoriale di 5, al massimo 100:\n100\nsufficiente\n12.500000\n", result.stdout)
        self.assertIn("main ha restituito 100", result.stdout)


class TestOperators(unittest.TestCase):

    def check_condition(self, condition, expected):
        """Controlla il valore di un'espressione bool."""
        result = run_text(f"fn main(): int = if {condition} then 1 else 0")
        self.assertEqual(result, int(expected), condition)

    def test_aritmetica_int(self):
        self.assertEqual(run_text("fn main(): int = 2 + 3 * 4 - 7 / 2"), 11)

    def test_divisione_int_negativa(self):      # il resto si toglie: -3, non -4
        self.assertEqual(run_text("fn main(): int = (0 - 7) / 2"), -3)

    def test_aritmetica_real(self):
        self.check_condition("1.5 + 2.0 * 3.0 - 1.0 / 2.0 == 7.0", True)

    def test_confronti(self):
        for left, right in [(1, 2), (2, 2), (3, 2)]:
            for suffix in ["", ".0"]:           # prima tra int, poi tra real
                a, b = f"{left}{suffix}", f"{right}{suffix}"
                self.check_condition(f"{a} < {b}", left < right)
                self.check_condition(f"{a} <= {b}", left <= right)
                self.check_condition(f"{a} > {b}", left > right)
                self.check_condition(f"{a} >= {b}", left >= right)
                self.check_condition(f"{a} == {b}", left == right)
                self.check_condition(f"{a} != {b}", left != right)

    def test_operatori_logici(self):
        for a in [True, False]:
            for b in [True, False]:
                x, y = str(a).lower(), str(b).lower()
                self.check_condition(f"{x} and {y}", a and b)
                self.check_condition(f"{x} or {y}", a or b)
                self.check_condition(f"{x} == {y}", a == b)
                self.check_condition(f"{x} != {y}", a != b)
            self.check_condition(f"not {x}", not a)

    def test_if_espressione_annidato(self):
        text = """
        fn sign(n: int): int = if n < 0 then 0 - 1 else if n == 0 then 0 else 1
        fn main(): int = sign(0 - 5) * 100 + sign(0) * 10 + sign(8)
        """
        self.assertEqual(run_text(text), -99)

    def test_if_espressione_valuta_solo_il_ramo_scelto(self):
        text = """
        fn safe(n: int): int = if n == 0 then 0 else 10 / n
        fn main(): int = safe(0) + safe(5)
        """
        self.assertEqual(run_text(text), 2)


class TestStatements(unittest.TestCase):

    def test_scope_dei_blocchi(self):           # la x interna nasconde quella esterna
        text = """
        fn main(): int {
            let x: int = 1;
            if true { let x: int = 50; x = x + 1; }
            return x;
        }
        """
        self.assertEqual(run_text(text), 1)

    def test_while_con_if_e_return(self):
        text = """
        fn main(): int {
            let i: int = 0;
            while true {
                let double: int = i * 2;
                if double > 10 { return i; } else { i = i + 1; }
            }
        }
        """
        self.assertEqual(run_text(text), 6)

    def test_fine_senza_return(self):
        text = """
        fn main(): int {
            if false { return 7; }
        }
        """
        self.assertEqual(run_text(text), 0)

    def test_funzione_chiamata_printf(self):    # non deve scontrarsi con la printf del C
        text = """
        fn printf(n: int): int = n + 1
        fn main(): int = printf(1)
        """
        self.assertEqual(run_text(text), 2)


class TestInvalidPrograms(unittest.TestCase):
    # TODO (fase 10): per ogni file in examples/invalid/
    #  - sintassi_*.arrow  -> parse_program solleva un'eccezione di Lark
    #    (self.assertRaises(LarkError) ...);
    #  - semantica_*.arrow -> parse_program funziona, check_program solleva SemanticError.
    pass


if __name__ == "__main__":
    unittest.main()
