"""Reglas generales: Mundo Mental fundió dos de sus neuronas aprendidas en una regla con huecos que cubrió una
función que ninguna de las dos cubría. Generado por `entrenamiento/generalizar.py`: no editar a mano."""
from mundo_mental.generalizacion import MoleculaGeneral

_G_general_eb5fa9 = MoleculaGeneral(antes='for v0 in h0:\n    if v0 not in v1:\n        v1.append(v0)', despues='v2 = set()\nfor v0 in h0:\n    if v0 not in v2:\n        v3 = v0\n        v1.append(v3)\n        v2.add(v3)', doc='Nació el 2026-12-16 de fundir `aprendida_d20740` y `aprendida_fab15a`; aceleró `palabras_unicas`, que ninguna de las dos cubría.', condiciones=[('tramo', 'en_bucle', False)])

_G_general_5e0e0f = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(h0):\n        v2 += h1[v3]\n    v4.append(h2)', despues='v5 = 0\nfor v0 in range(len(v1)):\n    v5 = v5 + v1[v0]\n    v2 = v5\n    v4.append(h2)', doc='Nació el 2026-12-16 de fundir `aprendida_aa32bc` y `molecula_07766b`; aceleró `prefix_sum`, que ninguna de las dos cubría.')

_G_general_5dc1cb = MoleculaGeneral(antes='v0 = 0\nfor v1 in v2:\n    if v1 in h0(h1):\n        v0 += h2', despues='v3 = set(h1)\nv0 = 0\nfor v1 in v2:\n    if v1 in v3:\n        v0 += h2', doc='Nació el 2026-12-16 de fundir `molecula_06f400` y `molecula_dd32ea`; aceleró `contar_vocales_set_a_lista_meter_invariante`, que ninguna de las dos cubría ni ninguna regla escrita (eureka).')

_G_general_5cfefd = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    v2 = 1\n    for v3 in range(1, v0 + 1):\n        if h0:\n            v2 = v2 + 1\n        else:\n            v2 = 1\n    if v2 > v4:\n        v4 = v2', despues='v5 = 1\nv6 = 1\nfor v0 in range(len(v1)):\n    for v3 in range(v6, v0 + 1):\n        if h0:\n            v5 += 1\n        else:\n            v5 = 1\n    v6 = max(v6, v0 + 1)\n    v2 = v5\n    if v2 > v4:\n        v4 = v2', doc='Nació el 2026-12-16 de fundir `molecula_6c478d` y `molecula_872682`; aceleró `racha_de_palabras_aisladas`, que ninguna de las dos cubría.')

_G_general_78346d = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    for v2 in h0:\n        if v1[h1] > v1[h2]:\n            v1[h1], v1[h2] = (v1[h2], v1[h1])', despues='v1.sort()', doc='Nació el 2026-12-16 de fundir `aprendida_b74b3a` y `molecula_40c9c4`; aceleró `mediana_de_union_ordenada`, que ninguna de las dos cubría.')

