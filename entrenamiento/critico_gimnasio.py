"""Gimnasio del crítico: mide cuántos fallos sutiles encuentra el crítico del taller, para optimizarlo con datos.

1. Mutantes: por cada ejercicio del gimnasio se generan versiones con UN cambio pequeño (`<`→`<=`, `+1`, `and`→`or`,
   quitar un `not`…), como los errores que comete un modelo pequeño.
2. Sutiles: se quedan solo los mutantes que pasan la batería normal del fiscal (la que usa el taller) pero fallan con
   una batería enorme (mucho fuzzing + todas las entradas pequeñas). Son exactamente los fallos que solo un buen
   crítico puede encontrar. La clasificación se guarda en `<mente>/mutantes_sutiles.json` (se calcula una vez).
3. Prueba: el crítico ataca cada mutante sutil; cuenta si alguna de sus entradas (o las variaciones que el código
   deriva de ellas) lo rompe de verdad. Cada variante queda en `<mente>/critico_gimnasio.jsonl`.

    python entrenamiento/critico_gimnasio.py --clasificar            # una vez (solo CPU, sin modelo)
    python entrenamiento/critico_gimnasio.py                         # crítico completo
    python entrenamiento/critico_gimnasio.py --sin-gramatica --sin-variaciones   # ablaciones
    python entrenamiento/critico_gimnasio.py --resumen
"""
from __future__ import annotations

import argparse
import ast
import itertools
import json
import random
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mundo_mental.cirujano_ast import CirujanoAST  # noqa: E402
from mundo_mental.evaluador import EvaluadorAislado  # noqa: E402
from mundo_mental.taller import ENSAMBLE_CRITICOS, ResultadoTaller, Taller  # noqa: E402
from mundo_mental.tipos import CasoPrueba  # noqa: E402

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from taller_experimento import GIMNASIO, MENTE, bateria, semillas_de_tests  # noqa: E402

CLASIFICACION = MENTE / "mutantes_sutiles.json"
REGISTRO = MENTE / "critico_gimnasio.jsonl"

_COMPARA = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq,
            ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In, ast.Is: ast.IsNot, ast.IsNot: ast.Is}
_BINARIA = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.FloorDiv, ast.FloorDiv: ast.Mult}


class _Mutador(ast.NodeTransformer):
    """Aplica solo la mutación número `objetivo` (en orden de recorrido); con objetivo -1 solo cuenta los puntos."""

    def __init__(self, objetivo: int = -1):
        self.objetivo, self.n, self.descripcion = objetivo, 0, ""

    def _toca(self, descripcion: str) -> bool:
        actual = self.n
        self.n += 1
        if actual == self.objetivo:
            self.descripcion = descripcion
            return True
        return False

    def visit_Compare(self, nodo):
        self.generic_visit(nodo)
        for i, op in enumerate(nodo.ops):
            if type(op) in _COMPARA and self._toca(f"{type(op).__name__}→{_COMPARA[type(op)].__name__}"):
                nodo.ops[i] = _COMPARA[type(op)]()
        return nodo

    def visit_BinOp(self, nodo):
        self.generic_visit(nodo)
        if type(nodo.op) in _BINARIA and self._toca(f"{type(nodo.op).__name__}→{_BINARIA[type(nodo.op)].__name__}"):
            nodo.op = _BINARIA[type(nodo.op)]()
        return nodo

    def visit_BoolOp(self, nodo):
        self.generic_visit(nodo)
        if self._toca("and↔or"):
            nodo.op = ast.Or() if isinstance(nodo.op, ast.And) else ast.And()
        return nodo

    def visit_UnaryOp(self, nodo):
        self.generic_visit(nodo)
        if isinstance(nodo.op, ast.Not) and self._toca("quitar not"):
            return nodo.operand
        return nodo

    def visit_Constant(self, nodo):
        if isinstance(nodo.value, int) and not isinstance(nodo.value, bool):
            if self._toca(f"{nodo.value}→{nodo.value + 1}"):
                return ast.copy_location(ast.Constant(nodo.value + 1), nodo)
            if self._toca(f"{nodo.value}→{nodo.value - 1}"):
                return ast.copy_location(ast.Constant(nodo.value - 1), nodo)
        return nodo


