"""Ralentizador: fabrica ejercicios con la solución conocida, deshaciendo optimizaciones.

Toma las versiones rápidas que ya se adoptaron (`entrenamiento/datos/pares.jsonl`, de `minar_datos.py`) y les aplica
transformaciones INVERSAS de las jugadas que hacen rápido el código:

- `set_a_lista`: `set(x)`/`{…}`/`.add` → `list(x)`/`[…]`/`.append` (pertenencia lineal).
- `counter_a_count`: `Counter(x)` → `{k: x.count(k) for k in x}` (cuadrático).
- `get_a_busqueda`: `d.get(k, v)` → recorrer `d.items()` buscando la clave.
- `deque_a_lista`: `deque`/`popleft`/`appendleft` → lista/`pop(0)`/`insert(0, …)`.
- `quitar_cache`: quita `@lru_cache`/`@cache`.
- `meter_invariante`: un nombre calculado una vez antes de un bucle se recalcula en cada uso dentro del bucle.

Cada variante solo se acepta si, en un proceso aparte, da exactamente lo mismo que la rápida en ≥ 20 entradas
generadas (mismas salidas y mismas excepciones) y es al menos 1,5× más lenta. Salida: un gimnasio nuevo,
`entrenamiento/gimnasio_sintetico/` (ejercicios + tests con resultados de la versión rápida) y
`soluciones.jsonl`, que dice qué jugada deshace cada ejercicio: datos etiquetados para la colmena.

    python entrenamiento/ralentizador.py [--max 60] [--combinar]
"""
from __future__ import annotations

import argparse
import ast
import copy
import json
import random
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

PARES = AQUI / "datos" / "pares.jsonl"
DESTINO = AQUI / "gimnasio_sintetico"
MINIMO_ENTRADAS = 20
FACTOR_MINIMO = 1.5


# ------------------------------------------------------------------ transformaciones inversas

def _funcion(arbol: ast.Module) -> Optional[ast.FunctionDef]:
    return next((n for n in arbol.body if isinstance(n, ast.FunctionDef)), None)


def set_a_lista(fn: ast.FunctionDef) -> bool:
    cambio = False
    for n in ast.walk(fn):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("set", "frozenset"):
            n.func = ast.Name("list", ast.Load())
            cambio = True
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add" and len(n.args) == 1:
            n.func.attr = "append"
            cambio = True
    for padre in ast.walk(fn):
        for campo, valor in ast.iter_fields(padre):
            if isinstance(valor, ast.Set):
                setattr(padre, campo, ast.List(valor.elts, ast.Load()))
                cambio = True
            elif isinstance(valor, ast.SetComp):
                setattr(padre, campo, ast.ListComp(valor.elt, valor.generators))
                cambio = True
            elif isinstance(valor, list):
                for i, v in enumerate(valor):
                    if isinstance(v, ast.Set):
                        valor[i] = ast.List(v.elts, ast.Load())
                        cambio = True
                    elif isinstance(v, ast.SetComp):
                        valor[i] = ast.ListComp(v.elt, v.generators)
                        cambio = True
    return cambio


def counter_a_count(fn: ast.FunctionDef) -> bool:
    cambio = False
    for padre in ast.walk(fn):
        for campo, valor in ast.iter_fields(padre):
            hijos = valor if isinstance(valor, list) else [valor]
            for i, n in enumerate(hijos):
                if (isinstance(n, ast.Call) and len(n.args) == 1 and not n.keywords
                        and ((isinstance(n.func, ast.Name) and n.func.id == "Counter")
                             or (isinstance(n.func, ast.Attribute) and n.func.attr == "Counter"))):
                    seq = ast.Call(ast.Name("list", ast.Load()), [n.args[0]], [])
                    nuevo = ast.parse("(lambda _s: {_k: _s.count(_k) for _k in _s})(0)", mode="eval").body
                    nuevo.args = [seq]
                    if isinstance(valor, list):
                        valor[i] = nuevo
                    else:
                        setattr(padre, campo, nuevo)
                    cambio = True
    return cambio


