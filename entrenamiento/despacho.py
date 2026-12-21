"""Aprende despachos por tamaño a partir de entradas ejecutadas por el juez."""
from __future__ import annotations

import ast
import symtable
from collections import defaultdict
from statistics import median

from mundo_mental.evaluador import (InformeEvaluacion, _cargar_modulo, _compara, _llamar, _medir, _resolver,
                                    ejecutar_en_subproceso, paquete_de)
from mundo_mental.sondeo import sondear


TIPOS = (str, bytes, list, tuple, dict, set, frozenset, range)


def construir(original: str, candidata: str, parametro: str, umbral: int, tipos: tuple[str, ...]) -> str | None:
    """Inserta la rama rápida sin tocar la firma ni resolver len() en objetos de usuario."""
    try:
        o, c = ast.parse(original).body[0], ast.parse(candidata).body[0]
        if not isinstance(o, ast.FunctionDef) or not isinstance(c, ast.FunctionDef):
            return None
        if ast.dump(o.args) != ast.dump(c.args) or o.name != c.name or o.decorator_list or c.decorator_list:
            return None
        if len(ast.parse(original).body) != 1 or len(ast.parse(candidata).body) != 1:
            return None
        if not tipos or not set(tipos) <= {t.__name__ for t in TIPOS} or umbral <= 0:
            return None
        if parametro not in {a.arg for a in (*o.args.posonlyargs, *o.args.args)}:
            return None
        tablas = [symtable.symtable(s, "<despacho>", "exec").get_children()[0] for s in (original, candidata)]
        locales = [{s.get_name() for s in t.get_symbols() if s.is_local()} for t in tablas]
        globales = []
        for tabla in tablas:
            pendientes = [tabla]
            nombres = set()
            while pendientes:
                actual = pendientes.pop()
                nombres.update(s.get_name() for s in actual.get_symbols() if s.is_global())
                pendientes.extend(actual.get_children())
            globales.append(nombres)
        # Las asignaciones de ambas ramas comparten ámbito. No convertir un global de una rama en local.
        if locales[0] & globales[1] or locales[1] & globales[0] or (locales[0] | locales[1]) & {"len", "type", *tipos}:
            return None
        if any(isinstance(n, (ast.Global, ast.Nonlocal, ast.Yield, ast.YieldFrom)) for fn in (o, c) for n in ast.walk(fn)):
            return None
        doc = int(ast.get_docstring(o, clean=False) is not None)
        cuerpo = c.body[int(ast.get_docstring(c, clean=False) is not None):]
        clases = " or ".join(f"type({parametro}) is {t}" for t in tipos)
        guarda = ast.parse(f"({clases}) and len({parametro}) >= {umbral}", mode="eval").body
        o.body[doc:] = [ast.If(guarda, cuerpo, o.body[doc:])]
        texto = ast.unparse(ast.fix_missing_locations(o))
        compile(texto, "<despacho>", "exec")
        return texto
    except (SyntaxError, IndexError, ValueError):
        return None


