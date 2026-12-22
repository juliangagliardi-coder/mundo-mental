"""Identidades: descubrir reglas de rendimiento sin modelo, enumerando expresiones y agrupándolas por comportamiento.

Idea de Ruler (Nandi et al., OOPSLA 2021) y QuickSpec (Smallbone et al.): se enumeran expresiones pequeñas de una
gramática, se evalúan todas con las MISMAS entradas y su «vector característico» (las salidas) las agrupa: dos
expresiones con el mismo vector probablemente son equivalentes. Aquí se añade el coste: dentro de cada grupo se mide
cada expresión con una entrada grande y cada pareja lenta → rápida (al menos `--factor` veces) es una regla candidata
que nadie ha escrito. Después se verifica con muchas más entradas (y casos frontera) antes de darla por buena.

    python entrenamiento/identidades.py [--factor 2] [--salida datos/identidades.jsonl]
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent

# Gramática: plantillas con un hueco {X} (una lista de enteros) que se componen hasta profundidad 2.
LISTA_A_LISTA = [
    "sorted({X})", "list(reversed({X}))", "{X}[::-1]", "sorted(set({X}))", "list(dict.fromkeys({X}))",
    "[v for v in {X} if v > 0]", "list(filter(lambda v: v > 0, {X}))", "[v * 2 for v in {X}]",
    "list(map(lambda v: v * 2, {X}))", "sorted({X}, reverse=True)", "sorted({X})[::-1]", "list({X})",
    "[v for i, v in enumerate({X}) if v not in {X}[:i]]", "[v for v in {X} if {X}.count(v) == 1]", "[v for v in {X} if {X}.count(v) > 1]",
    "{X}[1:]", "{X}[:-1]", "sorted({X})[:3]", "__import__('heapq').nsmallest(3, {X})",
    "[v for v in sorted(set({X}))]", "list(set({X}))",
]
LISTA_A_VALOR = [
    "len({X})", "sum({X})", "max({X}, default=None)", "min({X}, default=None)", "{X}.count(0)",
    "sum(1 for v in {X} if v == 0)", "len([v for v in {X} if v == 0])", "0 in {X}", "0 in set({X})",
    "any(v == 0 for v in {X})", "len(set({X}))", "len(dict.fromkeys({X}))", "sorted({X})[-1] if {X} else None",
    "sorted({X})[0] if {X} else None", "sum(v for v in {X} if v > 0)", "sum([v for v in {X} if v > 0])",
    "len({X}) == len(set({X}))", "all({X}.count(v) == 1 for v in {X})", "sum(1 for _ in {X})",
    "{X} == sorted({X})", "all({X}[i] <= {X}[i + 1] for i in range(len({X}) - 1))",
    "sum({X}) / len({X}) if {X} else None", "__import__('statistics').fmean({X}) if {X} else None",
    "max(range(len({X})), key={X}.__getitem__) if {X} else None", "{X}.index(max({X})) if {X} else None",
    "sorted({X})[len({X}) // 2] if {X} else None", "len([v for v in {X} if v > 0]) > 0", "any(v > 0 for v in {X})",
    "len(set({X})) < len({X})", "any(-v in set({X}) and (v != 0 or {X}.count(0) > 1) for v in {X})",
]
# Vocabulario para que el sistema COMPONGA solo las formas O(n) basadas en contar (Counter): agregadores, expresiones
# sobre la cuenta `c` y condiciones. Nada de fórmulas concretas escritas a mano: las combinaciones salen solas.
AGREGADORES = ["sum({E} for c in __import__('collections').Counter({X}).values())",
               "max(({E} for c in __import__('collections').Counter({X}).values()), default=0)",
               "any({E} for c in __import__('collections').Counter({X}).values())"]
# Expresiones sobre la cuenta `c`, combinadas desde piezas mínimas (ninguna fórmula escrita entera).
_PIEZAS_CUENTA = ["c", "(c - 1)", "(c + 1)", "1", "2"]
EXPRESIONES_CUENTA = sorted({e for a in _PIEZAS_CUENTA for b in _PIEZAS_CUENTA for e in (
    a, f"{a} * {b}", f"{a} * {b} // 2", f"{a} // 2", f"{a} % 2", f"{a} > 1", f"{a} == 1")} - {"1", "2"})
SELECTORES = ["[v for v, c in __import__('collections').Counter({X}).items() if {C}]",
              "sum(v for v, c in __import__('collections').Counter({X}).items() if {C})",
              "sorted(v for v, c in __import__('collections').Counter({X}).items() if {C})",
              "len([v for v, c in __import__('collections').Counter({X}).items() if {C}])"]
CONDICIONES_CUENTA = ["c > 1", "c == 1", "c >= 3", "c % 2 == 0"]


# Respuestas por defecto para la lista vacía, y otras piezas sueltas que el código real usa mucho.
DEFECTOS = ["0", "None", "-1"]
CON_DEFECTO = ["max({X})", "min({X})", "sum({X}) / len({X})", "__import__('collections').Counter({X}).most_common(1)[0][0]",
               "max({X}, key={X}.count)", "sorted({X})[len({X}) // 2]", "{X}[0]", "{X}[-1]", "max({X}) - min({X})"]
# Vecinos: cada elemento con el siguiente (el código real lo escribe con `for i in range(1, len(xs))`).
OPERACIONES_VECINOS = ["b - a", "a + b", "abs(b - a)", "a * b", "max(a, b)"]
COMPARACIONES_VECINOS = ["a < b", "a > b", "a == b", "a <= b", "a != b", "b == a + 1"]
VECINOS = ([f"sum({c} for a, b in zip({{X}}, {{X}}[1:]))" for c in COMPARACIONES_VECINOS]
           + [f"all({c} for a, b in zip({{X}}, {{X}}[1:]))" for c in COMPARACIONES_VECINOS]
           + [f"any({c} for a, b in zip({{X}}, {{X}}[1:]))" for c in COMPARACIONES_VECINOS]
           + [f"[{o} for a, b in zip({{X}}, {{X}}[1:])]" for o in OPERACIONES_VECINOS]
           + [f"max(({o} for a, b in zip({{X}}, {{X}}[1:])), default=0)" for o in OPERACIONES_VECINOS]
           + [f"min(({o} for a, b in zip({{X}}, {{X}}[1:])), default=0)" for o in OPERACIONES_VECINOS]
           + [f"[b for a, b in zip({{X}}, {{X}}[1:]) if {c}]" for c in COMPARACIONES_VECINOS]
           + [f"next((i + 1 for i, (a, b) in enumerate(zip({{X}}, {{X}}[1:])) if {c}), -1)" for c in COMPARACIONES_VECINOS])
# Una característica por elemento (palabras sobre todo) para combinar con max/min/sorted(key=), filtros y diccionarios.
CARACTERISTICAS = ["len(w)", "len(set(w))", "w[::-1]", "w.lower()", "w == w[::-1]", "w.lower() == w.lower()[::-1]", "w[:1]", "w[-1:]",
                   "sum(c > 1 for c in __import__('collections').Counter(w).values())", "len(w) != len(set(w))"]
POR_ELEMENTO = ([f"{{{{w: {F} for w in {{X}}}}}}" for F in CARACTERISTICAS]
                + [f"max({{X}}, key=lambda w: {F}) if {{X}} else ''" for F in CARACTERISTICAS]
                + [f"min({{X}}, key=lambda w: {F}) if {{X}} else ''" for F in CARACTERISTICAS]
                + [f"sorted({{X}}, key=lambda w: {F})" for F in CARACTERISTICAS]
                + [f"[w for w in {{X}} if {F}]" for F in CARACTERISTICAS if "==" in F or "!=" in F]
                + [f"sorted({{{{w for w in {{X}} if {F}}}}})" for F in CARACTERISTICAS if "==" in F or "!=" in F]
                + [f"list(dict.fromkeys(w for w in {{X}} if {F}))" for F in CARACTERISTICAS if "==" in F or "!=" in F])
# Agregar una medida numérica de cada elemento: acumulados, total y rango (máximo menos mínimo).
MEDIDAS = ["len(w)", "len(w) + 1", "len(set(w))"]
AGREGADOS_POR_ELEMENTO = ([f"list(__import__('itertools').accumulate({M} for w in {{X}}))" for M in MEDIDAS]
                          + [f"sum({M} for w in {{X}})" for M in MEDIDAS]
                          + [f"max({M} for w in {{X}}) - min({M} for w in {{X}}) if {{X}} else 0" for M in MEDIDAS]
                          + [f"max(({M} for w in {{X}}), default=0) - min(({M} for w in {{X}}), default=0)" for M in MEDIDAS])
# Agrupar las palabras por una medida elegida entre las más (o menos) frecuentes: {medida: [palabras con esa medida]}.
ELECCIONES_FRECUENTES = ["min(c, key=lambda n: (-c[n], n))", "max(c, key=lambda n: (c[n], n))",
                         "min(c, key=lambda n: (c[n], n))", "max(c, key=lambda n: (c[n], -n))"]
AGRUPAR_POR_MEDIDA_FRECUENTE = [
    f"(lambda c: (lambda m: {{{{m: [w for w in {{X}} if {M} == m]}}}})({E}))(__import__('collections').Counter({M} for w in {{X}})) if {{X}} else {{{{}}}}"
    for M in ("len(w)", "len(set(w))") for E in ELECCIONES_FRECUENTES]
INDICES = ["{X}.index(max({X}, key={X}.count)) if {X} else -1", "{X}.index(min({X}, key={X}.count)) if {X} else -1",
           "{{v: i for i, v in enumerate({X})}}", "{{v: i for i, v in reversed(list(enumerate({X})))}}",
           "len({X}) - 1 - {X}[::-1].index(max({X})) if {X} else -1", "{X}.index(max({X})) if {X} else -1",
           "len({X}) - 1 - {X}[::-1].index(min({X})) if {X} else -1", "{X}.index(min({X})) if {X} else -1",
           "(lambda c: min(c, key=lambda w: (c[w], w)) if c else '')(__import__('collections').Counter({X}))",
           "(lambda c: max(c, key=lambda w: (c[w], w)) if c else '')(__import__('collections').Counter({X}))",
           "(lambda c: next((i for i, v in enumerate({X}) if c[v] == 1), -1))(__import__('collections').Counter({X}))",
           "(lambda c: next((v for v in {X} if c[v] == 1), None))(__import__('collections').Counter({X}))"]
TRAMOS = ["[len(list(g)) for _, g in __import__('itertools').groupby({X})]", "[k for k, _ in __import__('itertools').groupby({X})]",
          "max((len(list(g)) for _, g in __import__('itertools').groupby({X})), default=0)",
          "[(k, len(list(g))) for k, g in __import__('itertools').groupby({X})]"]
PARTICIONES = ([f"{{{{True: [w for w in {{X}} if {F}], False: [w for w in {{X}} if not ({F})]}}}}"
                for F in CARACTERISTICAS if "==" in F or "!=" in F]
               + ["(lambda c: {{n: [w for w in c if c[w] == n] for n in sorted(set(c.values()))}})(__import__('collections').Counter({X}))",
                  "(lambda c: {{n: [w for w in c if c[w] == n] for n in set(c.values())}})(__import__('collections').Counter({X}))",
                  "{{w: sum(c > 1 for c in __import__('collections').Counter(w).values()) for w in {X} if len(w) != len(set(w))}}"])
VENTANAS = ["[round(sum({X}[i:i + 3]) / 3, 2) for i in range(len({X}) - 2)]",
            "[round(sum({X}[i:i + 3]) / 3) for i in range(len({X}) - 2)]",
            "[sum({X}[i:i + 3]) / 3 for i in range(len({X}) - 2)]"]
MODULOS = [f"(lambda c: sum(v * (v - 1) // 2 for v in c.values()))(__import__('collections').Counter("
           f"[0] + [s % {m} for s in __import__('itertools').accumulate({{X}})]))" for m in (2, 3, 4, 5)]
def _t(plantilla: str) -> str:
    """Plantilla legible: `$X` es el hueco y las llaves del texto (f-strings, diccionarios) se duplican para `.format`."""
    return plantilla.replace("{", "{{").replace("}", "}}").replace("$X", "{X}")


_CUENTA = "__import__('collections').Counter($X)"
_CONTADOR = "__import__('collections').Counter({N}).values()"


def _ventanas_unidas() -> list:
    """Medias, sumas y extremos de ventanas deslizantes, ya formateados y unidos con un separador (informes de texto)."""
    salida = []
    for union, w in itertools.product(["'; '", "', '", "' '", "','"], (2, 3, 4)):
        media, suma = f"sum($X[i:i + {w}]) / {w}", f"sum($X[i:i + {w}])"
        for medida, formato in ((media, ":.2f"), (media, ":.1f"), (media, ""), (suma, ""),
                                (f"max($X[i:i + {w}])", ""), (f"min($X[i:i + {w}])", "")):
            salida.append(_t(union + ".join(f'{" + medida + formato + "}' for i in range(len($X) - " + str(w - 1) + "))"))
        salida.append(_t(union + ".join(str(round(" + media + ", 2)) for i in range(len($X) - " + str(w - 1) + "))"))
    return salida


def _rangos() -> list:
    """Tramos de valores consecutivos (v, v+1, v+2...): la clave `valor - posición` es la misma dentro de un tramo."""
    salida = []
    for base in ("sorted(set($X))", "$X"):
        tramos = ("[[v for _, v in grp] for _, grp in __import__('itertools').groupby(enumerate(" + base
                  + "), lambda t: t[1] - t[0])]")
        for separador in ("-", "->", "..", ":"):
            salida.append("[f'{g[0]}" + separador + "{g[-1]}' if len(g) > 1 else str(g[0]) for g in " + tramos + "]")
        salida += [f"[(g[0], g[-1]) for g in {tramos}]", f"[len(g) for g in {tramos}]", tramos,
                   f"max((len(g) for g in {tramos}), default=0)", f"len({tramos})"]
    return [_t(e) for e in salida]


def _agrupaciones_de_palabras() -> list:
    """Diccionarios de palabras: por cuántas veces aparecen, por una propiedad numérica de cada una, por cumplir algo."""
    salida = []
    for interior, claves in itertools.product(
            ("[w for w in c if c[w] == n]", "sorted(w for w in c if c[w] == n)", "sorted((w for w in c if c[w] == n), reverse=True)"),
            ("dict.fromkeys(c.values())", "sorted(set(c.values()))", "sorted(set(c.values()), reverse=True)")):
        salida.append("(lambda c: {n: " + interior + " for n in " + claves + "})(" + _CUENTA + ")")
    normas = ["w", "w.lower()", "(l for l in w if l.isalpha())", "(l.lower() for l in w if l.isalpha())"]
    propiedades = ["sum(c > 1 for c in " + _CONTADOR + ")", "sum(c - 1 for c in " + _CONTADOR + ")",
                   "max(" + _CONTADOR + ", default=0)"]
    for norma, propiedad in itertools.product(normas, propiedades):
        p = propiedad.format(N=norma)
        # Con filtro (solo las palabras con propiedad distinta de cero; `dict.fromkeys` quita los duplicados) y sin él.
        salida += ["{w: n for w in dict.fromkeys($X) for n in [" + p + "] if " + cond + "}" for cond in ("n", "n > 1")]
        salida.append("{w: " + p + " for w in $X}")
    for F in CARACTERISTICAS:  # cuántas palabras cumplen una característica y cuántas no (claves True y False)
        if "==" in F or "!=" in F:
            salida.append("{True: sum(" + F + " for w in $X), False: sum(not (" + F + ") for w in $X)}")
            salida.append("{True: sum(" + F + " for w in $X), False: len($X) - sum(" + F + " for w in $X)}")
    return [_t(e) for e in salida]


NUEVAS = _ventanas_unidas() + _rangos() + _agrupaciones_de_palabras()

SUELTAS = AGREGADOS_POR_ELEMENTO + AGRUPAR_POR_MEDIDA_FRECUENTE + VECINOS + PARTICIONES + VENTANAS + NUEVAS + MODULOS + POR_ELEMENTO + [i.replace("{{", "{").replace("}}", "}") if False else i for i in INDICES] + TRAMOS + ["min(set(range(len({X}) + 1)) - set({X}))", "max(map(len, {X}), default=0)", "len(max({X}, key=len, default=''))",
           "max({X}, key=len) if {X} else ''", "' '.join({X})", "''.join({X})", "sorted({X}, key=len)",
           "[w for w in {X} if len(w) > 3]", "sum(map(len, {X}))", "[w.upper() for w in {X}]", "[len(w) for w in {X}]",
           "sorted({X}, key=lambda w: (len(w), w))", "[w[::-1] for w in {X}]", "[w for w in {X} if w == w[::-1]]"]


def compuestas_por_cuenta(x: str = "xs") -> list:
    return ([f"{c.format(X=x)} if {x} else {d}" for c in CON_DEFECTO for d in DEFECTOS]
            + [s.format(X=x) for s in SUELTAS]
            + [a.format(E=e, X=x) for a in AGREGADORES for e in EXPRESIONES_CUENTA]
            + [s.format(C=c, X=x) for s in SELECTORES for c in CONDICIONES_CUENTA])


# Bucles al estilo del código real: acumulador, condición, acción y retorno (programas `def f(xs)` completos).
INICIOS = ["res = []", "res = 0", "res = set()", "res = {}", "res = None", "res = False"]
CONDICIONES = [None, "v > 0", "v == 0", "v not in res", "v in res", "res is None or v > res", "res is None or v < res",
               "xs.count(v) == 1", "xs.count(v) > 1", "v % 2 == 0"]
ACCIONES = ["res.append(v)", "res += v", "res += 1", "res.add(v)", "res = v", "res[v] = res.get(v, 0) + 1",
            "return v", "res = True", "res = True\n            break", "res.insert(0, v)"]
RETORNOS = ["res", "len(res)", "sorted(res)", "list(res)"]
# Cabeceras de bucle tal como aparecen en el código real (por elementos, por índice o con enumerate).
CABECERAS = ["for v in xs:", "for i in range(len(xs)):\n        v = xs[i]", "for i, v in enumerate(xs):"]


# Lo mismo para textos (la mitad de los ejercicios trabajan con cadenas). `xs` es aquí una cadena.
TEXTO_A_TEXTO = [
    "{X}[::-1]", "''.join(reversed({X}))", "{X}.upper()", "''.join(c.upper() for c in {X})", "{X}.replace('a', '')",
    "''.join(c for c in {X} if c != 'a')", "''.join(sorted({X}))", "''.join(dict.fromkeys({X}))",
    "''.join(c for i, c in enumerate({X}) if c not in {X}[:i])", "' '.join({X}.split())", "{X}.lower()",
    "''.join(c for c in {X} if c not in 'aeiou')", "{X}.translate(str.maketrans('', '', 'aeiou'))",
    "''.join(c for c in {X} if c.isdigit())", "''.join(filter(str.isdigit, {X}))", "{X}.strip()", "{X}[1:]",
]
# Palabras y caracteres: piezas típicas del código real sobre un texto.
TEXTO_PALABRAS = [
    "list(__import__('itertools').accumulate(map(ord, {X})))", "list(__import__('itertools').accumulate(ord(c) for c in {X}))",
    "sum(map(ord, {X}))",
    "(lambda c: next((i for i, v in enumerate({X}) if c[v] == 1), -1))(__import__('collections').Counter({X}))",
    "(lambda c: next((v for v in {X} if c[v] == 1), ''))(__import__('collections').Counter({X}))",
    "min({X}[i:] + {X}[:i] for i in range(len({X}))) if {X} else ''",
    "__import__('re').sub(r'(?<=\\S) +', ' ', {X})",
    "__import__('re').sub(r'(?<=[^ ]) +', ' ', {X})",
    "{X}.split()", "len({X}.split())", "' '.join(reversed({X}.split()))", "' '.join({X}.split()[::-1])",
    "' '.join(sorted({X}.split()))", "max({X}.split(), key=len) if {X}.split() else ''", "{X}.title()",
    "{X}.swapcase()", "{X}.capitalize()", "' '.join(w[::-1] for w in {X}.split())", "' '.join(w.capitalize() for w in {X}.split())",
    "__import__('collections').Counter({X}).most_common(1)[0][0] if {X} else ''",
    "dict(__import__('collections').Counter({X}))", "dict(__import__('collections').Counter({X}.split()))",
    "len(set({X}.split()))", "sorted(set({X}))", "''.join(sorted(set({X})))", "[w for w in {X}.split() if len(w) > 3]",
    "sum(1 for w in {X}.split() if w == w[::-1])", "max(map(len, {X}.split()), default=0)", "{X}.split()[-1] if {X}.split() else ''",
    "''.join(w[0] for w in {X}.split())", "next((c for c in {X} if {X}.count(c) == 1), '')",
    "(lambda d: next((c for c in {X} if d[c] == 1), ''))(__import__('collections').Counter({X}))",
    "sum(c.isupper() for c in {X})", "sum(c.isalpha() for c in {X})", "''.join(c for c in {X} if c.isalpha())",
]
TEXTO_A_VALOR = [
    "len({X})", "{X}.count('a')", "sum(1 for c in {X} if c == 'a')", "len([c for c in {X} if c == 'a'])",
    "len({X}.split())", "'a' in {X}", "any(c == 'a' for c in {X})", "{X}.find('a')", "len(set({X}))",
    "len(dict.fromkeys({X}))", "{X} == {X}[::-1]", "all({X}[i] == {X}[-1 - i] for i in range(len({X}) // 2))",
    "{X}.startswith('a')", "{X}[:1] == 'a'", "sum(c.isdigit() for c in {X})", "sum(1 for c in {X} if c.isdigit())",
    "len([c for c in {X} if c in 'aeiou'])", "sum(1 for c in {X} if c in 'aeiou')", "sum(map({X}.count, 'aeiou'))",
    "max({X}, key={X}.count) if {X} else None", "max(set({X}), key={X}.count) if {X} else None",
    "__import__('collections').Counter({X}).most_common(1)[0][0] if {X} else None", "{X}.isdigit()",
    "all(c.isdigit() for c in {X}) and len({X}) > 0", "' ' in {X}", "{X}.count(' ') + 1 if {X} else 0",
]
INICIOS_TEXTO = ["res = ''", "res = 0", "res = []", "res = set()", "res = False"]
CONDICIONES_TEXTO = [None, "v == 'a'", "v not in res", "v in 'aeiou'", "v.isdigit()", "xs.count(v) == 1", "v != ' '"]
ACCIONES_TEXTO = ["res += v", "res = v + res", "res += 1", "res.append(v)", "res.add(v)", "res = True",
                  "res = True\n            break"]
RETORNOS_TEXTO = ["res", "len(res)", "''.join(res)"]


# Bucles anidados sobre pares (i < j): la forma cuadrática típica de «buscar pares» o «hay repetidos».
INICIOS_PARES = ["res = False", "res = 0", "res = []"]
CONDICIONES_PARES = ["xs[i] == xs[j]", "xs[i] + xs[j] == 0", "xs[i] > xs[j]"]
ACCIONES_PARES = ["res = True", "res += 1", "res.append(xs[i])"]
RETORNOS_PARES = ["res", "len(res)", "sorted(res)", "sorted(set(res))"]


# Prefijos: para cada posición, un acumulado de todo lo anterior (la otra forma cuadrática típica).
INICIOS_PREFIJO = ["0", "xs[0]", "float('-inf')", "float('inf')"]
OPERACIONES_PREFIJO = ["acc + xs[j]", "max(acc, xs[j])", "min(acc, xs[j])"]
# Vocabulario rápido: accumulate con una función de dos argumentos (se combinan solas).
FUNCIONES_ACUMULAR = ["None", "max", "min"]


def bucles_prefijo() -> list:
    salida = []
    for inicio, op in itertools.product(INICIOS_PREFIJO, OPERACIONES_PREFIJO):
        salida.append(f"def f(xs):\n    res = []\n    for i in range(len(xs)):\n        acc = {inicio}\n"
                      f"        for j in range(i + 1):\n            acc = {op}\n        res.append(acc)\n    return res")
    return salida


def compuestas_por_acumulado(x: str = "xs") -> list:
    salida = []
    for f in FUNCIONES_ACUMULAR:
        base = f"list(__import__('itertools').accumulate({x}{'' if f == 'None' else ', ' + f}))"
        salida += [base, f"{base}[1:]", f"max({base}, default=None)"]
    return salida


# Diccionarios de frecuencias construidos a mano (a menudo con `xs.count(v)` dentro del bucle: cuadrático).
CUERPOS_DICCIONARIO = [
    "res[v] = xs.count(v)", "if v not in res:\n            res[v] = xs.count(v)",
    "if v not in res:\n            res[v] = 0\n        res[v] += 1", "res[v] = res.get(v, 0) + 1",
    "if v in res:\n            res[v] += 1\n        else:\n            res[v] = 1",
]
FILTROS_DICCIONARIO = ["res", "{k: c for k, c in res.items() if c > 1}", "{k: c for k, c in res.items() if c == 1}",
                       "[k for k, c in res.items() if c > 1]", "max(res, key=res.get) if res else None"]


def bucles_diccionario() -> list:
    return [f"def f(xs):\n    res = {{}}\n    for v in xs:\n        {cuerpo}\n    return {ret}"
            for cuerpo, ret in itertools.product(CUERPOS_DICCIONARIO, FILTROS_DICCIONARIO)]


def compuestas_por_diccionario(x: str = "xs") -> list:
    cuenta = f"__import__('collections').Counter({x})"
    salida = [f"dict({cuenta})", f"max({cuenta}, key={cuenta}.get) if {x} else None"]
    salida += [f"{{k: c for k, c in {cuenta}.items() if {c}}}" for c in CONDICIONES_CUENTA]
    salida += [f"(lambda d: max(d, key=d.get) if d else None)({cuenta})"]
    return salida


# Transformar y filtrar (la comprensión), y unir texto: mejoras pequeñas (1,3-2×) pero muy frecuentes en código real.
EXPRESIONES_MAPA = ["v", "v * 2", "v + 1", "abs(v)", "v % 3", "str(v)", "-v"]
CONDICIONES_MAPA = [None, "v > 0", "v % 2 == 0", "v != 0"]


def bucles_mapa() -> list:
    salida = []
    for e, c in itertools.product(EXPRESIONES_MAPA, CONDICIONES_MAPA):
        cuerpo = f"res.append({e})" if c is None else f"if {c}:\n            res.append({e})"
        salida.append(f"def f(xs):\n    res = []\n    for v in xs:\n        {cuerpo}\n    return res")
        texto = f"res += str({e})" if c is None else f"if {c}:\n            res += str({e})"
        salida.append(f"def f(xs):\n    res = ''\n    for v in xs:\n        {texto}\n    return res")
    return salida


def compuestas_por_mapa(x: str = "xs") -> list:
    salida = []
    for e, c in itertools.product(EXPRESIONES_MAPA, CONDICIONES_MAPA):
        filtro = "" if c is None else f" if {c}"
        salida += [f"[{e} for v in {x}{filtro}]", f"''.join(str({e}) for v in {x}{filtro})",
                   f"''.join([str({e}) for v in {x}{filtro}])"]
    return salida


# Invariantes: una expresión que no depende de `v`, dentro del bucle o calculada una vez antes. La gramática tiene las
# dos variantes; que son equivalentes (y cuándo no, p. ej. con la lista vacía) lo decide la comparación de salidas.
INVARIANTES = ["max(xs)", "min(xs)", "sum(xs) / len(xs)", "len(xs)", "sorted(xs)[len(xs) // 2]", "set(xs)"]
USOS_INVARIANTE = ["v < {X}", "v == {X}", "v > {X}", "v in {X}"]
PRECALCULOS = [None, "m = {X}", "m = {X} if xs else None"]


def bucles_invariante() -> list:
    salida = []
    for inv, uso, pre, accion, ret in itertools.product(INVARIANTES, USOS_INVARIANTE, PRECALCULOS,
                                                        ["res.append(v)", "res += 1"], ["res", "len(res)"]):
        inicio = "res = []" if "append" in accion else "res = 0"
        cond = uso.format(X="m" if pre else inv)
        previa = f"    {pre.format(X=inv)}\n" if pre else ""
        salida.append(f"def f(xs):\n    {inicio}\n{previa}    for v in xs:\n        if {cond}:\n            {accion}\n"
                      f"    return {ret}")
    return salida


def bucles_pares() -> list:
    salida = []
    for inicio, cond, accion, ret in itertools.product(INICIOS_PARES, CONDICIONES_PARES, ACCIONES_PARES, RETORNOS_PARES):
        salida.append(f"def f(xs):\n    {inicio}\n    for i in range(len(xs)):\n        for j in range(i + 1, len(xs)):\n"
                      f"            if {cond}:\n                {accion}\n    return {ret}")
    return salida


def bucles(textos: bool = False) -> list:
    """Funciones `f(xs)` con un bucle de acumulación (las que el sistema tiene que aprender a acelerar)."""
    salida = []
    gramatica = ((INICIOS_TEXTO, CONDICIONES_TEXTO, ACCIONES_TEXTO, RETORNOS_TEXTO) if textos
                 else (INICIOS, CONDICIONES, ACCIONES, RETORNOS))
    for inicio, cond, accion, ret, cabecera in itertools.product(*gramatica, CABECERAS):
        cuerpo = f"        {accion}" if cond is None else f"        if {cond}:\n            {accion}"
        if cond is None:
            cuerpo = cuerpo.replace("\n            ", "\n        ")
        salida.append(f"def f(xs):\n    {inicio}\n    {cabecera}\n{cuerpo}\n    return {ret}")
    return salida


def _como_funcion(expresion: str) -> str:
    return f"def f(xs):\n    return {expresion}"


def expresiones(textos: bool = False) -> list:
    """Todas las expresiones de profundidad ≤ 2 sobre la variable `xs` (lista de enteros, o texto con `textos`)."""
    a_lista, a_valor = (TEXTO_A_TEXTO, TEXTO_A_VALOR + TEXTO_PALABRAS) if textos else (LISTA_A_LISTA, LISTA_A_VALOR)
    listas = ["xs"] + [p.format(X="xs") for p in a_lista]
    listas += [p.format(X=f"({q.format(X='xs')})") for p, q in itertools.product(a_lista, repeat=2)]
    valores = [p.format(X=f"({l})" if l != "xs" else l) for p in a_valor for l in listas]
    if not textos:
        valores += (compuestas_por_cuenta() + compuestas_por_acumulado() + compuestas_por_diccionario()
                    + compuestas_por_mapa())
    return listas + valores


def _entradas(rng: random.Random, textos=False) -> list:
    if textos == "palabras":  # listas de palabras
        # Con mayúsculas y caracteres que no son letras: sin ellos `w` y `w.lower()` o `isalpha` darían el mismo vector.
        voc = ["a", "ab", "aba", "abc", "b", "bb", "casa", "oso", "", "xyz", "aa", "Aa", "a1a", "Oso", "1a1"]
        return [[], ["a"], ["ab", "ab"], ["abc", "a"], ["oso", "casa"]] + [
            [rng.choice(voc) for _ in range(rng.randint(0, 7))] for _ in range(31)]
    if textos:
        casos = ["", "a", "aa", "ab", "ba", " ", "a b", "aeiou", "1a2", "aba", "  a  "]
        return casos + ["".join(rng.choice("ab e1 o") for _ in range(rng.randint(0, 10))) for _ in range(26)]
    casos = [[], [0], [1], [-1], [0, 0], [1, 2], [2, 1], [3, 3, 3], [1, -1, 1], [0, 1, 0, 2]]
    for _ in range(26):
        casos.append([rng.randint(-4, 4) for _ in range(rng.randint(0, 9))])
    return casos


def _ejecutable(codigo: str):
    """Una función f(xs) a partir de una expresión o de un programa `def f(xs)`."""
    if codigo.startswith("def f("):
        espacio = {}
        exec(compile(codigo, "<identidad>", "exec"), espacio)  # noqa: S102 - programas que genera este mismo módulo
        return espacio["f"]
    compilado = compile(codigo, "<identidad>", "eval")
    # Las variables van en el diccionario GLOBAL: un generador (`sum(1 for v in xs if xs.count(v) > 1)`) tiene su
    # propio ámbito y no ve las locales de eval (17-dic: todas esas formas daban NameError en silencio).
    return lambda xs: eval(compilado, {"xs": xs})  # noqa: S307


def _valor_ejecutable(fn, xs):
    try:
        r = fn(xs[:])
        return ("ok", type(r).__name__, repr(r))
    except Exception as err:  # noqa: BLE001
        return ("exc", type(err).__name__)


def _valor(codigo, xs):
    return _valor_ejecutable(lambda entrada: _ejecutable(codigo)(entrada), xs)


def vector(codigo: str, entradas: list) -> tuple:
    programa = codigo.startswith("def f(")
    try:
        compilado = compile(codigo, "<identidad>", "exec" if programa else "eval")
    except Exception as err:  # noqa: BLE001
        fallo = ("exc", type(err).__name__)
        return tuple(fallo for _ in entradas)

    def ejecutar(xs):
        if programa:
            espacio = {}
            exec(compilado, espacio)  # noqa: S102 - programas que genera este mismo módulo
            return espacio["f"](xs)
        return eval(compilado, {"xs": xs})  # noqa: S307

    return tuple(_valor_ejecutable(ejecutar, xs) for xs in entradas)


def coste(codigo: str, grande: list, repeticiones: int = 3) -> float:
    """Mejor tiempo con `grande`. Escalonado: primero con 100 elementos; si eso ya tarda más de 0,2 s (expresiones
    cúbicas compuestas), no se mide con la grande (tardaría horas) y su coste se extrapola como cúbico."""
    try:
        fn = _ejecutable(codigo)
    except Exception:  # noqa: BLE001
        return float("inf")
    pequena = grande[:100]
    inicio = time.perf_counter()
    try:
        fn(pequena[:])
    except Exception:  # noqa: BLE001
        return float("inf")
    t_pequena = time.perf_counter() - inicio
    if t_pequena > 0.2:
        return t_pequena * (len(grande) / len(pequena)) ** 3
    mejor = float("inf")
    for _ in range(repeticiones):
        xs = grande[:]
        inicio = time.perf_counter()
        try:
            fn(xs)
        except Exception:  # noqa: BLE001
            return float("inf")
        mejor = min(mejor, time.perf_counter() - inicio)
    return mejor


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--factor", type=float, default=2.0)
    parser.add_argument("--salida", type=Path, default=AQUI / "datos" / "identidades.jsonl")
    parser.add_argument("--textos", action="store_true", help="la variable es un texto en vez de una lista de enteros")
    parser.add_argument("--bucles", action="store_true",
                        help="solo reglas bucle → expresión (pares lento/rápido para nacer.py, en datos/identidades_pares.jsonl)")
    args = parser.parse_args(argv)
    rng = random.Random(7)
    entradas = _entradas(rng, args.textos)
    exprs = expresiones(args.textos) + (bucles(args.textos) + ([] if args.textos else bucles_pares() + bucles_prefijo() + bucles_diccionario()
                                                              + bucles_mapa() + bucles_invariante())
                                         if args.bucles else [])
    inicio = time.perf_counter()
    grupos = defaultdict(list)
    for e in exprs:
        v = vector(e, entradas)
        if all(x[0] == "exc" for x in v) or len({x for x in v}) == 1:
            continue  # siempre falla o siempre da lo mismo: no dice nada
        grupos[v].append(e)
    print(f"{len(exprs)} expresiones; {len(grupos)} comportamientos distintos; "
          f"{sum(len(g) > 1 for g in grupos.values())} con más de una forma ({time.perf_counter() - inicio:.0f} s)")
    grande = ("".join(rng.choice("abcde fgh1234") for _ in range(400)) if args.textos
              else [rng.randint(-1000, 1000) for _ in range(400)])
    verificacion = _entradas(random.Random(99), args.textos) + (
        ["".join(rng.choice("abcde fgh1234aeiou") for _ in range(rng.randint(0, 60))) for _ in range(80)] if args.textos
        else [[rng.randint(-50, 50) for _ in range(rng.randint(0, 60))] for _ in range(80)])
    reglas = []
    for formas in grupos.values():
        if len(formas) < 2:
            continue
        # Se miden todos los bucles (son lo que hay que aprender a acelerar) y como mucho 12 expresiones.
        medibles = [f for f in formas if f.startswith("def f(")] + [f for f in formas if not f.startswith("def f(")][:12]
        costes = sorted((coste(f, grande), f) for f in medibles)
        rapido_t, rapida = costes[0]
        for t, lenta in costes[1:]:
            if t == float("inf") or t < args.factor * rapido_t:
                continue
            if vector(lenta, verificacion) != vector(rapida, verificacion):
                continue  # el vector corto engañaba: no son equivalentes
            reglas.append({"lenta": lenta, "rapida": rapida, "factor": round(t / rapido_t, 1)})
    reglas.sort(key=lambda r: -r["factor"])
    if args.bucles:  # pares para nacer: el bucle (lento) y la misma función con la expresión rápida
        pares = [{"nombre": "f", "lento": r["lenta"], "rapido": r["rapida"] if r["rapida"].startswith("def f(")
                  else _como_funcion(r["rapida"]), "factor": r["factor"]}
                 for r in reglas if r["lenta"].startswith("def f(")
                 # Devolver la propia entrada en vez de una copia cambia el aliasing y el juez no lo ve: fuera.
                 and r["rapida"].strip() not in ("xs", "list(xs)") and not r["rapida"].endswith("return xs")]
        destino = AQUI / "datos" / ("identidades_pares_textos.jsonl" if args.textos else "identidades_pares.jsonl")
        destino.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in pares), encoding="utf-8")
        print(f"--> {len(pares)} pares bucle -> rapida en {destino}")
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in reglas), encoding="utf-8")
    print(f"--> {len(reglas)} reglas candidatas (>={args.factor}x) en {args.salida}")
    for r in reglas[:25]:
        print(f"  {r['factor']:>7}x  {r['lenta']}  ->  {r['rapida']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
