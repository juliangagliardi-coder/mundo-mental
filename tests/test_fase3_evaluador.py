"""Fase 3.2: evaluador aislado (subproceso por candidato, módulo completo, contraejemplo mínimo, benchmark)."""
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace

from mundo_mental.cirujano_ast import CirujanoAST
from mundo_mental.evaluador import EvaluadorAislado, ejecutar_en_subproceso, paquete_de
from mundo_mental.tipos import CasoPrueba

MODULO = '''"""Módulo de prueba con import, constante y función auxiliar."""
import collections

LIMITE = 10_000


def _clave(x):
    return x


def deduplicar(lista):
    resultado = []
    for x in lista:
        if _clave(x) not in resultado:
            resultado.append(_clave(x))
    return resultado[:LIMITE]


class Util:
    @staticmethod
    def doble(x):
        return x * 2
'''

RAPIDO = '''def deduplicar(lista):
    vistos = set()
    resultado = []
    for x in lista:
        k = _clave(x)
        if k not in vistos:
            vistos.add(k)
            resultado.append(k)
    return resultado[:LIMITE]
'''


def casos(*entradas, estres=()):
    lista = [CasoPrueba(entrada=e) for e in entradas]
    lista += [CasoPrueba(entrada=e, es_estres=True) for e in estres]
    return lista


def con(nombre, codigo):
    return CirujanoAST.reemplazar_funcion_en_fuente(MODULO, nombre, codigo)


GRANDE = (list(range(1500)) * 2,)
EVALUADOR = EvaluadorAislado(tiempo_limite_s=60, rondas=5, presupuesto_benchmark_s=4, minimo_casos_validos=1)

INTERSECCION_LENTA = """    resultado = []
    for x in a:
        for y in b:
            if x == y and x not in resultado:
                resultado.append(x)
    return resultado
"""
INTERSECCION_RAPIDA = """    en_b = set(b)
    vistos = set()
    resultado = []
    for x in a:
        if x in en_b and x not in vistos:
            vistos.add(x)
            resultado.append(x)
    return resultado
"""
MODULO_INTERSECCION = "def interseccion(a, b):\n" + INTERSECCION_LENTA

UNIR_ORIGINAL = """    texto = ""
    for p in partes:
        if texto:
            texto += ","
        texto += str(p)
    return texto
"""
UNIR_JOIN = """    return ",".join(map(str, partes))
"""
MODULO_UNIR = "def unir_con_comas(partes):\n" + UNIR_ORIGINAL

MODULO_CON_CLASE = '''
class Punto:
    def __init__(self, x, y):
        self.x = x
        self.y = y


def crear(x, y):
    return Punto(x, y)
'''


