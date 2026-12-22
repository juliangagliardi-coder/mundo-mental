"""Búsqueda por comportamiento: reescribir una función entera como una expresión que hace lo mismo.

Para cada función de los gimnasios con un solo parámetro (lista o texto) se calcula su «vector característico» (salidas
con las entradas fijas de `identidades.py`) y se busca en la tabla de expresiones enumeradas un grupo con el mismo
vector. La expresión más rápida del grupo da una candidata `def f(xs): return <expresión>`, que pasa por el juez real
(sondeo, estrés y criterio de adopción): coincidir en 36 entradas pequeñas no basta, el juez decide.

Las adoptadas se guardan como pares lento → rápido en `datos/identidades_pares_comportamiento.jsonl`, de donde bebe
`nacer.py` (y así el conocimiento pasa a otras funciones con la misma forma).

    python entrenamiento/comportamiento.py
"""
from __future__ import annotations

import ast
import builtins
import itertools
import json
import random
import string
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
sys.path.insert(0, str(AQUI))

import identidades as I  # noqa: E402
from condiciones import ejercicios  # noqa: E402
from eurekas import _adoptable  # noqa: E402
from entrenamiento.adopciones import registro_vigente  # noqa: E402

SALIDA = AQUI / "datos" / "identidades_pares_comportamiento.jsonl"
REGISTRO = AQUI / "datos" / "comportamiento.jsonl"


# Programas de una pasada con estado (incrementalización, Paige 1982 / Liu 1996): en vez de recalcular algo sobre
# todo lo anterior, se mantiene un valor auxiliar. Rachas, máximo acumulado, Kadane, el primero que se repite...
CONDICIONES_PASO = ["v > p", "v >= p", "v == p", "v != p", "v < p", "v > 0", "v % 2 == 0", "v == p + 1"]


def barridos() -> list:
    """Programas `def f(xs)` de una pasada con una o dos variables de estado."""
    salida = []
    for cond in CONDICIONES_PASO:
        for ret in ("mejor", "actual"):
            salida.append(
                "def f(xs):\n    mejor = actual = 0\n    p = None\n    for v in xs:\n"
                f"        actual = actual + 1 if p is not None and ({cond}) else 1\n"
                f"        mejor = max(mejor, actual)\n        p = v\n    return {ret}")
            salida.append(  # racha que solo cuenta elementos que cumplen (sin elemento previo)
                "def f(xs):\n    mejor = actual = 0\n    p = None\n    for v in xs:\n"
                f"        actual = actual + 1 if ({cond.replace('p', '(p if p is not None else v)')}) else 0\n"
                f"        mejor = max(mejor, actual)\n        p = v\n    return {ret}")
    for ini in ("0", "float('-inf')"):
        for paso in ("max(v, actual + v)", "actual + v", "max(0, actual + v)", "min(v, actual + v)"):
            for ret in ("mejor", "max(mejor, 0)"):
                salida.append(f"def f(xs):\n    mejor = {ini}\n    actual = 0\n    for v in xs:\n        actual = {paso}\n"
                              f"        mejor = max(mejor, actual)\n    return {ret} if xs else 0")
    for vacio in ("None", "-1", "0"):
        salida.append(f"def f(xs):\n    vistos = set()\n    for v in xs:\n        if v in vistos:\n            return v\n"
                      f"        vistos.add(v)\n    return {vacio}")
        salida.append(f"def f(xs):\n    vistos = set()\n    for i, v in enumerate(xs):\n        if v in vistos:\n            return i\n"
                      f"        vistos.add(v)\n    return {vacio}")
        salida.append("def f(xs):\n    s = set(xs)\n    i = 0\n    while i in s:\n        i += 1\n    return i")
    # Pico: el primer elemento mayor que sus vecinos.
    salida.append("def f(xs):\n    for i, v in enumerate(xs):\n        if (i == 0 or v > xs[i - 1]) and (i == len(xs) - 1 or v > xs[i + 1]):\n"
                  "            return i\n    return -1")
    # Racha más larga por encima de la media (la media se calcula una vez, fuera del bucle).
    for cond in ("v > m", "v >= m", "v < m"):
        salida.append(f"def f(xs):\n    if not xs:\n        return 0\n    m = sum(xs) / len(xs)\n    mejor = actual = 0\n"
                      f"    for v in xs:\n        actual = actual + 1 if {cond} else 0\n        mejor = max(mejor, actual)\n    return mejor")
    for condicion, paso in itertools.product(("v % 2 == 0", "v <= 0", "v < 0", "v == 0"), ("1", "v")):
        salida.append(f"""def f(xs):
    a = b = 0
    primeros, segundos = [], []
    for v in xs:
        if {condicion}:
            a += {paso}
        else:
            b += {paso}
        primeros.append(a)
        segundos.append(b)
    return primeros, segundos""")
    # Ventana deslizante sin repetidos (dos punteros con el último índice de cada valor).
    salida.append("def f(xs):\n    ultimo = {}\n    ini = mejor = 0\n    for i, v in enumerate(xs):\n"
                  "        if v in ultimo and ultimo[v] >= ini:\n            ini = ultimo[v] + 1\n        ultimo[v] = i\n"
                  "        mejor = max(mejor, i - ini + 1)\n    return mejor")
    # Tramos de iguales con el índice de comparación como variable: `b` guarda la longitud de cada tramo; lo que se
    # compara con `v` es `xs[<índice>]`, con el índice combinado desde i (posición), len(xs), len(b) y 1.
    indices = ["i - 1", "i - len(b)", "i - len(b) - 1"] + [
        " - ".join(["len(xs)", *c]) for n in (1, 2, 3) for c in itertools.combinations(["i", "len(b)", "1"], n)]
    for indice, op in itertools.product(indices, ("==", "!=", ">", "<")):
        for ret in ("b", "len(b)", "max(b, default=0)"):
            salida.append(f"def f(xs):\n    b = []\n    for i, v in enumerate(xs):\n        if b and v {op} xs[{indice}]:\n"
                          f"            b[-1] += 1\n        else:\n            b.append(1)\n    return {ret}")
    return salida


def programas_texto() -> list:
    """Programas `def f(xs)` sobre un texto: expandir desde un centro mientras los dos lados coincidan."""
    salida = []
    for izq, der in itertools.product(("(len(xs) - 1) // 2", "len(xs) // 2", "len(xs) // 2 - 1"), (1, 0)):
        for ret in ("j - i - 1", "xs[i + 1:j]"):
            salida.append(f"def f(xs):\n    i = {izq}\n    j = i + {der}\n"
                          "    while i >= 0 and j < len(xs) and xs[i] == xs[j]:\n        i -= 1\n        j += 1\n"
                          f"    return {ret}")
    return salida


def _sumas_con_estado() -> list:
    """Consultas de suma sobre pares, tríos y tramos contiguos sin volver a recorrer un prefijo."""
    programas = []
    for objetivo in ("0", "k"):
        firma = "xs" if objetivo == "0" else "xs, k"
        encabezado = f"def f({firma}):\n"
        programas.extend((
            encabezado + f"""    vistos = set()
    for valor in xs:
        if {objetivo} - valor in vistos:
            return True
        vistos.add(valor)
    return False""",
            encabezado + f"""    frecuencias = {{}}
    pares = 0
    for valor in xs:
        pares += frecuencias.get({objetivo} - valor, 0)
        frecuencias[valor] = frecuencias.get(valor, 0) + 1
    return pares""",
            encabezado + f"""    suma = 0
    vistos = {{0}}
    for valor in xs:
        suma += valor
        if suma - {objetivo} in vistos:
            return True
        vistos.add(suma)
    return False""",
            encabezado + f"""    anteriores = {{0: 1}}
    suma = cantidad = 0
    for valor in xs:
        suma += valor
        cantidad += anteriores.get(suma - {objetivo}, 0)
        anteriores[suma] = anteriores.get(suma, 0) + 1
    return cantidad""",
        ))
        for cantidad in (2, 3):
            cuerpo = "    datos = sorted(xs)\n"
            if cantidad == 3:
                cuerpo += f"    for indice in range(len(datos) - 2):\n        meta = {objetivo} - datos[indice]\n"
            izquierda = "indice + 1" if cantidad == 3 else "0"
            meta = "meta" if cantidad == 3 else objetivo
            busqueda = f"""    izquierda, derecha = {izquierda}, len(datos) - 1
    while izquierda < derecha:
        suma = datos[izquierda] + datos[derecha]
        if suma == {meta}:
            return True
        if suma < {meta}:
            izquierda += 1
        else:
            derecha -= 1
"""
            if cantidad == 3:
                busqueda = "".join("    " + linea for linea in busqueda.splitlines(keepends=True))
            programas.append(encabezado + cuerpo + busqueda + "    return False")
        for resto in ("suma", "suma % 2", "suma % 3") if objetivo == "0" else ("suma",):
            programas.append(encabezado + f"""    primera = {{0: 0}}
    mejor = suma = 0
    for fin, valor in enumerate(xs, 1):
        suma += valor
        actual = {resto}
        inicio = primera.get(actual - {objetivo})
        if inicio is not None:
            mejor = max(mejor, fin - inicio)
        primera.setdefault(actual, fin)
    return mejor""")
    return programas


def tabla_pila():
    """Emparejamiento de delimitadores con una pila, incluyendo cruces y caracteres ajenos."""
    pares = ("()", "[]", "{}", "<>")
    entradas = ["", "abc", "(a[b]{c})", "([)]", "[({})]", "(()", "a]b", "<>", "><"]
    entradas += [texto for a, b in pares for texto in (a, b, a + b, b + a, a + a + b + b)]
    programas = []
    for cuantos in range(1, len(pares) + 1):
        for elegidos in itertools.combinations(pares, cuantos):
            cierre = {b: a for a, b in elegidos}
            abre = "".join(cierre.values())
            programas.append(f"""def f(xs):
    cierres = {cierre!r}
    pila = []
    for caracter in xs:
        if caracter in {abre!r}:
            pila.append(caracter)
        elif caracter in cierres:
            if not pila or pila.pop() != cierres[caracter]:
                return False
    return not pila""")
    return entradas, _agrupar(programas, [(e,) for e in entradas], ("xs",))


