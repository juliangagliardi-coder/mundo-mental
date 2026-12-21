"""El pulso: diario de eventos en vivo que lee el visor."""
import tempfile
import unittest
from pathlib import Path

from mundo_mental import pulso
from mundo_mental.autoridad import Autoridad
from mundo_mental.corazon import Corazon
from mundo_mental.curiosidad import Curiosidad
from mundo_mental.evaluador import EvaluadorAislado
from mundo_mental.modelos import ModeloGuionado
from mundo_mental.observacion import Centinela, Guardian
from mundo_mental.tipos import OrdenDeTrabajo

MODULO = "def deduplicar(lista):\n    resultado = []\n    for x in lista:\n        if x not in resultado:\n" \
         "            resultado.append(x)\n    return resultado\n"
BUENO = "```python\ndef deduplicar(lista):\n    vistos = set()\n    resultado = []\n    for x in lista:\n" \
        "        if x not in vistos:\n            vistos.add(x)\n            resultado.append(x)\n    return resultado\n```"
MALO = "```python\ndef deduplicar(lista):\n    return sorted(set(lista))\n```"


class TestPulso(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_emitir_y_leer_con_cursor(self):
        mente = self.raiz / "mente"
        pulso.emitir(mente, "uno", funcion="f", nada=None)
        pulso.emitir(mente, "dos", codigo="x" * 10_000)

        eventos, cursor = pulso.leer(mente)
        self.assertEqual([e["tipo"] for e in eventos], ["uno", "dos"])
        self.assertNotIn("nada", eventos[0])
        self.assertLessEqual(len(eventos[1]["codigo"]), pulso.MAX_TEXTO + 1)
        self.assertIn("pid", eventos[0])

        self.assertEqual(pulso.leer(mente, cursor)[0], [])
        pulso.emitir(mente, "tres")
        nuevos, cursor2 = pulso.leer(mente, cursor)
        self.assertEqual([e["tipo"] for e in nuevos], ["tres"])
        self.assertGreater(cursor2["pos"], cursor["pos"])

    def test_no_lanza_nunca_y_tolera_lineas_rotas(self):
        pulso.emitir(None, "x")
        archivo = self.raiz / "soy_un_archivo"
        archivo.write_text("x", encoding="utf-8")
        pulso.emitir(archivo, "x")  # la «mente» es un archivo: no se puede crear la carpeta
        self.assertEqual(pulso.leer(self.raiz / "no_existe")[0], [])

        mente = self.raiz / "mente"
        pulso.emitir(mente, "bueno")
        with open(mente / pulso.ARCHIVO, "a", encoding="utf-8") as f:
            f.write("{esto no es json}\n{\"tipo\": \"a medias\"")  # la última línea aún no ha terminado
        eventos, cursor = pulso.leer(mente)
        self.assertEqual([e["tipo"] for e in eventos], ["bueno"])
        with open(mente / pulso.ARCHIVO, "a", encoding="utf-8") as f:
            f.write(", \"t\": 1}\n")
        self.assertEqual([e["tipo"] for e in pulso.leer(mente, cursor)[0]], ["a medias"])

    def test_la_rotacion_reinicia_el_cursor(self):
        mente = self.raiz / "mente"
        original = pulso.MAX_BYTES
        pulso.MAX_BYTES = 200
        try:
            for i in range(6):
                pulso.emitir(mente, "relleno", n=i, texto="y" * 60)
            _, cursor = pulso.leer(mente)
            for i in range(6):
                pulso.emitir(mente, "despues", n=i, texto="z" * 60)
        finally:
            pulso.MAX_BYTES = original
        self.assertTrue((mente / pulso.ARCHIVO_ANTERIOR).is_file())
        nuevos, _ = pulso.leer(mente, cursor)
        self.assertTrue(nuevos)
        self.assertTrue(all(e["tipo"] == "despues" for e in nuevos))

    def test_una_reforma_deja_su_rastro_en_el_pulso(self):
        # Adoptar exige una mejora medida con tiempos reales: con el equipo cargado puede salir «sin mejora». Se repite hasta
        # tres veces, cada una en una carpeta nueva; las comprobaciones de abajo son las de siempre sobre la última.
        for intento in range(3):
            carpeta = self.raiz / f"intento{intento}"
            carpeta.mkdir()
            modulo = carpeta / "sembrado.py"
            modulo.write_text(MODULO, encoding="utf-8")
            mente = carpeta / ".mente"
            guardian = Guardian(mente)
            autoridad = Autoridad(mente, Centinela(guardian.buzon), guardian)
            evaluador = EvaluadorAislado(tiempo_limite_s=60, rondas=5, presupuesto_benchmark_s=3)
            corazon = Corazon(autoridad, ModeloGuionado([MALO, BUENO]), Curiosidad(carpeta), evaluador=evaluador)
            orden = OrdenDeTrabajo("o1", "sembrado", "deduplicar", "", 0.0, [], "triage", 0.5)

            resultado = corazon.ejecutar_reforma_fisica(modulo, orden, [([3, 1, 3, 2, 1],)])
            if resultado["resultado"] == "adoptado_y_escrito_en_disco":
                break

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        eventos, _ = pulso.leer(mente)
        tipos = [e["tipo"] for e in eventos]
        for esperado in ("reforma_inicio", "bateria", "memoria_consulta", "modelo_inicio", "modelo_fin",
                         "evaluacion_inicio", "evaluacion", "decision", "confirmacion", "transaccion_inicio",
                         "escritura", "adoptado", "recuerdo_guardado", "reforma_fin"):
            self.assertIn(esperado, tipos)
        self.assertEqual(tipos[0], "reforma_inicio")
        self.assertEqual(tipos[-1], "reforma_fin")
        evaluaciones = [e for e in eventos if e["tipo"] == "evaluacion"]
        self.assertEqual([e["estado"] for e in evaluaciones[:2]], ["divergente", "equivalente"])
        self.assertEqual(eventos[-1]["resultado"], "adoptado_y_escrito_en_disco")
        self.assertTrue(all(e.get("funcion") == "deduplicar" for e in eventos))


if __name__ == "__main__":
    unittest.main()
