"""El resumen llano del entrenamiento sale del historial real y no inventa nada."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "entrenamiento"))
sys.path.insert(0, str(REPO))

import estado_entrenamiento as ee  # noqa: E402


class TestEstadoEntrenamiento(unittest.TestCase):
    def test_sin_historial(self):
        with tempfile.TemporaryDirectory() as d:
            texto = ee.resumen(Path(d))
        self.assertIn("Todavía no hay intentos", texto)

    def test_cuenta_adoptados_y_motivos(self):
        filas = [
            {"gimnasio": "g1", "funcion": "a", "resultado": "adoptado_y_escrito_en_disco", "mejora": 0.5, "ronda": 1, "fecha": "2026-12-21T10:00:00"},
            {"gimnasio": "g1", "funcion": "b", "resultado": "rechazado_por_curiosidad", "ronda": 1, "fecha": "2026-12-21T10:01:00"},
            {"gimnasio": "g1", "funcion": "b", "resultado": "rechazado_por_curiosidad", "ronda": 2, "fecha": "2026-12-21T10:02:00"},
        ]
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "historial_entrenamiento.jsonl").write_text("\n".join(json.dumps(f) for f in filas), encoding="utf-8")
            texto = ee.resumen(Path(d))
        self.assertIn("3 intentos en 2 rondas", texto)
        self.assertIn("1 (33 %)", texto)
        self.assertIn("2 × rechazado por curiosidad", texto)


if __name__ == "__main__":
    unittest.main()
