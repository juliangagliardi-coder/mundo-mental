"""Mina lo que ya aprendieron los entrenamientos: cada mejora adoptada como par (antes, después).

Fuentes: la memoria procedimental (`memoria/biblioteca.sqlite3`) y `recetas_aprendidas.jsonl` de cada
`entrenamiento/.mente*`. Para cada par único anota:
- rasgos del código de antes (bucles, anidamiento, `in`, llamadas…), la entrada de un futuro explorador;
- qué introdujo el después (llamadas y estructuras nuevas: `set`, `Counter`, `join`…), la "jugada" implícita;
- si alguna regla determinista ya lo resuelve sola (misma función normalizada que el después) o al menos se aplica.

Salida: `entrenamiento/datos/pares.jsonl` y un informe: qué jugadas implícitas aparecen más y cuáles NO cubre
ninguna regla. Esas son las reglas que vale la pena escribir a continuación.

    python entrenamiento/minar_datos.py
"""
from __future__ import annotations

import ast
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from mundo_mental import reglas  # noqa: E402

SALIDA = AQUI / "datos" / "pares.jsonl"


def _pares_memoria(mente: Path) -> Iterable[Dict]:
    bd = mente / "memoria" / "biblioteca.sqlite3"
    if not bd.is_file():
        return
    con = sqlite3.connect(f"file:{bd}?mode=ro", uri=True)
    try:
        for contenido, meta in con.execute(
                "select contenido, metadata from recuerdos where clase='procedimental' and categoria='optimizacion'"):
            try:
                m = json.loads(meta or "{}")
            except ValueError:
                continue
            if m.get("codigo_previo"):
                yield {"funcion": m.get("funcion"), "antes": m["codigo_previo"], "despues": contenido,
                       "mejora": _num(m.get("mejora")), "fuente": f"{mente.name}/memoria"}
    finally:
        con.close()


def _pares_recetas(mente: Path) -> Iterable[Dict]:
    ruta = mente / "recetas_aprendidas.jsonl"
    if not ruta.is_file():
        return
    for linea in ruta.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            d = json.loads(linea)
        except ValueError:
            continue
        if d.get("antes") and d.get("despues"):
            yield {"funcion": d.get("funcion"), "antes": d["antes"], "despues": d["despues"],
                   "mejora": _num(d.get("mejora")), "receta": d.get("receta"), "fuente": f"{mente.name}/recetas"}


def _num(valor) -> Optional[float]:
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def normalizar(codigo: str) -> Optional[str]:
    """Forma canónica sin docstring ni formato: dos versiones iguales salvo estilo dan el mismo texto."""
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return None
    for nodo in ast.walk(arbol):
        cuerpo = getattr(nodo, "body", None)
        if (isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and cuerpo
                and isinstance(cuerpo[0], ast.Expr) and isinstance(getattr(cuerpo[0], "value", None), ast.Constant)
                and isinstance(cuerpo[0].value.value, str)):
            nodo.body = cuerpo[1:] or [ast.Pass()]
    return ast.unparse(arbol)


def _profundidad_bucles(nodo: ast.AST, actual: int = 0) -> int:
    hijos = [_profundidad_bucles(h, actual + isinstance(h, (ast.For, ast.While, ast.comprehension)))
             for h in ast.iter_child_nodes(nodo)]
    return max([actual] + hijos)


def _simbolos(arbol: ast.AST) -> Set[str]:
    """Llamadas (`set`, `Counter`, `x.join`→`.join`) y construcciones (`dictcomp`, `setcomp`, `break`…)."""
    salida: Set[str] = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name):
                salida.add(f.id)
            elif isinstance(f, ast.Attribute):
                salida.add("." + f.attr)
        elif isinstance(n, (ast.Set, ast.SetComp)):
            salida.add("set")
        elif isinstance(n, (ast.Dict, ast.DictComp)):
            salida.add("dict")
        elif isinstance(n, ast.Break):
            salida.add("break")
        elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice):
            salida.add("slice")
        elif isinstance(n, (ast.ImportFrom, ast.Import)):
            for a in n.names:
                salida.add("import:" + a.name)
    return salida


