"""La caché del estrés dirigido no cuenta como efecto externo del código probado (21-dic: 76 funciones de la
stdlib salían como `efecto_externo: open` porque `tempfile.gettempdir()` crea un fichero en el subproceso)."""
import os
import tempfile
import unittest

from mundo_mental.efectos import EfectoExterno, impedir_efectos, pausar_efectos


class TestEfectosYCache(unittest.TestCase):
    def test_escribir_dentro_del_guard_se_bloquea(self):
        ruta = os.path.join(tempfile.gettempdir(), "mm_prueba_efecto.txt")
        with self.assertRaises(EfectoExterno):
            with impedir_efectos():
                open(ruta, "w").close()
        self.assertFalse(os.path.exists(ruta))

    def test_pausar_permite_el_andamiaje_pero_no_el_resto(self):
        ruta = os.path.join(tempfile.gettempdir(), "mm_prueba_pausa.txt")
        try:
            with impedir_efectos():
                with pausar_efectos():
                    open(ruta, "w").close()
                with self.assertRaises(EfectoExterno):
                    open(ruta + "2", "w").close()
        finally:
            for r in (ruta, ruta + "2"):
                if os.path.exists(r):
                    os.remove(r)

    def test_buscar_con_cache_no_dispara_efecto_externo_en_proceso_nuevo(self):
        # En proceso nuevo `tempfile.gettempdir()` aún no está en caché y crea un fichero de prueba: ahí se veía.
        import subprocess
        import sys
        codigo = (
            "from mundo_mental.efectos import impedir_efectos, EfectoExterno\n"
            "from mundo_mental import estres\n"
            "try:\n"
            "    with impedir_efectos():\n"
            "        estres.buscar_con_cache(lambda xs: sorted(xs), [([3, 1, 2],)], 'def f(xs):\\n    return sorted(xs)\\n', 'f')\n"
            "    print('ok')\n"
            "except EfectoExterno as e:\n"
            "    print('EFECTO', e)\n")
        salida = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True, timeout=120).stdout
        self.assertEqual(salida.strip(), "ok")


if __name__ == "__main__":
    unittest.main()
