"""Generalizar neuronas: fundir parejas de neuronas aprendidas en reglas con huecos y medir si cubren algo NUEVO.

1. Cada pareja de neuronas aprendidas con la misma forma de sentencias se antiunifica (`mundo_mental/generalizacion.py`).
2. Cada regla general se ofrece a las funciones de los gimnasios. Interesa solo donde encaja y NINGUNA de sus dos
   neuronas madre encaja: cobertura nueva.
3. Ahí se evalúa con el criterio de adopción real (equivalente y más rápida). Si gana alguna vez, la regla puede nacer
   (`--nacer`: `mundo_mental/reglas_generales.py`, que el cirujano usa junto a las aprendidas).
4. Eureka: ninguna regla escrita a mano consigue adoptarse en esa función.

    python entrenamiento/generalizar.py [--verificadas] [--por-regla 3] [--hilos 2] [--nacer]
"""
from __future__ import annotations

import argparse
import ast
import copy
import itertools
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(AQUI))

from condiciones import ejercicios, neuronas  # noqa: E402
from eurekas import _adoptable  # noqa: E402
from mundo_mental.generalizacion import MoleculaGeneral, antiunificar, mutantes_con_hueco  # noqa: E402

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)
MODULO = REPO / "mundo_mental" / "reglas_generales.py"
MUERTAS = REPO / "mundo_mental" / "generales_muertas.json"
SALIDA = AQUI / "datos" / "generalizar.jsonl"
CABECERA = '''"""Reglas generales: Mundo Mental fundió dos de sus neuronas aprendidas en una regla con huecos que cubrió una
función que ninguna de las dos cubría. Generado por `entrenamiento/generalizar.py`: no editar a mano."""
from mundo_mental.generalizacion import MoleculaGeneral
'''


def _forma(antes: str) -> tuple:
    cuerpo = ast.parse(antes).body
    return tuple(type(s).__name__ for s in cuerpo)


def generales(madres: dict) -> dict:
    """{ident: (MoleculaGeneral, (madre_a, madre_b))} de todas las parejas que se dejan generalizar."""
    por_forma: dict = {}
    for nombre, m in madres.items():
        por_forma.setdefault((_forma(m.antes), _forma(m.despues)), []).append(nombre)
    salida = {}
    for grupo in por_forma.values():
        for a, b in itertools.combinations(sorted(grupo), 2):
            g = antiunificar(madres[a].antes, madres[a].despues, madres[b].antes, madres[b].despues)
            if g is not None:
                salida.setdefault(g.ident, (g, (a, b)))
    # Duplicación y divergencia: copias de cada neurona y regla general con una subexpresión convertida en hueco.
    for nombre, m in madres.items():
        if nombre.startswith(("aprendida_", "general_", "identidad_", "humano_")):
            for g in mutantes_con_hueco(m.antes, m.despues):
                salida.setdefault(g.ident, (g, (nombre, nombre)))
    return salida


def palabras_necesarias(regla) -> set:
    """Nombres fijos del patrón (atributos, funciones, palabras clave como `for`): si alguno falta en el código de una
    función, la regla no puede encajar ahí y no hace falta intentarlo (filtro barato antes de casar árboles)."""
    arbol = ast.parse(regla.antes)
    salida = {n.attr for n in ast.walk(arbol) if isinstance(n, ast.Attribute)}
    salida |= {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name) and not re.match(r"^[vh]\d+$", n.id)}
    if any(isinstance(n, ast.For) for n in ast.walk(arbol)):
        salida.add("for")
    return salida


def _encaja(regla, codigo: str) -> str | None:
    fn = ast.parse(codigo).body[0]
    try:
        return ast.unparse(fn) if regla.aplicar(fn) else None
    except Exception:  # noqa: BLE001 - una regla que no sabe tratar un caso no se aplica
        return None


def ya_nacidas() -> dict:
    if not MODULO.is_file():
        return {}
    arbol = ast.parse(MODULO.read_text(encoding="utf-8"))
    salida = {}
    for n in arbol.body:
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call):
            kw = {k.arg: ast.literal_eval(k.value) for k in n.value.keywords}
            salida[n.targets[0].id[3:]] = kw
    return salida


