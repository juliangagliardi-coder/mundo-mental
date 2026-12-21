"""Estabilidad de la medición (fila 4 de OBJETIVOS_V1.md): la misma función debe dar el mismo veredicto en cada corrida.

Para cada función de la lista se repite N veces el flujo de adopción real (el mismo que usa `autonomia.py`: las tres
primeras candidatas escritas y las tres primeras propias, por el juez y `decidir`; las de la biblioteca estándar,
`medicion.confirmar_con_despacho`) y se cuenta cuántas funciones cambian de veredicto entre corridas. No cambia ningún
criterio: solo cuenta. Cada evaluación queda en el JSONL (mejora, victorias, límite inferior bootstrap, rondas).

    python entrenamiento/estabilidad.py --funciones a,b,stdlib:shlex.quote [--corridas 5] --salida ruta.jsonl
    python entrenamiento/estabilidad.py --lista entrenamiento/datos_fijos/muestra_estabilidad.json
"""
from __future__ import annotations

import argparse
import ast
import json
import pickle
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

PROPIO = ("aprendida_", "general_")
LISTA = AQUI / "datos_fijos" / "muestra_estabilidad.json"


def _registrar(evaluaciones: list):
    """Envuelve `EvaluadorAislado.evaluar` para anotar los números de cada medición sin cambiar su resultado."""
    from mundo_mental.adopcion import decidir, limite_inferior_bootstrap
    from mundo_mental.evaluador import EvaluadorAislado

    original = EvaluadorAislado.evaluar

    def evaluar(self, *a, **k):
        informe = original(self, *a, **k)
        if informe.equivalente and informe.tiempos_original:
            evaluaciones.append({"mejora": round(informe.mejora, 4), "victorias": informe.victorias,
                                 "rondas": len(informe.tiempos_original),
                                 "inferior": limite_inferior_bootstrap(informe),
                                 "adopta": decidir(informe).adoptar})
        else:
            evaluaciones.append({"estado": informe.estado})
        return informe

    EvaluadorAislado.evaluar = evaluar


def candidatas_gimnasio(nombre: str):
    from condiciones import ejercicios
    from mundo_mental import reglas

    for archivo, n, codigo in ejercicios():
        if n == nombre:
            todos = reglas.candidatos(codigo)
            escritos = [(r, c) for r, c in todos if not any(p in r for p in PROPIO)][:3]
            propios = [(r, c) for r, c in todos if r.startswith(PROPIO)][:3]
            return archivo, codigo, escritos + propios
    raise SystemExit(f"{nombre}: no está en los gimnasios")


def veredicto_gimnasio(nombre: str) -> dict:
    from eurekas import _adoptable

    archivo, codigo, candidatas = candidatas_gimnasio(nombre)
    ganadora = None
    for regla, cand in candidatas:
        if _adoptable(archivo, nombre, codigo, cand):
            ganadora = regla
            break
    return {"adopta": ganadora is not None, "regla": ganadora}


def veredicto_biblioteca(modulo: str, nombre: str) -> dict:
    """Mismo flujo que `librerias.py` para una función de la estándar (con las entradas reales grabadas)."""
    import sysconfig

    from entrenamiento.medicion import confirmar_con_despacho
    from librerias import proponer
    from mundo_mental.efectos import impedir_efectos
    from mundo_mental.evaluador import ENTRADA_REAL, EvaluadorAislado
    from mundo_mental.tipos import CasoPrueba

    archivo = Path(sysconfig.get_paths()["stdlib"]) / f"{modulo}.py"
    texto = archivo.read_text(encoding="utf-8")
    arbol = ast.parse(texto)
    codigo = next(ast.get_source_segment(texto, n) for n in arbol.body
                  if isinstance(n, ast.FunctionDef) and n.name == nombre)
    with impedir_efectos():
        candidatas = proponer(archivo, modulo, nombre, codigo)
    ruta = AQUI / "datos" / "entradas_stdlib.pkl"
    reales = pickle.loads(ruta.read_bytes()) if ruta.is_file() else {}
    casos = [CasoPrueba(entrada=pickle.loads(b), descripcion=ENTRADA_REAL) for b in reales.get(f"{modulo}::{nombre}", [])]
    evaluador = EvaluadorAislado(tiempo_limite_s=60.0)
    for regla, cand in candidatas:
        def evaluar(candidata):
            return evaluador.evaluar(texto, texto.replace(codigo, candidata, 1), nombre, casos, ruta_modulo=archivo,
                                     paquete="", comprobar_no_hasheables=True, impedir_efectos=True)
        mejora, _, _ = confirmar_con_despacho(texto, codigo, cand, nombre, archivo, casos, evaluar, biblioteca=True)
        if mejora is not None:
            return {"adopta": True, "regla": regla}
    return {"adopta": False, "regla": None}


def medir_una(identificador: str) -> dict:
    evaluaciones: list = []
    _registrar(evaluaciones)
    inicio = time.perf_counter()
    if identificador.startswith("stdlib:"):
        modulo, nombre = identificador[7:].split(".", 1)
        r = veredicto_biblioteca(modulo, nombre)
    else:
        r = veredicto_gimnasio(identificador)
    r.update(evaluaciones=evaluaciones, segundos=round(time.perf_counter() - inicio, 1))
    return r


def resumen(registros: list) -> dict:
    """Funciones con veredicto cambiante entre corridas, a partir de las filas del JSONL."""
    por: dict = {}
    for r in registros:
        por.setdefault(r["funcion"], {})[r["corrida"]] = r["adopta"]
    cambiantes = sorted(f for f, v in por.items() if len(set(v.values())) > 1)
    return {"funciones": len(por), "corridas": max((len(v) for v in por.values()), default=0), "cambiantes": cambiantes,
            "adoptan_siempre": sorted(f for f, v in por.items() if all(v.values())),
            "rechazan_siempre": sorted(f for f, v in por.items() if not any(v.values()))}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--funciones", default="")
    parser.add_argument("--lista", type=Path, default=None)
    parser.add_argument("--corridas", type=int, default=5)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args(argv)
    nombres = [n for n in args.funciones.split(",") if n]
    if args.lista:
        nombres += json.loads(args.lista.read_text(encoding="utf-8"))["funciones"]
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    hechos = set()
    if args.salida.is_file():
        hechos = {(r["funcion"], r["corrida"]) for r in map(json.loads, args.salida.read_text(encoding="utf-8").splitlines())}
    for corrida in range(1, args.corridas + 1):
        for nombre in nombres:
            if (nombre, corrida) in hechos:
                continue
            fila = {"funcion": nombre, "corrida": corrida, **medir_una(nombre)}
            with args.salida.open("a", encoding="utf-8") as f:
                f.write(json.dumps(fila, ensure_ascii=False) + "\n")
            print(f"corrida {corrida} {nombre}: {'ADOPTA' if fila['adopta'] else 'rechaza'} ({fila['regla']})", flush=True)
    registros = list(map(json.loads, args.salida.read_text(encoding="utf-8").splitlines()))
    r = resumen([x for x in registros if x["funcion"] in nombres])
    print(f"--> {r['funciones']} funciones, {r['corridas']} corridas; veredicto cambiante: {len(r['cambiantes'])} {r['cambiantes']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
