"""Escalada con ediciones pequeñas: el 3B propone cambios de pocas líneas sobre una versión ya verificada.

VISION.md, punto 5 (y el «pasito a pasito» del 12): pedir funciones enteras cuesta ~400 tokens por intento y el 3B
reinterpreta la lógica al reescribir. Aquí ve la versión actual con las líneas numeradas y responde, bajo gramática,
con ediciones en un minilenguaje:

    REPLACE <n>: <código>        sustituye la línea n (se conserva su sangría si no se da)
    INSERT AFTER <n>: <código>   inserta una línea después de la n (con la sangría de la n)
    DELETE <n>                   borra la línea n

El código aplica las ediciones, comprueba que compila y el que decide es el verificador: si la versión editada es
equivalente y más rápida que la mejor hasta ahora, se queda; si no, se descarta y la mejor sigue intacta. Nunca se
pierde lo ganado. Las respuestas son cortas y el prompt empieza igual en cada paso (caché de prompts): pasos baratos.
"""
from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

SISTEMA_EDITOR = (
    "You are an expert Python performance engineer. You receive a CORRECT function with numbered lines. Propose at "
    "most 3 small edits that make it faster while returning exactly the same results (use built-ins and C-level "
    "methods, avoid repeated work, cache lookups). Reply ONLY with lines in this exact format:\n"
    "REPLACE <n>: <python code>\nINSERT AFTER <n>: <python code>\nDELETE <n>"
)

GRAMATICA_EDICIONES = r'''
root    ::= edicion edicion? edicion?
edicion ::= ( "REPLACE " num ": " codigo | "INSERT AFTER " num ": " codigo | "DELETE " num ) "\n"
num     ::= [0-9] [0-9]?
codigo  ::= [^\n]+
'''

_PATRON = re.compile(r"^\s*(REPLACE|INSERT AFTER|DELETE)\s+(\d+)\s*(?::\s?(.*))?$")


@dataclass
class Edicion:
    tipo: str          # REPLACE | INSERT AFTER | DELETE
    linea: int         # 1-indexada, sobre la versión numerada que vio el modelo
    codigo: str = ""


def numerar(codigo: str) -> str:
    return "\n".join(f"{i:>2}| {linea}" for i, linea in enumerate(codigo.splitlines(), 1))


def parsear_ediciones(texto: Optional[str]) -> List[Edicion]:
    ediciones = []
    for linea in (texto or "").splitlines():
        m = _PATRON.match(linea)
        if not m:
            continue
        tipo, n, codigo = m.group(1), int(m.group(2)), (m.group(3) or "")
        if tipo != "DELETE" and not codigo.strip():
            continue
        ediciones.append(Edicion(tipo, n, codigo.rstrip()))
    return ediciones[:3]


def sin_docstring(codigo: str) -> str:
    """La función sin su docstring (si no se puede analizar, tal cual)."""
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return codigo
    for n in ast.walk(arbol):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) \
                and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(arbol) + "\n"


def _sangria(linea: str) -> str:
    return linea[:len(linea) - len(linea.lstrip())]


def aplicar(codigo: str, ediciones: List[Edicion]) -> Optional[str]:
    """Aplica las ediciones (todas referidas a la numeración original) y devuelve el código si compila; si no, None.

    Una línea de código sin sangría propia hereda la de la línea a la que se refiere (el 3B suele omitirla); una
    sangría explícita mayor (abrir un bloque) se respeta.
    """
    lineas = codigo.splitlines()
    # La línea 1 es la firma (`def ...`): el 3B la reescribía y rompía la función; no se toca.
    if not ediciones or any(not 2 <= e.linea <= len(lineas) for e in ediciones):
        return None
    if len({e.linea for e in ediciones}) != len(ediciones):
        return None  # dos ediciones sobre la misma línea: ambiguo
    # De abajo arriba para que los números de la versión original sigan valiendo.
    for e in sorted(ediciones, key=lambda x: x.linea, reverse=True):
        i = e.linea - 1
        base = _sangria(lineas[i])
        nueva = e.codigo if e.codigo[:1] in (" ", "\t") and len(_sangria(e.codigo)) >= len(base) else base + e.codigo.lstrip()
        if e.tipo == "REPLACE":
            lineas[i] = nueva
        elif e.tipo == "INSERT AFTER":
            lineas.insert(i + 1, nueva)
        else:
            del lineas[i]
    resultado = "\n".join(lineas) + "\n"
    try:
        arbol = ast.parse(resultado)
    except SyntaxError:
        return None
    if not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in arbol.body):
        return None
    return resultado


