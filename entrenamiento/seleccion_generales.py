"""Selección natural de las reglas generales: las que no aciertan en ningún sitio donde encajan, mueren.

Las neuronas ya pasan por esto (`condiciones.py`); las reglas generales no. Cada regla general se valida (sin medir
rendimiento) en cada función de los gimnasios donde encaja; la que no da ni un resultado correcto en al menos 3 sitios
muere: sale de `mundo_mental/reglas_generales.py` y se anota en `generales_muertas.json` para no volver a nacer.

Además, como las neuronas, cada regla aprende de sus contraejemplos una condición sobre el sitio (cómo se usan sus
variables fuera del tramo: `condiciones.aprender_condicion`), y se escribe si, validando dejando uno fuera, evita
fallos sin perder aciertos.

    python entrenamiento/seleccion_generales.py [--morir] [--condiciones]
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

import generalizar  # noqa: E402
from condiciones import _evaluar, aprender_condicion, ejercicios  # noqa: E402
from mundo_mental.generalizacion import MoleculaGeneral  # noqa: E402

CACHE = AQUI / "datos" / "condiciones" / "generales.jsonl"
MINIMO_SITIOS = 3


def medir() -> dict:
    """{regla: [estados]} validando cada regla general en cada función donde encaja (con caché)."""
    hechos: dict = {}
    if CACHE.is_file():
        for linea in CACHE.read_text(encoding="utf-8").splitlines():
            d = json.loads(linea)
            hechos.setdefault(d["regla"], {})[d["funcion"]] = d["estado"]
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    lista = ejercicios()
    with CACHE.open("a", encoding="utf-8") as f:
        for nombre, r in generalizar.ya_nacidas().items():
            regla = MoleculaGeneral(r["antes"], r["despues"])
            necesarias = generalizar.palabras_necesarias(regla)
            for archivo, funcion, codigo in lista:
                if funcion in hechos.get(nombre, {}) or not all(p in codigo for p in necesarias):
                    continue
                candidato = generalizar._encaja(regla, codigo)
                if candidato is None:
                    continue
                estado = _evaluar(archivo, funcion, codigo, candidato)
                hechos.setdefault(nombre, {})[funcion] = estado
                f.write(json.dumps({"regla": nombre, "funcion": funcion, "estado": estado}, ensure_ascii=False) + "\n")
                f.flush()
    return {n: list(v.values()) for n, v in hechos.items() if n in generalizar.ya_nacidas()}


def aprender_condiciones() -> dict:
    """{regla: condición} para las reglas cuya condición, dejando uno fuera, evita fallos sin perder aciertos."""
    estados: dict = {}
    for linea in CACHE.read_text(encoding="utf-8").splitlines():
        d = json.loads(linea)
        if d["estado"] in ("equivalente", "divergente"):
            estados.setdefault(d["regla"], {})[d["funcion"]] = d["estado"] == "equivalente"
    codigos = {n: c for _, n, c in ejercicios()}
    salida = {}
    for nombre, r in generalizar.ya_nacidas().items():
        if r.get("condiciones") or nombre not in estados:
            continue
        regla = MoleculaGeneral(r["antes"], r["despues"])
        sitios = []
        for funcion, ok in estados[nombre].items():
            rasgos = regla.rasgos(ast.parse(codigos[funcion]).body[0]) if funcion in codigos else None
            if rasgos is not None:
                sitios.append((ok, rasgos))
        fallos = sum(not ok for ok, _ in sitios)
        if not fallos or len(sitios) < 4:
            continue
        evitados = perdidos = 0
        for i, (ok, rasgos) in enumerate(sitios):
            resto = sitios[:i] + sitios[i + 1:]
            cond = aprender_condicion([x for o, x in resto if o], [x for o, x in resto if not o])
            aplica = set(cond) <= rasgos
            evitados += (not ok) and not aplica
            perdidos += ok and not aplica
        cond = aprender_condicion([x for o, x in sitios if o], [x for o, x in sitios if not o])
        print(f"{nombre}: {len(sitios)} sitios, {fallos} fallos; condición {cond}: evita {evitados}, pierde {perdidos}")
        if cond and evitados > 2 * perdidos:
            salida[nombre] = cond
    return salida


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--morir", action="store_true", help="retirar las que no aciertan nunca")
    parser.add_argument("--condiciones", action="store_true", help="escribir las condiciones aprendidas")
    args = parser.parse_args(argv)
    por = medir()
    mueren = []
    for nombre, estados in sorted(por.items()):
        utiles = [e for e in estados if e in ("equivalente", "divergente")]
        bien = sum(e == "equivalente" for e in utiles)
        print(f"{nombre}: {bien}/{len(utiles)} sitios correctos")
        if len(utiles) >= MINIMO_SITIOS and bien == 0:
            mueren.append((nombre, len(utiles)))
    print(f"--> {len(por)} reglas generales medidas; candidatas a morir: {[n for n, _ in mueren]}")
    condiciones = aprender_condiciones()
    if args.condiciones and condiciones:
        reglas = generalizar.ya_nacidas()
        for nombre, cond in condiciones.items():
            reglas[nombre]["condiciones"] = sorted(cond)
        generalizar.escribir_generales(reglas)
        with (AQUI.parent / "DIARIO.md").open("a", encoding="utf-8") as f:
            for nombre, cond in condiciones.items():
                f.write(f"- {datetime.now():%Y-%m-%d %H:%M} · `{nombre}` aprende de sus contraejemplos: solo si "
                        + ", ".join(f"{v} {k}={x}" for v, k, x in cond) + "\n")
    if args.morir and mueren:
        reglas = generalizar.ya_nacidas()
        for nombre, _ in mueren:
            reglas.pop(nombre, None)
        generalizar.escribir_generales(reglas)
        generalizar.MUERTAS.write_text(json.dumps(sorted(generalizar.muertas() | {n for n, _ in mueren}), indent=1),
                                       encoding="utf-8")
        with (AQUI.parent / "DIARIO.md").open("a", encoding="utf-8") as f:
            for nombre, sitios in mueren:
                f.write(f"- {datetime.now():%Y-%m-%d %H:%M} · muere `{nombre}`: ningún acierto en {sitios} sitios "
                        "donde encaja (selección natural)\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