def get_a_busqueda(fn: ast.FunctionDef) -> bool:
    cambio = False
    for padre in ast.walk(fn):
        for campo, valor in ast.iter_fields(padre):
            hijos = valor if isinstance(valor, list) else [valor]
            for i, n in enumerate(hijos):
                if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get"
                        and 1 <= len(n.args) <= 2 and not n.keywords):
                    defecto = n.args[1] if len(n.args) == 2 else ast.Constant(None)
                    nuevo = ast.parse("next((_v for _c, _v in D.items() if _c == K), X)", mode="eval").body
                    gen = nuevo.args[0]
                    gen.generators[0].iter.func.value = n.func.value
                    gen.generators[0].ifs[0].comparators[0] = n.args[0]
                    nuevo.args[1] = defecto
                    if isinstance(valor, list):
                        valor[i] = nuevo
                    else:
                        setattr(padre, campo, nuevo)
                    cambio = True
    return cambio


def deque_a_lista(fn: ast.FunctionDef) -> bool:
    cambio = False
    for n in ast.walk(fn):
        if isinstance(n, ast.Call):
            f = n.func
            if (isinstance(f, ast.Name) and f.id == "deque") or (isinstance(f, ast.Attribute) and f.attr == "deque"):
                n.func = ast.Name("list", ast.Load())
                n.args = n.args[:1]
                n.keywords = []
                cambio = True
            elif isinstance(f, ast.Attribute) and f.attr == "popleft" and not n.args:
                f.attr = "pop"
                n.args = [ast.Constant(0)]
                cambio = True
            elif isinstance(f, ast.Attribute) and f.attr == "appendleft" and len(n.args) == 1:
                f.attr = "insert"
                n.args = [ast.Constant(0), n.args[0]]
                cambio = True
    return cambio


def quitar_cache(fn: ast.FunctionDef) -> bool:
    antes = len(fn.decorator_list)
    fn.decorator_list = [d for d in fn.decorator_list if "cache" not in ast.unparse(d)]
    return len(fn.decorator_list) < antes


def _asignado_una_vez(fn: ast.FunctionDef, nombre: str) -> bool:
    destinos = [t for n in ast.walk(fn) for t in
                (n.targets if isinstance(n, ast.Assign) else [getattr(n, "target", None)])
                if isinstance(t, ast.Name) and t.id == nombre
                and isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.For, ast.NamedExpr))]
    return len(destinos) == 1


def meter_invariante(fn: ast.FunctionDef) -> bool:
    """`s = expr` en el cuerpo principal, luego un bucle que usa `s` → cada uso de `s` en el bucle recalcula expr.
    Solo si `s` se asigna una vez, no se muta con métodos y los nombres de `expr` no se reasignan en el bucle."""
    cambio = False
    for i, sent in enumerate(fn.body):
        if not (isinstance(sent, ast.Assign) and len(sent.targets) == 1 and isinstance(sent.targets[0], ast.Name)):
            continue
        nombre = sent.targets[0].id
        if not isinstance(sent.value, (ast.Call, ast.ListComp, ast.SetComp, ast.DictComp, ast.BinOp)):
            continue
        if not _asignado_una_vez(fn, nombre):
            continue
        usados = {n.id for n in ast.walk(sent.value) if isinstance(n, ast.Name)}
        antes = cambio
        cambio = False
        for bucle in fn.body[i + 1:]:
            if not isinstance(bucle, (ast.For, ast.While)):
                continue
            escritos = {n.id for n in ast.walk(bucle) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
            mutado = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                         and isinstance(n.func.value, ast.Name) and n.func.value.id in (usados | {nombre})
                         and n.func.attr not in ("get", "count", "index", "keys", "values", "items", "copy")
                         for n in ast.walk(bucle))
            if escritos & (usados | {nombre}) or mutado:
                continue
            cuerpo = bucle.body if isinstance(bucle, ast.For) else [bucle]
            for sub in cuerpo:
                for padre in ast.walk(sub):
                    for campo, valor in ast.iter_fields(padre):
                        hijos = valor if isinstance(valor, list) else [valor]
                        for j, n in enumerate(hijos):
                            if isinstance(n, ast.Name) and n.id == nombre and isinstance(n.ctx, ast.Load):
                                nuevo = copy.deepcopy(sent.value)
                                if isinstance(valor, list):
                                    valor[j] = nuevo
                                else:
                                    setattr(padre, campo, nuevo)
                                cambio = True
        if cambio and not any(isinstance(n, ast.Name) and n.id == nombre and isinstance(n.ctx, ast.Load)
                              for n in ast.walk(fn)):
            fn.body.remove(sent)  # ya no se usa fuera del bucle: sin pistas sobrantes en el ejercicio
            return True
        cambio = cambio or antes
    return cambio