def candidata_programa(codigo: str, programa: str) -> str:
    """Coloca el cuerpo del programa enumerado en la firma original, evitando colisiones de nombres locales."""
    fn = ast.parse(codigo).body[0]
    prog = ast.parse(programa).body[0]
    parametros = fn.args.posonlyargs + fn.args.args
    nombres = {p.arg: q.arg for p, q in zip(prog.args.args, parametros)}
    nodos = [n for s in prog.body for n in ast.walk(s) if isinstance(n, ast.Name)]
    ocupados = {n.id for n in nodos} | {a.arg for a in parametros + fn.args.kwonlyargs}
    for n in nodos:
        if isinstance(n.ctx, ast.Store) and n.id in nombres.values() and n.id not in nombres:
            nuevo = "_mm_" + n.id
            while nuevo in ocupados:
                nuevo = "_" + nuevo
            nombres[n.id] = nuevo
            ocupados.add(nuevo)
    for n in nodos:
        n.id = nombres.get(n.id, n.id)
    doc = fn.body[:1] if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(
        getattr(fn.body[0], "value", None), ast.Constant) else []
    fn.body = doc + prog.body
    return ast.unparse(ast.fix_missing_locations(fn))


def _sin_alias(formas: list) -> list:
    """Fuera la propia entrada sin copia (`xs`): devolverla en vez de una copia cambia el aliasing y el juez no lo ve."""
    return [f for f in formas if f.replace("(", "").replace(")", "").strip() not in ("xs", "ys")]


def tabla(textos: bool):
    entradas = I._entradas(random.Random(7), textos)
    grupos: dict = {}
    # Para listas de palabras sirve la gramática de listas (sorted, set, Counter... funcionan igual con textos).
    formas = I.expresiones(False if textos == "palabras" else textos)
    if textos is False:
        formas += barridos() + [p for p in _sumas_con_estado() if p.startswith("def f(xs):")]
    elif textos is True:
        formas += programas_texto()
    formas.append("""def f(xs):
    vistos = set()
    resultado = []
    for valor in xs:
        vistos.add(valor)
        resultado.append(len(vistos))
    return resultado""")
    for e in formas:
        v = I.vector(e, entradas)
        if all(x[0] == "exc" for x in v) or len(set(v)) == 1:
            continue
        grupos.setdefault(v, []).append(e)
    return entradas, grupos


def tabla_dos():
    """Lo mismo para funciones de dos listas, con las formas rápidas de `identidades_dos.py`."""
    import identidades_dos as D

    entradas = D._entradas(random.Random(5))
    grupos: dict = {}
    for codigo in D.rapidas():
        try:
            f = D._funcion(codigo)
        except SyntaxError:
            continue
        v = tuple(D._valor(f, xs, ys) for xs, ys in entradas)
        if all(x[0] == "exc" for x in v) or len(set(v)) == 1:
            continue
        grupos.setdefault(v, []).append(codigo.splitlines()[-1].strip()[len("return "):])
    return entradas, grupos


# Lista y un número k: vocabulario de piezas que el código real combina con un umbral, una cuenta o una posición.
FILTROS_K = ["v > k", "v < k", "v >= k", "v == k", "v != k", "v % k == 0 if k else False", "abs(v) > k"]
CON_K = ["sorted(xs)[:k]", "sorted(xs, reverse=True)[:k]", "__import__('heapq').nlargest(k, xs)",
         "__import__('heapq').nsmallest(k, xs)", "sorted(__import__('heapq').nlargest(k, xs))", "xs.count(k)",
         "k in set(xs)", "k in xs", "xs.index(k) if k in xs else -1", "len(xs) - 1 - xs[::-1].index(k) if k in xs else -1",
         "xs[k:] + xs[:k] if xs else []", "xs[-k % len(xs):] + xs[:-k % len(xs)] if xs else []", "xs[::k] if k > 0 else []",
         "[xs[i:i + k] for i in range(0, len(xs), k)] if k > 0 else []", "sum(xs[:k])", "sum(xs[-k:]) if k else 0",
         "max((sum(xs[i:i + k]) for i in range(len(xs) - k + 1)), default=0) if k > 0 else 0",
         "sorted(xs)[k - 1] if 0 < k <= len(xs) else None", "sorted(set(xs))[:k]",
         "[v for v, c in __import__('collections').Counter(xs).items() if c >= k]",
         "[v for v, c in __import__('collections').Counter(xs).items() if c == k]",
         "len([v for v, c in __import__('collections').Counter(xs).items() if c >= k])",
         # Prefijos con umbral: el primer (o último) índice cuya suma acumulada cumple algo.
         "next((i for i, s in enumerate(__import__('itertools').accumulate(xs)) if s > k), -1)",
         "next((i for i, s in enumerate(__import__('itertools').accumulate(xs)) if s >= k), -1)",
         "next((i for i, s in enumerate(__import__('itertools').accumulate(xs)) if s == k), -1)",
         "max((i for i, s in enumerate(__import__('itertools').accumulate(xs)) if s == k), default=-1)",
         "[round(sum(xs[i:i + k]) / k) for i in range(len(xs) - k + 1)] if k > 0 else []",
         "[sum(xs[i:i + k]) for i in range(len(xs) - k + 1)] if k > 0 else []"]


def _ventanas_por_suma() -> list:
    """Longitud de la ventana más corta (o más larga) cuya suma cumple una condición (con 0 o con k). Con las sumas
    acumuladas, la suma de una ventana es una resta; se prueba cada longitud y se para en la primera que sirve."""
    acumuladas = "__import__('itertools').accumulate(xs, initial=0)"
    salida = []
    for cond in ("< 0", "> 0", "== 0", "<= 0", ">= 0", "< k", "<= k", "> k", ">= k", "== k"):
        hay = f"any(P[i + L] - P[i] {cond} for i in range(len(xs) - L + 1))"
        salida.append(f"(lambda P: next((L for L in range(1, len(xs) + 1) if {hay}), 0))(list({acumuladas}))")
        salida.append(f"(lambda P: next((L for L in range(len(xs), 0, -1) if {hay}), 0))(list({acumuladas}))")
    return salida


def esqueletos(tipo: str) -> list[str]:
    """Programas con huecos pequeños y tipados: extremos, umbrales y resultado observado."""
    programas = []
    if tipo == "grafo":
        for retorno in ("componentes", "k - componentes", "max(tamano.values(), default=int(k > 0))", "componentes <= 1"):
            programas.append(f"""def f(xs, k):
    padre = {{}}
    tamano = {{}}
    componentes = k
    for a, b in xs:
        if not (0 <= a < k and 0 <= b < k):
            raise IndexError('vertice fuera del grafo')
        padre.setdefault(a, a)
        padre.setdefault(b, b)
        tamano.setdefault(a, 1)
        tamano.setdefault(b, 1)
        while padre[a] != a:
            padre[a] = padre[padre[a]]
            a = padre[a]
        while padre[b] != b:
            padre[b] = padre[padre[b]]
            b = padre[b]
        if a != b:
            if tamano[a] < tamano[b]:
                a, b = b, a
            padre[b] = a
            tamano[a] += tamano[b]
            componentes -= 1
    return {retorno}""")
        return programas
    if tipo != "k":
        return programas
    # Deque monótona sobre sumas acumuladas: ventana más corta cuyo total supera un umbral (también con negativos).
    for signo, limite, operador in itertools.product((1, -1), ("0", "k"), (">", ">=")):
        programas.append(f"""def f(xs, k):
    from collections import deque
    cola = deque([(0, 0)])
    suma = 0
    mejor = len(xs) + 1
    for fin, v in enumerate(xs, 1):
        suma += {signo} * v
        while cola and suma - cola[0][1] {operador} {limite}:
            inicio, _ = cola.popleft()
            mejor = min(mejor, fin - inicio)
        while cola and suma <= cola[-1][1]:
            cola.pop()
        cola.append((fin, suma))
    return mejor if mejor <= len(xs) else 0""")
    # Extremos de ventanas de ancho fijo; el hueco de retorno decide qué hacer con la secuencia de extremos.
    for operador, retorno in itertools.product(("<=", ">="), ("r", "max(r, default=0)", "min(r, default=0)")):
        programas.append(f"""def f(xs, k):
    from collections import deque
    if k <= 0 or k > len(xs):
        return {'[]' if retorno == 'r' else '0'}
    cola = deque()
    r = []
    for i, v in enumerate(xs):
        while cola and cola[0] <= i - k:
            cola.popleft()
        while cola and xs[cola[-1]] {operador} v:
            cola.pop()
        cola.append(i)
        if i + 1 >= k:
            r.append(xs[cola[0]])
    return {retorno}""")
    # Búsqueda binaria sobre la respuesta: estadístico de orden o capacidad mínima de una partición contigua.
    for rango in ("k", "len(xs) - k + 1"):
        for vacio in ("None", "0", "-1"):
            programas.append(f"""def f(xs, k):
    if k <= 0 or k > len(xs):
        return {vacio}
    izq, der = min(xs), max(xs)
    while izq < der:
        medio = (izq + der) // 2
        if sum(v <= medio for v in xs) >= {rango}:
            der = medio
        else:
            izq = medio + 1
    return izq""")
    programas.append("""def f(xs, k):
    if not xs or k <= 0 or min(xs) < 0:
        return 0
    izq, der = max(xs), sum(xs)
    while izq < der:
        medio = (izq + der) // 2
        grupos, suma = 1, 0
        for v in xs:
            if suma + v > medio:
                grupos += 1
                suma = 0
            suma += v
        if grupos <= k:
            der = medio
        else:
            izq = medio + 1
    return izq""")
    # Ventana fija con suma incremental; y cobertura mínima de un conjunto de valores elegidos.
    for extremo, vacio in itertools.product(("max", "min"), ("None", "0")):
        programas.append(f"""def f(xs, k):
    if k <= 0 or k > len(xs):
        return {vacio}
    suma = mejor = sum(xs[:k])
    for i in range(k, len(xs)):
        suma += xs[i] - xs[i-k]
        mejor = {extremo}(mejor, suma)
    return mejor""")
    for seleccion in ("[v for v, _ in Counter(xs).most_common(k)]", "sorted(set(xs))[:k]", "list(dict.fromkeys(xs))[:k]"):
        programas.append(f"""def f(xs, k):
    from collections import Counter
    if k <= 0 or not xs:
        return 0
    objetivo = set({seleccion})
    conteos = Counter()
    inicio = cubiertos = 0
    mejor = len(xs) + 1
    for fin, v in enumerate(xs):
        if v in objetivo:
            cubiertos += conteos[v] == 0
            conteos[v] += 1
        while cubiertos == len(objetivo):
            mejor = min(mejor, fin - inicio + 1)
            v = xs[inicio]
            if v in objetivo:
                conteos[v] -= 1
                cubiertos -= conteos[v] == 0
            inicio += 1
    return mejor if mejor <= len(xs) else 0""")
    return programas


