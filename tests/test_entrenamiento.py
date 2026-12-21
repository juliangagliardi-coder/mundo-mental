"""El gimnasio de entrenamiento y el script que lo recorre (sin LLM: modelo guionado)."""
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

import pytest

from mundo_mental.observacion import Guardian
from mundo_mental.triage_evolutivo import MotorTriageEvolutivo

RAIZ = Path(__file__).resolve().parent.parent
GIMNASIO = RAIZ / "entrenamiento" / "gimnasio"

_spec = importlib.util.spec_from_file_location("entrenar", RAIZ / "entrenamiento" / "entrenar.py")
entrenar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(entrenar)

BUENO = "```python\ndef deduplicar(lista):\n    vistos = set()\n    resultado = []\n    for x in lista:\n" \
        "        if x not in vistos:\n            vistos.add(x)\n            resultado.append(x)\n    return resultado\n```"
MALO = "```python\ndef deduplicar(lista):\n    return list(set(lista))\n```"


class TestGimnasio(unittest.TestCase):
    def test_todos_los_ejercicios_son_operables_y_su_suite_pasa(self):
        nombres = entrenar.listar_ejercicios()
        self.assertGreaterEqual(len(nombres), 12)

        with tempfile.TemporaryDirectory() as tmp:
            copia = entrenar.preparar_copia(Path(tmp) / "gim")
            candidatos = MotorTriageEvolutivo(copia).compilar_candidatos(limite_candidatos=100, solo_puras=False)
            operables = {c.funcion for c in candidatos if c.operable}
            self.assertEqual(set(nombres) - operables, set(), "ejercicios fuera del alcance (no puros)")

            ok, salida = Guardian(Path(tmp) / ".mente").ejecutar_suite_de_pruebas(copia / "tests", copia, 120)
            self.assertTrue(ok, salida)

    def test_dos_entrenamientos_no_pueden_compartir_mente(self):
        from mundo_mental.daemon import CandadoInstancia, CandadoOcupado

        with tempfile.TemporaryDirectory() as tmp:
            mente = Path(tmp) / "mente"
            mente.mkdir()
            with CandadoInstancia(mente / entrenar.CANDADO):
                with self.assertRaises(CandadoOcupado):
                    entrenar.entrenar(1, ["deduplicar"], mente, Path(tmp) / "trabajo", informar=lambda *_: None)
            self.assertFalse((Path(tmp) / "trabajo").exists())  # no llegó a tocar la copia de trabajo

    def test_cada_ronda_corre_sobre_una_copia_congelada_del_paquete(self):
        import subprocess
        import sys

        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "codigo"
            env = entrenar.congelar_codigo(destino, Path(tmp) / "mente", {"PATH": os.environ.get("PATH", "")})
            self.assertTrue((destino / "mundo_mental" / "corazon.py").is_file())
            self.assertFalse(list(destino.rglob("__pycache__")))
            donde = subprocess.run([sys.executable, "-c", "import mundo_mental; print(mundo_mental.__file__)"],
                                   cwd=destino, env=dict(os.environ, **env), capture_output=True, text=True, check=True)
            self.assertTrue(Path(donde.stdout.strip()).resolve().is_relative_to(destino.resolve()), donde.stdout)

    def test_mejora_y_resumen(self):
        self.assertAlmostEqual(entrenar._mejora("+78.10%"), 0.781)
        self.assertAlmostEqual(entrenar._mejora("Más rápido: +11.3% de mediana"), 0.113)
        self.assertIsNone(entrenar._mejora(""))
        filas = [
            {"ronda": 1, "funcion": "a", "resultado": "rechazado_por_curiosidad", "intentos": 3, "segundos": 60},
            {"ronda": 2, "funcion": "a", "resultado": "adoptado_y_escrito_en_disco", "intentos": 1, "segundos": 30},
            {"ronda": 3, "funcion": "a", "resultado": "adoptado_y_escrito_en_disco", "intentos": 1, "segundos": 30,
             "motivo": "Menos complejo (6 → 1) sin perder rendimiento (+0.4%)."},
        ]
        texto = entrenar.resumen(filas)
        self.assertIn("2/3 rondas  .#s", texto)  # la tercera, solo por simplicidad
        self.assertIn("Todavía no hay", entrenar.resumen([]))


