"""Sondeo de la función original: descubre qué tipos de entrada acepta de verdad y genera una batería con ellos.

Por qué existe: deducir tipos por el nombre del parámetro (`partes`, `a`, `b`...) falla casi siempre. Con tipos mal
deducidos la batería (1) no cubre los casos reales (un candidato incorrecto pasa) y (2) está llena de entradas absurdas
(`([], False)`) con las que el original «funciona» por casualidad y un candidato correcto falla.

El sondeo ejecuta el ORIGINAL con valores de varias familias de tipos y se queda con las combinaciones con las que casi
nunca lanza excepción. Debe correr dentro del subproceso aislado, igual que el resto de la evaluación.
"""
from __future__ import annotations

import copy
import inspect
import itertools
import random
import time
from dataclasses import dataclass, field
import collections.abc
import typing
from typing import Any, Callable, FrozenSet, List, Mapping, Optional, Sequence, Set, Tuple

from mundo_mental.tipos import CasoPrueba

# De la más a la menos frecuente en código real: si se agota el tiempo, las primeras ya se han probado.
FAMILIAS: Tuple[str, ...] = ("lista_enteros", "cadena", "entero", "lista_cadenas", "diccionario", "flotante")
SONDEO_NO_HASHEABLE = "sondeo no hasheable"

_ENTEROS_FRONTERA = (0, 1, -1, 2, 3, -7, 10, 100, -100, 2**31, -2**31)
_CADENAS_FRONTERA = ("", " ", "a", "aa", "ab", "ba", "0", "-1", "Hola", "ñ", "a,b", ",")
_ENTEROS_POCOS = (0, 1, -1, 2, 3)  # pocos valores distintos → listas con repetidos y orden interesante
_CADENAS_POCAS = ("", "a", "b", "ab")  # incluye la vacía, que rompe muchos «optimizaciones» ingenuas
_TOPE_ASIGNACIONES = 1300  # 6**4: hasta cuatro parámetros se prueban todas las combinaciones
# Casos frontera fijos por familia: vacíos AL PRINCIPIO, repetidos, opuestos. No dependen del azar: antes, que un
# `",".join` se detectara dependía de que saliera por suerte una lista que empezara por "".
_FRONTERA = {
    "lista_cadenas": (["", "a"], ["", "", "b"], ["a", "", "b", ""], ["ab", "ab", "a"]),
    "lista_enteros": ([0, 0], [1, -1, 1], [-1, 0, 1, 0, -1], [3, 3, 3]),
    "cadena": ("", " ", "a a", "abca"),
}


@dataclass
class Sondeo:
    casos: List[CasoPrueba] = field(default_factory=list)
    asignaciones: List[Tuple[str, ...]] = field(default_factory=list)  # familias compatibles, una por parámetro
    agotado_por_tiempo: bool = False
    # Por parámetro: familias que admite su anotación de tipo, o None si no la tiene (o no se entiende).
    declaradas: List[Optional[FrozenSet[str]]] = field(default_factory=list)


class _SinTiempo(Exception):
    pass


_PAREJAS_TEXTO = (("aaa", "aa"), ("aaaa", "aa"), ("ababa", "aba"), ("abab", "ab"), ("aa", "a"), ("a", "aa"),
                  ("aaa", "a"), ("abcabc", "bca"), ("aaaa", "aaa"), ("ba", "ab"))