_G_general_fd10d7 = MoleculaGeneral(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + h0\n    v0 = v0 + h1", despues="v3 = []\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v3.append(h0)\n    v3.append(h1)\nv0 = ''.join(v3)", doc='Nació el 2026-12-16 de fundir `molecula_608c19` y `molecula_e3df5a`; aceleró `unir_con_separador`, que ninguna de las dos cubría.')

_G_general_a7cccf = MoleculaGeneral(antes='v0 = []\nfor v1 in h0:\n    if v1 not in v0:\n        v0.append(v1)', despues='v0 = list(dict.fromkeys(h0))', doc='Nació el 2026-12-16 de fundir `aprendida_deba9e` y `molecula_5338ab`; aceleró `palabras_unicas`, que ninguna de las dos cubría.')

_G_general_cf4f85 = MoleculaGeneral(antes='v0 = []\nfor v1 in v2:\n    if v1 in v3 and v1 not in v0:\n        v0.append(v1)\nv4 = []\nfor v1 in v0:\n    if h0:\n        v4.append(v1)', despues='v0 = set(v2) & set(v3)\nv4 = [v1 for v1 in v0 if h0]', doc='Nació el 2026-12-16 de fundir `molecula_338f70` y `molecula_ae8b61`; aceleró `minimo_comun_mayor_que`, que ninguna de las dos cubría.')

_G_general_6ee59e = MoleculaGeneral(antes='v0 = []\nfor v1 in v2:\n    if v1 in v3 and v1 not in v0:\n        v0.append(v1)\nv4 = []\nfor v1 in v0:\n    if h0:\n        v4.append(v1)', despues='v5 = set(v3)\nv0 = []\nv6 = set()\nfor v1 in v2:\n    if v1 in v5 and v1 not in v6:\n        v7 = v1\n        v0.append(v7)\n        v6.add(v7)\nv4 = [v1 for v1 in v0 if h0]', doc='Nació el 2026-12-16 de fundir `molecula_13c888` y `molecula_3073f3`; aceleró `comunes_multiplos_de`, que ninguna de las dos cubría.')

_G_general_61e1a7 = MoleculaGeneral(antes="v0 = ''\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v0 = v0 + h0\n    v0 = v0 + v2[v1]", despues="v3 = []\nfor v1 in range(len(v2)):\n    if v1 > 0:\n        v3.append(h0)\n    v3.append(v2[v1])\nv0 = ''.join(v3)", doc='Nació el 2026-12-16 de fundir `aprendida_62423d` y `molecula_e3df5a`; aceleró `unir_ventana_medias`, que ninguna de las dos cubría.')

_G_general_dddbd1 = MoleculaGeneral(antes='for v0 in v1:\n    if h0 == h1:\n        v2 = True', despues='for v0 in v1:\n    if h0 == h1:\n        v2 = True\n        break', doc='Nació el 2026-12-16 de fundir `molecula_530e61` y `molecula_626b1c`; aceleró `diferencia`, que ninguna de las dos cubría.')

_G_general_ed343c = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1[:v0 + 1])):\n        v2 += v1[:v0 + 1][v3]\n    h0', despues='v4 = 0\nfor v0 in range(len(v1)):\n    v4 = v4 + v1[v0]\n    v2 = v4\n    h0', doc='Nació el 2026-12-16 de fundir `aprendida_28a968` y `aprendida_28a968`; aceleró `prefix_sum_mod`, que ninguna de las dos cubría.')

_G_general_6b4ae5 = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    v2 = 0\n    for v3 in range(len(v1[:v0 + 1])):\n        v2 += v1[:v0 + 1][v3]\n    h0', despues='v4 = 0\nv5 = 0\nfor v0 in range(len(v1)):\n    for v3 in range(v5, v0 + 1):\n        v4 = v4 + v1[v3]\n    v5 = v0 + 1\n    v2 = v4\n    h0', doc='Nació el 2026-12-16 de fundir `aprendida_68c40a` y `aprendida_68c40a`; aceleró `prefix_sum_mod`, que ninguna de las dos cubría.')

_G_general_6daf94 = MoleculaGeneral(antes='for v0 in range(h0):\n    for v1 in range(v0 + 1, h0):\n        if v2[v0] > v2[v1]:\n            v3 += 1', despues='for v0 in range(h0):\n    v3 += len([v1 for v1 in range(v0 + 1, h0) if v2[v0] > v2[v1]])', doc='Nació el 2026-12-16 de fundir `aprendida_b015b1` y `aprendida_b015b1`; aceleró `inversions`, que ninguna de las dos cubría.')

_G_general_6e316c = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    for v2 in range(v0 + 1, len(v1)):\n        if h0:\n            v3 += 1', despues='for v0 in range(len(v1)):\n    v3 += len([v2 for v2 in range(v0 + 1, len(v1)) if h0])', doc='Nació el 2026-12-16 de fundir `aprendida_b015b1` y `aprendida_b015b1`; aceleró `pares_con_suma`, que ninguna de las dos cubría.')

_G_general_f78097 = MoleculaGeneral(antes='for v0 in range(h0):\n    for v1 in range(v0 + 1, h0):\n        if h1:\n            v2 += 1', despues='for v0 in range(h0):\n    v2 += len([v1 for v1 in range(v0 + 1, h0) if h1])', doc='Nació el 2026-12-16 de fundir `general_6daf94` y `general_6e316c`; aceleró `pares_suman_a`, que ninguna de las dos cubría.')

_G_general_b2fb91 = MoleculaGeneral(antes='for v0 in v1:\n    if v0 == h0:\n        v2 = True', despues='for v0 in v1:\n    if v0 == h0:\n        v2 = True\n        break', doc='Nació el 2026-12-16 de fundir `identidad_78f964` y `identidad_78f964`; aceleró `agrupar_por_primera_por_longitud`, que ninguna de las dos cubría.')