@pytest.mark.lento
class TestEntrenarDeExtremoAExtremo(unittest.TestCase):
    def test_dos_rondas_adoptan_escriben_en_la_copia_y_acumulan_historial(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            respuestas = tmp / "respuestas.json"
            respuestas.write_text(json.dumps([MALO, BUENO]), encoding="utf-8")
            entorno = dict(os.environ, MUNDO_MENTAL_PROVEEDOR="guionado", MUNDO_MENTAL_RESPUESTAS=str(respuestas),
                           MUNDO_MENTAL_REGLAS="0")  # aquí se prueba el camino del modelo
            mente, trabajo = tmp / "mente", tmp / "trabajo"

            primera = entrenar.entrenar(1, ["deduplicar"], mente, trabajo, entorno, informar=lambda *_: None)
            self.assertEqual(primera[0]["resultado"], "adoptado_y_escrito_en_disco", primera)
            self.assertEqual(primera[0]["intentos"], 2)
            self.assertGreater(primera[0]["mejora"], 0.1)
            self.assertIn("vistos = set()", (trabajo / "ejercicios.py").read_text(encoding="utf-8"))
            self.assertNotIn("vistos = set()", (GIMNASIO / "ejercicios.py").read_text(encoding="utf-8"))  # original intacto

            segunda = entrenar.entrenar(1, ["deduplicar"], mente, trabajo, entorno, informar=lambda *_: None)
            self.assertEqual(segunda[0]["ronda"], 2)  # la numeración continúa entre sesiones
            self.assertEqual([r["ronda"] for r in entrenar.leer_historial(mente)], [1, 2])

            # Sin fin (rondas=0) hasta que aparece PARAR: aquí ya está antes del primer ejercicio.
            (mente / "PARAR").write_text("", encoding="utf-8")
            mensajes = []
            self.assertEqual(entrenar.entrenar(0, ["deduplicar"], mente, trabajo, entorno, informar=mensajes.append), [])
            self.assertFalse((mente / "PARAR").exists())  # se consume
            self.assertIn("Archivo PARAR: entrenamiento detenido.", mensajes)


if __name__ == "__main__":
    unittest.main()


class TestIntensivo(unittest.TestCase):
    def test_los_tres_gimnasios_son_operables_y_sus_suites_pasan(self):
        nombres = []
        for gimnasio in entrenar.GIMNASIOS:
            with self.subTest(gimnasio.name), tempfile.TemporaryDirectory() as tmp:
                ejercicios = entrenar.listar_ejercicios(gimnasio)
                nombres += ejercicios
                copia = entrenar.preparar_copia(Path(tmp) / "gim", gimnasio)
                candidatos = MotorTriageEvolutivo(copia).compilar_candidatos(limite_candidatos=10**6, solo_puras=False)
                operables = {c.funcion for c in candidatos if c.operable}
                self.assertEqual(set(ejercicios) - operables, set(), "ejercicios fuera del alcance (no puros)")
                ok, salida = Guardian(Path(tmp) / ".mente").ejecutar_suite_de_pruebas(copia / "tests", copia, 120)
                self.assertTrue(ok, salida)
        self.assertEqual(len(nombres), len(set(nombres)), "el historial se indexa por nombre: no puede repetirse")

    def test_el_plan_salta_lo_dominado_y_deja_lo_atascado_al_final(self):
        g = Path("g")
        ok = {"resultado": "adoptado_y_escrito_en_disco"}
        mal = {"resultado": "rechazado_por_rendimiento"}
        historial = ([dict(ok, funcion="dominada")] * 2 + [dict(mal, funcion="atascada")] * 6
                     + [dict(mal, funcion="a_medias"), dict(ok, funcion="a_medias")]
                     + [dict(ok, funcion="casi"), dict(mal, funcion="casi")] * 3 + [dict(ok, funcion="casi")] * 0)
        plan = entrenar.plan_intensivo(historial, [(g, f) for f in ["dominada", "atascada", "a_medias", "nueva", "casi"]])
        self.assertEqual([f for _, f in plan], ["nueva", "a_medias", "casi", "atascada"])
        # Lo que no se puede ni probar (sin batería) sale del plan: no hay nada que aprender ahí.
        plan = entrenar.plan_intensivo(historial + [{"funcion": "nueva", "resultado": "bateria_insuficiente"}],
                                       [(g, f) for f in ["nueva", "a_medias"]])
        self.assertEqual([f for _, f in plan], ["a_medias"])

    def test_aburrimiento_no_reintenta_sin_conocimiento_nuevo(self):
        g = Path("g")
        mal = {"resultado": "rechazado_por_curiosidad"}
        historial = [dict(mal, funcion="f", saber="s1")]
        ejercicios = [(g, "f")]
        # Mismo conocimiento que en su fallo: aburrida. Con uno nuevo, se reintenta.
        self.assertEqual(entrenar.plan_intensivo(historial, ejercicios, saber="s1"), [])
        self.assertEqual([f for _, f in entrenar.plan_intensivo(historial, ejercicios, saber="s2")], ["f"])
        # Sin huella (registros antiguos o sin git) nada aburre.
        self.assertEqual(len(entrenar.plan_intensivo(historial, ejercicios)), 1)
        self.assertEqual(len(entrenar.plan_intensivo([dict(mal, funcion="f")], ejercicios, saber="s1")), 1)
        # Cuatro fallos seguidos: hacen falta 4 conocimientos distintos desde el último intento.
        cuatro = [dict(mal, funcion="f", saber=f"s{i}") for i in range(4)]
        otros = [{"funcion": "x", "resultado": "adoptado_y_escrito_en_disco", "saber": f"t{i}"} for i in range(2)]
        self.assertEqual(entrenar.plan_intensivo(cuatro + otros, ejercicios, saber="t9"), [])
        otros.append({"funcion": "x", "resultado": "adoptado_y_escrito_en_disco", "saber": "t5"})
        self.assertEqual(len(entrenar.plan_intensivo(cuatro + otros, ejercicios, saber="t9")), 1)
        # Un tiempo agotado no es un fallo de conocimiento: no aburre.
        self.assertEqual(len(entrenar.plan_intensivo([{"funcion": "f", "resultado": "tiempo_agotado", "saber": "s1"}],
                                                     ejercicios, saber="s1")), 1)

    def test_el_modo_intensivo_recorre_el_plan_y_se_para_al_cumplir_el_tiempo(self):
        llamadas = []

        def falso(funcion, trabajo, mente, entorno=None, simular=False, tiempo_limite_s=0, **kw):
            llamadas.append((funcion, trabajo.name, tiempo_limite_s))
            return {"funcion": funcion, "resultado": "adoptado_y_escrito_en_disco", "segundos": 1.0}

        original, congelar = entrenar.ejecutar_ejercicio, entrenar.congelar_codigo
        entrenar.ejecutar_ejercicio = falso
        entrenar.congelar_codigo = lambda destino, mente, entorno=None: {}
        try:
            with tempfile.TemporaryDirectory() as tmp:
                mente = Path(tmp) / ".mente"
                res = entrenar.entrenar_intensivo(0.02, mente, Path(tmp) / "trabajo", informar=lambda *_: None,
                                                  gimnasios=[GIMNASIO], limite_ejercicio_s=600)
                historial = entrenar.leer_historial(mente)
        finally:
            entrenar.ejecutar_ejercicio, entrenar.congelar_codigo = original, congelar
        # 72 s: el último minuto no empieza ejercicios. Todo se adopta, así que tras dos pasadas está dominado.
        self.assertTrue(res)
        self.assertEqual(len(historial), len(res))
        self.assertTrue(all(r["gimnasio"] == "gimnasio" for r in historial))
        self.assertTrue(all(t <= 600 for _, _, t in llamadas))
        self.assertEqual({f for f, _, _ in llamadas}, set(entrenar.listar_ejercicios(GIMNASIO)))
        self.assertEqual(len(llamadas), 2 * len(entrenar.listar_ejercicios(GIMNASIO)))  # dos pasadas y dominado

    def test_con_proyecto_las_funciones_de_mundo_mental_van_en_simulacion(self):
        llamadas = []

        def falso(funcion, trabajo, mente, entorno=None, simular=False, tiempo_limite_s=0, **kw):
            llamadas.append((funcion, simular, kw.get("subdirectorio"), kw.get("archivo"), trabajo.name))
            return {"funcion": funcion, "resultado": "simulado_adoptable", "segundos": 1.0}

        guardados = entrenar.ejecutar_ejercicio, entrenar.congelar_codigo, entrenar.ejercicios_del_proyecto
        entrenar.ejecutar_ejercicio = falso
        entrenar.congelar_codigo = lambda destino, mente, entorno=None: {}
        entrenar.ejercicios_del_proyecto = lambda: [("variantes", "estres.py")]
        try:
            with tempfile.TemporaryDirectory() as tmp:
                entrenar.entrenar_intensivo(0.0175, Path(tmp) / ".mente", Path(tmp) / "trabajo",
                                            informar=lambda *_: None, gimnasios=[], con_proyecto=True)
                self.assertTrue((Path(tmp) / "trabajo" / "proyecto" / "mundo_mental" / "estres.py").is_file())
        finally:
            entrenar.ejecutar_ejercicio, entrenar.congelar_codigo, entrenar.ejercicios_del_proyecto = guardados
        self.assertEqual(llamadas[0], ("variantes", True, "mundo_mental", "estres.py", "proyecto"))

    def test_un_commit_nuevo_entra_en_el_siguiente_ejercicio(self):
        secuencia = ["a", "a", "b", "b", "b"]
        congelados, mensajes = [], []

        def falso(funcion, trabajo, mente, entorno=None, simular=False, tiempo_limite_s=0, **kw):
            return {"funcion": funcion, "resultado": "rechazado_sin_mejora", "segundos": 1.0}

        guardados = entrenar.ejecutar_ejercicio, entrenar.congelar_codigo, entrenar.version_codigo
        entrenar.ejecutar_ejercicio = falso
        entrenar.congelar_codigo = lambda destino, mente, entorno=None: congelados.append(1) or {}
        entrenar.version_codigo = lambda: secuencia.pop(0) if secuencia else "c"
        try:
            with tempfile.TemporaryDirectory() as tmp:
                entrenar.entrenar_intensivo(0.0175, Path(tmp) / ".mente", Path(tmp) / "trabajo",
                                            informar=mensajes.append, gimnasios=[GIMNASIO])
        finally:
            entrenar.ejecutar_ejercicio, entrenar.congelar_codigo, entrenar.version_codigo = guardados
        nuevos = [m for m in mensajes if m.startswith("Código nuevo")]
        self.assertEqual(len(nuevos), 2, mensajes[:6])  # «b» y «c»: cada commit nuevo, una sola vez
        self.assertGreaterEqual(len(congelados), 3)


def test_verificar_con_tests_rechaza_una_regresion_y_acepta_el_original():
    import inspect
    from mundo_mental import actividad
    original = inspect.getsource(actividad.argumentos_literales)
    roto = original.replace("        if profundidad > 3:\n            return False\n", "")
    assert roto != original
    assert entrenar.verificar_con_tests("argumentos_literales", "actividad.py", original)[0]
    ok, detalle = entrenar.verificar_con_tests("argumentos_literales", "actividad.py", roto)
    assert not ok and detalle.startswith("tests fallan")


def test_sombra_pilla_una_propuesta_distinta_aunque_ningun_test_la_compruebe(tmp_path):
    import json
    import shutil
    import subprocess
    import sys
    (tmp_path / "paq").mkdir()
    (tmp_path / "paq" / "__init__.py").write_text("")
    original = "def f(x):\n    return [x, x]\n"
    (tmp_path / "paq" / "m.py").write_text("class C:\n    @staticmethod\n    def g(x):\n        return x + 1\n\n\n"
                                           "def f(x):\n    return [x, x] if x > 0 else [x]\n")
    (tmp_path / "test_m.py").write_text("from paq import m\n\n\ndef test_llama():\n    m.f(3)\n    m.f(-1)\n"
                                        "    m.C.g(2)\n")
    shutil.copy2(Path(entrenar.__file__).with_name("sombra_pytest.py"), tmp_path / "_mm_sombra.py")

    def correr(funcion, fuente):
        (tmp_path / "_mm_sombra.json").write_text(json.dumps({"modulo": "paq.m", "funcion": funcion, "original": fuente}))
        return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "_mm_sombra", "-p", "no:cacheprovider",
                               "test_m.py"], cwd=tmp_path, capture_output=True, text=True)

    p = correr("f", original)
    assert p.returncode != 0 and "SOMBRA f: el original devuelve [-1, -1] y la propuesta [-1]" in p.stdout
    assert correr("f", "def f(x):\n    return [x, x] if x > 0 else [x]\n").returncode == 0
    assert correr("C.g", "def g(x):\n    return x + 1\n").returncode == 0
    p = correr("C.g", "def g(x):\n    return x + 2\n")
    assert p.returncode != 0 and "SOMBRA C.g" in p.stdout