def _sustituir_llamadas(fn: ast.FunctionDef, cambiar: Callable[[ast.Call], Optional[ast.AST]]) -> bool:
    """Reemplaza cada llamada para la que `cambiar` devuelve un nodo nuevo (de dentro hacia fuera)."""
    hecho = False

    class T(ast.NodeTransformer):
        def visit_Call(self, nodo):
            nonlocal hecho
            self.generic_visit(nodo)
            nuevo = cambiar(nodo)
            if nuevo is None:
                return nodo
            hecho = True
            return nuevo

    T().visit(fn)
    return hecho


def join_a_suma(fn: ast.FunctionDef) -> bool:
    """`SEP.join(X)` (SEP texto literal) → concatenación repetida, cuadrática, con las mismas excepciones."""
    def cambiar(n: ast.Call) -> Optional[ast.AST]:
        f = n.func
        if not (isinstance(f, ast.Attribute) and f.attr == "join" and isinstance(f.value, ast.Constant)
                and isinstance(f.value.value, str) and len(n.args) == 1 and not n.keywords):
            return None
        plantilla = ast.parse("__import__('functools').reduce(lambda _a, _b: _a + _b, "
                              "(S + _x if _i else _x for _i, _x in enumerate(X)), '')", mode="eval").body
        gen = plantilla.args[1]
        gen.elt.body.left = f.value
        gen.generators[0].iter.args[0] = n.args[0]
        return plantilla
    return _sustituir_llamadas(fn, cambiar)


def bisect_a_lineal(fn: ast.FunctionDef) -> bool:
    """`bisect_left/right(L, x)` → primer índice por recorrido lineal (igual en listas ordenadas)."""
    def cambiar(n: ast.Call) -> Optional[ast.AST]:
        f = n.func
        nombre = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
        if nombre not in ("bisect_left", "bisect_right", "bisect") or len(n.args) != 2 or n.keywords:
            return None
        op = ">=" if nombre == "bisect_left" else ">"
        nuevo = ast.parse(f"next((_i for _i, _v in enumerate(L) if _v {op} X), len(L))", mode="eval").body
        lista, x = n.args
        nuevo.args[0].generators[0].iter.args[0] = lista
        nuevo.args[0].generators[0].ifs[0].comparators[0] = x
        nuevo.args[1].args[0] = copy.deepcopy(lista)
        return nuevo
    return _sustituir_llamadas(fn, cambiar)


INVERSAS: Dict[str, Callable[[ast.FunctionDef], bool]] = {
    "set_a_lista": set_a_lista,
    "counter_a_count": counter_a_count,
    "get_a_busqueda": get_a_busqueda,
    "deque_a_lista": deque_a_lista,
    "quitar_cache": quitar_cache,
    "meter_invariante": meter_invariante,
    "join_a_suma": join_a_suma,
    "bisect_a_lineal": bisect_a_lineal,
}

# La jugada que DESHACE cada inversa (lo que un explorador debería aprender a elegir).
JUGADA = {
    "set_a_lista": "conjunto_para_pertenencia",
    "counter_a_count": "counter_para_count",
    "get_a_busqueda": "diccionario_por_clave",
    "deque_a_lista": "deque_para_cola",
    "quitar_cache": "memoizar",
    "meter_invariante": "sacar_invariante",
    "join_a_suma": "join_para_concatenar",
    "bisect_a_lineal": "busqueda_binaria",
}


