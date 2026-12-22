"""Gimnasio vivo: material nuevo y en el borde de lo que Mundo Mental sabe, más una curva honesta de si aprende.

El gimnasio fijo (~660 ejercicios) está saturado: casi todo se resuelve y entrenar ya no enseña. Este módulo:

1. `fabricar`: toma pares lento/rápido verificados de la fábrica (`datos/fabrica/pares.jsonl`) que NO están ya en ningún
   gimnasio (ni por nombre ni por huella del AST), los revalida (equivalencia + atacante + factor ≥ 1,5) y los guarda en
   `datos_fijos/gimnasio_vivo_fuente.jsonl` (versionado: así el gimnasio se puede regenerar y auditar).
2. Reparte cada ejercicio, para siempre, por el hash de su nombre: el 25 % va al conjunto CIEGO
   (`gimnasio_vivo_ciego/`, que `entrenar.py` NO usa jamás: solo se mide) y el 75 % al de entrenamiento
   (`gimnasio_vivo/`, que sí entra en `entrenar.py`).
3. `medir`: anota si el sistema resuelve cada ejercicio con reglas escritas y con reglas propias (el mismo criterio de
   `autonomia.py`) y añade una línea a `datos_fijos/curva_aprendizaje.jsonl`. La curva dice, sobre el CIEGO, si el sistema
   mejora de una medición a otra (¿más ejercicios nuevos resueltos por reglas propias?) y `docs/curva_aprendizaje.md`
   la muestra con la respuesta honesta, también cuando es «no».

Currículo: se fabrican primero los temas con menos ejercicios en el gimnasio vivo (diversidad). `entrenar.py` ya ordena
lo no dominado primero, así que lo que el sistema resuelve deja de gastar tiempo sin que haga falta filtrarlo aquí.

    python entrenamiento/gimnasio_vivo.py fabricar [--max 40]
    python entrenamiento/gimnasio_vivo.py medir [--solo-ciego] [--max-ejercicios 60]
    python entrenamiento/gimnasio_vivo.py informe
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import random
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(AQUI))

VIVO = AQUI / "gimnasio_vivo"
CIEGO = AQUI / "gimnasio_vivo_ciego"
FABRICA = AQUI / "datos" / "fabrica" / "pares.jsonl"
FUENTE = AQUI / "datos_fijos" / "gimnasio_vivo_fuente.jsonl"
CURVA = AQUI / "datos_fijos" / "curva_aprendizaje.jsonl"
INFORME = REPO / "docs" / "curva_aprendizaje.md"


# ------------------------------------------------------------------ identidad de los ejercicios

def es_ciego(nombre: str) -> bool:
    """El 25 % de los nombres, fijo para siempre: el reparto no depende del orden ni del tamaño del gimnasio."""
    return int(hashlib.sha1(nombre.encode("utf-8")).hexdigest()[:8], 16) % 4 == 0


def huella(codigo: str) -> str:
    """Huella del AST sin nombre de función ni docstring: dos ejercicios iguales salvo el nombre pesan una sola vez."""
    arbol = ast.parse(codigo)
    for n in ast.walk(arbol):
        if isinstance(n, ast.FunctionDef):
            n.name = "f"
            if n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) \
                    and isinstance(n.body[0].value.value, str):
                n.body = n.body[1:] or [ast.Pass()]
    return hashlib.sha1(ast.dump(arbol).encode("utf-8")).hexdigest()[:16]


def _funciones(ruta: Path) -> Dict[str, str]:
    try:
        texto = ruta.read_text(encoding="utf-8")
        return {n.name: ast.get_source_segment(texto, n) or "" for n in ast.parse(texto).body
                if isinstance(n, ast.FunctionDef)}
    except (OSError, SyntaxError):
        return {}


def existentes() -> Tuple[Set[str], Set[str]]:
    """(nombres, huellas) de todos los gimnasios fijos, sin contar el vivo ni el ciego vivo."""
    nombres: Set[str] = set()
    huellas: Set[str] = set()
    for g in AQUI.glob("gimnasio*"):
        if not g.is_dir() or g.resolve() in (VIVO.resolve(), CIEGO.resolve()):
            continue
        for nombre, codigo in _funciones(g / "ejercicios.py").items():
            nombres.add(nombre)
            try:
                huellas.add(huella(codigo))
            except SyntaxError:
                pass
    return nombres, huellas


def leer_fuente() -> List[Dict[str, Any]]:
    if not FUENTE.is_file():
        return []
    return [json.loads(l) for l in FUENTE.read_text(encoding="utf-8").splitlines() if l.strip()]


def _escribir_fuente(ejercicios: List[Dict[str, Any]]) -> None:
    FUENTE.parent.mkdir(parents=True, exist_ok=True)
    with FUENTE.open("w", encoding="utf-8") as f:
        for e in ejercicios:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")


def regenerar() -> None:
    """Escribe los dos gimnasios (con sus pruebas) a partir de la fuente versionada."""
    from ralentizador import escribir_gimnasio
    todos = leer_fuente()
    for destino, grupo in ((VIVO, [e for e in todos if not e["ciego"]]), (CIEGO, [e for e in todos if e["ciego"]])):
        if grupo:
            escribir_gimnasio([{**e, "ejemplos": [tuple(x) for x in e["ejemplos"]]} for e in grupo], destino)


# ------------------------------------------------------------------ fabricar

def _candidatos(ya_nombres: Set[str], ya_huellas: Set[str], en_fuente: Set[str]) -> List[Dict[str, Any]]:
    if not FABRICA.is_file():
        return []
    candidatos = []
    for linea in FABRICA.read_text(encoding="utf-8").splitlines():
        try:
            p = json.loads(linea)
            h = huella(p["lento"])
        except (ValueError, SyntaxError, KeyError):
            continue
        if h in ya_huellas or h in en_fuente or not p.get("ejemplos"):
            continue
        candidatos.append({**p, "_huella": h})
    return candidatos


def _tanda(candidatos: List[Dict[str, Any]], temas_usados: Dict[str, int], maximo: int, semilla: int) -> List[Dict[str, Any]]:
    """Currículo: primero los temas con menos ejercicios; dentro de cada tema, orden estable por semilla."""
    rng = random.Random(semilla)
    rng.shuffle(candidatos)
    por_tema: Dict[str, List[Dict[str, Any]]] = {}
    for c in candidatos:
        por_tema.setdefault(c.get("tema", "otro"), []).append(c)
    elegidos: List[Dict[str, Any]] = []
    usados = dict(temas_usados)
    while len(elegidos) < maximo and any(por_tema.values()):
        tema = min((t for t, v in por_tema.items() if v), key=lambda t: usados.get(t, 0))
        elegidos.append(por_tema[tema].pop())
        usados[tema] = usados.get(tema, 0) + 1
    return elegidos


def fabricar(maximo: int = 40, semilla: Optional[int] = None) -> Dict[str, int]:
    from mundo_mental.evaluador import ejecutar_en_subproceso
    from ralentizador import _renombrar, validar

    fuente = leer_fuente()
    nombres, huellas = existentes()
    nombres |= {e["nombre"] for e in fuente}
    ya = {e["huella"] for e in fuente}
    temas: Dict[str, int] = {}
    for e in fuente:
        temas[e.get("tema", "otro")] = temas.get(e.get("tema", "otro"), 0) + 1
    semilla = int(time.time()) // 86400 if semilla is None else semilla
    tanda = _tanda(_candidatos(nombres, huellas, ya), temas, maximo * 2, semilla)
    nuevos: List[Dict[str, Any]] = []
    cuenta = {"candidatos": len(tanda), "validos": 0, "rechazados": 0}
    for p in tanda:
        if len(nuevos) >= maximo:
            break
        nombre = f"{p['nombre']}_v{p['_huella'][:6]}"
        if nombre in nombres:
            continue
        estado, r = ejecutar_en_subproceso(validar, (p["rapido"], p["lento"], p["nombre"]), 90.0)
        if estado != "ok" or not isinstance(r, dict) or not r.get("ok"):
            cuenta["rechazados"] += 1
            continue
        nuevos.append({"nombre": nombre, "origen": p["nombre"], "tema": p.get("tema", "otro"),
                       "inversas": [], "jugadas": [p.get("jugada", "otra")], "factor": r["factor"],
                       "codigo": _renombrar(p["lento"], nombre), "rapido": p["rapido"],
                       "ejemplos": [list(x) for x in r["ejemplos"]], "huella": p["_huella"],
                       "ciego": es_ciego(nombre), "nacido": time.strftime("%Y-%m-%d")})
        nombres.add(nombre)
        cuenta["validos"] += 1
    if nuevos:
        _escribir_fuente(fuente + nuevos)
        regenerar()
    cuenta["total"] = len(fuente) + len(nuevos)
    cuenta["ciegos"] = sum(1 for e in fuente + nuevos if e["ciego"])
    return cuenta


# ------------------------------------------------------------------ medir

def _resuelve(archivo: Path, nombre: str, codigo: str) -> Dict[str, bool]:
    from eurekas import _adoptable
    from mundo_mental import reglas
    propios_prefijo = ("aprendida_", "general_")
    todos = reglas.candidatos(codigo)
    escritos = [c for n, c in todos if not any(p in n for p in propios_prefijo)]
    propios = [c for n, c in todos if n.startswith(propios_prefijo)]
    por_propias = any(_adoptable(archivo, nombre, codigo, c) for c in propios[:3])
    por_escritas = por_propias or any(_adoptable(archivo, nombre, codigo, c) for c in escritos[:3])
    return {"propias": por_propias, "escritas": por_escritas}


def _neuronas() -> int:
    ruta = REPO / "mundo_mental" / "reglas_aprendidas.py"
    return len(re.findall(r"^def aprendida_", ruta.read_text(encoding="utf-8"), re.M)) if ruta.is_file() else 0


def ciegos_iniciales(n: int = 36) -> List[str]:
    """Los primeros `n` ejercicios ciegos que se fabricaron (la base de la primera medida): permiten comparar en igualdad."""
    return [e["nombre"] for e in leer_fuente() if e["ciego"]][:n]


def medir(solo_ciego: bool = False, maximo: int = 60, nombres: Optional[List[str]] = None,
          etiqueta: str = "") -> Dict[str, Any]:
    """Resuelve (con el criterio real) los ejercicios vivos y añade una línea a la curva.

    Con `nombres` mide solo esos ejercicios del conjunto ciego (comparación en igualdad entre medidas); la línea lleva la
    `etiqueta` y los nombres resueltos, para auditar."""
    medidos: Dict[str, Dict[str, Any]] = {"ciego": {"n": 0, "propias": 0, "combinado": 0},
                                          "vivo": {"n": 0, "propias": 0, "combinado": 0}}
    resueltos: List[str] = []
    for nombre_grupo, destino in (("ciego", CIEGO), ("vivo", VIVO)):
        if solo_ciego and nombre_grupo == "vivo":
            continue
        funciones = _funciones(destino / "ejercicios.py")
        elegidos = sorted(funciones)[:maximo] if nombres is None or nombre_grupo != "ciego" else \
            [n for n in nombres if n in funciones]
        for nombre in elegidos:
            r = _resuelve(destino / "ejercicios.py", nombre, funciones[nombre])
            m = medidos[nombre_grupo]
            m["n"] += 1
            m["propias"] += r["propias"]
            m["combinado"] += r["escritas"]
            if nombre_grupo == "ciego" and r["propias"]:
                resueltos.append(nombre)
    linea = {"fecha": time.strftime("%Y-%m-%d %H:%M"), "neuronas": _neuronas(),
             "fuente": len(leer_fuente()), **{f"{g}_{k}": v for g, m in medidos.items() for k, v in m.items()}}
    if etiqueta:
        linea["etiqueta"] = etiqueta
        linea["ciego_resueltos_propias"] = resueltos
    CURVA.parent.mkdir(parents=True, exist_ok=True)
    with CURVA.open("a", encoding="utf-8") as f:
        f.write(json.dumps(linea, ensure_ascii=False) + "\n")
    informe()
    return linea


def leer_curva() -> List[Dict[str, Any]]:
    if not CURVA.is_file():
        return []
    return [json.loads(l) for l in CURVA.read_text(encoding="utf-8").splitlines() if l.strip()]


def veredicto(curva: List[Dict[str, Any]]) -> str:
    """Honesto: compara la primera y la última medida del CIEGO por reglas propias, y la anterior con la última.

    Si hay una medida «en igualdad» (los mismos ejercicios ciegos que la primera medida), manda ella: el conjunto ciego
    crece con ejercicios nuevos y comparar tasas de conjuntos distintos engaña. Menos de 3 ejercicios de diferencia se
    considera ruido."""
    iguales = [c for c in curva if c.get("etiqueta") and c.get("ciego_n")]
    base = next((c for c in curva if c.get("ciego_n") and not c.get("etiqueta")), None)
    if iguales and base and iguales[-1]["ciego_n"] == base["ciego_n"]:
        u, n = iguales[-1], base["ciego_n"]
        d = u["ciego_propias"] - base["ciego_propias"]
        resumen = f"en los mismos {n} ejercicios ciegos, de {base['ciego_propias']} a {u['ciego_propias']} resueltos con reglas propias"
        if d >= 3:
            return f"MEJORA: {resumen}."
        if d <= -2:
            return f"NO MEJORA: {resumen}."
        return f"SIN CAMBIO CLARO: {resumen} ({d:+d}, dentro del ruido)."
    con_ciego = [c for c in curva if c.get("ciego_n") and not c.get("etiqueta")]
    if len(con_ciego) < 2:
        return "Todavía no hay dos mediciones del conjunto ciego: no se puede decir si mejora."
    tasa = [c["ciego_propias"] / c["ciego_n"] for c in con_ciego]
    comparables = con_ciego[-1]["ciego_n"] == con_ciego[0]["ciego_n"]
    nota = "" if comparables else " (el conjunto ciego creció: las tasas no son del todo comparables)"
    delta_total, delta_ultima = tasa[-1] - tasa[0], tasa[-1] - tasa[-2]
    if delta_total > 0.005 and delta_ultima >= 0:
        return f"MEJORA: el ciego resuelto con reglas propias pasó de {tasa[0]:.1%} a {tasa[-1]:.1%}{nota}."
    if abs(delta_total) <= 0.005:
        return f"SIN CAMBIO: el ciego resuelto con reglas propias sigue en {tasa[-1]:.1%}{nota}."
    return f"NO MEJORA: el ciego resuelto con reglas propias pasó de {tasa[0]:.1%} a {tasa[-1]:.1%}{nota}."


def informe() -> str:
    curva = leer_curva()
    filas = ["| fecha | neuronas | ciego propias | ciego combinado | vivo propias | vivo combinado | ejercicios |",
             "|---|---|---|---|---|---|---|"]
    for c in curva:
        def pct(a: str, n: str) -> str:
            return f"{c[a]}/{c[n]} ({c[a] / c[n]:.0%})" if c.get(n) else "-"
        filas.append(f"| {c['fecha']} | {c['neuronas']} | {pct('ciego_propias', 'ciego_n')} | "
                     f"{pct('ciego_combinado', 'ciego_n')} | {pct('vivo_propias', 'vivo_n')} | "
                     f"{pct('vivo_combinado', 'vivo_n')} | {c['fuente']} |")
    texto = ("# Curva de aprendizaje (gimnasio vivo)\n\n"
             "El conjunto **ciego** nunca se usa para entrenar: solo se mide. «Propias» = lo que resuelven las reglas que el "
             "sistema aprendió solo; «combinado» = escritas a mano + propias.\n\n"
             f"**Veredicto:** {veredicto(curva)}\n\n" + "\n".join(filas) + "\n")
    INFORME.parent.mkdir(parents=True, exist_ok=True)
    INFORME.write_text(texto, encoding="utf-8")
    return texto


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="orden", required=True)
    f = sub.add_parser("fabricar")
    f.add_argument("--max", type=int, default=40)
    f.add_argument("--semilla", type=int, default=None)
    m = sub.add_parser("medir")
    m.add_argument("--solo-ciego", action="store_true")
    m.add_argument("--max-ejercicios", type=int, default=60)
    m.add_argument("--iniciales", type=int, default=0, help="solo los N primeros ciegos que se fabricaron (igualdad con la 1.ª medida)")
    sub.add_parser("informe")
    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.orden == "fabricar":
        print(json.dumps(fabricar(args.max, args.semilla), ensure_ascii=False))
    elif args.orden == "medir":
        if args.iniciales:
            print(json.dumps(medir(True, args.max_ejercicios, ciegos_iniciales(args.iniciales),
                                   f"mismos {args.iniciales} ciegos que la 1.ª medida"), ensure_ascii=False))
        else:
            print(json.dumps(medir(args.solo_ciego, args.max_ejercicios), ensure_ascii=False))
    else:
        print(informe())
    return 0


if __name__ == "__main__":
    sys.exit(main())