_G_general_285d30 = MoleculaGeneral(antes='v0 = h0\nfor v1 in v2:\n    if v1 not in v0:\n        h1\nreturn len(v0)', despues='return len(list(set(v2)))', doc='Nació el 2026-12-17 de fundir `identidad_46025e` y `identidad_c1af30`; aceleró `conteo_distintos`, que ninguna de las dos cubría.')

_G_general_a6c453 = MoleculaGeneral(antes='v0 = 0\nfor v1 in v2:\n    if v1 == h0:\n        v0 += 1\nreturn v0', despues='return v2.count(h0)', doc='Nació el 2026-12-17 de fundir `identidad_b2530c` y `identidad_b2530c`; aceleró `vecino_mas_frecuente`, que ninguna de las dos cubría.', condiciones=[('h0', 'expresion', 'Name')])

_G_general_74f95a = MoleculaGeneral(antes='v0 = h0\nfor v1 in v2:\n    if v1 not in v0:\n        h1\nreturn len(v0)', despues='return len(sorted(list(set(v2))))', doc='Nació el 2026-12-17 de fundir `identidad_08a0d7` y `identidad_9d4ef1`; aceleró `conteo_distintos`, que ninguna de las dos cubría.')

_G_general_700550 = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    v2 = v1[v0]\n    if h0:\n        v3.append(v2)', despues='for v2 in v1:\n    if h0:\n        v3.insert(0, v2)', doc='Nació el 2026-12-17 de fundir `identidad_bc680c` y `identidad_bc680c`; aceleró `es_palabra_moda`, que ninguna de las dos cubría.')

_G_general_10123f = MoleculaGeneral(antes='for v0 in v1:\n    if h0:\n        v2 = v0', despues='for v3 in range(len(v1)):\n    v0 = v1[v3]\n    if h0:\n        v2 = v0', doc='Nació el 2026-12-17 de fundir `identidad_3225ef` y `identidad_3225ef`; aceleró `mayor_valor_repetido`, que ninguna de las dos cubría.')

_G_general_680bff = MoleculaGeneral(antes='for v0 in v1:\n    if v0 == h0:\n        v2 += 1', despues='v3 = h0 if v1 else None\nfor v0 in v1:\n    if v0 == v3:\n        v2 += 1', doc='Nació el 2026-12-17 de fundir `aprendida_0469f5` y `identidad_460a74`; aceleró `primer_unico`, que ninguna de las dos cubría.')

_G_general_3bfb25 = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    v2 = v1[v0]\n    if h0:\n        v3 += v2', despues='for v2 in v1:\n    if h0:\n        v3 += v2', doc='Nació el 2026-12-17 de fundir `identidad_0ae614` y `identidad_620eb3`; aceleró `caracteres_comunes_unicos`, que ninguna de las dos cubría.')

_G_general_63c037 = MoleculaGeneral(antes='for v0 in range(len(v1)):\n    v2 = v1[v0]\n    if h0:\n        v3 += h1', despues='for v2 in v1:\n    if h0:\n        v3 += h1', doc='Nació el 2026-12-17 de fundir `identidad_0ae614` y `identidad_b7f4ba`; aceleró `caracteres_union_unicos`, que ninguna de las dos cubría.')

_G_general_f35258 = MoleculaGeneral(antes='v0 = 0\nfor v1 in v2:\n    if v1 == h0:\n        v0 += 1\nreturn v0', despues='v0 = []\nv3 = h0 if v2 else None\nfor v1 in v2:\n    if v1 == v3:\n        v0.append(v1)\nreturn len(v0)', doc='Nació el 2026-12-17 de fundir `identidad_895075` y `identidad_895075`; aceleró `veces_del_maximo`, que ninguna de las dos cubría.')

_G_general_3248c6 = MoleculaGeneral(antes="v0 = ''\nfor v1 in v2:\n    v0 += h0\nreturn v0", despues="return ''.join([h0 for v1 in v2])", doc='Nació el 2026-12-17 de fundir `identidad_157d1e` y `identidad_157d1e`; aceleró `caracteres_comunes_unicos`, que ninguna de las dos cubría.')

_G_general_d03c7e = MoleculaGeneral(antes="v0 = ''\nfor v1 in v2:\n    v0 += h0\nreturn v0", despues="return ''.join((h0 for v1 in v2))", doc='Nació el 2026-12-17 de fundir `identidad_cc54ac` y `identidad_cc54ac`; aceleró `caracteres_comunes_unicos`, que ninguna de las dos cubría.')