def variantes(codigo: str, combinar: bool = False) -> List[Tuple[str, str]]:
    """(nombres de inversas aplicadas, código lento) por cada inversa que cambia algo (y pares si `combinar`)."""
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return []
    if _funcion(arbol) is None:
        return []
    salida, vistos = [], {ast.unparse(arbol)}
    nombres = list(INVERSAS)
    grupos = [[n] for n in nombres] + ([[a, b] for k, a in enumerate(nombres) for b in nombres[k + 1:]]
                                       if combinar else [])
    for grupo in grupos:
        nuevo = copy.deepcopy(arbol)
        fn = _funcion(nuevo)
        try:
            if not all(INVERSAS[g](fn) for g in grupo):
                continue
        except Exception:  # noqa: BLE001 - una inversa que no sabe tratar el caso no se aplica
            continue
        ast.fix_missing_locations(nuevo)
        texto = ast.unparse(nuevo)
        if texto not in vistos:
            vistos.add(texto)
            salida.append(("+".join(grupo), texto))
    return salida


# ------------------------------------------------------------------ validación (en un proceso aparte)

def _resultado(fn: Callable, args: Tuple) -> Tuple[str, Any]:
    try:
        return ("ok", fn(*copy.deepcopy(args)))
    except Exception as err:  # noqa: BLE001
        return ("exc", type(err).__name__)


def _cargar(codigo: str, nombre: str) -> Callable:
    espacio: Dict[str, Any] = {}
    exec(compile("from collections import Counter, defaultdict, deque\nimport heapq, bisect, itertools, functools\n"
                 "from functools import lru_cache, cache\n" + codigo, "<ejercicio>", "exec"), espacio)
    return espacio[nombre]


def _entradas(rapido: str, nombre: str, n: int = 150) -> List[Tuple]:
    from mundo_mental.curiosidad import Curiosidad
    import tempfile
    random.seed(1234)
    with tempfile.TemporaryDirectory() as tmp:
        casos = Curiosidad(tmp).generar_bateria_adversaria(nombre, [], volumen_fuzz=n, codigo_fuente_oraculo=rapido)
    return [c.entrada for c in casos]


def validar(rapido: str, lento: str, nombre: str, solo_mas_simple: bool = False) -> Dict[str, Any]:
    """Se ejecuta en un subproceso. Equivalencia en entradas generadas + factor de lentitud en las más grandes.

    Con `solo_mas_simple` no se exige el factor mínimo (lo comprueba quien llama, junto con la complejidad): para
    nacimientos de reglas que simplifican sin ser más lentas, como las del criterio de adopción del juez."""
    f_rap, f_len = _cargar(rapido, nombre), _cargar(lento, nombre)
    validas, casos = 0, []
    for args in _entradas(rapido, nombre):
        r = _resultado(f_rap, args)
        if r[0] == "ok":
            validas += 1
        lento = _resultado(f_len, args)
        if lento != r:
            return {"ok": False, "motivo": "distinto", "entrada": repr(args)[:200],
                    "esperado": repr(r)[:200], "obtenido": repr(lento)[:200]}
        casos.append((args, r))
    if validas < MINIMO_ENTRADAS:
        return {"ok": False, "motivo": f"solo {validas} entradas válidas"}
    # El nacimiento de neuronas y la fábrica de pares pasan también por el atacante del juez.
    from mundo_mental.atacante import atacar
    from mundo_mental.evaluador import _compara, _llamar
    from mundo_mental.sondeo import Sondeo, familias_declaradas
    from mundo_mental.tipos import CasoPrueba
    import zlib

    semillas = [CasoPrueba(entrada=args) for args, resultado in casos if resultado[0] == "ok"]
    contraejemplo, _ = atacar(f_len, f_rap, semillas, Sondeo(declaradas=familias_declaradas(f_len)),
                             zlib.crc32(nombre.encode("utf-8")), _compara, _llamar)
    if contraejemplo is not None:
        return {"ok": False, "motivo": "distinto", "entrada": repr(contraejemplo)[:200],
                "esperado": repr(_resultado(f_len, contraejemplo))[:200],
                "obtenido": repr(_resultado(f_rap, contraejemplo))[:200]}
    grandes = sorted((c for c in casos if c[1][0] == "ok"), key=lambda c: len(repr(c[0])))[-10:]

    def medir(fn):
        t = time.perf_counter()
        for _ in range(3):
            for args, _r in grandes:
                fn(*copy.deepcopy(args))
        return time.perf_counter() - t

    t_rap, t_len = min(medir(f_rap) for _ in range(3)), min(medir(f_len) for _ in range(3))
    factor = t_len / max(t_rap, 1e-9)
    if factor < FACTOR_MINIMO and not solo_mas_simple:
        return {"ok": False, "motivo": f"solo {factor:.2f}x más lenta", "factor": round(factor, 2)}
    ejemplos = []
    for args, r in casos:
        if r[0] == "ok" and len(ejemplos) < 6:
            try:
                if len(repr(args)) < 300 and len(repr(r[1])) < 300 and ast.literal_eval(repr((args, r[1]))) == (args, r[1]):
                    ejemplos.append((repr(args), repr(r[1])))
            except (ValueError, SyntaxError, RecursionError, MemoryError):
                continue
    ok = len(ejemplos) >= 3 and factor >= (0.95 if solo_mas_simple else FACTOR_MINIMO)
    return {"ok": ok, "motivo": "pocos ejemplos literales" if len(ejemplos) < 3 else "" if ok else f"{factor:.2f}x",
            "factor": round(factor, 2), "ejemplos": ejemplos}


