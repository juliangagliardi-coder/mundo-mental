"""Prueba, uno a uno, que los mutantes que el juez dejó vivos son de verdad equivalentes (o encuentra el hueco).

Para cada mutante `equivalente` de un registro de `precision.py`, compara original y mutante con
  1. fuerza bruta: N entradas aleatorias tipadas por la anotación de la función (listas y textos de alfabeto
     pequeño, para que haya repetidos y empates, además de valores grandes) y
  2. el atacante del juez (`mundo_mental/atacante.py`) con un presupuesto amplio, partiendo de la batería del sondeo.
Con el mismo comparador estricto del juez (`_compara`: valor, tipo exacto, orden de claves, argumentos mutados).
Un contraejemplo es un hueco del juez: se imprime y el código de salida es 1.

    python entrenamiento/equivalentes_vivos.py [--registro datos/precision_dic21.jsonl] [--entradas 20000]
Salida: una línea JSON por mutante (equivalente / divergente) en --salida, y el resumen por pantalla.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import typing
import zlib
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

PALABRAS = ["", "a", "b", "ab", "ba", "aba", "abc", "aa", "bb", "Ab", "aB", "abba", "xyz", "a b", "ñu", "racecar"]
SEPARADORES = ["", ",", "-", " ", "ab", "a"]
CORTES = ["", "a", "b", "#", ",", "0", "ab", "9"]
ALFABETOS = ["a", "ab", "abc", "aAbB", "ab ,-#", "0123456789", "ab01", "abcdefgh"]


def _entero(rng: random.Random, modo: int) -> int:
    if modo == 0:
        return rng.randint(-3, 3)
    if modo == 1:
        return rng.randint(-20, 20)
    if modo == 2:
        return rng.choice((0, 1, -1, 2, 10, 100, -100, 2**31, -2**31, 2**63))
    return rng.randint(-10**6, 10**6)


def _texto(rng: random.Random, nombre: str, modo: int) -> str:
    alfabeto = "0123456789" if "digitos" in nombre and rng.random() < 0.8 else rng.choice(ALFABETOS)
    largo = rng.choice((0, 1, 2, 3, 4, 5, 6, 8, 12, 20, 40)) if modo < 3 else rng.randint(0, 80)
    return "".join(rng.choices(alfabeto, k=largo))


def generar_argumento(anotacion, nombre_param: str, nombre_fn: str, rng: random.Random, modo: int, largo: int):
    origen = typing.get_origin(anotacion) or anotacion
    args = typing.get_args(anotacion)
    if origen is int:
        if nombre_param in ("k", "ventana", "hacia"):
            return rng.choice((-2, -1, 0, 1, 2, 3, 4, 5, 7, largo - 1, largo, largo + 1, rng.randint(-5, 15), 100))
        return _entero(rng, modo)
    if origen is str:
        if nombre_param == "separador":
            return rng.choice(SEPARADORES)
        if nombre_param == "corte":
            return rng.choice(CORTES)
        if nombre_param == "prefijo":
            return rng.choice(("", "a", "b", "ab", "ba", "A", "x"))
        return _texto(rng, nombre_fn, modo)
    if origen is list and args:
        elemento = args[0]
        if elemento is int:
            pool = rng.randint(1, 4)
            return [_entero(rng, modo) if modo > 1 else rng.randint(-pool, pool) for _ in range(largo)]
        if elemento is str:
            if modo == 0:
                return [rng.choice(PALABRAS[:6]) for _ in range(largo)]
            if modo == 1:
                return [rng.choice(PALABRAS) for _ in range(largo)]
            return [_texto(rng, nombre_fn, 0) for _ in range(largo)]
    raise ValueError(f"anotación no soportada: {anotacion}")


def entrada_aleatoria(fn, rng: random.Random):
    pistas = typing.get_type_hints(fn)
    import inspect
    parametros = [p for p in inspect.signature(fn).parameters.values()]
    modo = rng.choice((0, 0, 1, 1, 2, 3))
    largo = rng.choice((0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 13, 20)) if modo < 3 else rng.randint(0, 60)
    return tuple(generar_argumento(pistas[p.name], p.name, fn.__name__, rng, modo, largo) for p in parametros)


def _prueba(fuente_original: str, fuente_mutante: str, nombre: str, ruta: str, entradas: int, semilla: int,
            presupuesto_atacante_s: float):
    """Corre en un subproceso (prioridad baja)."""
    try:
        import psutil
        psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    except Exception:  # noqa: BLE001
        pass
    from mundo_mental.atacante import atacar
    from mundo_mental.evaluador import _cargar_modulo, _compara, _llamar, _resolver, paquete_de
    from mundo_mental.sondeo import sondear
    from mundo_mental.tipos import CasoPrueba

    paquete = paquete_de(ruta)
    fn_o = _resolver(_cargar_modulo(fuente_original, ruta, paquete, "original"), nombre)
    fn_c = _resolver(_cargar_modulo(fuente_mutante, ruta, paquete, "candidato"), nombre)
    rng = random.Random(f"{semilla}:{nombre}")
    validas = 0
    for _ in range(entradas):
        entrada = entrada_aleatoria(fn_o, rng)
        diferencia = _compara(fn_o, fn_c, entrada)
        if diferencia is not None:
            return {"veredicto": "divergente", "fase": "fuerza_bruta", "entrada": repr(entrada),
                    "esperado": diferencia[0], "obtenido": diferencia[1], "entradas": validas}
        if _llamar(fn_o, entrada)[0] == "ok":
            validas += 1
    # Atacante del juez con presupuesto amplio, sobre la batería del sondeo y las entradas aleatorias.
    sondeo = sondear(fn_o, zlib.crc32(nombre.encode("utf-8")))
    casos = list(sondeo.casos) + [CasoPrueba(entrada=entrada_aleatoria(fn_o, rng), descripcion="sondeo")
                                  for _ in range(300)]
    contraejemplo, ataques = atacar(fn_o, fn_c, casos, sondeo, semilla, _compara, _llamar,
                                    intentos=50_000, presupuesto_s=presupuesto_atacante_s)
    if contraejemplo is not None:
        diferencia = _compara(fn_o, fn_c, contraejemplo)
        return {"veredicto": "divergente", "fase": "atacante", "entrada": repr(contraejemplo),
                "esperado": diferencia[0] if diferencia else None, "obtenido": diferencia[1] if diferencia else None,
                "entradas": validas}
    return {"veredicto": "equivalente", "entradas": entradas, "validas_para_el_original": validas, "ataques": ataques}


def main(argv=None) -> int:
    from entrenamiento.precision import funciones
    from mundo_mental.evaluador import ejecutar_en_subproceso

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--registro", type=Path, default=AQUI / "datos" / "precision_dic21.jsonl")
    parser.add_argument("--estados", default="equivalente", help="estados del registro a comprobar, separados por comas")
    parser.add_argument("--entradas", type=int, default=20_000)
    parser.add_argument("--semilla", type=int, default=2026, help="la de precision.py que generó el registro")
    parser.add_argument("--funciones", type=int, default=60)
    parser.add_argument("--atacante-s", type=float, default=30.0)
    parser.add_argument("--salida", type=Path, default=AQUI / "datos" / "equivalentes_vivos.jsonl")
    args = parser.parse_args(argv)

    originales = {nombre: (archivo, codigo) for archivo, nombre, codigo in funciones(args.semilla, args.funciones)}
    filas = [json.loads(l) for l in args.registro.read_text(encoding="utf-8").splitlines()]
    estados = set(args.estados.split(","))
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    huecos = total = 0
    with args.salida.open("w", encoding="utf-8") as salida:
        for numero, fila in enumerate(filas):
            if fila["estado"] not in estados:
                continue
            archivo, codigo = originales[fila["funcion"]]
            fuente = archivo.read_text(encoding="utf-8")
            modificada = fuente.replace(codigo, fila["mutante"], 1)
            estado, valor = ejecutar_en_subproceso(
                _prueba, (fuente, modificada, fila["funcion"], str(archivo), args.entradas, args.semilla,
                          args.atacante_s), 40 * 60.0)
            resultado = valor if estado == "ok" else {"veredicto": f"infraestructura:{estado}", "detalle": str(valor)[:300]}
            total += 1
            huecos += resultado["veredicto"] != "equivalente"
            registro = {"linea": numero, "funcion": fila["funcion"], "operador": fila["operador"], **resultado}
            salida.write(json.dumps(registro, ensure_ascii=False) + "\n")
            salida.flush()
            print(f"{numero:3d} {fila['funcion']:55s} {fila['operador']:11s} {resultado['veredicto']}", flush=True)
    print(f"--> {total - huecos}/{total} probados equivalentes; {huecos} con contraejemplo o sin veredicto")
    return 1 if huecos else 0


if __name__ == "__main__":
    sys.exit(main())