_G_general_74d07a = MoleculaGeneral(antes='v0 = 0\nfor v1 in v2:\n    if h0:\n        v0 += v1\nreturn v0', despues='return sum([v1 for v1 in v2 if h0][::-1])', doc='Nació el 2026-12-17 de fundir `identidad_306a3d` y `identidad_306a3d`; aceleró `suma_de_unicos`, que ninguna de las dos cubría.')

_G_general_519669 = MoleculaGeneral(antes='v0 = []\nfor v1 in v2:\n    v0.append(h0)\nreturn v0', despues='return [h0 for v1 in v2]', doc='Nació el 2026-12-17 de fundir `identidad_96958e` y `identidad_96958e`; aceleró `k_mayores_cadena_digitos`, que ninguna de las dos cubría.')

_G_general_3f3126 = MoleculaGeneral(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    if h0:\n        v3 = v3 + 1\nreturn v3', despues="return len([v4 for v4, v5 in __import__('collections').Counter(v2).items() if h0])", doc='Nació el 2026-12-17 de fundir `identidad_12e1fa` y `identidad_12e1fa`; aceleró `frecuencia_bipartida`, que ninguna de las dos cubría.')

_G_general_b7a9d6 = MoleculaGeneral(antes='v0 = []\nfor v1 in v2:\n    if v1 not in v0:\n        v0.append(v1)\nv3 = 0\nfor v4 in v0:\n    v5 = 0\n    for v1 in v2:\n        if v1 == v4:\n            v5 += 1\n    if h0:\n        v3 = v3 + v4\nreturn v3', despues="return sum((v4 for v4, v5 in __import__('collections').Counter(v2).items() if h0))", doc='Nació el 2026-12-17 de fundir `identidad_95437c` y `identidad_95437c`; aceleró `suma_valores_frecuencia_impar`, que ninguna de las dos cubría.')

_G_general_59cbec = MoleculaGeneral(antes='v0 = []\nfor v1 in h0:\n    v0.append(v1)', despues='v0 = list(h0)', doc='Nació el 2026-12-17 de fundir `identidad_fef80a` y `molecula_20f82b`; aceleró `agrupar_por_anagrama_ordenado`, que ninguna de las dos cubría.')


GENERALES = {'general_eb5fa9': _G_general_eb5fa9.aplicar, 'general_5e0e0f': _G_general_5e0e0f.aplicar, 'general_5dc1cb': _G_general_5dc1cb.aplicar, 'general_5cfefd': _G_general_5cfefd.aplicar, 'general_78346d': _G_general_78346d.aplicar, 'general_fd10d7': _G_general_fd10d7.aplicar, 'general_a7cccf': _G_general_a7cccf.aplicar, 'general_cf4f85': _G_general_cf4f85.aplicar, 'general_6ee59e': _G_general_6ee59e.aplicar, 'general_61e1a7': _G_general_61e1a7.aplicar, 'general_dddbd1': _G_general_dddbd1.aplicar, 'general_ed343c': _G_general_ed343c.aplicar, 'general_6b4ae5': _G_general_6b4ae5.aplicar, 'general_6daf94': _G_general_6daf94.aplicar, 'general_6e316c': _G_general_6e316c.aplicar, 'general_f78097': _G_general_f78097.aplicar, 'general_b2fb91': _G_general_b2fb91.aplicar, 'general_285d30': _G_general_285d30.aplicar, 'general_a6c453': _G_general_a6c453.aplicar, 'general_74f95a': _G_general_74f95a.aplicar, 'general_700550': _G_general_700550.aplicar, 'general_10123f': _G_general_10123f.aplicar, 'general_680bff': _G_general_680bff.aplicar, 'general_3bfb25': _G_general_3bfb25.aplicar, 'general_63c037': _G_general_63c037.aplicar, 'general_f35258': _G_general_f35258.aplicar, 'general_3248c6': _G_general_3248c6.aplicar, 'general_d03c7e': _G_general_d03c7e.aplicar, 'general_74d07a': _G_general_74d07a.aplicar, 'general_519669': _G_general_519669.aplicar, 'general_3f3126': _G_general_3f3126.aplicar, 'general_b7a9d6': _G_general_b7a9d6.aplicar, 'general_59cbec': _G_general_59cbec.aplicar}