def tabla_grafo(tipo_arista=tuple):
    rng = random.Random(19)
    entradas = [([], 0), ([], 3), ([(0, 1), (1, 2)], 4), ([(0, 0), (1, 2), (2, 1)], 3)]
    for _ in range(24):
        n = rng.randint(1, 8)
        entradas.append(([(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 12))], n))
    entradas = [([tipo_arista(arista) for arista in aristas], n) for aristas, n in entradas]
    return entradas, _agrupar(esqueletos("grafo"), entradas, ("xs", "k"))


def refinar_esqueletos(archivo, nombre, codigo, formas, entradas, *, intentos=6):
    """CEGIS: los contraejemplos ejecutados eliminan rellenos de huecos antes de volver al juez."""
    from mundo_mental.adopcion import decidir, medir_complejidad
    from mundo_mental.evaluador import EvaluadorAislado

    fuente = archivo.read_text(encoding="utf-8")
    evaluador = EvaluadorAislado(tiempo_limite_s=90, reintento_por_tiempo=2)
    refutaciones = list(entradas)
    probadas = []
    for forma in formas:
        candidata = candidata_programa(codigo, forma)
        if _vector(codigo, nombre, refutaciones) != _vector(candidata, nombre, refutaciones):
            continue
        if len(probadas) >= intentos:
            break
        probadas.append(forma)
        informe = evaluador.evaluar(fuente, fuente.replace(codigo, candidata, 1), nombre, [], ruta_modulo=archivo)
        if decidir(informe, complejidad_original=medir_complejidad(codigo, nombre),
                   complejidad_candidato=medir_complejidad(candidata, nombre)).adoptar:
            return forma, candidata, probadas
        if informe.estado == "divergente" and informe.contraejemplo is not None:
            refutaciones.append(informe.contraejemplo)
    return None, None, probadas


CON_K += _ventanas_por_suma()


def tabla_k():
    rng = random.Random(9)
    entradas = [([], 0), ([], 2), ([1], 1), ([1, 2, 3], 2), ([3, 1, 2, 2], 2), ([5, 5, 1], 0)] + [
        ([rng.randint(-3, 6) for _ in range(rng.randint(0, 9))], rng.randint(0, 4)) for _ in range(34)]
    exprs = list(CON_K) + [f"({e}) if k > 0 else []" for e in CON_K] + [f"({e}) if k > 0 and xs else []" for e in CON_K]
    for f in (f"({c})" for c in FILTROS_K):
        exprs += [f"[v for v in xs if {f}]", f"sum(1 for v in xs if {f})", f"sum(v for v in xs if {f})",
                  f"any({f} for v in xs)", f"all({f} for v in xs)", f"next((v for v in xs if {f}), None)",
                  f"next((v for v in xs if {f}), -1)", f"next((i for i, v in enumerate(xs) if {f}), -1)"]
    exprs += [p for p in _sumas_con_estado() if p.startswith("def f(xs, k):")]
    return entradas, _agrupar(exprs, entradas, ("xs", "k"))


CON_SUB = ["xs.count(k)", "k in xs", "xs.find(k)", "xs.rfind(k)", "xs.replace(k, '')", "xs.split(k) if k else [xs]",
           "xs.startswith(k)", "xs.endswith(k)", "len(xs.split(k)) - 1 if k else 0", "xs.lower().count(k.lower())",
           "sorted(xs) == sorted(k)", "__import__('collections').Counter(xs) == __import__('collections').Counter(k)",
           "''.join(c for c in xs if c not in k)", "''.join(c for c in xs if c in k)", "sorted(set(xs) & set(k))",
           "''.join(sorted(set(xs) & set(k)))", "len(set(xs) & set(k))", "set(k) <= set(xs)", "k in xs + xs and len(k) == len(xs)",
           "sum(a != b for a, b in zip(xs, k))", "xs.index(k) if k in xs else -1", "[w for w in xs.split() if w != k]",
           "xs.split().count(k)", "k in xs.split()", "' '.join(w for w in xs.split() if w != k)",
           # Palíndromos de uno o de los dos textos, o uno contra el reverso del otro.
           "xs == xs[::-1] and k == k[::-1]", "xs == xs[::-1] or k == k[::-1]", "xs == k[::-1]", "xs[::-1] == k",
           "xs == xs[::-1]", "k == k[::-1]", "xs + k == (xs + k)[::-1]", "xs == xs[::-1] and k == k[::-1] and bool(xs)",
           "sorted(xs) == sorted(k) and xs == xs[::-1]", "xs == xs[::-1] and sorted(xs) == sorted(k)",
           # Rotaciones: las de un texto como conjunto, y cuántas de las de un texto están entre las del otro.
           "len({xs[i:] + xs[:i] for i in range(len(xs))})", "len({xs[i:] + xs[:i] for i in range(len(xs))} & {k[i:] + k[:i] for i in range(len(k))})",
           "sum(1 for j in range(len(k)) if k[j:] + k[:j] in {xs[i:] + xs[:i] for i in range(len(xs))})",
           "sum(1 for i in range(len(xs)) if xs[i:] + xs[:i] in {k[j:] + k[:j] for j in range(len(k))})",
           "sum(k[j:] + k[:j] in {xs[i:] + xs[:i] for i in range(len(xs))} for j in range(len(k)))",
           "sum(k[j:] + k[:j] in xs + xs for j in range(len(k)))", "sum(1 for j in range(len(k)) if k[j:] + k[:j] in xs + xs)",
           "sum(1 for j in range(len(k)) if k[j:] + k[:j] in xs + xs) if len(xs) == len(k) else 0",
           "sum(k[j:] + k[:j] in {xs[i:] + xs[:i] for i in range(len(xs))} for j in range(len(k))) if len(xs) == len(k) else 0",
           "min(xs[i:] + xs[:i] for i in range(len(xs))) == min(k[i:] + k[:i] for i in range(len(k)))"]


def tabla_sub():
    """Dos textos (`xs`, `k`): contar, buscar, quitar, comparar."""
    rng = random.Random(11)
    alf = "ab c"
    entradas = [("", ""), ("a", ""), ("", "a"), ("ab", "b"), ("abab", "ab"), ("a b a", "a"), ("ba", "ab"), ("aa", "aa"),
                ("abab", "baba"), ("ab", "ba"), ("aba", "aab"), ("a a", "a a"), ("abab", "abab"), ("aba", "a"), ("ab", "ab")] + [
        ("".join(rng.choice(alf) for _ in range(rng.randint(0, 9))), "".join(rng.choice(alf) for _ in range(rng.randint(0, 3))))
        for _ in range(33)]
    exprs = CON_SUB + [f"({e}) if k else 0" for e in CON_SUB[:4]]
    grupos: dict = {}
    for e in exprs:
        compilado = compile(e, "<sub>", "eval")

        def valor(xs, k):
            try:
                r = eval(compilado, {"xs": xs, "k": k})  # noqa: S307 - expresiones de este módulo
                return ("ok", type(r).__name__, repr(r))
            except Exception as err:  # noqa: BLE001
                return ("exc", type(err).__name__)

        v = tuple(valor(xs, k) for xs, k in entradas)
        if all(x[0] == "exc" for x in v) or len(set(v)) == 1:
            continue
        grupos.setdefault(v, []).append(e)
    return entradas, grupos


def _agrupar(exprs: list, entradas: list, nombres: tuple) -> dict:
    """Agrupa expresiones por su vector de salidas; `nombres` son las variables que ligan los argumentos de cada entrada."""
    grupos: dict = {}
    for e in exprs:
        programa = e.startswith("def f(")
        try:
            compilado = compile(e, "<tabla>", "exec" if programa else "eval")
        except SyntaxError:
            continue

        def valor(args):
            try:
                copias = [list(a) if isinstance(a, list) else a for a in args]
                if programa:
                    espacio = {}
                    exec(compilado, espacio)  # noqa: S102 - programas de este módulo
                    r = espacio["f"](*copias)
                else:
                    r = eval(compilado, dict(zip(nombres, copias)))  # noqa: S307
                return ("ok", type(r).__name__, repr(r))
            except Exception as err:  # noqa: BLE001
                return ("exc", type(err).__name__)

        v = tuple(valor(a) for a in entradas)
        if all(x[0] == "exc" for x in v) or len(set(v)) == 1:
            continue
        grupos.setdefault(v, []).append(e)
    return grupos


