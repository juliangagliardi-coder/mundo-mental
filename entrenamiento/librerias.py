"""Prueba de generalidad: los mecanismos de Mundo Mental sobre código que nunca vio (la librería estándar de Python).

Para cada función de nivel superior de los módulos puros de la stdlib (sin red, archivos, procesos ni consola: la
lista de exclusión de `arqueologia.py`), se generan candidatas con las reglas (escritas y propias) y con los
mecanismos de código real (atajo por tamaño, regex → translate), y el juez decide con el módulo real como contexto.
Cada mejora adoptada es un hallazgo en código de expertos que nadie le enseñó.

    python entrenamiento/librerias.py [--maximo 400] [--salida ruta.jsonl] [--modulos typing,getopt]
Salida: datos/librerias.jsonl (una línea por candidata juzgada) y las mejoras al final.
"""
from __future__ import annotations

import argparse
import ast
import importlib
import json
import os
import sys
import sysconfig
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

from arqueologia import MODULOS_PROHIBIDOS, NOMBRES_PROHIBIDOS  # noqa: E402

SALIDA = AQUI / "datos" / "librerias.jsonl"


def adopcion_confirmada(medidas):
    """Valida también la evidencia guardada cuando se reanuda una exploración."""
    from mundo_mental.adopcion import CriterioAdopcion

    criterio = CriterioAdopcion()
    return (len(medidas) >= 3
            and all(m.get("estado") == "equivalente" and m.get("casos_atacados", 0) > 0 for m in medidas)
            and sum(bool(m.get("adoptar")) and m.get("bootstrap_inferior") is not None
                    and m["bootstrap_inferior"] >= criterio.mejora_minima for m in medidas[:3]) >= 2)


def proponer(archivo, modulo, nombre, codigo):
    from mundo_mental import reglas
    from entrenamiento import mecanismos_reales, minar_mecanismos

    import comportamiento as C

    candidatas = [(n, c) for n, c in reglas.candidatos(codigo) if n != "normalizar" and "respaldo" not in n]
    try:
        espacio = C._MODULOS[archivo] = vars(importlib.import_module(modulo))
        candidatas += [(f"atajo:{e}", c) for e, c in C.atajo_por_tamano(archivo, nombre, codigo)[:2]]
        regex = C.regex_a_translate(archivo, nombre, codigo)
        if regex:
            candidatas.append(("regex_a_translate", regex))
        with mecanismos_reales.contexto_modulo(archivo, espacio):
            candidatas += mecanismos_reales.candidatas(archivo, nombre, codigo)
        candidatas += minar_mecanismos.candidatas(archivo, nombre, codigo)
        distintas = {}
        for regla, candidata in candidatas:
            distintas.setdefault(C.usar_importados(archivo, candidata), regla)
        return [(regla, candidata) for candidata, regla in distintas.items()]
    except Exception:  # noqa: BLE001
        return candidatas


def _es_generadora(nodo: ast.FunctionDef) -> bool:
    """Distingue un generador directo de un auxiliar interno consumido por el def."""
    if not any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(nodo)):
        return False
    import inspect
    import types

    try:
        compilado = compile(ast.Module(body=[nodo], type_ignores=[]), "<stdlib>", "exec", dont_inherit=True)
    except SyntaxError:
        return True
    return any(isinstance(c, types.CodeType) and c.co_name == nodo.name and bool(c.co_flags & inspect.CO_GENERATOR)
               for c in compilado.co_consts)


def funciones(maximo: int, modulos: frozenset[str] | None = None):
    lib = Path(sysconfig.get_paths()["stdlib"])
    for archivo in sorted(lib.glob("*.py")):
        modulo = archivo.stem
        if modulos is not None and modulo not in modulos:
            continue
        if modulo.lstrip("_") in MODULOS_PROHIBIDOS or modulo in MODULOS_PROHIBIDOS or modulo.startswith("test"):
            continue
        try:
            texto = archivo.read_text(encoding="utf-8")
            arbol = ast.parse(texto)
        except Exception:  # noqa: BLE001
            continue
        for nodo in arbol.body:
            if not isinstance(nodo, ast.FunctionDef) or nodo.name.startswith("__"):
                continue
            nombres = {n.id for n in ast.walk(nodo) if isinstance(n, ast.Name)}
            if (nombres & NOMBRES_PROHIBIDOS or _es_generadora(nodo)
                    or any(isinstance(n, (ast.Global, ast.Nonlocal, ast.Import, ast.ImportFrom)) for n in ast.walk(nodo))):
                continue
            yield archivo, modulo, nodo.name, ast.get_source_segment(texto, nodo), texto
            maximo -= 1
            if maximo <= 0:
                return