def rasgos(codigo: str) -> Optional[Dict]:
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return None
    nodos = list(ast.walk(arbol))
    return {
        "lineas": codigo.count("\n") + 1,
        "for": sum(isinstance(n, ast.For) for n in nodos),
        "while": sum(isinstance(n, ast.While) for n in nodos),
        "comprensiones": sum(isinstance(n, ast.comprehension) for n in nodos),
        "profundidad_bucles": _profundidad_bucles(arbol),
        "in": sum(isinstance(op, (ast.In, ast.NotIn)) for n in nodos if isinstance(n, ast.Compare) for op in n.ops),
        "subindices": sum(isinstance(n, ast.Subscript) for n in nodos),
        "llamadas": sorted(_simbolos(arbol)),
    }


def analizar(par: Dict) -> Optional[Dict]:
    ra, rd = rasgos(par["antes"]), rasgos(par["despues"])
    if ra is None or rd is None:
        return None
    destino = normalizar(par["despues"])
    aplicables, resuelve = [], []
    for nombre, codigo in reglas.candidatos(par["antes"]):
        aplicables.append(nombre)
        if normalizar(codigo) == destino:
            resuelve.append(nombre)
    return {**par, "rasgos": ra,
            "nuevo": sorted(set(rd["llamadas"]) - set(ra["llamadas"])),
            "quitado": sorted(set(ra["llamadas"]) - set(rd["llamadas"])),
            "bucles_menos": ra["profundidad_bucles"] - rd["profundidad_bucles"],
            "reglas_aplicables": aplicables, "reglas_que_lo_resuelven": resuelve}


def minar(mentes: List[Path]) -> List[Dict]:
    vistos, salida = set(), []
    for mente in mentes:
        for par in list(_pares_memoria(mente)) + list(_pares_recetas(mente)):
            clave = (normalizar(par["antes"]), normalizar(par["despues"]))
            if None in clave or clave[0] == clave[1] or clave in vistos:
                continue
            vistos.add(clave)
            analizado = analizar(par)
            if analizado:
                salida.append(analizado)
    return salida


def informe(pares: List[Dict]) -> str:
    total = len(pares)
    if not total:
        return "No hay pares."
    con_regla = sum(bool(p["reglas_aplicables"]) for p in pares)
    resueltos = sum(bool(p["reglas_que_lo_resuelven"]) for p in pares)
    nuevos = Counter(s for p in pares for s in p["nuevo"])
    sin_regla = Counter(s for p in pares if not p["reglas_aplicables"] for s in p["nuevo"])
    funciones = len({p["funcion"] for p in pares})
    lineas = [
        f"Pares únicos: {total} ({funciones} funciones distintas)",
        f"Alguna regla se aplica al antes: {con_regla} ({con_regla / total:.0%})",
        f"Una regla da exactamente el después: {resueltos} ({resueltos / total:.0%})",
        f"Quitan un nivel de bucle o más: {sum(p['bucles_menos'] > 0 for p in pares)}",
        "Lo que más introduce el después (jugadas implícitas): "
        + ", ".join(f"{s} {n}" for s, n in nuevos.most_common(15)),
        "…y en pares donde NINGUNA regla se aplica (reglas por escribir): "
        + ", ".join(f"{s} {n}" for s, n in sin_regla.most_common(15)),
    ]
    return "\n".join(lineas)


def main(argv=None) -> int:
    """Argumento opcional: la carpeta `entrenamiento` de otra copia del repo (p. ej. la principal desde la de dev)."""
    argv = sys.argv[1:] if argv is None else argv
    base = Path(argv[0]) if argv else AQUI
    mentes = sorted(p for p in base.glob(".mente*") if p.is_dir())
    pares = minar(mentes)
    SALIDA.parent.mkdir(exist_ok=True)
    with SALIDA.open("w", encoding="utf-8") as f:
        for p in pares:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(informe(pares))
    print(f"Guardado en {SALIDA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