def refutacion_en_sitios(regla) -> str | None:
    """Juzga la regla en TODOS los sitios de los gimnasios donde encaja (batería, estrés y atacante, sin medir tiempos):
    si en uno solo cambia el resultado, no nace. Devuelve el motivo o None."""
    import revalidar_reglas

    necesarias = palabras_necesarias(regla)
    for archivo, nombre, codigo in ejercicios():
        if not all(p in codigo for p in necesarias):
            continue
        # Como la aplica el sistema (`reglas.candidatos`): sobre la función ya normalizada.
        fn = copy.deepcopy(revalidar_reglas._normalizada(codigo))
        try:
            if not regla.aplicar(fn):
                continue
        except Exception:  # noqa: BLE001
            continue
        ast.fix_missing_locations(fn)
        r = revalidar_reglas._juzgar(archivo, nombre, codigo, ast.unparse(fn))
        if r["estado"] in revalidar_reglas.CONDENAN:
            return f"{r['estado']} en `{nombre}` con {r.get('contraejemplo') or r.get('error')}"
    return None


def nacer(ganadoras: list) -> None:
    reglas = ya_nacidas()
    for g, madres, funcion, eureka in ganadoras:
        nombre = f"general_{g.ident[1:]}"
        if nombre in reglas:
            continue
        motivo_rechazo = refutacion_en_sitios(g)
        if motivo_rechazo:
            print(f"RECHAZADA al nacer {nombre}: {motivo_rechazo}", flush=True)
            MUERTAS.write_text(json.dumps(sorted(muertas() | {nombre}), indent=1), encoding="utf-8")
            continue
        reglas[nombre] = {"antes": g.antes, "despues": g.despues,
                          "doc": f"Nació el {datetime.now():%Y-%m-%d} de fundir `{madres[0]}` y `{madres[1]}`; "
                                 f"aceleró `{funcion}`, que ninguna de las dos cubría"
                                 + (" ni ninguna regla escrita (eureka)." if eureka else ".")}
        with (REPO / "DIARIO.md").open("a", encoding="utf-8") as f:
            f.write(f"- {datetime.now():%Y-%m-%d %H:%M} · nace `{nombre}`: {reglas[nombre]['doc']}\n")
    escribir_generales(reglas)


def muertas() -> set:
    """Reglas generales que murieron por selección natural (`seleccion_generales.py`): no vuelven a nacer."""
    return set(json.loads(MUERTAS.read_text(encoding="utf-8"))) if MUERTAS.is_file() else set()