def main(argv=None) -> int:
    from mundo_mental.adopcion import decidir
    from mundo_mental.efectos import EfectoExterno, impedir_efectos
    from mundo_mental.evaluador import EvaluadorAislado

    from entrenamiento.medicion import confirmar_con_despacho

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--maximo", type=int, default=10**6)
    parser.add_argument("--salida", type=Path, default=SALIDA, help="registro JSONL donde reanudar la medición")
    parser.add_argument("--modulos", default=None, help="solo estos módulos de la stdlib, separados por comas")
    args = parser.parse_args(argv)
    salida = args.salida.resolve()
    hechos = set()
    if salida.is_file():
        hechos = {(d["modulo"], d["funcion"]) for d in map(json.loads, salida.read_text(encoding="utf-8").splitlines())
                  if d.get("validada_por_mayoria") and (not d.get("adoptada") or adopcion_confirmada(d.get("medidas", [])))}
    jaula = salida.parent / "jaula"
    jaula.mkdir(parents=True, exist_ok=True)
    os.chdir(jaula)
    evaluador = EvaluadorAislado(tiempo_limite_s=60.0)
    # Entradas reales grabadas de los tests de CPython (`entradas_stdlib.py`): el contrato de verdad de cada función.
    import pickle
    from mundo_mental.evaluador import ENTRADA_REAL
    from mundo_mental.tipos import CasoPrueba
    ruta_reales = AQUI / "datos" / "entradas_stdlib.pkl"
    reales = pickle.loads(ruta_reales.read_bytes()) if ruta_reales.is_file() else {}
    mejoras = 0
    elegidos = frozenset(args.modulos.split(",")) if args.modulos else None
    for archivo, modulo, nombre, codigo, texto in funciones(args.maximo, elegidos):
        if (modulo, nombre) in hechos:
            continue
        efecto = None
        try:
            with impedir_efectos():
                candidatas = proponer(archivo, modulo, nombre, codigo)
        except EfectoExterno as error:
            efecto = str(error)
            candidatas = []
        resultado = {"modulo": modulo, "funcion": nombre, "candidatas": len(candidatas), "adoptada": None,
                     "validada_por_mayoria": True, "intentos": []}
        if efecto is not None:
            resultado["efecto_bloqueado"] = efecto
        for regla, cand in candidatas:
            medidas = {}
            try:
                casos = [CasoPrueba(entrada=pickle.loads(b), descripcion=ENTRADA_REAL)
                         for b in reales.get(f"{modulo}::{nombre}", [])]

                def evaluar(candidata):
                    informe = evaluador.evaluar(texto, texto.replace(codigo, candidata, 1), nombre, casos, ruta_modulo=archivo, paquete="",
                                                comprobar_no_hasheables=True, impedir_efectos=True)
                    if informe.estado == "efecto_externo":
                        resultado["efecto_bloqueado"] = informe.error
                    decision = decidir(informe)
                    medidas.setdefault(candidata, []).append({
                        "estado": informe.estado, "casos_atacados": informe.casos_atacados,
                        "mejora": informe.mejora, "victorias": decision.victorias, "rondas": decision.rondas,
                        "bootstrap_inferior": decision.ahorro_inferior, "adoptar": decision.adoptar,
                        "tiempos_original": informe.tiempos_original, "tiempos_candidato": informe.tiempos_candidato,
                        "tiempos_original_tipico": informe.tiempos_original_tipico,
                        "tiempos_candidato_tipico": informe.tiempos_candidato_tipico,
                    })
                    return informe

                mejora, cand, curva = confirmar_con_despacho(texto, codigo, cand, nombre, archivo, casos, evaluar,
                                                             biblioteca=True)
            except Exception as error:  # noqa: BLE001
                resultado["intentos"].append(dict(regla=regla, evaluaciones=medidas,
                                                   error=f"{type(error).__name__}: {error}"))
                continue
            resultado["intentos"].append(dict(regla=regla, evaluaciones=medidas, mejora=mejora))
            if mejora is not None and adopcion_confirmada(medidas[cand]):
                if curva is not None:
                    regla += " (despacho)"
                    resultado["curva_tamano"] = curva
                resultado.update(adoptada=regla, mejora=round(mejora, 3), candidato=cand, medidas=medidas[cand])
                mejoras += 1
                print(f"MEJORA {modulo}.{nombre} [{regla}] {mejora:+.0%}", flush=True)
                break
        with salida.open("a", encoding="utf-8") as f:
            f.write(json.dumps(resultado, ensure_ascii=False) + "\n")
    print(f"--> {mejoras} mejoras verificadas en la librería estándar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