# Lista de palabras y un texto (`xs`, `k`): filtrar o describir palabras según contengan, empiecen o terminen con él.
FILTROS_PAL = ["k in w", "w.startswith(k)", "w.endswith(k)", "w.count(k) > 1", "w != k", "k in w and w != k"]
VALORES_PAL = ["w.count(k)", "w.count(k) * len(k)", "len(w) - len(w.replace(k, ''))", "len(w)", "w.find(k)", "w.index(k)",
               "w.count(k) > 1", "w.replace(k, '')", "w.split(k)"]


def _con_palabras_y_texto() -> list:
    exprs = ["xs.count(k)", "k in xs", "xs.index(k) if k in xs else -1", "[w.replace(k, '') for w in xs]",
             "max(xs, key=lambda w: w.count(k), default='')"]
    for F in FILTROS_PAL:
        exprs += [f"[w for w in xs if {F}]", f"list(dict.fromkeys(w for w in xs if {F}))", f"sorted(w for w in xs if {F})",
                  f"sum(1 for w in xs if {F})", f"any({F} for w in xs)", f"all({F} for w in xs)"]
        exprs += [f"{{w: {V} for w in dict.fromkeys(xs) if {F}}}" for V in VALORES_PAL]
    for V in VALORES_PAL:
        exprs += [f"{{w: {V} for w in dict.fromkeys(xs)}}", f"[{V} for w in xs]", f"sum({V} for w in xs)"]
    cuenta = "__import__('collections').Counter(xs)"
    for F in FILTROS_PAL:  # cuántas palabras cumplen y cuántas no, con las claves en orden de aparición
        exprs += [f"dict(__import__('collections').Counter({F} for w in xs))"]
    # Posición (desde 1; 0 si no está) de una palabra en la clasificación por frecuencia, con empates por orden alfabético.
    for orden in ("(-c[w], w)", "(c[w], w)", "(-c[w], -len(w), w)"):
        exprs.append(f"(lambda c: sorted(c, key=lambda w: {orden}).index(k) + 1 if k in c else 0)({cuenta})")
        # Con la salida anticipada del código real: si la palabra no está (se sabe con un solo recorrido, sin contar nada) la
        # respuesta es 0. Sin esto, con entradas típicas (la palabra casi nunca está) contar todo es más lento que el original.
        exprs.append(f"0 if k not in xs else (lambda c: sorted(c, key=lambda w: {orden}).index(k) + 1)({cuenta})")
    return exprs + [f"({e}) if k else {vacio}" for e in exprs for vacio in ("{}", "[]", "0")]


def tabla_palsub():
    rng = random.Random(15)
    voc = ["a", "ab", "aba", "abab", "b", "bb", "casa", "oso", "", "xyz", "aa", "aaa", "ba", "Aa", "a b"]
    subs = ["a", "ab", "b", "aa", "", "o", "ba", "s", "A"]
    entradas = [([], "a"), (["a"], ""), (["aaa"], "aa"), (["abab", "ab"], "ab"), (["aaaa"], "aa"), (["casa", "oso", "casa"], "a"),
                (["a", "a"], "a")] + [([rng.choice(voc) for _ in range(rng.randint(0, 7))], rng.choice(subs)) for _ in range(36)]
    return entradas, _agrupar(_con_palabras_y_texto(), entradas, ("xs", "k"))


def _enteros_y_palabras() -> list:
    """Enteros y palabras emparejados por posición (`xs`, `ys`), con lo que sobra de la más larga, unidos por `m`."""
    exprs = []
    for sep in (":", "-", "", " ", "="):
        for a, b in (("a", "b"), ("b", "a")):
            pares = "[f'{" + a + "}" + sep + "{" + b + "}' for a, b in zip(xs, ys)]"
            colas = ["", " + [str(a) for a in xs[len(ys):]] + ys[len(xs):]", " + ys[len(xs):] + [str(a) for a in xs[len(ys):]]",
                     " + [str(a) for a in xs[len(ys):]]", " + ys[len(xs):]"]
            exprs += [f"m.join({pares}{c})" for c in colas]
    return exprs


def _frecuentes_por_ventana() -> list:
    """Palabras más frecuentes (desempate alfabético) de cada ventana de `m` elementos y su mejor o peor resultado."""
    cuenta = "__import__('collections').Counter(xs[i:i + m])"
    tops = [f"(lambda c: sorted(c, key=lambda w: (-c[w], w))[:k])({cuenta})",
            f"(lambda c: sorted(c, key=lambda w: (c[w], w), reverse=True)[:k])({cuenta})",
            f"[w for w, _ in {cuenta}.most_common(k)]",
            "sorted(set(xs[i:i + m]), key=lambda w: (-xs[i:i + m].count(w), w))[:k]"]
    exprs = []
    for top in tops:
        for rango in ("range(max(len(xs) - m + 1, 1))", "range(len(xs) - m + 1)"):
            exprs += [f"max({top} for i in {rango})", f"min({top} for i in {rango})", f"[{top} for i in {rango}]",
                      f"max(({top} for i in {rango}), default=[])"]
    return exprs + [f"({e}) if {g} else []" for e in exprs for g in ("xs and k > 0 and m > 0", "k > 0 and m > 0")]


def tabla_tres(tipo: str):
    """Funciones de tres argumentos: (lista de enteros, lista de palabras, texto) o (lista de palabras, int, int)."""
    rng = random.Random(17)
    palabras = ["a", "bb", "c", "", "oso", "ab", "b"]
    if tipo == "ils":
        entradas = [([], [], ","), ([1], [], " "), ([], ["a"], ","), ([1], ["a"], "-"), ([1, 2], ["a"], ","), ([1], ["a", "b"], "")] + [
            ([rng.randint(-3, 9) for _ in range(rng.randint(0, 4))], [rng.choice(palabras) for _ in range(rng.randint(0, 4))],
             rng.choice([",", " ", "", "-", "; "])) for _ in range(34)]
        return entradas, _agrupar(_enteros_y_palabras(), entradas, ("xs", "ys", "m"))
    voc = ["a", "b", "c", "a", "ab", "b"]
    entradas = [([], 1, 1), (["a"], 1, 1), (["a", "b"], 1, 5), (["b", "a", "a"], 2, 2), (["b", "a", "b", "a"], 1, 2),
                (["a", "b", "c", "c"], 2, 3), (["a"], 0, 1), (["a"], 1, 0)] + [
        ([rng.choice(voc) for _ in range(rng.randint(0, 9))], rng.randint(-1, 3), rng.randint(-1, 5)) for _ in range(36)]
    return entradas, _agrupar(_frecuentes_por_ventana(), entradas, ("xs", "k", "m"))


def tabla_enteros_y_texto():
    """(lista de enteros, texto): acumulados (suma, producto, máximo...) escritos con un separador."""
    rng = random.Random(19)
    entradas = [([], ","), ([5], "-"), ([2, 3], ", "), ([1, 0, 2], ""), ([-1, 2, -3], "|")] + [
        ([rng.randint(-3, 5) for _ in range(rng.randint(0, 7))], rng.choice([",", " ", "", "-", "; ", "->"])) for _ in range(35)]
    acumula = "__import__('itertools').accumulate"
    operaciones = ["", ", __import__('operator').mul", ", max", ", min"]
    exprs = []
    for op in operaciones:
        for sep in ("k",):
            exprs += [f"{sep}.join(map(str, {acumula}(xs{op})))", f"{sep}.join(str(v) for v in {acumula}(xs{op}))",
                      f"{sep}.join([str(v) for v in {acumula}(xs{op})])"]
    exprs += ["k.join(map(str, xs))", "k.join(str(v) for v in xs)", "k.join(str(v) for v in sorted(xs))",
              "k.join(map(str, sorted(set(xs))))", "k.join(map(str, reversed(xs)))"]
    return entradas, _agrupar(exprs, entradas, ("xs", "k"))


def tabla_rango_de_enteros():
    """(lista de enteros `xs`, inicio `k`, fin `m`): suma o elementos de un tramo de la lista (ordenada o no), con índices recortados."""
    rng = random.Random(23)
    entradas = [([], 0, 0), ([4], 0, 0), ([4], 1, 2), ([3, 1, 2], 0, 1), ([3, 1, 2], 1, 5), ([3, 1, 2], -2, 1), ([3, 1, 2], 2, 1),
                ([3, 1, 2], 0, -1), ([3, 1, 2], -3, -1)] + [
        ([rng.randint(-5, 9) for _ in range(rng.randint(0, 7))], rng.randint(-3, 8), rng.randint(-3, 8)) for _ in range(36)]
    exprs = []
    for base in ("xs", "sorted(xs)", "sorted(xs, reverse=True)"):
        for lo in ("max(k, 0)", "k"):
            for hi in ("max(m + 1, 0)", "m + 1", "(m + 1 if m >= 0 else 0)"):
                tramo = f"{base}[{lo}:{hi}]"
                exprs += [f"sum({tramo})", f"len({tramo})", f"max({tramo}, default=0)", f"min({tramo}, default=0)", tramo]
    return entradas, _agrupar(exprs, entradas, ("xs", "k", "m"))