def mutantes(funcion: str) -> List[Tuple[str, str]]:
    """(descripción, código) de cada mutante de un solo cambio."""
    contador = _Mutador()
    contador.visit(ast.parse(funcion))
    salida = []
    for i in range(contador.n):
        m = _Mutador(i)
        arbol = m.visit(ast.parse(funcion))
        ast.fix_missing_locations(arbol)
        salida.append((m.descripcion, ast.unparse(arbol)))
    return salida


# Trampas plantadas: los mutantes de un cambio no sirven en este gimnasio (el fuzzing cazó 71 de 71; los 4 restantes
# eran equivalentes). Un crítico solo aporta ante fallos en los puntos ciegos del fuzzing: entradas concretas y raras.
# Cada trampa altera el resultado solo cuando se cumple una condición así; la clasificación se queda con las que el
# fiscal deja pasar. La condición queda a la vista en el código: un buen crítico la encuentra LEYENDO.
_CONDICIONES_LISTA = [
    ("coma_dentro", "any(isinstance(e, str) and ',' in e for e in {x})"),
    ("no_ascii", "any(isinstance(e, str) and not e.isascii() for e in {x})"),
    ("larga", "len({x}) > 60"),
    ("todos_iguales", "len({x}) > 2 and all(e == {x}[0] for e in {x})"),
    ("primero_igual_ultimo", "len({x}) > 3 and {x}[0] == {x}[-1]"),
    ("entero_enorme", "any(isinstance(e, int) and abs(e) > 10 ** 6 for e in {x})"),
    ("espacio_en_borde", "any(isinstance(e, str) and e != e.strip() for e in {x})"),
]
_CONDICIONES_TEXTO = [
    ("coma_dentro", "',' in {x}"),
    ("no_ascii", "not {x}.isascii()"),
    ("larga", "len({x}) > 60"),
    ("palindromo", "len({x}) > 2 and {x} == {x}[::-1]"),
    ("espacio_en_borde", "{x} != {x}.strip()"),
    ("mayusculas", "len({x}) > 1 and {x}.isupper()"),
]
_ALTERAR = ("(r + 1 if isinstance(r, int) and not isinstance(r, bool) else (not r) if isinstance(r, bool) else "
            "r + '!' if isinstance(r, str) else r + [None] if isinstance(r, list) else 0)")


def trampas(funcion: str, tipos: Dict[str, type]) -> List[Tuple[str, str]]:
    """(descripción, código) con el original intacto dentro y un resultado alterado bajo una condición rara."""
    fn = ast.parse(funcion).body[0]
    params = [a.arg for a in fn.args.args]
    firma = ", ".join(params)
    cuerpo = "\n".join("        " + linea for linea in ast.unparse(ast.Module(body=fn.body, type_ignores=[])).splitlines())
    salida = []
    for p in params:
        condiciones = _CONDICIONES_LISTA if tipos.get(p) is list else _CONDICIONES_TEXTO if tipos.get(p) is str else []
        for nombre, plantilla in condiciones:
            cond = plantilla.format(x=p)
            codigo = (f"def {fn.name}({firma}):\n    def _calcular({firma}):\n{cuerpo}\n"
                      f"    r = _calcular({firma})\n    try:\n        rara = {cond}\n    except Exception:\n"
                      f"        rara = False\n    if rara:\n        return {_ALTERAR}\n    return r\n")
            salida.append((f"trampa:{nombre}({p})", codigo))
    return salida


