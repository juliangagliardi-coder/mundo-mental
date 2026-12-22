"""Nacimiento de neuronas: Mundo Mental escribe reglas nuevas a partir de sus propias ideas, sin que nadie las programe.

Fuentes de moléculas (`mundo_mental/moleculas.py`): las mejoras adoptadas que guarda la memoria procedimental, los
candidatos rechazados de la memoria episódica (el sistema respiratorio: también las ideas muertas circulan) y los
pares verificados de la fábrica. Cada molécula se ofrece a las funciones de los gimnasios que NO la originaron; si
acelera alguna de verdad (ralentizador: equivalente en ≥ 20 entradas y ≥ 1,5× más rápida), nace como función nueva en
`mundo_mental/reglas_aprendidas.py` y se anota en el diario (`DIARIO.md`). Las neuronas ya nacidas no se repiten.

Las reglas aprendidas solo proponen: cada candidato que generen pasa por el evaluador como cualquier otro.

    python entrenamiento/nacer.py [--mente entrenamiento/.mente] [--maximo 25]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import sqlite3
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(AQUI))

import ralentizador  # noqa: E402
from mundo_mental.evaluador import ejecutar_en_subproceso  # noqa: E402
from mundo_mental.cerebro_propio import explorador  # noqa: E402
from mundo_mental.moleculas import Molecula, formas_de  # noqa: E402
from respiratorio import funciones_de_gimnasios, rechazos  # noqa: E402
from entrenamiento.adopciones import huella_par, refutadas  # noqa: E402

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)

MODULO = REPO / "mundo_mental" / "reglas_aprendidas.py"
# Neuronas que murieron por selección natural (`condiciones.py`: ningún acierto donde encajan). No vuelven a nacer.
MUERTAS = REPO / "mundo_mental" / "neuronas_muertas.json"
DIARIO = REPO / "DIARIO.md"
CABECERA = '''"""Reglas que Mundo Mental aprendió solo. Generado por `entrenamiento/nacer.py`: no editar a mano.