def tabla_entero():
    """Un entero `xs`: divisibilidad y propiedades de sus cifras (suma, cuántas, invertido, capicúa, bits)."""
    rng = random.Random(31)
    entradas = [(n,) for n in (0, 1, -1, 9, -9, 18, 10, 11, 121, -121, 123, 1000, 99, 81, 7, 45)] + [
        (rng.randint(-500, 500),) for _ in range(30)]
    cifras = "str(abs(xs))"
    exprs = [f"xs % {m} == 0" for m in range(2, 13)] + [f"abs(xs) % {m} == 0" for m in range(2, 13)]
    exprs += [f"sum(map(int, {cifras}))", f"len({cifras})", f"int({cifras}[::-1])", f"{cifras} == {cifras}[::-1]",
              "str(xs) == str(xs)[::-1]", "bin(abs(xs)).count('1')", f"sum(map(int, {cifras})) % 3 == 0",
              f"sum(map(int, {cifras})) % 9 == 0", f"max(map(int, {cifras}))", f"min(map(int, {cifras}))",
              f"len(set({cifras}))", f"sum(int(c) for c in {cifras})"]
    return entradas, _agrupar(exprs, entradas, ("xs",))


def tabla_dos_palabras():
    """Dos listas de palabras: lo que comparten, tras normalizar cada palabra (espacios de los extremos, mayúsculas)."""
    rng = random.Random(29)
    voc = ["a", "ab", " ab", "Ab ", "b", "B", " b ", "", "casa", "Casa", " oso", "xyz", "A"]
    entradas = [([], []), (["a"], []), ([], ["a"]), (["a"], ["A"]), ([" a "], ["a"]), (["a", "a"], ["a"])] + [
        ([rng.choice(voc) for _ in range(rng.randint(0, 6))], [rng.choice(voc) for _ in range(rng.randint(0, 6))])
        for _ in range(36)]
    exprs = []
    for norma in ("w", "w.strip()", "w.lower()", "w.strip().lower()", "w.lower().strip()"):
        a, b = f"{{{norma} for w in xs}}", f"{{{norma} for w in ys}}"
        for op in ("&", "-", "|", "^"):
            exprs += [f"sorted({a} {op} {b})", f"len({a} {op} {b})", f"list({a} {op} {b})"]
        exprs += [f"[w for w in dict.fromkeys({norma} for w in xs) if w in {b}]",
                  f"sorted(w for w in dict.fromkeys({norma} for w in xs) if w in {b})"]
    return entradas, _agrupar(exprs, entradas, ("xs", "ys"))


def formas_con_claves(fn: ast.FunctionDef, entradas: list, v: tuple) -> list:
    """Diccionarios que reparten las palabras en dos grupos según cuántas veces aparecen, con las dos claves constantes
    que la propia función escribe (las claves son lo único que no se puede adivinar del comportamiento)."""
    import re
    claves = list(dict.fromkeys(k.value for n in ast.walk(fn) if isinstance(n, ast.Dict) for k in n.keys
                                if isinstance(k, ast.Constant) and isinstance(k.value, str)))
    if len(claves) != 2:
        return []
    cuenta = "__import__('collections').Counter(xs)"
    salida = []
    for condicion in I.CONDICIONES_CUENTA:
        c = re.sub(r"\bc\b", "c[w]", condicion)
        for a, b in itertools.permutations(claves):
            e = f"(lambda c: {{{a!r}: [w for w in c if {c}], {b!r}: [w for w in c if not ({c})]}})({cuenta})"
            if I.vector(e, entradas) == v:
                salida.append(e)
    return salida


def _vector(codigo: str, nombre: str, entradas: list):
    espacio: dict = {}
    exec(compile(codigo, "<gimnasio>", "exec"), espacio)  # noqa: S102 - funciones de los gimnasios del proyecto
    f = espacio[nombre]

    def valor(xs):
        try:
            r = f(*[a[:] if isinstance(a, list) else a for a in xs]) if isinstance(xs, tuple) else f(xs[:])
            return ("ok", type(r).__name__, repr(r))
        except Exception as err:  # noqa: BLE001
            return ("exc", type(err).__name__)

    return tuple(valor(xs) for xs in entradas)


def candidata(codigo: str, expresion: str) -> str:
    """La misma función (nombre, parámetro, anotaciones, docstring) con el cuerpo `return <expresión>`."""
    fn = ast.parse(codigo).body[0]
    nombres = {"xs": fn.args.args[0].arg}
    if len(fn.args.args) > 1:
        nombres["ys"] = nombres["k"] = fn.args.args[1].arg
    if len(fn.args.args) > 2:
        nombres["m"] = fn.args.args[2].arg
    cuerpo = ast.parse(expresion, mode="eval").body
    ligadas = {n.arg for n in ast.walk(cuerpo) if isinstance(n, ast.arg)}
    for n in ast.walk(cuerpo):
        if isinstance(n, ast.Name) and n.id in nombres and n.id not in ligadas:
            n.id = nombres[n.id]
    doc = fn.body[:1] if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(
        getattr(fn.body[0], "value", None), ast.Constant) else []
    fn.body = doc + [ast.Return(value=cuerpo)]
    return ast.unparse(ast.fix_missing_locations(fn))


def _recorrido(iterable: ast.expr):
    """Nombre de lo que recorre el bucle: `for v in P` o `for i in range(len(P))`; None si es otra cosa."""
    if isinstance(iterable, ast.Name):
        return iterable.id
    if (isinstance(iterable, ast.Call) and isinstance(iterable.func, ast.Name) and iterable.func.id == "range"
            and len(iterable.args) == 1 and isinstance(iterable.args[0], ast.Call)
            and isinstance(iterable.args[0].func, ast.Name) and iterable.args[0].func.id == "len"
            and len(iterable.args[0].args) == 1 and isinstance(iterable.args[0].args[0], ast.Name)):
        return iterable.args[0].args[0].id
    return None


def fragmentos(codigo: str):
    """Fragmentos `r = inicio` + `for v in P: ...` (P un parámetro) cuyo único efecto es calcular `r`.
    Devuelve (índice de la asignación, nombre de r, parámetro, anotación, código `def f(xs)` del fragmento)."""
    fn = ast.parse(codigo).body[0]
    anot = {a.arg: ast.unparse(a.annotation) if a.annotation is not None else "" for a in fn.args.args}
    salida = []
    for i in range(len(fn.body) - 1):
        asig, bucle = fn.body[i], fn.body[i + 1]
        if not (isinstance(asig, ast.Assign) and len(asig.targets) == 1 and isinstance(asig.targets[0], ast.Name)
                and isinstance(bucle, ast.For) and not bucle.orelse and _recorrido(bucle.iter)):
            continue
        r, p = asig.targets[0].id, _recorrido(bucle.iter)
        ligadas = {r} | {n.id for n in ast.walk(bucle.target) if isinstance(n, ast.Name)}
        escritas = {n.id for n in ast.walk(bucle) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        leidas = {n.id for n in ast.walk(bucle) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        leidas |= {n.id for n in ast.walk(asig.value) if isinstance(n, ast.Name)}
        libres = leidas - ligadas - escritas - {p} - set(dir(builtins))
        if escritas - ligadas or libres or any(isinstance(n, (ast.Return, ast.Yield, ast.Break)) for n in ast.walk(bucle)):
            continue  # escribe otras variables, lee variables de fuera o sale de la función: no es un fragmento puro
        cuerpo = ast.unparse(asig) + "\n" + ast.unparse(bucle)
        cuerpo = "\n".join("    " + linea for linea in cuerpo.splitlines())
        fragmento = f"def f({p}):\n{cuerpo}\n    return {r}"
        salida.append((i, r, p, anot.get(p, "?"), fragmento))
    return salida


def con_fragmento(codigo: str, indice: int, r: str, p: str, expresion: str) -> str:
    """La función con el fragmento (asignación + bucle) sustituido por `r = <expresión>`."""
    fn = ast.parse(codigo).body[0]
    valor = ast.parse(candidata(f"def f({p}):\n    pass", expresion).splitlines()[-1].strip()[len("return "):],
                      mode="eval").body
    fn.body[indice:indice + 2] = [ast.Assign(targets=[ast.Name(id=r, ctx=ast.Store())], value=valor)]
    return ast.unparse(ast.fix_missing_locations(fn))


# ---------------------------------------------------------------- código real (ancla)
# Las funciones de código real dependen de su módulo (constantes, expresiones regulares, otras funciones), tienen
# parámetros con valor por defecto y a menudo no llevan anotaciones. `especial` las trata así:
# - se ejecutan dentro de su módulo (no sueltas);
# - un parámetro con valor por defecto se especializa SIN cambiar el significado: `if p is f.__defaults__[k]:` atajo,
#   si no, el cuerpo original (es lo que hizo el experto en `difflib.IS_LINE_JUNK`, pero con `None`);
# - el vocabulario incluye los literales de la propia función (el '#' de su expresión regular);
# - si el original solo recorre su argumento una vez (puede ser un generador), la candidata también.

_META_REGEX = set("\\.^$*+?{}[]|()")
_MODULOS: dict = {}


def _modulo(archivo):
    if archivo not in _MODULOS:
        espacio: dict = {"__name__": "gimnasio_" + Path(archivo).parent.name}
        exec(compile(Path(archivo).read_text(encoding="utf-8"), str(archivo), "exec"), espacio)  # noqa: S102
        _MODULOS[archivo] = espacio
    return _MODULOS[archivo]


def literales(fn: ast.FunctionDef) -> list:
    """Cadenas cortas de la función: literales de hasta 3 caracteres y los caracteres no especiales de sus regex."""
    salida = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and n is not getattr(fn.body[0], "value", None):
            if 0 < len(n.value) <= 3:
                salida.add(n.value)
            sueltos = {c for c in n.value if c not in _META_REGEX and not c.isalnum() and not c.isspace()}
            salida |= sueltos
    return sorted(salida)[:6]


def vocabulario_texto(lits: list) -> list:
    exprs = ["not xs.strip()", "xs.isspace()", "xs.isascii()", "xs.strip()", "len(xs.strip())", "xs.isspace() or not xs"]
    for L in lits:
        r = repr(L)
        exprs += [f"xs.strip() in {r}", f"xs.strip() == {r}", f"xs.strip() in ('', {r})", f"{r} in xs",
                  f"xs.count({r})", f"xs.startswith({r})", f"xs.endswith({r})", f"xs.lstrip().startswith({r})",
                  f"xs.rstrip().endswith({r})", f"xs.split({r})", f"xs.replace({r}, '')", f"xs[-1:] == {r}",
                  f"xs[:1] == {r}"]
    return exprs


# Sin `len(list(xs))`: cuenta bien, pero guarda todo el iterable en memoria (el experto de more-itertools lo evitó).
ITERADOR = ["sum(1 for _ in xs)",
            # Contar consumiendo en C sin guardar nada (la forma de more-itertools), escrita como programa.
            "def f(xs):\n    contador = __import__('itertools').count()\n"
            "    __import__('collections').deque(zip(xs, contador), maxlen=0)\n    return next(contador)",
            "sum(xs)", "max(xs, default=None)", "min(xs, default=None)",
            "list(xs)", "sorted(xs)", "set(xs)", "any(xs)", "all(xs)"]


def _solo_recorre(fn: ast.FunctionDef, p: str) -> bool:
    """¿El parámetro `p` solo se usa una vez, como lo que recorre un `for` o una comprensión?"""
    usos = [n for n in ast.walk(fn) if isinstance(n, ast.Name) and n.id == p]
    iterados = [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.comprehension)) and isinstance(n.iter, ast.Name)
                and n.iter.id == p]
    iterados += [n for n in ast.walk(fn) if isinstance(n, ast.Call) and n.args and isinstance(n.args[0], ast.Name)
                 and n.args[0].id == p and isinstance(n.func, ast.Name) and n.func.id in ("enumerate", "iter", "zip")]
    return len(usos) == 1 and len(iterados) == 1