# ------------------------------------------------------------------ gimnasio

def _de_archivos(rutas: List[Path]) -> List[Tuple[str, str]]:
    """(nombre, código) de cada función de nivel superior de unos .py (p. ej. funciones rápidas escritas aparte)."""
    salida = []
    for ruta in rutas:
        texto = ruta.read_text(encoding="utf-8")
        try:
            arbol = ast.parse(texto)
        except SyntaxError:
            continue
        for n in arbol.body:
            if isinstance(n, ast.FunctionDef):
                salida.append((n.name, ast.get_source_segment(texto, n) or ast.unparse(n)))
    return salida


def _rapidas() -> List[Tuple[str, str]]:
    """(nombre, código) de la mejor versión rápida de cada función minada."""
    mejores: Dict[str, Tuple[float, str]] = {}
    for linea in PARES.read_text(encoding="utf-8").splitlines():
        p = json.loads(linea)
        try:
            fn = _funcion(ast.parse(p["despues"]))
        except SyntaxError:
            continue
        if fn is None:
            continue
        mejora = p.get("mejora") or 0.0
        if fn.name not in mejores or mejora > mejores[fn.name][0]:
            mejores[fn.name] = (mejora, p["despues"])
    return sorted((n, c) for n, (_m, c) in mejores.items())


def escribir_gimnasio(ejercicios: List[Dict[str, Any]], destino: Path = DESTINO) -> None:
    (destino / "tests").mkdir(parents=True, exist_ok=True)
    cabecera = ('"""Gimnasio sintético: versiones rápidas ya conocidas, ralentizadas a propósito por ralentizador.py.\n\n'
                'Cada función es equivalente a una versión rápida verificada; la jugada que la arregla está en\n'
                'soluciones.jsonl (no la mires desde el entrenamiento: es el examen)."""\n'
                "from collections import Counter, defaultdict, deque\n"
                "import heapq, bisect, itertools, functools\n"
                "from functools import lru_cache, cache\n\n\n")
    (destino / "ejercicios.py").write_text(cabecera + "\n\n\n".join(e["codigo"].strip() for e in ejercicios) + "\n",
                                           encoding="utf-8")
    pruebas = ['"""Contrato del gimnasio sintético: resultados de la versión rápida original."""',
               "import sys", "import unittest", "from pathlib import Path", "",
               "sys.path.insert(0, str(Path(__file__).resolve().parent.parent))",
               "import ejercicios as e  # noqa: E402", "", "", "class TestSintetico(unittest.TestCase):"]
    for ej in ejercicios:
        pruebas.append(f"    def test_{ej['nombre']}(self):")
        for args, salida in ej["ejemplos"]:
            pruebas.append(f"        self.assertEqual(e.{ej['nombre']}(*{args}), {salida})")
        pruebas.append("")
    (destino / "tests" / "test_ejercicios.py").write_text("\n".join(pruebas) + "\n", encoding="utf-8")
    (destino / "tests" / "__init__.py").write_text("", encoding="utf-8")
    with (destino / "soluciones.jsonl").open("w", encoding="utf-8") as f:
        for ej in ejercicios:
            f.write(json.dumps({k: ej[k] for k in ("nombre", "origen", "inversas", "jugadas", "factor", "rapido")},
                               ensure_ascii=False) + "\n")


