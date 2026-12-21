"""Gimnasio del crítico: mutantes de un solo cambio para medir cuántos fallos sutiles encuentra el crítico."""
import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "entrenamiento"))
from critico_gimnasio import mutantes  # noqa: E402

F = "def f(xs):\n    if not xs or len(xs) < 2:\n        return 0\n    return xs[0] + 1\n"


class TestMutantes(unittest.TestCase):
    def test_un_solo_cambio_por_mutante_y_todos_validos(self):
        lista = mutantes(F)
        self.assertGreaterEqual(len(lista), 10)
        codigos = [c for _, c in lista]
        self.assertEqual(len(set(codigos)), len(codigos))
        for _, codigo in lista:
            ast.parse(codigo)
            self.assertNotEqual(ast.dump(ast.parse(codigo)), ast.dump(ast.parse(F)))

    def test_cambios_tipicos_de_un_modelo_pequeno(self):
        codigos = [c for _, c in mutantes(F)]
        self.assertIn("len(xs) <= 2", "\n".join(codigos))           # frontera desplazada
        self.assertIn("if xs or len(xs) < 2", "\n".join(codigos))    # condición invertida
        self.assertIn("not xs and len(xs) < 2", "\n".join(codigos))  # and/or confundidos


if __name__ == "__main__":
    unittest.main()