def _perfil(fuente, nueva, nombre, ruta, paquete, casos, usar_sondeo):
    import builtins
    import inspect
    import zlib

    o = _resolver(_cargar_modulo(fuente, ruta, paquete, "original"), nombre)
    c = _resolver(_cargar_modulo(nueva, ruta, paquete, "candidato"), nombre)
    parametros = [p.name for p in inspect.signature(o).parameters.values()
                  if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
    entradas = [x.entrada for x in casos]
    if not entradas and usar_sondeo:
        entradas = [x.entrada for x in sondear(o, zlib.crc32(nombre.encode())).casos]
    validas = []
    for entrada in entradas:
        if not any(type(v) in TIPOS for v in entrada):
            continue
        resultado = _llamar(o, entrada)
        if resultado[0] == "ok" and _compara(o, c, entrada) is None:
            validas.append(entrada)
    mejor = None
    for i, p in enumerate(parametros):
        grupos = defaultdict(list)
        for entrada in validas:
            if i < len(entrada) and type(entrada[i]) in TIPOS:
                grupos[len(entrada[i])].append(entrada)
        if len(grupos) < 2:
            continue
        # Hasta ocho tamaños distintos, presentes en las entradas. Medir pares alternados y copiar para
        # que una función que muta su argumento no sesgue las rondas siguientes.
        tamanos = sorted(grupos)
        elegidos = sorted({tamanos[j * (len(tamanos) - 1) // 7] for j in range(8)})
        curvas = []
        for tamano in elegidos:
            grupo = grupos[tamano][:4]
            original_s = _medir(o, grupo, 1, True)
            repeticiones = max(1, min(200, int(0.005 / max(original_s, 1e-9))))
            pares = []
            for r in range(3):
                if r % 2:
                    tc = _medir(c, grupo, repeticiones, True)
                    to = _medir(o, grupo, repeticiones, True)
                else:
                    to = _medir(o, grupo, repeticiones, True)
                    tc = _medir(c, grupo, repeticiones, True)
                pares.append((to / repeticiones, tc / repeticiones))
            curvas.append((tamano, median(x[0] for x in pares), median(x[1] for x in pares)))
        for k in range(1, len(curvas)):
            pequenos, grandes = curvas[:k], curvas[k:]
            ahorro = sum(to - tc for _, to, tc in grandes)
            if (sum(tc for _, _, tc in pequenos) <= sum(to for _, to, _ in pequenos)
                    or ahorro < 0.10 * sum(to for _, to, _ in grandes)):
                continue
            tipos = tuple(sorted({type(e[i]).__name__ for e in validas if i < len(e) and type(e[i]) in TIPOS}))
            if any(o.__globals__.get(t, getattr(builtins, t)) is not getattr(builtins, t)
                   for t in ("len", "type", *tipos)):
                continue
            if mejor is None or ahorro > mejor[0]:
                mejor = (ahorro, p, grandes[0][0], tipos, curvas)
    return mejor


def _perfil_seguro(*args):
    from mundo_mental.efectos import impedir_efectos

    with impedir_efectos():
        return _perfil(*args)


def proponer(fuente, original, candidata, nombre, archivo, casos, *, biblioteca=False):
    """Devuelve una propuesta y su curva. La adopción sigue dependiendo del juez completo."""
    if biblioteca and not casos:
        return None
    nueva = fuente.replace(original, candidata, 1)
    ruta = str(archivo)
    estado, perfil = ejecutar_en_subproceso(_perfil_seguro if biblioteca else _perfil,
        (fuente, nueva, nombre, ruta, "" if biblioteca else paquete_de(ruta), casos, not biblioteca), 25.0)
    if estado != "ok" or perfil is None:
        return None
    _, parametro, umbral, tipos, curva = perfil
    texto = construir(original, candidata, parametro, umbral, tipos)
    return (texto, curva) if texto is not None else None


def _medir_reales(fuente, nueva, nombre, ruta, casos):
    """Contraste adicional en la distribución grabada, con el coste de la guarda incluido."""
    from mundo_mental.adopcion import decidir
    from mundo_mental.efectos import impedir_efectos

    with impedir_efectos():
        o = _resolver(_cargar_modulo(fuente, ruta, "", "original"), nombre)
        c = _resolver(_cargar_modulo(nueva, ruta, "", "candidato"), nombre)
        entradas = []
        for caso in casos:
            if _compara(o, c, caso.entrada) is not None:
                return False
            if _llamar(o, caso.entrada)[0] == "ok":
                entradas.append(caso.entrada)
        if not entradas:
            return False
        informe = InformeEvaluacion("equivalente")
        repeticiones = max(1, min(1000, int(0.02 / max(_medir(o, entradas, 1, True), 1e-9))))
        for r in range(7):
            orden = ((o, informe.tiempos_original), (c, informe.tiempos_candidato))
            for f, destino in (orden if r % 2 == 0 else orden[::-1]):
                destino.append(_medir(f, entradas, repeticiones, True))
        return decidir(informe).adoptar


def confirma_reales(fuente, original, candidata, nombre, archivo, casos):
    estado, resultado = ejecutar_en_subproceso(_medir_reales,
        (fuente, fuente.replace(original, candidata, 1), nombre, str(archivo), casos), 25.0)
    return estado == "ok" and resultado is True