def _tipos_de_parametros(funcion: str, semillas: List[Tuple[Any, ...]]) -> Dict[str, type]:
    params = [a.arg for a in ast.parse(funcion).body[0].args.args]
    tipos: Dict[str, type] = {}
    for i, p in enumerate(params):
        valores = [s[i] for s in semillas if len(s) > i]
        if valores and all(isinstance(v, list) for v in valores):
            tipos[p] = list
        elif valores and all(isinstance(v, str) for v in valores):
            tipos[p] = str
    return tipos


def bateria_enorme(funcion: str, fuente: str) -> List[Tuple[Any, ...]]:
    """Mucho fuzzing + todas las listas pequeñas sobre un alfabeto con los casos que rompen (vacíos, ceros, repes)."""
    random.seed(99)
    from mundo_mental.curiosidad import Curiosidad
    casos = [c.entrada for c in Curiosidad(MENTE).generar_bateria_adversaria(
        funcion, semillas_de_tests(funcion), volumen_fuzz=3000, codigo_fuente_oraculo=fuente)]
    n_param = len(ast.parse(CirujanoAST.extraer_codigo_funcion(fuente, funcion)).body[0].args.args)
    semillas = semillas_de_tests(funcion)
    if semillas and n_param == 1 and isinstance(semillas[0][0], (list, str)):
        if isinstance(semillas[0][0], str):
            alfabeto: List[Any] = ["a", "b", " ", "A"]
            casos += [("".join(t),) for n in range(5) for t in itertools.product(alfabeto, repeat=n)]
        else:
            muestra = [x for s in semillas for x in s[0]]
            if all(isinstance(x, str) for x in muestra):
                alfabeto = ["", "a", "b", "ab", ","]
            else:
                alfabeto = [0, 1, -1, 2]
            casos += [(list(t),) for n in range(5) for t in itertools.product(alfabeto, repeat=n)]
    # Testigos: entradas que activan cada condición rara (derivadas de las semillas), para que la batería enorme
    # sepa distinguir una trampa alcanzable de un cambio equivalente.
    for semilla in semillas:
        for i, valor in enumerate(semilla):
            extra: List[Any] = []
            if isinstance(valor, list):
                base = valor or ["a"]
                extra = [base + [",x"], base + ["ñ"], base + [" a"], base + [10 ** 7], (base * 70)[:70],
                         [base[0]] * 3, base + base[:1] + base[:1], [base[0], "b", "c", base[0]]]
            elif isinstance(valor, str):
                extra = [valor + ",", valor + "ñ", " " + valor, "aba", (valor or "a") * 70, "AB"]
            for v in extra:
                nuevo = list(semilla)
                nuevo[i] = v
                casos.append(tuple(nuevo))
    return casos


def _comparar(fuente: str, modulo: str, nombre: str, entradas, evaluador, ruta: Optional[str] = None) -> str:
    return evaluador.evaluar(fuente, modulo, nombre, [CasoPrueba(entrada=tuple(a)) for a in entradas],
                             ruta_modulo=ruta).estado


# ------------------------------------------------------------------ objetivos reales del proyecto
# En el gimnasio de ejercicios el fuzzing del fiscal cazó TODO (mutantes y trampas: ['a,b'], ['ñ'], [' '], 2**63-1…).
# El crítico solo puede aportar donde el fuzzing es ciego: entradas con estructura (código, respuestas de un modelo,
# formatos). Un texto aleatorio nunca forma un bloque ```python con un `def` dentro; un crítico que lee el código, sí.

_CODIGO_A = "def f(xs):\n    s = ''\n    for x in xs:\n        s += x\n    return s\n"
_CODIGO_B = "def g(a, b):\n    for i in range(len(a)):\n        if a[i] in b:\n            return i\n    return -1\n"
_CODIGO_C = "async def h(x):\n    while x:\n        x.pop(0)\n    return sorted(x)[0]\n"
_RESP_A = "Sure:\n```python\n" + _CODIGO_A + "```\nDone."
_RESP_B = "```\npip install x\n```\n```py\n" + _CODIGO_B + "```"
_RESP_C = "Here it is:\n" + _CODIGO_B
_CODIGOS = [_CODIGO_A, _CODIGO_B, _CODIGO_C, "", "x = 1\n", _CODIGO_A + "\n" + _CODIGO_B, _CODIGO_A * 30,
            "def f(x):\n    return list(set(x))\n", "class K:\n    def m(self):\n        return 1\n"]