def _renombrar(codigo: str, nuevo: str) -> str:
    arbol = ast.parse(codigo)
    fn = _funcion(arbol)
    viejo = fn.name
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and n.id == viejo:
            n.id = nuevo  # recursión
    fn.name = nuevo
    return ast.unparse(arbol)


def _jugada_por_diferencia(lento: str, rapido: str) -> str:
    """Jugada que lleva de la lenta a la rápida, deducida de lo que la rápida añade (como en los pares minados)."""
    sys.path.insert(0, str(AQUI))
    from explorador import etiqueta_real
    from minar_datos import analizar
    par = analizar({"funcion": "", "antes": lento, "despues": rapido})
    return (etiqueta_real(par) if par else "") or "otra"


def main(argv=None) -> int:
    from mundo_mental.evaluador import ejecutar_en_subproceso
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--max", type=int, default=60, help="Máximo de ejercicios")
    parser.add_argument("--combinar", action="store_true", help="También pares de inversas")
    parser.add_argument("--fuente", nargs="*", type=Path, default=[],
                        help="Además de los pares minados, funciones rápidas de estos .py")
    parser.add_argument("--destino", type=Path, default=DESTINO)
    parser.add_argument("--lentas", nargs="*", type=Path, default=[],
                        help="Versiones lentas escritas aparte (mismo nombre que la rápida de --fuente): se emparejan "
                             "en vez de aplicar inversas. La jugada sale de lo que la rápida añade.")
    args = parser.parse_args(argv)
    if not PARES.is_file() and not args.fuente:
        print("Falta entrenamiento/datos/pares.jsonl: ejecuta antes minar_datos.py (o usa --fuente)")
        return 1
    ejercicios: List[Dict[str, Any]] = []
    rechazos: Dict[str, int] = {}
    fuentes = (_rapidas() if PARES.is_file() and not args.lentas else []) + _de_archivos(args.fuente)
    lentas = dict(_de_archivos(args.lentas))
    # Nombres ya usados en otros gimnasios: el historial del entrenamiento va por nombre y los mezclaría.
    otros = {n.name for g in AQUI.glob("gimnasio*") if g.is_dir() and g.resolve() != args.destino.resolve()
             and (g / "ejercicios.py").is_file()
             for n in ast.parse((g / "ejercicios.py").read_text(encoding="utf-8")).body if isinstance(n, ast.FunctionDef)}
    vistos_nombres = set()
    for nombre, rapido in fuentes:
        if nombre in vistos_nombres:
            continue
        vistos_nombres.add(nombre)
        candidatas = ([("humana", lentas[nombre])] if nombre in lentas else []) if args.lentas \
            else variantes(rapido, args.combinar)
        for inversas, lento in candidatas:
            if len(ejercicios) >= args.max:
                break
            estado, r = ejecutar_en_subproceso(validar, (rapido, lento, nombre), 60.0)
            if estado != "ok" or not r.get("ok"):
                motivo = (r or {}).get("motivo", estado) if isinstance(r, dict) else estado
                rechazos[motivo.split(" ")[0]] = rechazos.get(motivo.split(" ")[0], 0) + 1
                continue
            nuevo = nombre if inversas == "humana" else f"{nombre}_{inversas.replace('+', '_')}"
            if nuevo in otros:
                nuevo += "_h"
            jugadas = [_jugada_por_diferencia(lento, rapido)] if inversas == "humana" \
                else [JUGADA[i] for i in inversas.split("+")]
            ejercicios.append({"nombre": nuevo, "origen": nombre, "inversas": inversas.split("+"),
                               "jugadas": jugadas, "factor": r["factor"],
                               "codigo": _renombrar(lento, nuevo), "rapido": rapido,
                               "ejemplos": [(a, s) for a, s in r["ejemplos"]]})
            print(f"OK {nuevo}: {r['factor']}x más lenta")
    escribir_gimnasio(ejercicios, args.destino)
    print(f"{len(ejercicios)} ejercicios en {args.destino}. Rechazos: {rechazos}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
