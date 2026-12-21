"""Estrés dirigido: buscar las entradas con las que el ORIGINAL es lento, para medir donde de verdad hay que ganar.

Con entradas al azar, muchas funciones lentas nunca pisan su camino lento (diario, 2026-11-19): `menor_ausente`
hace `while k in nums` y, con números al azar, el 0 casi nunca está, así que termina a la primera; `quitar_valor`
hace `while x in copia: copia.pop(...)` y x casi nunca aparece. Resultado: la versión óptima escrita a mano salía
entre un 25 % y un 200 % MÁS LENTA en el benchmark y no había manera de adoptarla (ni de que el modelo la
encontrara). El cuello de botella no era el modelo: era la medición.

Aquí el código deforma las entradas grandes que el original acepta con operadores generales (todos iguales, el
valor buscado repetido o al final, 0..n-1, sin repetidos, el mismo carácter, los delimitadores que aparecen en el
propio código, anidados, sufijo común...) y se queda con las que más ralentizan al original frente a la entrada de
partida del mismo tamaño. Ninguno está escrito para un ejercicio: cada operador es un «peor caso» típico.

Las entradas elegidas sirven dos veces: entran en la equivalencia (los atajos que solo fallan por el camino lento
quedan al descubierto) y en el benchmark, junto a las típicas. El evaluador vigila además que el candidato no se
vuelva mucho más lento en las típicas (ver `InformeEvaluacion.mejora`).
"""
from __future__ import annotations

import ast
import copy
import hashlib
import pickle
import random
import tempfile
import textwrap
import time
from pathlib import Path
from typing import Any, Callable, Iterable, List, Optional, Sequence, Tuple

from mundo_mental.sondeo import respeta_anotaciones

PREFIJO = "estres_dirigido"
# Operadores «realistas»: no buscan el peor caso sino el uso normal que el azar no genera (buscar un valor que SÍ está:
# con listas al azar casi nunca aparece, y `ultimo_indice` no veía la ventaja de buscar desde el final). Entran aunque
# no ralenticen al original (basta con que no lo aceleren de forma absurda).
REALISTAS = {"escalar_en_medio"}
# Súbela al cambiar operadores o criterios: invalida la caché de búsquedas anteriores.
VERSION = 4
_PARES = ("()", "[]", "{}", "<>")


def _es_lista(v: Any) -> bool:
    return isinstance(v, list)


def _escalar(v: Any) -> bool:
    return isinstance(v, (int, float, str)) and not isinstance(v, bool)


def constantes_de(fuente: str, nombre: str) -> str:
    """Caracteres de las cadenas literales de la función `nombre` (p. ej. «()[]{}»), sin repetir y en orden."""
    try:
        arbol = ast.parse(textwrap.dedent(fuente))
    except (SyntaxError, ValueError):
        return ""
    corto = nombre.rsplit(".", 1)[-1]
    nodo = next((n for n in ast.walk(arbol) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and n.name == corto), None)
    vistos: List[str] = []
    for n in ast.walk(nodo) if nodo is not None else ():
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and not _es_docstring(nodo, n):
            for c in n.value:
                if c not in vistos:
                    vistos.append(c)
    return "".join(vistos[:40])


def _es_docstring(fn: ast.AST, nodo: ast.Constant) -> bool:
    cuerpo = getattr(fn, "body", [])
    return bool(cuerpo) and isinstance(cuerpo[0], ast.Expr) and cuerpo[0].value is nodo


def _recortar(entrada: Tuple[Any, ...], largo: int) -> Tuple[Any, ...]:
    return tuple(v[:largo] if isinstance(v, (list, str)) and len(v) > largo else v for v in entrada)


def _con(entrada: Tuple[Any, ...], i: int, valor: Any) -> Tuple[Any, ...]:
    return entrada[:i] + (valor,) + entrada[i + 1:]