OBJETIVOS_REALES: Dict[str, Dict[str, Any]] = {
    "extraer_codigo": {
        "ruta": "mundo_mental/modelos.py",
        "semillas": [(_RESP_A,), (_CODIGO_A,)],
        "testigos": [(t,) for t in [_RESP_A, _RESP_B, _RESP_C, _CODIGO_A, _CODIGO_B, _CODIGO_C, "", "   ", "solo prosa",
                                    "```python\n```", "```py\nx = 1\n```\n```python\ndef h():\n    pass\n```",
                                    "prosa\nasync def a():\n    return 1", "```PYTHON\ndef z():\n    pass\n```",
                                    "def roto(:\n", "texto\n  def sangrado():\n    pass"]],
    },
    "parsear_entradas": {
        "ruta": "mundo_mental/taller.py",
        "semillas": [("INPUT: ['', 'a']\nINPUT: []\n", 1, 6)],
        "testigos": [(t, n, m) for t in ["INPUT: ['', 'a']\n- INPUT: []\nINPUT: [1, 2]\n", "```python\n['x']\n['y', 'z']\n```",
                                          "INPUT: f([1], 2)\nINPUT: ([3], 4)\n", "", "INPUT: 1\nINPUT: 1\nINPUT: 2",
                                          "1. INPUT: 'x'", "INPUT: (1,)", "texto", "INPUT: f('a')", "* [True, None]",
                                          "INPUT: [1, 2]\nINPUT: [3, 4]\nINPUT: [5, 6]"]
                     for n in (1, 2) for m in (2, 6)],
    },
    "anti_patrones_restantes": {"ruta": "mundo_mental/corazon.py", "semillas": [(_CODIGO_A,)],
                                "testigos": [(c,) for c in _CODIGOS]},
    "firma_de_luz": {"ruta": "mundo_mental/visor/datos.py", "semillas": [(_CODIGO_A,)],
                     "testigos": [(c,) for c in _CODIGOS]},
    "_recortar": {"ruta": "mundo_mental/prompt_reforma.py", "semillas": [(_CODIGO_A,)],
                  "testigos": [(c,) for c in _CODIGOS]},
    "medir_complejidad": {"ruta": "mundo_mental/adopcion.py", "semillas": [(_CODIGO_A, "f")],
                          "testigos": [(_CODIGO_A, "f"), (_CODIGO_B, "g"), (_CODIGO_B, "f"), ("", "f"),
                                       (_CODIGO_A + _CODIGO_B, "g"), (_CODIGO_C, "h"), ("def f(:", "f")]},
}

REPO = AQUI.parent


def _objetivos(nombres: List[str], reales: bool) -> List[Dict[str, Any]]:
    """Cada objetivo: fuente del módulo, ruta, batería normal del fiscal y batería enorme para clasificar."""
    import random as _r
    from mundo_mental.curiosidad import Curiosidad
    if not reales:
        fuente = (GIMNASIO / "ejercicios.py").read_text(encoding="utf-8")
        return [{"nombre": n, "fuente": fuente, "ruta": None, "normal": bateria(n, fuente),
                 "enorme": bateria_enorme(n, fuente), "semillas": semillas_de_tests(n)} for n in nombres]
    salida = []
    for n in nombres:
        o = OBJETIVOS_REALES[n]
        ruta = REPO / o["ruta"]
        fuente = ruta.read_text(encoding="utf-8")
        _r.seed(4321)
        # El fiscal recibe lo que recibiría en el camino real: un par de semillas y fuzzing.
        normal = [c.entrada for c in Curiosidad(MENTE).generar_bateria_adversaria(
            n, list(o["semillas"]), volumen_fuzz=200, codigo_fuente_oraculo=CirujanoAST.extraer_codigo_funcion(fuente, n))]
        enorme = normal + list(o["testigos"]) + [v for t in o["testigos"] for v in _variar_texto(t)]
        salida.append({"nombre": n, "fuente": fuente, "ruta": str(ruta), "normal": normal, "enorme": enorme,
                       "semillas": list(o["semillas"])})
    return salida