def generar(familia: str, rng: random.Random, tamano: str = "pequeno") -> Any:
    """Un valor de `familia`. `tamano`: `pequeno` (pocos valores distintos, listas cortas), `normal`, `grande` o
    `grande_prefijo` (como `grande`, salvo listas de cadenas largas con un prefijo común)."""
    if tamano == "grande_prefijo":
        if familia == "lista_cadenas":
            # Estrés con cadenas largas que comparten un prefijo (rutas, URLs, identificadores). Con cadenas cortas
            # al azar, cualquier comparación entre elementos terminaba en el primer carácter y el benchmark no veía
            # la diferencia entre recorrer carácter a carácter en Python y comparar en C (prefijo_comun).
            prefijo = "".join(rng.choices("abcdefgh/", k=rng.randint(40, 80)))
            return [prefijo + "".join(rng.choices("abcdefgh", k=rng.randint(1, 12))) for _ in range(rng.randint(300, 500))]
        tamano = "grande"
    if familia == "entero":
        return rng.choice(_ENTEROS_FRONTERA) if rng.random() < 0.5 else rng.randint(-1000, 1000)
    if familia == "flotante":
        return rng.choice((0.0, -0.0, 1.5, -2.25, 1e-9, 3.14159, 1e9, float(rng.randint(-50, 50))))
    if familia == "cadena":
        if tamano == "grande":
            # Casos de estrés: texto largo con palabras y caracteres repetidos. Con cadenas de 14 caracteres como
            # máximo, el benchmark no distinguía una versión O(n) de una O(n²) (contar_palabras, caracteres_unicos).
            vocabulario = ["".join(rng.choices("abcdefgh", k=rng.randint(1, 5))) for _ in range(12)]
            return " ".join(rng.choice(vocabulario) for _ in range(rng.randint(80, 130)))
        tirada = rng.random()
        if tirada < 0.4:
            return rng.choice(_CADENAS_FRONTERA)
        if tirada < 0.65:
            # Alfabeto mínimo ("aaaa", "abab"): donde aparecen solapamientos, repeticiones y palíndromos. Sin esto el
            # juez aceptó `texto.count(sub)` para contar apariciones solapadas (17-dic).
            return "".join(rng.choices("ab"[:rng.randint(1, 2)], k=rng.randint(1, 9)))
        if tirada < 0.8:
            # Mayúsculas y minúsculas mezcladas: sin esto el juez aceptó pasar a minúsculas una función que las
            # distingue (17-dic).
            return "".join(rng.choices("aAbBcCeEzZ 1", k=rng.randint(1, 10)))
        return "".join(rng.choices("abcdefghij0123456789_- ", k=rng.randint(1, 14)))
    largo = {"pequeno": rng.randint(0, 6), "normal": rng.randint(0, 40), "grande": rng.randint(300, 500)}[tamano]
    if familia == "lista_enteros":
        pozo = _ENTEROS_POCOS if tamano == "pequeno" else None
        return [rng.choice(pozo) if pozo else rng.randint(-200, 200) for _ in range(largo)]
    if familia == "lista_cadenas":
        pozo = _CADENAS_POCAS if tamano == "pequeno" else _CADENAS_FRONTERA
        return [rng.choice(pozo) for _ in range(largo)]
    if familia == "diccionario":
        return {rng.choice(("a", "b", "c", "id", "x")): rng.randint(-5, 5) for _ in range(min(largo, 6))}
    raise ValueError(f"Familia desconocida: {familia}")


def familia_de(valor: Any) -> str:
    """Familia de un valor; `lista_vacia` encaja en cualquier familia de lista."""
    if isinstance(valor, bool):
        return "booleano"
    if isinstance(valor, int):
        return "entero"
    if isinstance(valor, float):
        return "flotante"
    if isinstance(valor, str):
        return "cadena"
    if isinstance(valor, (list, tuple)):
        if not valor:
            return "lista_vacia"
        if all(isinstance(v, int) and not isinstance(v, bool) for v in valor):
            return "lista_enteros"
        if all(isinstance(v, str) for v in valor):
            return "lista_cadenas"
        if all(isinstance(v, (list, tuple)) for v in valor):
            return "lista_anidada"
        return "otro"
    if isinstance(valor, dict):
        return "diccionario"
    return "otro"


def _encaja_valor(valor: Any, familia: str) -> bool:
    actual = familia_de(valor)
    if actual == familia:
        return True
    if actual == "lista_vacia":
        return familia in ("lista_enteros", "lista_cadenas", "lista_anidada")
    return actual == "entero" and familia == "flotante"  # un entero es un flotante válido


def encaja(entrada: Sequence[Any], asignaciones: Sequence[Tuple[str, ...]]) -> bool:
    """¿La entrada tiene, argumento por argumento, la forma de alguna asignación compatible?"""
    return any(
        len(asignacion) == len(entrada) and all(_encaja_valor(v, f) for v, f in zip(entrada, asignacion))
        for asignacion in asignaciones
    )