class TestEvaluador(unittest.TestCase):
    def test_candidato_equivalente_y_mas_rapido_con_auxiliares_e_imports_del_modulo(self):
        informe = EVALUADOR.evaluar(MODULO, con("deduplicar", RAPIDO), "deduplicar",
                                    casos(([3, 1, 3, 2],), ([],), estres=[GRANDE]))

        self.assertEqual(informe.estado, "equivalente", informe.resumen())
        self.assertGreater(informe.casos_evaluados, 3)  # los 3 de la batería más los del sondeo
        self.assertEqual(len(informe.tiempos_original), len(informe.tiempos_candidato))
        self.assertGreaterEqual(len(informe.tiempos_original), 3)
        self.assertGreaterEqual(informe.casos_benchmark, 1)  # solo casos de estrés: el grande de la batería y los del sondeo
        self.assertLess(informe.casos_benchmark, informe.casos_evaluados)
        self.assertGreater(informe.mejora, 0.5)  # O(N) frente a O(N²) con 3000 elementos
        self.assertEqual(informe.victorias, len(informe.tiempos_original))

    def test_divergencia_con_contraejemplo_minimo(self):
        roto = "def deduplicar(lista):\n    return sorted(set(lista))\n"
        entrada = ([5, 9, 1, 7, 3, 8, 2, 6, 4, 0, 11, 13],)

        informe = EVALUADOR.evaluar(MODULO, con("deduplicar", roto), "deduplicar", casos(entrada))

        self.assertEqual(informe.estado, "divergente")
        self.assertLess(len(informe.contraejemplo[0]), len(entrada[0]))  # se redujo
        self.assertIn("se esperaba", informe.resumen())

    def test_candidato_que_lanza_cuando_el_original_no(self):
        roto = "def deduplicar(lista):\n    raise ValueError('boom')\n"
        informe = EVALUADOR.evaluar(MODULO, con("deduplicar", roto), "deduplicar", casos(([1],)))
        self.assertEqual(informe.estado, "divergente")
        self.assertIn("ValueError", informe.salida_obtenida)

    def test_si_ambos_rechazan_una_entrada_coinciden_pero_si_solo_el_original_no(self):
        tolerante = RAPIDO.replace("for x in lista:", "for x in (lista if isinstance(lista, list) else []):")
        mismo_error = EVALUADOR.evaluar(MODULO, con("deduplicar", RAPIDO), "deduplicar", casos((None,), ([1, 1],)))
        self.assertEqual(mismo_error.estado, "equivalente")
        self.assertEqual(mismo_error.casos_ambos_lanzan, 1)
        distinto = EVALUADOR.evaluar(MODULO, con("deduplicar", tolerante), "deduplicar", casos((None,), ([1, 1],)))
        self.assertEqual(distinto.estado, "divergente")

    def test_modificar_los_argumentos_de_otra_forma_es_divergencia(self):
        muta = RAPIDO.replace("    return resultado[:LIMITE]", "    lista.clear()\n    return resultado[:LIMITE]")
        informe = EVALUADOR.evaluar(MODULO, con("deduplicar", muta), "deduplicar", casos(([1, 2, 2],)))
        self.assertEqual(informe.estado, "divergente")
        self.assertIn("modifica los argumentos", informe.error)

    def test_bucle_infinito_se_corta_por_tiempo(self):
        colgado = "def deduplicar(lista):\n    while True:\n        pass\n"
        inicio = time.monotonic()

        informe = EvaluadorAislado(tiempo_limite_s=4).evaluar(MODULO, con("deduplicar", colgado), "deduplicar", casos(([1],)))

        self.assertEqual(informe.estado, "timeout")
        self.assertLess(time.monotonic() - inicio, 15)

    def test_errores_de_carga_del_candidato_y_del_original(self):
        importa_mal = MODULO.replace("import collections", "import modulo_que_no_existe")
        self.assertEqual(EVALUADOR.evaluar(MODULO, importa_mal, "deduplicar", casos(([1],))).estado, "error_candidato")
        self.assertEqual(EVALUADOR.evaluar(importa_mal, MODULO, "deduplicar", casos(([1],))).estado, "error_original")
        siempre_falla = MODULO.replace("    resultado = []", "    raise RuntimeError('x')", 1)
        informe = EVALUADOR.evaluar(siempre_falla, siempre_falla, "deduplicar", casos(([1],), ([2],)))
        self.assertEqual(informe.estado, "error_original")

    def test_bateria_con_pocas_entradas_validas_no_permite_adoptar(self):
        estricto = EvaluadorAislado(tiempo_limite_s=60, rondas=3, presupuesto_benchmark_s=2, minimo_casos_validos=20)
        # El parámetro es un objeto con atributo: ninguna familia de tipos sirve, así que no hay sondeo posible.
        # 2 entradas válidas y 30 que el original rechaza: coincidir en tan poco no demuestra nada.
        fuente = "def leer(obj):\n    return obj.valor\n"
        candidato = "def leer(obj):\n    return getattr(obj, 'valor')\n"
        bateria = casos((SimpleNamespace(valor=1),), (SimpleNamespace(valor=2),), *[(None,)] * 30)

        informe = estricto.evaluar(fuente, candidato, "leer", bateria)

        self.assertEqual(informe.estado, "bateria_insuficiente")
        self.assertIn("Solo 2 entradas válidas", informe.error)
        self.assertEqual(informe.casos_ambos_lanzan, 30)

    def test_el_sondeo_descubre_los_tipos_que_acepta_el_original_aunque_los_nombres_no_digan_nada(self):
        # Parámetros `a`, `b`: ninguna pista por nombre. El original solo funciona con dos listas.
        fuente = MODULO_INTERSECCION
        candidato = fuente.replace(INTERSECCION_LENTA, INTERSECCION_RAPIDA)
        informe = EVALUADOR.evaluar(fuente, candidato, "interseccion", casos(([1, 2], [2, 3])))

        self.assertEqual(informe.estado, "equivalente", informe.resumen())
        self.assertGreater(informe.casos_sondeados, 20)
        self.assertGreaterEqual(informe.asignaciones_compatibles, 2)  # lista de enteros y lista de cadenas

    def test_una_entrada_absurda_donde_el_original_funciona_por_casualidad_no_rechaza_un_candidato_correcto(self):
        # Con a == [] el original no llega a iterar b, así que ([], False) «funciona»; `set(b)` del candidato lanza.
        fuente = MODULO_INTERSECCION
        candidato = fuente.replace(INTERSECCION_LENTA, INTERSECCION_RAPIDA)
        bateria = casos(([], False), ({}, False), ([1, 2], [2, 3]), ([], []))

        informe = EVALUADOR.evaluar(fuente, candidato, "interseccion", bateria)

        self.assertEqual(informe.estado, "equivalente", informe.resumen())
        self.assertGreaterEqual(informe.casos_fuera_de_contrato, 2)

    def test_un_candidato_que_cambia_el_resultado_con_cadenas_vacias_ya_no_se_cuela(self):
        # El original no pone coma tras un primer elemento vacío; `",".join` sí. Una batería deducida por el
        # nombre (`partes` → cadena) nunca prueba listas de cadenas, así que antes esto pasaba como equivalente.
        fuente = MODULO_UNIR
        candidato = fuente.replace(UNIR_ORIGINAL, UNIR_JOIN)
        informe = EVALUADOR.evaluar(fuente, candidato, "unir_con_comas", casos(("abc",), ([1, 2],), ([],)))

        self.assertEqual(informe.estado, "divergente", informe.resumen())
        self.assertIn("''", informe.contraejemplo_repr)

    def test_solo_validar_comprueba_la_bateria_sin_medir_rendimiento(self):
        informe = EVALUADOR.evaluar(MODULO, MODULO, "deduplicar", casos(([1, 2, 1],)), solo_validar=True)
        self.assertEqual(informe.estado, "equivalente")
        self.assertEqual(informe.tiempos_original, [])  # no se midió nada
        self.assertGreater(informe.casos_sondeados, 0)
        # Y trae unas pocas llamadas reales al original para el prompt: cortas, con salidas distintas, y con
        # repetidos (lo que rompe a los candidatos que pierden el orden).
        self.assertTrue(2 <= len(informe.ejemplos) <= 6, informe.ejemplos)
        self.assertEqual(len({s for _, s in informe.ejemplos}), len(informe.ejemplos))
        self.assertTrue(any(len(eval(f"[{a}]")[0]) > len(eval(s)) for a, s in informe.ejemplos if a.startswith("[")))
        self.assertEqual(EVALUADOR.evaluar(MODULO, MODULO, "deduplicar", casos(([1, 2, 1],))).ejemplos, [])  # solo al validar

        fuente = "def leer(obj):\n    return obj.valor\n"
        sin_datos = EVALUADOR.evaluar(fuente, fuente, "leer", casos((None,), (None,)), solo_validar=True)
        self.assertEqual(sin_datos.estado, "error_original")

    def test_el_sondeo_es_determinista_y_respeta_su_presupuesto_de_tiempo(self):
        from mundo_mental.sondeo import sondear

        def doble(lista):
            return [x * 2 for x in lista]

        a, b = sondear(doble, 123), sondear(doble, 123)
        self.assertEqual([c.entrada for c in a.casos], [c.entrada for c in b.casos])
        self.assertEqual(a.asignaciones, b.asignaciones)

        def lenta(lista):
            time.sleep(0.05)
            return lista

        inicio = time.monotonic()
        parcial = sondear(lenta, 1, presupuesto_s=0.4)
        self.assertLess(time.monotonic() - inicio, 3)
        self.assertTrue(parcial.agotado_por_tiempo)

    def test_el_orden_de_las_claves_y_el_tipo_exacto_cuentan(self):
        # `==` ignora ambas cosas, pero son observables: pasó en el entrenamiento y la suite lo tumbó después.
        fuente = ("def frecuencias(lista: list) -> dict:\n    r = {}\n    for x in lista:\n        if x not in r:\n"
                  "            r[x] = lista.count(x)\n    return r\n")
        desordenado = "def frecuencias(lista: list) -> dict:\n    return {x: lista.count(x) for x in set(lista)}\n"
        informe = EVALUADOR.evaluar(fuente, desordenado, "frecuencias", casos(([3, 1, 3, 2],), (["b", "a", "b"],)))
        self.assertEqual(informe.estado, "divergente", informe.resumen())

        contador = "def frecuencias(lista: list) -> dict:\n    from collections import Counter\n    return Counter(lista)\n"
        self.assertEqual(EVALUADOR.evaluar(fuente, contador, "frecuencias", casos(([3, 1, 3, 2],))).estado, "divergente")

        # El contraejemplo se reduce con el MISMO criterio (antes, con `!=`, quedaba la lista de 300 elementos).
        grande = list(range(300, 0, -1))
        informe = EVALUADOR.evaluar(fuente, desordenado, "frecuencias", casos((grande,)))
        self.assertLessEqual(len(informe.contraejemplo[0]), 3, informe.contraejemplo_repr)
        self.assertLess(len(informe.resumen()), 900)

        enteros = "def media(xs: list[int]) -> int:\n    return sum(xs) // max(1, len(xs))\n"
        flotante = "def media(xs: list[int]) -> int:\n    return float(sum(xs) // max(1, len(xs)))\n"
        self.assertEqual(EVALUADOR.evaluar(enteros, flotante, "media", casos(([2, 4],))).estado, "divergente")

    def test_las_cadenas_de_estres_son_largas_y_repetitivas(self):
        from mundo_mental.sondeo import sondear

        def unicos(texto: str) -> str:
            return "".join(dict.fromkeys(texto))

        estres = [c.entrada[0] for c in sondear(unicos, 7).casos if c.es_estres]
        self.assertTrue(estres)
        for texto in estres:
            self.assertGreater(len(texto), 150)  # el benchmark ve la diferencia entre O(n) y O(n²)
            palabras = texto.split()
            self.assertLess(len(set(palabras)), len(palabras))  # palabras repetidas

    def test_hay_estres_con_cadenas_largas_de_prefijo_comun(self):
        import os
        from mundo_mental.sondeo import sondear

        def prefijo(palabras: list[str]) -> str:
            return os.path.commonprefix(palabras)

        estres = [c.entrada[0] for c in sondear(prefijo, 7).casos if c.es_estres]
        # Con cadenas cortas al azar el prefijo común era siempre "" y no había nada que optimizar.
        self.assertTrue(any(len(os.path.commonprefix(lista)) >= 40 and len(lista) >= 300 for lista in estres))

        fuente = ("def prefijo(palabras: list[str]) -> str:\n    if not palabras:\n        return ''\n    p = ''\n"
                  "    for i in range(len(palabras[0])):\n        c = palabras[0][i]\n        for x in palabras:\n"
                  "            if i >= len(x) or x[i] != c:\n                return p\n        p = p + c\n    return p\n")
        rapido = ("def prefijo(palabras: list[str]) -> str:\n    if not palabras:\n        return ''\n"
                  "    a, b = min(palabras), max(palabras)\n    for i, c in enumerate(a):\n        if c != b[i]:\n"
                  "            return a[:i]\n    return a\n")
        informe = EVALUADOR.evaluar(fuente, rapido, "prefijo", [])
        self.assertEqual(informe.estado, "equivalente", informe.resumen())
        self.assertGreater(informe.mejora, 0.5, informe.resumen())

    def test_sin_parametros_obligatorios_o_demasiados_el_sondeo_no_hace_nada(self):
        from mundo_mental.sondeo import sondear

        self.assertEqual(sondear(lambda: 1, 1).casos, [])
        self.assertEqual(sondear(lambda a, b, c, d, e: 1, 1).casos, [])  # 6**5 combinaciones: demasiadas

    def test_objetos_de_clases_del_propio_modulo_se_comparan_por_estructura(self):
        candidato = "def crear(x, y):\n    p = Punto(x, y)\n    return p\n"
        mismo = EVALUADOR.evaluar(MODULO_CON_CLASE, CirujanoAST.reemplazar_funcion_en_fuente(MODULO_CON_CLASE, "crear", candidato),
                                  "crear", casos((1, 2), ("a", [3])))
        self.assertEqual(mismo.estado, "equivalente", mismo.resumen())
        distinto = "def crear(x, y):\n    return Punto(y, x)\n"
        otro = EVALUADOR.evaluar(MODULO_CON_CLASE, CirujanoAST.reemplazar_funcion_en_fuente(MODULO_CON_CLASE, "crear", distinto),
                                 "crear", casos((1, 2),))
        self.assertEqual(otro.estado, "divergente")

    def test_resuelve_metodos_estaticos_por_nombre_calificado(self):
        triple = "@staticmethod\ndef doble(x):\n    return x + x\n"
        informe = EVALUADOR.evaluar(MODULO, con("Util.doble", triple), "Util.doble", casos((3,), ("ab",)))
        self.assertEqual(informe.estado, "equivalente", informe.resumen())

    def test_imports_relativos_dentro_de_un_paquete(self):
        with tempfile.TemporaryDirectory() as tmp:
            paquete = Path(tmp) / "paquete_prueba_mm"
            paquete.mkdir()
            (paquete / "__init__.py").write_text("", encoding="utf-8")
            (paquete / "aux.py").write_text("def uno():\n    return 1\n", encoding="utf-8")
            fuente = "from .aux import uno\n\ndef sumar_uno(x):\n    return x + uno()\n"
            (paquete / "mod.py").write_text(fuente, encoding="utf-8")
            self.assertEqual(paquete_de(paquete / "mod.py"), "paquete_prueba_mm")
            sys.path.insert(0, tmp)
            try:
                informe = EVALUADOR.evaluar(fuente, fuente.replace("x + uno()", "uno() + x"), "sumar_uno",
                                            casos((1,), (5,)), ruta_modulo=paquete / "mod.py")
            finally:
                sys.path.remove(tmp)
            self.assertEqual(informe.estado, "equivalente", informe.resumen())


