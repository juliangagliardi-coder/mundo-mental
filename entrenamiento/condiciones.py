"""Condiciones aprendidas de los contraejemplos (CEGIS): cada neurona aprende DÓNDE es correcta.

Una neurona aprendida (molécula de `mundo_mental/reglas_aprendidas.py`) nació porque aceleró una función, pero encaja
por forma en muchas otras y en algunas rompe el resultado (p. ej. cambia una lista por un set y la lista se devuelve).
Aquí se aplica cada neurona en todas las funciones de los gimnasios donde encaja, el evaluador dice si el resultado es
equivalente, y de los aciertos y los contraejemplos se aprende una condición sobre el sitio (ver
`moleculas.rasgos_de_sitio`): los rasgos que comparten TODOS los aciertos y que descartan más fallos.

Validación honesta: dejando uno fuera (cada sitio se predice con la condición aprendida sin él).

    python entrenamiento/condiciones.py medir [--hilos 3]     # evalúa los sitios (caché en datos/condiciones/)
    python entrenamiento/condiciones.py aprender [--escribir] # aprende, valida y (opcional) escribe las condiciones
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(AQUI))

from mundo_mental.moleculas import Molecula, formas_de  # noqa: E402

MODULO = REPO / "mundo_mental" / "reglas_aprendidas.py"
CACHE = AQUI / "datos" / "condiciones" / "sitios.jsonl"
MAX_LITERALES = 3


def neuronas() -> dict:
    """{nombre: Molecula} de las neuronas aprendidas, leídas del módulo generado."""
    import importlib

    import mundo_mental.reglas_aprendidas as ra
    importlib.reload(ra)
    return {k[3:]: v for k, v in vars(ra).items() if k.startswith("_M_") and isinstance(v, Molecula)}


def ejercicios() -> list:
    """(archivo, nombre, fuente) de las funciones de los gimnasios (el primero que define un nombre manda)."""
    salida, vistos = [], set()
    for g in sorted(AQUI.glob("gimnasio*")):
        archivo = g / "ejercicios.py"
        if not archivo.is_file():
            continue
        fuente = archivo.read_text(encoding="utf-8")
        for n in ast.parse(fuente).body:
            if isinstance(n, ast.FunctionDef) and n.name not in vistos:
                vistos.add(n.name)
                salida.append((archivo, n.name, ast.get_source_segment(fuente, n)))
    return salida


def _evaluar(archivo: Path, nombre: str, original: str, candidato: str) -> str:
    from mundo_mental.evaluador import _trabajo_evaluacion, ejecutar_en_subproceso

    fuente = archivo.read_text(encoding="utf-8")
    estado, valor = ejecutar_en_subproceso(
        _trabajo_evaluacion, (fuente, fuente.replace(original, candidato, 1), nombre, [], str(archivo), None, 1, 1.0,
                              20, True), 60.0)
    return valor.estado if estado == "ok" else estado


def medir(hilos: int) -> None:
    hechos = set()
    if CACHE.is_file():
        for linea in CACHE.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            hechos.add((d["neurona"], d["funcion"]))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    trabajo = []
    lista = ejercicios()
    formas = {}
    for archivo, nombre, codigo in lista:
        fn = ast.parse(codigo).body[0]
        formas[nombre] = (formas_de(fn), formas_de(fn, True))
    for neurona, m in neuronas().items():
        for archivo, nombre, codigo in lista:
            if (neurona, nombre) in hechos or m.primera not in formas[nombre][int(m.huecos)]:
                continue
            fn = ast.parse(codigo).body[0]
            sitios = m.sitios(fn)
            if not sitios or not m.aplicar(fn):
                continue
            trabajo.append((neurona, archivo, nombre, codigo, ast.unparse(fn), sorted(map(list, sitios[0]))))
    print(f"{len(trabajo)} sitios por evaluar")

    def uno(t):
        neurona, archivo, nombre, codigo, candidato, rasgos = t
        return {"neurona": neurona, "funcion": nombre, "estado": _evaluar(archivo, nombre, codigo, candidato),
                "rasgos": rasgos}

    with ThreadPoolExecutor(hilos) as pool, CACHE.open("a", encoding="utf-8") as f:
        for i, r in enumerate(pool.map(uno, trabajo), 1):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            if i % 25 == 0:
                print(f"  {i}/{len(trabajo)}", flush=True)


def aprender_condicion(aciertos: list, fallos: list) -> tuple:
    """Literales (rasgos) presentes en todos los aciertos que descartan más fallos, elegidos uno a uno (codicioso).
    Sin aciertos no hay nada que generalizar: devuelve ()."""
    if not aciertos:
        return ()
    comunes = set.intersection(*aciertos)
    elegidos: list = []
    vivos = list(fallos)
    while vivos and len(elegidos) < MAX_LITERALES:
        mejor = max(comunes - set(elegidos), key=lambda lit: (sum(lit not in f for f in vivos), -len(str(lit)), str(lit)),
                    default=None)
        if mejor is None or not any(mejor not in f for f in vivos):
            break
        elegidos.append(mejor)
        vivos = [f for f in vivos if mejor in f]
    return tuple(sorted(elegidos))


def _sitios_por_neurona() -> dict:
    por: dict = {}
    for linea in CACHE.read_text(encoding="utf-8").splitlines():
        d = json.loads(linea)
        if d["estado"] not in ("equivalente", "divergente"):
            continue  # timeouts y batería insuficiente no dicen nada de la corrección
        por.setdefault(d["neurona"], []).append((d["estado"] == "equivalente", {tuple(r) for r in d["rasgos"]}))
    return por


def aprender(escribir: bool) -> None:
    por = _sitios_por_neurona()
    # Validación dejando uno fuera: ¿se habría aplicado este sitio con la condición aprendida sin él?
    antes = [0, 0]   # (aciertos propuestos, fallos propuestos) sin condiciones
    despues = [0, 0]
    condiciones = {}
    for neurona, sitios in por.items():
        for i, (ok, rasgos) in enumerate(sitios):
            resto = sitios[:i] + sitios[i + 1:]
            cond = aprender_condicion([r for o, r in resto if o], [r for o, r in resto if not o])
            antes[0 if ok else 1] += 1
            if set(cond) <= rasgos:
                despues[0 if ok else 1] += 1
        condiciones[neurona] = aprender_condicion([r for o, r in sitios if o], [r for o, r in sitios if not o])
    total_ok, total_mal = antes
    print(f"neuronas con sitios: {len(por)}; sitios: {total_ok} correctos, {total_mal} rompen")
    print(f"sin condiciones: propone {total_ok + total_mal}, correctas {total_ok / max(1, sum(antes)):.0%}")
    print(f"con condiciones (dejando uno fuera): propone {sum(despues)}, correctas "
          f"{despues[0] / max(1, sum(despues)):.0%}; conserva {despues[0]}/{total_ok} aciertos, "
          f"evita {total_mal - despues[1]}/{total_mal} fallos")
    utiles = {n: c for n, c in condiciones.items() if c}
    for n, c in sorted(utiles.items()):
        ok = sum(o for o, _ in por[n])
        print(f"  {n}: {ok}/{len(por[n])} correctas -> si {', '.join(f'{v} {k}={x}' for v, k, x in c)}")
    sin_acierto = sorted(n for n, s in por.items() if not any(o for o, _ in s) and len(s) >= 3)
    if sin_acierto:
        print(f"  sin ningún acierto en ≥3 sitios (candidatas a morir): {', '.join(sin_acierto)}")
    if escribir:
        mueren = {n: f"ningún acierto en {len(por[n])} sitios donde encaja (selección natural)" for n in sin_acierto}
        escribir_cambios({n: c for n, c in utiles.items() if n not in mueren}, mueren)


def escribir_cambios(condiciones: dict, mueren: dict) -> None:
    """Escribe las condiciones aprendidas y retira las neuronas que mueren (anotando la muerte en el diario y en
    `neuronas_muertas.json`, para que no vuelvan a nacer). Usa el mismo escritor que los nacimientos."""
    import nacer

    reglas = nacer.nacidas()
    todas = nacer.condiciones_escritas()
    todas.update(condiciones)
    for nombre in mueren:
        reglas.pop(nombre, None)
        todas.pop(nombre, None)
    nacer.escribir(reglas, todas)
    if mueren:
        nacer.MUERTAS.write_text(json.dumps(sorted(nacer.muertas() | set(mueren)), indent=1), encoding="utf-8")
    ahora = datetime.now()
    with nacer.DIARIO.open("a", encoding="utf-8") as f:
        for nombre, motivo in mueren.items():
            f.write(f"- {ahora:%Y-%m-%d %H:%M} · muere `{nombre}`: {motivo}\n")
        for nombre, cond in condiciones.items():
            f.write(f"- {ahora:%Y-%m-%d %H:%M} · `{nombre}` aprende de sus contraejemplos: solo si "
                    + ", ".join(f"{v} {k}={x}" for v, k, x in cond) + "\n")
    print(f"Escritas {len(condiciones)} condiciones; mueren {len(mueren)} neuronas.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="orden", required=True)
    m = sub.add_parser("medir")
    m.add_argument("--hilos", type=int, default=3)
    a = sub.add_parser("aprender")
    a.add_argument("--escribir", action="store_true")
    args = parser.parse_args(argv)
    if args.orden == "medir":
        medir(args.hilos)
    else:
        aprender(args.escribir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