_LISTAS = frozenset({"lista_enteros", "lista_cadenas"})
_SECUENCIAS = (list, tuple, collections.abc.Sequence, collections.abc.Iterable, collections.abc.Collection,
               collections.abc.MutableSequence)


def _familias_de_tipo(tipo: Any) -> Optional[FrozenSet[str]]:
    """Familias que admite una anotación; None si no restringe nada que el sondeo sepa generar."""
    if tipo is str:
        return frozenset({"cadena"})
    if tipo is int:
        return frozenset({"entero"})
    if tipo is float:
        return frozenset({"flotante", "entero"})  # PEP 484: un int es un float válido
    origen = typing.get_origin(tipo) or tipo
    argumentos = typing.get_args(tipo)
    if origen is typing.Union or str(origen) == "<class 'types.UnionType'>":
        partes = [_familias_de_tipo(a) for a in argumentos if a is not type(None)]
        if not partes or any(p is None for p in partes):
            return None
        return frozenset().union(*partes)
    if origen in (dict, collections.abc.Mapping, collections.abc.MutableMapping):
        return frozenset({"diccionario"})
    if origen in _SECUENCIAS:
        if _es_secuencia_de_secuencias(tipo):
            return _LISTAS | {"lista_anidada"}
        if len(argumentos) == 1 or (origen is tuple and len(argumentos) == 2 and argumentos[1] is Ellipsis):
            elemento = argumentos[0]
            if elemento is int:
                return frozenset({"lista_enteros"})
            if elemento is str:
                return frozenset({"lista_cadenas"})
        return _LISTAS
    return None  # bool, Any, clases propias...: el sondeo no los distingue o no los genera


def _es_secuencia_de_secuencias(tipo: Any) -> bool:
    """¿`list[list[int]]`, `list[tuple[...]]`...? Ahí las listas de cadenas solo hacen de suplentes de las
    listas interiores."""
    if (typing.get_origin(tipo) or tipo) not in _SECUENCIAS:
        return False
    argumentos = typing.get_args(tipo)
    return len(argumentos) == 1 and (typing.get_origin(argumentos[0]) or argumentos[0]) in _SECUENCIAS


def _posiciones_anidadas(fn: Callable[..., Any]) -> Set[int]:
    """Posiciones de los parámetros obligatorios anotados como secuencia de secuencias."""
    try:
        pistas = typing.get_type_hints(fn)
        parametros = list(inspect.signature(fn).parameters.values())
    except Exception:
        return set()
    admitidos = (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    obligatorios = [p for p in parametros if p.kind in admitidos and p.default is inspect.Parameter.empty]
    return {i for i, p in enumerate(obligatorios) if p.name in pistas and _es_secuencia_de_secuencias(pistas[p.name])}


def _casos_anidados(fn, declaradas, semilla):
    """Añade entradas de secuencias anidadas anotadas, incluidas parejas de índices válidos.

    Las familias y casos previos se conservan. Esto permite comprobar algoritmos sobre aristas o matrices
    con enteros de verdad, además de las cadenas que antes actuaban como secuencias interiores.
    """
    posiciones = _posiciones_anidadas(fn)
    if not posiciones:
        return []
    try:
        pistas = typing.get_type_hints(fn)
        parametros = [p for p in inspect.signature(fn).parameters.values()
                      if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD) and p.default is p.empty]
    except Exception:
        return []
    elementos = {j: typing.get_args(pistas[parametros[j].name])[0] for j in posiciones}
    for elemento in elementos.values():
        tipos = typing.get_args(elemento)
        if not tipos or any(t not in (int, Ellipsis) for t in tipos):
            return []
    rng = random.Random(semilla)
    casos = []
    for i in range(42):
        vertices = rng.randint(1, 20) if i >= 2 else 100
        cantidad = rng.randint(0, 20) if i >= 2 else 300
        entrada = []
        for j, p in enumerate(parametros):
            if j in posiciones:
                elemento = elementos[j]
                clase = tuple if typing.get_origin(elemento) is tuple else list
                ancho = len(typing.get_args(elemento)) if clase is tuple and Ellipsis not in typing.get_args(elemento) else 2
                if clase is list and i >= 34:
                    entrada.append([clase(rng.randrange(vertices) for _ in range(rng.randint(0, 5)))
                                    for _ in range(cantidad)])
                else:
                    entrada.append([clase(rng.randrange(vertices) for _ in range(ancho)) for _ in range(cantidad)])
            elif j < len(declaradas) and declaradas[j] == {"entero"}:
                entrada.append(vertices)
            else:
                disponibles = [f for f in FAMILIAS if j >= len(declaradas) or declaradas[j] is None or f in declaradas[j]]
                if not disponibles:
                    break
                entrada.append(generar(disponibles[0], rng))
        if len(entrada) == len(parametros):
            casos.append(CasoPrueba(entrada=tuple(entrada), descripcion="sondeo", es_estres=i < 2))
    return casos