def _devuelve(x):
    return x * 2


def _explota():
    raise SystemExit(3)


class TestEjecutarEnSubproceso(unittest.TestCase):
    def test_ok_error_y_argumentos_no_serializables(self):
        self.assertEqual(ejecutar_en_subproceso(_devuelve, (21,), 30), ("ok", 42))
        estado, texto = ejecutar_en_subproceso(_explota, (), 30)
        self.assertEqual(estado, "error")
        self.assertIn("SystemExit", texto)
        estado, _ = ejecutar_en_subproceso(_devuelve, (lambda: 1,), 30)
        self.assertEqual(estado, "error")


if __name__ == "__main__":
    unittest.main()


def test_reintento_por_tiempo_si_el_original_es_lento(monkeypatch):
    from mundo_mental import evaluador as ev
    limites = []

    def falso(destino, argumentos, tiempo_limite_s):
        limites.append(tiempo_limite_s)
        return ("timeout", None) if len(limites) == 1 else ("ok", ev.InformeEvaluacion("equivalente"))

    monkeypatch.setattr(ev, "ejecutar_en_subproceso", falso)
    casos = [ev.CasoPrueba(entrada=(1,))]
    assert ev.EvaluadorAislado(tiempo_limite_s=10, reintento_por_tiempo=3).evaluar("", "", "f", casos).estado == \
        "equivalente"
    assert limites == [10, 30]
    limites.clear()
    assert ev.EvaluadorAislado(tiempo_limite_s=10).evaluar("", "", "f", casos).estado == "timeout"
    assert limites == [10]