Cada función nació de una molécula (un cambio antes → después visto en una de sus propias ideas) que, ofrecida a
otra función, la aceleró de verdad. Solo proponen: el evaluador decide, como con cualquier candidato.
"""
from mundo_mental.moleculas import Molecula
'''


def nacidas() -> dict:
    """{nombre: (antes, despues, huecos, docstring)} de las reglas ya nacidas (se leen del propio módulo generado)."""
    if not MODULO.is_file():
        return {}
    arbol = ast.parse(MODULO.read_text(encoding="utf-8"))
    moleculas = {}
    for n in arbol.body:
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "Molecula":
            kw = {k.arg: ast.literal_eval(k.value) for k in n.value.keywords}
            moleculas[n.targets[0].id] = (kw["antes"], kw["despues"], bool(kw.get("huecos")))
    salida = {}
    for n in arbol.body:
        if isinstance(n, ast.FunctionDef):
            salida[n.name] = moleculas[f"_M_{n.name}"] + (ast.get_docstring(n) or "",)
    return salida


def _simplificacion(tanda, veredictos, funciones):
    """(nombre, veredicto) de la primera candidata casi tan rápida (≥ 0,95×) y menos compleja que su original."""
    from mundo_mental.adopcion import medir_complejidad

    for (nombre, codigo), (estado, r) in zip(tanda, veredictos):
        if estado != "ok" or r.get("motivo") == "distinto" or r.get("factor", 0) < 0.95:
            continue
        antes, despues = medir_complejidad(funciones[nombre], nombre), medir_complejidad(codigo, nombre)
        if antes is None or despues is None or despues.total >= antes.total:
            continue
        estado2, r2 = ejecutar_en_subproceso(ralentizador.validar, (codigo, funciones[nombre], nombre, True), 60.0)
        if estado2 == "ok" and r2.get("ok"):
            r2["simplifica"] = f"{antes.total}->{despues.total}"
            return nombre, r2
    return None


def condiciones_escritas() -> dict:
    """{nombre: condiciones} que Curiosidad aprendió de los contraejemplos (`condiciones.py`) y ya están en el
    módulo. Se conservan al regenerarlo en cada nacimiento."""
    if not MODULO.is_file():
        return {}
    salida = {}
    for n in ast.parse(MODULO.read_text(encoding="utf-8")).body:
        if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "Molecula":
            for k in n.value.keywords:
                if k.arg == "condiciones":
                    salida[n.targets[0].id[3:]] = ast.literal_eval(k.value)
    return salida


def muertas() -> set:
    return set(json.loads(MUERTAS.read_text(encoding="utf-8"))) if MUERTAS.is_file() else set()


def escribir(reglas: dict, condiciones: dict = None) -> None:
    condiciones = condiciones_escritas() if condiciones is None else condiciones
    partes = [CABECERA]
    for nombre, (antes, despues, huecos, doc) in reglas.items():
        extra = ", huecos=True" if huecos else ""
        if condiciones.get(nombre):
            extra += f", condiciones={tuple(condiciones[nombre])!r}"
        partes.append(f"\n_M_{nombre} = Molecula(antes={antes!r}, despues={despues!r}{extra})\n\n\n"
                      f"def {nombre}(fn) -> bool:\n    {doc!r}\n    return _M_{nombre}.aplicar(fn)\n")
    partes.append("\n\nAPRENDIDAS = {" + ", ".join(f"{n!r}: {n}" for n in reglas) + "}\n")
    MODULO.write_text("".join(partes), encoding="utf-8")


def fuentes(mente: Path, funciones: dict, fabrica: Path) -> list:
    """(molécula, funciones de origen, de dónde viene) de todas las fuentes."""
    pares = []  # (función de origen, original, otra versión, procedencia)
    for funcion, codigo, _ in rechazos(mente):
        if funcion in funciones:
            pares.append((funcion, funciones[funcion], codigo, "idea rechazada"))
    c = sqlite3.connect(f"file:{mente / 'memoria' / 'biblioteca.sqlite3'}?mode=ro", uri=True)
    for contenido, m in c.execute("select contenido, metadata from recuerdos where categoria='optimizacion'"):
        m = json.loads(m)
        if m.get("codigo_previo"):
            pares.append((m.get("funcion", "?"), m["codigo_previo"], contenido, "mejora adoptada"))
    if fabrica.is_file():
        for linea in fabrica.read_text(encoding="utf-8").splitlines():
            p = json.loads(linea)
            pares.append((p["nombre"], p["lento"], p["rapido"], "par de la fábrica"))
    # Identidades descubiertas sin modelo: un bucle y la expresión rápida equivalente, encontradas enumerando
    # programas y agrupándolos por comportamiento (`identidades.py --bucles`, idea de Ruler/QuickSpec).
    descartadas = {r["huella"] for r in refutadas()}
    for identidades in sorted((AQUI / "datos").glob("identidades_pares*.jsonl")):  # listas y textos
        for k, linea in enumerate(identidades.read_text(encoding="utf-8").splitlines()):
            p = json.loads(linea)
            if huella_par(p.get("nombre"), p["lento"], p["rapido"]) in descartadas:
                continue
            pares.append((f"{identidades.stem}_{k}", p["lento"], p["rapido"], "identidad descubierta"))
    # Pares de expertos humanos sacados del historial de proyectos reales y verificados por el juez (`arqueologia.py`).
    humanos = AQUI / "datos" / "arqueologia" / "pares.jsonl"
    if humanos.is_file():
        for linea in humanos.read_text(encoding="utf-8").splitlines():
            p = json.loads(linea)
            pares.append((f"{p['nombre']} ({p['origen']})", p["lento"], p["rapido"], "par humano real"))
    por_id = {}
    for origen, original, otra, procedencia in pares:
        m = Molecula.de_par(original, otra)
        if m is not None:
            por_id.setdefault(m.ident, (m, set(), procedencia))[1].add(origen)
    # Después de las exactas, las mismas con huecos en las constantes (encajan con otros valores).
    for m, origenes, procedencia in list(por_id.values()):
        h = m.con_huecos()
        if h is not None:
            por_id.setdefault(h.ident, (h, set(origenes), procedencia))
    return list(por_id.values())


def refutacion_en_sitios(molecula) -> str | None:
    """Juzga la molécula recién encontrada en TODOS los sitios de los gimnasios donde se aplica (batería, estrés y atacante,
    sin medir tiempos). Si en uno solo cambia el resultado, no nace: una neurona aprendida debe ser correcta donde encaja
    (`revalidar_reglas.py` retiraba después las que nacían mal; así ya no nacen). Devuelve el motivo o None."""
    import revalidar_reglas
    from condiciones import ejercicios

    import copy

    for archivo, nombre, codigo in ejercicios():
        # Como la aplica el sistema (`reglas.candidatos`): sobre la función ya normalizada.
        fn = copy.deepcopy(revalidar_reglas._normalizada(codigo))
        try:
            if not molecula.aplicar(fn):
                continue
        except Exception:  # noqa: BLE001 - una regla que no sabe tratar un caso no se aplica
            continue
        ast.fix_missing_locations(fn)
        r = revalidar_reglas._juzgar(archivo, nombre, codigo, ast.unparse(fn))
        if r["estado"] in revalidar_reglas.CONDENAN:
            return f"{r['estado']} en `{nombre}` con {r.get('contraejemplo') or r.get('error')}"
    return None


def guardar_nacimiento(reglas: dict, regla: str, doc: str, commit: bool) -> None:
    """Escribe el módulo y el diario y, con `commit`, guarda esa neurona en git (una por commit: si el tiempo corta
    la pasada, no queda nada a medias)."""
    escribir(reglas)
    if not DIARIO.is_file():
        DIARIO.write_text("# Diario de Mundo Mental\n\nLo escribe el propio sistema cuando aprende algo.\n",
                          encoding="utf-8")
    with DIARIO.open("a", encoding="utf-8") as f:
        f.write(f"- {datetime.now():%Y-%m-%d %H:%M} · nace `{regla}`: {doc}\n")
    if commit:
        # Solo estos dos archivos (`--`), aunque haya otros cambios a medias. El autor es el propio sistema.
        rutas = [str(MODULO.relative_to(REPO)), str(DIARIO.relative_to(REPO))]
        subprocess.run(["git", "add", "--", *rutas], cwd=REPO, capture_output=True, creationflags=_SIN_VENTANA)
        r = subprocess.run(["git", "-c", "user.name=Mundo Mental", "-c", "user.email=mundo-mental@local",
                            "commit", "-q", "-m", f"Nace {regla} ({len(reglas)} neuronas aprendidas)\n\n{doc}",
                            "--", *rutas], cwd=REPO, capture_output=True, text=True, creationflags=_SIN_VENTANA)
        print("commit:", "ok" if r.returncode == 0 else r.stderr.strip()[:200], flush=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--mente", type=Path, default=AQUI / ".mente")
    parser.add_argument("--fabrica", type=Path, default=AQUI / "datos" / "fabrica" / "pares.jsonl")
    parser.add_argument("--commit", action="store_true",
                        help="Guardar cada nacimiento en git (solo el módulo generado y el diario)")
    parser.add_argument("--maximo", type=int, default=25, help="Nacimientos como mucho en esta pasada")
    parser.add_argument("--trabajadores", type=int, default=1, help="Verificaciones a la vez")
    parser.add_argument("--segundos", type=float, default=float("inf"), help="Tiempo máximo de la pasada")
    args = parser.parse_args(argv)
    fin = time.monotonic() + args.segundos
    funciones = funciones_de_gimnasios()
    reglas = nacidas()
    ya = {(a, d, h) for a, d, h, _ in reglas.values()}
    # Las moléculas que ya se probaron sin éxito no se repiten (hasta que cambien los gimnasios).
    probadas_ruta = args.mente / "nacer_probadas.json"
    huella_gimnasios = hashlib.md5("".join(sorted(funciones)).encode("utf-8")).hexdigest()
    probadas = json.loads(probadas_ruta.read_text(encoding="utf-8")) if probadas_ruta.is_file() else {}
    if probadas.get("gimnasios") != huella_gimnasios:
        probadas = {"gimnasios": huella_gimnasios, "ids": []}
    hechas = set(probadas["ids"])
    # Moléculas que hay que volver a probar (p. ej. tras cambiar el criterio de nacimiento): se piden dejando sus ids
    # en `nacer_reintentar.json`; editar `nacer_probadas.json` a mano no sirve si hay un nacer en marcha (lo reescribe).
    reintentar = args.mente / "nacer_reintentar.json"
    if reintentar.is_file():
        hechas -= set(json.loads(reintentar.read_text(encoding="utf-8")))
        reintentar.unlink()
    difuntas = muertas()
    candidatas = [x for x in fuentes(args.mente, funciones, args.fabrica)
                  if (x[0].antes, x[0].despues, x[0].huecos) not in ya and x[0].ident not in hechas
                  and f"aprendida_{x[0].ident}" not in difuntas]
    print(f"{len(funciones)} funciones; {len(candidatas)} moléculas por probar; {len(reglas)} reglas ya nacidas",
          flush=True)
    indice = {False: {}, True: {}}  # por forma exacta y por forma con huecos
    for nombre, lento in funciones.items():
        for huecos in (False, True):
            for forma in formas_de(ast.parse(lento).body[0], huecos):
                indice[huecos].setdefault(forma, []).append(nombre)
    nuevas = 0
    for m, origenes, procedencia in candidatas:
        if nuevas >= args.maximo or time.monotonic() > fin:
            break
        intentos = []
        for nombre in indice[m.huecos].get(m.primera, []):
            if nombre in origenes:
                continue
            arbol = ast.parse(funciones[nombre])
            if m.aplicar(arbol.body[0]):
                intentos.append((nombre, ast.unparse(arbol)))
        if len(intentos) > args.trabajadores and explorador() is not None:  # las funciones donde el explorador ve más futuro, antes
            definicion = f"{m.antes}\n=>\n{m.despues}" + ("\n(con huecos)" if m.huecos else "")
            e = explorador()
            e.defs.setdefault(m.ident, definicion)
            # Cada consulta cuesta segundos en este PC: se puntúan como mucho 12 y el resto sigue en su orden.
            cabeza, cola = intentos[:12], intentos[12:]
            prob = [e.probabilidades(funciones[n], [(m.ident, c)])[0] for n, c in cabeza]
            intentos = [x for _, x in sorted(zip(prob, cabeza), key=lambda t: -t[0])] + cola
        exito = None
        # Se verifican en tandas de `trabajadores` procesos a la vez (el modo de RAM decide cuántos).
        for k in range(0, len(intentos), args.trabajadores):
            if time.monotonic() > fin:
                break
            tanda = intentos[k:k + args.trabajadores]
            with ThreadPoolExecutor(max_workers=len(tanda)) as grupo:
                veredictos = list(grupo.map(lambda x: ejecutar_en_subproceso(
                    ralentizador.validar, (x[1], funciones[x[0]], x[0]), 60.0), tanda))
            exito = next(((nombre, r) for (nombre, _), (e, r) in zip(tanda, veredictos)
                          if e == "ok" and r.get("ok")), None)
            if exito:
                break
            # Si no acelera lo bastante pero SIMPLIFICA sin ser más lenta, también nace (mismo criterio que el juez al
            # adoptar: menos complejidad sin perder rendimiento). Sin esto, las comprensiones o el `join` no nacían
            # nunca: su ganancia típica es 1,2-1,4× y el umbral de nacimiento era 1,5×.
            exito = _simplificacion(tanda, veredictos, funciones)
            if exito:
                break
        if exito:
            motivo_rechazo = refutacion_en_sitios(m)
            if motivo_rechazo:
                # Acelera donde se probó pero cambia el resultado en otro sitio: muere antes de nacer y no vuelve a intentarse.
                print(f"RECHAZADA al nacer aprendida_{m.ident}: {motivo_rechazo}", flush=True)
                MUERTAS.write_text(json.dumps(sorted(muertas() | {f"aprendida_{m.ident}"}), indent=1), encoding="utf-8")
                difuntas.add(f"aprendida_{m.ident}")
                hechas.add(m.ident)
                continue
            nombre, r = exito
            regla = f"aprendida_{m.ident}"
            doc = (f"Nació el {datetime.now():%Y-%m-%d} de una {procedencia} en `{sorted(origenes)[0]}`; "
                   + (f"simplificó `{nombre}` (complejidad {r['simplifica']}) sin hacerla más lenta ({r['factor']}×)."
                      if r.get("simplifica") else f"aceleró `{nombre}` {r['factor']}×."))
            reglas[regla] = (m.antes, m.despues, m.huecos, doc)
            nuevas += 1
            print(f"NACE {regla}: {doc}", flush=True)
            guardar_nacimiento(reglas, regla, doc, args.commit)
        else:
            if time.monotonic() <= fin:  # probada entera sin éxito
                hechas.add(m.ident)
                probadas["ids"] = sorted(hechas)
                probadas_ruta.write_text(json.dumps(probadas), encoding="utf-8")
    print(f"--> {nuevas} neuronas nuevas; {len(reglas)} en total")
    return 0


if __name__ == "__main__":
    sys.exit(main())