def _una_pasada(expresion: str) -> bool:
    arbol = ast.parse(expresion, mode="eval")
    return sum(isinstance(n, ast.Name) and n.id == "xs" for n in ast.walk(arbol)) == 1 and not any(
        isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "len" and n.args
        and isinstance(n.args[0], ast.Name) for n in ast.walk(arbol))


def candidata_especial(codigo: str, nombre: str, expresion: str) -> str:
    """Atajo con la expresión cuando los parámetros con valor por defecto llevan su valor por defecto; si no, el
    cuerpo original. Sin parámetros por defecto, el cuerpo es solo `return <expresión>`."""
    fn = ast.parse(codigo).body[0]
    args = fn.args.args
    n_def = len(fn.args.defaults)
    requeridos, con_defecto = args[:len(args) - n_def], args[len(args) - n_def:]
    cuerpo_expr = ast.parse(candidata(f"def _x({requeridos[0].arg}):\n    pass", expresion).splitlines()[-1].strip()[len("return "):],
                            mode="eval").body
    doc = fn.body[:1] if fn.body and isinstance(fn.body[0], ast.Expr) and isinstance(
        getattr(fn.body[0], "value", None), ast.Constant) else []
    resto = fn.body[len(doc):]
    if not con_defecto:
        fn.body = doc + [ast.Return(value=cuerpo_expr)]
    else:
        condicion = " and ".join(f"{a.arg} is {nombre}.__defaults__[{k}]" for k, a in enumerate(con_defecto))
        atajo = ast.parse(f"if {condicion}:\n    return _X").body[0]
        atajo.body[0].value = cuerpo_expr
        fn.body = doc + [atajo] + resto
    return ast.unparse(ast.fix_missing_locations(fn))


def _clase_negada(patron) -> bytes | None:
    """Si `patron` (compilado) es una sola clase negada ASCII `[^...]`, los bytes que la clase permite; si no, None."""
    import re
    import re._constants as K
    import re._parser as P
    import string
    if (type(patron) is not re.Pattern or type(patron.pattern) is not str
            or patron.flags != re.ASCII):
        return None
    try:
        arbol = P.parse(patron.pattern, patron.flags)
    except Exception:  # noqa: BLE001
        return None
    if len(arbol) != 1 or arbol[0][0] is not K.IN or not arbol[0][1] or arbol[0][1][0][0] is not K.NEGATE:
        return None
    permitidos = set()
    for op, valor in arbol[0][1][1:]:
        if op is K.LITERAL:
            permitidos.add(chr(valor))
        elif op is K.RANGE:
            if valor[1] > 127:
                return None
            permitidos |= {chr(c) for c in range(valor[0], valor[1] + 1)}
        elif op is K.CATEGORY and valor is K.CATEGORY_WORD:
            permitidos |= set(string.ascii_letters + string.digits + "_")
        elif op is K.CATEGORY and valor is K.CATEGORY_DIGIT:
            permitidos |= set(string.digits)
        else:
            return None
    if any(ord(c) > 127 for c in permitidos):
        return None
    return "".join(sorted(permitidos)).encode()


def regex_a_translate(archivo, nombre: str, codigo: str) -> str | None:
    """`BUSCAR(x) is None`, con BUSCAR = re.compile('[^...]', re.ASCII).search del módulo, pasa a
    `x.isascii() and not x.encode().translate(None, delete=PERMITIDOS)` (shlex.quote, CPython): sin el motor de
    expresiones regulares. None si no hay nada así."""
    modulo = _modulo(archivo)
    fn = ast.parse(codigo).body[0]
    from entrenamiento.mecanismos_reales import _builtin, _funcion, _global
    _, tabla = _funcion(codigo, nombre)
    if not _builtin(tabla, modulo, "str"):
        return None
    cambiado = False

    class _Cambiar(ast.NodeTransformer):
        def visit_FunctionDef(self, n):
            return n

        visit_AsyncFunctionDef = visit_ClassDef = visit_Lambda = visit_FunctionDef
        visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_FunctionDef

        def visit_Compare(self, n):
            nonlocal cambiado
            self.generic_visit(n)
            if not (len(n.ops) == 1 and isinstance(n.ops[0], (ast.Is, ast.IsNot)) and isinstance(n.comparators[0], ast.Constant)
                    and n.comparators[0].value is None and isinstance(n.left, ast.Call) and isinstance(n.left.func, ast.Name)
                    and len(n.left.args) == 1 and isinstance(n.left.args[0], ast.Name)
                    and not n.left.keywords and _global(tabla, n.left.func.id)):
                return n
            buscar = modulo.get(n.left.func.id)
            patron = getattr(buscar, "__self__", None)
            permitidos = _clase_negada(patron)
            if permitidos is None or type(buscar) is not type(patron.search) or buscar != patron.search:
                return n
            x = ast.unparse(n.left.args[0])
            nuevo = ast.parse(f"str.isascii({x}) and not str.encode({x}).translate(None, delete={permitidos!r})",
                              mode="eval").body
            cambiado = True
            return nuevo if isinstance(n.ops[0], ast.Is) else ast.UnaryOp(ast.Not(), nuevo)

    fn.body = [_Cambiar().visit(n) for n in fn.body]
    return ast.unparse(ast.fix_missing_locations(fn)) if cambiado else None