def test_pista_ab_reparte_en_control_y_pista(tmp_path, monkeypatch):
    (tmp_path / "ejercicios.py").write_text("def f(xs):\n    return [x for x in xs if xs.count(x) == 1]\n")

    class Falso:
        pistas = {"counter_para_count": "count with a Counter"}

        def __init__(self, jugada):
            self.jugada = jugada

        def sugerir(self, nombre, codigo):
            assert "def f" in codigo
            return self.jugada

    monkeypatch.setattr(entrenar, "_SUGERIDOR", [Falso("counter_para_count")])
    grupos = [entrenar._pista_ab(tmp_path, "f", r, {"A": "1"}) for r in range(1, 12)]
    sin = [g for g in grupos if g[0] == "sin"]
    con = [g for g in grupos if g[0] == "con"]
    assert sin and con and len(sin) + len(con) == len(grupos)
    assert all(j == "counter_para_count" and e == {"A": "1"} for _, j, e in sin)
    assert all(j == "counter_para_count" and "Counter" in e["MUNDO_MENTAL_PISTA"] and e["A"] == "1" for _, j, e in con)
    monkeypatch.setattr(entrenar, "_SUGERIDOR", [Falso(None)])
    assert entrenar._pista_ab(tmp_path, "f", 1, {}) == (None, None, {})
    monkeypatch.setattr(entrenar, "_SUGERIDOR", [None])
    assert entrenar._pista_ab(tmp_path, "f", 1, {}) == (None, None, {})
    monkeypatch.setattr(entrenar, "_SUGERIDOR", [])
    assert entrenar._pista_ab(tmp_path, "f", 1, {}) == (None, None, {})
