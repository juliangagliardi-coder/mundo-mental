"""Reglas que Mundo Mental aprendió solo. Generado por `entrenamiento/nacer.py`: no editar a mano.

Cada función nació de una molécula (un cambio antes → después visto en una de sus propias ideas) que, ofrecida a
otra función, la aceleró de verdad. Solo proponen: el evaluador decide, como con cualquier candidato.
"""
from mundo_mental.moleculas import Molecula

_M_aprendida_89b9c9 = Molecula(antes='for v0 in v1:\n    if v0 not in v2:\n        v2.append(v0)', despues='v3 = set()\nfor v0 in v1:\n    if v0 not in v3:\n        v2.append(v0)\n        v3.add(v0)')


def aprendida_89b9c9(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `deduplicar`; aceleró `unir_unicas` 1.59×.'
    return _M_aprendida_89b9c9.aplicar(fn)

_M_aprendida_84e569 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v2 = 0\nfor v0 in range(len(v1)):\n    v2 += v1[v0]\n    v4.append(v2)')


def aprendida_84e569(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `acumulados`; aceleró `prefijos_acumulados_enteros` 5.18×.'
    return _M_aprendida_84e569.aplicar(fn)

_M_aprendida_65753b = Molecula(antes='v0 = []\nfor v1 in v2:\n    for v3 in v4:\n        if v1 == v3 and v1 not in v0:\n            v0.append(v1)', despues='v5 = set(v4)\nv0 = []\nfor v1 in v2:\n    if v1 in v5 and v1 not in v0:\n        v0.append(v1)')


def aprendida_65753b(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `interseccion`; aceleró `comunes_ordenados` 2.98×.'
    return _M_aprendida_65753b.aplicar(fn)

_M_aprendida_961857 = Molecula(antes='v0 = []\nfor v1 in v2:\n    for v3 in v4:\n        if v1 == v3 and v1 not in v0:\n            v0.append(v1)', despues='v5 = set(v4)\nv0 = []\nfor v1 in v2:\n    if v1 in v5:\n        if v1 not in v0:\n            v0.append(v1)')


def aprendida_961857(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `interseccion`; aceleró `comunes_ordenados` 2.92×.'
    return _M_aprendida_961857.aplicar(fn)

_M_aprendida_265f52 = Molecula(antes='for v0 in v1:\n    if v0 not in v2:\n        v2[v0] = v1.count(v0)', despues='for v0 in v1:\n    if v0 not in v2:\n        v2[v0] = 0\n    v2[v0] += 1')


def aprendida_265f52(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `contar_palabras`; aceleró `frecuencias` 2.23×.'
    return _M_aprendida_265f52.aplicar(fn)

_M_aprendida_020a52 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v2 = 0\nfor v5 in v1:\n    v2 += v5\n    v4.append(v2)')


def aprendida_020a52(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `acumulados`; aceleró `prefijos_acumulados_enteros` 5.29×.'
    return _M_aprendida_020a52.aplicar(fn)

_M_aprendida_bbe944 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v2 = 0\nv5 = set()\nfor v6 in v1:\n    v2 += v6\n    v5.add(v2)\n    v4.append(v2)')


def aprendida_bbe944(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `acumulados`; aceleró `prefijos_acumulados_enteros` 4.22×.'
    return _M_aprendida_bbe944.aplicar(fn)

_M_aprendida_b74b3a = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(len(v1) - 1 - v0):\n        if v1[v2] > v1[v2 + 1]:\n            v1[v2], v1[v2 + 1] = (v1[v2 + 1], v1[v2])', despues='v1.sort()')


def aprendida_b74b3a(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `fusionar_ordenadas`; aceleró `segundo_mayor` 3.52×.'
    return _M_aprendida_b74b3a.aplicar(fn)

_M_aprendida_d20740 = Molecula(antes='for v0 in v1:\n    if v0 not in v2:\n        v2.append(v0)', despues='v3 = set()\nfor v0 in v1:\n    if v0 not in v3:\n        v4 = v0\n        v2.append(v4)\n        v3.add(v4)')


def aprendida_d20740(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `mas_frecuentes`; aceleró `deduplicar` 1.55×.'
    return _M_aprendida_d20740.aplicar(fn)

_M_aprendida_5b2a1f = Molecula(antes='for v0 in range(len(v1)):\n    v2 = v0\n    for v3 in range(v0 + 1, len(v1)):\n        if v1[v3] < v1[v2]:\n            v2 = v3\n    v1[v0], v1[v2] = (v1[v2], v1[v0])', despues='v1.sort()')


def aprendida_5b2a1f(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `mediana`; aceleró `union_ordenada` 2.51×.'
    return _M_aprendida_5b2a1f.aplicar(fn)

_M_aprendida_275f4d = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v3 and v1 not in v0:\n        v0.append(v1)\nfor v1 in v3:\n    if v1 not in v2 and v1 not in v0:\n        v0.append(v1)', despues='v4 = set(v3)\nv5 = set(v2)\nv0 = []\nv6 = set()\nfor v1 in v2:\n    if v1 not in v4 and v1 not in v6:\n        v7 = v1\n        v0.append(v7)\n        v6.add(v7)\nfor v1 in v3:\n    if v1 not in v5 and v1 not in v6:\n        v7 = v1\n        v0.append(v7)\n        v6.add(v7)')


def aprendida_275f4d(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `diferencia_simetrica`; aceleró `diferencia_simetrica_ordenada` 2.14×.'
    return _M_aprendida_275f4d.aplicar(fn)

_M_aprendida_fab15a = Molecula(antes='for v0 in v1 + v2:\n    if v0 not in v3:\n        v3.append(v0)', despues='v4 = set()\nfor v0 in v1 + v2:\n    if v0 not in v4:\n        v5 = v0\n        v3.append(v5)\n        v4.add(v5)')


def aprendida_fab15a(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `union_ordenada`; aceleró `unir_ordenada_sin_repetir` 1.54×.'
    return _M_aprendida_fab15a.aplicar(fn)

_M_aprendida_0f0b60 = Molecula(antes='for v0 in v1:\n    v2[v0] = next((v3 for v4, v3 in v2.items() if v4 == v0), 0) + 1', despues='for v0 in v1:\n    if v0 in v2:\n        v2[v0] += 1\n    else:\n        v2[v0] = 1')


def aprendida_0f0b60(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `frecuencias_get_a_busqueda`; aceleró `primeros_unicos_get_a_busqueda` 4.06×.'
    return _M_aprendida_0f0b60.aplicar(fn)

_M_aprendida_9fd419 = Molecula(antes='for v0 in v1:\n    v2[v0] = next((v3 for v4, v3 in v2.items() if v4 == v0), 0) + 1', despues='for v0 in v1:\n    v2[v0] = v2.get(v0, 0) + 1')


def aprendida_9fd419(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `primeros_unicos_get_a_busqueda`; aceleró `frecuencias_get_a_busqueda` 4.66×.'
    return _M_aprendida_9fd419.aplicar(fn)

_M_aprendida_fc2399 = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = []\nfor v5 in range(len(v0)):\n    if v0[v5] not in v4:\n        v4.append(v0[v5])", despues='v0 = v3.split()\nv4 = []\nv6 = set()\nfor v7 in v0:\n    if v7 not in v6:\n        v8 = v7\n        v4.append(v8)\n        v6.add(v8)')


def aprendida_fc2399(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `palabras_unicas_h`; aceleró `frecuencia_palabras` 5.16×.'
    return _M_aprendida_fc2399.aplicar(fn)

_M_aprendida_9d7cd7 = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0, len(v1)):\n        v3 = 0\n        for v4 in range(v0, v2 + 1):\n            v3 = v3 + v1[v4]\n        if v3 > v5:\n            v5 = v3', despues='v6 = 0\nfor v0 in range(len(v1)):\n    v6 = max(v1[v0], v6 + v1[v0])\n    v5 = max(v5, v6)')


def aprendida_9d7cd7(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `sublista_maxima`; aceleró `mayor_sublistado` 103.83×.'
    return _M_aprendida_9d7cd7.aplicar(fn)

_M_aprendida_fb0eca = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1, len(v2)):\n        v4 = 0\n        for v5 in range(v1, v3 + 1):\n            v4 = v4 + v2[v5]\n        if v4 > v0:\n            v0 = v4\nreturn v0', despues='v6 = set()\nv7 = 0\nfor v8 in v2:\n    v7 += v8\n    if v7 > 0 and v7 not in v6:\n        v6.add(v7)\n    elif v7 < 0:\n        v7 = 0\nreturn max(v6) if v6 else 0')


def aprendida_fb0eca(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `mayor_sublistado`; aceleró `sublista_maxima` 122.13×.'
    return _M_aprendida_fb0eca.aplicar(fn)

_M_aprendida_8c0918 = Molecula(antes='for v0 in range(len(v1)):\n    if v1[v0] not in v2:\n        v2.append(v1[v0])', despues='v3 = set()\nfor v4 in v1:\n    if v4 not in v3:\n        v5 = v4\n        v2.append(v5)\n        v3.add(v5)')


def aprendida_8c0918(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `contar_distintos`; aceleró `contar_distintos_en_union` 1.55×.'
    return _M_aprendida_8c0918.aplicar(fn)

_M_aprendida_62423d = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + v3\n    v0 = v0 + v2[v1]", despues="v4 = []\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v4.append(v3)\n    v4.append(v2[v1])\nv0 = ''.join(v4)")


def aprendida_62423d(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `unir_con_separador`; aceleró `unir_al_reves` 1.8×.'
    return _M_aprendida_62423d.aplicar(fn)

_M_aprendida_0977fb = Molecula(antes="v0 = ''\nfor v1 in range(len(v2) - 1, -1, -1):\n    v0 = v0 + v2[v1]\nv1 = 0\nwhile v1 < len(v0):\n    if v0[v1] == '0':\n        v1 = v1 + 1\n    else:\n        break\nv3 = v0[v1:]\nif v3 == '':\n    return 0\nreturn int(v3)", despues="v0 = v2[::-1]\nreturn int(v0.lstrip('0') or '0')")


def aprendida_0977fb(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `numero_de_digitos_invertidos`; aceleró `invertir_digitos` 1.62×.'
    return _M_aprendida_0977fb.aplicar(fn)

_M_aprendida_446d59 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1[v0])):\n        v2 = v2 + 1\n    v4 = v4 + v2', despues='for v5 in v1:\n    v2 = len(v5)\n    v4 = v4 + v2')


def aprendida_446d59(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `longitud_media_exacta`; aceleró `longitud_de_toda_la_frase` 2.25×.'
    return _M_aprendida_446d59.aplicar(fn)

_M_aprendida_deba9e = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)', despues='v0 = list(dict.fromkeys(v2))')


def aprendida_deba9e(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `conteo_distintos`; aceleró `deduplicar` 1.59×.'
    return _M_aprendida_deba9e.aplicar(fn)

_M_aprendida_c726c8 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nfor v1 in v3:\n    if v1 not in v0:\n        v0.append(v1)', despues='v0 = list(dict.fromkeys(v2))\nv4 = set(list(dict.fromkeys(v2)))\nfor v1 in v3:\n    if v1 not in v4:\n        v5 = v1\n        v0.append(v5)\n        v4.add(v5)')


def aprendida_c726c8(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `unir_conservando_orden`; aceleró `union_ordenada_por_longitud` 1.77×.'
    return _M_aprendida_c726c8.aplicar(fn)

_M_aprendida_9359aa = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 in v3 and v1 not in v0:\n        v0.append(v1)', despues='v4 = set(v3)\nv0 = []\nv5 = set()\nfor v1 in v2:\n    if v1 in v4 and v1 not in v5:\n        v6 = v1\n        v0.append(v6)\n        v5.add(v6)')


def aprendida_9359aa(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `interseccion_preservando_orden`; aceleró `cantidad_comunes_menores_que` 1.5×.'
    return _M_aprendida_9359aa.aplicar(fn)

_M_aprendida_28a968 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1[:v0 + 1])):\n        v2 += v1[:v0 + 1][v3]\n    v4.append(v2)', despues='v5 = 0\nfor v0 in range(len(v1)):\n    v5 = v5 + v1[v0]\n    v2 = v5\n    v4.append(v2)')


def aprendida_28a968(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `prefix_sum`; aceleró `prefix_sum_sorted` 22.21×.'
    return _M_aprendida_28a968.aplicar(fn)

_M_aprendida_358de2 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1)):\n        if v3 < v0 + 1:\n            v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nfor v0 in range(len(v1)):\n    v5 = v5 + v1[v0]\n    v2 = v5\n    v4.append(v2)')


def aprendida_358de2(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `prefix_sum_empty`; aceleró `prefix_sum_prefix` 2.0×.'
    return _M_aprendida_358de2.aplicar(fn)

_M_aprendida_68c40a = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1[:v0 + 1])):\n        v2 += v1[:v0 + 1][v3]\n    v4.append(v2)', despues='v5 = 0\nv6 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v6, v0 + 1):\n        v5 = v5 + v1[v3]\n    v6 = v0 + 1\n    v2 = v5\n    v4.append(v2)')


def aprendida_68c40a(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `prefix_sum_reverse`; aceleró `prefix_sum` 18.33×.'
    return _M_aprendida_68c40a.aplicar(fn)

_M_aprendida_897ac5 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1)):\n        if v3 < v0 + 1:\n            v2 += v1[v3]\n    v4.append(v2)\nv5 = []\nfor v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0, len(v1)):\n        v2 += v1[v3]\n    v5.append(v2)', despues='v6 = 0\nv7 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v7, v0 + 1):\n        v6 = v6 + v1[v3]\n    v7 = v0 + 1\n    v2 = v6\n    v4.append(v2)\nv5 = []\nv8 = 0\nv9 = 0\nv10 = sum(v1)\nfor v0 in range(len(v1)):\n    for v11 in range(v9, v0):\n        v8 = v8 + v1[v11]\n    v9 = v0\n    v2 = v10 - v8\n    v5.append(v2)')


def aprendida_897ac5(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `range_sum_prefix_suffix`; aceleró `prefix_sum_prefix_suffix` 6.03×.'
    return _M_aprendida_897ac5.aplicar(fn)

_M_aprendida_20ac6d = Molecula(antes='v0 = len(v1)\nfor v2 in range(v0):\n    for v3 in range(v2 + 1, v0):\n        if v1[v3] < v1[v2]:\n            v1[v2], v1[v3] = (v1[v3], v1[v2])\nv4 = []\nfor v2 in range(v0):\n    if v2 >= v5:\n        break\n    v4.append(v1[v2])\nreturn v4', despues='v1.sort()\nreturn v1[:v5]')


def aprendida_20ac6d(fn) -> bool:
    'Nació el 2026-12-15 de una idea rechazada en `k_mas_peq_por_fila`; aceleró `k_mas_peq_uenos` 2.38×.'
    return _M_aprendida_20ac6d.aplicar(fn)

_M_aprendida_f62364 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v3 and v1 not in v0:\n        v0.append(v1)', despues='v4 = set(v3)\nv0 = []\nv5 = set()\nfor v1 in v2:\n    if v1 not in v4 and v1 not in v5:\n        v6 = v1\n        v0.append(v6)\n        v5.add(v6)')


def aprendida_f62364(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `diferencia_izquierda`; aceleró `diferencia_simetrica` 1.64×.'
    return _M_aprendida_f62364.aplicar(fn)

_M_aprendida_853899 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v3 and v1 not in v0:\n        v0.append(v1)\nfor v1 in v3:\n    if v1 not in v2 and v1 not in v0:\n        v0.append(v1)', despues='v4 = set(v3)\nv5 = set(v2)\nv0 = []\nfor v1 in v2:\n    if v1 not in v4 and v1 not in v0:\n        v0.append(v1)\nfor v1 in v3:\n    if v1 not in v5 and v1 not in v0:\n        v0.append(v1)')


def aprendida_853899(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `diferencia_simetrica_ordenada`; aceleró `diferencia_simetrica` 1.63×.'
    return _M_aprendida_853899.aplicar(fn)

_M_aprendida_7ee311 = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if v3:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)', despues='v8 = set(v5)\nv0 = []\nv9 = set()\nfor v1 in v2:\n    if v1 in v8:\n        if v1 not in v9:\n            v10 = v1\n            v0.append(v10)\n            v9.add(v10)')


def aprendida_7ee311(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `media_de_valores_comunes`; aceleró `valor_comun_mas_frecuente` 2.54×.'
    return _M_aprendida_7ee311.aplicar(fn)

_M_aprendida_6cb19a = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if v3:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)\nv8 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if not v3:\n        v6 = False\n        for v9 in v8:\n            if v9 == v1:\n                v6 = True\n                break\n        if not v6:\n            v8.append(v1)', despues='v10 = set(v5)\nv0 = []\nv11 = set()\nfor v1 in v2:\n    v3 = v1 in v10\n    if v3:\n        v6 = v1 in v11\n        if not v6:\n            v12 = v1\n            v0.append(v12)\n            v11.add(v12)\nv8 = []\nv13 = set()\nfor v1 in v2:\n    v3 = v1 in v10\n    if not v3:\n        v6 = v1 in v13\n        if not v6:\n            v14 = v1\n            v8.append(v14)\n            v13.add(v14)')


def aprendida_6cb19a(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `hay_mas_comunes_que_solo_en_primera`; aceleró `reparto_de_comunes_por_valor` 2.07×.'
    return _M_aprendida_6cb19a.aplicar(fn)

_M_aprendida_40bb14 = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if v3:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)\nfor v8 in range(len(v0)):\n    for v9 in range(len(v0) - 1):\n        if v0[v9] > v0[v9 + 1]:\n            v10 = v0[v9]\n            v0[v9] = v0[v9 + 1]\n            v0[v9 + 1] = v10', despues='v11 = set(v5)\nv0 = []\nfor v1 in v2:\n    if v1 in v11:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)\nv0.sort()')


def aprendida_40bb14(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `comunes_estables_tras_ordenar_ambas`; aceleró `primera_mitad_de_la_interseccion` 2.1×.'
    return _M_aprendida_40bb14.aplicar(fn)

_M_aprendida_aa32bc = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nfor v0 in range(len(v1)):\n    v5 = v5 + v1[v0]\n    v2 = v5\n    v4.append(v2)')


def aprendida_aa32bc(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `prefijos_acumulados_enteros`; aceleró `acumulados` 3.5×.'
    return _M_aprendida_aa32bc.aplicar(fn)

_M_aprendida_a48a7f = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nv6 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v6, v0 + 1):\n        v5 = v5 + v1[v3]\n    v6 = v0 + 1\n    v2 = v5\n    v4.append(v2)')


def aprendida_a48a7f(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `suma_de_rango_con_negativos_y_positivos`; aceleró `acumulados` 3.64×.'
    return _M_aprendida_a48a7f.aplicar(fn)

_M_aprendida_989911 = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(len(v1) - 1 - v0):\n        if v3(v4)[v1[v2]] < v3(v4)[v1[v2 + 1]]:\n            v1[v2], v1[v2 + 1] = (v1[v2 + 1], v1[v2])', despues='v5 = {v6: v4.count(v6) for v6 in v1}\nfor v0 in range(len(v1)):\n    for v2 in range(len(v1) - 1 - v0):\n        if v5[v1[v2]] < v5[v1[v2 + 1]]:\n            v1[v2], v1[v2 + 1] = (v1[v2 + 1], v1[v2])')


def aprendida_989911(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `ordenar_por_frecuencia_meter_invariante`; aceleró `ordenar_por_frecuencia_set_a_lista_meter_invariante` 92.4×.'
    return _M_aprendida_989911.aplicar(fn)

_M_aprendida_9e3ee4 = Molecula(antes="v0 = []\nfor v1 in range(len(v2)):\n    v3 = list(v2[v1])\n    v4 = True\n    while v4:\n        v4 = False\n        for v5 in range(len(v3) - 1):\n            if v3[v5] > v3[v5 + 1]:\n                v6 = v3[v5]\n                v3[v5] = v3[v5 + 1]\n                v3[v5 + 1] = v6\n                v4 = True\n    v7 = ''\n    for v8 in range(len(v3)):\n        v7 = v7 + v3[v8]\n    v9 = False\n    for v10 in range(len(v0)):\n        v11 = v0[v10][0]\n        v12 = list(v11)\n        v4 = True\n        while v4:\n            v4 = False\n            for v5 in range(len(v12) - 1):\n                if v12[v5] > v12[v5 + 1]:\n                    v6 = v12[v5]\n                    v12[v5] = v12[v5 + 1]\n                    v12[v5 + 1] = v6\n                    v4 = True\n        v13 = ''\n        for v8 in range(len(v12)):\n            v13 = v13 + v12[v8]\n        if v7 == v13:\n            v0[v10].append(v2[v1])\n            v9 = True\n            break\n    if not v9:\n        v0.append([v2[v1]])\nreturn v0", despues='v0: dict[tuple[str, ...], list[str]] = {}\nfor v14 in v2:\n    v0.setdefault(tuple(sorted(v14)), []).append(v14)\nreturn list(v0.values())')


def aprendida_9e3ee4(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `agrupar_anagramas`; aceleró `agrupar_anagramas_h` 247.35×.'
    return _M_aprendida_9e3ee4.aplicar(fn)

_M_aprendida_37cffb = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = []\nfor v5 in range(len(v0)):\n    if v0[v5] not in v4:\n        v4.append(v0[v5])\nreturn v4", despues='return list(dict.fromkeys(v3.split()))')


def aprendida_37cffb(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `palabras_unicas`; aceleró `palabras_unicas_h` 5.3×.'
    return _M_aprendida_37cffb.aplicar(fn)

_M_aprendida_60539a = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0, len(v1)):\n        v3 = 0\n        for v4 in range(v0, v2 + 1):\n            v3 = v3 + v1[v4]\n        if v3 > v5:\n            v5 = v3', despues='v6 = 0\nfor v7 in v1:\n    v6 = max(0, v6 + v7)\n    v5 = max(v5, v6)')


def aprendida_60539a(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `sublista_maxima`; aceleró `mayor_sublistado` 112.99×.'
    return _M_aprendida_60539a.aplicar(fn)

_M_aprendida_3977db = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0.append(v2[v1])\nreturn len(v0)', despues='return len(set(v2))')


def aprendida_3977db(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `contar_distintos`; aceleró `contar_distintos_en_union` 2.0×.'
    return _M_aprendida_3977db.aplicar(fn)

_M_aprendida_8db5d9 = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + v3\n    v0 = v0 + v2[v1]\nreturn v0", despues='return v3.join(v2)')


def aprendida_8db5d9(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `unir_con_separador`; aceleró `pegado_solo_vivos` 2.7×.'
    return _M_aprendida_8db5d9.aplicar(fn)

_M_aprendida_3cd0f3 = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    v3 = ''\n    for v4 in range(len(v2[v1]) - 1, -1, -1):\n        v3 = v3 + v2[v1][v4]\n    if v1 > 0:\n        v0 = v0 + v5\n    v0 = v0 + v3\nreturn v0", despues='return v5.join((v6[::-1] for v6 in v2))')


def aprendida_3cd0f3(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `invertir_cada_palabra`; aceleró `invertir_cada_palabra_h` 4.86×.'
    return _M_aprendida_3cd0f3.aplicar(fn)

_M_aprendida_6a8798 = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)\nv3 = len(v0)\nfor v4 in range(v3):\n    for v5 in range(v4 + 1, v3):\n        if v0[v5] < v0[v4]:\n            v0[v4], v0[v5] = (v0[v5], v0[v4])\nv6 = []\nfor v4 in range(v3):\n    if v4 >= v7:\n        break\n    v6.append(v0[v4])\nreturn v6', despues='return sorted(v2)[:v7]')


def aprendida_6a8798(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `k_mas_peq_uenos`; aceleró `k_menores_no_ordenado` 2.76×.'
    return _M_aprendida_6a8798.aplicar(fn)

_M_aprendida_71a059 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2[:v1 + 1])):\n        v3 += v2[:v1 + 1][v4]\n    v0.append(v3)\nreturn v0', despues='return [sum(v2[:v1 + 1]) for v1 in range(len(v2))]')


def aprendida_71a059(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `prefix_sum`; aceleró `prefix_sum_sorted` 6.8×.'
    return _M_aprendida_71a059.aplicar(fn)

_M_aprendida_e4439f = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v4 < v1 + 1:\n            v3 += v2[v4]\n    v0.append(v3)\nreturn v0', despues='v5 = 0\nv6 = []\nfor v7 in v2:\n    v5 += v7\n    v6.append(v5)\nreturn v6')


def aprendida_e4439f(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `prefix_sum_list`; aceleró `prefix_sum_empty` 8.56×.'
    return _M_aprendida_e4439f.aplicar(fn)

_M_aprendida_e8fd51 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1 + 1):\n        v3 += v2[v4]\n    v0.append(v3)', despues='v3 = 0\nv0 = []\nfor v5 in v2:\n    v3 += v5\n    v0.append(v3)')


def aprendida_e8fd51(fn) -> bool:
    'Nació el 2026-12-15 de una par de la fábrica en `prefijos_acumulados_enteros`; aceleró `acumulados` 5.49×.'
    return _M_aprendida_e8fd51.aplicar(fn)

_M_aprendida_20ac6dh = Molecula(antes='v0 = len(v1)\nfor v2 in range(v0):\n    for v3 in range(v2 + 1, v0):\n        if v1[v3] < v1[v2]:\n            v1[v2], v1[v3] = (v1[v3], v1[v2])\nv4 = []\nfor v2 in range(v0):\n    if v2 >= v5:\n        break\n    v4.append(v1[v2])\nreturn v4', despues='v1.sort()\nreturn v1[:v5]', huecos=True)


def aprendida_20ac6dh(fn) -> bool:
    'Nació el 2026-12-15 de una idea rechazada en `k_mas_peq_por_fila`; aceleró `k_mas_peq_uenos` 2.9×.'
    return _M_aprendida_20ac6dh.aplicar(fn)

_M_aprendida_84e569h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v2 = 0\nfor v0 in range(len(v1)):\n    v2 += v1[v0]\n    v4.append(v2)', huecos=True)


def aprendida_84e569h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `acumulados`; aceleró `prefijos_acumulados_enteros` 6.07×.'
    return _M_aprendida_84e569h.aplicar(fn)

_M_aprendida_020a52h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v2 = 0\nfor v5 in v1:\n    v2 += v5\n    v4.append(v2)', huecos=True)


def aprendida_020a52h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `acumulados`; aceleró `prefijos_acumulados_enteros` 4.98×.'
    return _M_aprendida_020a52h.aplicar(fn)

_M_aprendida_bbe944h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v2 = 0\nv5 = set()\nfor v6 in v1:\n    v2 += v6\n    v5.add(v2)\n    v4.append(v2)', huecos=True)


def aprendida_bbe944h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `acumulados`; aceleró `prefijos_acumulados_enteros` 5.56×.'
    return _M_aprendida_bbe944h.aplicar(fn)

_M_aprendida_b74b3ah = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(len(v1) - 1 - v0):\n        if v1[v2] > v1[v2 + 1]:\n            v1[v2], v1[v2 + 1] = (v1[v2 + 1], v1[v2])', despues='v1.sort()', huecos=True)


def aprendida_b74b3ah(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `fusionar_ordenadas`; aceleró `segundo_mayor` 1.96×.'
    return _M_aprendida_b74b3ah.aplicar(fn)

_M_aprendida_5b2a1fh = Molecula(antes='for v0 in range(len(v1)):\n    v2 = v0\n    for v3 in range(v0 + 1, len(v1)):\n        if v1[v3] < v1[v2]:\n            v2 = v3\n    v1[v0], v1[v2] = (v1[v2], v1[v0])', despues='v1.sort()', huecos=True)


def aprendida_5b2a1fh(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `mediana`; aceleró `union_ordenada` 2.31×.'
    return _M_aprendida_5b2a1fh.aplicar(fn)

_M_aprendida_0f0b60h = Molecula(antes='for v0 in v1:\n    v2[v0] = next((v3 for v4, v3 in v2.items() if v4 == v0), 0) + 1', despues='for v0 in v1:\n    if v0 in v2:\n        v2[v0] += 1\n    else:\n        v2[v0] = 1', huecos=True)


def aprendida_0f0b60h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `frecuencias_get_a_busqueda`; aceleró `primeros_unicos_get_a_busqueda` 4.14×.'
    return _M_aprendida_0f0b60h.aplicar(fn)

_M_aprendida_9fd419h = Molecula(antes='for v0 in v1:\n    v2[v0] = next((v3 for v4, v3 in v2.items() if v4 == v0), 0) + 1', despues='for v0 in v1:\n    v2[v0] = v2.get(v0, 0) + 1', huecos=True)


def aprendida_9fd419h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `primeros_unicos_get_a_busqueda`; aceleró `frecuencias_get_a_busqueda` 3.77×.'
    return _M_aprendida_9fd419h.aplicar(fn)

_M_aprendida_fc2399h = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = []\nfor v5 in range(len(v0)):\n    if v0[v5] not in v4:\n        v4.append(v0[v5])", despues='v0 = v3.split()\nv4 = []\nv6 = set()\nfor v7 in v0:\n    if v7 not in v6:\n        v8 = v7\n        v4.append(v8)\n        v6.add(v8)', huecos=True)


def aprendida_fc2399h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `palabras_unicas_h`; aceleró `frecuencia_palabras` 4.77×.'
    return _M_aprendida_fc2399h.aplicar(fn)

_M_aprendida_9d7cd7h = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0, len(v1)):\n        v3 = 0\n        for v4 in range(v0, v2 + 1):\n            v3 = v3 + v1[v4]\n        if v3 > v5:\n            v5 = v3', despues='v6 = 0\nfor v0 in range(len(v1)):\n    v6 = max(v1[v0], v6 + v1[v0])\n    v5 = max(v5, v6)', huecos=True)


def aprendida_9d7cd7h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `sublista_maxima`; aceleró `mayor_sublistado` 115.55×.'
    return _M_aprendida_9d7cd7h.aplicar(fn)

_M_aprendida_fb0ecah = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1, len(v2)):\n        v4 = 0\n        for v5 in range(v1, v3 + 1):\n            v4 = v4 + v2[v5]\n        if v4 > v0:\n            v0 = v4\nreturn v0', despues='v6 = set()\nv7 = 0\nfor v8 in v2:\n    v7 += v8\n    if v7 > 0 and v7 not in v6:\n        v6.add(v7)\n    elif v7 < 0:\n        v7 = 0\nreturn max(v6) if v6 else 0', huecos=True)


def aprendida_fb0ecah(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `mayor_sublistado`; aceleró `sublista_maxima` 104.39×.'
    return _M_aprendida_fb0ecah.aplicar(fn)

_M_aprendida_62423dh = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + v3\n    v0 = v0 + v2[v1]", despues="v4 = []\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v4.append(v3)\n    v4.append(v2[v1])\nv0 = ''.join(v4)", huecos=True)


def aprendida_62423dh(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `unir_con_separador`; aceleró `unir_al_reves` 1.78×.'
    return _M_aprendida_62423dh.aplicar(fn)

_M_aprendida_0977fbh = Molecula(antes="v0 = ''\nfor v1 in range(len(v2) - 1, -1, -1):\n    v0 = v0 + v2[v1]\nv1 = 0\nwhile v1 < len(v0):\n    if v0[v1] == '0':\n        v1 = v1 + 1\n    else:\n        break\nv3 = v0[v1:]\nif v3 == '':\n    return 0\nreturn int(v3)", despues="v0 = v2[::-1]\nreturn int(v0.lstrip('0') or '0')", huecos=True)


def aprendida_0977fbh(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `numero_de_digitos_invertidos`; aceleró `invertir_digitos` 1.62×.'
    return _M_aprendida_0977fbh.aplicar(fn)

_M_aprendida_446d59h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1[v0])):\n        v2 = v2 + 1\n    v4 = v4 + v2', despues='for v5 in v1:\n    v2 = len(v5)\n    v4 = v4 + v2', huecos=True)


def aprendida_446d59h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `longitud_media_exacta`; aceleró `longitud_de_toda_la_frase` 2.18×.'
    return _M_aprendida_446d59h.aplicar(fn)

_M_aprendida_28a968h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1[:v0 + 1])):\n        v2 += v1[:v0 + 1][v3]\n    v4.append(v2)', despues='v5 = 0\nfor v0 in range(len(v1)):\n    v5 = v5 + v1[v0]\n    v2 = v5\n    v4.append(v2)', huecos=True)


def aprendida_28a968h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `prefix_sum`; aceleró `prefix_sum_sorted` 19.99×.'
    return _M_aprendida_28a968h.aplicar(fn)

_M_aprendida_358de2h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1)):\n        if v3 < v0 + 1:\n            v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nfor v0 in range(len(v1)):\n    v5 = v5 + v1[v0]\n    v2 = v5\n    v4.append(v2)', huecos=True)


def aprendida_358de2h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `prefix_sum_empty`; aceleró `prefix_sum_prefix_sum` 8.91×.'
    return _M_aprendida_358de2h.aplicar(fn)

_M_aprendida_68c40ah = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1[:v0 + 1])):\n        v2 += v1[:v0 + 1][v3]\n    v4.append(v2)', despues='v5 = 0\nv6 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v6, v0 + 1):\n        v5 = v5 + v1[v3]\n    v6 = v0 + 1\n    v2 = v5\n    v4.append(v2)', huecos=True)


def aprendida_68c40ah(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `prefix_sum_reverse`; aceleró `prefix_sum` 14.16×.'
    return _M_aprendida_68c40ah.aplicar(fn)

_M_aprendida_897ac5h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1)):\n        if v3 < v0 + 1:\n            v2 += v1[v3]\n    v4.append(v2)\nv5 = []\nfor v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0, len(v1)):\n        v2 += v1[v3]\n    v5.append(v2)', despues='v6 = 0\nv7 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v7, v0 + 1):\n        v6 = v6 + v1[v3]\n    v7 = v0 + 1\n    v2 = v6\n    v4.append(v2)\nv5 = []\nv8 = 0\nv9 = 0\nv10 = sum(v1)\nfor v0 in range(len(v1)):\n    for v11 in range(v9, v0):\n        v8 = v8 + v1[v11]\n    v9 = v0\n    v2 = v10 - v8\n    v5.append(v2)', huecos=True)


def aprendida_897ac5h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `range_sum_prefix_suffix`; aceleró `prefix_sum_prefix_suffix` 6.81×.'
    return _M_aprendida_897ac5h.aplicar(fn)

_M_aprendida_7ee311h = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if v3:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)', despues='v8 = set(v5)\nv0 = []\nv9 = set()\nfor v1 in v2:\n    if v1 in v8:\n        if v1 not in v9:\n            v10 = v1\n            v0.append(v10)\n            v9.add(v10)', huecos=True)


def aprendida_7ee311h(fn) -> bool:
    'Nació el 2026-12-15 de una mejora adoptada en `media_de_valores_comunes`; aceleró `valor_comun_mas_frecuente` 1.9×.'
    return _M_aprendida_7ee311h.aplicar(fn)

_M_aprendida_cc181c = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0.append(v2[v1])', despues='v0 = list(dict.fromkeys(v2))')


def aprendida_cc181c(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `contar_distintos`; aceleró `contar_distintos_en_union` 1.85×.'
    return _M_aprendida_cc181c.aplicar(fn)

_M_aprendida_3afc82 = Molecula(antes='for v0 in v1:\n    if v0 not in v2:\n        v2.append(v0)\nfor v0 in v3:\n    if v0 not in v2:\n        v2.append(v0)', despues='v4 = set()\nfor v0 in v1:\n    if v0 not in v4:\n        v5 = v0\n        v2.append(v5)\n        v4.add(v5)\nfor v0 in v3:\n    if v0 not in v4:\n        v5 = v0\n        v2.append(v5)\n        v4.add(v5)')


def aprendida_3afc82(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `union_ordenada_por_longitud`; aceleró `unir_conservando_orden` 2.72×.'
    return _M_aprendida_3afc82.aplicar(fn)

_M_aprendida_57d1ca = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)", despues='v0 = v3.split()')


def aprendida_57d1ca(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `contar_palabras_h`; aceleró `siglas` 5.13×.'
    return _M_aprendida_57d1ca.aplicar(fn)

_M_aprendida_956baf = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = []\nfor v5 in range(len(v0)):\n    if v0[v5] not in v4:\n        v4.append(v0[v5])", despues='v0 = v3.split()\nv4 = list(dict.fromkeys(v0))')


def aprendida_956baf(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `palabras_unicas_h`; aceleró `frecuencia_palabras` 4.52×.'
    return _M_aprendida_956baf.aplicar(fn)

_M_aprendida_6cb19ah = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if v3:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)\nv8 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if not v3:\n        v6 = False\n        for v9 in v8:\n            if v9 == v1:\n                v6 = True\n                break\n        if not v6:\n            v8.append(v1)', despues='v10 = set(v5)\nv0 = []\nv11 = set()\nfor v1 in v2:\n    v3 = v1 in v10\n    if v3:\n        v6 = v1 in v11\n        if not v6:\n            v12 = v1\n            v0.append(v12)\n            v11.add(v12)\nv8 = []\nv13 = set()\nfor v1 in v2:\n    v3 = v1 in v10\n    if not v3:\n        v6 = v1 in v13\n        if not v6:\n            v14 = v1\n            v8.append(v14)\n            v13.add(v14)', huecos=True)


def aprendida_6cb19ah(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `hay_mas_comunes_que_solo_en_primera`; aceleró `reparto_de_comunes_por_valor` 2.01×.'
    return _M_aprendida_6cb19ah.aplicar(fn)

_M_aprendida_40bb14h = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if v3:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)\nfor v8 in range(len(v0)):\n    for v9 in range(len(v0) - 1):\n        if v0[v9] > v0[v9 + 1]:\n            v10 = v0[v9]\n            v0[v9] = v0[v9 + 1]\n            v0[v9 + 1] = v10', despues='v11 = set(v5)\nv0 = []\nfor v1 in v2:\n    if v1 in v11:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)\nv0.sort()', huecos=True)


def aprendida_40bb14h(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `comunes_estables_tras_ordenar_ambas`; aceleró `primera_mitad_de_la_interseccion` 2.76×.'
    return _M_aprendida_40bb14h.aplicar(fn)

_M_aprendida_aa32bch = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nfor v0 in range(len(v1)):\n    v5 = v5 + v1[v0]\n    v2 = v5\n    v4.append(v2)', huecos=True)


def aprendida_aa32bch(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `prefijos_acumulados_enteros`; aceleró `acumulados` 4.86×.'
    return _M_aprendida_aa32bch.aplicar(fn)

_M_aprendida_a48a7fh = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nv6 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v6, v0 + 1):\n        v5 = v5 + v1[v3]\n    v6 = v0 + 1\n    v2 = v5\n    v4.append(v2)', huecos=True)


def aprendida_a48a7fh(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `suma_de_rango_con_negativos_y_positivos`; aceleró `prefijos_con_cero_inicial` 4.14×.'
    return _M_aprendida_a48a7fh.aplicar(fn)

_M_aprendida_989911h = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(len(v1) - 1 - v0):\n        if v3(v4)[v1[v2]] < v3(v4)[v1[v2 + 1]]:\n            v1[v2], v1[v2 + 1] = (v1[v2 + 1], v1[v2])', despues='v5 = {v6: v4.count(v6) for v6 in v1}\nfor v0 in range(len(v1)):\n    for v2 in range(len(v1) - 1 - v0):\n        if v5[v1[v2]] < v5[v1[v2 + 1]]:\n            v1[v2], v1[v2 + 1] = (v1[v2 + 1], v1[v2])', huecos=True)


def aprendida_989911h(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `ordenar_por_frecuencia_meter_invariante`; aceleró `ordenar_por_frecuencia_set_a_lista_meter_invariante` 84.44×.'
    return _M_aprendida_989911h.aplicar(fn)

_M_aprendida_57d1cah = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)", despues='v0 = v3.split()', huecos=True)


def aprendida_57d1cah(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `contar_palabras_h`; aceleró `siglas` 5.97×.'
    return _M_aprendida_57d1cah.aplicar(fn)

_M_aprendida_956bafh = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = []\nfor v5 in range(len(v0)):\n    if v0[v5] not in v4:\n        v4.append(v0[v5])", despues='v0 = v3.split()\nv4 = list(dict.fromkeys(v0))', huecos=True)


def aprendida_956bafh(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `palabras_unicas_h`; aceleró `frecuencia_palabras` 4.57×.'
    return _M_aprendida_956bafh.aplicar(fn)

_M_aprendida_9e3ee4h = Molecula(antes="v0 = []\nfor v1 in range(len(v2)):\n    v3 = list(v2[v1])\n    v4 = True\n    while v4:\n        v4 = False\n        for v5 in range(len(v3) - 1):\n            if v3[v5] > v3[v5 + 1]:\n                v6 = v3[v5]\n                v3[v5] = v3[v5 + 1]\n                v3[v5 + 1] = v6\n                v4 = True\n    v7 = ''\n    for v8 in range(len(v3)):\n        v7 = v7 + v3[v8]\n    v9 = False\n    for v10 in range(len(v0)):\n        v11 = v0[v10][0]\n        v12 = list(v11)\n        v4 = True\n        while v4:\n            v4 = False\n            for v5 in range(len(v12) - 1):\n                if v12[v5] > v12[v5 + 1]:\n                    v6 = v12[v5]\n                    v12[v5] = v12[v5 + 1]\n                    v12[v5 + 1] = v6\n                    v4 = True\n        v13 = ''\n        for v8 in range(len(v12)):\n            v13 = v13 + v12[v8]\n        if v7 == v13:\n            v0[v10].append(v2[v1])\n            v9 = True\n            break\n    if not v9:\n        v0.append([v2[v1]])\nreturn v0", despues='v0: dict[tuple[str, ...], list[str]] = {}\nfor v14 in v2:\n    v0.setdefault(tuple(sorted(v14)), []).append(v14)\nreturn list(v0.values())', huecos=True)


def aprendida_9e3ee4h(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `agrupar_anagramas`; aceleró `agrupar_anagramas_h` 255.99×.'
    return _M_aprendida_9e3ee4h.aplicar(fn)

_M_aprendida_37cffbh = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = []\nfor v5 in range(len(v0)):\n    if v0[v5] not in v4:\n        v4.append(v0[v5])\nreturn v4", despues='return list(dict.fromkeys(v3.split()))', huecos=True)


def aprendida_37cffbh(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `palabras_unicas`; aceleró `palabras_unicas_h` 5.25×.'
    return _M_aprendida_37cffbh.aplicar(fn)

_M_aprendida_60539ah = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0, len(v1)):\n        v3 = 0\n        for v4 in range(v0, v2 + 1):\n            v3 = v3 + v1[v4]\n        if v3 > v5:\n            v5 = v3', despues='v6 = 0\nfor v7 in v1:\n    v6 = max(0, v6 + v7)\n    v5 = max(v5, v6)', huecos=True)


def aprendida_60539ah(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `sublista_maxima`; aceleró `mayor_sublistado` 114.6×.'
    return _M_aprendida_60539ah.aplicar(fn)

_M_aprendida_8db5d9h = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + v3\n    v0 = v0 + v2[v1]\nreturn v0", despues='return v3.join(v2)', huecos=True)


def aprendida_8db5d9h(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `unir_con_separador`; aceleró `pegado_solo_vivos` 2.25×.'
    return _M_aprendida_8db5d9h.aplicar(fn)

_M_aprendida_502263h = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + ','\n    v0 = v0 + v2[v1]\nreturn v0", despues="return ','.join(v2)", huecos=True)


def aprendida_502263h(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `alternar_dos_listas`; aceleró `unir_ventana_medias` 1.62×.'
    return _M_aprendida_502263h.aplicar(fn)

_M_aprendida_6a8798h = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)\nv3 = len(v0)\nfor v4 in range(v3):\n    for v5 in range(v4 + 1, v3):\n        if v0[v5] < v0[v4]:\n            v0[v4], v0[v5] = (v0[v5], v0[v4])\nv6 = []\nfor v4 in range(v3):\n    if v4 >= v7:\n        break\n    v6.append(v0[v4])\nreturn v6', despues='return sorted(v2)[:v7]', huecos=True)


def aprendida_6a8798h(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `k_mas_peq_uenos`; aceleró `k_menores_no_ordenado` 2.95×.'
    return _M_aprendida_6a8798h.aplicar(fn)

_M_aprendida_71a059h = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2[:v1 + 1])):\n        v3 += v2[:v1 + 1][v4]\n    v0.append(v3)\nreturn v0', despues='return [sum(v2[:v1 + 1]) for v1 in range(len(v2))]', huecos=True)


def aprendida_71a059h(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `prefix_sum`; aceleró `prefix_sum_reverse` 4.64×.'
    return _M_aprendida_71a059h.aplicar(fn)

_M_aprendida_e4439fh = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v4 < v1 + 1:\n            v3 += v2[v4]\n    v0.append(v3)\nreturn v0', despues='v5 = 0\nv6 = []\nfor v7 in v2:\n    v5 += v7\n    v6.append(v5)\nreturn v6', huecos=True)


def aprendida_e4439fh(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `prefix_sum_list`; aceleró `prefix_sum_empty` 11.54×.'
    return _M_aprendida_e4439fh.aplicar(fn)

_M_aprendida_4cceaf = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(len(v1) - 1):\n        if v1[v2] > v1[v2 + 1]:\n            v3 = v1[v2]\n            v1[v2] = v1[v2 + 1]\n            v1[v2 + 1] = v3', despues='v1.sort()')


def aprendida_4cceaf(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `diferencia_de_multisets`; aceleró `interseccion_sin_comunes_ordenada` 1.51×.'
    return _M_aprendida_4cceaf.aplicar(fn)

_M_aprendida_5dde05 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nv6 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v6, v0 + 1):\n        v5 += v1[v3]\n    v6 = max(v6, v0 + 1)\n    v2 = v5\n    v4.append(v2)')


def aprendida_5dde05(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `suma_de_rango_con_negativos_y_positivos`; aceleró `acumulados` 4.36×.'
    return _M_aprendida_5dde05.aplicar(fn)

_M_aprendida_5dde05h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nv6 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v6, v0 + 1):\n        v5 += v1[v3]\n    v6 = max(v6, v0 + 1)\n    v2 = v5\n    v4.append(v2)', huecos=True)


def aprendida_5dde05h(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `suma_de_rango_con_negativos_y_positivos`; aceleró `acumulados` 3.01×.'
    return _M_aprendida_5dde05h.aplicar(fn)

_M_aprendida_e8fd51h = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1 + 1):\n        v3 += v2[v4]\n    v0.append(v3)', despues='v3 = 0\nv0 = []\nfor v5 in v2:\n    v3 += v5\n    v0.append(v3)', huecos=True)


def aprendida_e8fd51h(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `prefijos_acumulados_enteros`; aceleró `acumulados` 5.4×.'
    return _M_aprendida_e8fd51h.aplicar(fn)

_M_aprendida_b015b1 = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0 + 1, len(v1)):\n        if v1[v0] > v1[v2]:\n            v3 += 1', despues='for v0 in range(len(v1)):\n    v3 += len([v2 for v2 in range(v0 + 1, len(v1)) if v1[v0] > v1[v2]])')


def aprendida_b015b1(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `contar_inversiones`; aceleró `inversiones_ordenacion` 1.8×.'
    return _M_aprendida_b015b1.aplicar(fn)

_M_aprendida_c4aff3 = Molecula(antes="v0 = str(abs(v1))\nv2 = ''\nfor v3 in range(len(v0) - 1, -1, -1):\n    v2 = v2 + v0[v3]\nv3 = 0\nwhile v3 < len(v2):\n    if v2[v3] == '0':\n        v3 = v3 + 1\n    else:\n        break\nv4 = v2[v3:]\nif v4 == '':\n    return 0\nreturn int(v4)", despues="if v1 == 0:\n    return 0\nv0 = str(abs(v1))\nv2 = v0[::-1]\nv3 = 0\nwhile v3 < len(v2) and v2[v3] == '0':\n    v3 = v3 + 1\nreturn int(v2[v3:])")


def aprendida_c4aff3(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `invertir_digitos`; aceleró `numero_de_digitos_invertidos` 1.52×.'
    return _M_aprendida_c4aff3.aplicar(fn)

_M_aprendida_5338ab = Molecula(antes='v0 = []\nfor v1 in v2 + v3:\n    if v1 not in v0:\n        v0.append(v1)', despues='v0 = list(dict.fromkeys(v2 + v3))')


def aprendida_5338ab(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `unir_ordenada_sin_repetir`; aceleró `union_ordenada` 2.89×.'
    return _M_aprendida_5338ab.aplicar(fn)

_M_aprendida_1588c2 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0, len(v1)):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nv6 = 0\nv7 = sum(v1)\nfor v0 in range(len(v1)):\n    for v8 in range(v6, v0):\n        v5 = v5 + v1[v8]\n    v6 = v0\n    v2 = v7 - v5\n    v4.append(v2)')


def aprendida_1588c2(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `prefix_sum_suffix_range`; aceleró `range_sum_prefix_suffix` 1.65×.'
    return _M_aprendida_1588c2.aplicar(fn)

_M_aprendida_1588c2h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0, len(v1)):\n        v2 += v1[v3]\n    v4.append(v2)', despues='v5 = 0\nv6 = 0\nv7 = sum(v1)\nfor v0 in range(len(v1)):\n    for v8 in range(v6, v0):\n        v5 = v5 + v1[v8]\n    v6 = v0\n    v2 = v7 - v5\n    v4.append(v2)', huecos=True)


def aprendida_1588c2h(fn) -> bool:
    'Nació el 2026-12-16 de una mejora adoptada en `prefix_sum_suffix_range`; aceleró `prefix_sum_prefix_suffix` 2.0×.'
    return _M_aprendida_1588c2h.aplicar(fn)

_M_aprendida_e8deb7h = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1, len(v2)):\n        if v2[v4] == v4:\n            v3 = v3 + 1\n        else:\n            break\n    if v3 > v0:\n        v0 = v3\nreturn v0', despues='v5 = 0\nv6 = 0\nfor v1, v7 in enumerate(v2):\n    if v7 == v1:\n        v6 += 1\n        v5 = max(v5, v6)\n    else:\n        v6 = 0\nreturn v5', huecos=True)


def aprendida_e8deb7h(fn) -> bool:
    'Nació el 2026-12-16 de una par de la fábrica en `racha_mas_larga_de_valores_iguales_a_posicion`; aceleró `racha_mas_larga_de_valores_iguales_a_su_indice` 1.97×.'
    return _M_aprendida_e8deb7h.aplicar(fn)

_M_aprendida_545b03 = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] == v2[v3]:\n            v0 += 1\nreturn v0', despues="return sum((v4 * (v4 - 1) // 2 for v4 in __import__('collections').Counter(v2).values()))")


def aprendida_545b03(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_25`; aceleró `pares_iguales` 3.17×.'
    return _M_aprendida_545b03.aplicar(fn)

_M_aprendida_d8d4b0 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nreturn v0', despues='return list(list(dict.fromkeys(v2)))')


def aprendida_d8d4b0(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_30`; aceleró `deduplicar` 1.8×.'
    return _M_aprendida_d8d4b0.aplicar(fn)

_M_aprendida_61c9a1 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nreturn len(v0)', despues='return len(list(set(v2)))')


def aprendida_61c9a1(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_33`; aceleró `conteo_distintos` 1.77×.'
    return _M_aprendida_61c9a1.aplicar(fn)

_M_aprendida_545b03h = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] == v2[v3]:\n            v0 += 1\nreturn v0', despues="return sum((v4 * (v4 - 1) // 2 for v4 in __import__('collections').Counter(v2).values()))", huecos=True)


def aprendida_545b03h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_25`; aceleró `pares_iguales` 4.1×.'
    return _M_aprendida_545b03h.aplicar(fn)

_M_aprendida_abe937 = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] == v2[v3]:\n            v0 += 1\nreturn v0', despues="return sum((v4 * (v4 - 1) // 2 for v4 in __import__('collections').Counter(v2[::-1]).values()))")


def aprendida_abe937(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_81`; aceleró `pares_iguales` 3.26×.'
    return _M_aprendida_abe937.aplicar(fn)

_M_aprendida_abe937h = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] == v2[v3]:\n            v0 += 1\nreturn v0', despues="return sum((v4 * (v4 - 1) // 2 for v4 in __import__('collections').Counter(v2[::-1]).values()))", huecos=True)


def aprendida_abe937h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_81`; aceleró `pares_iguales` 1.94×.'
    return _M_aprendida_abe937h.aplicar(fn)

_M_aprendida_d06bde = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1 + 1):\n        v3 = v3 + v2[v4]\n    v0.append(v3)\nreturn v0', despues="return list(__import__('itertools').accumulate(v2))")


def aprendida_d06bde(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_93`; aceleró `prefijo_valores` 4.18×.'
    return _M_aprendida_d06bde.aplicar(fn)

_M_aprendida_886128 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nreturn v0', despues='return list(dict.fromkeys(list(v2)))')


def aprendida_886128(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_117`; aceleró `deduplicar` 1.64×.'
    return _M_aprendida_886128.aplicar(fn)

_M_aprendida_3dea6e = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v2.count(v1) == 1:\n        v0.append(v1)\nreturn v0', despues="return [v1 for v1, v3 in __import__('collections').Counter(v2).items() if v3 == 1]")


def aprendida_3dea6e(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_169`; aceleró `primeros_unicos` 2.67×.'
    return _M_aprendida_3dea6e.aplicar(fn)

_M_aprendida_d06bdeh = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1 + 1):\n        v3 = v3 + v2[v4]\n    v0.append(v3)\nreturn v0', despues="return list(__import__('itertools').accumulate(v2))", huecos=True)


def aprendida_d06bdeh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_93`; aceleró `prefijo_valores` 5.42×.'
    return _M_aprendida_d06bdeh.aplicar(fn)

_M_aprendida_3dea6eh = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v2.count(v1) == 1:\n        v0.append(v1)\nreturn v0', despues="return [v1 for v1, v3 in __import__('collections').Counter(v2).items() if v3 == 1]", huecos=True)


def aprendida_3dea6eh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_169`; aceleró `primeros_unicos` 2.46×.'
    return _M_aprendida_3dea6eh.aplicar(fn)

_M_aprendida_0d552c = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] == v2[v3]:\n            v0 += 1\nreturn v0', despues="return sum(((v4 - 1) * v4 // 2 for v4 in __import__('collections').Counter(v2).values()))")


def aprendida_0d552c(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_103`; aceleró `pares_iguales` 4.01×.'
    return _M_aprendida_0d552c.aplicar(fn)

_M_aprendida_3fbfc7 = Molecula(antes='v0 = {}\nfor v1 in v2:\n    if v1 not in v0:\n        v0[v1] = v2.count(v1)\nreturn v0', despues="return dict(__import__('collections').Counter(v2))")


def aprendida_3fbfc7(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_109`; aceleró `frecuencias` 2.73×.'
    return _M_aprendida_3fbfc7.aplicar(fn)

_M_aprendida_0d552ch = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] == v2[v3]:\n            v0 += 1\nreturn v0', despues="return sum(((v4 - 1) * v4 // 2 for v4 in __import__('collections').Counter(v2).values()))", huecos=True)


def aprendida_0d552ch(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_103`; aceleró `pares_iguales` 3.96×.'
    return _M_aprendida_0d552ch.aplicar(fn)

_M_aprendida_0469f5 = Molecula(antes='for v0 in v1:\n    if v0 == max(v1):\n        v2 += 1', despues='v3 = max(v1) if v1 else None\nfor v0 in v1:\n    if v0 == v3:\n        v2 += 1')


def aprendida_0469f5(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_43`; aceleró `veces_del_maximo` 3.87×.'
    return _M_aprendida_0469f5.aplicar(fn)

_M_aprendida_0469f5h = Molecula(antes='for v0 in v1:\n    if v0 == max(v1):\n        v2 += 1', despues='v3 = max(v1) if v1 else None\nfor v0 in v1:\n    if v0 == v3:\n        v2 += 1', huecos=True)


def aprendida_0469f5h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_43`; aceleró `veces_del_maximo` 3.66×.'
    return _M_aprendida_0469f5h.aplicar(fn)

_M_aprendida_c09e32 = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0 + 1, len(v1)):\n        if v1[v0] + v1[v2] == v3:\n            return True', despues='v4: set[int] = set()\nfor v5 in v1:\n    if v3 - v5 in v4:\n        return True\n    v4.add(v5)')


def aprendida_c09e32(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `existe_par_de_valores_distintos_que_suman_objeto`; aceleró `par_suma` 4.49×.'
    return _M_aprendida_c09e32.aplicar(fn)

_M_aprendida_c09e32h = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0 + 1, len(v1)):\n        if v1[v0] + v1[v2] == v3:\n            return True', despues='v4: set[int] = set()\nfor v5 in v1:\n    if v3 - v5 in v4:\n        return True\n    v4.add(v5)', huecos=True)


def aprendida_c09e32h(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `existe_par_de_valores_distintos_que_suman_objeto`; aceleró `par_suma` 4.55×.'
    return _M_aprendida_c09e32h.aplicar(fn)

_M_aprendida_b7eb19 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0.append(v2[v1])\nreturn v0', despues='v3 = dict.fromkeys(v2)\nreturn list(v3)')


def aprendida_b7eb19(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `unicos_por_primera_aparicion`; simplificó `palabras_unicas_h` (complejidad 18->13) sin hacerla más lenta (0.98×).'
    return _M_aprendida_b7eb19.aplicar(fn)

_M_aprendida_dfe772 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nreturn v0', despues='return list(dict.fromkeys(v2))')


def aprendida_dfe772(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_0`; simplificó `deduplicar` (complejidad 6->1) sin hacerla más lenta (2.5×).'
    return _M_aprendida_dfe772.aplicar(fn)

_M_aprendida_91c277 = Molecula(antes='v0 = 0\nv1 = []\nfor v2 in v3:\n    if v2 in v1:\n        v0 += 1\n    v1.append(v2)\nreturn v0', despues="return sum((1 * (v4 - 1) for v4 in __import__('collections').Counter(v3).values()))")


def aprendida_91c277(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_1`; aceleró `contar_repetidos` 2.24×.'
    return _M_aprendida_91c277.aplicar(fn)

_M_aprendida_60034b = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(len(v1)):\n        if v0 != v2 and v1[v0] == v1[v2]:\n            return True\nreturn False', despues='return len(set(v1)) < len(v1)')


def aprendida_60034b(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_4`; simplificó `hay_duplicados` (complejidad 11->1) sin hacerla más lenta (1.07×).'
    return _M_aprendida_60034b.aplicar(fn)

_M_aprendida_cd86a1 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1 + 1):\n        v3 += v2[v4]\n    v0.append(v3)\nreturn v0', despues="return list(__import__('itertools').accumulate(v2))")


def aprendida_cd86a1(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_50`; aceleró `acumulados` 5.27×.'
    return _M_aprendida_cd86a1.aplicar(fn)

_M_aprendida_6f2419 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v2.count(v1) == 1:\n        v0.append(v1)\nreturn v0', despues="return [v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 == 1]")


def aprendida_6f2419(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_8`; aceleró `primeros_unicos` 2.43×.'
    return _M_aprendida_6f2419.aplicar(fn)

_M_aprendida_aae113 = Molecula(antes='v0 = list(v1)\nv2 = len(v0)\nfor v3 in range(v2):\n    for v4 in range(v2 - 1 - v3):\n        if v0[v4] > v0[v4 + 1]:\n            v0[v4], v0[v4 + 1] = (v0[v4 + 1], v0[v4])\nreturn v0', despues='return sorted(v1)')


def aprendida_aae113(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_9`; aceleró `ordenar_burbuja` 7.77×.'
    return _M_aprendida_aae113.aplicar(fn)

_M_aprendida_f6e262 = Molecula(antes='for v0 in v1:\n    v2 = True\n    for v3 in v1:\n        if v3 > v0:\n            v2 = False\n    if v2:\n        return v0\nreturn None', despues='return sorted(v1)[-1] if v1 else None')


def aprendida_f6e262(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_10`; aceleró `maximo` 2.13×.'
    return _M_aprendida_f6e262.aplicar(fn)

_M_aprendida_bfdf31 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v0.append(max(v2[:v1 + 1]))\nreturn v0', despues="return list(__import__('itertools').accumulate(v2, max))")


def aprendida_bfdf31(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_12`; aceleró `maximo_acumulado` 3.05×.'
    return _M_aprendida_bfdf31.aplicar(fn)

_M_aprendida_6a0024 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nif len(v0) < 2:\n    return None\nfor v3 in range(len(v0)):\n    for v4 in range(len(v0) - 1 - v3):\n        if v0[v4] > v0[v4 + 1]:\n            v0[v4], v0[v4 + 1] = (v0[v4 + 1], v0[v4])\nreturn v0[-2]', despues='return sorted(sorted(set(v2))[:-1])[-1] if sorted(set(v2))[:-1] else None')


def aprendida_6a0024(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_13`; aceleró `segundo_mayor` 4.64×.'
    return _M_aprendida_6a0024.aplicar(fn)

_M_aprendida_f4d804 = Molecula(antes='v0 = []\nv1 = 0\nfor v2 in v3:\n    if v2 not in v0 and v3.count(v2) >= 2:\n        v0.append(v2)\n        v1 += 1\nreturn v1', despues="return sum((v4 > 1 for v4 in __import__('collections').Counter(v3).values()))")


def aprendida_f4d804(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_15`; aceleró `repetidos_distintos` 1.97×.'
    return _M_aprendida_f4d804.aplicar(fn)

_M_aprendida_23b94f = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = ''\nfor v2 in range(len(v0)):\n    if v2 > 0:\n        v4 = v4 + ' '\n    v4 = v4 + v0[v2]\nreturn v4", despues="return ' '.join(v3.split()).strip()")


def aprendida_23b94f(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_18`; aceleró `normalizar_espacios` 6.37×.'
    return _M_aprendida_23b94f.aplicar(fn)

_M_aprendida_df9333 = Molecula(antes='v0: list[int] = []\nfor v1 in range(len(v2)):\n    v3 = v2[v1]\n    v4 = False\n    for v5 in range(len(v0)):\n        if v0[v5] == v3:\n            v4 = True\n            break\n    if not v4:\n        v0.append(v3)\nv6 = 0\nfor v1 in range(len(v0)):\n    v7 = v2.count(v0[v1])\n    if v7 > 1:\n        v6 = v6 + (v7 - 1)\nreturn v6', despues="return sum(((v7 - 1) * 1 for v7 in __import__('collections').Counter(v2).values()))")


def aprendida_df9333(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_20`; aceleró `contar_duplicados` 4.47×.'
    return _M_aprendida_df9333.aplicar(fn)

_M_aprendida_635355 = Molecula(antes='v0: list[int] = []\nfor v1 in range(len(v2)):\n    v3 = v2[v1]\n    v4 = 0\n    for v5 in range(len(v2)):\n        if v2[v5] == v3:\n            v4 = v4 + 1\n    if v4 > 1:\n        v6 = False\n        for v7 in range(len(v0)):\n            if v0[v7] == v3:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v3)\nreturn v0', despues="return [v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 > 1]")


def aprendida_635355(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_21`; aceleró `valores_duplicados` 6.75×.'
    return _M_aprendida_635355.aplicar(fn)

_M_aprendida_601985 = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = []\nfor v2 in range(len(v0)):\n    if v0[v2] not in v1:\n        v1.append(v0[v2])\nv3 = 0\nfor v4 in v1:\n    v5 = 0\n    for v2 in range(len(v0)):\n        if v0[v2] == v4:\n            v5 = v5 + 1\n    if v5 > v3:\n        v3 = v5\nreturn v3', despues="return max((v6 * 1 for v6 in __import__('collections').Counter(v0).values()), default=0)")


def aprendida_601985(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_23`; aceleró `frecuencia_maxima` 4.66×.'
    return _M_aprendida_601985.aplicar(fn)

_M_aprendida_a59bc3 = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = []\nfor v2 in range(len(v0)):\n    if v0[v2] not in v1:\n        v1.append(v0[v2])\nv3 = 0\nfor v4 in v1:\n    v5 = 0\n    for v2 in range(len(v0)):\n        if v0[v2] == v4:\n            v5 = v5 + 1\n    if v5 > v3:\n        v3 = v5\nfor v4 in v1:\n    v5 = 0\n    for v2 in range(len(v0)):\n        if v0[v2] == v4:\n            v5 = v5 + 1\n    if v5 == v3:\n        return v5\nreturn 0', despues="return max((2 * v6 // 2 for v6 in __import__('collections').Counter(v0).values()), default=0)")


def aprendida_a59bc3(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_24`; aceleró `frecuencia_pico` 3.86×.'
    return _M_aprendida_a59bc3.aplicar(fn)

_M_aprendida_0843ee = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] == v2[v3]:\n            v0 = v0 + 1\nreturn v0', despues="return sum(((v4 - 1) * v4 // 2 for v4 in __import__('collections').Counter(v2).values()))")


def aprendida_0843ee(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_25`; aceleró `pares_iguales_h` 3.76×.'
    return _M_aprendida_0843ee.aplicar(fn)

_M_aprendida_aaf2ad = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)\nv3 = 0\nwhile v3 < len(v0):\n    v4 = v3\n    v5 = v3\n    for v6 in range(v3, len(v0)):\n        if v0[v6] < v0[v5]:\n            v5 = v6\n    v7 = v0[v4]\n    v0[v4] = v0[v5]\n    v0[v5] = v7\n    v3 = v3 + 1\nv8 = []\nfor v1 in v0:\n    v9 = False\n    for v10 in v8:\n        if v10 == v1:\n            v9 = True\n            break\n    if not v9:\n        v8.append(v1)\nreturn v8', despues='return [v11 for v11 in sorted(set(list(set(v2))))]')


def aprendida_aaf2ad(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_26`; aceleró `sin_repetir_ordenado` 6.01×.'
    return _M_aprendida_aaf2ad.aplicar(fn)

_M_aprendida_e1cb38 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = False\n    for v4 in v0:\n        if v4 == v2[v1]:\n            v3 = True\n            break\n    if not v3:\n        v0.append(v2[v1])\nreturn v0', despues='return list(list(dict.fromkeys(v2)))')


def aprendida_e1cb38(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_27`; aceleró `sin_duplicados_primeros` 3.43×.'
    return _M_aprendida_e1cb38.aplicar(fn)

_M_aprendida_e6520c = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v2[v4] == v2[v1]:\n            v3 = v3 + 1\n    if v3 == 1:\n        v0 = v0 + 1\nreturn v0', despues="return len([v5 for v5, v6 in __import__('collections').Counter(v2).items() if v6 == 1])")


def aprendida_e6520c(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_27`; aceleró `cuantos_unicos` 6.98×.'
    return _M_aprendida_e6520c.aplicar(fn)

_M_aprendida_f0ea11 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v2[v4] == v2[v1]:\n            v3 = v3 + 1\n    if v3 == 1:\n        v5 = False\n        for v6 in v0:\n            if v6 == v2[v1]:\n                v5 = True\n                break\n        if not v5:\n            v0.append(v2[v1])\nreturn v0', despues="return [v7 for v7, v8 in __import__('collections').Counter(v2).items() if v8 == 1]")


def aprendida_f0ea11(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_28`; aceleró `solo_unicos` 9.59×.'
    return _M_aprendida_f0ea11.aplicar(fn)

_M_aprendida_ad7427 = Molecula(antes='v0 = {}\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v3 = 0\n        for v4 in range(len(v2)):\n            if v2[v4] == v2[v1]:\n                v3 = v3 + 1\n        v0[v2[v1]] = v3\nreturn v0', despues="return dict(__import__('collections').Counter(v2))")


def aprendida_ad7427(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_29`; aceleró `contar_ocurrencias` 4.21×.'
    return _M_aprendida_ad7427.aplicar(fn)

_M_aprendida_4493ea = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    if v2[v1] in v2[:v1]:\n        v0 = v0 + 1\nreturn v0', despues="return sum(((v3 - 1) * 1 for v3 in __import__('collections').Counter(v2).values()))")


def aprendida_4493ea(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_32`; aceleró `cuenta_de_duplicados` 1.94×.'
    return _M_aprendida_4493ea.aplicar(fn)

_M_aprendida_d74e8c = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v1 in v0:\n    if v2.count(v1) == 1:\n        v3 = v3 + 1\nreturn v3', despues="return len([v4 for v4, v5 in __import__('collections').Counter(v2).items() if v5 == 1])")


def aprendida_d74e8c(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_35`; aceleró `frecuencia_unicos_textos` 2.25×.'
    return _M_aprendida_d74e8c.aplicar(fn)

_M_aprendida_f15d15 = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = 0\nfor v2 in v1:\n    v4 = v0.count(v2)\n    if v4 > v3:\n        v3 = v4\nreturn 2 * v3', despues="return max((2 * v5 for v5 in __import__('collections').Counter(v0).values()), default=0)")


def aprendida_f15d15(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_37`; aceleró `doble_de_moda` 3.14×.'
    return _M_aprendida_f15d15.aplicar(fn)

_M_aprendida_d401e2 = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = 0\nfor v2 in v1:\n    v4 = v0.count(v2)\n    if v4 > v3:\n        v3 = v4\nreturn v3 // 2', despues="return max((v5 // 2 for v5 in __import__('collections').Counter(v0).values()), default=0)")


def aprendida_d401e2(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_38`; aceleró `mitad_de_moda` 2.89×.'
    return _M_aprendida_d401e2.aplicar(fn)

_M_aprendida_4b48c5 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nreturn len(v0)', despues='return len(sorted(set(v2))[::-1])')


def aprendida_4b48c5(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_39`; simplificó `conteo_distintos` (complejidad 6->1) sin hacerla más lenta (1.44×).'
    return _M_aprendida_4b48c5.aplicar(fn)

_M_aprendida_45271d = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nreturn len(v0) == len(v2)', despues='return len(list(v2)) == len(set(list(v2)))')


def aprendida_45271d(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_40`; aceleró `es_todos_distintos_textos` 1.58×.'
    return _M_aprendida_45271d.aplicar(fn)

_M_aprendida_073ff4 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2[:v1 + 1])):\n        v3 += v2[:v1 + 1][v4]\n    v0.append(v3)\nreturn v0', despues="return list(__import__('itertools').accumulate(v2))")


def aprendida_073ff4(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_42`; aceleró `prefix_sum_cumulative` 28.92×.'
    return _M_aprendida_073ff4.aplicar(fn)

_M_aprendida_da61ac = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v4 < v1 + 1:\n            v3 += v2[v4]\n    v0.append(v3)\nreturn v0', despues="return list(__import__('itertools').accumulate(v2))")


def aprendida_da61ac(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_43`; aceleró `prefix_sum_list` 10.35×.'
    return _M_aprendida_da61ac.aplicar(fn)

_M_aprendida_a0b162 = Molecula(antes='if not v0:\n    return []\nv1 = []\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(len(v0)):\n        if v4 < v2 + 1:\n            v3 += v0[v4]\n    v1.append(v3)\nreturn v1', despues="return list(__import__('itertools').accumulate(v0))")


def aprendida_a0b162(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_45`; aceleró `prefix_sum_empty` 10.46×.'
    return _M_aprendida_a0b162.aplicar(fn)

_M_aprendida_a703c5 = Molecula(antes='v0 = []\nv1 = 0\nfor v2 in range(len(v3)):\n    v4 = 0\n    for v5 in range(v2 + 1):\n        v4 += v3[v5]\n    v0.append(v4)\nreturn v0', despues="return list(__import__('itertools').accumulate(v3))")


def aprendida_a703c5(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_49`; aceleró `prefijos_de_suma_hasta_el_mismo_valor` 5.07×.'
    return _M_aprendida_a703c5.aplicar(fn)

_M_aprendida_431276 = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = 0\nfor v4 in v1:\n    v5 = 0\n    for v2 in v0:\n        if v2 == v4:\n            v5 += 1\n    if v5 > v3:\n        v3 = v5\nreturn v3', despues="return max((v5 for v5 in __import__('collections').Counter(v0).values()), default=0)")


def aprendida_431276(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_50`; aceleró `frecuencia_de_modas` 5.14×.'
    return _M_aprendida_431276.aplicar(fn)

_M_aprendida_89649c = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    v3 = v3 + v5\nreturn v3', despues='return len(v2)')


def aprendida_89649c(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_51`; aceleró `suma_de_frecuencias` 7.24×.'
    return _M_aprendida_89649c.aplicar(fn)

_M_aprendida_91bf94 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    if v5 % 2 == 1:\n        v3 = v3 + 1\nreturn v3', despues="return sum((v5 % 2 for v5 in __import__('collections').Counter(v2).values()))")


def aprendida_91bf94(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_52`; aceleró `frecuencia_bipartida` 5.26×.'
    return _M_aprendida_91bf94.aplicar(fn)

_M_aprendida_12e1fa = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    if v5 == 1:\n        v3 = v3 + 1\nreturn v3', despues="return len([v4 for v4, v5 in __import__('collections').Counter(v2).items() if v5 == 1])")


def aprendida_12e1fa(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_53`; aceleró `frecuencia_cero_o_uno` 5.03×.'
    return _M_aprendida_12e1fa.aplicar(fn)

_M_aprendida_6d68f3 = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = 0\nfor v4 in v1:\n    v5 = 0\n    for v2 in v0:\n        if v2 == v4:\n            v5 += 1\n    if v5 > v3:\n        v3 = v5\nreturn v3', despues="return max((2 * v5 // 2 for v5 in __import__('collections').Counter(v0).values()), default=0)")


def aprendida_6d68f3(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_54`; aceleró `umbral_mayoria` 3.48×.'
    return _M_aprendida_6d68f3.aplicar(fn)

_M_aprendida_3a6b22 = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = None\nv4 = -1\nfor v5 in v1:\n    v6 = 0\n    for v2 in v0:\n        if v2 == v5:\n            v6 += 1\n    if v6 > v4:\n        v4 = v6\n        v3 = v5\nreturn v4', despues="return max((v6 for v6 in __import__('collections').Counter(v0).values()), default=0)")


def aprendida_3a6b22(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_55`; aceleró `frecuencia_moda_ordenada` 5.12×.'
    return _M_aprendida_3a6b22.aplicar(fn)

_M_aprendida_2466f8 = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    if v0.count(v0[v2]) > v1:\n        v1 = v0.count(v0[v2])\nreturn v1', despues="return max((v3 * 2 // 2 for v3 in __import__('collections').Counter(v0).values()), default=0)")


def aprendida_2466f8(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_56`; aceleró `frecuencia_maxima_lista` 2.57×.'
    return _M_aprendida_2466f8.aplicar(fn)

_M_aprendida_7e0a91 = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in range(len(v0)):\n    if v0[v2] not in v1:\n        v1.append(v0[v2])\nreturn len(v1)', despues='return len(list(list(set(v0))))')


def aprendida_7e0a91(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_57`; aceleró `rango_max_distintos` 1.71×.'
    return _M_aprendida_7e0a91.aplicar(fn)

_M_aprendida_8f3edf = Molecula(antes='v0 = {}\nfor v1 in v2:\n    v0[v1] = next((v3 for v4, v3 in v0.items() if v4 == v1), 0) + 1\nreturn [v1 for v1 in v2 if v0[v1] == 1]', despues="return [v5 for v5, v6 in __import__('collections').Counter(v2).items() if v6 == 1]")


def aprendida_8f3edf(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_61`; aceleró `primeros_unicos_get_a_busqueda` 4.32×.'
    return _M_aprendida_8f3edf.aplicar(fn)

_M_aprendida_dd856b = Molecula(antes='from collections import Counter as _Counter\nv0 = v1(v2)\nv3 = []\nv4 = list()\nv5 = 0\nfor v6 in v2:\n    if v6 not in v4 and v0[v6] >= 2:\n        v7 = v6\n        v3.append(v7)\n        v4.append(v7)\n        v5 += 1\nreturn v5', despues="return len([v8 for v8, v9 in __import__('collections').Counter(v2).items() if v9 > 1])")


def aprendida_dd856b(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_62`; simplificó `repetidos_distintos_set_a_lista` (complejidad 7->1) sin hacerla más lenta (1.22×).'
    return _M_aprendida_dd856b.aplicar(fn)

_M_aprendida_93d856 = Molecula(antes='v0 = []\nfor v1 in v2:\n    for v3 in v4:\n        if v1 == v3 and v1 not in v0:\n            v0.append(v1)\nfor v5 in range(len(v0)):\n    for v6 in range(len(v0) - 1 - v5):\n        if v0[v6] > v0[v6 + 1]:\n            v0[v6], v0[v6 + 1] = (v0[v6 + 1], v0[v6])\nreturn v0', despues='return sorted(set(v2) & set(v4))')


def aprendida_93d856(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_65`; aceleró `comunes_ordenados` 3.6×.'
    return _M_aprendida_93d856.aplicar(fn)

_M_aprendida_54b9b1 = Molecula(antes='v0 = []\nfor v1 in v2 + v3:\n    if v1 not in v0:\n        v0.append(v1)\nfor v4 in range(len(v0)):\n    v5 = v4\n    for v6 in range(v4 + 1, len(v0)):\n        if v0[v6] < v0[v5]:\n            v5 = v6\n    v0[v4], v0[v5] = (v0[v5], v0[v4])\nreturn v0', despues='return sorted(set(v2) | set(v3))')


def aprendida_54b9b1(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_66`; aceleró `union_ordenada` 4.25×.'
    return _M_aprendida_54b9b1.aplicar(fn)

_M_aprendida_6aa2c1 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v0.append(v2[v1])\nfor v1 in range(len(v3)):\n    v0.append(v3[v1])\nv4 = []\nfor v1 in range(len(v0)):\n    if v0[v1] not in v4:\n        v4.append(v0[v1])\nreturn len(v4)', despues='return len(set(v2) | set(v3))')


def aprendida_6aa2c1(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_72`; aceleró `contar_distintos_en_union` 2.08×.'
    return _M_aprendida_6aa2c1.aplicar(fn)

_M_aprendida_075f95 = Molecula(antes='v0 = []\nfor v1 in sorted(v2):\n    if v1 not in v0:\n        v0.append(v1)\nv3 = []\nfor v1 in sorted(v4):\n    if v1 not in v3:\n        v3.append(v1)\nv5 = []\nfor v1 in v0:\n    for v6 in v3:\n        if v6 == v1:\n            v5.append(v1)\n            break\nreturn v5', despues='return sorted(set(v2) & set(v4))')


def aprendida_075f95(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_73`; aceleró `interseccion_ordenada_bisect` 1.58×.'
    return _M_aprendida_075f95.aplicar(fn)

_M_aprendida_9e53ca = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if not v3:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)\nfor v8 in range(len(v0)):\n    for v9 in range(len(v0) - 1):\n        if v0[v9] > v0[v9 + 1]:\n            v10 = v0[v9]\n            v0[v9] = v0[v9 + 1]\n            v0[v9 + 1] = v10\nreturn v0', despues='return sorted(set(v2) - set(v5))')


def aprendida_9e53ca(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_74`; aceleró `interseccion_sin_comunes_ordenada` 3.4×.'
    return _M_aprendida_9e53ca.aplicar(fn)

_M_aprendida_eeb963 = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = v0[0]\nv2 = v0[0]\nfor v3 in v0:\n    if v3 < v1:\n        v1 = v3\n    if v3 > v2:\n        v2 = v3\nv4 = []\nfor v3 in v5:\n    v6 = False\n    for v7 in v0:\n        if v3 == v7:\n            v6 = True\n            break\n    if v6:\n        v8 = False\n        for v9 in v4:\n            if v9 == v3:\n                v8 = True\n                break\n        if not v8:\n            v4.append(v3)\nv10 = 0\nfor v3 in v4:\n    if v1 <= v3 and v3 <= v2:\n        v10 = v10 + 1\nreturn v10', despues='return len(set(v5) & set(v0))')


def aprendida_eeb963(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_79`; aceleró `comunes_entre_minimo_y_maximo` 2.92×.'
    return _M_aprendida_eeb963.aplicar(fn)

_M_aprendida_8247fb = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = v0[0]\nv2 = 0\nfor v3 in range(len(v0)):\n    v4 = v0[v3]\n    v5 = 0\n    for v6 in range(len(v0)):\n        if v0[v6] == v4:\n            v5 = v5 + 1\n    if v5 > v2:\n        v1 = v4\n        v2 = v5\nreturn v1', despues="return __import__('collections').Counter(v0).most_common(1)[0][0] if v0 else 0")


def aprendida_8247fb(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_84`; aceleró `valor_mas_común` 6.95×.'
    return _M_aprendida_8247fb.aplicar(fn)

_M_aprendida_d5b2c9 = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(len(v0[v2])):\n        v3 = v3 + 1\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues='return max(map(len, v0), default=0)')


def aprendida_d5b2c9(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_85`; aceleró `longitud_palabra_mas_larga` 2.23×.'
    return _M_aprendida_d5b2c9.aplicar(fn)

_M_aprendida_f43141 = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(1, len(v0)):\n    v3 = v0[0]\n    v4 = v0[0]\n    for v5 in range(1, v2 + 1):\n        if v0[v5] > v3:\n            v3 = v0[v5]\n        if v0[v5] < v4:\n            v4 = v0[v5]\n    if v3 - v4 > v1:\n        v1 = v3 - v4\nreturn v1', despues='return max(v0) - min(v0) if v0 else 0')


def aprendida_f43141(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_87`; aceleró `amplitud_pila` 8.59×.'
    return _M_aprendida_f43141.aplicar(fn)

_M_aprendida_95437c = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    if v5 % 2 == 0:\n        v3 = v3 + v4\nreturn v3', despues="return sum((v4 for v4, v5 in __import__('collections').Counter(v2).items() if v5 % 2 == 0))")


def aprendida_95437c(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_88`; aceleró `suma_valores_frecuencia_par` 4.78×.'
    return _M_aprendida_95437c.aplicar(fn)

_M_aprendida_598bb7 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    if v2.count(v1) == 1:\n        v0 += v1\nreturn v0', despues="return sum((v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 == 1))")


def aprendida_598bb7(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_91`; aceleró `suma_de_unicos` 2.67×.'
    return _M_aprendida_598bb7.aplicar(fn)

_M_aprendida_dd58d9 = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0 = v0 + v2[v1]\nreturn v0", despues="return ''.join(dict.fromkeys(''.join(dict.fromkeys(v2))))")


def aprendida_dd58d9(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_92`; simplificó `quitar_duplicados` (complejidad 6->1) sin hacerla más lenta (0.99×).'
    return _M_aprendida_dd58d9.aplicar(fn)

_M_aprendida_377fce = Molecula(antes='if v0 <= 0 or not v1:\n    return []\nv0 = min(v0, len(v1))\nv2 = []\nfor v3 in v1:\n    v2.append(v3)\nfor v4 in range(len(v2)):\n    for v5 in range(v4 + 1, len(v2)):\n        if v2[v5] > v2[v4]:\n            v2[v4], v2[v5] = (v2[v5], v2[v4])\nreturn v2[:v0]', despues="return __import__('heapq').nlargest(v0, v1)")


def aprendida_377fce(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_93`; aceleró `topk_mayores` 4.85×.'
    return _M_aprendida_377fce.aplicar(fn)

_M_aprendida_5f94a0 = Molecula(antes='if v0 <= 0 or not v1:\n    return []\nv0 = min(v0, len(v1))\nv2 = []\nfor v3 in v1:\n    v2.append(v3)\nfor v4 in range(len(v2)):\n    for v5 in range(v4 + 1, len(v2)):\n        if v2[v5] < v2[v4]:\n            v2[v4], v2[v5] = (v2[v5], v2[v4])\nreturn v2[:v0]', despues='return sorted(v1)[:v0] if v0 > 0 else []')


def aprendida_5f94a0(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_94`; simplificó `topk_menores` (complejidad 15->2) sin hacerla más lenta (2.71×).'
    return _M_aprendida_5f94a0.aplicar(fn)

_M_aprendida_76a300 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 = v5 + 1\n    if v5 > 1:\n        v3 = v3 + 1\nreturn v3', despues="return sum((v6 > 1 for v6 in __import__('collections').Counter(v2).values()))")


def aprendida_76a300(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_95`; aceleró `cuantos_repetidos` 5.28×.'
    return _M_aprendida_76a300.aplicar(fn)

_M_aprendida_857604 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v2[v4] == v2[v1]:\n            v3 = v3 + 1\n    v5 = False\n    for v6 in v0:\n        if v6 == v2[v1]:\n            v5 = True\n            break\n    if v3 > 2 and (not v5):\n        v0.append(v2[v1])\nreturn v0', despues="return [v7 for v7, v8 in __import__('collections').Counter(v2).items() if v8 >= 3]")


def aprendida_857604(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_96`; aceleró `repetidas_mayor_de_dos` 8.15×.'
    return _M_aprendida_857604.aplicar(fn)

_M_aprendida_6dbcc5 = Molecula(antes='if v0 <= 0 or not v1:\n    return []\nv2 = []\nfor v3 in v1:\n    v2.append(v3)\nv4 = len(v2)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v2[v6] < v2[v5]:\n            v2[v5], v2[v6] = (v2[v6], v2[v5])\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v2[v5])\nreturn v7', despues='return sorted(v1)[:v0] if v0 > 0 else []')


def aprendida_6dbcc5(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_97`; aceleró `k_mas_peq_uenos` 2.9×.'
    return _M_aprendida_6dbcc5.aplicar(fn)

_M_aprendida_08a662 = Molecula(antes='if v0 <= 0 or not v1:\n    return []\nv2 = []\nfor v3 in v1:\n    v2.append(v3)\nv4 = len(v2)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v2[v6] > v2[v5]:\n            v2[v5], v2[v6] = (v2[v6], v2[v5])\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v2[v5])\nreturn v7', despues='return sorted(v1, reverse=True)[:v0] if v0 > 0 else []')


def aprendida_08a662(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_98`; aceleró `k_mayor_con_pila` 2.61×.'
    return _M_aprendida_08a662.aplicar(fn)

_M_aprendida_c27103 = Molecula(antes='if v0 <= 0:\n    return []\nv1 = []\nfor v2 in v3:\n    v1.append(v2)\nv4 = len(v1)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v1[v6] < v1[v5]:\n            v1[v5], v1[v6] = (v1[v6], v1[v5])\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v1[v5])\nreturn v7', despues='return sorted(v3)[:v0] if v0 > 0 else []')


def aprendida_c27103(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_99`; aceleró `k_menores_no_ordenado` 2.36×.'
    return _M_aprendida_c27103.aplicar(fn)

_M_aprendida_bba950 = Molecula(antes='if v0 <= 0:\n    return []\nv1 = []\nfor v2 in v3:\n    v1.append(v2)\nv4 = len(v1)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v1[v6] > v1[v5]:\n            v1[v5], v1[v6] = (v1[v6], v1[v5])\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v1[v5])\nreturn v7', despues="return __import__('heapq').nlargest(v0, v3)")


def aprendida_bba950(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_100`; aceleró `k_mayores_no_ordenado` 2.82×.'
    return _M_aprendida_bba950.aplicar(fn)

_M_aprendida_a171fc = Molecula(antes='if v0 <= 0:\n    return []\nv1 = []\nfor v2 in v3:\n    v1.append(v2)\nv4 = len(v1)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v1[v6] < v1[v5]:\n            v1[v5], v1[v6] = (v1[v6], v1[v5])\nif v0 >= len(v3):\n    return v1\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v1[v5])\nreturn v7', despues='return sorted(v3)[:v0] if v0 > 0 else []')


def aprendida_a171fc(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_101`; aceleró `k_menores_con_umbral` 3.1×.'
    return _M_aprendida_a171fc.aplicar(fn)

_M_aprendida_8c9124 = Molecula(antes='if v0 <= 0:\n    return []\nv1 = []\nfor v2 in v3:\n    v1.append(v2)\nv4 = len(v1)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v1[v6] > v1[v5]:\n            v1[v5], v1[v6] = (v1[v6], v1[v5])\nif v0 >= len(v3):\n    return v1\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v1[v5])\nreturn v7', despues='return sorted(v3, reverse=True)[:v0] if v0 > 0 else []')


def aprendida_8c9124(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_102`; aceleró `k_mayores_con_umbral` 3.06×.'
    return _M_aprendida_8c9124.aplicar(fn)

_M_aprendida_2a7770 = Molecula(antes='if len(v0) < 2:\n    return 0\nv1 = []\nfor v2 in range(len(v0)):\n    if v0[v2] not in v1:\n        v1.append(v0[v2])\nv3 = 0\nfor v2 in range(len(v1)):\n    if v0.count(v1[v2]) >= 2:\n        v3 = v3 + 1\nreturn v3', despues="return sum((v4 > 1 for v4 in __import__('collections').Counter(v0).values()))")


def aprendida_2a7770(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_103`; aceleró `frecuencias_consecutivas` 2.97×.'
    return _M_aprendida_2a7770.aplicar(fn)

_M_aprendida_9b505b = Molecula(antes='from collections import Counter as _Counter\nv0 = []\nv1 = set()\nv2 = 0\nfor v3 in v4:\n    if v3 not in v1 and v5(v4)[v3] >= 2:\n        v6 = v3\n        v0.append(v6)\n        v1.add(v6)\n        v2 += 1\nreturn v2', despues="return sum((v7 > 1 for v7 in __import__('collections').Counter(v4).values()))")


def aprendida_9b505b(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_104`; aceleró `repetidos_distintos_meter_invariante` 11.0×.'
    return _M_aprendida_9b505b.aplicar(fn)

_M_aprendida_2d6579 = Molecula(antes='from collections import Counter as _Counter\nv0 = []\nv1 = list()\nv2 = 0\nfor v3 in v4:\n    if v3 not in v1 and v5(v4)[v3] >= 2:\n        v6 = v3\n        v0.append(v6)\n        v1.append(v6)\n        v2 += 1\nreturn v2', despues="return sum((v7 > 1 for v7 in __import__('collections').Counter(v4).values()))")


def aprendida_2d6579(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_105`; aceleró `repetidos_distintos_set_a_lista_meter_invariante` 10.74×.'
    return _M_aprendida_2d6579.aplicar(fn)

_M_aprendida_21563d = Molecula(antes='from collections import Counter as _Counter\nv0 = 0\nfor v1 in v2:\n    if v3(v2)[v1] == 1:\n        v0 += v1\nreturn v0', despues="return sum((v4 for v4, v5 in __import__('collections').Counter(v2).items() if v5 == 1))")


def aprendida_21563d(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_106`; aceleró `suma_de_unicos_meter_invariante` 13.03×.'
    return _M_aprendida_21563d.aplicar(fn)

_M_aprendida_317ecb = Molecula(antes="v0 = ''\nfor v1 in v2.split():\n    v3 = ''\n    for v4 in v1:\n        v3 = v4 + v3\n    if v0:\n        v0 = v0 + ' '\n    v0 = v0 + v3\nreturn v0", despues="return ' '.join(v2.strip()[::-1].split()[::-1])")


def aprendida_317ecb(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_109`; aceleró `invertir_cada_palabra` 3.96×.'
    return _M_aprendida_317ecb.aplicar(fn)

_M_aprendida_0a58a9 = Molecula(antes="v0 = v1.split()\nv2 = list(range(len(v0)))\nfor v3 in range(len(v2)):\n    for v4 in range(len(v2) - 1 - v3):\n        if len(v0[v2[v4]]) < len(v0[v2[v4 + 1]]):\n            v2[v4], v2[v4 + 1] = (v2[v4 + 1], v2[v4])\nreturn v0[v2[0]] if v2 else ''", despues="return max(v1.split(), key=len) if v1.split() else ''")


def aprendida_0a58a9(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_110`; simplificó `palabra_mas_larga` (complejidad 11->2) sin hacerla más lenta (1.12×).'
    return _M_aprendida_0a58a9.aplicar(fn)

_M_aprendida_42b457 = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = 0\nv2 = 0\nwhile v2 < len(v3):\n    v4 = True\n    for v5 in range(len(v0)):\n        if v2 + v5 >= len(v3) or v3[v2 + v5] != v0[v5]:\n            v4 = False\n            break\n    if v4:\n        v1 = v1 + 1\n        v2 = v2 + len(v0)\n    else:\n        v2 = v2 + 1\nreturn v1', despues='return v3.count(v0) if v0 else 0')


def aprendida_42b457(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_111`; aceleró `contar_subcadenas` 11.34×.'
    return _M_aprendida_42b457.aplicar(fn)

_M_aprendida_aa02ca = Molecula(antes="if len(v0) == 0:\n    return 0\nv1 = []\nv2 = ''\nfor v3 in range(len(v4)):\n    if v4[v3].isspace():\n        if v2 != '':\n            v1.append(v2)\n            v2 = ''\n    else:\n        v2 = v2 + v4[v3]\nif v2 != '':\n    v1.append(v2)\nv5 = 0\nfor v6 in range(len(v1)):\n    if v1[v6] == v0:\n        v5 = v5 + 1\nreturn v5", despues='return v4.split().count(v0)')


def aprendida_aa02ca(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_112`; aceleró `contar_ocurrencias_palabra` 5.59×.'
    return _M_aprendida_aa02ca.aplicar(fn)

_M_aprendida_36e8fa = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0.append(v2[v1])\nv3 = {}\nfor v4 in range(len(v0)):\n    v5 = 0\n    for v6 in range(len(v2)):\n        if v2[v6] == v0[v4]:\n            v5 = v5 + 1\n    v3[v0[v4]] = v5\nreturn v3', despues="return dict(__import__('collections').Counter(v2))")


def aprendida_36e8fa(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_113`; aceleró `frecuencia_caracteres` 6.09×.'
    return _M_aprendida_36e8fa.aplicar(fn)

_M_aprendida_11ee00 = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = []\nfor v5 in range(len(v0)):\n    if v0[v5] not in v4:\n        v4.append(v0[v5])\nv6 = {}\nfor v7 in range(len(v4)):\n    v8 = 0\n    for v9 in range(len(v0)):\n        if v0[v9] == v4[v7]:\n            v8 = v8 + 1\n    v6[v4[v7]] = v8\nreturn v6", despues="return dict(__import__('collections').Counter(v3.split()))")


def aprendida_11ee00(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_114`; aceleró `frecuencia_palabras` 3.52×.'
    return _M_aprendida_11ee00.aplicar(fn)

_M_aprendida_e115e1 = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = ''\nfor v2 in range(len(v0)):\n    v4 = v4 + v0[v2][0].upper()\nreturn v4", despues="return ''.join((v5[0] for v5 in v3.strip().upper().split()))")


def aprendida_e115e1(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_116`; aceleró `siglas` 5.36×.'
    return _M_aprendida_e115e1.aplicar(fn)

_M_aprendida_41f9b7 = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = ''\nfor v2 in range(len(v0) - 1, -1, -1):\n    if v2 < len(v0) - 1:\n        v4 = v4 + ' '\n    v4 = v4 + v0[v2]\nreturn v4", despues="return ' '.join(v3.split()[::-1])")


def aprendida_41f9b7(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_117`; aceleró `invertir_orden_palabras` 6.01×.'
    return _M_aprendida_41f9b7.aplicar(fn)

_M_aprendida_ea7258 = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = ''\nfor v2 in range(len(v0)):\n    v5 = v0[v2]\n    v6 = ''\n    for v7 in range(len(v5)):\n        v8 = v5[v7]\n        if v7 == 0:\n            v6 = v6 + v8.upper()\n        else:\n            v6 = v6 + v8.lower()\n    if v2 > 0:\n        v4 = v4 + ' '\n    v4 = v4 + v6\nreturn v4", despues="return ' '.join((v9.capitalize() for v9 in v3.strip().strip().split()))")


def aprendida_ea7258(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_118`; aceleró `capitalizar_palabras` 7.46×.'
    return _M_aprendida_ea7258.aplicar(fn)

_M_aprendida_d9dfaf = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = v2[v1]\n    if v3 not in v0:\n        v0.append(v3)\nv4 = []\nfor v1 in range(len(v5)):\n    v3 = v5[v1]\n    if v3 not in v4:\n        v4.append(v3)\nfor v1 in range(len(v0)):\n    v6 = 0\n    for v7 in range(len(v2)):\n        if v2[v7] == v0[v1]:\n            v6 = v6 + 1\n    v8 = 0\n    for v7 in range(len(v5)):\n        if v5[v7] == v0[v1]:\n            v8 = v8 + 1\n    if v6 != v8:\n        return False\nfor v1 in range(len(v4)):\n    v8 = 0\n    for v7 in range(len(v5)):\n        if v5[v7] == v4[v1]:\n            v8 = v8 + 1\n    v6 = 0\n    for v7 in range(len(v2)):\n        if v2[v7] == v4[v1]:\n            v6 = v6 + 1\n    if v6 != v8:\n        return False\nreturn True', despues='return sorted(v2) == sorted(v5)')


def aprendida_d9dfaf(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_119`; aceleró `es_anagrama_frecuencial` 4.54×.'
    return _M_aprendida_d9dfaf.aplicar(fn)

_M_aprendida_7e911e = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)', despues='v0 = list(list(dict.fromkeys(v2)))')


def aprendida_7e911e(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_122`; simplificó `ordenar_por_frecuencia` (complejidad 15->10) sin hacerla más lenta (1.04×).'
    return _M_aprendida_7e911e.aplicar(fn)

_M_aprendida_917f4f = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)', despues='v0 = list(dict.fromkeys(list(v2)))')


def aprendida_917f4f(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_129`; simplificó `segundo_mayor` (complejidad 17->12) sin hacerla más lenta (1.11×).'
    return _M_aprendida_917f4f.aplicar(fn)

_M_aprendida_5b8432 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 += v1', despues='v0 = sum(list(list(v2)))')


def aprendida_5b8432(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_131`; aceleró `prefijo_menor_que_sufijo` 1.83×.'
    return _M_aprendida_5b8432.aplicar(fn)

_M_aprendida_e29d8f = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)', despues='v0 = list(list(v2))')


def aprendida_e29d8f(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_135`; simplificó `k_mayor_con_pila` (complejidad 21->19) sin hacerla más lenta (1.06×).'
    return _M_aprendida_e29d8f.aplicar(fn)

_M_aprendida_c10bcf = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)', despues='v0 = v2[::-1][::-1]', condiciones=(('v0', 'uso:compara', False), ('v2', 'uso:indice', False)))


def aprendida_c10bcf(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_136`; simplificó `suma_k_menores` (complejidad 20->18) sin hacerla más lenta (0.99×).'
    return _M_aprendida_c10bcf.aplicar(fn)

_M_aprendida_fef80a = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)', despues='v0 = list(v2)')


def aprendida_fef80a(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_137`; simplificó `topk_mayores` (complejidad 15->13) sin hacerla más lenta (1.87×).'
    return _M_aprendida_fef80a.aplicar(fn)

_M_aprendida_c9c8ae = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)', despues='v0 = list(dict.fromkeys(list(dict.fromkeys(v2))))')


def aprendida_c9c8ae(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_149`; simplificó `deduplicar` (complejidad 6->1) sin hacerla más lenta (1.44×).'
    return _M_aprendida_c9c8ae.aplicar(fn)

_M_aprendida_e8e701 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 += v1', despues='v0 = sum(list(v2))')


def aprendida_e8e701(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_163`; simplificó `indice_de_corte_con_suma_igual_en_dos_mitades` (complejidad 13->11) sin hacerla más lenta (1.03×).'
    return _M_aprendida_e8e701.aplicar(fn)

_M_aprendida_4cdbe8 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 += v1', despues='v0 = sum(v2)')


def aprendida_4cdbe8(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_164`; simplificó `prefijo_menor_que_sufijo` (complejidad 13->11) sin hacerla más lenta (1.27×).'
    return _M_aprendida_4cdbe8.aplicar(fn)

_M_aprendida_742839 = Molecula(antes='v0 = {}\nfor v1 in v2:\n    if v1 in v0:\n        v0[v1] = v0[v1] + 1\n    else:\n        v0[v1] = 1', despues="v0 = dict(__import__('collections').Counter(v2))")


def aprendida_742839(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_165`; simplificó `min_ventana_con_todos` (complejidad 50->44) sin hacerla más lenta (1.04×).'
    return _M_aprendida_742839.aplicar(fn)

_M_aprendida_96fb46 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if isinstance(v1, list):\n        v0 = v0 + v1\n    else:\n        v0 = v0 + [v1]\nreturn v0', despues='return list(v2)')


def aprendida_96fb46(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_200`; aceleró `aplanar` 1.89×.'
    return _M_aprendida_96fb46.aplicar(fn)

_M_aprendida_1eab8a = Molecula(antes='if not v0:\n    return []\nv1 = []\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(len(v0)):\n        if v4 == v2:\n            v3 += v0[v4]\n    v1.append(v3)\nreturn v1', despues='return list(v0)')


def aprendida_1eab8a(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_201`; aceleró `prefix_sum_single` 2.68×.'
    return _M_aprendida_1eab8a.aplicar(fn)

_M_aprendida_891254 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + v1', despues='v0 = sum(list(v2)[::-1])')


def aprendida_891254(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_204`; simplificó `racha_mas_larga_de_valores_sobre_la_media` (complejidad 22->19) sin hacerla más lenta (0.97×).'
    return _M_aprendida_891254.aplicar(fn)

_M_aprendida_91eabe = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + 1', despues='v0 = len(v2)')


def aprendida_91eabe(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_212`; simplificó `primera_palabra_que_reparte_pares` (complejidad 22->19) sin hacerla más lenta (1.21×).'
    return _M_aprendida_91eabe.aplicar(fn)

_M_aprendida_1ad9bd = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v2.count(v1) == 1 and v1 not in v0:\n        v0.append(v1)', despues="v0 = [v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 == 1]")


def aprendida_1ad9bd(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_215`; aceleró `elementos_unicos_de_union` 5.01×.'
    return _M_aprendida_1ad9bd.aplicar(fn)

_M_aprendida_c7fcd9 = Molecula(antes="v0 = ''\nfor v1 in v2:\n    v0 += v1", despues="v0 = ''.join(v2)")


def aprendida_c7fcd9(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_216`; simplificó `espejo_conjunta` (complejidad 12->10) sin hacerla más lenta (1.18×).'
    return _M_aprendida_c7fcd9.aplicar(fn)

_M_aprendida_d6896b = Molecula(antes="v0 = ''\nfor v1 in v2:\n    v0 = v0 + v1", despues="v0 = ''.join(v2)")


def aprendida_d6896b(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_217`; simplificó `es_palindromo_entero` (complejidad 5->3) sin hacerla más lenta (1.11×).'
    return _M_aprendida_d6896b.aplicar(fn)

_M_aprendida_e31e94 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + v1', despues='v0 = sum(v2[::-1][::-1])')


def aprendida_e31e94(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_218`; simplificó `bloques_de_repetidos` (complejidad 16->12) sin hacerla más lenta (1.03×).'
    return _M_aprendida_e31e94.aplicar(fn)

_M_aprendida_73b5bf = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + v1', despues='v0 = sum(v2)')


def aprendida_73b5bf(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_219`; aceleró `bloques_de_repetidos` 1.96×.'
    return _M_aprendida_73b5bf.aplicar(fn)

_M_aprendida_dc33e3 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0.append(v2[v1])', despues='v0 = list(list(dict.fromkeys(v2)))')


def aprendida_dc33e3(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_221`; simplificó `contar_distintos` (complejidad 6->1) sin hacerla más lenta (1.41×).'
    return _M_aprendida_dc33e3.aplicar(fn)

_M_aprendida_d4962e = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v2[v1].isalpha():\n        v0 = v0 + v2[v1].lower()", despues="v0 = ''.join((v3 for v3 in v2.lower().strip() if v3.isalpha()))")


def aprendida_d4962e(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_222`; simplificó `es_pangrama` (complejidad 19->14) sin hacerla más lenta (1.27×).'
    return _M_aprendida_d4962e.aplicar(fn)

_M_aprendida_b373b9 = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    v0 = v0 + v2[v1]", despues="v0 = ''.join(v2)")


def aprendida_b373b9(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_224`; aceleró `diferencia_letras` 1.64×.'
    return _M_aprendida_b373b9.aplicar(fn)

_M_aprendida_afa2ea = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0.append(v2[v1])', despues='v0 = list(dict.fromkeys(list(v2)))')


def aprendida_afa2ea(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_211`; aceleró `contar_distintos` 1.8×.'
    return _M_aprendida_afa2ea.aplicar(fn)

_M_aprendida_2c7bb1 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0.append(v2[v1])', despues='v0 = list(dict.fromkeys(list(dict.fromkeys(v2))))')


def aprendida_2c7bb1(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_219`; aceleró `contar_distintos` 2.6×.'
    return _M_aprendida_2c7bb1.aplicar(fn)

_M_aprendida_16cd20 = Molecula(antes='v0 = {}\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0[v2[v1]] = v2.count(v2[v1])', despues="v0 = dict(__import__('collections').Counter(v2))")


def aprendida_16cd20(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_227`; aceleró `agrupar_por_letra_mas_frecuente` 3.7×.'
    return _M_aprendida_16cd20.aplicar(fn)

_M_aprendida_ea5559 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v0.append(v2[v1])', despues='v0 = list(v2)')


def aprendida_ea5559(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_230`; simplificó `mediana_de_union_ordenada` (complejidad 16->14) sin hacerla más lenta (1.01×).'
    return _M_aprendida_ea5559.aplicar(fn)

_M_aprendida_3a3f7f = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0 and v2.count(v2[v1]) == 1:\n        v0.append(v2[v1])', despues="v0 = [v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 == 1]")


def aprendida_3a3f7f(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_233`; simplificó `frecuencia_minima_no_repetida` (complejidad 14->8) sin hacerla más lenta (0.96×).'
    return _M_aprendida_3a3f7f.aplicar(fn)

_M_aprendida_afc20a = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1, len(v2)):\n        if v2[v4] == v2[v1]:\n            v3 += 1\n        else:\n            break\n    if v3 > v0:\n        v0 = v3', despues='v0 = v5 = 0\nv6 = None\nfor v7 in v2:\n    v5 = v5 + 1 if v6 is not None and v7 == v6 else 1\n    v0 = max(v0, v5)\n    v6 = v7')


def aprendida_afc20a(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_244`; aceleró `racha_mas_larga` 3.02×.'
    return _M_aprendida_afc20a.aplicar(fn)

_M_aprendida_f39639 = Molecula(antes='if not v0:\n    return 0\nv1 = v0[0]\nfor v2 in range(len(v0)):\n    for v3 in range(v2, len(v0)):\n        v4 = sum(v0[v2:v3 + 1])\n        if v4 > v1:\n            v1 = v4\nreturn v1', despues="v1 = float('-inf')\nv5 = 0\nfor v6 in v0:\n    v5 = max(v6, v5 + v6)\n    v1 = max(v1, v5)\nreturn v1 if v0 else 0")


def aprendida_f39639(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_245`; aceleró `suma_maxima_contigua` 56.64×.'
    return _M_aprendida_f39639.aplicar(fn)

_M_aprendida_b7689c = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1, len(v2)):\n        v4 = 0\n        for v5 in range(v1, v3 + 1):\n            v4 = v4 + v2[v5]\n        if v4 > v0:\n            v0 = v4\nreturn v0', despues="v0 = float('-inf')\nv6 = 0\nfor v7 in v2:\n    v6 = max(0, v6 + v7)\n    v0 = max(v0, v6)\nreturn max(v0, 0) if v2 else 0")


def aprendida_b7689c(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_247`; aceleró `sublista_maxima` 114.19×.'
    return _M_aprendida_b7689c.aplicar(fn)

_M_aprendida_997086 = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    for v3 in range(v2, len(v0)):\n        v4 = 0\n        for v5 in range(v2, v3 + 1):\n            v4 = v4 + v0[v5]\n        if v4 > v1:\n            v1 = v4\nreturn v1', despues='v6 = 0\nv7 = 0\nfor v8 in v0:\n    v7 = max(0, v7 + v8)\n    v6 = max(v6, v7)\nreturn v6 if v0 else 0')


def aprendida_997086(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_248`; aceleró `mayor_sublistado` 151.05×.'
    return _M_aprendida_997086.aplicar(fn)

_M_aprendida_c256f6 = Molecula(antes='v0 = len(v1)\nfor v2 in range(v0):\n    v3 = 0\n    for v4 in range(v2, v0):\n        v3 += v1[v4]\n        v5 = max(v5, v3)\nreturn v5', despues='v6 = 0\nfor v7 in v1:\n    v6 = max(0, v6 + v7)\n    v5 = max(v5, v6)\nreturn max(v5, 0) if v1 else 0')


def aprendida_c256f6(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_249`; aceleró `mayor_subarray_positivo` 8.04×.'
    return _M_aprendida_c256f6.aplicar(fn)

_M_aprendida_e889fc = Molecula(antes='v0 = len(v1)\nif v0 == 0:\n    return 0\nv2 = v1[0]\nfor v3 in range(v0):\n    v4 = 0\n    for v5 in range(v3, v0):\n        v4 += v1[v5]\n        v2 = max(v2, v4)\nreturn v2', despues="v2 = float('-inf')\nv6 = 0\nfor v7 in v1:\n    v6 = max(v7, v6 + v7)\n    v2 = max(v2, v6)\nreturn v2 if v1 else 0")


def aprendida_e889fc(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_250`; aceleró `max_subarray_suma` 7.77×.'
    return _M_aprendida_e889fc.aplicar(fn)

_M_aprendida_fe0428 = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1):\n    v4 = 0\n    for v5 in range(v3, v1):\n        v4 += v2[v5]\n        v0 = max(v0, v4)\nreturn v0', despues="v0 = float('-inf')\nv6 = 0\nfor v7 in v2:\n    v6 = max(0, v6 + v7)\n    v0 = max(v0, v6)\nreturn max(v0, 0) if v2 else 0")


def aprendida_fe0428(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_251`; aceleró `mayor_subarray_positivo` 8.29×.'
    return _M_aprendida_fe0428.aplicar(fn)

_M_aprendida_e8f941 = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(v2 + 1):\n        if v0[v4] == v0[v2]:\n            v3 = v3 + 1\n        else:\n            v3 = 0\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues='v5 = v3 = 0\nv6 = None\nfor v7 in v0:\n    v3 = v3 + 1 if v6 is not None and v7 == v6 else 1\n    v5 = max(v5, v3)\n    v6 = v7\nreturn v5')


def aprendida_e8f941(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_253`; aceleró `longitud_de_la_mayor_tanda_de_repetidos` 97.09×.'
    return _M_aprendida_e8f941.aplicar(fn)

_M_aprendida_5bed45 = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 1\n    for v4 in range(1, v2 + 1):\n        if v0[v4] > v0[v4 - 1]:\n            v3 = v3 + 1\n        else:\n            v3 = 1\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues='v5 = v3 = 0\nv6 = None\nfor v7 in v0:\n    v3 = v3 + 1 if v6 is not None and v7 > v6 else 1\n    v5 = max(v5, v3)\n    v6 = v7\nreturn v5')


def aprendida_5bed45(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_254`; aceleró `racha_de_valores_crecientes` 7.22×.'
    return _M_aprendida_5bed45.aplicar(fn)

_M_aprendida_ea44a5 = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 1\n    for v4 in range(1, v2 + 1):\n        if v0[v4] < v0[v4 - 1]:\n            v3 = v3 + 1\n        else:\n            v3 = 1\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues='v5 = v3 = 0\nv6 = None\nfor v7 in v0:\n    v3 = v3 + 1 if v6 is not None and v7 < v6 else 1\n    v5 = max(v5, v3)\n    v6 = v7\nreturn v5')


def aprendida_ea44a5(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_255`; aceleró `racha_de_valores_decrecientes` 5.88×.'
    return _M_aprendida_ea44a5.aplicar(fn)

_M_aprendida_90dee9 = Molecula(antes='v0 = []\nv1 = list()\nfor v2 in v3:\n    if v2 not in v1:\n        v0.append(v2)\n        v1.append(v2)\nreturn v0', despues='return list(dict.fromkeys(v3))')


def aprendida_90dee9(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_257`; aceleró `deduplicar_set_a_lista` 1.59×.'
    return _M_aprendida_90dee9.aplicar(fn)

_M_aprendida_a7a33d = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)', despues='v0 = list(reversed(v2))[::-1]')


def aprendida_a7a33d(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_270`; simplificó `suma_k_menores` (complejidad 20->18) sin hacerla más lenta (1.65×).'
    return _M_aprendida_a7a33d.aplicar(fn)

_M_aprendida_b4eae5 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + v1', despues='v0 = sum(v2[::-1])')


def aprendida_b4eae5(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_275`; simplificó `bloques_de_repetidos` (complejidad 16->12) sin hacerla más lenta (1.1×).'
    return _M_aprendida_b4eae5.aplicar(fn)

_M_aprendida_9d71a7 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 += v1', despues='v0 = sum(v2[::-1])')


def aprendida_9d71a7(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_276`; simplificó `indice_de_corte_con_suma_igual_en_dos_mitades` (complejidad 13->11) sin hacerla más lenta (0.99×).'
    return _M_aprendida_9d71a7.aplicar(fn)

_M_aprendida_691969 = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)', despues='v0 = list(reversed(list(reversed(v2))))')


def aprendida_691969(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_283`; simplificó `suma_k_menores` (complejidad 20->18) sin hacerla más lenta (0.98×).'
    return _M_aprendida_691969.aplicar(fn)

_M_aprendida_769191 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if len(v0) == 0 or v0[len(v0) - 1] != v1:\n        v0 = v0 + [v1]\nreturn v0', despues="return [v3 for v3, v4 in __import__('itertools').groupby(v2)]")


def aprendida_769191(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_285`; aceleró `quitar_consecutivos` 1.64×.'
    return _M_aprendida_769191.aplicar(fn)

_M_aprendida_f671b1 = Molecula(antes='if len(v0) == 0:\n    return -1\nfor v1 in range(len(v0)):\n    v2 = True\n    for v3 in range(len(v0)):\n        if v0[v3] > v0[v1]:\n            v2 = False\n            break\n    if v2:\n        v4 = v1\nreturn v4', despues='return len(v0) - 1 - v0[::-1].index(max(v0)) if v0 else -1')


def aprendida_f671b1(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_286`; aceleró `ultimo_maximo` 1.88×.'
    return _M_aprendida_f671b1.aplicar(fn)

_M_aprendida_390045 = Molecula(antes='v0 = {}\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v3 = v1\n        for v4 in range(v1, len(v2)):\n            if v2[v4] == v2[v1]:\n                v3 = v4\n        v0[v2[v1]] = v3\nreturn v0', despues='return {v5: v1 for v1, v5 in enumerate(v2)}')


def aprendida_390045(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_288`; aceleró `agrupar_por_ultima_aparicion` 2.67×.'
    return _M_aprendida_390045.aplicar(fn)

_M_aprendida_d38bef = Molecula(antes='v0 = len(v1)\nv2 = 0\nfor v3 in range(v0):\n    v4 = []\n    for v5 in range(v3, v0):\n        v6 = False\n        for v7 in v4:\n            if v7 == v1[v5]:\n                v6 = True\n                break\n        if v6:\n            break\n        v4.append(v1[v5])\n    v2 = max(v2, len(v4))', despues='v8 = {}\nv9 = v2 = 0\nfor v3, v7 in enumerate(v1):\n    if v7 in v8 and v8[v7] >= v9:\n        v9 = v8[v7] + 1\n    v8[v7] = v3\n    v2 = max(v2, v3 - v9 + 1)')


def aprendida_d38bef(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_289`; aceleró `mejor_ventana_unicos` 9.82×.'
    return _M_aprendida_d38bef.aplicar(fn)

_M_aprendida_b0adeb = Molecula(antes='v0 = 0\nv1 = 0\nfor v2 in range(len(v3)):\n    v4 = []\n    for v5 in range(v1, v2):\n        v4.append(v3[v5])\n    if v3[v2] in v4:\n        while v3[v2] in v4:\n            v4.pop(0)\n            v1 = v1 + 1\n    v4.append(v3[v2])\n    v6 = v2 - v1 + 1\n    if v6 > v0:\n        v0 = v6', despues='v7 = {}\nv8 = v0 = 0\nfor v5, v9 in enumerate(v3):\n    if v9 in v7 and v7[v9] >= v8:\n        v8 = v7[v9] + 1\n    v7[v9] = v5\n    v0 = max(v0, v5 - v8 + 1)')


def aprendida_b0adeb(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_292`; aceleró `mayor_racha_de_unicos_iguales` 4.0×.'
    return _M_aprendida_b0adeb.aplicar(fn)

_M_aprendida_8270a4 = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(v2 + 1):\n        if v0[v4] == v0[v2]:\n            v3 = v3 + 1\n        else:\n            v3 = 0\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues="return max((len(list(v5)) for v6, v5 in __import__('itertools').groupby(v0)), default=0)")


def aprendida_8270a4(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_293`; aceleró `racha_de_iguales_entre_lista` 3.42×.'
    return _M_aprendida_8270a4.aplicar(fn)

_M_aprendida_4fb25b = Molecula(antes='v0 = []\nfor v1 in v2:\n    if len(v0) == 0 or v0[len(v0) - 1] != v1:\n        v0 = v0 + [v1]', despues="v0 = [v3 for v3, v4 in __import__('itertools').groupby(v2)]")


def aprendida_4fb25b(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_295`; aceleró `quitar_consecutivos` 1.55×.'
    return _M_aprendida_4fb25b.aplicar(fn)

_M_aprendida_513763 = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    v3 = False\n    for v4 in range(len(v5)):\n        if v2[v1] == v5[v4]:\n            v3 = True\n            break\n    if not v3:\n        v0 = v0 + v2[v1]\nreturn v0", despues="return ''.join((v6 for v6 in v2 if v6 not in v5))")


def aprendida_513763(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_300`; aceleró `eliminar_caracteres` 11.2×.'
    return _M_aprendida_513763.aplicar(fn)

_M_aprendida_f1e026 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 = v2 + v1[v3]\n    if v2 == v4:\n        return v0\nreturn -1', despues="return next((v0 for v0, v2 in enumerate(__import__('itertools').accumulate(v1)) if v2 == v4), -1)")


def aprendida_f1e026(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_301`; aceleró `primer_nivel_con_suma_igual_a_valor` 4.94×.'
    return _M_aprendida_f1e026.aplicar(fn)

_M_aprendida_582632 = Molecula(antes='if len(v0) == 0:\n    return -1\nfor v1 in range(len(v0) - 1, -1, -1):\n    v2 = 0\n    for v3 in range(v1 + 1):\n        v2 = v2 + v0[v3]\n    if v2 == v4:\n        return v1\nreturn -1', despues="return max((v1 for v1, v2 in enumerate(__import__('itertools').accumulate(v0)) if v2 == v4), default=-1)")


def aprendida_582632(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_289`; aceleró `ultimo_nivel_suma_igual_a_valor` 5.26×.'
    return _M_aprendida_582632.aplicar(fn)

_M_aprendida_e98f3e = Molecula(antes="v0 = len(v1)\nif v0 == 0:\n    return v1\nv2 = v1\nfor v3 in range(1, v0):\n    v4 = ''\n    for v5 in range(v0):\n        v4 = v4 + v1[(v3 + v5) % v0]\n    if v4 < v2:\n        v2 = v4\nreturn v2", despues="return min((v1[v3:] + v1[:v3] for v3 in range(len(v1)))) if v1 else ''")


def aprendida_e98f3e(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_291`; aceleró `rotacion_de_mayor_a_menor` 75.22×.'
    return _M_aprendida_e98f3e.aplicar(fn)

_M_aprendida_a4f1c6 = Molecula(antes="v0 = len(v1)\nif v0 < 2:\n    return v1\nv2 = ''\nv2 = v2 + v1\nv2 = v2 + v1\nv3 = v2[0:v0]\nfor v4 in range(1, len(v1)):\n    v5 = ''\n    for v6 in range(v4, v4 + len(v1)):\n        v5 = v5 + v2[v6]\n    if v5 < v3:\n        v3 = v5\nreturn v3", despues="return min((v1[v4:] + v1[:v4] for v4 in range(len(v1)))) if v1 else ''")


def aprendida_a4f1c6(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_292`; aceleró `rotacion_minima_orden_circulo` 44.02×.'
    return _M_aprendida_a4f1c6.aplicar(fn)

_M_aprendida_f09c96 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    if v2 > v4:\n        return v0\nreturn -1', despues="return next((v0 for v0, v5 in enumerate(__import__('itertools').accumulate(v1)) if v5 > v4), -1)")


def aprendida_f09c96(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_295`; aceleró `primer_indice_con_suma_de_prefijo_mayor` 2.48×.'
    return _M_aprendida_f09c96.aplicar(fn)

_M_aprendida_9dc361 = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in v2:\n        v3 = v3 + v4\n    v5 = 0\n    for v6 in range(v1, len(v2)):\n        v7 = 0\n        for v4 in v2:\n            v7 = v7 + v4\n        if v2[v6] * len(v2) > v7:\n            v5 = v5 + 1\n        else:\n            break\n    if v5 > v0:\n        v0 = v5', despues='if not v2:\n    return 0\nv8 = sum(v2) / len(v2)\nv0 = v5 = 0\nfor v9 in v2:\n    v5 = v5 + 1 if v9 > v8 else 0\n    v0 = max(v0, v5)')


def aprendida_9dc361(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_296`; aceleró `racha_mas_larga_de_valores_sobre_la_media` 70.26×.'
    return _M_aprendida_9dc361.aplicar(fn)

_M_aprendida_f35c45 = Molecula(antes='v0 = list(v1)\nv2 = True\nwhile v2:\n    v2 = False\n    for v3 in range(len(v0) - 1):\n        if v0[v3] > v0[v3 + 1]:\n            v4 = v0[v3]\n            v0[v3] = v0[v3 + 1]\n            v0[v3 + 1] = v4\n            v2 = True\nv5 = []\nfor v3 in range(len(v0)):\n    v6 = v0[v3]\n    if len(v6) >= len(v7):\n        v8 = True\n        for v9 in range(len(v7)):\n            if v6[v9] != v7[v9]:\n                v8 = False\n                break\n        if v8:\n            v5.append(v6)\nreturn v5', despues='return sorted((v10 for v10 in v1 if v10.startswith(v7)))')


def aprendida_f35c45(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_298`; aceleró `palabras_con_prefijo` 8.76×.'
    return _M_aprendida_f35c45.aplicar(fn)

_M_aprendida_36cc65 = Molecula(antes='if len(v0) == 0:\n    return {}\nv1 = {}\nv2 = []\nfor v3 in range(len(v4)):\n    v5 = v4[v3]\n    if v5 not in v2:\n        v2.append(v5)\n        v6 = 0\n        v7 = 0\n        while v7 <= len(v5) - len(v0):\n            if v5[v7:v7 + len(v0)] == v0:\n                v6 += len(v0)\n                v7 += len(v0)\n            else:\n                v7 += 1\n        if v6 > 0:\n            v1[v5] = v6\nreturn v1', despues='return {v8: v8.count(v0) * len(v0) for v8 in dict.fromkeys(v4) if v0 in v8} if v0 else {}')


def aprendida_36cc65(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_303`; aceleró `agrupar_por_palabras_que_contienen` 3.66×.'
    return _M_aprendida_36cc65.aplicar(fn)

_M_aprendida_39e3d4 = Molecula(antes='v0 = {}\nv1 = []\nfor v2 in range(len(v3)):\n    v4 = v3[v2]\n    if v4 not in v1:\n        v1.append(v4)\n        v5 = []\n        for v6 in range(len(v4)):\n            if v4[v6].isalpha():\n                v5.append(v4[v6].lower())\n        v7 = []\n        for v6 in range(len(v5)):\n            if v5.count(v5[v6]) > 1 and v5[v6] not in v7:\n                v7.append(v5[v6])\n        if len(v7) > 0:\n            v0[v4] = len(v7)\nreturn v0', despues="return {v8: v9 for v8 in dict.fromkeys(v3) for v9 in [sum((v10 > 1 for v10 in __import__('collections').Counter((v11.lower() for v11 in v8 if v11.isalpha())).values()))] if v9}")


def aprendida_39e3d4(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_305`; aceleró `agrupar_por_letras_repetidas` 4.49×.'
    return _M_aprendida_39e3d4.aplicar(fn)

_M_aprendida_7a0905 = Molecula(antes='v0 = 0\nv1 = 0\nfor v2 in range(len(v3)):\n    v4 = False\n    for v5 in range(len(v3[v2])):\n        for v6 in range(v5 + 1, len(v3[v2])):\n            if v3[v2][v5] == v3[v2][v6]:\n                v4 = True\n    if v4:\n        v0 += 1\n    else:\n        v1 += 1\nreturn {True: v0, False: v1}', despues='return {True: sum((len(v7) != len(set(v7)) for v7 in v3)), False: len(v3) - sum((len(v7) != len(set(v7)) for v7 in v3))}')


def aprendida_7a0905(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_306`; aceleró `agrupar_por_palabras_con_repetida` 32.08×.'
    return _M_aprendida_7a0905.aplicar(fn)

_M_aprendida_202a15 = Molecula(antes="v0 = []\nfor v1 in range(len(v2) - 1):\n    v3 = 0\n    v3 = v3 + v2[v1]\n    v3 = v3 + v2[v1 + 1]\n    v0 = v0 + [str(v3)]\nv4 = ''\nfor v1 in range(len(v0)):\n    if v1 > 0:\n        v4 = v4 + '; '\n    v4 = v4 + v0[v1]\nreturn v4", despues="return '; '.join((f'{sum(v2[v1:v1 + 2])}' for v1 in range(len(v2) - 1)))")


def aprendida_202a15(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_307`; simplificó `unir_ventana_medias` (complejidad 8->1) sin hacerla más lenta (1.35×).'
    return _M_aprendida_202a15.aplicar(fn)

_M_aprendida_e3c35c = Molecula(antes="v0 = len(v1)\nif v0 < 3:\n    return ''\nv2 = ''\nfor v3 in range(v0 - 2):\n    v4 = 0\n    for v5 in range(3):\n        v4 = v4 + v1[v3 + v5]\n    v6 = v4 / 3\n    v7 = f'{v6:.2f}'\n    if v2 == '':\n        v2 = v7\n    else:\n        v2 = v2 + '; ' + v7\nreturn v2", despues="return '; '.join((f'{sum(v1[v3:v3 + 3]) / 3:.2f}' for v3 in range(len(v1) - 2)))")


def aprendida_e3c35c(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_308`; simplificó `media_de_ventanas` (complejidad 12->1) sin hacerla más lenta (1.29×).'
    return _M_aprendida_e3c35c.aplicar(fn)

_M_aprendida_0a4012 = Molecula(antes="if len(v0) < len(v1):\n    v2 = len(v0)\nelse:\n    v2 = len(v1)\nv3: list[str] = []\nfor v4 in range(v2):\n    v3.append(f'{v0[v4]}:{v1[v4]}')\nfor v4 in range(v2, len(v0)):\n    v3.append(str(v0[v4]))\nfor v4 in range(v2, len(v1)):\n    v3.append(v1[v4])\nv5 = ''\nfor v4 in range(len(v3)):\n    if v4 > 0:\n        v5 += v6\n    v5 += v3[v4]\nreturn v5", despues="return v6.join([f'{v7}:{v8}' for v7, v8 in zip(v0, v1)] + [str(v7) for v7 in v0[len(v1):]] + v1[len(v0):])")


def aprendida_0a4012(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_309`; aceleró `intercalar_enteros_y_palabras` 1.68×.'
    return _M_aprendida_0a4012.aplicar(fn)

_M_aprendida_c7fb9c = Molecula(antes='v0 = []\nfor v1 in v2:\n    if len(v0) > 0:\n        v3 = 0\n        for v4 in v0:\n            v3 = v3 + v4\n        if v1 == v2[len(v2) - len(v0) - v3]:\n            v0[len(v0) - 1] = v0[len(v0) - 1] + 1\n        else:\n            v0.append(1)\n    else:\n        v0.append(1)\nreturn v0', despues='v4 = []\nfor v5, v6 in enumerate(v2):\n    if v4 and v6 == v2[len(v2) - v5 - len(v4)]:\n        v4[-1] += 1\n    else:\n        v4.append(1)\nreturn v4')


def aprendida_c7fb9c(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_311`; aceleró `bloques_de_repetidos` 2.5×.'
    return _M_aprendida_c7fb9c.aplicar(fn)

_M_aprendida_6a2366 = Molecula(antes="v0, v1 = (len(v2), len(v3))\nif v0 == 0 or v1 == 0 or v0 != v1:\n    return 0\nv4 = []\nfor v5 in range(v0):\n    v6 = ''\n    for v7 in range(v0):\n        v6 = v6 + v2[(v5 + v7) % v0]\n    v4.append(v6)\nv8 = 0\nfor v7 in range(v1):\n    v9 = ''\n    for v10 in range(v1):\n        v9 = v9 + v3[(v7 + v10) % v1]\n    for v11 in v4:\n        if v11 == v9:\n            v8 += 1\n            break\nreturn v8", despues='return sum((1 for v7 in range(len(v3)) if v3[v7:] + v3[:v7] in v2 + v2)) if len(v2) == len(v3) else 0')


def aprendida_6a2366(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_312`; aceleró `rotaciones_comunes_de_dos` 34.84×.'
    return _M_aprendida_6a2366.aplicar(fn)

_M_aprendida_49e36f = Molecula(antes="v0 = ''\nfor v1 in v2:\n    v0 += v1\nfor v1 in v3:\n    v0 += v1\nv4 = ''\nfor v5 in range(len(v0) - 1, -1, -1):\n    v4 += v0[v5]\nfor v5 in range(len(v0)):\n    if v0[v5] != v4[v5]:\n        return False\nreturn True", despues='return v2 + v3 == (v2 + v3)[::-1]')


def aprendida_49e36f(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_315`; aceleró `espejo_conjunta` 10.12×.'
    return _M_aprendida_49e36f.aplicar(fn)

_M_aprendida_5c24df = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + 1', despues='v0 = len(v2[::-1])')


def aprendida_5c24df(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_320`; simplificó `primera_palabra_que_reparte_pares` (complejidad 22->19) sin hacerla más lenta (1.28×).'
    return _M_aprendida_5c24df.aplicar(fn)

_M_aprendida_ba9641 = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v0.append(v2[v1])', despues='v0 = list(reversed(v2))[::-1]')


def aprendida_ba9641(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_326`; simplificó `mediana_de_union_ordenada` (complejidad 16->14) sin hacerla más lenta (0.98×).'
    return _M_aprendida_ba9641.aplicar(fn)

_M_aprendida_1e5ab1h = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + '\\t'\n    v0 = v0 + v2[v1]\nreturn v0", despues="return '\\t'.join(v2)", huecos=True)


def aprendida_1e5ab1h(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `construir_cadena_con_tabulaciones`; aceleró `alternar_dos_listas` 1.58×.'
    return _M_aprendida_1e5ab1h.aplicar(fn)

_M_aprendida_a51306 = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)', despues='v0 = list([v3 for v4, v3 in enumerate(v2) if v3 not in v2[:v4]])')


def aprendida_a51306(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_331`; aceleró `k_mayores_distintos` 1.76×.'
    return _M_aprendida_a51306.aplicar(fn)

_M_aprendida_a7dd0eh = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + '\\n'\n    v0 = v0 + v2[v1]\nreturn v0", despues="return '\\n'.join(v2)", huecos=True)


def aprendida_a7dd0eh(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `construir_cadena_con_saltos`; simplificó `unir_ventana_medias` (complejidad 8->3) sin hacerla más lenta (1.31×).'
    return _M_aprendida_a7dd0eh.aplicar(fn)

_M_aprendida_7e0db6h = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + ' - '\n    v0 = v0 + v2[v1]\nreturn v0", despues="return ' - '.join(v2)", huecos=True)


def aprendida_7e0db6h(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `construir_cadena_con_guiones_espacio`; simplificó `unir_ventana_medias` (complejidad 8->3) sin hacerla más lenta (1.26×).'
    return _M_aprendida_7e0db6h.aplicar(fn)

_M_aprendida_21a2d6h = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + ' / '\n    v0 = v0 + v2[v1]\nreturn v0", despues="return ' / '.join(v2)", huecos=True)


def aprendida_21a2d6h(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `construir_cadena_con_barras_espacio`; simplificó `unir_ventana_medias` (complejidad 8->3) sin hacerla más lenta (1.32×).'
    return _M_aprendida_21a2d6h.aplicar(fn)

_M_aprendida_cdae6ah = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + ' * '\n    v0 = v0 + v2[v1]\nreturn v0", despues="return ' * '.join(v2)", huecos=True)


def aprendida_cdae6ah(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `construir_cadena_con_asteriscos_espacio`; simplificó `unir_ventana_medias` (complejidad 8->3) sin hacerla más lenta (1.31×).'
    return _M_aprendida_cdae6ah.aplicar(fn)

_M_aprendida_3b19a9 = Molecula(antes='v0 = {}\nfor v1 in v2:\n    if v1 not in v0:\n        v0[v1] = v2.count(v1)\nreturn v0', despues='return {v1: v2.count(v1) for v1 in v2}')


def aprendida_3b19a9(fn) -> bool:
    'Nació el 2026-12-17 de una idea rechazada en `frecuencias`; simplificó `contar_palabras` (complejidad 6->1) sin hacerla más lenta (1.0×).'
    return _M_aprendida_3b19a9.aplicar(fn)

_M_aprendida_c5a96b = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0 + 1, len(v1)):\n        if v1[v0] > v1[v2]:\n            v3 += 1', despues='for v0 in range(len(v1)):\n    v3 += len([v4 for v4 in v1[v0 + 1:] if v4 < v1[v0]])')


def aprendida_c5a96b(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `contar_inversiones`; simplificó `inversiones_ordenacion` (complejidad 12->5) sin hacerla más lenta (0.98×).'
    return _M_aprendida_c5a96b.aplicar(fn)

_M_aprendida_8e82fc = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = v2[v1]\n    v4 = False\n    for v5 in range(len(v0)):\n        if v0[v5] == v3:\n            v4 = True\n            break\n    if not v4:\n        v0.append(v3)', despues='v0 = list(dict.fromkeys(v2))')


def aprendida_8e82fc(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `conteo_caracteres_distintos`; simplificó `palabra_con_mas_caracteres_distintos` (complejidad 38->25) sin hacerla más lenta (1.03×).'
    return _M_aprendida_8e82fc.aplicar(fn)

_M_aprendida_264b78 = Molecula(antes='for v0 in v1:\n    v2 = False\n    for v3 in v4:\n        if v0 == v3:\n            v2 = True\n            break\n    if not v2:\n        v4.append(v0)', despues='v5 = set()\nfor v0 in v1:\n    if v0 not in v5:\n        v6 = v0\n        v4.append(v6)\n        v5.add(v6)')


def aprendida_264b78(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `fusionar_sin_repetir_dentro_de_cada_una`; simplificó `longitud_de_union_sin_repetir` (complejidad 27->19) sin hacerla más lenta (1.2×).'
    return _M_aprendida_264b78.aplicar(fn)

_M_aprendida_e8deb7 = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1, len(v2)):\n        if v2[v4] == v4:\n            v3 = v3 + 1\n        else:\n            break\n    if v3 > v0:\n        v0 = v3\nreturn v0', despues='v5 = 0\nv6 = 0\nfor v1, v7 in enumerate(v2):\n    if v7 == v1:\n        v6 += 1\n        v5 = max(v5, v6)\n    else:\n        v6 = 0\nreturn v5')


def aprendida_e8deb7(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `racha_mas_larga_de_valores_iguales_a_posicion`; aceleró `racha_mas_larga_de_valores_iguales_a_su_indice` 1.5×.'
    return _M_aprendida_e8deb7.aplicar(fn)

_M_aprendida_d1d80d = Molecula(antes='v0 = []\nfor v1 in v2:\n    if isinstance(v1, list):\n        v0 = v0 + v1\n    else:\n        v0 = v0 + [v1]', despues='v0 = list(v2)')


def aprendida_d1d80d(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_185`; aceleró `aplanar` 1.77×.'
    return _M_aprendida_d1d80d.aplicar(fn)

_M_aprendida_df263d = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v0 += v2[v1]', despues='v0 = sum(v2)')


def aprendida_df263d(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_232`; simplificó `prefix_sum_prefix_sum` (complejidad 12->10) sin hacerla más lenta (1.05×).'
    return _M_aprendida_df263d.aplicar(fn)

_M_aprendida_c5a96bh = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0 + 1, len(v1)):\n        if v1[v0] > v1[v2]:\n            v3 += 1', despues='for v0 in range(len(v1)):\n    v3 += len([v4 for v4 in v1[v0 + 1:] if v4 < v1[v0]])', huecos=True)


def aprendida_c5a96bh(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `contar_inversiones`; aceleró `inversiones_ordenacion` 1.54×.'
    return _M_aprendida_c5a96bh.aplicar(fn)

_M_aprendida_b015b1h = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0 + 1, len(v1)):\n        if v1[v0] > v1[v2]:\n            v3 += 1', despues='for v0 in range(len(v1)):\n    v3 += len([v2 for v2 in range(v0 + 1, len(v1)) if v1[v0] > v1[v2]])', huecos=True)


def aprendida_b015b1h(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `contar_inversiones`; simplificó `inversiones_ordenacion` (complejidad 12->5) sin hacerla más lenta (0.99×).'
    return _M_aprendida_b015b1h.aplicar(fn)

_M_aprendida_c4aff3h = Molecula(antes="v0 = str(abs(v1))\nv2 = ''\nfor v3 in range(len(v0) - 1, -1, -1):\n    v2 = v2 + v0[v3]\nv3 = 0\nwhile v3 < len(v2):\n    if v2[v3] == '0':\n        v3 = v3 + 1\n    else:\n        break\nv4 = v2[v3:]\nif v4 == '':\n    return 0\nreturn int(v4)", despues="if v1 == 0:\n    return 0\nv0 = str(abs(v1))\nv2 = v0[::-1]\nv3 = 0\nwhile v3 < len(v2) and v2[v3] == '0':\n    v3 = v3 + 1\nreturn int(v2[v3:])", huecos=True)


def aprendida_c4aff3h(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `invertir_digitos`; simplificó `numero_de_digitos_invertidos` (complejidad 12->6) sin hacerla más lenta (1.44×).'
    return _M_aprendida_c4aff3h.aplicar(fn)

_M_aprendida_264b78h = Molecula(antes='for v0 in v1:\n    v2 = False\n    for v3 in v4:\n        if v0 == v3:\n            v2 = True\n            break\n    if not v2:\n        v4.append(v0)', despues='v5 = set()\nfor v0 in v1:\n    if v0 not in v5:\n        v6 = v0\n        v4.append(v6)\n        v5.add(v6)', huecos=True)


def aprendida_264b78h(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `fusionar_sin_repetir_dentro_de_cada_una`; aceleró `longitud_de_union_sin_repetir` 2.04×.'
    return _M_aprendida_264b78h.aplicar(fn)

_M_aprendida_4cceafh = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(len(v1) - 1):\n        if v1[v2] > v1[v2 + 1]:\n            v3 = v1[v2]\n            v1[v2] = v1[v2 + 1]\n            v1[v2 + 1] = v3', despues='v1.sort()', huecos=True)


def aprendida_4cceafh(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `diferencia_de_multisets`; aceleró `comunes_estables_tras_ordenar_ambas` 1.74×.'
    return _M_aprendida_4cceafh.aplicar(fn)

_M_aprendida_15d30ch = Molecula(antes='for v0 in range(len(v1)):\n    v2 = []\n    for v3 in range(v4, v0):\n        v2.append(v1[v3])\n    if v1[v0] in v2:\n        while v1[v0] in v2:\n            v2.pop(0)\n            v4 = v4 + 1\n    v2.append(v1[v0])\n    v5 = v0 - v4 + 1\n    if v5 > v6:\n        v6 = v5\n        v7 = v4', despues='for v0 in range(len(v1)):\n    v2 = [v1[v3] for v3 in range(v4, v0)]\n    if v1[v0] in v2:\n        while v1[v0] in v2:\n            v2.pop(0)\n            v4 += 1\n    v2.append(v1[v0])\n    v5 = v0 - v4 + 1\n    if v5 > v6:\n        v6 = v5\n        v7 = v4', huecos=True)


def aprendida_15d30ch(fn) -> bool:
    'Nació el 2026-12-17 de una mejora adoptada en `sublista_de_unicos_mas_larga_palabras`; simplificó `sublista_de_unicos_mas_larga` (complejidad 16->13) sin hacerla más lenta (1.42×).'
    return _M_aprendida_15d30ch.aplicar(fn)

_M_aprendida_31eab0h = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + ' : '\n    v0 = v0 + v2[v1]\nreturn v0", despues="return ' : '.join(v2)", huecos=True)


def aprendida_31eab0h(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `construir_cadena_con_dos_puntos_espacio`; simplificó `unir_ventana_medias` (complejidad 8->3) sin hacerla más lenta (1.74×).'
    return _M_aprendida_31eab0h.aplicar(fn)

_M_aprendida_0f29a9h = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + ' ; '\n    v0 = v0 + v2[v1]\nreturn v0", despues="return ' ; '.join(v2)", huecos=True)


def aprendida_0f29a9h(fn) -> bool:
    'Nació el 2026-12-17 de una par de la fábrica en `construir_cadena_con_punto_coma_espacio`; aceleró `dos_punteras` 1.8×.'
    return _M_aprendida_0f29a9h.aplicar(fn)

_M_aprendida_91c277h = Molecula(antes='v0 = 0\nv1 = []\nfor v2 in v3:\n    if v2 in v1:\n        v0 += 1\n    v1.append(v2)\nreturn v0', despues="return sum((1 * (v4 - 1) for v4 in __import__('collections').Counter(v3).values()))", huecos=True)


def aprendida_91c277h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_1`; simplificó `contar_repetidos` (complejidad 6->1) sin hacerla más lenta (1.52×).'
    return _M_aprendida_91c277h.aplicar(fn)

_M_aprendida_60034bh = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(len(v1)):\n        if v0 != v2 and v1[v0] == v1[v2]:\n            return True\nreturn False', despues='return len(set(v1)) < len(v1)', huecos=True)


def aprendida_60034bh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_4`; simplificó `hay_duplicados` (complejidad 11->1) sin hacerla más lenta (1.17×).'
    return _M_aprendida_60034bh.aplicar(fn)

_M_aprendida_cd86a1h = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1 + 1):\n        v3 += v2[v4]\n    v0.append(v3)\nreturn v0', despues="return list(__import__('itertools').accumulate(v2))", huecos=True)


def aprendida_cd86a1h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_47`; aceleró `acumulados` 5.26×.'
    return _M_aprendida_cd86a1h.aplicar(fn)

_M_aprendida_afbe9e = Molecula(antes='v0 = -1\nfor v1 in range(len(v2)):\n    if v2[v1] == v3:\n        v0 = v1\nreturn v0', despues='return len(v2) - 1 - v2[::-1].index(v3) if v3 in v2 else -1')


def aprendida_afbe9e(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_332`; simplificó `ultimo_indice` (complejidad 6->2) sin hacerla más lenta (1.07×).'
    return _M_aprendida_afbe9e.aplicar(fn)

_M_aprendida_6f2419h = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v2.count(v1) == 1:\n        v0.append(v1)\nreturn v0', despues="return [v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 == 1]", huecos=True)


def aprendida_6f2419h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_8`; aceleró `primeros_unicos` 2.64×.'
    return _M_aprendida_6f2419h.aplicar(fn)

_M_aprendida_aae113h = Molecula(antes='v0 = list(v1)\nv2 = len(v0)\nfor v3 in range(v2):\n    for v4 in range(v2 - 1 - v3):\n        if v0[v4] > v0[v4 + 1]:\n            v0[v4], v0[v4 + 1] = (v0[v4 + 1], v0[v4])\nreturn v0', despues='return sorted(v1)', huecos=True)


def aprendida_aae113h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_9`; aceleró `ordenar_burbuja` 6.07×.'
    return _M_aprendida_aae113h.aplicar(fn)

_M_aprendida_f6e262h = Molecula(antes='for v0 in v1:\n    v2 = True\n    for v3 in v1:\n        if v3 > v0:\n            v2 = False\n    if v2:\n        return v0\nreturn None', despues='return sorted(v1)[-1] if v1 else None', huecos=True)


def aprendida_f6e262h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_10`; aceleró `maximo` 2.22×.'
    return _M_aprendida_f6e262h.aplicar(fn)

_M_aprendida_bfdf31h = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v0.append(max(v2[:v1 + 1]))\nreturn v0', despues="return list(__import__('itertools').accumulate(v2, max))", huecos=True)


def aprendida_bfdf31h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_11`; aceleró `maximo_acumulado` 2.69×.'
    return _M_aprendida_bfdf31h.aplicar(fn)

_M_aprendida_6a0024h = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nif len(v0) < 2:\n    return None\nfor v3 in range(len(v0)):\n    for v4 in range(len(v0) - 1 - v3):\n        if v0[v4] > v0[v4 + 1]:\n            v0[v4], v0[v4 + 1] = (v0[v4 + 1], v0[v4])\nreturn v0[-2]', despues='return sorted(sorted(set(v2))[:-1])[-1] if sorted(set(v2))[:-1] else None', huecos=True)


def aprendida_6a0024h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_12`; aceleró `segundo_mayor` 6.3×.'
    return _M_aprendida_6a0024h.aplicar(fn)

_M_aprendida_f4d804h = Molecula(antes='v0 = []\nv1 = 0\nfor v2 in v3:\n    if v2 not in v0 and v3.count(v2) >= 2:\n        v0.append(v2)\n        v1 += 1\nreturn v1', despues="return sum((v4 > 1 for v4 in __import__('collections').Counter(v3).values()))", huecos=True)


def aprendida_f4d804h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_13`; aceleró `repetidos_distintos` 2.98×.'
    return _M_aprendida_f4d804h.aplicar(fn)

_M_aprendida_23b94fh = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = ''\nfor v2 in range(len(v0)):\n    if v2 > 0:\n        v4 = v4 + ' '\n    v4 = v4 + v0[v2]\nreturn v4", despues="return ' '.join(v3.split()).strip()", huecos=True)


def aprendida_23b94fh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_16`; aceleró `normalizar_espacios` 7.01×.'
    return _M_aprendida_23b94fh.aplicar(fn)

_M_aprendida_df9333h = Molecula(antes='v0: list[int] = []\nfor v1 in range(len(v2)):\n    v3 = v2[v1]\n    v4 = False\n    for v5 in range(len(v0)):\n        if v0[v5] == v3:\n            v4 = True\n            break\n    if not v4:\n        v0.append(v3)\nv6 = 0\nfor v1 in range(len(v0)):\n    v7 = v2.count(v0[v1])\n    if v7 > 1:\n        v6 = v6 + (v7 - 1)\nreturn v6', despues="return sum(((v7 - 1) * 1 for v7 in __import__('collections').Counter(v2).values()))", huecos=True)


def aprendida_df9333h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_18`; aceleró `contar_duplicados` 4.02×.'
    return _M_aprendida_df9333h.aplicar(fn)

_M_aprendida_635355h = Molecula(antes='v0: list[int] = []\nfor v1 in range(len(v2)):\n    v3 = v2[v1]\n    v4 = 0\n    for v5 in range(len(v2)):\n        if v2[v5] == v3:\n            v4 = v4 + 1\n    if v4 > 1:\n        v6 = False\n        for v7 in range(len(v0)):\n            if v0[v7] == v3:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v3)\nreturn v0', despues="return [v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 > 1]", huecos=True)


def aprendida_635355h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_19`; aceleró `valores_duplicados` 7.34×.'
    return _M_aprendida_635355h.aplicar(fn)

_M_aprendida_601985h = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = []\nfor v2 in range(len(v0)):\n    if v0[v2] not in v1:\n        v1.append(v0[v2])\nv3 = 0\nfor v4 in v1:\n    v5 = 0\n    for v2 in range(len(v0)):\n        if v0[v2] == v4:\n            v5 = v5 + 1\n    if v5 > v3:\n        v3 = v5\nreturn v3', despues="return max((v6 * 1 for v6 in __import__('collections').Counter(v0).values()), default=0)", huecos=True)


def aprendida_601985h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_21`; aceleró `frecuencia_maxima` 6.14×.'
    return _M_aprendida_601985h.aplicar(fn)

_M_aprendida_a59bc3h = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = []\nfor v2 in range(len(v0)):\n    if v0[v2] not in v1:\n        v1.append(v0[v2])\nv3 = 0\nfor v4 in v1:\n    v5 = 0\n    for v2 in range(len(v0)):\n        if v0[v2] == v4:\n            v5 = v5 + 1\n    if v5 > v3:\n        v3 = v5\nfor v4 in v1:\n    v5 = 0\n    for v2 in range(len(v0)):\n        if v0[v2] == v4:\n            v5 = v5 + 1\n    if v5 == v3:\n        return v5\nreturn 0', despues="return max((2 * v6 // 2 for v6 in __import__('collections').Counter(v0).values()), default=0)", huecos=True)


def aprendida_a59bc3h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_22`; aceleró `frecuencia_pico` 8.52×.'
    return _M_aprendida_a59bc3h.aplicar(fn)

_M_aprendida_0843eeh = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] == v2[v3]:\n            v0 = v0 + 1\nreturn v0', despues="return sum(((v4 - 1) * v4 // 2 for v4 in __import__('collections').Counter(v2).values()))", huecos=True)


def aprendida_0843eeh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_23`; aceleró `pares_iguales_h` 3.06×.'
    return _M_aprendida_0843eeh.aplicar(fn)

_M_aprendida_aaf2adh = Molecula(antes='v0 = []\nfor v1 in v2:\n    v0.append(v1)\nv3 = 0\nwhile v3 < len(v0):\n    v4 = v3\n    v5 = v3\n    for v6 in range(v3, len(v0)):\n        if v0[v6] < v0[v5]:\n            v5 = v6\n    v7 = v0[v4]\n    v0[v4] = v0[v5]\n    v0[v5] = v7\n    v3 = v3 + 1\nv8 = []\nfor v1 in v0:\n    v9 = False\n    for v10 in v8:\n        if v10 == v1:\n            v9 = True\n            break\n    if not v9:\n        v8.append(v1)\nreturn v8', despues='return [v11 for v11 in sorted(set(list(set(v2))))]', huecos=True)


def aprendida_aaf2adh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_24`; aceleró `sin_repetir_ordenado` 6.88×.'
    return _M_aprendida_aaf2adh.aplicar(fn)

_M_aprendida_e1cb38h = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = False\n    for v4 in v0:\n        if v4 == v2[v1]:\n            v3 = True\n            break\n    if not v3:\n        v0.append(v2[v1])\nreturn v0', despues='return list(list(dict.fromkeys(v2)))', huecos=True)


def aprendida_e1cb38h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_25`; aceleró `sin_duplicados_primeros` 3.18×.'
    return _M_aprendida_e1cb38h.aplicar(fn)

_M_aprendida_e6520ch = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v2[v4] == v2[v1]:\n            v3 = v3 + 1\n    if v3 == 1:\n        v0 = v0 + 1\nreturn v0', despues="return len([v5 for v5, v6 in __import__('collections').Counter(v2).items() if v6 == 1])", huecos=True)


def aprendida_e6520ch(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_26`; aceleró `cuantos_unicos` 6.82×.'
    return _M_aprendida_e6520ch.aplicar(fn)

_M_aprendida_f0ea11h = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v2[v4] == v2[v1]:\n            v3 = v3 + 1\n    if v3 == 1:\n        v5 = False\n        for v6 in v0:\n            if v6 == v2[v1]:\n                v5 = True\n                break\n        if not v5:\n            v0.append(v2[v1])\nreturn v0', despues="return [v7 for v7, v8 in __import__('collections').Counter(v2).items() if v8 == 1]", huecos=True)


def aprendida_f0ea11h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_27`; aceleró `solo_unicos` 11.52×.'
    return _M_aprendida_f0ea11h.aplicar(fn)

_M_aprendida_ad7427h = Molecula(antes='v0 = {}\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v3 = 0\n        for v4 in range(len(v2)):\n            if v2[v4] == v2[v1]:\n                v3 = v3 + 1\n        v0[v2[v1]] = v3\nreturn v0', despues="return dict(__import__('collections').Counter(v2))", huecos=True)


def aprendida_ad7427h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_28`; aceleró `contar_ocurrencias` 4.02×.'
    return _M_aprendida_ad7427h.aplicar(fn)

_M_aprendida_4493eah = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    if v2[v1] in v2[:v1]:\n        v0 = v0 + 1\nreturn v0', despues="return sum(((v3 - 1) * 1 for v3 in __import__('collections').Counter(v2).values()))", huecos=True)


def aprendida_4493eah(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_31`; aceleró `cuenta_de_duplicados` 2.04×.'
    return _M_aprendida_4493eah.aplicar(fn)

_M_aprendida_d74e8ch = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v1 in v0:\n    if v2.count(v1) == 1:\n        v3 = v3 + 1\nreturn v3', despues="return len([v4 for v4, v5 in __import__('collections').Counter(v2).items() if v5 == 1])", huecos=True)


def aprendida_d74e8ch(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_34`; aceleró `frecuencia_unicos_textos` 2.33×.'
    return _M_aprendida_d74e8ch.aplicar(fn)

_M_aprendida_f15d15h = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = 0\nfor v2 in v1:\n    v4 = v0.count(v2)\n    if v4 > v3:\n        v3 = v4\nreturn 2 * v3', despues="return max((2 * v5 for v5 in __import__('collections').Counter(v0).values()), default=0)", huecos=True)


def aprendida_f15d15h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_36`; aceleró `doble_de_moda` 2.95×.'
    return _M_aprendida_f15d15h.aplicar(fn)

_M_aprendida_d401e2h = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = 0\nfor v2 in v1:\n    v4 = v0.count(v2)\n    if v4 > v3:\n        v3 = v4\nreturn v3 // 2', despues="return max((v5 // 2 for v5 in __import__('collections').Counter(v0).values()), default=0)", huecos=True)


def aprendida_d401e2h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_37`; aceleró `mitad_de_moda` 3.05×.'
    return _M_aprendida_d401e2h.aplicar(fn)

_M_aprendida_073ff4h = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2[:v1 + 1])):\n        v3 += v2[:v1 + 1][v4]\n    v0.append(v3)\nreturn v0', despues="return list(__import__('itertools').accumulate(v2))", huecos=True)


def aprendida_073ff4h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_41`; aceleró `prefix_sum_cumulative` 24.89×.'
    return _M_aprendida_073ff4h.aplicar(fn)

_M_aprendida_da61ach = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v4 < v1 + 1:\n            v3 += v2[v4]\n    v0.append(v3)\nreturn v0', despues="return list(__import__('itertools').accumulate(v2))", huecos=True)


def aprendida_da61ach(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_42`; aceleró `prefix_sum_list` 10.09×.'
    return _M_aprendida_da61ach.aplicar(fn)

_M_aprendida_a0b162h = Molecula(antes='if not v0:\n    return []\nv1 = []\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(len(v0)):\n        if v4 < v2 + 1:\n            v3 += v0[v4]\n    v1.append(v3)\nreturn v1', despues="return list(__import__('itertools').accumulate(v0))", huecos=True)


def aprendida_a0b162h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_44`; aceleró `prefix_sum_empty` 5.26×.'
    return _M_aprendida_a0b162h.aplicar(fn)

_M_aprendida_a703c5h = Molecula(antes='v0 = []\nv1 = 0\nfor v2 in range(len(v3)):\n    v4 = 0\n    for v5 in range(v2 + 1):\n        v4 += v3[v5]\n    v0.append(v4)\nreturn v0', despues="return list(__import__('itertools').accumulate(v3))", huecos=True)


def aprendida_a703c5h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_48`; aceleró `prefijos_de_suma_hasta_el_mismo_valor` 5.3×.'
    return _M_aprendida_a703c5h.aplicar(fn)

_M_aprendida_431276h = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = 0\nfor v4 in v1:\n    v5 = 0\n    for v2 in v0:\n        if v2 == v4:\n            v5 += 1\n    if v5 > v3:\n        v3 = v5\nreturn v3', despues="return max((v5 for v5 in __import__('collections').Counter(v0).values()), default=0)", huecos=True)


def aprendida_431276h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_49`; aceleró `frecuencia_de_modas` 5.18×.'
    return _M_aprendida_431276h.aplicar(fn)

_M_aprendida_89649ch = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    v3 = v3 + v5\nreturn v3', despues='return len(v2)', huecos=True)


def aprendida_89649ch(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_50`; aceleró `suma_de_frecuencias` 7.46×.'
    return _M_aprendida_89649ch.aplicar(fn)

_M_aprendida_91bf94h = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    if v5 % 2 == 1:\n        v3 = v3 + 1\nreturn v3', despues="return sum((v5 % 2 for v5 in __import__('collections').Counter(v2).values()))", huecos=True)


def aprendida_91bf94h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_51`; aceleró `frecuencia_bipartida` 5.04×.'
    return _M_aprendida_91bf94h.aplicar(fn)

_M_aprendida_12e1fah = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    if v5 == 1:\n        v3 = v3 + 1\nreturn v3', despues="return len([v4 for v4, v5 in __import__('collections').Counter(v2).items() if v5 == 1])", huecos=True)


def aprendida_12e1fah(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_52`; aceleró `frecuencia_cero_o_uno` 4.67×.'
    return _M_aprendida_12e1fah.aplicar(fn)

_M_aprendida_6d68f3h = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = 0\nfor v4 in v1:\n    v5 = 0\n    for v2 in v0:\n        if v2 == v4:\n            v5 += 1\n    if v5 > v3:\n        v3 = v5\nreturn v3', despues="return max((2 * v5 // 2 for v5 in __import__('collections').Counter(v0).values()), default=0)", huecos=True)


def aprendida_6d68f3h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_53`; aceleró `frecuencia_de_modas` 4.39×.'
    return _M_aprendida_6d68f3h.aplicar(fn)

_M_aprendida_3a6b22h = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in v0:\n    if v2 not in v1:\n        v1.append(v2)\nv3 = None\nv4 = -1\nfor v5 in v1:\n    v6 = 0\n    for v2 in v0:\n        if v2 == v5:\n            v6 += 1\n    if v6 > v4:\n        v4 = v6\n        v3 = v5\nreturn v4', despues="return max((v6 for v6 in __import__('collections').Counter(v0).values()), default=0)", huecos=True)


def aprendida_3a6b22h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_54`; aceleró `frecuencia_moda_ordenada` 4.53×.'
    return _M_aprendida_3a6b22h.aplicar(fn)

_M_aprendida_2466f8h = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    if v0.count(v0[v2]) > v1:\n        v1 = v0.count(v0[v2])\nreturn v1', despues="return max((v3 * 2 // 2 for v3 in __import__('collections').Counter(v0).values()), default=0)", huecos=True)


def aprendida_2466f8h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_55`; aceleró `frecuencia_maxima_lista` 2.26×.'
    return _M_aprendida_2466f8h.aplicar(fn)

_M_aprendida_7e0a91h = Molecula(antes='if not v0:\n    return 0\nv1 = []\nfor v2 in range(len(v0)):\n    if v0[v2] not in v1:\n        v1.append(v0[v2])\nreturn len(v1)', despues='return len(list(list(set(v0))))', huecos=True)


def aprendida_7e0a91h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_56`; aceleró `rango_max_distintos` 1.71×.'
    return _M_aprendida_7e0a91h.aplicar(fn)

_M_aprendida_8f3edfh = Molecula(antes='v0 = {}\nfor v1 in v2:\n    v0[v1] = next((v3 for v4, v3 in v0.items() if v4 == v1), 0) + 1\nreturn [v1 for v1 in v2 if v0[v1] == 1]', despues="return [v5 for v5, v6 in __import__('collections').Counter(v2).items() if v6 == 1]", huecos=True)


def aprendida_8f3edfh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_57`; aceleró `primeros_unicos_get_a_busqueda` 4.41×.'
    return _M_aprendida_8f3edfh.aplicar(fn)

_M_aprendida_dd856bh = Molecula(antes='from collections import Counter as _Counter\nv0 = v1(v2)\nv3 = []\nv4 = list()\nv5 = 0\nfor v6 in v2:\n    if v6 not in v4 and v0[v6] >= 2:\n        v7 = v6\n        v3.append(v7)\n        v4.append(v7)\n        v5 += 1\nreturn v5', despues="return len([v8 for v8, v9 in __import__('collections').Counter(v2).items() if v9 > 1])", huecos=True)


def aprendida_dd856bh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_58`; simplificó `repetidos_distintos_set_a_lista` (complejidad 7->1) sin hacerla más lenta (1.29×).'
    return _M_aprendida_dd856bh.aplicar(fn)

_M_aprendida_93d856h = Molecula(antes='v0 = []\nfor v1 in v2:\n    for v3 in v4:\n        if v1 == v3 and v1 not in v0:\n            v0.append(v1)\nfor v5 in range(len(v0)):\n    for v6 in range(len(v0) - 1 - v5):\n        if v0[v6] > v0[v6 + 1]:\n            v0[v6], v0[v6 + 1] = (v0[v6 + 1], v0[v6])\nreturn v0', despues='return sorted(set(v2) & set(v4))', huecos=True)


def aprendida_93d856h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_61`; aceleró `comunes_ordenados` 3.43×.'
    return _M_aprendida_93d856h.aplicar(fn)

_M_aprendida_54b9b1h = Molecula(antes='v0 = []\nfor v1 in v2 + v3:\n    if v1 not in v0:\n        v0.append(v1)\nfor v4 in range(len(v0)):\n    v5 = v4\n    for v6 in range(v4 + 1, len(v0)):\n        if v0[v6] < v0[v5]:\n            v5 = v6\n    v0[v4], v0[v5] = (v0[v5], v0[v4])\nreturn v0', despues='return sorted(set(v2) | set(v3))', huecos=True)


def aprendida_54b9b1h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_62`; aceleró `union_ordenada` 3.66×.'
    return _M_aprendida_54b9b1h.aplicar(fn)

_M_aprendida_9e53cah = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v5:\n        if v1 == v4:\n            v3 = True\n            break\n    if not v3:\n        v6 = False\n        for v7 in v0:\n            if v7 == v1:\n                v6 = True\n                break\n        if not v6:\n            v0.append(v1)\nfor v8 in range(len(v0)):\n    for v9 in range(len(v0) - 1):\n        if v0[v9] > v0[v9 + 1]:\n            v10 = v0[v9]\n            v0[v9] = v0[v9 + 1]\n            v0[v9 + 1] = v10\nreturn v0', despues='return sorted(set(v2) - set(v5))', huecos=True)


def aprendida_9e53cah(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_70`; aceleró `interseccion_sin_comunes_ordenada` 4.03×.'
    return _M_aprendida_9e53cah.aplicar(fn)

_M_aprendida_eeb963h = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = v0[0]\nv2 = v0[0]\nfor v3 in v0:\n    if v3 < v1:\n        v1 = v3\n    if v3 > v2:\n        v2 = v3\nv4 = []\nfor v3 in v5:\n    v6 = False\n    for v7 in v0:\n        if v3 == v7:\n            v6 = True\n            break\n    if v6:\n        v8 = False\n        for v9 in v4:\n            if v9 == v3:\n                v8 = True\n                break\n        if not v8:\n            v4.append(v3)\nv10 = 0\nfor v3 in v4:\n    if v1 <= v3 and v3 <= v2:\n        v10 = v10 + 1\nreturn v10', despues='return len(set(v5) & set(v0))', huecos=True)


def aprendida_eeb963h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_75`; aceleró `comunes_entre_minimo_y_maximo` 2.96×.'
    return _M_aprendida_eeb963h.aplicar(fn)

_M_aprendida_8247fbh = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = v0[0]\nv2 = 0\nfor v3 in range(len(v0)):\n    v4 = v0[v3]\n    v5 = 0\n    for v6 in range(len(v0)):\n        if v0[v6] == v4:\n            v5 = v5 + 1\n    if v5 > v2:\n        v1 = v4\n        v2 = v5\nreturn v1', despues="return __import__('collections').Counter(v0).most_common(1)[0][0] if v0 else 0", huecos=True)


def aprendida_8247fbh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_80`; aceleró `valor_mas_común` 6.54×.'
    return _M_aprendida_8247fbh.aplicar(fn)

_M_aprendida_d5b2c9h = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(len(v0[v2])):\n        v3 = v3 + 1\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues='return max(map(len, v0), default=0)', huecos=True)


def aprendida_d5b2c9h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_81`; aceleró `longitud_palabra_mas_larga` 2.32×.'
    return _M_aprendida_d5b2c9h.aplicar(fn)

_M_aprendida_f43141h = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(1, len(v0)):\n    v3 = v0[0]\n    v4 = v0[0]\n    for v5 in range(1, v2 + 1):\n        if v0[v5] > v3:\n            v3 = v0[v5]\n        if v0[v5] < v4:\n            v4 = v0[v5]\n    if v3 - v4 > v1:\n        v1 = v3 - v4\nreturn v1', despues='return max(v0) - min(v0) if v0 else 0', huecos=True)


def aprendida_f43141h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_83`; aceleró `amplitud_pila` 8.18×.'
    return _M_aprendida_f43141h.aplicar(fn)

_M_aprendida_95437ch = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    if v5 % 2 == 0:\n        v3 = v3 + v4\nreturn v3', despues="return sum((v4 for v4, v5 in __import__('collections').Counter(v2).items() if v5 % 2 == 0))", huecos=True)


def aprendida_95437ch(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_84`; aceleró `suma_valores_frecuencia_par` 4.87×.'
    return _M_aprendida_95437ch.aplicar(fn)

_M_aprendida_598bb7h = Molecula(antes='v0 = 0\nfor v1 in v2:\n    if v2.count(v1) == 1:\n        v0 += v1\nreturn v0', despues="return sum((v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 == 1))", huecos=True)


def aprendida_598bb7h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_87`; aceleró `suma_de_unicos` 2.6×.'
    return _M_aprendida_598bb7h.aplicar(fn)

_M_aprendida_377fceh = Molecula(antes='if v0 <= 0 or not v1:\n    return []\nv0 = min(v0, len(v1))\nv2 = []\nfor v3 in v1:\n    v2.append(v3)\nfor v4 in range(len(v2)):\n    for v5 in range(v4 + 1, len(v2)):\n        if v2[v5] > v2[v4]:\n            v2[v4], v2[v5] = (v2[v5], v2[v4])\nreturn v2[:v0]', despues="return __import__('heapq').nlargest(v0, v1)", huecos=True)


def aprendida_377fceh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_89`; aceleró `topk_mayores` 2.43×.'
    return _M_aprendida_377fceh.aplicar(fn)

_M_aprendida_5f94a0h = Molecula(antes='if v0 <= 0 or not v1:\n    return []\nv0 = min(v0, len(v1))\nv2 = []\nfor v3 in v1:\n    v2.append(v3)\nfor v4 in range(len(v2)):\n    for v5 in range(v4 + 1, len(v2)):\n        if v2[v5] < v2[v4]:\n            v2[v4], v2[v5] = (v2[v5], v2[v4])\nreturn v2[:v0]', despues='return sorted(v1)[:v0] if v0 > 0 else []', huecos=True)


def aprendida_5f94a0h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_90`; aceleró `topk_menores` 2.88×.'
    return _M_aprendida_5f94a0h.aplicar(fn)

_M_aprendida_76a300h = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 = v5 + 1\n    if v5 > 1:\n        v3 = v3 + 1\nreturn v3', despues="return sum((v6 > 1 for v6 in __import__('collections').Counter(v2).values()))", huecos=True)


def aprendida_76a300h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_91`; aceleró `cuantos_repetidos` 4.89×.'
    return _M_aprendida_76a300h.aplicar(fn)

_M_aprendida_857604h = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(len(v2)):\n        if v2[v4] == v2[v1]:\n            v3 = v3 + 1\n    v5 = False\n    for v6 in v0:\n        if v6 == v2[v1]:\n            v5 = True\n            break\n    if v3 > 2 and (not v5):\n        v0.append(v2[v1])\nreturn v0', despues="return [v7 for v7, v8 in __import__('collections').Counter(v2).items() if v8 >= 3]", huecos=True)


def aprendida_857604h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_92`; aceleró `repetidas_mayor_de_dos` 8.3×.'
    return _M_aprendida_857604h.aplicar(fn)

_M_aprendida_6dbcc5h = Molecula(antes='if v0 <= 0 or not v1:\n    return []\nv2 = []\nfor v3 in v1:\n    v2.append(v3)\nv4 = len(v2)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v2[v6] < v2[v5]:\n            v2[v5], v2[v6] = (v2[v6], v2[v5])\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v2[v5])\nreturn v7', despues='return sorted(v1)[:v0] if v0 > 0 else []', huecos=True)


def aprendida_6dbcc5h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_93`; aceleró `k_mas_peq_uenos` 2.28×.'
    return _M_aprendida_6dbcc5h.aplicar(fn)

_M_aprendida_08a662h = Molecula(antes='if v0 <= 0 or not v1:\n    return []\nv2 = []\nfor v3 in v1:\n    v2.append(v3)\nv4 = len(v2)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v2[v6] > v2[v5]:\n            v2[v5], v2[v6] = (v2[v6], v2[v5])\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v2[v5])\nreturn v7', despues='return sorted(v1, reverse=True)[:v0] if v0 > 0 else []', huecos=True)


def aprendida_08a662h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_94`; aceleró `k_mayor_con_pila` 2.3×.'
    return _M_aprendida_08a662h.aplicar(fn)

_M_aprendida_c27103h = Molecula(antes='if v0 <= 0:\n    return []\nv1 = []\nfor v2 in v3:\n    v1.append(v2)\nv4 = len(v1)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v1[v6] < v1[v5]:\n            v1[v5], v1[v6] = (v1[v6], v1[v5])\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v1[v5])\nreturn v7', despues='return sorted(v3)[:v0] if v0 > 0 else []', huecos=True)


def aprendida_c27103h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_95`; aceleró `k_menores_no_ordenado` 5.28×.'
    return _M_aprendida_c27103h.aplicar(fn)

_M_aprendida_bba950h = Molecula(antes='if v0 <= 0:\n    return []\nv1 = []\nfor v2 in v3:\n    v1.append(v2)\nv4 = len(v1)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v1[v6] > v1[v5]:\n            v1[v5], v1[v6] = (v1[v6], v1[v5])\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v1[v5])\nreturn v7', despues="return __import__('heapq').nlargest(v0, v3)", huecos=True)


def aprendida_bba950h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_96`; aceleró `k_mayores_no_ordenado` 2.54×.'
    return _M_aprendida_bba950h.aplicar(fn)

_M_aprendida_a171fch = Molecula(antes='if v0 <= 0:\n    return []\nv1 = []\nfor v2 in v3:\n    v1.append(v2)\nv4 = len(v1)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v1[v6] < v1[v5]:\n            v1[v5], v1[v6] = (v1[v6], v1[v5])\nif v0 >= len(v3):\n    return v1\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v1[v5])\nreturn v7', despues='return sorted(v3)[:v0] if v0 > 0 else []', huecos=True)


def aprendida_a171fch(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_97`; aceleró `k_menores_con_umbral` 2.82×.'
    return _M_aprendida_a171fch.aplicar(fn)

_M_aprendida_aff12d = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(len(v2)):\n        if v1 < v3 and v2[v1] + v2[v3] == 0:\n            v0 += 1\nreturn v0', despues='v4 = {}\nv5 = 0\nfor v6 in v2:\n    v5 += v4.get(0 - v6, 0)\n    v4[v6] = v4.get(v6, 0) + 1\nreturn v5')


def aprendida_aff12d(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_333`; aceleró `pares_que_suman_cero` 5.62×.'
    return _M_aprendida_aff12d.aplicar(fn)

_M_aprendida_b91fa5 = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] + v2[v3] == v4:\n            v0 += 1\nreturn v0', despues='v5 = {}\nv6 = 0\nfor v7 in v2:\n    v6 += v5.get(v4 - v7, 0)\n    v5[v7] = v5.get(v7, 0) + 1\nreturn v6')


def aprendida_b91fa5(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_334`; aceleró `pares_con_suma` 5.98×.'
    return _M_aprendida_b91fa5.aplicar(fn)

_M_aprendida_b13868 = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0, len(v1)):\n        if sum(v1[v0:v2 + 1]) == 0:\n            return True', despues='v3 = 0\nv4 = {0}\nfor v5 in v1:\n    v3 += v5\n    if v3 - 0 in v4:\n        return True\n    v4.add(v3)')


def aprendida_b13868(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_336`; aceleró `hay_tramo_suma_cero` 54.18×.'
    return _M_aprendida_b13868.aplicar(fn)

_M_aprendida_26e733 = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1):\n    for v4 in range(v3 + 1, v1):\n        if v2[v3] + v2[v4] == v5:\n            v0 += 1\nreturn v0', despues='v6 = {}\nv7 = 0\nfor v8 in v2:\n    v7 += v6.get(v5 - v8, 0)\n    v6[v8] = v6.get(v8, 0) + 1\nreturn v7')


def aprendida_26e733(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_338`; aceleró `pares_suman_a` 3.92×.'
    return _M_aprendida_26e733.aplicar(fn)

_M_aprendida_104102 = Molecula(antes='v0 = len(v1)\nfor v2 in range(v0):\n    v3 = 0\n    for v4 in range(v2, v0):\n        v3 += v1[v4]\n        if v3 == v5:\n            return True', despues='v3 = 0\nv6 = {0}\nfor v7 in v1:\n    v3 += v7\n    if v3 - v5 in v6:\n        return True\n    v6.add(v3)')


def aprendida_104102(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_339`; aceleró `subarray_suma_objetivo` 5.85×.'
    return _M_aprendida_104102.aplicar(fn)

_M_aprendida_18ce49 = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1 + 1):\n    v4 = 0\n    for v5 in range(v3):\n        v4 += v2[v5]\n    for v6 in range(v3, v1 + 1):\n        v7 = 0\n        for v5 in range(v6):\n            v7 += v2[v5]\n        if v7 - v4 == 0:\n            v8 = v6 - v3\n            if v8 > v0:\n                v0 = v8', despues='v9 = {0: 0}\nv0 = v10 = 0\nfor v11, v12 in enumerate(v2, 1):\n    v10 += v12\n    v13 = v10\n    v14 = v9.get(v13 - 0)\n    if v14 is not None:\n        v0 = max(v0, v11 - v14)\n    v9.setdefault(v13, v11)')


def aprendida_18ce49(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_341`; aceleró `rango_mas_largo_con_suma_cero` 101.73×.'
    return _M_aprendida_18ce49.aplicar(fn)

_M_aprendida_5a7765 = Molecula(antes='v0 = []\nv1 = []\nfor v2 in range(len(v3)):\n    v4 = 0\n    v5 = 0\n    for v6 in range(v2 + 1):\n        if v3[v6] % 2 == 0:\n            v4 += 1\n        else:\n            v5 += 1\n    v0.append(v4)\n    v1.append(v5)\nreturn (v0, v1)', despues='v7 = v8 = 0\nv9, v10 = ([], [])\nfor v11 in v3:\n    if v11 % 2 == 0:\n        v7 += 1\n    else:\n        v8 += 1\n    v9.append(v7)\n    v10.append(v8)\nreturn (v9, v10)')


def aprendida_5a7765(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_342`; aceleró `prefijos_de_pares_e_impares` 10.6×.'
    return _M_aprendida_5a7765.aplicar(fn)

_M_aprendida_3070c4 = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1 + 1):\n    v4 = 0\n    for v5 in range(v3):\n        v4 += v2[v5]\n    for v6 in range(v3, v1 + 1):\n        v7 = 0\n        for v5 in range(v6):\n            v7 += v2[v5]\n        if (v7 - v4) % 2 == 0:\n            v8 = v6 - v3\n            if v8 > v0:\n                v0 = v8', despues='v9 = {0: 0}\nv0 = v10 = 0\nfor v11, v12 in enumerate(v2, 1):\n    v10 += v12\n    v13 = v10 % 2\n    v14 = v9.get(v13 - 0)\n    if v14 is not None:\n        v0 = max(v0, v11 - v14)\n    v9.setdefault(v13, v11)')


def aprendida_3070c4(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_343`; aceleró `rango_mas_largo_con_suma_multiplo_de_dos` 173.82×.'
    return _M_aprendida_3070c4.aplicar(fn)

_M_aprendida_22b904 = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    for v3 in range(v2, len(v0)):\n        v4 = 0\n        for v5 in range(v2, v3 + 1):\n            v4 += v0[v5]\n        if v4 == 0:\n            if v3 - v2 + 1 > v1:\n                v1 = v3 - v2 + 1', despues='v6 = {0: 0}\nv1 = v4 = 0\nfor v7, v8 in enumerate(v0, 1):\n    v4 += v8\n    v9 = v4\n    v10 = v6.get(v9 - 0)\n    if v10 is not None:\n        v1 = max(v1, v7 - v10)\n    v6.setdefault(v9, v7)')


def aprendida_22b904(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_344`; aceleró `ventana_mas_larga_suma_cero` 144.52×.'
    return _M_aprendida_22b904.aplicar(fn)

_M_aprendida_17a0a0 = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    for v3 in range(v2, len(v0)):\n        v4 = 0\n        for v5 in range(v2, v3 + 1):\n            v4 += v0[v5]\n        if v4 % 2 == 0 and v3 - v2 + 1 > v1:\n            v1 = v3 - v2 + 1', despues='v6 = {0: 0}\nv1 = v4 = 0\nfor v7, v8 in enumerate(v0, 1):\n    v4 += v8\n    v9 = v4 % 2\n    v10 = v6.get(v9 - 0)\n    if v10 is not None:\n        v1 = max(v1, v7 - v10)\n    v6.setdefault(v9, v7)')


def aprendida_17a0a0(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_345`; aceleró `ventana_mas_larga_suma_par` 158.32×.'
    return _M_aprendida_17a0a0.aplicar(fn)

_M_aprendida_21aaf7 = Molecula(antes='v0 = {}\nv1 = 0\nfor v2 in v3:\n    if -v2 in v0:\n        v1 += v0[-v2]\n    v0[v2] = next((v4 for v5, v4 in v0.items() if v5 == v2), 0) + 1\nreturn v1', despues='v6 = {}\nv7 = 0\nfor v8 in v3:\n    v7 += v6.get(0 - v8, 0)\n    v6[v8] = v6.get(v8, 0) + 1\nreturn v7')


def aprendida_21aaf7(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_347`; aceleró `pares_que_suman_cero_get_a_busqueda` 3.69×.'
    return _M_aprendida_21aaf7.aplicar(fn)

_M_aprendida_50fe2d = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1):\n    v4 = 0\n    for v5 in range(v3, v1):\n        v4 += v2[v5]\n        if v4 == 0:\n            v0 += 1\nreturn v0', despues='v6 = {0: 1}\nv4 = v7 = 0\nfor v8 in v2:\n    v4 += v8\n    v7 += v6.get(v4 - 0, 0)\n    v6[v4] = v6.get(v4, 0) + 1\nreturn v7')


def aprendida_50fe2d(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_348`; aceleró `contar_subarrays_suma_cero` 7.35×.'
    return _M_aprendida_50fe2d.aplicar(fn)

_M_aprendida_f3102d = Molecula(antes='v0 = []\nv1 = []\nfor v2 in range(len(v3)):\n    for v4 in v3[:v2 + 1]:\n        if v4 not in v0:\n            v0.append(v4)\n    v1.append(len(v0))\nreturn v1', despues='v0 = set()\nv5 = []\nfor v6 in v3:\n    v0.add(v6)\n    v5.append(len(v0))\nreturn v5')


def aprendida_f3102d(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_349`; aceleró `prefijos_de_caracteres_distintos` 39.23×.'
    return _M_aprendida_f3102d.aplicar(fn)

_M_aprendida_117222 = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1):\n    v4 = 0\n    for v5 in range(v3, v1):\n        v4 += v2[v5]\n        if v4 == v6:\n            v0 += 1\nreturn v0', despues='v7 = {0: 1}\nv8 = v9 = 0\nfor v10 in v2:\n    v8 += v10\n    v9 += v7.get(v8 - v6, 0)\n    v7[v8] = v7.get(v8, 0) + 1\nreturn v9')


def aprendida_117222(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_350`; aceleró `contar_rangos_con_suma_objetivo` 5.3×.'
    return _M_aprendida_117222.aplicar(fn)

_M_aprendida_8c9124h = Molecula(antes='if v0 <= 0:\n    return []\nv1 = []\nfor v2 in v3:\n    v1.append(v2)\nv4 = len(v1)\nfor v5 in range(v4):\n    for v6 in range(v5 + 1, v4):\n        if v1[v6] > v1[v5]:\n            v1[v5], v1[v6] = (v1[v6], v1[v5])\nif v0 >= len(v3):\n    return v1\nv7 = []\nfor v5 in range(v4):\n    if v5 >= v0:\n        break\n    v7.append(v1[v5])\nreturn v7', despues='return sorted(v3, reverse=True)[:v0] if v0 > 0 else []', huecos=True)


def aprendida_8c9124h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_98`; aceleró `k_mayores_con_umbral` 2.94×.'
    return _M_aprendida_8c9124h.aplicar(fn)

_M_aprendida_2a7770h = Molecula(antes='if len(v0) < 2:\n    return 0\nv1 = []\nfor v2 in range(len(v0)):\n    if v0[v2] not in v1:\n        v1.append(v0[v2])\nv3 = 0\nfor v2 in range(len(v1)):\n    if v0.count(v1[v2]) >= 2:\n        v3 = v3 + 1\nreturn v3', despues="return sum((v4 > 1 for v4 in __import__('collections').Counter(v0).values()))", huecos=True)


def aprendida_2a7770h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_99`; aceleró `frecuencias_consecutivas` 2.66×.'
    return _M_aprendida_2a7770h.aplicar(fn)

_M_aprendida_9b505bh = Molecula(antes='from collections import Counter as _Counter\nv0 = []\nv1 = set()\nv2 = 0\nfor v3 in v4:\n    if v3 not in v1 and v5(v4)[v3] >= 2:\n        v6 = v3\n        v0.append(v6)\n        v1.add(v6)\n        v2 += 1\nreturn v2', despues="return sum((v7 > 1 for v7 in __import__('collections').Counter(v4).values()))", huecos=True)


def aprendida_9b505bh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_100`; aceleró `repetidos_distintos_meter_invariante` 6.13×.'
    return _M_aprendida_9b505bh.aplicar(fn)

_M_aprendida_2d6579h = Molecula(antes='from collections import Counter as _Counter\nv0 = []\nv1 = list()\nv2 = 0\nfor v3 in v4:\n    if v3 not in v1 and v5(v4)[v3] >= 2:\n        v6 = v3\n        v0.append(v6)\n        v1.append(v6)\n        v2 += 1\nreturn v2', despues="return sum((v7 > 1 for v7 in __import__('collections').Counter(v4).values()))", huecos=True)


def aprendida_2d6579h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_101`; aceleró `repetidos_distintos_set_a_lista_meter_invariante` 7.14×.'
    return _M_aprendida_2d6579h.aplicar(fn)

_M_aprendida_21563dh = Molecula(antes='from collections import Counter as _Counter\nv0 = 0\nfor v1 in v2:\n    if v3(v2)[v1] == 1:\n        v0 += v1\nreturn v0', despues="return sum((v4 for v4, v5 in __import__('collections').Counter(v2).items() if v5 == 1))", huecos=True)


def aprendida_21563dh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_102`; aceleró `suma_de_unicos_meter_invariante` 14.17×.'
    return _M_aprendida_21563dh.aplicar(fn)

_M_aprendida_317ecbh = Molecula(antes="v0 = ''\nfor v1 in v2.split():\n    v3 = ''\n    for v4 in v1:\n        v3 = v4 + v3\n    if v0:\n        v0 = v0 + ' '\n    v0 = v0 + v3\nreturn v0", despues="return ' '.join(v2.strip()[::-1].split()[::-1])", huecos=True)


def aprendida_317ecbh(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_105`; aceleró `invertir_cada_palabra` 2.56×.'
    return _M_aprendida_317ecbh.aplicar(fn)

_M_aprendida_0a58a9h = Molecula(antes="v0 = v1.split()\nv2 = list(range(len(v0)))\nfor v3 in range(len(v2)):\n    for v4 in range(len(v2) - 1 - v3):\n        if len(v0[v2[v4]]) < len(v0[v2[v4 + 1]]):\n            v2[v4], v2[v4 + 1] = (v2[v4 + 1], v2[v4])\nreturn v0[v2[0]] if v2 else ''", despues="return max(v1.split(), key=len) if v1.split() else ''", huecos=True)


def aprendida_0a58a9h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_106`; simplificó `palabra_mas_larga` (complejidad 11->2) sin hacerla más lenta (1.12×).'
    return _M_aprendida_0a58a9h.aplicar(fn)

_M_aprendida_42b457h = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = 0\nv2 = 0\nwhile v2 < len(v3):\n    v4 = True\n    for v5 in range(len(v0)):\n        if v2 + v5 >= len(v3) or v3[v2 + v5] != v0[v5]:\n            v4 = False\n            break\n    if v4:\n        v1 = v1 + 1\n        v2 = v2 + len(v0)\n    else:\n        v2 = v2 + 1\nreturn v1', despues='return v3.count(v0) if v0 else 0', huecos=True)


def aprendida_42b457h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_107`; aceleró `contar_subcadenas` 11.58×.'
    return _M_aprendida_42b457h.aplicar(fn)

_M_aprendida_aa02cah = Molecula(antes="if len(v0) == 0:\n    return 0\nv1 = []\nv2 = ''\nfor v3 in range(len(v4)):\n    if v4[v3].isspace():\n        if v2 != '':\n            v1.append(v2)\n            v2 = ''\n    else:\n        v2 = v2 + v4[v3]\nif v2 != '':\n    v1.append(v2)\nv5 = 0\nfor v6 in range(len(v1)):\n    if v1[v6] == v0:\n        v5 = v5 + 1\nreturn v5", despues='return v4.split().count(v0)', huecos=True)


def aprendida_aa02cah(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_108`; aceleró `contar_ocurrencias_palabra` 5.28×.'
    return _M_aprendida_aa02cah.aplicar(fn)

_M_aprendida_36e8fah = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0:\n        v0.append(v2[v1])\nv3 = {}\nfor v4 in range(len(v0)):\n    v5 = 0\n    for v6 in range(len(v2)):\n        if v2[v6] == v0[v4]:\n            v5 = v5 + 1\n    v3[v0[v4]] = v5\nreturn v3', despues="return dict(__import__('collections').Counter(v2))", huecos=True)


def aprendida_36e8fah(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_109`; aceleró `frecuencia_caracteres` 4.86×.'
    return _M_aprendida_36e8fah.aplicar(fn)

_M_aprendida_11ee00h = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = []\nfor v5 in range(len(v0)):\n    if v0[v5] not in v4:\n        v4.append(v0[v5])\nv6 = {}\nfor v7 in range(len(v4)):\n    v8 = 0\n    for v9 in range(len(v0)):\n        if v0[v9] == v4[v7]:\n            v8 = v8 + 1\n    v6[v4[v7]] = v8\nreturn v6", despues="return dict(__import__('collections').Counter(v3.split()))", huecos=True)


def aprendida_11ee00h(fn) -> bool:
    'Nació el 2026-12-17 de una identidad descubierta en `identidades_pares_comportamiento_110`; aceleró `frecuencia_palabras` 3.51×.'
    return _M_aprendida_11ee00h.aplicar(fn)

_M_aprendida_e115e1h = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = ''\nfor v2 in range(len(v0)):\n    v4 = v4 + v0[v2][0].upper()\nreturn v4", despues="return ''.join((v5[0] for v5 in v3.strip().upper().split()))", huecos=True)


def aprendida_e115e1h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_112`; aceleró `siglas` 4.71×.'
    return _M_aprendida_e115e1h.aplicar(fn)

_M_aprendida_41f9b7h = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = ''\nfor v2 in range(len(v0) - 1, -1, -1):\n    if v2 < len(v0) - 1:\n        v4 = v4 + ' '\n    v4 = v4 + v0[v2]\nreturn v4", despues="return ' '.join(v3.split()[::-1])", huecos=True)


def aprendida_41f9b7h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_113`; aceleró `invertir_orden_palabras` 6.2×.'
    return _M_aprendida_41f9b7h.aplicar(fn)

_M_aprendida_ea7258h = Molecula(antes="v0 = []\nv1 = ''\nfor v2 in range(len(v3)):\n    if v3[v2].isspace():\n        if v1 != '':\n            v0.append(v1)\n            v1 = ''\n    else:\n        v1 = v1 + v3[v2]\nif v1 != '':\n    v0.append(v1)\nv4 = ''\nfor v2 in range(len(v0)):\n    v5 = v0[v2]\n    v6 = ''\n    for v7 in range(len(v5)):\n        v8 = v5[v7]\n        if v7 == 0:\n            v6 = v6 + v8.upper()\n        else:\n            v6 = v6 + v8.lower()\n    if v2 > 0:\n        v4 = v4 + ' '\n    v4 = v4 + v6\nreturn v4", despues="return ' '.join((v9.capitalize() for v9 in v3.strip().strip().split()))", huecos=True)


def aprendida_ea7258h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_114`; aceleró `capitalizar_palabras` 7.16×.'
    return _M_aprendida_ea7258h.aplicar(fn)

_M_aprendida_d9dfafh = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    v3 = v2[v1]\n    if v3 not in v0:\n        v0.append(v3)\nv4 = []\nfor v1 in range(len(v5)):\n    v3 = v5[v1]\n    if v3 not in v4:\n        v4.append(v3)\nfor v1 in range(len(v0)):\n    v6 = 0\n    for v7 in range(len(v2)):\n        if v2[v7] == v0[v1]:\n            v6 = v6 + 1\n    v8 = 0\n    for v7 in range(len(v5)):\n        if v5[v7] == v0[v1]:\n            v8 = v8 + 1\n    if v6 != v8:\n        return False\nfor v1 in range(len(v4)):\n    v8 = 0\n    for v7 in range(len(v5)):\n        if v5[v7] == v4[v1]:\n            v8 = v8 + 1\n    v6 = 0\n    for v7 in range(len(v2)):\n        if v2[v7] == v4[v1]:\n            v6 = v6 + 1\n    if v6 != v8:\n        return False\nreturn True', despues='return sorted(v2) == sorted(v5)', huecos=True)


def aprendida_d9dfafh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_115`; aceleró `es_anagrama_frecuencial` 4.25×.'
    return _M_aprendida_d9dfafh.aplicar(fn)

_M_aprendida_4cdbe8h = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 += v1', despues='v0 = sum(v2)', huecos=True)


def aprendida_4cdbe8h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_151`; simplificó `prefijo_menor_que_sufijo` (complejidad 13->11) sin hacerla más lenta (1.0×).'
    return _M_aprendida_4cdbe8h.aplicar(fn)

_M_aprendida_1eab8ah = Molecula(antes='if not v0:\n    return []\nv1 = []\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(len(v0)):\n        if v4 == v2:\n            v3 += v0[v4]\n    v1.append(v3)\nreturn v1', despues='return list(v0)', huecos=True)


def aprendida_1eab8ah(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_184`; aceleró `prefix_sum_single` 6.12×.'
    return _M_aprendida_1eab8ah.aplicar(fn)

_M_aprendida_891254h = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + v1', despues='v0 = sum(list(v2)[::-1])', huecos=True)


def aprendida_891254h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_186`; simplificó `bloques_de_repetidos` (complejidad 16->12) sin hacerla más lenta (1.03×).'
    return _M_aprendida_891254h.aplicar(fn)

_M_aprendida_91eabeh = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + 1', despues='v0 = len(v2)', huecos=True)


def aprendida_91eabeh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_190`; simplificó `primera_palabra_que_reparte_pares` (complejidad 22->19) sin hacerla más lenta (1.06×).'
    return _M_aprendida_91eabeh.aplicar(fn)

_M_aprendida_1ad9bdh = Molecula(antes='v0 = []\nfor v1 in v2:\n    if v2.count(v1) == 1 and v1 not in v0:\n        v0.append(v1)', despues="v0 = [v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 == 1]", huecos=True)


def aprendida_1ad9bdh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_192`; aceleró `elementos_unicos_de_union` 3.87×.'
    return _M_aprendida_1ad9bdh.aplicar(fn)

_M_aprendida_c7fcd9h = Molecula(antes="v0 = ''\nfor v1 in v2:\n    v0 += v1", despues="v0 = ''.join(v2)", huecos=True)


def aprendida_c7fcd9h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_193`; simplificó `espejo_conjunta` (complejidad 12->10) sin hacerla más lenta (1.16×).'
    return _M_aprendida_c7fcd9h.aplicar(fn)

_M_aprendida_d6896bh = Molecula(antes="v0 = ''\nfor v1 in v2:\n    v0 = v0 + v1", despues="v0 = ''.join(v2)", huecos=True)


def aprendida_d6896bh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_194`; simplificó `es_palindromo_entero` (complejidad 5->3) sin hacerla más lenta (1.12×).'
    return _M_aprendida_d6896bh.aplicar(fn)

_M_aprendida_73b5bfh = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + v1', despues='v0 = sum(v2)', huecos=True)


def aprendida_73b5bfh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_195`; aceleró `bloques_de_repetidos` 1.67×.'
    return _M_aprendida_73b5bfh.aplicar(fn)

_M_aprendida_d4962eh = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v2[v1].isalpha():\n        v0 = v0 + v2[v1].lower()", despues="v0 = ''.join((v3 for v3 in v2.lower().strip() if v3.isalpha()))", huecos=True)


def aprendida_d4962eh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_197`; aceleró `es_pangrama` 1.52×.'
    return _M_aprendida_d4962eh.aplicar(fn)

_M_aprendida_3a3f7fh = Molecula(antes='v0 = []\nfor v1 in range(len(v2)):\n    if v2[v1] not in v0 and v2.count(v2[v1]) == 1:\n        v0.append(v2[v1])', despues="v0 = [v3 for v3, v4 in __import__('collections').Counter(v2).items() if v4 == 1]", huecos=True)


def aprendida_3a3f7fh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_223`; aceleró `frecuencia_minima_no_repetida` 2.0×.'
    return _M_aprendida_3a3f7fh.aplicar(fn)

_M_aprendida_df263dh = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v0 += v2[v1]', despues='v0 = sum(v2)', huecos=True)


def aprendida_df263dh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_232`; simplificó `prefix_sum_prefix_suffix` (complejidad 19->17) sin hacerla más lenta (0.99×).'
    return _M_aprendida_df263dh.aplicar(fn)

_M_aprendida_afc20ah = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in range(v1, len(v2)):\n        if v2[v4] == v2[v1]:\n            v3 += 1\n        else:\n            break\n    if v3 > v0:\n        v0 = v3', despues='v0 = v5 = 0\nv6 = None\nfor v7 in v2:\n    v5 = v5 + 1 if v6 is not None and v7 == v6 else 1\n    v0 = max(v0, v5)\n    v6 = v7', huecos=True)


def aprendida_afc20ah(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_234`; simplificó `racha_mas_larga` (complejidad 15->5) sin hacerla más lenta (1.41×).'
    return _M_aprendida_afc20ah.aplicar(fn)

_M_aprendida_f39639h = Molecula(antes='if not v0:\n    return 0\nv1 = v0[0]\nfor v2 in range(len(v0)):\n    for v3 in range(v2, len(v0)):\n        v4 = sum(v0[v2:v3 + 1])\n        if v4 > v1:\n            v1 = v4\nreturn v1', despues="v1 = float('-inf')\nv5 = 0\nfor v6 in v0:\n    v5 = max(v6, v5 + v6)\n    v1 = max(v1, v5)\nreturn v1 if v0 else 0", huecos=True)


def aprendida_f39639h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_235`; aceleró `suma_maxima_contigua` 73.65×.'
    return _M_aprendida_f39639h.aplicar(fn)

_M_aprendida_b7689ch = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1, len(v2)):\n        v4 = 0\n        for v5 in range(v1, v3 + 1):\n            v4 = v4 + v2[v5]\n        if v4 > v0:\n            v0 = v4\nreturn v0', despues="v0 = float('-inf')\nv6 = 0\nfor v7 in v2:\n    v6 = max(0, v6 + v7)\n    v0 = max(v0, v6)\nreturn max(v0, 0) if v2 else 0", huecos=True)


def aprendida_b7689ch(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_237`; aceleró `sublista_maxima` 142.77×.'
    return _M_aprendida_b7689ch.aplicar(fn)

_M_aprendida_997086h = Molecula(antes='if len(v0) == 0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    for v3 in range(v2, len(v0)):\n        v4 = 0\n        for v5 in range(v2, v3 + 1):\n            v4 = v4 + v0[v5]\n        if v4 > v1:\n            v1 = v4\nreturn v1', despues='v6 = 0\nv7 = 0\nfor v8 in v0:\n    v7 = max(0, v7 + v8)\n    v6 = max(v6, v7)\nreturn v6 if v0 else 0', huecos=True)


def aprendida_997086h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_238`; aceleró `mayor_sublistado` 96.96×.'
    return _M_aprendida_997086h.aplicar(fn)

_M_aprendida_c256f6h = Molecula(antes='v0 = len(v1)\nfor v2 in range(v0):\n    v3 = 0\n    for v4 in range(v2, v0):\n        v3 += v1[v4]\n        v5 = max(v5, v3)\nreturn v5', despues='v6 = 0\nfor v7 in v1:\n    v6 = max(0, v6 + v7)\n    v5 = max(v5, v6)\nreturn max(v5, 0) if v1 else 0', huecos=True)


def aprendida_c256f6h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_239`; aceleró `mayor_subarray_positivo` 5.95×.'
    return _M_aprendida_c256f6h.aplicar(fn)

_M_aprendida_e889fch = Molecula(antes='v0 = len(v1)\nif v0 == 0:\n    return 0\nv2 = v1[0]\nfor v3 in range(v0):\n    v4 = 0\n    for v5 in range(v3, v0):\n        v4 += v1[v5]\n        v2 = max(v2, v4)\nreturn v2', despues="v2 = float('-inf')\nv6 = 0\nfor v7 in v1:\n    v6 = max(v7, v6 + v7)\n    v2 = max(v2, v6)\nreturn v2 if v1 else 0", huecos=True)


def aprendida_e889fch(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_240`; aceleró `max_subarray_suma` 12.92×.'
    return _M_aprendida_e889fch.aplicar(fn)

_M_aprendida_fe0428h = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1):\n    v4 = 0\n    for v5 in range(v3, v1):\n        v4 += v2[v5]\n        v0 = max(v0, v4)\nreturn v0', despues="v0 = float('-inf')\nv6 = 0\nfor v7 in v2:\n    v6 = max(0, v6 + v7)\n    v0 = max(v0, v6)\nreturn max(v0, 0) if v2 else 0", huecos=True)


def aprendida_fe0428h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_241`; aceleró `mayor_subarray_positivo` 6.94×.'
    return _M_aprendida_fe0428h.aplicar(fn)

_M_aprendida_e8f941h = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(v2 + 1):\n        if v0[v4] == v0[v2]:\n            v3 = v3 + 1\n        else:\n            v3 = 0\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues='v5 = v3 = 0\nv6 = None\nfor v7 in v0:\n    v3 = v3 + 1 if v6 is not None and v7 == v6 else 1\n    v5 = max(v5, v3)\n    v6 = v7\nreturn v5', huecos=True)


def aprendida_e8f941h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_243`; aceleró `longitud_de_la_mayor_tanda_de_repetidos` 95.27×.'
    return _M_aprendida_e8f941h.aplicar(fn)

_M_aprendida_5bed45h = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 1\n    for v4 in range(1, v2 + 1):\n        if v0[v4] > v0[v4 - 1]:\n            v3 = v3 + 1\n        else:\n            v3 = 1\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues='v5 = v3 = 0\nv6 = None\nfor v7 in v0:\n    v3 = v3 + 1 if v6 is not None and v7 > v6 else 1\n    v5 = max(v5, v3)\n    v6 = v7\nreturn v5', huecos=True)


def aprendida_5bed45h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_244`; aceleró `racha_de_valores_crecientes` 10.24×.'
    return _M_aprendida_5bed45h.aplicar(fn)

_M_aprendida_ea44a5h = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 1\n    for v4 in range(1, v2 + 1):\n        if v0[v4] < v0[v4 - 1]:\n            v3 = v3 + 1\n        else:\n            v3 = 1\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues='v5 = v3 = 0\nv6 = None\nfor v7 in v0:\n    v3 = v3 + 1 if v6 is not None and v7 < v6 else 1\n    v5 = max(v5, v3)\n    v6 = v7\nreturn v5', huecos=True)


def aprendida_ea44a5h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_245`; aceleró `racha_de_valores_decrecientes` 7.11×.'
    return _M_aprendida_ea44a5h.aplicar(fn)

_M_aprendida_b4eae5h = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + v1', despues='v0 = sum(v2[::-1])', huecos=True)


def aprendida_b4eae5h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_263`; simplificó `bloques_de_repetidos` (complejidad 16->12) sin hacerla más lenta (1.48×).'
    return _M_aprendida_b4eae5h.aplicar(fn)

_M_aprendida_769191h = Molecula(antes='v0 = []\nfor v1 in v2:\n    if len(v0) == 0 or v0[len(v0) - 1] != v1:\n        v0 = v0 + [v1]\nreturn v0', despues="return [v3 for v3, v4 in __import__('itertools').groupby(v2)]", huecos=True)


def aprendida_769191h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_272`; aceleró `quitar_consecutivos` 2.42×.'
    return _M_aprendida_769191h.aplicar(fn)

_M_aprendida_f671b1h = Molecula(antes='if len(v0) == 0:\n    return -1\nfor v1 in range(len(v0)):\n    v2 = True\n    for v3 in range(len(v0)):\n        if v0[v3] > v0[v1]:\n            v2 = False\n            break\n    if v2:\n        v4 = v1\nreturn v4', despues='return len(v0) - 1 - v0[::-1].index(max(v0)) if v0 else -1', huecos=True)


def aprendida_f671b1h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_273`; aceleró `ultimo_maximo` 1.62×.'
    return _M_aprendida_f671b1h.aplicar(fn)

_M_aprendida_d38befh = Molecula(antes='v0 = len(v1)\nv2 = 0\nfor v3 in range(v0):\n    v4 = []\n    for v5 in range(v3, v0):\n        v6 = False\n        for v7 in v4:\n            if v7 == v1[v5]:\n                v6 = True\n                break\n        if v6:\n            break\n        v4.append(v1[v5])\n    v2 = max(v2, len(v4))', despues='v8 = {}\nv9 = v2 = 0\nfor v3, v7 in enumerate(v1):\n    if v7 in v8 and v8[v7] >= v9:\n        v9 = v8[v7] + 1\n    v8[v7] = v3\n    v2 = max(v2, v3 - v9 + 1)', huecos=True)


def aprendida_d38befh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_276`; aceleró `mejor_ventana_unicos` 11.47×.'
    return _M_aprendida_d38befh.aplicar(fn)

_M_aprendida_b0adebh = Molecula(antes='v0 = 0\nv1 = 0\nfor v2 in range(len(v3)):\n    v4 = []\n    for v5 in range(v1, v2):\n        v4.append(v3[v5])\n    if v3[v2] in v4:\n        while v3[v2] in v4:\n            v4.pop(0)\n            v1 = v1 + 1\n    v4.append(v3[v2])\n    v6 = v2 - v1 + 1\n    if v6 > v0:\n        v0 = v6', despues='v7 = {}\nv8 = v0 = 0\nfor v5, v9 in enumerate(v3):\n    if v9 in v7 and v7[v9] >= v8:\n        v8 = v7[v9] + 1\n    v7[v9] = v5\n    v0 = max(v0, v5 - v8 + 1)', huecos=True)


def aprendida_b0adebh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_279`; aceleró `mayor_racha_de_unicos_iguales` 2.26×.'
    return _M_aprendida_b0adebh.aplicar(fn)

_M_aprendida_8270a4h = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    v3 = 0\n    for v4 in range(v2 + 1):\n        if v0[v4] == v0[v2]:\n            v3 = v3 + 1\n        else:\n            v3 = 0\n    if v3 > v1:\n        v1 = v3\nreturn v1', despues="return max((len(list(v5)) for v6, v5 in __import__('itertools').groupby(v0)), default=0)", huecos=True)


def aprendida_8270a4h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_280`; aceleró `longitud_de_la_mayor_tanda_de_repetidos` 29.16×.'
    return _M_aprendida_8270a4h.aplicar(fn)

_M_aprendida_4fb25bh = Molecula(antes='v0 = []\nfor v1 in v2:\n    if len(v0) == 0 or v0[len(v0) - 1] != v1:\n        v0 = v0 + [v1]', despues="v0 = [v3 for v3, v4 in __import__('itertools').groupby(v2)]", huecos=True)


def aprendida_4fb25bh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_282`; aceleró `quitar_consecutivos` 3.47×.'
    return _M_aprendida_4fb25bh.aplicar(fn)

_M_aprendida_51e854h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = v1[:v0]\n    v3 = v1[v0 + 1:]\n    v4 = len(v2) == 0 or v2[len(v2) - 1] < v1[v0]\n    v5 = len(v3) == 0 or v3[0] < v1[v0]\n    if v4 and v5:\n        return v0', despues='for v0, v6 in enumerate(v1):\n    if (v0 == 0 or v6 > v1[v0 - 1]) and (v0 == len(v1) - 1 or v6 > v1[v0 + 1]):\n        return v0', huecos=True)


def aprendida_51e854h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_284`; aceleró `pico` 1.71×.'
    return _M_aprendida_51e854h.aplicar(fn)

_M_aprendida_513763h = Molecula(antes="v0 = ''\nfor v1 in range(len(v2)):\n    v3 = False\n    for v4 in range(len(v5)):\n        if v2[v1] == v5[v4]:\n            v3 = True\n            break\n    if not v3:\n        v0 = v0 + v2[v1]\nreturn v0", despues="return ''.join((v6 for v6 in v2 if v6 not in v5))", huecos=True)


def aprendida_513763h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_287`; aceleró `eliminar_caracteres` 11.67×.'
    return _M_aprendida_513763h.aplicar(fn)

_M_aprendida_f1e026h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 = v2 + v1[v3]\n    if v2 == v4:\n        return v0\nreturn -1', despues="return next((v0 for v0, v2 in enumerate(__import__('itertools').accumulate(v1)) if v2 == v4), -1)", huecos=True)


def aprendida_f1e026h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_288`; aceleró `primer_nivel_con_suma_igual_a_valor` 4.91×.'
    return _M_aprendida_f1e026h.aplicar(fn)

_M_aprendida_582632h = Molecula(antes='if len(v0) == 0:\n    return -1\nfor v1 in range(len(v0) - 1, -1, -1):\n    v2 = 0\n    for v3 in range(v1 + 1):\n        v2 = v2 + v0[v3]\n    if v2 == v4:\n        return v1\nreturn -1', despues="return max((v1 for v1, v2 in enumerate(__import__('itertools').accumulate(v0)) if v2 == v4), default=-1)", huecos=True)


def aprendida_582632h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_289`; aceleró `ultimo_nivel_suma_igual_a_valor` 5.6×.'
    return _M_aprendida_582632h.aplicar(fn)

_M_aprendida_e98f3eh = Molecula(antes="v0 = len(v1)\nif v0 == 0:\n    return v1\nv2 = v1\nfor v3 in range(1, v0):\n    v4 = ''\n    for v5 in range(v0):\n        v4 = v4 + v1[(v3 + v5) % v0]\n    if v4 < v2:\n        v2 = v4\nreturn v2", despues="return min((v1[v3:] + v1[:v3] for v3 in range(len(v1)))) if v1 else ''", huecos=True)


def aprendida_e98f3eh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_291`; aceleró `rotacion_de_mayor_a_menor` 121.26×.'
    return _M_aprendida_e98f3eh.aplicar(fn)

_M_aprendida_a4f1c6h = Molecula(antes="v0 = len(v1)\nif v0 < 2:\n    return v1\nv2 = ''\nv2 = v2 + v1\nv2 = v2 + v1\nv3 = v2[0:v0]\nfor v4 in range(1, len(v1)):\n    v5 = ''\n    for v6 in range(v4, v4 + len(v1)):\n        v5 = v5 + v2[v6]\n    if v5 < v3:\n        v3 = v5\nreturn v3", despues="return min((v1[v4:] + v1[:v4] for v4 in range(len(v1)))) if v1 else ''", huecos=True)


def aprendida_a4f1c6h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_292`; aceleró `rotacion_minima_orden_circulo` 97.11×.'
    return _M_aprendida_a4f1c6h.aplicar(fn)

_M_aprendida_f09c96h = Molecula(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(v0 + 1):\n        v2 += v1[v3]\n    if v2 > v4:\n        return v0\nreturn -1', despues="return next((v0 for v0, v5 in enumerate(__import__('itertools').accumulate(v1)) if v5 > v4), -1)", huecos=True)


def aprendida_f09c96h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_295`; simplificó `primer_indice_con_suma_de_prefijo_mayor` (complejidad 9->1) sin hacerla más lenta (2.25×).'
    return _M_aprendida_f09c96h.aplicar(fn)

_M_aprendida_9dc361h = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    v3 = 0\n    for v4 in v2:\n        v3 = v3 + v4\n    v5 = 0\n    for v6 in range(v1, len(v2)):\n        v7 = 0\n        for v4 in v2:\n            v7 = v7 + v4\n        if v2[v6] * len(v2) > v7:\n            v5 = v5 + 1\n        else:\n            break\n    if v5 > v0:\n        v0 = v5', despues='if not v2:\n    return 0\nv8 = sum(v2) / len(v2)\nv0 = v5 = 0\nfor v9 in v2:\n    v5 = v5 + 1 if v9 > v8 else 0\n    v0 = max(v0, v5)', huecos=True)


def aprendida_9dc361h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_296`; aceleró `racha_mas_larga_de_valores_sobre_la_media` 68.34×.'
    return _M_aprendida_9dc361h.aplicar(fn)

_M_aprendida_f35c45h = Molecula(antes='v0 = list(v1)\nv2 = True\nwhile v2:\n    v2 = False\n    for v3 in range(len(v0) - 1):\n        if v0[v3] > v0[v3 + 1]:\n            v4 = v0[v3]\n            v0[v3] = v0[v3 + 1]\n            v0[v3 + 1] = v4\n            v2 = True\nv5 = []\nfor v3 in range(len(v0)):\n    v6 = v0[v3]\n    if len(v6) >= len(v7):\n        v8 = True\n        for v9 in range(len(v7)):\n            if v6[v9] != v7[v9]:\n                v8 = False\n                break\n        if v8:\n            v5.append(v6)\nreturn v5', despues='return sorted((v10 for v10 in v1 if v10.startswith(v7)))', huecos=True)


def aprendida_f35c45h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_298`; aceleró `palabras_con_prefijo` 8.25×.'
    return _M_aprendida_f35c45h.aplicar(fn)

_M_aprendida_36cc65h = Molecula(antes='if len(v0) == 0:\n    return {}\nv1 = {}\nv2 = []\nfor v3 in range(len(v4)):\n    v5 = v4[v3]\n    if v5 not in v2:\n        v2.append(v5)\n        v6 = 0\n        v7 = 0\n        while v7 <= len(v5) - len(v0):\n            if v5[v7:v7 + len(v0)] == v0:\n                v6 += len(v0)\n                v7 += len(v0)\n            else:\n                v7 += 1\n        if v6 > 0:\n            v1[v5] = v6\nreturn v1', despues='return {v8: v8.count(v0) * len(v0) for v8 in dict.fromkeys(v4) if v0 in v8} if v0 else {}', huecos=True)


def aprendida_36cc65h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_303`; aceleró `agrupar_por_palabras_que_contienen` 3.46×.'
    return _M_aprendida_36cc65h.aplicar(fn)

_M_aprendida_39e3d4h = Molecula(antes='v0 = {}\nv1 = []\nfor v2 in range(len(v3)):\n    v4 = v3[v2]\n    if v4 not in v1:\n        v1.append(v4)\n        v5 = []\n        for v6 in range(len(v4)):\n            if v4[v6].isalpha():\n                v5.append(v4[v6].lower())\n        v7 = []\n        for v6 in range(len(v5)):\n            if v5.count(v5[v6]) > 1 and v5[v6] not in v7:\n                v7.append(v5[v6])\n        if len(v7) > 0:\n            v0[v4] = len(v7)\nreturn v0', despues="return {v8: v9 for v8 in dict.fromkeys(v3) for v9 in [sum((v10 > 1 for v10 in __import__('collections').Counter((v11.lower() for v11 in v8 if v11.isalpha())).values()))] if v9}", huecos=True)


def aprendida_39e3d4h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_305`; aceleró `agrupar_por_letras_repetidas` 3.98×.'
    return _M_aprendida_39e3d4h.aplicar(fn)

_M_aprendida_7a0905h = Molecula(antes='v0 = 0\nv1 = 0\nfor v2 in range(len(v3)):\n    v4 = False\n    for v5 in range(len(v3[v2])):\n        for v6 in range(v5 + 1, len(v3[v2])):\n            if v3[v2][v5] == v3[v2][v6]:\n                v4 = True\n    if v4:\n        v0 += 1\n    else:\n        v1 += 1\nreturn {True: v0, False: v1}', despues='return {True: sum((len(v7) != len(set(v7)) for v7 in v3)), False: len(v3) - sum((len(v7) != len(set(v7)) for v7 in v3))}', huecos=True)


def aprendida_7a0905h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_306`; aceleró `agrupar_por_palabras_con_repetida` 21.03×.'
    return _M_aprendida_7a0905h.aplicar(fn)

_M_aprendida_202a15h = Molecula(antes="v0 = []\nfor v1 in range(len(v2) - 1):\n    v3 = 0\n    v3 = v3 + v2[v1]\n    v3 = v3 + v2[v1 + 1]\n    v0 = v0 + [str(v3)]\nv4 = ''\nfor v1 in range(len(v0)):\n    if v1 > 0:\n        v4 = v4 + '; '\n    v4 = v4 + v0[v1]\nreturn v4", despues="return '; '.join((f'{sum(v2[v1:v1 + 2])}' for v1 in range(len(v2) - 1)))", huecos=True)


def aprendida_202a15h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_307`; simplificó `unir_ventana_medias` (complejidad 8->1) sin hacerla más lenta (1.81×).'
    return _M_aprendida_202a15h.aplicar(fn)

_M_aprendida_e3c35ch = Molecula(antes="v0 = len(v1)\nif v0 < 3:\n    return ''\nv2 = ''\nfor v3 in range(v0 - 2):\n    v4 = 0\n    for v5 in range(3):\n        v4 = v4 + v1[v3 + v5]\n    v6 = v4 / 3\n    v7 = f'{v6:.2f}'\n    if v2 == '':\n        v2 = v7\n    else:\n        v2 = v2 + '; ' + v7\nreturn v2", despues="return '; '.join((f'{sum(v1[v3:v3 + 3]) / 3:.2f}' for v3 in range(len(v1) - 2)))", huecos=True)


def aprendida_e3c35ch(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_308`; simplificó `media_de_ventanas` (complejidad 12->1) sin hacerla más lenta (2.05×).'
    return _M_aprendida_e3c35ch.aplicar(fn)

_M_aprendida_0a4012h = Molecula(antes="if len(v0) < len(v1):\n    v2 = len(v0)\nelse:\n    v2 = len(v1)\nv3: list[str] = []\nfor v4 in range(v2):\n    v3.append(f'{v0[v4]}:{v1[v4]}')\nfor v4 in range(v2, len(v0)):\n    v3.append(str(v0[v4]))\nfor v4 in range(v2, len(v1)):\n    v3.append(v1[v4])\nv5 = ''\nfor v4 in range(len(v3)):\n    if v4 > 0:\n        v5 += v6\n    v5 += v3[v4]\nreturn v5", despues="return v6.join([f'{v7}:{v8}' for v7, v8 in zip(v0, v1)] + [str(v7) for v7 in v0[len(v1):]] + v1[len(v0):])", huecos=True)


def aprendida_0a4012h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_309`; aceleró `intercalar_enteros_y_palabras` 1.6×.'
    return _M_aprendida_0a4012h.aplicar(fn)

_M_aprendida_c7fb9ch = Molecula(antes='v0 = []\nfor v1 in v2:\n    if len(v0) > 0:\n        v3 = 0\n        for v4 in v0:\n            v3 = v3 + v4\n        if v1 == v2[len(v2) - len(v0) - v3]:\n            v0[len(v0) - 1] = v0[len(v0) - 1] + 1\n        else:\n            v0.append(1)\n    else:\n        v0.append(1)\nreturn v0', despues='v4 = []\nfor v5, v6 in enumerate(v2):\n    if v4 and v6 == v2[len(v2) - v5 - len(v4)]:\n        v4[-1] += 1\n    else:\n        v4.append(1)\nreturn v4', huecos=True)


def aprendida_c7fb9ch(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_311`; aceleró `bloques_de_repetidos` 5.28×.'
    return _M_aprendida_c7fb9ch.aplicar(fn)

_M_aprendida_6a2366h = Molecula(antes="v0, v1 = (len(v2), len(v3))\nif v0 == 0 or v1 == 0 or v0 != v1:\n    return 0\nv4 = []\nfor v5 in range(v0):\n    v6 = ''\n    for v7 in range(v0):\n        v6 = v6 + v2[(v5 + v7) % v0]\n    v4.append(v6)\nv8 = 0\nfor v7 in range(v1):\n    v9 = ''\n    for v10 in range(v1):\n        v9 = v9 + v3[(v7 + v10) % v1]\n    for v11 in v4:\n        if v11 == v9:\n            v8 += 1\n            break\nreturn v8", despues='return sum((1 for v7 in range(len(v3)) if v3[v7:] + v3[:v7] in v2 + v2)) if len(v2) == len(v3) else 0', huecos=True)


def aprendida_6a2366h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_312`; aceleró `rotaciones_comunes_de_dos` 31.21×.'
    return _M_aprendida_6a2366h.aplicar(fn)

_M_aprendida_49e36fh = Molecula(antes="v0 = ''\nfor v1 in v2:\n    v0 += v1\nfor v1 in v3:\n    v0 += v1\nv4 = ''\nfor v5 in range(len(v0) - 1, -1, -1):\n    v4 += v0[v5]\nfor v5 in range(len(v0)):\n    if v0[v5] != v4[v5]:\n        return False\nreturn True", despues='return v2 + v3 == (v2 + v3)[::-1]', huecos=True)


def aprendida_49e36fh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_315`; aceleró `espejo_conjunta` 9.82×.'
    return _M_aprendida_49e36fh.aplicar(fn)

_M_aprendida_5c24dfh = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 = v0 + 1', despues='v0 = len(v2[::-1])', huecos=True)


def aprendida_5c24dfh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_320`; aceleró `indice_palindroma_aleatoria` 1.56×.'
    return _M_aprendida_5c24dfh.aplicar(fn)

_M_aprendida_5b8432h = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 += v1', despues='v0 = sum(list(list(v2)))', huecos=True)


def aprendida_5b8432h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_329`; aceleró `prefijo_menor_que_sufijo` 1.76×.'
    return _M_aprendida_5b8432h.aplicar(fn)

_M_aprendida_afbe9eh = Molecula(antes='v0 = -1\nfor v1 in range(len(v2)):\n    if v2[v1] == v3:\n        v0 = v1\nreturn v0', despues='return len(v2) - 1 - v2[::-1].index(v3) if v3 in v2 else -1', huecos=True)


def aprendida_afbe9eh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_332`; aceleró `ultimo_indice` 4.82×.'
    return _M_aprendida_afbe9eh.aplicar(fn)

_M_aprendida_aff12dh = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(len(v2)):\n        if v1 < v3 and v2[v1] + v2[v3] == 0:\n            v0 += 1\nreturn v0', despues='v4 = {}\nv5 = 0\nfor v6 in v2:\n    v5 += v4.get(0 - v6, 0)\n    v4[v6] = v4.get(v6, 0) + 1\nreturn v5', huecos=True)


def aprendida_aff12dh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_333`; aceleró `pares_que_suman_cero` 6.13×.'
    return _M_aprendida_aff12dh.aplicar(fn)

_M_aprendida_b91fa5h = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] + v2[v3] == v4:\n            v0 += 1\nreturn v0', despues='v5 = {}\nv6 = 0\nfor v7 in v2:\n    v6 += v5.get(v4 - v7, 0)\n    v5[v7] = v5.get(v7, 0) + 1\nreturn v6', huecos=True)


def aprendida_b91fa5h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_334`; aceleró `pares_con_suma` 7.04×.'
    return _M_aprendida_b91fa5h.aplicar(fn)

_M_aprendida_b13868h = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0, len(v1)):\n        if sum(v1[v0:v2 + 1]) == 0:\n            return True', despues='v3 = 0\nv4 = {0}\nfor v5 in v1:\n    v3 += v5\n    if v3 - 0 in v4:\n        return True\n    v4.add(v3)', huecos=True)


def aprendida_b13868h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_336`; aceleró `hay_tramo_suma_cero` 79.8×.'
    return _M_aprendida_b13868h.aplicar(fn)

_M_aprendida_26e733h = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1):\n    for v4 in range(v3 + 1, v1):\n        if v2[v3] + v2[v4] == v5:\n            v0 += 1\nreturn v0', despues='v6 = {}\nv7 = 0\nfor v8 in v2:\n    v7 += v6.get(v5 - v8, 0)\n    v6[v8] = v6.get(v8, 0) + 1\nreturn v7', huecos=True)


def aprendida_26e733h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_338`; aceleró `pares_suman_a` 4.71×.'
    return _M_aprendida_26e733h.aplicar(fn)

_M_aprendida_104102h = Molecula(antes='v0 = len(v1)\nfor v2 in range(v0):\n    v3 = 0\n    for v4 in range(v2, v0):\n        v3 += v1[v4]\n        if v3 == v5:\n            return True', despues='v3 = 0\nv6 = {0}\nfor v7 in v1:\n    v3 += v7\n    if v3 - v5 in v6:\n        return True\n    v6.add(v3)', huecos=True)


def aprendida_104102h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_339`; aceleró `subarray_suma_objetivo` 8.34×.'
    return _M_aprendida_104102h.aplicar(fn)

_M_aprendida_18ce49h = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1 + 1):\n    v4 = 0\n    for v5 in range(v3):\n        v4 += v2[v5]\n    for v6 in range(v3, v1 + 1):\n        v7 = 0\n        for v5 in range(v6):\n            v7 += v2[v5]\n        if v7 - v4 == 0:\n            v8 = v6 - v3\n            if v8 > v0:\n                v0 = v8', despues='v9 = {0: 0}\nv0 = v10 = 0\nfor v11, v12 in enumerate(v2, 1):\n    v10 += v12\n    v13 = v10\n    v14 = v9.get(v13 - 0)\n    if v14 is not None:\n        v0 = max(v0, v11 - v14)\n    v9.setdefault(v13, v11)', huecos=True)


def aprendida_18ce49h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_341`; aceleró `rango_mas_largo_con_suma_cero` 375.92×.'
    return _M_aprendida_18ce49h.aplicar(fn)

_M_aprendida_5a7765h = Molecula(antes='v0 = []\nv1 = []\nfor v2 in range(len(v3)):\n    v4 = 0\n    v5 = 0\n    for v6 in range(v2 + 1):\n        if v3[v6] % 2 == 0:\n            v4 += 1\n        else:\n            v5 += 1\n    v0.append(v4)\n    v1.append(v5)\nreturn (v0, v1)', despues='v7 = v8 = 0\nv9, v10 = ([], [])\nfor v11 in v3:\n    if v11 % 2 == 0:\n        v7 += 1\n    else:\n        v8 += 1\n    v9.append(v7)\n    v10.append(v8)\nreturn (v9, v10)', huecos=True)


def aprendida_5a7765h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_342`; aceleró `prefijos_de_pares_e_impares` 7.87×.'
    return _M_aprendida_5a7765h.aplicar(fn)

_M_aprendida_3070c4h = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1 + 1):\n    v4 = 0\n    for v5 in range(v3):\n        v4 += v2[v5]\n    for v6 in range(v3, v1 + 1):\n        v7 = 0\n        for v5 in range(v6):\n            v7 += v2[v5]\n        if (v7 - v4) % 2 == 0:\n            v8 = v6 - v3\n            if v8 > v0:\n                v0 = v8', despues='v9 = {0: 0}\nv0 = v10 = 0\nfor v11, v12 in enumerate(v2, 1):\n    v10 += v12\n    v13 = v10 % 2\n    v14 = v9.get(v13 - 0)\n    if v14 is not None:\n        v0 = max(v0, v11 - v14)\n    v9.setdefault(v13, v11)', huecos=True)


def aprendida_3070c4h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_343`; aceleró `rango_mas_largo_con_suma_multiplo_de_dos` 168.6×.'
    return _M_aprendida_3070c4h.aplicar(fn)

_M_aprendida_22b904h = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    for v3 in range(v2, len(v0)):\n        v4 = 0\n        for v5 in range(v2, v3 + 1):\n            v4 += v0[v5]\n        if v4 == 0:\n            if v3 - v2 + 1 > v1:\n                v1 = v3 - v2 + 1', despues='v6 = {0: 0}\nv1 = v4 = 0\nfor v7, v8 in enumerate(v0, 1):\n    v4 += v8\n    v9 = v4\n    v10 = v6.get(v9 - 0)\n    if v10 is not None:\n        v1 = max(v1, v7 - v10)\n    v6.setdefault(v9, v7)', huecos=True)


def aprendida_22b904h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_344`; aceleró `ventana_mas_larga_suma_cero` 137.37×.'
    return _M_aprendida_22b904h.aplicar(fn)

_M_aprendida_17a0a0h = Molecula(antes='if not v0:\n    return 0\nv1 = 0\nfor v2 in range(len(v0)):\n    for v3 in range(v2, len(v0)):\n        v4 = 0\n        for v5 in range(v2, v3 + 1):\n            v4 += v0[v5]\n        if v4 % 2 == 0 and v3 - v2 + 1 > v1:\n            v1 = v3 - v2 + 1', despues='v6 = {0: 0}\nv1 = v4 = 0\nfor v7, v8 in enumerate(v0, 1):\n    v4 += v8\n    v9 = v4 % 2\n    v10 = v6.get(v9 - 0)\n    if v10 is not None:\n        v1 = max(v1, v7 - v10)\n    v6.setdefault(v9, v7)', huecos=True)


def aprendida_17a0a0h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_345`; aceleró `ventana_mas_larga_suma_par` 95.01×.'
    return _M_aprendida_17a0a0h.aplicar(fn)

_M_aprendida_e79ec0h = Molecula(antes='v0 = list()\nv1 = 0\nfor v2 in v3:\n    v1 += v2\n    if v1 == 0:\n        return True\n    if v1 in v0:\n        return True\n    v0.append(v1)', despues='v4 = 0\nv5 = {0}\nfor v6 in v3:\n    v4 += v6\n    if v4 - 0 in v5:\n        return True\n    v5.add(v4)', huecos=True)


def aprendida_e79ec0h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_346`; aceleró `hay_tramo_suma_cero_set_a_lista` 1.88×.'
    return _M_aprendida_e79ec0h.aplicar(fn)

_M_aprendida_21aaf7h = Molecula(antes='v0 = {}\nv1 = 0\nfor v2 in v3:\n    if -v2 in v0:\n        v1 += v0[-v2]\n    v0[v2] = next((v4 for v5, v4 in v0.items() if v5 == v2), 0) + 1\nreturn v1', despues='v6 = {}\nv7 = 0\nfor v8 in v3:\n    v7 += v6.get(0 - v8, 0)\n    v6[v8] = v6.get(v8, 0) + 1\nreturn v7', huecos=True)


def aprendida_21aaf7h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_347`; aceleró `pares_que_suman_cero_get_a_busqueda` 2.9×.'
    return _M_aprendida_21aaf7h.aplicar(fn)

_M_aprendida_50fe2dh = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1):\n    v4 = 0\n    for v5 in range(v3, v1):\n        v4 += v2[v5]\n        if v4 == 0:\n            v0 += 1\nreturn v0', despues='v6 = {0: 1}\nv4 = v7 = 0\nfor v8 in v2:\n    v4 += v8\n    v7 += v6.get(v4 - 0, 0)\n    v6[v4] = v6.get(v4, 0) + 1\nreturn v7', huecos=True)


def aprendida_50fe2dh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_348`; aceleró `contar_subarrays_suma_cero` 8.76×.'
    return _M_aprendida_50fe2dh.aplicar(fn)

_M_aprendida_f3102dh = Molecula(antes='v0 = []\nv1 = []\nfor v2 in range(len(v3)):\n    for v4 in v3[:v2 + 1]:\n        if v4 not in v0:\n            v0.append(v4)\n    v1.append(len(v0))\nreturn v1', despues='v0 = set()\nv5 = []\nfor v6 in v3:\n    v0.add(v6)\n    v5.append(len(v0))\nreturn v5', huecos=True)


def aprendida_f3102dh(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_349`; aceleró `prefijos_de_caracteres_distintos` 33.48×.'
    return _M_aprendida_f3102dh.aplicar(fn)

_M_aprendida_117222h = Molecula(antes='v0 = 0\nv1 = len(v2)\nfor v3 in range(v1):\n    v4 = 0\n    for v5 in range(v3, v1):\n        v4 += v2[v5]\n        if v4 == v6:\n            v0 += 1\nreturn v0', despues='v7 = {0: 1}\nv8 = v9 = 0\nfor v10 in v2:\n    v8 += v10\n    v9 += v7.get(v8 - v6, 0)\n    v7[v8] = v7.get(v8, 0) + 1\nreturn v9', huecos=True)


def aprendida_117222h(fn) -> bool:
    'Nació el 2026-12-18 de una identidad descubierta en `identidades_pares_comportamiento_350`; aceleró `contar_rangos_con_suma_objetivo` 5.81×.'
    return _M_aprendida_117222h.aplicar(fn)

_M_aprendida_ba7985 = Molecula(antes='v0 = 0\nfor v1 in range(len(v2)):\n    for v3 in range(v1 + 1, len(v2)):\n        if v2[v1] > v2[v3]:\n            v0 += 1\nreturn v0', despues='v4 = []\nfor v1 in range(len(v2)):\n    v4.extend([v3 for v3 in range(v1 + 1, len(v2)) if v2[v1] > v2[v3]])\nreturn len(v4)')


def aprendida_ba7985(fn) -> bool:
    'Nació el 2026-12-21 de una idea rechazada en `contar_inversiones`; simplificó `inversiones_ordenacion` (complejidad 12->5) sin hacerla más lenta (0.97×).'
    return _M_aprendida_ba7985.aplicar(fn)

_M_aprendida_5f41bb = Molecula(antes='for v0 in range(len(v1)):\n    for v2 in range(v0 + 1, len(v1)):\n        if v1[v0] + v1[v2] == v3:\n            return True', despues='if not v1:\n    return False\nv4 = set()\nfor v5 in v1:\n    if v3 - v5 in v4:\n        return True\n    v4.add(v5)')


def aprendida_5f41bb(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `par_suma`; aceleró `existe_par_de_valores_distintos_que_suman_objeto_v9d6b9b` 5.13×.'
    return _M_aprendida_5f41bb.aplicar(fn)

_M_aprendida_4c10fe = Molecula(antes='for v0 in v1:\n    v2 = False\n    for v3 in v4:\n        if v3 == v0:\n            v2 = True\n            break\n    if not v2:\n        v4.append(v0)\nfor v0 in v5:\n    v2 = False\n    for v3 in v4:\n        if v3 == v0:\n            v2 = True\n            break\n    if not v2:\n        v4.append(v0)', despues='v6 = set()\nfor v0 in v1:\n    v2 = v0 in v6\n    if not v2:\n        v7 = v0\n        v4.append(v7)\n        v6.add(v7)\nfor v0 in v5:\n    v2 = v0 in v6\n    if not v2:\n        v7 = v0\n        v4.append(v7)\n        v6.add(v7)')


def aprendida_4c10fe(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `contar_nombres_distintos_por_inicial_v9ab665`; aceleró `cupos_maximos_por_nombre_vd93da9` 1.52×.'
    return _M_aprendida_4c10fe.aplicar(fn)

_M_aprendida_251518 = Molecula(antes='for v0 in range(len(v1)):\n    v2 = []\n    for v3 in range(v4, v0):\n        v2.append(v1[v3])\n    if v1[v0] in v2:\n        while v1[v0] in v2:\n            v2.pop(0)\n            v4 = v4 + 1\n    v2.append(v1[v0])\n    v5 = v0 - v4 + 1\n    if v5 > v6:\n        v6 = v5', despues='for v0 in range(len(v1)):\n    v2 = [v1[v3] for v3 in range(v4, v0)]\n    if v1[v0] in v2:\n        while v1[v0] in v2:\n            v2.pop(0)\n            v4 += 1\n    v2.append(v1[v0])\n    v5 = v0 - v4 + 1\n    if v5 > v6:\n        v6 = v5')


def aprendida_251518(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `mayor_racha_de_unicos_en_palabras`; simplificó `mayor_racha_de_unicos_iguales` (complejidad 16->13) sin hacerla más lenta (1.08×).'
    return _M_aprendida_251518.aplicar(fn)

_M_aprendida_15d30c = Molecula(antes='for v0 in range(len(v1)):\n    v2 = []\n    for v3 in range(v4, v0):\n        v2.append(v1[v3])\n    if v1[v0] in v2:\n        while v1[v0] in v2:\n            v2.pop(0)\n            v4 = v4 + 1\n    v2.append(v1[v0])\n    v5 = v0 - v4 + 1\n    if v5 > v6:\n        v6 = v5\n        v7 = v4', despues='for v0 in range(len(v1)):\n    v2 = [v1[v3] for v3 in range(v4, v0)]\n    if v1[v0] in v2:\n        while v1[v0] in v2:\n            v2.pop(0)\n            v4 += 1\n    v2.append(v1[v0])\n    v5 = v0 - v4 + 1\n    if v5 > v6:\n        v6 = v5\n        v7 = v4')


def aprendida_15d30c(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `sublista_de_unicos_mas_larga_palabras`; simplificó `sublista_de_unicos_mas_larga` (complejidad 16->13) sin hacerla más lenta (1.03×).'
    return _M_aprendida_15d30c.aplicar(fn)

_M_aprendida_027dfe = Molecula(antes="v0 = ''\nfor v1 in v2:\n    v0 = v1 + v0", despues="v0 = ''.join([*v2][::-1])")


def aprendida_027dfe(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `invertir_cadena`; aceleró `invertir_cada_palabra` 2.41×.'
    return _M_aprendida_027dfe.aplicar(fn)

_M_aprendida_8ff70a = Molecula(antes='for v0 in range(v1):\n    for v2 in range(v1 - 1 - v0):\n        if v3[v2] > v3[v2 + 1]:\n            v3[v2], v3[v2 + 1] = (v3[v2 + 1], v3[v2])', despues='v3.sort()')


def aprendida_8ff70a(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `ordenar_burbuja`; aceleró `contar_elementos_menores_que_v46a828` 6.35×.'
    return _M_aprendida_8ff70a.aplicar(fn)

_M_aprendida_8a0879 = Molecula(antes='v0 = 0\nfor v1 in v2:\n    v0 += 1', despues='v0 = len(v2)')


def aprendida_8a0879(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `suma_longitudes_runs_v544e5a`; aceleró `prefijos_de_palabras_por_longitud` 2.16×.'
    return _M_aprendida_8a0879.aplicar(fn)

_M_aprendida_4f2d41 = Molecula(antes='for v0 in range(len(v1)):\n    v2.append(v1[v0])\nv3 = True\nwhile v3:\n    v3 = False\n    for v0 in range(len(v2) - 1):\n        if v2[v0] > v2[v0 + 1]:\n            v4 = v2[v0]\n            v2[v0] = v2[v0 + 1]\n            v2[v0 + 1] = v4\n            v3 = True', despues='for v5 in v1:\n    v2.append(v5)\nv3 = True\nv2.sort()\nv3 = False')


def aprendida_4f2d41(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `posiciones_de_valor_va008e5`; aceleró `pares_consumo_objetivo_ve6cdd3` 2.74×.'
    return _M_aprendida_4f2d41.aplicar(fn)

_M_aprendida_d50690 = Molecula(antes="v0 = ''\nv1 = len(v2) - 1\nwhile v1 >= 0:\n    v0 = v0 + v2[v1]\n    v1 = v1 - 1", despues="v3 = [v2[v1] for v1 in range(len(v2) - 1, -1, -1)]\nv0 = ''.join(v3)")


def aprendida_d50690(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `invertir_y_emparejar_niveles_vd19bb4`; simplificó `palindromos_unicos` (complejidad 10->7) sin hacerla más lenta (1.31×).'
    return _M_aprendida_d50690.aplicar(fn)

_M_aprendida_ef8e18 = Molecula(antes='for v0 in range(v1):\n    for v2 in range(v0 + 1, v1):\n        if v3[v2] < v3[v0]:\n            v3[v0], v3[v2] = (v3[v2], v3[v0])', despues='v3.sort()')


def aprendida_ef8e18(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `k_mas_peq_por_fila`; aceleró `suma_k_menores` 2.28×.'
    return _M_aprendida_ef8e18.aplicar(fn)

_M_aprendida_e4725e = Molecula(antes='for v0 in range(v1):\n    for v2 in range(v0 + 1, v1):\n        if v3[v2] > v3[v0]:\n            v3[v0], v3[v2] = (v3[v2], v3[v0])', despues='v3.sort(reverse=True)')


def aprendida_e4725e(fn) -> bool:
    'Nació el 2026-12-21 de una mejora adoptada en `k_mayores_por_fila`; aceleró `k_mas_grande_sin_dup` 2.76×.'
    return _M_aprendida_e4725e.aplicar(fn)

_M_aprendida_7f3fc2 = Molecula(antes='v0 = []\nfor v1 in v2:\n    v3 = False\n    for v4 in v0:\n        if v4 == v1:\n            v3 = True\n            break\n    if not v3:\n        v0.append(v1)\nfor v1 in v5:\n    v3 = False\n    for v4 in v0:\n        if v4 == v1:\n            v3 = True\n            break\n    if not v3:\n        v0.append(v1)', despues='v6 = set()\nv0 = []\nfor v1 in v2 + v5:\n    if v1 not in v6:\n        v6.add(v1)\n        v0.append(v1)')


def aprendida_7f3fc2(fn) -> bool:
    'Nació el 2026-12-21 de una par de la fábrica en `union_ordenada_por_primera_aparicion`; simplificó `cupos_maximos_por_nombre_vd93da9` (complejidad 44->23) sin hacerla más lenta (1.24×).'
    return _M_aprendida_7f3fc2.aplicar(fn)


APRENDIDAS = {'aprendida_89b9c9': aprendida_89b9c9, 'aprendida_84e569': aprendida_84e569, 'aprendida_65753b': aprendida_65753b, 'aprendida_961857': aprendida_961857, 'aprendida_265f52': aprendida_265f52, 'aprendida_020a52': aprendida_020a52, 'aprendida_bbe944': aprendida_bbe944, 'aprendida_b74b3a': aprendida_b74b3a, 'aprendida_d20740': aprendida_d20740, 'aprendida_5b2a1f': aprendida_5b2a1f, 'aprendida_275f4d': aprendida_275f4d, 'aprendida_fab15a': aprendida_fab15a, 'aprendida_0f0b60': aprendida_0f0b60, 'aprendida_9fd419': aprendida_9fd419, 'aprendida_fc2399': aprendida_fc2399, 'aprendida_9d7cd7': aprendida_9d7cd7, 'aprendida_fb0eca': aprendida_fb0eca, 'aprendida_8c0918': aprendida_8c0918, 'aprendida_62423d': aprendida_62423d, 'aprendida_0977fb': aprendida_0977fb, 'aprendida_446d59': aprendida_446d59, 'aprendida_deba9e': aprendida_deba9e, 'aprendida_c726c8': aprendida_c726c8, 'aprendida_9359aa': aprendida_9359aa, 'aprendida_28a968': aprendida_28a968, 'aprendida_358de2': aprendida_358de2, 'aprendida_68c40a': aprendida_68c40a, 'aprendida_897ac5': aprendida_897ac5, 'aprendida_20ac6d': aprendida_20ac6d, 'aprendida_f62364': aprendida_f62364, 'aprendida_853899': aprendida_853899, 'aprendida_7ee311': aprendida_7ee311, 'aprendida_6cb19a': aprendida_6cb19a, 'aprendida_40bb14': aprendida_40bb14, 'aprendida_aa32bc': aprendida_aa32bc, 'aprendida_a48a7f': aprendida_a48a7f, 'aprendida_989911': aprendida_989911, 'aprendida_9e3ee4': aprendida_9e3ee4, 'aprendida_37cffb': aprendida_37cffb, 'aprendida_60539a': aprendida_60539a, 'aprendida_3977db': aprendida_3977db, 'aprendida_8db5d9': aprendida_8db5d9, 'aprendida_3cd0f3': aprendida_3cd0f3, 'aprendida_6a8798': aprendida_6a8798, 'aprendida_71a059': aprendida_71a059, 'aprendida_e4439f': aprendida_e4439f, 'aprendida_e8fd51': aprendida_e8fd51, 'aprendida_20ac6dh': aprendida_20ac6dh, 'aprendida_84e569h': aprendida_84e569h, 'aprendida_020a52h': aprendida_020a52h, 'aprendida_bbe944h': aprendida_bbe944h, 'aprendida_b74b3ah': aprendida_b74b3ah, 'aprendida_5b2a1fh': aprendida_5b2a1fh, 'aprendida_0f0b60h': aprendida_0f0b60h, 'aprendida_9fd419h': aprendida_9fd419h, 'aprendida_fc2399h': aprendida_fc2399h, 'aprendida_9d7cd7h': aprendida_9d7cd7h, 'aprendida_fb0ecah': aprendida_fb0ecah, 'aprendida_62423dh': aprendida_62423dh, 'aprendida_0977fbh': aprendida_0977fbh, 'aprendida_446d59h': aprendida_446d59h, 'aprendida_28a968h': aprendida_28a968h, 'aprendida_358de2h': aprendida_358de2h, 'aprendida_68c40ah': aprendida_68c40ah, 'aprendida_897ac5h': aprendida_897ac5h, 'aprendida_7ee311h': aprendida_7ee311h, 'aprendida_cc181c': aprendida_cc181c, 'aprendida_3afc82': aprendida_3afc82, 'aprendida_57d1ca': aprendida_57d1ca, 'aprendida_956baf': aprendida_956baf, 'aprendida_6cb19ah': aprendida_6cb19ah, 'aprendida_40bb14h': aprendida_40bb14h, 'aprendida_aa32bch': aprendida_aa32bch, 'aprendida_a48a7fh': aprendida_a48a7fh, 'aprendida_989911h': aprendida_989911h, 'aprendida_57d1cah': aprendida_57d1cah, 'aprendida_956bafh': aprendida_956bafh, 'aprendida_9e3ee4h': aprendida_9e3ee4h, 'aprendida_37cffbh': aprendida_37cffbh, 'aprendida_60539ah': aprendida_60539ah, 'aprendida_8db5d9h': aprendida_8db5d9h, 'aprendida_502263h': aprendida_502263h, 'aprendida_6a8798h': aprendida_6a8798h, 'aprendida_71a059h': aprendida_71a059h, 'aprendida_e4439fh': aprendida_e4439fh, 'aprendida_4cceaf': aprendida_4cceaf, 'aprendida_5dde05': aprendida_5dde05, 'aprendida_5dde05h': aprendida_5dde05h, 'aprendida_e8fd51h': aprendida_e8fd51h, 'aprendida_b015b1': aprendida_b015b1, 'aprendida_c4aff3': aprendida_c4aff3, 'aprendida_5338ab': aprendida_5338ab, 'aprendida_1588c2': aprendida_1588c2, 'aprendida_1588c2h': aprendida_1588c2h, 'aprendida_e8deb7h': aprendida_e8deb7h, 'aprendida_545b03': aprendida_545b03, 'aprendida_d8d4b0': aprendida_d8d4b0, 'aprendida_61c9a1': aprendida_61c9a1, 'aprendida_545b03h': aprendida_545b03h, 'aprendida_abe937': aprendida_abe937, 'aprendida_abe937h': aprendida_abe937h, 'aprendida_d06bde': aprendida_d06bde, 'aprendida_886128': aprendida_886128, 'aprendida_3dea6e': aprendida_3dea6e, 'aprendida_d06bdeh': aprendida_d06bdeh, 'aprendida_3dea6eh': aprendida_3dea6eh, 'aprendida_0d552c': aprendida_0d552c, 'aprendida_3fbfc7': aprendida_3fbfc7, 'aprendida_0d552ch': aprendida_0d552ch, 'aprendida_0469f5': aprendida_0469f5, 'aprendida_0469f5h': aprendida_0469f5h, 'aprendida_c09e32': aprendida_c09e32, 'aprendida_c09e32h': aprendida_c09e32h, 'aprendida_b7eb19': aprendida_b7eb19, 'aprendida_dfe772': aprendida_dfe772, 'aprendida_91c277': aprendida_91c277, 'aprendida_60034b': aprendida_60034b, 'aprendida_cd86a1': aprendida_cd86a1, 'aprendida_6f2419': aprendida_6f2419, 'aprendida_aae113': aprendida_aae113, 'aprendida_f6e262': aprendida_f6e262, 'aprendida_bfdf31': aprendida_bfdf31, 'aprendida_6a0024': aprendida_6a0024, 'aprendida_f4d804': aprendida_f4d804, 'aprendida_23b94f': aprendida_23b94f, 'aprendida_df9333': aprendida_df9333, 'aprendida_635355': aprendida_635355, 'aprendida_601985': aprendida_601985, 'aprendida_a59bc3': aprendida_a59bc3, 'aprendida_0843ee': aprendida_0843ee, 'aprendida_aaf2ad': aprendida_aaf2ad, 'aprendida_e1cb38': aprendida_e1cb38, 'aprendida_e6520c': aprendida_e6520c, 'aprendida_f0ea11': aprendida_f0ea11, 'aprendida_ad7427': aprendida_ad7427, 'aprendida_4493ea': aprendida_4493ea, 'aprendida_d74e8c': aprendida_d74e8c, 'aprendida_f15d15': aprendida_f15d15, 'aprendida_d401e2': aprendida_d401e2, 'aprendida_4b48c5': aprendida_4b48c5, 'aprendida_45271d': aprendida_45271d, 'aprendida_073ff4': aprendida_073ff4, 'aprendida_da61ac': aprendida_da61ac, 'aprendida_a0b162': aprendida_a0b162, 'aprendida_a703c5': aprendida_a703c5, 'aprendida_431276': aprendida_431276, 'aprendida_89649c': aprendida_89649c, 'aprendida_91bf94': aprendida_91bf94, 'aprendida_12e1fa': aprendida_12e1fa, 'aprendida_6d68f3': aprendida_6d68f3, 'aprendida_3a6b22': aprendida_3a6b22, 'aprendida_2466f8': aprendida_2466f8, 'aprendida_7e0a91': aprendida_7e0a91, 'aprendida_8f3edf': aprendida_8f3edf, 'aprendida_dd856b': aprendida_dd856b, 'aprendida_93d856': aprendida_93d856, 'aprendida_54b9b1': aprendida_54b9b1, 'aprendida_6aa2c1': aprendida_6aa2c1, 'aprendida_075f95': aprendida_075f95, 'aprendida_9e53ca': aprendida_9e53ca, 'aprendida_eeb963': aprendida_eeb963, 'aprendida_8247fb': aprendida_8247fb, 'aprendida_d5b2c9': aprendida_d5b2c9, 'aprendida_f43141': aprendida_f43141, 'aprendida_95437c': aprendida_95437c, 'aprendida_598bb7': aprendida_598bb7, 'aprendida_dd58d9': aprendida_dd58d9, 'aprendida_377fce': aprendida_377fce, 'aprendida_5f94a0': aprendida_5f94a0, 'aprendida_76a300': aprendida_76a300, 'aprendida_857604': aprendida_857604, 'aprendida_6dbcc5': aprendida_6dbcc5, 'aprendida_08a662': aprendida_08a662, 'aprendida_c27103': aprendida_c27103, 'aprendida_bba950': aprendida_bba950, 'aprendida_a171fc': aprendida_a171fc, 'aprendida_8c9124': aprendida_8c9124, 'aprendida_2a7770': aprendida_2a7770, 'aprendida_9b505b': aprendida_9b505b, 'aprendida_2d6579': aprendida_2d6579, 'aprendida_21563d': aprendida_21563d, 'aprendida_317ecb': aprendida_317ecb, 'aprendida_0a58a9': aprendida_0a58a9, 'aprendida_42b457': aprendida_42b457, 'aprendida_aa02ca': aprendida_aa02ca, 'aprendida_36e8fa': aprendida_36e8fa, 'aprendida_11ee00': aprendida_11ee00, 'aprendida_e115e1': aprendida_e115e1, 'aprendida_41f9b7': aprendida_41f9b7, 'aprendida_ea7258': aprendida_ea7258, 'aprendida_d9dfaf': aprendida_d9dfaf, 'aprendida_7e911e': aprendida_7e911e, 'aprendida_917f4f': aprendida_917f4f, 'aprendida_5b8432': aprendida_5b8432, 'aprendida_e29d8f': aprendida_e29d8f, 'aprendida_c10bcf': aprendida_c10bcf, 'aprendida_fef80a': aprendida_fef80a, 'aprendida_c9c8ae': aprendida_c9c8ae, 'aprendida_e8e701': aprendida_e8e701, 'aprendida_4cdbe8': aprendida_4cdbe8, 'aprendida_742839': aprendida_742839, 'aprendida_96fb46': aprendida_96fb46, 'aprendida_1eab8a': aprendida_1eab8a, 'aprendida_891254': aprendida_891254, 'aprendida_91eabe': aprendida_91eabe, 'aprendida_1ad9bd': aprendida_1ad9bd, 'aprendida_c7fcd9': aprendida_c7fcd9, 'aprendida_d6896b': aprendida_d6896b, 'aprendida_e31e94': aprendida_e31e94, 'aprendida_73b5bf': aprendida_73b5bf, 'aprendida_dc33e3': aprendida_dc33e3, 'aprendida_d4962e': aprendida_d4962e, 'aprendida_b373b9': aprendida_b373b9, 'aprendida_afa2ea': aprendida_afa2ea, 'aprendida_2c7bb1': aprendida_2c7bb1, 'aprendida_16cd20': aprendida_16cd20, 'aprendida_ea5559': aprendida_ea5559, 'aprendida_3a3f7f': aprendida_3a3f7f, 'aprendida_afc20a': aprendida_afc20a, 'aprendida_f39639': aprendida_f39639, 'aprendida_b7689c': aprendida_b7689c, 'aprendida_997086': aprendida_997086, 'aprendida_c256f6': aprendida_c256f6, 'aprendida_e889fc': aprendida_e889fc, 'aprendida_fe0428': aprendida_fe0428, 'aprendida_e8f941': aprendida_e8f941, 'aprendida_5bed45': aprendida_5bed45, 'aprendida_ea44a5': aprendida_ea44a5, 'aprendida_90dee9': aprendida_90dee9, 'aprendida_a7a33d': aprendida_a7a33d, 'aprendida_b4eae5': aprendida_b4eae5, 'aprendida_9d71a7': aprendida_9d71a7, 'aprendida_691969': aprendida_691969, 'aprendida_769191': aprendida_769191, 'aprendida_f671b1': aprendida_f671b1, 'aprendida_390045': aprendida_390045, 'aprendida_d38bef': aprendida_d38bef, 'aprendida_b0adeb': aprendida_b0adeb, 'aprendida_8270a4': aprendida_8270a4, 'aprendida_4fb25b': aprendida_4fb25b, 'aprendida_513763': aprendida_513763, 'aprendida_f1e026': aprendida_f1e026, 'aprendida_582632': aprendida_582632, 'aprendida_e98f3e': aprendida_e98f3e, 'aprendida_a4f1c6': aprendida_a4f1c6, 'aprendida_f09c96': aprendida_f09c96, 'aprendida_9dc361': aprendida_9dc361, 'aprendida_f35c45': aprendida_f35c45, 'aprendida_36cc65': aprendida_36cc65, 'aprendida_39e3d4': aprendida_39e3d4, 'aprendida_7a0905': aprendida_7a0905, 'aprendida_202a15': aprendida_202a15, 'aprendida_e3c35c': aprendida_e3c35c, 'aprendida_0a4012': aprendida_0a4012, 'aprendida_c7fb9c': aprendida_c7fb9c, 'aprendida_6a2366': aprendida_6a2366, 'aprendida_49e36f': aprendida_49e36f, 'aprendida_5c24df': aprendida_5c24df, 'aprendida_ba9641': aprendida_ba9641, 'aprendida_1e5ab1h': aprendida_1e5ab1h, 'aprendida_a51306': aprendida_a51306, 'aprendida_a7dd0eh': aprendida_a7dd0eh, 'aprendida_7e0db6h': aprendida_7e0db6h, 'aprendida_21a2d6h': aprendida_21a2d6h, 'aprendida_cdae6ah': aprendida_cdae6ah, 'aprendida_3b19a9': aprendida_3b19a9, 'aprendida_c5a96b': aprendida_c5a96b, 'aprendida_8e82fc': aprendida_8e82fc, 'aprendida_264b78': aprendida_264b78, 'aprendida_e8deb7': aprendida_e8deb7, 'aprendida_d1d80d': aprendida_d1d80d, 'aprendida_df263d': aprendida_df263d, 'aprendida_c5a96bh': aprendida_c5a96bh, 'aprendida_b015b1h': aprendida_b015b1h, 'aprendida_c4aff3h': aprendida_c4aff3h, 'aprendida_264b78h': aprendida_264b78h, 'aprendida_4cceafh': aprendida_4cceafh, 'aprendida_15d30ch': aprendida_15d30ch, 'aprendida_31eab0h': aprendida_31eab0h, 'aprendida_0f29a9h': aprendida_0f29a9h, 'aprendida_91c277h': aprendida_91c277h, 'aprendida_60034bh': aprendida_60034bh, 'aprendida_cd86a1h': aprendida_cd86a1h, 'aprendida_afbe9e': aprendida_afbe9e, 'aprendida_6f2419h': aprendida_6f2419h, 'aprendida_aae113h': aprendida_aae113h, 'aprendida_f6e262h': aprendida_f6e262h, 'aprendida_bfdf31h': aprendida_bfdf31h, 'aprendida_6a0024h': aprendida_6a0024h, 'aprendida_f4d804h': aprendida_f4d804h, 'aprendida_23b94fh': aprendida_23b94fh, 'aprendida_df9333h': aprendida_df9333h, 'aprendida_635355h': aprendida_635355h, 'aprendida_601985h': aprendida_601985h, 'aprendida_a59bc3h': aprendida_a59bc3h, 'aprendida_0843eeh': aprendida_0843eeh, 'aprendida_aaf2adh': aprendida_aaf2adh, 'aprendida_e1cb38h': aprendida_e1cb38h, 'aprendida_e6520ch': aprendida_e6520ch, 'aprendida_f0ea11h': aprendida_f0ea11h, 'aprendida_ad7427h': aprendida_ad7427h, 'aprendida_4493eah': aprendida_4493eah, 'aprendida_d74e8ch': aprendida_d74e8ch, 'aprendida_f15d15h': aprendida_f15d15h, 'aprendida_d401e2h': aprendida_d401e2h, 'aprendida_073ff4h': aprendida_073ff4h, 'aprendida_da61ach': aprendida_da61ach, 'aprendida_a0b162h': aprendida_a0b162h, 'aprendida_a703c5h': aprendida_a703c5h, 'aprendida_431276h': aprendida_431276h, 'aprendida_89649ch': aprendida_89649ch, 'aprendida_91bf94h': aprendida_91bf94h, 'aprendida_12e1fah': aprendida_12e1fah, 'aprendida_6d68f3h': aprendida_6d68f3h, 'aprendida_3a6b22h': aprendida_3a6b22h, 'aprendida_2466f8h': aprendida_2466f8h, 'aprendida_7e0a91h': aprendida_7e0a91h, 'aprendida_8f3edfh': aprendida_8f3edfh, 'aprendida_dd856bh': aprendida_dd856bh, 'aprendida_93d856h': aprendida_93d856h, 'aprendida_54b9b1h': aprendida_54b9b1h, 'aprendida_9e53cah': aprendida_9e53cah, 'aprendida_eeb963h': aprendida_eeb963h, 'aprendida_8247fbh': aprendida_8247fbh, 'aprendida_d5b2c9h': aprendida_d5b2c9h, 'aprendida_f43141h': aprendida_f43141h, 'aprendida_95437ch': aprendida_95437ch, 'aprendida_598bb7h': aprendida_598bb7h, 'aprendida_377fceh': aprendida_377fceh, 'aprendida_5f94a0h': aprendida_5f94a0h, 'aprendida_76a300h': aprendida_76a300h, 'aprendida_857604h': aprendida_857604h, 'aprendida_6dbcc5h': aprendida_6dbcc5h, 'aprendida_08a662h': aprendida_08a662h, 'aprendida_c27103h': aprendida_c27103h, 'aprendida_bba950h': aprendida_bba950h, 'aprendida_a171fch': aprendida_a171fch, 'aprendida_aff12d': aprendida_aff12d, 'aprendida_b91fa5': aprendida_b91fa5, 'aprendida_b13868': aprendida_b13868, 'aprendida_26e733': aprendida_26e733, 'aprendida_104102': aprendida_104102, 'aprendida_18ce49': aprendida_18ce49, 'aprendida_5a7765': aprendida_5a7765, 'aprendida_3070c4': aprendida_3070c4, 'aprendida_22b904': aprendida_22b904, 'aprendida_17a0a0': aprendida_17a0a0, 'aprendida_21aaf7': aprendida_21aaf7, 'aprendida_50fe2d': aprendida_50fe2d, 'aprendida_f3102d': aprendida_f3102d, 'aprendida_117222': aprendida_117222, 'aprendida_8c9124h': aprendida_8c9124h, 'aprendida_2a7770h': aprendida_2a7770h, 'aprendida_9b505bh': aprendida_9b505bh, 'aprendida_2d6579h': aprendida_2d6579h, 'aprendida_21563dh': aprendida_21563dh, 'aprendida_317ecbh': aprendida_317ecbh, 'aprendida_0a58a9h': aprendida_0a58a9h, 'aprendida_42b457h': aprendida_42b457h, 'aprendida_aa02cah': aprendida_aa02cah, 'aprendida_36e8fah': aprendida_36e8fah, 'aprendida_11ee00h': aprendida_11ee00h, 'aprendida_e115e1h': aprendida_e115e1h, 'aprendida_41f9b7h': aprendida_41f9b7h, 'aprendida_ea7258h': aprendida_ea7258h, 'aprendida_d9dfafh': aprendida_d9dfafh, 'aprendida_4cdbe8h': aprendida_4cdbe8h, 'aprendida_1eab8ah': aprendida_1eab8ah, 'aprendida_891254h': aprendida_891254h, 'aprendida_91eabeh': aprendida_91eabeh, 'aprendida_1ad9bdh': aprendida_1ad9bdh, 'aprendida_c7fcd9h': aprendida_c7fcd9h, 'aprendida_d6896bh': aprendida_d6896bh, 'aprendida_73b5bfh': aprendida_73b5bfh, 'aprendida_d4962eh': aprendida_d4962eh, 'aprendida_3a3f7fh': aprendida_3a3f7fh, 'aprendida_df263dh': aprendida_df263dh, 'aprendida_afc20ah': aprendida_afc20ah, 'aprendida_f39639h': aprendida_f39639h, 'aprendida_b7689ch': aprendida_b7689ch, 'aprendida_997086h': aprendida_997086h, 'aprendida_c256f6h': aprendida_c256f6h, 'aprendida_e889fch': aprendida_e889fch, 'aprendida_fe0428h': aprendida_fe0428h, 'aprendida_e8f941h': aprendida_e8f941h, 'aprendida_5bed45h': aprendida_5bed45h, 'aprendida_ea44a5h': aprendida_ea44a5h, 'aprendida_b4eae5h': aprendida_b4eae5h, 'aprendida_769191h': aprendida_769191h, 'aprendida_f671b1h': aprendida_f671b1h, 'aprendida_d38befh': aprendida_d38befh, 'aprendida_b0adebh': aprendida_b0adebh, 'aprendida_8270a4h': aprendida_8270a4h, 'aprendida_4fb25bh': aprendida_4fb25bh, 'aprendida_51e854h': aprendida_51e854h, 'aprendida_513763h': aprendida_513763h, 'aprendida_f1e026h': aprendida_f1e026h, 'aprendida_582632h': aprendida_582632h, 'aprendida_e98f3eh': aprendida_e98f3eh, 'aprendida_a4f1c6h': aprendida_a4f1c6h, 'aprendida_f09c96h': aprendida_f09c96h, 'aprendida_9dc361h': aprendida_9dc361h, 'aprendida_f35c45h': aprendida_f35c45h, 'aprendida_36cc65h': aprendida_36cc65h, 'aprendida_39e3d4h': aprendida_39e3d4h, 'aprendida_7a0905h': aprendida_7a0905h, 'aprendida_202a15h': aprendida_202a15h, 'aprendida_e3c35ch': aprendida_e3c35ch, 'aprendida_0a4012h': aprendida_0a4012h, 'aprendida_c7fb9ch': aprendida_c7fb9ch, 'aprendida_6a2366h': aprendida_6a2366h, 'aprendida_49e36fh': aprendida_49e36fh, 'aprendida_5c24dfh': aprendida_5c24dfh, 'aprendida_5b8432h': aprendida_5b8432h, 'aprendida_afbe9eh': aprendida_afbe9eh, 'aprendida_aff12dh': aprendida_aff12dh, 'aprendida_b91fa5h': aprendida_b91fa5h, 'aprendida_b13868h': aprendida_b13868h, 'aprendida_26e733h': aprendida_26e733h, 'aprendida_104102h': aprendida_104102h, 'aprendida_18ce49h': aprendida_18ce49h, 'aprendida_5a7765h': aprendida_5a7765h, 'aprendida_3070c4h': aprendida_3070c4h, 'aprendida_22b904h': aprendida_22b904h, 'aprendida_17a0a0h': aprendida_17a0a0h, 'aprendida_e79ec0h': aprendida_e79ec0h, 'aprendida_21aaf7h': aprendida_21aaf7h, 'aprendida_50fe2dh': aprendida_50fe2dh, 'aprendida_f3102dh': aprendida_f3102dh, 'aprendida_117222h': aprendida_117222h, 'aprendida_ba7985': aprendida_ba7985, 'aprendida_5f41bb': aprendida_5f41bb, 'aprendida_4c10fe': aprendida_4c10fe, 'aprendida_251518': aprendida_251518, 'aprendida_15d30c': aprendida_15d30c, 'aprendida_027dfe': aprendida_027dfe, 'aprendida_8ff70a': aprendida_8ff70a, 'aprendida_8a0879': aprendida_8a0879, 'aprendida_4f2d41': aprendida_4f2d41, 'aprendida_d50690': aprendida_d50690, 'aprendida_ef8e18': aprendida_ef8e18, 'aprendida_e4725e': aprendida_e4725e, 'aprendida_7f3fc2': aprendida_7f3fc2}
