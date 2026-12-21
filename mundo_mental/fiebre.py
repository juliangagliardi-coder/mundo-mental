"""Fiebre: lo que Mundo Mental quiere mejorar, medido. Motivación intrínseca sin modelo.

Dos cosas:
- **Ideas por 1.000 intentos**: adopciones / candidatos probados × 1000. Mide si piensa mejor (pocas propuestas
  buenas) o solo más (muchas propuestas al azar). Es la métrica de «no tirar al azar».
- **Progreso de aprendizaje por zona** (Oudeyer y Kaplan, 2007): una zona es una familia de funciones con la misma
  forma (anidamiento de bucles y operaciones clave). La curiosidad no va donde más falla (lo imposible aburre) ni
  donde ya acierta (lo dominado también): va donde su tasa de éxito está CAMBIANDO más deprisa. Las zonas sin
  progreso se aburren y se visitan poco; nunca cero (exploración).

Solo lee el historial y el código; no ejecuta nada.
"""
from __future__ import annotations

import ast
import random
from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

ADOPTADOS = ("adoptado_y_escrito_en_disco", "simulado_adoptable")
VENTANA = 8          # intentos por mitad de ventana para estimar el progreso
EXPLORACION = 0.08   # peso mínimo de una zona aburrida o nueva: nunca se olvida del todo


def ideas_por_mil(historial: Iterable[Mapping[str, Any]]) -> Tuple[int, int, float]:
    """(adopciones, candidatos probados, ideas por 1.000 intentos). Sin intentos registrados cuenta 1."""
    adoptadas = intentos = 0
    for r in historial:
        intentos += max(1, int(r.get("intentos") or 1))
        adoptadas += r.get("resultado") in ADOPTADOS
    return adoptadas, intentos, 1000.0 * adoptadas / max(1, intentos)


def ideas_por_mil_por_dia(historial: Iterable[Mapping[str, Any]]) -> List[Tuple[str, float, int]]:
    """[(día, ideas por 1.000, adopciones)] en orden: la curva que debe subir si aprende a pensar."""
    por_dia: Dict[str, List[Mapping[str, Any]]] = defaultdict(list)
    for r in historial:
        por_dia[str(r.get("fecha", ""))[:10]].append(r)
    return [(dia, ideas_por_mil(rs)[2], ideas_por_mil(rs)[0]) for dia, rs in sorted(por_dia.items()) if dia]


def zona(codigo: Optional[str], nombre: str = "") -> str:
    """Forma de una función: profundidad máxima de bucles y operaciones que suelen ser el cuello de botella."""
    if not codigo:
        return "desconocida"
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return "desconocida"
    rasgos = set()

    def profundidad(nodo: ast.AST, actual: int = 0) -> int:
        tope = actual
        for hijo in ast.iter_child_nodes(nodo):
            siguiente = actual + isinstance(hijo, (ast.For, ast.While, ast.comprehension))
            tope = max(tope, profundidad(hijo, siguiente))
        return tope

    for n in ast.walk(arbol):
        if isinstance(n, ast.Compare) and any(isinstance(o, (ast.In, ast.NotIn)) for o in n.ops):
            rasgos.add("in")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
            if n.func.attr in ("count", "index", "find", "insert", "pop", "remove"):
                rasgos.add("busca")
            elif n.func.attr in ("sort",):
                rasgos.add("ordena")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("sorted", "sum", "max", "min"):
            rasgos.add("pliega")
        elif isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice):
            rasgos.add("trozo")
        elif isinstance(n, ast.AugAssign) and isinstance(n.op, ast.Add):
            rasgos.add("acumula")
        elif isinstance(n, ast.Dict) or (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "dict"):
            rasgos.add("dict")
    bucles = min(3, profundidad(arbol))
    return f"b{bucles}|" + ",".join(sorted(rasgos)[:3]) if rasgos else f"b{bucles}|-"


@dataclass
class EstadoZona:
    zona: str
    intentos: int
    tasa_reciente: float
    tasa_anterior: float

    @property
    def progreso(self) -> float:
        """Cuánto cambia la tasa de éxito (en valor absoluto: también olvidar o atascarse es algo que entender)."""
        return abs(self.tasa_reciente - self.tasa_anterior)

    @property
    def aburrida(self) -> bool:
        return self.intentos >= 2 * VENTANA and self.progreso < 0.05


def estado_zonas(historial: Sequence[Mapping[str, Any]], zona_de: Callable[[str], str]) -> Dict[str, EstadoZona]:
    secuencias: Dict[str, List[bool]] = defaultdict(list)
    for r in historial:
        secuencias[zona_de(str(r.get("funcion")))].append(r.get("resultado") in ADOPTADOS)
    salida = {}
    for z, s in secuencias.items():
        reciente, anterior = s[-VENTANA:], s[-2 * VENTANA:-VENTANA]
        tr = sum(reciente) / len(reciente) if reciente else 0.0
        ta = sum(anterior) / len(anterior) if anterior else tr if len(s) < 2 else 0.0
        salida[z] = EstadoZona(z, len(s), tr, ta)
    return salida


def peso(estado: Optional[EstadoZona]) -> float:
    """Peso de una zona para la curiosidad. Zona nueva: el máximo (curiosidad por lo desconocido)."""
    if estado is None or estado.intentos < VENTANA:
        return 1.0
    return EXPLORACION + estado.progreso


def ordenar_por_curiosidad(candidatos: Sequence[Tuple[Any, str]], estados: Mapping[str, EstadoZona],
                           semilla: int = 0) -> List[Any]:
    """`candidatos`: [(elemento, zona)] ya en el orden preferido dentro de cada zona. Devuelve los elementos
    intercalando zonas por sorteo proporcional a su peso: las zonas que progresan salen antes y más a menudo, sin que
    ninguna quede fuera."""
    colas: Dict[str, List[Any]] = defaultdict(list)
    for elemento, z in candidatos:
        colas[z].append(elemento)
    rng = random.Random(semilla)
    salida: List[Any] = []
    while colas:
        zonas = sorted(colas)
        elegida = rng.choices(zonas, weights=[peso(estados.get(z)) for z in zonas])[0]
        salida.append(colas[elegida].pop(0))
        if not colas[elegida]:
            del colas[elegida]
    return salida


def validar_retro(historial: Sequence[Mapping[str, Any]], zona_de: Callable[[str], str],
                  paso: int = 50) -> Dict[str, float]:
    """¿Predice el progreso de aprendizaje dónde llegan las adopciones? Recorre el historial en bloques de `paso`:
    con lo anterior calcula el peso de cada zona y mira la tasa de adopción de los intentos siguientes en las zonas
    de peso alto (mitad superior) frente a las de peso bajo. Si alto > bajo, la señal sirve para elegir."""
    altos = [0, 0]
    bajos = [0, 0]
    for corte in range(paso * 4, len(historial) - paso, paso):
        estados = estado_zonas(historial[:corte], zona_de)
        bloque = historial[corte:corte + paso]
        pesos = sorted(peso(estados.get(zona_de(str(r.get("funcion"))))) for r in bloque)
        mediana = pesos[len(pesos) // 2]
        for r in bloque:
            destino = altos if peso(estados.get(zona_de(str(r.get("funcion"))))) > mediana else bajos
            destino[0] += r.get("resultado") in ADOPTADOS
            destino[1] += 1
    return {"tasa_peso_alto": altos[0] / max(1, altos[1]), "n_alto": altos[1],
            "tasa_peso_bajo": bajos[0] / max(1, bajos[1]), "n_bajo": bajos[1]}
