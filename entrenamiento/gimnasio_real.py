"""Gimnasio real: el ancla. Ejercicios sacados de mejoras de rendimiento que hicieron expertos en proyectos reales.

Cada par verificado de la arqueología (`datos/arqueologia/pares.jsonl`) da un ejercicio: la versión LENTA es la
función que Mundo Mental debe acelerar; la RÁPIDA, escrita por un experto, es la solución conocida. Los nombres que la
función toma de su módulo (constantes, expresiones regulares, funciones auxiliares) se importan de la versión instalada
del módulo. El contrato (tests) son los resultados de la versión rápida del experto con las entradas reales grabadas
de los tests del proyecto y con las del sondeo.

Este gimnasio no se puede «engañar»: no lo escribimos nosotros ni lo fabrica el sistema. Si Mundo Mental mejora en sus
gimnasios y no aquí, se está engañando a sí mismo.

    python entrenamiento/gimnasio_real.py
Escribe `entrenamiento/gimnasio_real/ejercicios.py`, `tests/test_ejercicios.py` y `soluciones.jsonl`.
"""
from __future__ import annotations

import ast
import builtins
import copy
import importlib
import json
import pickle
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

DESTINO = AQUI / "gimnasio_real"
PARES = AQUI / "datos" / "arqueologia" / "pares.jsonl"
ENTRADAS = AQUI / "datos" / "arqueologia" / "entradas_reales.pkl"
CANDIDATOS = AQUI / "datos" / "arqueologia" / "candidatos.jsonl"


# Pares de expertos que NO son optimizaciones equivalentes (comprobado a mano con entradas que el juez no genera).
EXCLUIDOS = {
    "gcd_terms": "sympy 9cdd2593c9 añade el parámetro `clear` y cambia el resultado por defecto: "
                 "gcd_terms(x/2 + 1) era (x + 2)/2 y pasa a x/2 + 1",
}


def modulo_de(archivo: str) -> str:
    """Nombre importable del módulo: `Lib/textwrap.py` → `textwrap`, `more_itertools/more.py` → `more_itertools.more`."""
    partes = list(Path(archivo).with_suffix("").parts)
    if partes and partes[0] == "Lib":
        partes = partes[1:]
    if partes and partes[-1] == "__init__":
        partes = partes[:-1]
    return ".".join(partes)