@dataclass
class ResultadoEscalada:
    codigo: str
    mejora: Optional[float]
    pasos: List[Dict[str, Any]] = field(default_factory=list)

    @property
    def mejorado(self) -> bool:
        return any(p.get("aceptada") for p in self.pasos)


def escalar(codigo_inicial: str, mejora_inicial: Optional[float], pedir: Callable[[str, str], str],
            evaluar: Callable[[str], Tuple[bool, Optional[float], str]], pasos: int = 6,
            margen: float = 0.03) -> ResultadoEscalada:
    """Bucle de escalada. `pedir(sistema, usuario)` llama al modelo (bajo la gramática de ediciones);
    `evaluar(codigo)` devuelve (equivalente, mejora frente al ORIGINAL, detalle).

    Una edición se acepta si es equivalente y mejora a la mejor versión en al menos `margen` (el ruido de medición
    no debe hacer subir peldaños falsos).
    """
    # Sin docstring: el 3B gastaba sus ediciones en reescribirlo (y en desplazar la numeración).
    mejor, mejor_mejora = sin_docstring(codigo_inicial), mejora_inicial
    res = ResultadoEscalada(mejor, mejor_mejora)
    rechazos: List[str] = []
    for paso in range(1, pasos + 1):
        usuario = f"Current CORRECT version ({_pct(mejor_mejora)} vs the original):\n{numerar(mejor)}\n"
        if rechazos:
            usuario += "Edits already rejected (do not repeat): " + " | ".join(rechazos[-3:]) + "\n"
        usuario += "Edits:"
        texto = pedir(SISTEMA_EDITOR, usuario)
        ediciones = parsear_ediciones(texto)
        registro: Dict[str, Any] = {"paso": paso, "ediciones": [f"{e.tipo} {e.linea}: {e.codigo}" for e in ediciones]}
        nuevo = aplicar(mejor, ediciones)
        if nuevo is None:
            registro["motivo"] = "no aplicable o no compila"
            rechazos.append((texto or "").strip().replace("\n", " ; ")[:120])
            res.pasos.append(registro)
            continue
        equivalente, mejora, detalle = evaluar(nuevo)
        registro.update(equivalente=equivalente, mejora=mejora)
        base = mejor_mejora if mejor_mejora is not None else 0.0
        if equivalente and mejora is not None and mejora >= base + margen:
            mejor, mejor_mejora = nuevo, mejora
            registro["aceptada"] = True
        else:
            registro["motivo"] = detalle if not equivalente else f"no mejora ({_pct(mejora)})"
            rechazos.append(" ; ".join(registro["ediciones"])[:120] + f" → {registro['motivo'][:80]}")
        res.pasos.append(registro)
    res.codigo, res.mejora = mejor, mejor_mejora
    return res


def _pct(x: Optional[float]) -> str:
    return "unmeasured" if x is None else f"{x:+.0%}"


def con_docstring(codigo: str, de: str) -> str:
    """Repone en `codigo` el docstring de la función `de` (la escalada trabaja sin él)."""
    try:
        destino, origen = ast.parse(codigo), ast.parse(de)
    except SyntaxError:
        return codigo
    fd = next((n for n in destino.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))), None)
    fo = next((n for n in origen.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))), None)
    doc = ast.get_docstring(fo, clean=False) if fo is not None else None
    if fd is None or doc is None or ast.get_docstring(fd, clean=False) is not None:
        return codigo
    fd.body.insert(0, ast.Expr(ast.Constant(doc)))
    return ast.unparse(destino) + "\n"