def familias_declaradas(fn: Callable[..., Any]) -> List[Optional[FrozenSet[str]]]:
    """Por cada parámetro obligatorio, las familias que admite su anotación (None = sin restricción).

    Si la función declara `texto: str`, que el original «acepte» también una lista de cadenas es duck typing
    accidental, no parte del contrato: sin esto, `texto[::-1]` se rechazaba porque con `['']` devuelve una lista.
    """
    try:
        pistas = typing.get_type_hints(fn)
        parametros = list(inspect.signature(fn).parameters.values())
    except Exception:  # anotaciones que no se pueden resolver: se ignoran
        return []
    admitidos = (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    return [
        _familias_de_tipo(pistas[p.name]) if p.name in pistas else None
        for p in parametros if p.kind in admitidos and p.default is inspect.Parameter.empty
    ]


def respeta_anotaciones(entrada: Sequence[Any], declaradas: Sequence[Optional[FrozenSet[str]]]) -> bool:
    """¿Cada argumento encaja con la anotación de su parámetro? Sin anotaciones, siempre."""
    return all(
        permitidas is None or any(_encaja_valor(v, f) for f in permitidas)
        for v, permitidas in zip(entrada, declaradas)
    )


def _parametros_obligatorios(fn: Callable[..., Any]) -> int:
    try:
        parametros = inspect.signature(fn).parameters.values()
    except (TypeError, ValueError):
        return 0
    admitidos = (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
    return sum(1 for p in parametros if p.kind in admitidos and p.default is inspect.Parameter.empty)


def diccionario_de(fn: Callable[..., Any], maximo: int = 40) -> List[str]:
    """Cadenas que la función contiene (constantes de su código, también de funciones anidadas) o lee de su módulo
    (variables globales que son textos, conjuntos de textos o expresiones regulares), más sus caracteres sueltos."""
    salida: Set[str] = set()

    def textos(valor: Any) -> None:
        if isinstance(valor, str) and 0 < len(valor) <= 24:
            salida.add(valor)
        elif isinstance(valor, (frozenset, set, tuple, list)) and len(valor) <= 200:
            for v in valor:
                if isinstance(v, str) and 0 < len(v) <= 24:
                    salida.add(v)
        elif hasattr(valor, "pattern") and isinstance(getattr(valor, "pattern"), str):
            salida.update(c for c in valor.pattern if not c.isalnum() and c not in "\\.^$*+?{}[]|()")

    try:
        codigo = fn.__code__
    except AttributeError:
        return []
    pendientes = [codigo]
    while pendientes:
        c = pendientes.pop()
        for k in c.co_consts:
            if hasattr(k, "co_consts"):
                pendientes.append(k)
            else:
                textos(k)
        for nombre in c.co_names:
            textos(getattr(fn, "__globals__", {}).get(nombre))
    for d in (getattr(fn, "__defaults__", None) or ()):
        textos(d)
        textos(getattr(d, "__self__", None))  # `re.compile(...).match`: la expresión regular está en __self__
    caracteres = {c for t in salida for c in t if not c.isalnum()}
    palabras = sorted(t for t in salida if len(t) > 1)
    sueltos = sorted((salida | caracteres) - set(palabras), key=lambda c: (not c.isprintable(), c))
    return (palabras[:maximo // 2] + sueltos)[:maximo]  # primero las palabras: son las que distinguen


def _de_diccionario(rng: random.Random, diccionario: Sequence[str]) -> str:
    """Un texto hecho con piezas del diccionario, espacios y cambios de mayúsculas (lo que rompe las comparaciones)."""
    piezas = [rng.choice(diccionario) for _ in range(rng.randint(1, 3))]
    texto = rng.choice(["", " ", "  ", "a", "x."]).join(piezas)
    forma = rng.random()
    if forma < 0.2:
        texto = texto.lower()
    elif forma < 0.35:
        texto = "  " + texto + " \n"
    elif forma < 0.45:
        texto = texto + "." + rng.choice(["txt", "", " "])
    return texto


# Valores dirigidos por familia. Se copian antes de entregarlos al llamante.
_VALORES_PISTA = {
    "vacia": {"cadena": "", "lista_enteros": [], "lista_cadenas": [], "diccionario": {}},
    "un_elemento": {"cadena": "a", "lista_enteros": [1], "lista_cadenas": ["a"]},
    "negativo": {"entero": -7, "flotante": -2.25, "lista_enteros": [-7, 2]},
    "cero": {"entero": 0, "flotante": 0.0, "lista_enteros": [0]},
    "mayusculas": {"cadena": "aBcD", "lista_cadenas": ["aBcD", "ABcd"]},
    "espacios": {"cadena": " a\tb \n", "lista_cadenas": [" a ", "\tb"]},
    "repetidos": {"cadena": "ababa", "lista_enteros": [3, 5, 3], "lista_cadenas": ["ab", "cd", "ab"]},
    "no_hasheable": {"lista_enteros": [[1], [2], [1]], "lista_cadenas": [["a"], ["b"], ["a"]]},
    "unicode": {"cadena": "Ée\u0301ß中", "lista_cadenas": ["É", "e\u0301", "中"]},
    "grande": {"cadena": "aBa " * 70, "lista_enteros": list(range(256)), "lista_cadenas": ["ab", "cd"] * 130},
    "frontera_numerica": {"entero": 2**31, "flotante": 2.0**53},
    "otro": {"cadena": "xyz", "entero": 7, "flotante": 1.25, "diccionario": {"x": 1}},
}


def casos_por_categoria(
    asignacion: Sequence[str], categorias: Mapping[str, float] | Sequence[str], rng: random.Random,
) -> List[Tuple[Any, ...]]:
    """Construye entradas para las tres primeras pistas, ordenadas por probabilidad si hay puntuaciones."""
    orden = sorted(categorias, key=categorias.__getitem__, reverse=True) if isinstance(categorias, Mapping) else categorias
    entradas = []
    for categoria in list(dict.fromkeys(orden))[:3]:
        if categoria == "solapado":
            textos = [i for i, f in enumerate(asignacion) if f == "cadena"]
            if len(textos) >= 2:
                for pareja in _PAREJAS_TEXTO[:3]:
                    dirigidos = dict(zip(textos[:2], pareja))
                    entradas.append(tuple(dirigidos[i] if i in dirigidos else generar(f, rng)
                                          for i, f in enumerate(asignacion)))
            continue
        valores = _VALORES_PISTA.get(categoria, {})
        for posicion, familia in enumerate(asignacion):
            if familia in valores:
                entradas.append(tuple(copy.deepcopy(valores[f]) if i == posicion else generar(f, rng)
                                      for i, f in enumerate(asignacion)))
    return entradas


def sondear(
    fn: Callable[..., Any],
    semilla: int,
    presupuesto_s: float = 3.0,
    ensayos: int = 6,
    umbral: float = 0.8,
    casos_por_asignacion: int = 14,
    casos_minimos: int = 42,
    max_asignaciones: int = 12,
    *,
    pistas: Mapping[str, float] | Sequence[str] | None = None,
) -> Sondeo:
    """Prueba `fn` con combinaciones de familias y genera casos con las que acepta. Determinista dada la semilla.

    Una combinación es compatible si `fn` no lanza en al menos `umbral` de `ensayos` llamadas con valores nuevos
    (así se descartan las que «funcionan» solo porque un argumento no llega a usarse).
    """
    n = _parametros_obligatorios(fn)
    if n == 0 or len(FAMILIAS) ** n > _TOPE_ASIGNACIONES:
        return Sondeo()
    rng = random.Random(semilla)
    inicio = time.perf_counter()
    puntuadas: List[Tuple[float, int, Tuple[str, ...]]] = []
    listas_sin_vacias: Set[Tuple[str, ...]] = set()
    agotado = False
    declaradas = familias_declaradas(fn)
    anidadas = _posiciones_anidadas(fn)
    combinaciones = list(itertools.product(FAMILIAS, repeat=n))
    if any(d is not None for d in declaradas):
        acordes = [a for a in combinaciones if all(d is None or f in d for f, d in zip(a, declaradas))]
        if acordes:  # si la anotación no deja nada que el sondeo sepa generar, se ignora
            combinaciones = acordes
        else:
            declaradas = []

    def quitar_cadenas_vacias(asignacion: Tuple[str, ...], entrada: Tuple[Any, ...]) -> Tuple[Any, ...]:
        return tuple([v or "a" for v in arg] if familia == "lista_cadenas" else arg
                     for familia, arg in zip(asignacion, entrada))

    def probar(asignacion: Tuple[str, ...], sin_vacias: bool = False) -> float:
        exitos = 0
        for _ in range(ensayos):
            if time.perf_counter() - inicio > presupuesto_s:
                raise _SinTiempo
            args = tuple(generar(f, rng) for f in asignacion)
            if sin_vacias:
                args = quitar_cadenas_vacias(asignacion, args)
            try:
                fn(*copy.deepcopy(args))
                exitos += 1
            except Exception:
                pass
        return exitos / ensayos

    try:
        for orden, asignacion in enumerate(combinaciones):
            proporcion = probar(asignacion)
            if proporcion >= umbral:
                puntuadas.append((-proporcion, orden, asignacion))
        if not puntuadas and any(d == {"lista_cadenas"} for d in declaradas):
            # Leer el primer o último carácter es válido para palabras no vacías. Si falló el sondeo
            # de una lista de palabras declarada, prueba una restricción de contenido antes de descartarla.
            for orden, asignacion in enumerate(combinaciones):
                proporcion = probar(asignacion, sin_vacias=True)
                if proporcion >= umbral:
                    puntuadas.append((-proporcion, orden, asignacion))
                    listas_sin_vacias.add(asignacion)
    except _SinTiempo:
        agotado = True

    puntuadas.sort()
    diccionario = diccionario_de(fn)
    asignaciones = [a for _, _, a in puntuadas[:max_asignaciones]]
    casos: List[CasoPrueba] = []
    for asignacion in asignaciones:
        # Con pocas combinaciones compatibles (p. ej. una sola, por una anotación `texto: str`) se generan más casos
        # de cada una, para no quedarse por debajo del mínimo de entradas válidas del criterio de adopción.
        for i in range(max(casos_por_asignacion, -(-casos_minimos // len(asignaciones)))):
            tamano = ("grande", "grande_prefijo")[i] if i < 2 else ("normal" if i < 5 else "pequeno")
            # Con `list[list[int]]` las cadenas hacen de listas interiores: 480 cadenas de ~80 caracteres eran
            # ~38 000 elementos aplanados y el original cuadrático tardaba 51 s por llamada (timeout, 2026-12-15).
            entrada = tuple(generar(f, rng, "grande" if tamano == "grande_prefijo" and k in anidadas else tamano)
                            for k, f in enumerate(asignacion))
            if asignacion in listas_sin_vacias:
                entrada = quitar_cadenas_vacias(asignacion, entrada)
            casos.append(CasoPrueba(entrada=entrada, es_estres=tamano.startswith("grande"), descripcion="sondeo"))
        # Cada argumento recorre sus valores frontera; el resto, valores pequeños al azar.
        for posicion, familia in enumerate(asignacion):
            for valor in _FRONTERA.get(familia, ()):
                entrada = tuple(copy.deepcopy(valor) if i == posicion else generar(f, rng)
                                for i, f in enumerate(asignacion))
                casos.append(CasoPrueba(entrada=entrada, descripcion="sondeo frontera"))
        # Dos textos: parejas fijas con solapamientos y repeticiones («aaa» contiene «aa» dos veces si se solapan).
        # Al azar casi nunca salen juntas; sin ellas el juez aceptó `texto.count(sub)` para contar solapadas.
        if tuple(asignacion) == ("cadena", "cadena"):
            for pareja in _PAREJAS_TEXTO:
                casos.append(CasoPrueba(entrada=pareja, descripcion="sondeo frontera"))
        # Elementos que no se pueden usar como clave (listas, diccionarios) en listas sin tipo de elemento declarado:
        # sin esto el juez aceptó `dict.fromkeys` en typing._deduplicate_unhashable, que existe justo para ellos.
        sin_tipo = [k for k, f in enumerate(asignacion) if f.startswith("lista") and
                    (k >= len(declaradas) or declaradas[k] is None)]
        if sin_tipo:
            for lista in ([[1], [2], [1]], [[1, 2], [1, 2]], [{"a": 1}, {"a": 1}, {"b": 2}], [[], [0], []]):
                entrada = tuple(copy.deepcopy(lista) if k in sin_tipo else generar(f, rng)
                                for k, f in enumerate(asignacion))
                # La evaluación de bibliotecas exige preservar también las entradas de protocolo que el original admite.
                casos.append(CasoPrueba(entrada=entrada, descripcion=SONDEO_NO_HASHEABLE))
        # Enteros relativos a la lista (k, ventana, paso...): al azar casi nunca salía 1 <= n < len(lista), y el juez
        # aceptó mutantes de top_k_menor_ventana que solo fallan con ventanas que se deslizan (17-dic).
        listas = [k for k, f in enumerate(asignacion) if f in _LISTAS]
        enteros = [k for k, f in enumerate(asignacion) if f == "entero"]
        if listas and enteros:
            for i in range(40):
                base = [generar(asignacion[k], rng, "pequeno") for k in listas]
                largo = max(rng.randint(4, 9), len(base[0]))
                base[0] = base[0] + [rng.choice(_CADENAS_POCAS if asignacion[listas[0]] == "lista_cadenas"
                                                else _ENTEROS_POCOS) for _ in range(largo - len(base[0]))]
                largo = len(base[0])
                valores = (1, 2, 3, largo - 1, largo // 2, largo, largo + 1)
                entrada = list(generar(f, rng) for f in asignacion)
                for k, v in zip(listas, base):
                    entrada[k] = v
                for k in enteros:
                    entrada[k] = rng.choice(valores)
                casos.append(CasoPrueba(entrada=tuple(entrada), descripcion="sondeo"))
        # Diccionario (como los fuzzers): textos hechos con las cadenas que la propia función contiene o lee de su
        # módulo. Sin esto el juez aceptó `not linea.strip()` para «línea vacía o solo '#'» (17-dic): al azar nunca
        # salía un '#'.
        if diccionario and any(f in ("cadena", "lista_cadenas") for f in asignacion):
            # Primero cada pieza sola y rodeada de espacios (sin depender del azar), después combinaciones.
            fijas = [t for pieza in diccionario[:10] for t in (pieza, f"  {pieza} \n", pieza.lower())]
            for texto in dict.fromkeys(fijas):
                entrada = tuple(texto if f == "cadena" else [texto] if f == "lista_cadenas" else generar(f, rng)
                                for f in asignacion)
                casos.append(CasoPrueba(entrada=entrada, descripcion="sondeo frontera"))
            for _ in range(16):
                entrada = tuple(_de_diccionario(rng, diccionario) if f == "cadena"
                                else [_de_diccionario(rng, diccionario) for _ in range(rng.randint(0, 5))]
                                if f == "lista_cadenas" else generar(f, rng) for f in asignacion)
                casos.append(CasoPrueba(entrada=entrada, descripcion="sondeo frontera"))
    if pistas:
        extra = []
        rng_pistas = random.Random(semilla)
        for asignacion in asignaciones:
            for entrada in casos_por_categoria(asignacion, pistas, rng_pistas):
                if any(f in _LISTAS and familia_de(v) == "otro" and k not in anidadas
                       and k < len(declaradas) and declaradas[k] is not None
                       for k, (f, v) in enumerate(zip(asignacion, entrada))):
                    continue
                extra.append(CasoPrueba(entrada=entrada, descripcion="sondeo fiscal",
                                       es_estres=any(isinstance(v, (list, str)) and len(v) > 200 for v in entrada)))
        casos = extra + casos
    casos.extend(_casos_anidados(fn, declaradas, semilla))
    return Sondeo(casos, asignaciones, agotado, declaradas)