def nombres_libres(codigo: str) -> set:
    fn = ast.parse(codigo).body[0]
    locales = {a.arg for a in ast.walk(fn) if isinstance(a, ast.arg)}
    locales |= {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del))}
    locales |= {n.name for n in ast.walk(fn) if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    leidos = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    return leidos - locales - set(dir(builtins)) - {fn.name}


def renombrar(codigo: str, viejo: str, nuevo: str) -> str:
    return re.sub(rf"\b{re.escape(viejo)}\b(?=\s*\()", nuevo, codigo)


def _llamar(fn, args):
    try:
        return "ok", fn(*copy.deepcopy(args))
    except Exception as err:  # noqa: BLE001
        return "exc", type(err).__name__


def main() -> int:
    from mundo_mental.sondeo import sondear

    pares = [json.loads(l) for l in PARES.read_text(encoding="utf-8").splitlines()]
    entradas = pickle.loads(ENTRADAS.read_bytes()) if ENTRADAS.is_file() else {}
    archivo_de = {}
    for linea in CANDIDATOS.read_text(encoding="utf-8").splitlines():
        d = json.loads(linea)
        archivo_de[(d["nombre"], d["commit"][:10])] = d["archivo"]
    entradas_gim, vistos = [], set()  # {nombre, importaciones, funcion, test, solucion}
    for p in pares:
        if p["nombre"] in EXCLUIDOS:
            print(f"  excluido {p['nombre']}: {EXCLUIDOS[p['nombre']]}")
            continue
        commit = p["origen"].split("@")[1]
        archivo = archivo_de.get((p["nombre"], commit))
        if not archivo:
            continue
        nombre = f"{p['nombre'].strip('_')}_{p['origen'].split('@')[0][:3]}_{commit[:6]}"
        if nombre in vistos:
            continue
        modulo = modulo_de(archivo)
        try:
            mod = importlib.import_module(modulo)
        except Exception:  # noqa: BLE001
            print(f"  sin módulo instalado: {modulo} ({p['nombre']})")
            continue
        libres = nombres_libres(p["lento"]) | nombres_libres(p["rapido"])
        modulos_sueltos = {}
        for n in [n for n in libres if not hasattr(mod, n)]:
            try:  # un nombre que el módulo importaba (`re`, `unicodedata`): se importa igual
                modulos_sueltos[n] = importlib.import_module(n)
            except Exception:  # noqa: BLE001
                pass
        faltan = [n for n in libres if not hasattr(mod, n) and n not in modulos_sueltos]
        if faltan:
            print(f"  {p['nombre']}: el módulo instalado no tiene {faltan}")
            continue
        lento = renombrar(p["lento"], p["nombre"], nombre)
        rapido = renombrar(p["rapido"], p["nombre"], nombre)
        espacio_lento = {n: modulos_sueltos[n] if n in modulos_sueltos else getattr(mod, n) for n in libres}
        espacio_rapido = dict(espacio_lento)
        try:
            exec(lento, espacio_lento)
            exec(rapido, espacio_rapido)
        except Exception as err:  # noqa: BLE001
            print(f"  {p['nombre']}: no se ejecuta suelta ({type(err).__name__})")
            continue
        fl, fr = espacio_lento[nombre], espacio_rapido[nombre]
        casos = [pickle.loads(b) for b in entradas.get(f"{archivo}::{p['nombre']}", [])][:8]
        casos += [c.entrada for c in sondear(fl, 7).casos if not c.es_estres][:12]
        filas = []
        for args in casos:
            rl, rr = _llamar(fl, args), _llamar(fr, args)
            if rl[0] == rr[0] == "ok" and rl[1] == rr[1]:
                try:
                    if ast.literal_eval(repr(args)) == args and ast.literal_eval(repr(rr[1])) == rr[1]:
                        filas.append(f"        self.assertEqual(e.{nombre}(*{args!r}), {rr[1]!r})")
                except Exception:  # noqa: BLE001 - valores que no se pueden escribir como literal
                    continue
        if len(filas) < 3:
            print(f"  {p['nombre']}: pocas entradas literales para el contrato ({len(filas)})")
            continue
        vistos.add(nombre)
        entradas_gim.append({
            # Solo lo que usa la versión lenta: la del experto vive en soluciones.jsonl.
            "importaciones": {f"import {n}" if n in modulos_sueltos or getattr(getattr(mod, n, None), "__name__", None) == n
                              and isinstance(getattr(mod, n, None), type(sys)) else f"from {modulo} import {n}"
                              for n in nombres_libres(p["lento"])},
            "nombre": nombre, "funcion": f"# {p['origen']}: {p['mensaje'][:90]}\n{lento}\n",
            "test": f"    def test_{nombre}(self):\n" + "\n".join(filas[:8]) + "\n",
            "solucion": {"nombre": nombre, "origen": p["origen"], "mensaje": p["mensaje"], "rapido": rapido,
                         "mejora": p["mejora"]}})
    escribir(entradas_gim)
    # Solo funciones que Mundo Mental puede operar (puras según el triage): las demás quedan fuera del alcance.
    from mundo_mental.triage_evolutivo import MotorTriageEvolutivo
    operables = {c.funcion for c in MotorTriageEvolutivo(DESTINO).compilar_candidatos(
        limite_candidatos=10**6, solo_puras=False) if c.operable}
    fuera = [e["nombre"] for e in entradas_gim if e["nombre"] not in operables]
    if fuera:
        print(f"  fuera del alcance (no puras): {', '.join(fuera)}")
        entradas_gim = [e for e in entradas_gim if e["nombre"] in operables]
        escribir(entradas_gim)
    print(f"--> gimnasio real: {len(entradas_gim)} ejercicios de {len(pares)} pares")
    return 0


def escribir(entradas_gim: list) -> None:
    importaciones = set().union(*(e["importaciones"] for e in entradas_gim)) if entradas_gim else set()
    funciones = [e["funcion"] for e in entradas_gim]
    tests = [e["test"] for e in entradas_gim]
    soluciones = [e["solucion"] for e in entradas_gim]
    DESTINO.mkdir(exist_ok=True)
    (DESTINO / "tests").mkdir(exist_ok=True)
    (DESTINO / "tests" / "__init__.py").write_text("", encoding="utf-8")
    cabecera = ('"""Gimnasio real (ancla): versiones LENTAS de funciones que expertos aceleraron en proyectos reales.\n'
                'Generado por `entrenamiento/gimnasio_real.py`: no editar a mano. La solución de cada una está en\n'
                '`soluciones.jsonl` (versión del experto)."""\n')
    (DESTINO / "ejercicios.py").write_text(cabecera + "\n".join(sorted(importaciones)) + "\n\n\n" + "\n\n".join(funciones),
                                           encoding="utf-8")
    (DESTINO / "tests" / "test_ejercicios.py").write_text(
        '"""Contrato del gimnasio real: resultados de la versión rápida del experto."""\nimport sys\nimport unittest\n'
        'from pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).resolve().parent.parent))\n'
        'import ejercicios as e  # noqa: E402\n\n\nclass TestReal(unittest.TestCase):\n' + "\n".join(tests)
        + '\n\nif __name__ == "__main__":\n    unittest.main()\n', encoding="utf-8")
    (DESTINO / "soluciones.jsonl").write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in soluciones),
                                              encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
