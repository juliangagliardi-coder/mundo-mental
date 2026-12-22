"""Informe del ancla: el gimnasio real (mejoras de rendimiento que hicieron expertos de CPython, more-itertools y sympy).

Para cada ejercicio se prueban todos los mecanismos automáticos de Mundo Mental (reglas escritas y propias, buscador
especial con parámetros por defecto y literales, atajo por tamaño, regex → translate) y el juez decide. Se compara la
mejora con la que consiguió el experto (`gimnasio_real/soluciones.jsonl`). Una función cuenta como resuelta si su
candidata se adopta en al menos 2 de 3 medidas (se da la mediana de las tres).

    python entrenamiento/ancla.py
"""
from __future__ import annotations

import ast
import json
import random
import sys
from contextlib import contextmanager
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

import comportamiento as C  # noqa: E402
import identidades as I  # noqa: E402
from entrenamiento import mecanismos_reales as M  # noqa: E402
from entrenamiento.medicion import confirmar_con_despacho  # noqa: E402
from mundo_mental.evaluador import EvaluadorAislado  # noqa: E402


def ejercicios():
    """Lee el ancla fija sin recorrer los gimnasios ajenos a esta medición."""
    archivo = AQUI / "gimnasio_real" / "ejercicios.py"
    fuente = archivo.read_text(encoding="utf-8")
    return [(archivo, nodo.name, ast.get_source_segment(fuente, nodo))
            for nodo in ast.parse(fuente).body if isinstance(nodo, ast.FunctionDef)]


def candidatas(archivo, nombre: str, codigo: str):
    vistas = set()
    for mecanismo, cand in _candidatas(archivo, nombre, codigo):
        if cand not in vistas:
            vistas.add(cand)
            yield mecanismo, cand
        mejor = C.usar_importados(archivo, cand)
        if mejor not in vistas:
            vistas.add(mejor)
            yield mecanismo + " (importados del módulo)", mejor


def _candidatas(archivo, nombre: str, codigo: str):
    from mundo_mental import reglas

    for regla, cand in reglas.candidatos(codigo):
        if regla != "normalizar" and "respaldo" not in regla:
            yield regla, cand
    for e, cand in C.atajo_por_tamano(archivo, nombre, codigo)[:2]:
        yield f"atajo {e}", cand
    regex = C.regex_a_translate(archivo, nombre, codigo)
    if regex:
        yield "regex a translate", regex
    yield from M.candidatas(archivo, nombre, codigo)
    try:
        from entrenamiento import minar_mecanismos
        yield from minar_mecanismos.candidatas(archivo, nombre, codigo)
    except Exception:  # noqa: BLE001
        pass
    for forma in C.ITERADOR[:2]:  # contar consumiendo, si solo recorre su argumento
        fn = ast.parse(codigo).body[0]
        if fn.args.args and C._solo_recorre(fn, fn.args.args[0].arg):
            yield "una pasada", (C.candidata_programa(codigo, forma) if forma.startswith("def f(")
                                 else C.candidata_especial(codigo, nombre, forma))
    f = C._modulo(archivo).get(nombre)
    if f is not None:  # especialización del parámetro por defecto con literales propios
        fn = ast.parse(codigo).body[0]
        entradas = I._entradas(random.Random(7), True)
        try:
            v = tuple(repr(f(x)) for x in entradas)
            for e in C.vocabulario_texto(C.literales(fn)):
                if tuple(repr(eval(e, {"xs": x})) for x in entradas) == v:  # noqa: S307
                    yield f"especial {e}", C.candidata_especial(codigo, nombre, e)
        except Exception:  # noqa: BLE001
            pass