def escribir_generales(reglas: dict) -> None:
    partes = [CABECERA]
    for nombre, r in reglas.items():
        condiciones = f", condiciones={sorted(map(tuple, r['condiciones']))!r}" if r.get("condiciones") else ""
        partes.append(f"\n_G_{nombre} = MoleculaGeneral(antes={r['antes']!r}, despues={r['despues']!r}, doc={r['doc']!r}"
                      f"{condiciones})\n")
    partes.append("\n\nGENERALES = {" + ", ".join(f"{n!r}: _G_{n}.aplicar" for n in reglas) + "}\n")
    MODULO.write_text("".join(partes), encoding="utf-8")
    print(f"{len(reglas)} reglas generales en {MODULO.relative_to(REPO)}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--por-regla", type=int, default=3, help="funciones nuevas evaluadas por regla general")
    parser.add_argument("--hilos", type=int, default=2)
    parser.add_argument("--nacer", action="store_true")
    parser.add_argument("--verificadas", action="store_true",
                        help="madres: además de las neuronas, todas las mejoras verificadas (memoria y fábrica)")
    parser.add_argument("--mente", type=Path, default=AQUI / ".mente")
    parser.add_argument("--commit", action="store_true", help="con --nacer, guarda las nacidas en git (autor Mundo Mental)")
    args = parser.parse_args(argv)

    madres = neuronas()
    # Abstracciones de abstracciones: las reglas generales ya nacidas también pueden fundirse entre sí y con las demás
    # (sus huecos se tratan como una expresión más; si las dos madres tienen un hueco en el mismo sitio, sigue siéndolo).
    madres.update({n: MoleculaGeneral(r["antes"], r["despues"]) for n, r in ya_nacidas().items()})
    if args.verificadas:
        import nacer as _nacer
        from respiratorio import funciones_de_gimnasios
        fuentes = _nacer.fuentes(args.mente, funciones_de_gimnasios(), AQUI / "datos" / "fabrica" / "pares.jsonl")
        madres.update({f"molecula_{m.ident}": m for m, _, procedencia in fuentes if procedencia != "idea rechazada"})
        # Las identidades descubiertas por enumeración son demasiado concretas (`if v > 0`): también se mutan.
        madres.update({f"identidad_{m.ident}": m for m, _, procedencia in fuentes if procedencia == "identidad descubierta"})
        # Las mejoras de expertos (arqueología) son muy específicas de su función: también se mutan.
        madres.update({f"humano_{m.ident}": m for m, _, procedencia in fuentes if procedencia == "par humano real"})
    todas = generales(madres)
    lista = ejercicios()
    print(f"{len(madres)} neuronas; {len(todas)} reglas generales posibles; {len(lista)} funciones", flush=True)

    # Lo ya evaluado no se repite (sin modelo, el resultado sería el mismo) y lo ya nacido no se vuelve a ofrecer.
    hechas = set()
    if SALIDA.is_file():
        for linea in SALIDA.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            hechas.add((d["regla"], d["funcion"]))
    nacidas = {f"g{n[len('general_'):]}" for n in set(ya_nacidas()) | muertas()}
    trabajo = []  # (regla, madres, archivo, funcion, codigo, candidato)
    con_nueva = 0
    for g, (a, b) in todas.values():
        if g.ident in nacidas:
            continue
        nuevas = []
        necesarias = palabras_necesarias(g)
        for archivo, nombre, codigo in lista:
            if not all(p in codigo for p in necesarias):
                continue
            candidato = _encaja(g, codigo)
            if candidato and not _encaja(madres[a], codigo) and not _encaja(madres[b], codigo):
                nuevas.append((archivo, nombre, codigo, candidato))
        con_nueva += bool(nuevas)
        nuevas = [n for n in nuevas if (g.ident, n[1]) not in hechas]
        trabajo += [(g, (a, b)) + n for n in nuevas[:args.por_regla]]
    print(f"{con_nueva} reglas generales cubren funciones nuevas; {len(trabajo)} evaluaciones", flush=True)

    def uno(t):
        g, madres_, archivo, nombre, codigo, candidato = t
        if not _adoptable(archivo, nombre, codigo, candidato):
            return t, False, False
        from mundo_mental import reglas
        escritas = [c for n, c in reglas.candidatos(codigo) if "aprendida_" not in n and "general_" not in n]
        eureka = not any(_adoptable(archivo, nombre, codigo, c) for c in escritas)
        return t, True, eureka

    ganadoras = []
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(args.hilos) as pool, SALIDA.open("a", encoding="utf-8") as f:
        for (g, madres_, archivo, nombre, codigo, candidato), gana, eureka in pool.map(uno, trabajo):
            f.write(json.dumps({"regla": g.ident, "madres": madres_, "funcion": nombre, "gana": gana,
                                "eureka": eureka, "antes": g.antes, "despues": g.despues}, ensure_ascii=False) + "\n")
            f.flush()
            if gana:
                ganadoras.append((g, madres_, nombre, eureka))
                print(f"GANA {g.ident} en {nombre}{'  EUREKA' if eureka else ''}", flush=True)
    print(f"--> {len(ganadoras)} victorias en funciones nuevas; eurekas: {sum(e for *_, e in ganadoras)}")
    if args.nacer and ganadoras:
        por_regla = {}
        for x in ganadoras:  # una por regla: la del eureka si la hay
            if x[0].ident not in por_regla or (x[3] and not por_regla[x[0].ident][3]):
                por_regla[x[0].ident] = x
        nacer(list(por_regla.values()))
        for g, *_ in por_regla.values():
            print(f"NACE general_{g.ident[1:]}")
        if args.commit:
            rutas = [str(MODULO.relative_to(REPO)), "DIARIO.md"]
            subprocess.run(["git", "add", "--", *rutas], cwd=REPO, capture_output=True, creationflags=_SIN_VENTANA)
            subprocess.run(["git", "-c", "user.name=Mundo Mental", "-c", "user.email=mundo-mental@local", "commit",
                            "-m", f"Nacen {len(por_regla)} reglas generales (fusión de neuronas)", "--", *rutas],
                           cwd=REPO, capture_output=True, creationflags=_SIN_VENTANA)
    return 0


if __name__ == "__main__":
    sys.exit(main())
