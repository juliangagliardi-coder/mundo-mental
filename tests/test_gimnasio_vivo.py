"""Gimnasio vivo: el reparto ciego/entrenamiento es fijo, el ciego nunca entra al entrenamiento y la curva es honesta."""
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "entrenamiento"))
sys.path.insert(0, str(REPO))

import gimnasio_vivo as gv  # noqa: E402


class TestGimnasioVivo(unittest.TestCase):
    def test_reparto_ciego_fijo_y_cercano_al_25_por_ciento(self):
        nombres = [f"ejercicio_{i}" for i in range(2000)]
        ciegos = [n for n in nombres if gv.es_ciego(n)]
        self.assertEqual(ciegos, [n for n in nombres if gv.es_ciego(n)])
        self.assertTrue(0.20 < len(ciegos) / len(nombres) < 0.30)

    def test_huella_ignora_nombre_y_docstring_pero_no_la_logica(self):
        a = 'def f(xs):\n    """uno"""\n    return sorted(xs)\n'
        b = 'def otra(xs):\n    """dos"""\n    return sorted(xs)\n'
        c = 'def f(xs):\n    return sorted(xs, reverse=True)\n'
        self.assertEqual(gv.huella(a), gv.huella(b))
        self.assertNotEqual(gv.huella(a), gv.huella(c))

    def test_el_ciego_no_entra_en_el_entrenamiento(self):
        import entrenar
        self.assertNotIn("gimnasio_vivo_ciego", {g.name for g in entrenar.GIMNASIOS})

    def test_fuente_reparte_cada_ejercicio_en_un_solo_conjunto(self):
        fuente = gv.leer_fuente()
        for e in fuente:
            self.assertEqual(e["ciego"], gv.es_ciego(e["nombre"]))
        nombres = [e["nombre"] for e in fuente]
        self.assertEqual(len(nombres), len(set(nombres)))
        self.assertEqual(len([e["huella"] for e in fuente]), len({e["huella"] for e in fuente}))

    def test_veredicto_honesto(self):
        base = {"ciego_n": 10, "ciego_combinado": 5}
        self.assertIn("no se puede decir", gv.veredicto([{**base, "ciego_propias": 2}]))
        self.assertIn("MEJORA", gv.veredicto([{**base, "ciego_propias": 2}, {**base, "ciego_propias": 4}]))
        self.assertIn("SIN CAMBIO", gv.veredicto([{**base, "ciego_propias": 3}, {**base, "ciego_propias": 3}]))
        self.assertIn("NO MEJORA", gv.veredicto([{**base, "ciego_propias": 4}, {**base, "ciego_propias": 2}]))


    def test_veredicto_en_igualdad_manda_sobre_tasas_de_conjuntos_distintos(self):
        base = {"ciego_n": 36, "ciego_combinado": 27, "ciego_propias": 5}
        crecido = {"ciego_n": 59, "ciego_combinado": 42, "ciego_propias": 13}  # tasa 36 % -> parece mejora
        igual = {"ciego_n": 36, "ciego_combinado": 27, "ciego_propias": 6, "etiqueta": "mismos 36"}
        self.assertIn("SIN CAMBIO CLARO", gv.veredicto([base, crecido, igual]))
        self.assertIn("MEJORA", gv.veredicto([base, crecido, {**igual, "ciego_propias": 9}]))
        self.assertIn("NO MEJORA", gv.veredicto([base, crecido, {**igual, "ciego_propias": 3}]))


if __name__ == "__main__":
    unittest.main()