def _variar_texto(args: Tuple[Any, ...]) -> List[Tuple[Any, ...]]:
    """Variaciones de los testigos de texto (vaciar, duplicar, CRLF, espacios) para la batería enorme."""
    salida = []
    for i, v in enumerate(args):
        if isinstance(v, str):
            for nuevo in (v + v, v.replace("\n", "\r\n"), "  " + v, v.strip(), v.upper(), v[: len(v) // 2]):
                t = list(args)
                t[i] = nuevo
                salida.append(tuple(t))
    return salida


def clasificar(nombres: List[str], reales: bool = False) -> Dict[str, Any]:
    ev = EvaluadorAislado(tiempo_limite_s=90, rondas=1, presupuesto_benchmark_s=0.1, minimo_casos_validos=1)
    sutiles = []
    for o in _objetivos(nombres, reales):
        nombre, fuente, ruta = o["nombre"], o["fuente"], o["ruta"]
        funcion = CirujanoAST.extraer_codigo_funcion(fuente, nombre)
        cuenta = {"total": 0, "atrapados_por_fiscal": 0, "equivalentes": 0, "sutiles": 0}
        tipos = _tipos_de_parametros(funcion, o["semillas"])
        for descripcion, codigo in mutantes(funcion) + trampas(funcion, tipos):
            cuenta["total"] += 1
            try:
                modulo = CirujanoAST.reemplazar_funcion_en_fuente(fuente, nombre, codigo)
            except Exception:  # noqa: BLE001
                continue
            if _comparar(fuente, modulo, nombre, o["normal"], ev, ruta) != "equivalente":
                cuenta["atrapados_por_fiscal"] += 1
                continue
            if _comparar(fuente, modulo, nombre, o["enorme"], ev, ruta) == "equivalente":
                cuenta["equivalentes"] += 1  # probablemente equivalente de verdad: no es un fallo
                continue
            cuenta["sutiles"] += 1
            sutiles.append({"funcion": nombre, "ruta": o["ruta"] and str(Path(o["ruta"]).relative_to(REPO)),
                            "mutacion": descripcion, "codigo": codigo})
        print(f"{nombre:<24} {cuenta}", flush=True)
    archivo = CLASIFICACION.with_name("mutantes_sutiles_reales.json") if reales else CLASIFICACION
    datos = {"fecha": datetime.now().isoformat(timespec="seconds"), "sutiles": sutiles}
    archivo.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(sutiles)} mutantes sutiles → {archivo}")
    return datos


def probar(variante: str, usar_gramatica: bool, amplificar: bool, limite: Optional[int],
           reales: bool = False, mostrar_diff: bool = False,
           formato: bool = False, ensamble: bool = False) -> Dict[str, Any]:
    from mundo_mental.modelos import crear_modelo
    archivo = CLASIFICACION.with_name("mutantes_sutiles_reales.json") if reales else CLASIFICACION
    sutiles = json.loads(archivo.read_text(encoding="utf-8"))["sutiles"][:limite]
    taller = Taller(crear_modelo(MENTE), usar_gramatica=usar_gramatica, amplificar=amplificar,
                    mostrar_diff=mostrar_diff, ensamble=ENSAMBLE_CRITICOS if ensamble else None)
    cazados, por_funcion, inicio, llamadas = 0, {}, time.monotonic(), []
    for m in sutiles:
        nombre = m["funcion"]
        ruta = REPO / m["ruta"] if m.get("ruta") else None
        fuente = (ruta or GIMNASIO / "ejercicios.py").read_text(encoding="utf-8")
        taller.ruta_modulo = str(ruta) if ruta else None
        funcion = CirujanoAST.extraer_codigo_funcion(fuente, nombre)
        n_param = len(ast.parse(funcion).body[0].args.args)
        modulo = CirujanoAST.reemplazar_funcion_en_fuente(fuente, nombre, m["codigo"])
        res = ResultadoTaller(exito=False)
        muestras = OBJETIVOS_REALES[nombre]["semillas"] if reales else semillas_de_tests(nombre)
        rotura = taller._atacar_codigo(res, funcion, m["codigo"], fuente, modulo, nombre, n_param,
                                       muestras=muestras if formato or ensamble else ())
        cazado = rotura is not None
        cazados += cazado
        por_funcion.setdefault(nombre, [0, 0])
        por_funcion[nombre][0] += 1
        por_funcion[nombre][1] += cazado
        origen = next((a.origen for a in res.ataques if a.rompio), None)
        llamadas.append({"funcion": nombre, "mutacion": m["mutacion"], "cazado": cazado, "por": origen,
                         "propuestas": [a.entrada for a in res.ataques if a.origen == "codigo"][:6]})
        print(f"{'CAZADO' if cazado else 'escapa'} {nombre:<24} {m['mutacion']:<28} por={origen}", flush=True)
    fila = {"fecha": datetime.now().isoformat(timespec="seconds"), "variante": variante + ("@reales" if reales else ""),
            "cazados": cazados, "total": len(sutiles), "segundos": round(time.monotonic() - inicio),
            "por_funcion": por_funcion, "detalle": llamadas}
    with REGISTRO.open("a", encoding="utf-8") as f:
        f.write(json.dumps(fila, ensure_ascii=False) + "\n")
    print(f"--> {fila['variante']}: {cazados}/{len(sutiles)} cazados en {fila['segundos']} s")
    return fila


def main(argv=None) -> int:
    sys.path.insert(0, str(AQUI))
    from entrenar import listar_ejercicios
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--clasificar", action="store_true")
    p.add_argument("--reales", action="store_true", help="Funciones reales del proyecto en vez del gimnasio")
    p.add_argument("--funciones", help="Separadas por comas (por defecto, todas)")
    p.add_argument("--sin-gramatica", action="store_true")
    p.add_argument("--sin-variaciones", action="store_true", help="Solo las entradas del modelo, sin amplificar")
    p.add_argument("--con-diff", action="store_true", help="El crítico ve qué líneas cambiaron")
    p.add_argument("--con-formato", action="store_true", help="El crítico ve entradas reales bien formadas")
    p.add_argument("--ensamble", action="store_true", help="Varios críticos con encuadres distintos (unión)")
    p.add_argument("--limite", type=int)
    p.add_argument("--resumen", action="store_true")
    a = p.parse_args(argv)
    if a.resumen:
        for linea in REGISTRO.read_text(encoding="utf-8").splitlines() if REGISTRO.is_file() else []:
            r = json.loads(linea)
            print(f"{r['fecha']} {r['variante']:<34} {r['cazados']}/{r['total']}  {r['segundos']} s  {r['por_funcion']}")
        return 0
    if a.clasificar:
        todas = list(OBJETIVOS_REALES) if a.reales else listar_ejercicios()
        clasificar(a.funciones.split(",") if a.funciones else todas, a.reales)
        return 0
    partes = [x for x, on in (("sin_gramatica", a.sin_gramatica), ("sin_variaciones", a.sin_variaciones),
                              ("con_diff", a.con_diff), ("con_formato", a.con_formato), ("ensamble", a.ensamble)) if on] or ["completo"]
    probar("+".join(partes), not a.sin_gramatica, not a.sin_variaciones, a.limite, a.reales, a.con_diff, a.con_formato, a.ensamble)
    return 0


if __name__ == "__main__":
    sys.exit(main())
