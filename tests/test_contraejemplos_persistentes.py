"""Los contraejemplos que rompieron a un candidato sobreviven entre procesos y entran en las baterías siguientes."""
import tempfile
import unittest
from pathlib import Path

from mundo_mental.curiosidad import Curiosidad


class TestContraejemplosPersistentes(unittest.TestCase):
    def test_una_curiosidad_nueva_recuerda_lo_que_rompio_antes(self):
        with tempfile.TemporaryDirectory() as tmp:
            Curiosidad(tmp)._anotar_contraejemplo("f", (["", "a"],))
            nueva = Curiosidad(tmp)  # otro proceso, otra ejecución
            self.assertEqual(nueva.contraejemplos_historicos["f"], [(["", "a"],)])
            bateria = nueva.generar_bateria_adversaria("f", [([1],)], volumen_fuzz=3)
            self.assertEqual(bateria[0].entrada, (["", "a"],))  # va primero

    def test_solo_se_guardan_literales_y_un_archivo_roto_no_impide_arrancar(self):
        with tempfile.TemporaryDirectory() as tmp:
            Curiosidad(tmp)._anotar_contraejemplo("f", (object(),))  # no es un literal: se usa, pero no se guarda
            self.assertEqual(Curiosidad(tmp).contraejemplos_historicos, {})
            (Path(tmp) / Curiosidad.ARCHIVO_CONTRAEJEMPLOS).write_text("{roto", encoding="utf-8")
            self.assertEqual(Curiosidad(tmp).contraejemplos_historicos, {})
            (Path(tmp) / Curiosidad.ARCHIVO_CONTRAEJEMPLOS).write_text('{"f": ["__import__(\'os\')"]}', encoding="utf-8")
            self.assertEqual(Curiosidad(tmp).contraejemplos_historicos, {})  # nunca se ejecuta nada del archivo


if __name__ == "__main__":
    unittest.main()