def atajo_por_tamano(archivo, nombre: str, codigo: str) -> list:
    """Candidatas con un atajo para los casos pequeños: `if len(p) == 1: return E` (textos) o
    `if p.bit_length() < 1000: return E` (enteros), con E una expresión que da lo mismo que la función en ese rango
    (comprobado con muchas entradas pequeñas). Así lo hicieron los expertos en _pyrepl.wlen y en _pylong."""
    fn = ast.parse(codigo).body[0]
    n_def = len(fn.args.defaults)
    requeridos = fn.args.args[:len(fn.args.args) - n_def]
    if len(requeridos) != 1:
        return []
    # El sondeo llama solo con el argumento requerido. Una especialización no
    # puede ignorar otro argumento que el cuerpo original sí utiliza.
    opcionales = fn.args.args[len(requeridos):] + fn.args.kwonlyargs + fn.args.posonlyargs
    opcionales += [a for a in (fn.args.vararg, fn.args.kwarg) if a is not None]
    nombres_opcionales = {a.arg for a in opcionales}
    if any(isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in nombres_opcionales
           for sentencia in fn.body for n in ast.walk(sentencia)):
        return []
    p = requeridos[0].arg
    anotacion = ast.unparse(requeridos[0].annotation) if requeridos[0].annotation is not None else ""
    # Sin tipo y solo recorrido, puede ser un generador: nada de len(p) en la guarda.
    una_pasada = _solo_recorre(fn, p) and not (anotacion == "str" or anotacion.startswith("list"))
    modulo = _modulo(archivo)
    f = modulo.get(nombre)
    if f is None:
        return []
    from entrenamiento.mecanismos_reales import _builtin, _funcion
    _, tabla = _funcion(codigo, nombre)
    if not _builtin(tabla, modulo, "type", "int", "str", "len"):
        return []
    llamadas = sorted({n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                       and callable(modulo.get(n.func.id)) and n.func.id not in dir(builtins) and n.func.id != nombre})
    vocabulario = [f"{g}(xs)" for g in llamadas] + ["str(xs)", "repr(xs)", "len(xs)", "abs(xs)", "xs"]
    textos = list(string.printable) + ["é", "中", "\u0301", "\x1b", "ﬁ", "😀"]
    enteros = list(range(-300, 300)) + [s * (2 ** k + d) for k in range(8, 999, 37) for d in (-1, 0, 1) for s in (1, -1)]
    # Guarda por clase de entrada: textos ASCII imprimibles (sin caracteres de control, como el ESC de las secuencias
    # de escape). En _pyrepl.wlen el ancho de esos textos es len(s).
    rng = random.Random(17)
    imprimibles = ["".join(rng.choice(string.printable[:95]) for _ in range(rng.randint(0, 40))) for _ in range(400)]
    # Una guarda no puede añadir errores que el original no tenía (operator.length_hint: `len(obj)` delante de todo
    # rompía los iteradores, que el original sí admite). Se comprueba con valores de muchos tipos: donde la guarda
    # falla, el original también tiene que fallar.
    raros = [None, 1.5, "a", b"x", [], {}, (), set(), object(), 7, -2, iter([1, 2]), (v for v in range(3)), range(4)]
    if anotacion == "str":  # el contrato declarado manda: solo valores de ese tipo
        raros = ["", "a", "ab\x1b[1m", "\t"]
    elif anotacion.startswith("list"):
        raros = [[], [1], ["a", "b"]]
    elif anotacion == "int":
        raros = [0, -1, 2 ** 70]

    def no_anade_errores(guarda: str) -> bool:
        compilada = compile(guarda, "<guarda>", "eval")
        for v in raros:
            try:
                eval(compilada, {p: v})  # noqa: S307
            except Exception:  # noqa: BLE001
                try:
                    f(v)
                    return False  # la guarda falla y el original no
                except Exception:  # noqa: BLE001
                    continue
        return True

    guardas = [(enteros, f"{p}.bit_length() < 1000", "int"),
               (imprimibles, f"{p}.isascii() and {p}.isprintable()", "str")]
    if not una_pasada:
        guardas.insert(0, (textos, f"len({p}) == 1", "str"))
    # Los resultados se comprobaron sobre int y str exactos. Una subclase puede
    # redefinir la iteración, el formato o los métodos de la guarda.
    guardas = [(e, f"type({p}) is {tipo} and {g}") for e, g, tipo in guardas if no_anade_errores(g)]
    salida = []
    for entradas, guarda in guardas:
        try:
            esperado = [f(x) for x in entradas]
        except Exception:  # noqa: BLE001
            continue
        for e in vocabulario:
            try:
                compilado = compile(e, "<atajo>", "eval")
                if all(eval(compilado, {**modulo, "xs": x}) == y for x, y in zip(entradas, esperado)):  # noqa: S307
                    atajo = ast.parse(f"if {guarda}:\n    return {e.replace('xs', p)}").body[0]
                    nuevo = ast.parse(codigo).body[0]
                    doc = 1 if nuevo.body and isinstance(nuevo.body[0], ast.Expr) and isinstance(
                        getattr(nuevo.body[0], "value", None), ast.Constant) else 0
                    nuevo.body.insert(doc, atajo)
                    salida.append((e, ast.unparse(ast.fix_missing_locations(nuevo))))
            except Exception:  # noqa: BLE001
                continue
    return salida


def usar_importados(archivo, codigo: str) -> str:
    """`__import__('m').nombre` → `nombre` si el módulo de la función ya tiene ese mismo objeto importado (las formas
    del vocabulario importan en cada llamada; el código real lo importa una vez arriba)."""
    try:
        modulo = _modulo(archivo)
    except Exception:  # noqa: BLE001
        return codigo
    import importlib
    arbol = ast.parse(codigo)
    if len(arbol.body) != 1 or not isinstance(arbol.body[0], ast.FunctionDef):
        # Una candidata puede incluir constantes auxiliares ligadas fuera del def.
        # Reescribir solo la primera sentencia perdería esas definiciones.
        return codigo
    fn = arbol.body[0]
    locales = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}

    class _Cambiar(ast.NodeTransformer):
        def visit_Attribute(self, n):
            self.generic_visit(n)
            v = n.value
            if (isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "__import__" and len(v.args) == 1
                    and isinstance(v.args[0], ast.Constant) and n.attr not in locales):
                try:
                    objeto = getattr(importlib.import_module(v.args[0].value), n.attr)
                except Exception:  # noqa: BLE001
                    return n
                if modulo.get(n.attr) is objeto:
                    return ast.Name(n.attr, ast.Load())
            return n

    nuevo = _Cambiar().visit(fn)
    texto = ast.unparse(ast.fix_missing_locations(nuevo))
    # Lo que el módulo no tiene se importa una vez, encima de la función (con alias para no pisar nada).
    faltan = {}

    class _Subir(ast.NodeTransformer):
        def visit_Attribute(self, n):
            self.generic_visit(n)
            v = n.value
            if (isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "__import__" and len(v.args) == 1
                    and isinstance(v.args[0], ast.Constant)):
                alias = f"_mm_{n.attr}"
                faltan[alias] = f"from {v.args[0].value} import {n.attr} as {alias}"
                return ast.Name(alias, ast.Load())
            return n

    fn2 = _Subir().visit(ast.parse(texto).body[0])
    if not faltan:
        return texto
    return "\n".join(sorted(faltan.values())) + "\n\n\n" + ast.unparse(ast.fix_missing_locations(fn2))


def especial(tablas: dict, rechazadas: set, hechos: set) -> int:
    adoptadas = 0
    for archivo, nombre, codigo in ejercicios():
        if nombre in hechos:
            continue
        fn = ast.parse(codigo).body[0]
        n_def = len(fn.args.defaults)
        requeridos = fn.args.args[:len(fn.args.args) - n_def]
        if len(requeridos) != 1 or (fn.args.args[0].annotation is not None and not n_def):
            continue  # anotadas y sin valores por defecto: ya las cubre la búsqueda general
        p = requeridos[0].arg
        try:
            f = _modulo(archivo)[nombre]
        except Exception:  # noqa: BLE001
            continue
        una_pasada = _solo_recorre(fn, p)
        # Si el original solo recorre su argumento (puede ser un generador), solo valen formas que también lo recorren
        # una vez: las de ITERADOR, probadas con listas.
        for tipo in ((False,) if una_pasada else (True, False, "palabras")):
            entradas, grupos = tablas[tipo]
            extra = vocabulario_texto(literales(fn)) if tipo is True else []
            extra += ITERADOR if tipo is False else []

            def valor(xs):
                try:
                    r = f(xs[:])
                    return ("ok", type(r).__name__, repr(r))
                except Exception as err:  # noqa: BLE001
                    return ("exc", type(err).__name__)

            v = tuple(valor(xs) for xs in entradas)
            if all(x[0] == "exc" for x in v) or len(set(v)) == 1:
                continue
            formas = [] if una_pasada else list(grupos.get(v, []))
            formas += [e for e in extra if I.vector(e, entradas) == v]
            formas = [e for e in _sin_alias(formas) if (not e.startswith("def f(") and (not una_pasada or _una_pasada(e)))
                      or (e.startswith("def f(") and e in ITERADOR and not n_def)]
            formas = [e for e in formas if (nombre, e) not in rechazadas]
            if tipo is True:  # también deben coincidir con textos hechos de su diccionario ('#', 'NUL'...)
                from mundo_mental.sondeo import _de_diccionario, diccionario_de
                dic = diccionario_de(f)
                if dic:
                    rng = random.Random(13)
                    extra_ent = [_de_diccionario(rng, dic) for _ in range(60)]
                    v2 = tuple(valor(xs) for xs in extra_ent)
                    formas = [e for e in formas if I.vector(e, extra_ent) == v2]
            if not formas:
                continue
            ok = False
            probadas = []
            for forma in sorted(formas, key=len)[:4]:
                cand = (candidata_programa(codigo, forma) if forma.startswith("def f(")
                        else candidata_especial(codigo, nombre, forma))
                probadas.append(forma)
                if _adoptable(archivo, nombre, codigo, cand):
                    ok = True
                    break
            adoptadas += ok
            with REGISTRO.open("a", encoding="utf-8") as fr:
                for e in probadas:
                    fr.write(json.dumps({"funcion": nombre, "expresion": e, "adoptable": ok and e == forma},
                                        ensure_ascii=False) + "\n")
            if ok:
                with SALIDA.open("a", encoding="utf-8") as fs:
                    fs.write(json.dumps({"nombre": nombre, "lento": codigo, "rapido": cand}, ensure_ascii=False) + "\n")
            print(f"{'ADOPTA' if ok else 'no    '} {nombre} [especial]: {(forma if ok else probadas[0])[:80]}", flush=True)
            break
    return adoptadas


