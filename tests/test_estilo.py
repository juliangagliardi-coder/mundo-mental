"""El código del paquete y de los tests no acumula imports ni variables sin usar (pyflakes)."""
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

try:
    import pyflakes  # noqa: F401
except ImportError:  # dependencia de desarrollo opcional
    pyflakes = None


@unittest.skipIf(pyflakes is None, "pyflakes no está instalado (pip install -e .[dev])")
class TestEstilo(unittest.TestCase):
    def test_pyflakes_no_encuentra_nada(self):
        salida = subprocess.run(
            # Los gimnasios sintético, humano y vivo son código generado y lento a propósito (imports comunes para todos los
            # ejercicios).
            [sys.executable, "-m", "pyflakes", "mundo_mental", "tests"]
            + [str(p.relative_to(RAIZ)) for p in (RAIZ / "entrenamiento").rglob("*.py")
               if not {"gimnasio_sintetico", "gimnasio_humano", "gimnasio_vivo", "gimnasio_vivo_ciego"} & set(p.parts) and not any(x.startswith(".") for x in p.parts)],
            cwd=RAIZ, capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(salida.returncode, 0, salida.stdout + salida.stderr)


if __name__ == "__main__":
    unittest.main()
