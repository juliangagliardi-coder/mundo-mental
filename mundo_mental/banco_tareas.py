"""Banco de tareas de programación con pruebas públicas y ocultas (incluye las 4 críticas)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass(frozen=True)
class TareaBanco:
    id: str
    nombre_funcion: str
    enunciado: str
    pruebas_visibles: List[Dict[str, Any]]
    pruebas_ocultas: List[Dict[str, Any]]


# Soluciones de referencia para modo sin LLM o fallback determinista
SOLUCIONES_CANONICAS: Dict[str, str] = {
    "fusionar_intervalos": '''def fusionar_intervalos(intervalos):
    if not intervalos:
        return []
    ordenados = sorted(intervalos, key=lambda x: x[0])
    res = [ordenados[0]]
    for act in ordenados[1:]:
        ult = res[-1]
        if act[0] <= ult[1]:
            res[-1] = [ult[0], max(ult[1], act[1])]
        else:
            res.append(act)
    return res''',

    "segundo_mayor": '''def segundo_mayor(numeros):
    unicos = sorted(list(set(numeros)), reverse=True)
    if len(unicos) < 2:
        return None
    return unicos[1]''',

    "comprimir_texto": '''def comprimir_texto(texto):
    if not texto:
        return ""
    res = []
    c_act = texto[0]
    cuenta = 1
    for c in texto[1:]:
        if c == c_act:
            cuenta += 1
        else:
            res.append(f"{c_act}{cuenta}")
            c_act = c
            cuenta = 1
    res.append(f"{c_act}{cuenta}")
    final = "".join(res)
    return final if len(final) < len(texto) else texto''',

    "camel_a_snake": '''def camel_a_snake(texto):
    if not texto:
        return ""
    s1 = re.sub('(.)([A-Z][a-z]+)', r'\\1_\\2', texto)
    return re.sub('([a-z0-9])([A-Z])', r'\\1_\\2', s1).lower()'''
}

TAREAS_BANCO: List[TareaBanco] = [
    TareaBanco(
        id="fusionar_intervalos",
        nombre_funcion="fusionar_intervalos",
        enunciado="Dado un array de intervalos donde intervalos[i] = [inicio, fin], fusiona todos los intervalos solapados.",
        pruebas_visibles=[
            {"entrada": [[[1, 3], [2, 6], [8, 10], [15, 18]]], "esperado": [[1, 6], [8, 10], [15, 18]]},
            {"entrada": [[[1, 4], [4, 5]]], "esperado": [[1, 5]]}
        ],
        pruebas_ocultas=[
            {"entrada": [[]], "esperado": []},
            {"entrada": [[[1, 4], [0, 4]]], "esperado": [[0, 4]]},
            {"entrada": [[[1, 4], [2, 3]]], "esperado": [[1, 4]]}
        ]
    ),
    TareaBanco(
        id="segundo_mayor",
        nombre_funcion="segundo_mayor",
        enunciado="Devuelve el segundo numero estrictamente mayor de una lista. Si no existe, devuelve None.",
        pruebas_visibles=[
            {"entrada": [[1, 2, 3, 4, 5]], "esperado": 4},
            {"entrada": [[10, 10, 9]], "esperado": 9}
        ],
        pruebas_ocultas=[
            {"entrada": [[5]], "esperado": None},
            {"entrada": [[7, 7, 7]], "esperado": None},
            {"entrada": [[-10, -5, -20]], "esperado": -10}
        ]
    ),
    TareaBanco(
        id="comprimir_texto",
        nombre_funcion="comprimir_texto",
        enunciado="Comprime repeticiones (aabcccccaaa -> a2b1c5a3). Si el comprimido no es mas corto, devuelve el original.",
        pruebas_visibles=[
            {"entrada": ["aabcccccaaa"], "esperado": "a2b1c5a3"},
            {"entrada": ["abcdef"], "esperado": "abcdef"}
        ],
        pruebas_ocultas=[
            {"entrada": [""], "esperado": ""},
            {"entrada": ["aaaaaaaaaa"], "esperado": "a10"}
        ]
    ),
    TareaBanco(
        id="camel_a_snake",
        nombre_funcion="camel_a_snake",
        enunciado="Convierte una cadena de CamelCase a snake_case.",
        pruebas_visibles=[
            {"entrada": ["CamelCase"], "esperado": "camel_case"},
            {"entrada": ["miVariableEspecial"], "esperado": "mi_variable_especial"}
        ],
        pruebas_ocultas=[
            {"entrada": ["Palabra"], "esperado": "palabra"},
            {"entrada": [""], "esperado": ""}
        ]
    )
]