"""Revalida TODAS las neuronas aprendidas y reglas generales con el juez actual y retira las incorrectas.

Filas 6 y 7 de OBJETIVOS_V1.md. Cada regla se aplica, tal y como la aplica el sistema (con sus condiciones aprendidas), en
cada función de los gimnasios donde encaja; el juez de hoy (batería, estrés y atacante, sin medir tiempos) decide. Una
regla con un solo sitio donde el resultado cambia (`divergente`) o donde produce código roto (`error_candidato`) está
refutada y se retira: sale de `reglas_aprendidas.py` / `reglas_generales.py` y queda anotada en el diario y en los
registros de muertas (no vuelve a nacer). Nada se esconde: el recuento de retiradas lo da el propio script.

Los estados `bateria_insuficiente`, `error_original` y `timeout` no prueban nada contra la regla y no la condenan. El
JSONL (con caché por huella de regla y función) conserva cada veredicto y el contraejemplo.

    python entrenamiento/revalidar_reglas.py --salida entrenamiento/datos/v1/reglas.jsonl [--retirar] [--hilos 2]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(AQUI))

CONDENAN = ("divergente", "error_candidato")


def _juzgar(archivo: Path, nombre: str, original: str, candidato: str) -> dict:
    from mundo_mental.evaluador import _trabajo_evaluacion, ejecutar_en_subproceso

    fuente = archivo.read_text(encoding="utf-8")
    estado, valor = ejecutar_en_subproceso(
        _trabajo_evaluacion, (fuente, fuente.replace(original, candidato, 1), nombre, [], str(archivo), None, 1, 1.0,
                              20, True), 90.0)
    if estado != "ok":
        return {"estado": estado}
    return {"estado": valor.estado, "contraejemplo": valor.contraejemplo_repr, "error": valor.error}


def sitios_neuronas(lista: list) -> list:
    """(tipo, regla, archivo, función, original, candidato) donde cada neurona se aplica de verdad."""
    from condiciones import neuronas
    from mundo_mental.moleculas import formas_de

    formas = {n: (formas_de(ast.parse(c).body[0]), formas_de(ast.parse(c).body[0], True)) for _, n, c in lista}
    trabajo = []
    for regla, m in neuronas().items():
        for archivo, nombre, codigo in lista:
            if m.primera not in formas[nombre][int(m.huecos)]:
                continue
            fn = ast.parse(codigo).body[0]
            try:
                if not m.aplicar(fn):
                    continue
            except Exception:  # noqa: BLE001 - una regla que no sabe tratar un caso no se aplica
                continue
            trabajo.append(("neurona", regla, archivo, nombre, codigo, ast.unparse(fn)))
    return trabajo


def sitios_generales(lista: list) -> list:
    import generalizar
    from mundo_mental.generalizacion import MoleculaGeneral

    trabajo = []
    for regla, r in generalizar.ya_nacidas().items():
        g = MoleculaGeneral(r["antes"], r["despues"], condiciones=r.get("condiciones", ()))
        necesarias = generalizar.palabras_necesarias(g)
        for archivo, nombre, codigo in lista:
            if not all(p in codigo for p in necesarias):
                continue
            candidato = generalizar._encaja(g, codigo)
            if candidato is not None:
                trabajo.append(("general", regla, archivo, nombre, codigo, candidato))
    return trabajo


def _normalizada(codigo: str):
    """La función tal como `reglas.candidatos` la entrega a cada regla: ya normalizada (o tal cual si no se deja)."""
    import copy

    from mundo_mental import reglas

    original = reglas._funcion(ast.parse(codigo))
    crudo = copy.deepcopy(original)
    try:
        reglas.normalizar(original)
    except Exception:  # noqa: BLE001
        original = crudo
    return original


def sitios_como_el_sistema(lista: list) -> list:
    """Los candidatos que el sistema construye de verdad (`reglas.candidatos`): cada regla propia SOLA sobre la función ya
    normalizada. Es lo que llega al juez en cada adopción; aplicar la regla a la función sin normalizar da otro código.
    Se reproduce solo la parte propia (neuronas y reglas generales) para no recorrer las reglas escritas."""
    import copy

    import generalizar
    from condiciones import neuronas
    from mundo_mental.generalizacion import MoleculaGeneral
    from mundo_mental.moleculas import formas_de

    moleculas = neuronas()
    generales = {n: MoleculaGeneral(r["antes"], r["despues"], condiciones=r.get("condiciones", ()))
                 for n, r in generalizar.ya_nacidas().items()}
    necesarias = {n: generalizar.palabras_necesarias(g) for n, g in generales.items()}
    trabajo = []
    for archivo, nombre, codigo in lista:
        try:
            base = _normalizada(codigo)
            formas = (formas_de(base), formas_de(base, True))
        except Exception:  # noqa: BLE001
            continue
        for regla, m in moleculas.items():
            if m.primera not in formas[int(m.huecos)]:
                continue
            fn = copy.deepcopy(base)
            try:
                if m.aplicar(fn):
                    ast.fix_missing_locations(fn)
                    trabajo.append(("neurona", regla, archivo, nombre, codigo, ast.unparse(fn)))
            except Exception:  # noqa: BLE001 - una regla que no sabe tratar un caso no se aplica
                continue
        for regla, g in generales.items():
            if not all(p in codigo for p in necesarias[regla]):
                continue
            fn = copy.deepcopy(base)
            try:
                if g.aplicar(fn):
                    ast.fix_missing_locations(fn)
                    trabajo.append(("general", regla, archivo, nombre, codigo, ast.unparse(fn)))
            except Exception:  # noqa: BLE001
                continue
    return trabajo


def huella(tipo: str, regla: str, nombre: str, original: str, candidato: str) -> str:
    return hashlib.sha256(json.dumps([tipo, regla, nombre, original, candidato]).encode()).hexdigest()[:16]


def retirar(refutadas: dict) -> None:
    """Quita las reglas refutadas de sus módulos y las anota (misma vía que la selección natural)."""
    import generalizar
    import nacer

    ahora = datetime.now()
    neuronas = {r for t, r in refutadas if t == "neurona"}
    generales = {r for t, r in refutadas if t == "general"}
    if neuronas:
        reglas, condiciones = nacer.nacidas(), nacer.condiciones_escritas()
        for r in neuronas:
            reglas.pop(r, None)
            condiciones.pop(r, None)
        nacer.escribir(reglas, condiciones)
        nacer.MUERTAS.write_text(json.dumps(sorted(nacer.muertas() | neuronas), indent=1), encoding="utf-8")
    if generales:
        reglas = generalizar.ya_nacidas()
        for r in generales:
            reglas.pop(r, None)
        generalizar.escribir_generales(reglas)
        generalizar.MUERTAS.write_text(json.dumps(sorted(generalizar.muertas() | generales), indent=1), encoding="utf-8")
    with (REPO / "DIARIO.md").open("a", encoding="utf-8") as f:
        for (tipo, regla), motivo in sorted(refutadas.items()):
            f.write(f"- {ahora:%Y-%m-%d %H:%M} · muere `{regla}`: revalidada con el juez de v1.0, {motivo}\n")


def main(argv=None) -> int:
    from condiciones import ejercicios

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--hilos", type=int, default=2)
    parser.add_argument("--retirar", action="store_true", help="retira las refutadas de los módulos generados")
    parser.add_argument("--desde-registro", action="store_true",
                        help="con --retirar: retira las refutadas ya anotadas en --salida sin volver a enumerar los sitios")
    parser.add_argument("--crudos", action="store_true",
                        help="aplica cada regla a la función SIN normalizar (por defecto, como lo hace el sistema)")
    parser.add_argument("--solo", default="", help="tipos a revalidar: neurona, general (por defecto, ambos)")
    args = parser.parse_args(argv)
    if args.desde_registro:
        refutadas = {}
        for r in map(json.loads, args.salida.read_text(encoding="utf-8").splitlines()):
            if r["estado"] in CONDENAN:
                refutadas.setdefault((r["tipo"], r["regla"]), f"{r['estado']} en `{r['funcion']}` con {r.get('contraejemplo')}")
        vivas = {("neurona", n) for n in __import__("condiciones").neuronas()} | {
            ("general", n) for n in __import__("generalizar").ya_nacidas()}
        refutadas = {k: v for k, v in refutadas.items() if k in vivas}
        if args.retirar and refutadas:
            retirar(refutadas)
        print(f"Retiradas {len(refutadas)} reglas: {sorted(r for _, r in refutadas)}")
        return 0
    lista = ejercicios()
    if args.crudos:
        trabajo = []
        if args.solo in ("", "neurona"):
            trabajo += sitios_neuronas(lista)
        if args.solo in ("", "general"):
            trabajo += sitios_generales(lista)
    else:
        trabajo = [t for t in sitios_como_el_sistema(lista) if args.solo in ("", t[0])]
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    hechos = {}
    if args.salida.is_file():
        for r in map(json.loads, args.salida.read_text(encoding="utf-8").splitlines()):
            hechos[r["huella"]] = r
    pendientes = [t for t in trabajo if huella(t[0], t[1], t[3], t[4], t[5]) not in hechos]
    print(f"{len(trabajo)} sitios, {len(pendientes)} por juzgar", flush=True)

    def uno(t):
        tipo, regla, archivo, nombre, original, candidato = t
        return t, _juzgar(archivo, nombre, original, candidato)

    with ThreadPoolExecutor(args.hilos) as pool, args.salida.open("a", encoding="utf-8") as f:
        for i, (t, r) in enumerate(pool.map(uno, pendientes), 1):
            fila = {"huella": huella(t[0], t[1], t[3], t[4], t[5]), "tipo": t[0], "regla": t[1], "funcion": t[3], **r}
            hechos[fila["huella"]] = fila
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")
            f.flush()
            if fila["estado"] in CONDENAN:
                print(f"REFUTADA {t[0]} {t[1]} en {t[3]}: {fila['estado']} {fila.get('contraejemplo') or fila.get('error')}", flush=True)
            if i % 50 == 0:
                print(f"  {i}/{len(pendientes)}", flush=True)
    vigentes = {h: hechos[h] for h in (huella(t[0], t[1], t[3], t[4], t[5]) for t in trabajo)}
    refutadas: dict = {}
    for r in vigentes.values():
        if r["estado"] in CONDENAN:
            refutadas.setdefault((r["tipo"], r["regla"]), f"{r['estado']} en `{r['funcion']}` con {r.get('contraejemplo')}")
    for tipo in ("neurona", "general"):
        reglas = {r["regla"] for r in vigentes.values() if r["tipo"] == tipo}
        malas = {r for t, r in refutadas if t == tipo}
        print(f"--> {tipo}s: {len(reglas)} con algún sitio juzgado, {len(malas)} refutadas")
    sin_sitio = []
    if args.solo in ("", "neurona"):
        from condiciones import neuronas
        sin_sitio += [n for n in neuronas() if not any(r["regla"] == n for r in vigentes.values())]
    print(f"--> neuronas sin ningún sitio de aplicación en los gimnasios: {len(sin_sitio)}")
    if args.retirar and refutadas:
        retirar(refutadas)
        print(f"Retiradas {len(refutadas)} reglas.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