def fuente_experto(archivo, codigo, experto):
    """Recupera imports estándar omitidos al extraer el def, sin editar el gimnasio."""
    import builtins
    from mundo_mental.imports_conocidos import _ligados, completar_imports

    fuente = archivo.read_text(encoding="utf-8")
    _, imports = completar_imports(experto, fuente)
    # Las extracciones también pueden perder constantes de su módulo original.
    # Solo restauramos un nombre si una dependencia directa ya usada por el
    # ejercicio lo define de forma inequívoca (p. ej. una bandera de disponibilidad).
    espacio = C._modulo(archivo)
    arbol = ast.parse(experto)
    usados = {n.id for n in ast.walk(arbol) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    faltan = usados - _ligados(arbol) - _ligados(ast.parse("\n".join(imports))) - set(espacio) - set(dir(builtins))
    dependencias = {n.module for n in ast.parse(fuente).body if isinstance(n, ast.ImportFrom) and n.module
                    and any((a.asname or a.name) in usados for a in n.names)}
    for nombre in sorted(faltan):
        origenes = [m for m in sorted(dependencias) if m in sys.modules and nombre in vars(sys.modules[m])]
        if len(origenes) == 1:
            imports.append(f"from {origenes[0]} import {nombre}")
    prefijo = "\n".join(imports) + "\n\n" if imports else ""
    return fuente.replace(codigo, prefijo + experto, 1)


@contextmanager
def contexto_experto(archivo, fuente):
    espacio = {"__name__": "gimnasio_" + archivo.parent.name}
    exec(compile(fuente, str(archivo), "exec"), espacio)
    previo = C._MODULOS.get(archivo)
    C._MODULOS[archivo] = espacio
    try:
        with M.contexto_modulo(archivo, espacio):
            yield
    finally:
        if previo is None:
            C._MODULOS.pop(archivo, None)
        else:
            C._MODULOS[archivo] = previo


def sobre_expertos() -> int:
    """¿Mejora Mundo Mental la versión YA optimizada por el experto? Se parte de ella (se sustituye en el módulo) y se
    prueban los mismos mecanismos; adoptada en 2 de 3 medidas = le gana al experto en esa función."""
    soluciones = {d["nombre"]: d for d in map(json.loads, (AQUI / "gimnasio_real" / "soluciones.jsonl")
                                              .read_text(encoding="utf-8").splitlines())}
    evaluador = EvaluadorAislado(tiempo_limite_s=90.0, reintento_por_tiempo=2.0)
    ganadas = 0
    for archivo, nombre, codigo in ejercicios():
        if nombre not in soluciones:
            continue
        experto = soluciones[nombre]["rapido"]
        fuente = fuente_experto(archivo, codigo, experto)
        ganadora = None
        with contexto_experto(archivo, fuente):
            for mecanismo, cand in candidatas(archivo, nombre, experto):
                mejora, _, curva = confirmar_con_despacho(fuente, experto, cand, nombre, archivo, [],
                    lambda c: evaluador.evaluar(fuente, fuente.replace(experto, c, 1), nombre, [], ruta_modulo=archivo))
                if mejora is not None:
                    ganadora = (mecanismo + " (despacho)" if curva else mecanismo, mejora)
                    break
        ganadas += ganadora is not None
        print(f"{nombre:<36} {'MEJORA AL EXPERTO' if ganadora else '—':<18} "
              f"{(ganadora[0][:34] if ganadora else ''):<36} {f'{ganadora[1]:+.0%}' if ganadora else ''}", flush=True)
    print(f"--> Mundo Mental mejora la versión del experto en {ganadas} de {len(soluciones)}")
    return 0


def main() -> int:
    if "--sobre-expertos" in sys.argv:
        return sobre_expertos()
    expertos = {d["nombre"]: d["mejora"] for d in map(json.loads, (AQUI / "gimnasio_real" / "soluciones.jsonl")
                                                       .read_text(encoding="utf-8").splitlines())}
    evaluador = EvaluadorAislado(tiempo_limite_s=90.0, reintento_por_tiempo=2.0)
    resueltas = 0
    filas = []
    for archivo, nombre, codigo in ejercicios():
        fuente = archivo.read_text(encoding="utf-8")
        ganadora = None
        for mecanismo, cand in candidatas(archivo, nombre, codigo):
            mejora, _, curva = confirmar_con_despacho(fuente, codigo, cand, nombre, archivo, [],
                lambda c: evaluador.evaluar(fuente, fuente.replace(codigo, c, 1), nombre, [], ruta_modulo=archivo))
            if mejora is not None and (ganadora is None or mejora > ganadora[1]):
                ganadora = (mecanismo + " (despacho)" if curva else mecanismo, mejora)
        resueltas += ganadora is not None
        filas.append((nombre, ganadora, expertos.get(nombre)))
        print(f"{nombre:<36} {'RESUELTA' if ganadora else '—':<9} "
              f"{(ganadora[0][:34] if ganadora else ''):<36} {f'{ganadora[1]:+.0%}' if ganadora else '':>6} "
              f"(experto {expertos.get(nombre, 0):+.0%})", flush=True)
    print(f"--> ancla: {resueltas} de {len(filas)}")
    ganadas = sum(g is not None and experto is not None and g[1] > experto for _, g, experto in filas)
    print(f"--> supera la mejora registrada por el experto en {ganadas} de {len(filas)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