def variantes(entrada: Tuple[Any, ...], constantes: str, rng: random.Random) -> List[Tuple[str, Tuple[Any, ...]]]:
    """Deformaciones «peor caso» de una entrada, del mismo tamaño. Generales: no saben qué hace la función."""
    salida: List[Tuple[str, Tuple[Any, ...]]] = []
    # Dos argumentos del mismo tipo (listas o cadenas): el segundo, copia o permutación del primero. Es el peor caso de
    # las funciones que comparan (con dos cadenas al azar casi nunca coinciden las longitudes y `es_anagrama` salía
    # a la primera sin pisar su bucle cuadrático).
    for i, v in enumerate(entrada):
        for j in range(i + 1, len(entrada)):
            w = entrada[j]
            if type(v) is type(w) and isinstance(v, (list, str)) and len(v) >= 2:
                salida.append(("segundo_igual", _con(entrada, j, copy.deepcopy(v))))
                mezcla = list(copy.deepcopy(v))
                rng.shuffle(mezcla)
                salida.append(("segundo_permutado", _con(entrada, j, "".join(mezcla) if isinstance(v, str) else mezcla)))
    for i, v in enumerate(entrada):
        if _es_lista(v) and len(v) >= 2:
            n = len(v)
            salida.append(("todos_iguales", _con(entrada, i, [copy.deepcopy(v[0]) for _ in range(n)])))
            salida.append(("mitad_repetida", _con(entrada, i, copy.deepcopy(v[: n // 2]) * 2)))
            if all(isinstance(x, int) and not isinstance(x, bool) for x in v):
                rango = list(range(n))
                salida.append(("cero_a_n", _con(entrada, i, rango[:])))
                barajado = rango[:]
                rng.shuffle(barajado)
                salida.append(("cero_a_n_barajado", _con(entrada, i, barajado)))
                salida.append(("decreciente", _con(entrada, i, rango[::-1])))
            try:
                salida.append(("ordenada", _con(entrada, i, sorted(v))))
            except TypeError:
                pass
            if all(isinstance(x, str) for x in v):
                largo = max(30, max(len(x) for x in v))
                base = "".join(rng.choices("abcdefgh", k=largo))
                salida.append(("misma_cadena", _con(entrada, i, [base] * n)))
                salida.append(("sufijo_comun", _con(entrada, i, ["".join(rng.choices("abcdefgh", k=rng.randint(1, 8)))
                                                                 + base for _ in range(n)])))
                salida.append(("distintas", _con(entrada, i, [f"{base[:6]}{k}" for k in range(n)])))
            # El valor buscado (otro argumento escalar) repetido, al final, en medio.
            for j, w in enumerate(entrada):
                if j != i and _escalar(w):
                    salida.append(("todo_es_el_escalar", _con(entrada, i, [w] * n)))
                    salida.append(("escalar_al_final", _con(entrada, j, copy.deepcopy(v[-1]))))
                    salida.append(("escalar_en_medio", _con(entrada, j, copy.deepcopy(v[(2 * n) // 3]))))
                    salida.append(("mitad_es_el_escalar", _con(entrada, i, [w if k % 2 else x for k, x in enumerate(v)])))
        elif isinstance(v, str) and len(v) >= 2:
            n = len(v)
            salida.append(("un_caracter", _con(entrada, i, v[0] * n)))
            salida.append(("sin_repetidos", _con(entrada, i, "".join(chr(0x4E00 + k) for k in range(n)))))
            salida.append(("periodica", _con(entrada, i, ((v[:3] if len(set(v[:3])) == 3 else "abc") * n)[:n])))
            if constantes:
                salida.append(("caracteres_del_codigo", _con(entrada, i, "".join(rng.choices(constantes, k=n)))))
                pares = [p for p in _PARES if p[0] in constantes and p[1] in constantes]
                if pares:
                    aperturas = "".join(rng.choice(pares)[0] for _ in range(n // 2))
                    cierre = {p[0]: p[1] for p in pares}
                    salida.append(("anidados", _con(entrada, i, aperturas + "".join(cierre[c] for c in reversed(aperturas)))))
                    salida.append(("pares_seguidos", _con(entrada, i, "".join(rng.choice(pares) for _ in range(n // 2)))))
            for j, w in enumerate(entrada):
                if j != i and isinstance(w, str) and w:
                    salida.append(("todo_es_el_escalar", _con(entrada, i, (w * n)[:n])))
    return salida


def _tiempo(fn: Callable[..., Any], entrada: Tuple[Any, ...]) -> Optional[float]:
    """Mejor de hasta 3 llamadas (None si lanza). La copia no cuenta en el tiempo."""
    mejor = None
    for _ in range(3):
        copia = copy.deepcopy(entrada)
        inicio = time.perf_counter()
        try:
            fn(*copia)
        except Exception:
            return None
        t = time.perf_counter() - inicio
        mejor = t if mejor is None else min(mejor, t)
        if t > 0.02:
            break
    return mejor


def buscar(
    fn: Callable[..., Any],
    bases: Sequence[Tuple[Any, ...]],
    constantes: str = "",
    declaradas: Sequence[Any] = (),
    presupuesto_s: float = 2.5,
    maximo: int = 4,
    tope_llamada_s: float = 0.12,
    minimo_factor: float = 2.0,
    semilla: int = 0,
) -> List[Tuple[str, Tuple[Any, ...]]]:
    """Las entradas (operador, entrada) que más ralentizan a `fn` frente a su base del mismo tamaño.

    Cada variante se prueba creciendo (1/8, 1/4, 1/2 y el tamaño completo) y se detiene antes de pasar de
    `tope_llamada_s` por llamada: un original cúbico no puede comerse el límite de tiempo de la evaluación. Solo se
    quedan las que lo ralentizan al menos `minimo_factor` veces, una por operador, las `maximo` peores.
    """
    rng = random.Random(semilla)
    inicio = time.perf_counter()
    elegidas: List[Tuple[float, str, Tuple[Any, ...]]] = []
    for base in list(bases)[:3]:
        largos = [len(v) for v in base if isinstance(v, (list, str))]
        if not largos or max(largos) < 16:
            continue
        completo = max(largos)
        for operador, variante in variantes(base, constantes, rng):
            if time.perf_counter() - inicio > presupuesto_s and elegidas:
                break  # sin nada aún, se sigue: con la CPU ocupada el presupuesto se agotaba sin encontrar nada
            if declaradas and not respeta_anotaciones(variante, declaradas):
                continue
            mejor = None
            for largo in (completo // 8, completo // 4, completo // 2, completo):
                v = _recortar(variante, largo)
                t_v = _tiempo(fn, v)
                if t_v is None:
                    mejor = None
                    break
                t_b = _tiempo(fn, _recortar(base, largo))
                if t_b is None:
                    break
                mejor = (t_v / max(t_b, 1e-6), v)
                if t_v * 8 > tope_llamada_s:  # duplicar el tamaño podría multiplicar el tiempo por 8 (cúbico)
                    break
            if mejor and (mejor[0] >= minimo_factor or (operador in REALISTAS and mejor[0] >= 0.3)):
                elegidas.append((mejor[0], operador, mejor[1]))
    elegidas.sort(key=lambda e: -e[0])
    resultado: List[Tuple[str, Tuple[Any, ...]]] = []
    usados = set()
    for factor, operador, v in elegidas:
        if operador in usados or (len(resultado) >= maximo and operador not in REALISTAS):
            continue
        usados.add(operador)
        resultado.append((f"{PREFIJO}:{operador} (x{factor:.0f} más lento)", v))
    return resultado


def _ruta_cache(clave: str) -> Path:
    return Path(tempfile.gettempdir()) / "mundo_mental_estres" / f"{clave}.pkl"


def buscar_con_cache(fn: Callable[..., Any], bases: Sequence[Tuple[Any, ...]], fuente: str, nombre: str,
                     declaradas: Sequence[Any] = (), **opciones: Any) -> List[Tuple[str, Tuple[Any, ...]]]:
    """`buscar` recordando el resultado por (fuente del original, función, bases): cada candidato de la misma
    función se evalúa en un proceso nuevo y la búsqueda cuesta unos segundos."""
    huella = hashlib.sha1()
    huella.update(f"v{VERSION}".encode("utf-8"))
    huella.update(fuente.encode("utf-8", "replace"))
    huella.update(nombre.encode("utf-8"))
    huella.update(repr([tuple(len(v) if isinstance(v, (list, str)) else repr(v)[:20] for v in b)
                        for b in list(bases)[:3]]).encode("utf-8"))
    from mundo_mental.efectos import pausar_efectos  # la caché es andamiaje del juez, no un efecto del código probado
    with pausar_efectos():
        ruta = _ruta_cache(huella.hexdigest()[:24])
        try:
            with ruta.open("rb") as f:
                return pickle.load(f)
        except Exception:
            pass
    resultado = buscar(fn, bases, constantes_de(fuente, nombre), declaradas, **opciones)
    with pausar_efectos():
        try:
            ruta.parent.mkdir(parents=True, exist_ok=True)
            temporal = ruta.with_suffix(".tmp")
            with temporal.open("wb") as f:
                pickle.dump(resultado, f)
            temporal.replace(ruta)
        except Exception:  # sin caché se repite la búsqueda; no es un error
            pass
    return resultado


def describir(casos: Iterable[Any]) -> List[str]:
    """Las descripciones de los casos de estrés dirigido (para contarle al modelo dónde es lento el original)."""
    return [c.descripcion[len(PREFIJO) + 1:] for c in casos if str(getattr(c, "descripcion", "")).startswith(PREFIJO)]


# Cómo contárselo al modelo: (español para Corazón, inglés para el taller, cuyos prompts van en inglés).
_FRASES = {
    "todos_iguales": ("todos los elementos iguales", "all elements equal"),
    "mitad_repetida": ("la misma mitad repetida dos veces", "the same half repeated twice"),
    "cero_a_n": ("los números 0, 1, 2, …, n-1", "the numbers 0, 1, 2, ..., n-1"),
    "cero_a_n_barajado": ("los números 0..n-1 desordenados", "the numbers 0..n-1 shuffled"),
    "decreciente": ("una lista decreciente", "a decreasing list"),
    "ordenada": ("una lista ordenada", "a sorted list"),
    "misma_cadena": ("la misma cadena larga repetida", "the same long string repeated"),
    "sufijo_comun": ("cadenas largas que terminan igual", "long strings sharing a long suffix"),
    "distintas": ("cadenas todas distintas", "all-distinct strings"),
    "todo_es_el_escalar": ("el valor buscado en todas las posiciones", "the searched value at every position"),
    "escalar_al_final": ("el valor buscado al final", "the searched value at the end"),
    "escalar_en_medio": ("el valor buscado presente (a 2/3 de la lista)", "the searched value present (2/3 into the list)"),
    "mitad_es_el_escalar": ("el valor buscado en la mitad de las posiciones", "the searched value at half the positions"),
    "un_caracter": ("un único carácter repetido", "a single repeated character"),
    "segundo_igual": ("los dos argumentos iguales", "both arguments equal"),
    "segundo_permutado": ("el segundo argumento, una permutación del primero",
                          "the second argument a permutation of the first"),
    "sin_repetidos": ("un texto largo sin caracteres repetidos", "a long text with no repeated character"),
    "periodica": ("un texto periódico (abcabc…)", "a periodic text (abcabc...)"),
    "caracteres_del_codigo": ("texto hecho solo de los caracteres que la función busca",
                              "text made only of the characters the function looks for"),
    "anidados": ("delimitadores profundamente anidados ((([[…]])))", "deeply nested delimiters ((([[...]])))"),
    "pares_seguidos": ("muchos pares de delimitadores seguidos ()[]{}…", "many delimiter pairs in a row ()[]{}..."),
}


def explicar(descripciones: Sequence[str], ingles: bool = False, maximo: int = 3) -> str:
    """«anidados (x279 más lento)» → frase para el prompt. "" si no hay nada que contar."""
    partes = []
    for d in list(descripciones):
        operador, _, resto = d.partition(" ")
        frase = _FRASES.get(operador)
        if frase is None or operador in REALISTAS or len(partes) >= maximo:
            continue  # lo realista no es «lento»: no se le cuenta al modelo como peor caso
        factor = resto.strip("()").split(" ")[0]
        partes.append(f"{frase[1 if ingles else 0]} ({factor} {'slower' if ingles else 'más lento'})")
    if not partes:
        return ""
    if ingles:
        return ("Measured: the original is SLOW with " + "; ".join(partes)
                + ". Your version must be fast on such inputs (and not slower on normal ones).")
    return ("Medido: el original es LENTO con " + "; ".join(partes)
            + ". Tu versión debe ser rápida con esas entradas (y no más lenta con las normales).")


def donde_es_lento(fn: Callable[..., Any], entradas: Sequence[Tuple[Any, ...]], fuente: str, nombre: str,
                   declaradas: Sequence[Any] = ()) -> List[str]:
    """Descripciones («operador (xN más lento)») del estrés dirigido sobre las entradas más grandes de `entradas`."""
    def tamano(e: Tuple[Any, ...]) -> int:
        return max([len(v) for v in e if isinstance(v, (list, str))] or [0])
    bases = sorted((tuple(e) for e in entradas), key=tamano, reverse=True)[:3]
    try:
        return [d[len(PREFIJO) + 1:] for d, _ in buscar_con_cache(fn, bases, fuente, nombre, declaradas)]
    except Exception:
        return []