def main(argv=None) -> int:
    import argparse

    global ejercicios
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--funciones", default="", help="solo estas funciones de los gimnasios (separadas por comas)")
    elegidas = set(filter(None, parser.parse_args(argv).funciones.split(",")))
    if elegidas:
        todas = ejercicios

        def ejercicios():  # noqa: F811 - restringe todas las pasadas de esta ejecución a las funciones pedidas
            return [e for e in todas() if e[1] in elegidas]
    tablas = {False: tabla(False), True: tabla(True), "dos": tabla_dos(), "palabras": tabla("palabras"), "k": tabla_k(),
              "sub": tabla_sub(), "palsub": tabla_palsub(), "ils": tabla_tres("ils"), "sii": tabla_tres("sii"),
              "dos_pal": tabla_dos_palabras(), "ik": tabla_enteros_y_texto(), "rango": tabla_rango_de_enteros(),
              "entero": tabla_entero()}
    entradas_pila, grupos_pila = tabla_pila()
    # Solo se saltan las ya adoptadas: las rechazadas se reintentan (el vocabulario crece).
    hechos = {d["funcion"] for d in registro_vigente(REGISTRO) if d["adoptable"]}
    # Parejas (función, expresión) ya rechazadas por el juez: no se vuelven a juzgar (es lo más caro).
    rechazadas = {(d["funcion"], d["expresion"]) for d in registro_vigente(REGISTRO) if not d["adoptable"]}
    adoptadas = 0
    grande = {"palabras": [random.Random(3).choice(["a", "ab", "casa", "oso", "xyz"]) for _ in range(400)],
              False: [random.Random(3).randint(-1000, 1000) for _ in range(400)],
              True: "".join(random.Random(3).choice("abcde fgh1234") for _ in range(400))}
    for archivo, nombre, codigo in ejercicios():
        if nombre in hechos:
            continue
        fn = ast.parse(codigo).body[0]
        anotaciones = [ast.unparse(a.annotation) if a.annotation is not None else "" for a in fn.args.args]
        if anotaciones == ["list[str]", "list[str]"]:
            textos = "dos_pal"
        elif len(anotaciones) == 2 and all(a.startswith("list") for a in anotaciones):
            textos = "dos"
        elif anotaciones == ["list[int]", "str"]:
            textos = "ik"
        elif anotaciones == ["list[int]", "int", "int"]:
            textos = "rango"
        elif len(anotaciones) == 2 and anotaciones[0] in ("list", "list[int]") and anotaciones[1] in ("int", ""):
            textos = "k"
        elif anotaciones == ["str", "str"]:
            textos = "sub"
        elif anotaciones == ["list[str]", "str"]:
            textos = "palsub"
        elif anotaciones == ["list[int]", "list[str]", "str"]:
            textos = "ils"
        elif anotaciones == ["list[str]", "int", "int"]:
            textos = "sii"
        elif anotaciones == ["list[str]"]:
            textos = "palabras"
        elif anotaciones == ["int"]:
            textos = "entero"
        elif len(anotaciones) == 1 and (anotaciones[0] == "str" or anotaciones[0].startswith("list")):
            textos = anotaciones[0] == "str"
        else:
            continue
        entradas, grupos = tablas[textos]
        try:
            v = _vector(codigo, nombre, entradas)
        except Exception:  # noqa: BLE001
            continue
        formas = list(grupos.get(v, []))
        if textos == "palabras":
            formas += formas_con_claves(fn, entradas, v)
        elif textos is True and any(isinstance(n, ast.Constant) and isinstance(n.value, str)
                                    and set(n.value) & set("()[]{}<>") for n in ast.walk(fn)):
            formas += grupos_pila.get(_vector(codigo, nombre, entradas_pila), [])
        formas = _sin_alias(formas)
        if not formas:
            continue
        # Las formas del grupo, de la más rápida a la más lenta; se prueban hasta 3 (la primera adoptable gana).
        if textos in ("dos", "k", "sub", "palsub", "ils", "sii", "dos_pal", "ik", "rango", "entero"):
            ordenadas = sorted(formas, key=len)
        else:
            ordenadas = sorted(formas, key=lambda e: I.coste(e, grande[textos]))
        ordenadas = [f for f in ordenadas if (nombre, f) not in rechazadas]
        if not ordenadas:
            continue
        ok, expresion, cand = False, ordenadas[0], (candidata_programa(codigo, ordenadas[0]) if ordenadas[0].startswith("def f(") else candidata(codigo, ordenadas[0]))
        probadas = []
        for forma in ordenadas[:3]:
            prueba = candidata_programa(codigo, forma) if forma.startswith("def f(") else candidata(codigo, forma)
            probadas.append(forma)
            if _adoptable(archivo, nombre, codigo, prueba):
                ok, expresion, cand = True, forma, prueba
                break
        adoptadas += ok
        with REGISTRO.open("a", encoding="utf-8") as f:
            for forma in probadas:  # cada forma probada, con su veredicto (las rechazadas no se vuelven a juzgar)
                f.write(json.dumps({"funcion": nombre, "expresion": forma, "adoptable": ok and forma == expresion},
                                   ensure_ascii=False) + "\n")
        if ok:
            with SALIDA.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"nombre": nombre, "lento": codigo, "rapido": cand}, ensure_ascii=False) + "\n")
        print(f"{'ADOPTA' if ok else 'no    '} {nombre}: {expresion[:80]}", flush=True)
    # Segunda pasada: fragmentos (`r = inicio` + bucle sobre un parámetro) dentro de funciones más grandes.
    frag_adoptados = 0
    for archivo, nombre, codigo in ejercicios():
        clave = f"{nombre}#fragmento"
        if nombre in hechos or clave in hechos:
            continue
        try:
            trozos = fragmentos(codigo)
        except SyntaxError:
            continue
        for indice, r, p, anotacion, fragmento in trozos:
            if anotacion == "?":  # variable local: su tipo no se conoce, se prueban las tres tablas
                tipos = [False, "palabras", True]
            else:
                tipos = [("palabras" if anotacion == "list[str]" else True if anotacion == "str"
                          else False if anotacion.startswith("list") else None)]
            formas, tipo = [], None
            for t in tipos:
                if t is None:
                    continue
                entradas, grupos = tablas[t]
                try:
                    formas = _sin_alias(grupos.get(_vector(fragmento, "f", entradas)) or [])
                except Exception:  # noqa: BLE001
                    formas = []
                if formas:
                    tipo = t
                    break
            if not formas:
                continue
            ok = False
            pendientes = [f for f in sorted(formas, key=lambda e: I.coste(e, grande[tipo]))
                          if (clave, f) not in rechazadas and not f.startswith("def f(")]  # fragmentos: solo expresiones
            if not pendientes:
                continue
            probadas = []
            for forma in pendientes[:3]:
                cand = con_fragmento(codigo, indice, r, p, forma)
                probadas.append(forma)
                if _adoptable(archivo, nombre, codigo, cand):
                    ok = True
                    break
            frag_adoptados += ok
            with REGISTRO.open("a", encoding="utf-8") as f:
                for probada in probadas:
                    f.write(json.dumps({"funcion": clave, "expresion": probada, "adoptable": ok and probada == forma},
                                       ensure_ascii=False) + "\n")
            if ok:
                with SALIDA.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({"nombre": nombre, "lento": codigo, "rapido": cand}, ensure_ascii=False) + "\n")
            print(f"{'ADOPTA' if ok else 'no    '} {nombre} [fragmento {r}]: {forma[:70]}", flush=True)
            if ok:
                break  # un fragmento adoptado por función (el resto se verá en la próxima pasada)
    especiales = especial(tablas, rechazadas, hechos)
    for archivo, nombre, codigo in ejercicios():  # atajo para los casos pequeños
        if nombre in hechos:
            continue
        try:
            atajos = atajo_por_tamano(archivo, nombre, codigo)
        except Exception:  # noqa: BLE001
            atajos = []
        for e, cand in atajos[:2]:
            clave = f"atajo:{e}"
            if (nombre, clave) in rechazadas:
                continue
            ok = _adoptable(archivo, nombre, codigo, cand)
            especiales += ok
            with REGISTRO.open("a", encoding="utf-8") as fr:
                fr.write(json.dumps({"funcion": nombre, "expresion": clave, "adoptable": ok}, ensure_ascii=False) + "\n")
            print(f"{'ADOPTA' if ok else 'no    '} {nombre} [atajo {e}]", flush=True)
            if ok:
                hechos.add(nombre)
                break
    for archivo, nombre, codigo in ejercicios():  # expresiones regulares sencillas → métodos de texto
        if nombre in hechos or (nombre, "regex_a_translate") in rechazadas:
            continue
        try:
            cand = regex_a_translate(archivo, nombre, codigo)
        except Exception:  # noqa: BLE001
            cand = None
        if cand is None:
            continue
        ok = _adoptable(archivo, nombre, codigo, cand)
        especiales += ok
        with REGISTRO.open("a", encoding="utf-8") as fr:
            fr.write(json.dumps({"funcion": nombre, "expresion": "regex_a_translate", "adoptable": ok}) + "\n")
        print(f"{'ADOPTA' if ok else 'no    '} {nombre} [regex a translate]", flush=True)
    # Última oportunidad para funciones con estado: el vector filtra los huecos y el juez aporta contraejemplos.
    hechos = {d["funcion"] for d in registro_vigente(REGISTRO) if d["adoptable"]}
    entradas_k = tablas["k"][0]
    tablas_estado = {"k": (entradas_k, _agrupar(esqueletos("k"), entradas_k, ("xs", "k"))),
                     "grafo_lista": tabla_grafo(list), "grafo_tupla": tabla_grafo(tuple)}
    for archivo, nombre, codigo in ejercicios():
        if nombre in hechos:
            continue
        fn = ast.parse(codigo).body[0]
        tipos = [ast.unparse(a.annotation) if a.annotation else "" for a in fn.args.args]
        if len(tipos) != 2 or tipos[1] != "int":
            continue
        if tipos[0] == "list[list[int]]":
            tipo = "grafo_lista"
        elif tipos[0] == "list[tuple[int, int]]":
            tipo = "grafo_tupla"
        elif tipos[0] == "list[int]":
            tipo = "k"
        else:
            continue
        entradas, grupos = tablas_estado[tipo]
        try:
            formas = [f for f in grupos.get(_vector(codigo, nombre, entradas), []) if (nombre, f) not in rechazadas]
        except Exception:
            continue
        if not formas:
            continue
        forma, cand, probadas = refinar_esqueletos(archivo, nombre, codigo, formas, entradas)
        with REGISTRO.open("a", encoding="utf-8") as f:
            for prueba in probadas:
                f.write(json.dumps({"funcion": nombre, "expresion": prueba, "adoptable": forma == prueba},
                                   ensure_ascii=False) + "\n")
        if cand is not None:
            adoptadas += 1
            with SALIDA.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"nombre": nombre, "lento": codigo, "rapido": cand}, ensure_ascii=False) + "\n")
        print(f"{'ADOPTA' if cand else 'no    '} {nombre} [esqueleto]", flush=True)
    print(f"--> {adoptadas} funciones reescritas como una expresión equivalente y adoptable; "
          f"{frag_adoptados} por fragmentos; {especiales} de código real (especial)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
