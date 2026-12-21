"""Complemento de pytest que graba con qué argumentos llaman los tests de un proyecto a ciertas funciones.

Lo usa `entradas_reales.py`: el juez probaba las funciones de otros proyectos con entradas inventadas y muchas no
se podían probar (objetos propios como los dominios de sympy) o pasaban con entradas que nunca recibirían de verdad
(un falso positivo de la librería estándar). Los tests del propio proyecto conocen el contrato real.

Entorno: MM_OBJETIVOS = JSON [[sufijo_de_archivo, nombre], ...]; MM_SALIDA = archivo pickle de salida
{"sufijo::nombre": [bytes de pickle de la tupla de argumentos, ...]}. Solo argumentos posicionales y llamadas cuyos
argumentos se pueden copiar y serializar (≤ 20 KB). Como mucho 40 entradas distintas por función.
"""
from __future__ import annotations

import copy
import json
import os
import pickle
import sys

_OBJETIVOS: dict = {}   # nombre -> [sufijo normalizado, ...]
_GRABADAS: dict = {}    # clave -> {bytes}
_MAXIMO = 40
_TOPE_BYTES = 20_000


def _normalizar(ruta: str) -> str:
    return ruta.replace("\\", "/")


def _perfil(marco, evento, _arg):
    if evento != "call":
        return
    codigo = marco.f_code
    sufijos = _OBJETIVOS.get(codigo.co_name)
    if not sufijos:
        return
    archivo = _normalizar(codigo.co_filename)
    sufijo = next((s for s in sufijos if archivo.endswith(s)), None)
    if sufijo is None:
        return
    clave = f"{sufijo}::{codigo.co_name}"
    grabadas = _GRABADAS.setdefault(clave, set())
    if len(grabadas) >= _MAXIMO:
        return
    try:
        nombres = codigo.co_varnames[:codigo.co_argcount]
        args = tuple(copy.deepcopy(marco.f_locals[n]) for n in nombres)
        datos = pickle.dumps(args)
    except Exception:  # noqa: BLE001 - argumentos que no se pueden copiar o serializar: no se graban
        return
    if len(datos) <= _TOPE_BYTES:
        grabadas.add(datos)


def pytest_configure(config):
    for sufijo, nombre in json.loads(os.environ.get("MM_OBJETIVOS", "[]")):
        _OBJETIVOS.setdefault(nombre, []).append(_normalizar(sufijo))
    sys.setprofile(_perfil)


def pytest_unconfigure(config):
    sys.setprofile(None)
    salida = os.environ.get("MM_SALIDA")
    if salida:
        with open(salida, "wb") as f:
            pickle.dump({k: sorted(v) for k, v in _GRABADAS.items()}, f)
