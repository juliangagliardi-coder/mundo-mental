"""Prompt general para reformar una función: se construye solo a partir de datos, sin casos escritos a mano.

Ingredientes: el código de la función, la instrucción del triage, los anti-patrones del análisis estático,
ejemplos de optimizaciones adoptadas antes (BibliotecaV3) y la retroalimentación del intento anterior.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any, List, Mapping, Optional, Sequence, Tuple

SISTEMA = (
    "Eres Corazón, el optimizador de código de Mundo Mental. Reescribes UNA función de Python para que sea más "
    "eficiente o más simple SIN cambiar su comportamiento: mismo nombre, mismos parámetros, el mismo resultado "
    "para cualquier entrada (mismo tipo, mismo orden de los elementos, mismos duplicados), las mismas excepciones "
    "y los mismos efectos sobre los argumentos. "
    "Puedes usar las funciones, imports y constantes que ya existen en su módulo; si necesitas algo de la "
    "biblioteca estándar, impórtalo dentro de la función. No añadas decoradores. "
    "Responde ÚNICAMENTE con un bloque ```python``` que contenga la función completa, sin explicaciones."
)

INSTRUCCION_POR_DEFECTO = "Hazla más rápida o más simple sin cambiar su comportamiento."
MAX_EJEMPLO = 1500
MAX_INTENTOS_PREVIOS = 3  # los más recientes; acota el tamaño del prompt
MAX_MOTIVO = 900
# Presupuesto del mensaje de usuario en caracteres. El 3B tiene 4096 tokens de contexto y la respuesta reserva 1024;
# con código y español salen unos 3 caracteres por token, así que ~8500 caracteres dejan margen. Si se pasa, se
# recortan primero las secciones de menos valor (ejemplos de otras funciones, rechazos de otras sesiones...).
MAX_PROMPT = 8500


@dataclass
class ContextoReforma:
    nombre_funcion: str  # puede ser calificado (`Clase.metodo`)
    codigo_funcion: str
    instruccion: str = ""
    anti_patrones: Sequence[Mapping[str, Any]] = field(default_factory=list)
    ejemplos: Sequence[str] = field(default_factory=list)
    retroalimentacion: Optional[str] = None
    # (código propuesto o "", motivo del rechazo) de cada intento anterior, del más antiguo al más reciente.
    # Con solo el último motivo, un modelo pequeño repetía el mismo error tres veces seguidas.
    intentos_previos: Sequence[Tuple[str, str]] = field(default_factory=list)
    # (argumentos, resultado) de llamadas reales al original: el contrato con sus casos límite, a la vista.
    ejemplos_io: Sequence[Tuple[str, str]] = field(default_factory=list)
    # Advertencia final, justo antes de la orden de respuesta (p. ej. «acabas de repetir un código ya rechazado»).
    aviso: Optional[str] = None
    # (código, motivo) rechazados en sesiones anteriores sobre esta misma versión de la función (memoria de la mente).
    rechazos_recordados: Sequence[Tuple[str, str]] = field(default_factory=list)
    # Dónde es lento HOY el original, medido por el estrés dirigido (frase ya redactada, ver `estres.explicar`).
    lento_con: str = ""

    @property
    def nombre_simple(self) -> str:
        return self.nombre_funcion.split(".")[-1]


def _linea_anti_patron(p: Mapping[str, Any]) -> str:
    partes = [f"[{p.get('severidad', '?')}] {p.get('tipo', 'PROBLEMA')}"]
    if p.get("linea"):
        partes.append(f"(línea {p['linea']} de la función)")
    texto = " ".join(partes) + f": {p.get('descripcion', '')}".rstrip(": ")
    if p.get("sugerencia"):
        texto += f" Sugerencia: {p['sugerencia']}"
    return f"- {texto}"


def _recortar(codigo: str) -> str:
    return codigo if len(codigo) <= MAX_EJEMPLO else codigo[:MAX_EJEMPLO] + "\n# ..."


def _motivo(motivo: str) -> str:
    """Motivo de un rechazo, acotado: un contraejemplo enorme llegó a desbordar el contexto de 4096 tokens del 3B."""
    motivo = motivo.strip()
    return motivo if len(motivo) <= MAX_MOTIVO else motivo[: MAX_MOTIVO - 3] + "..."


def _seccion_intentos(previos: Sequence[Tuple[str, str]], cuantos: int = MAX_INTENTOS_PREVIOS) -> str:
    recientes = list(previos)[-cuantos:]
    omitidos = len(previos) - len(recientes)
    bloques = []
    for i, (codigo, motivo) in enumerate(recientes, start=omitidos + 1):
        bloque = f"Intento {i}: {_motivo(motivo)}"
        if codigo.strip():
            bloque += f"\n```python\n{_recortar(codigo.strip())}\n```"
        bloques.append(bloque)
    cabecera = "Tus intentos anteriores fueron rechazados; no repitas ninguno de estos errores"
    if omitidos:
        cabecera += f" (se omiten los {omitidos} más antiguos)"
    return cabecera + ":\n\n" + "\n\n".join(bloques)


def construir_prompt(ctx: ContextoReforma, presupuesto: int = MAX_PROMPT) -> Tuple[str, str]:
    """Devuelve (mensaje de sistema, mensaje de usuario), con el mensaje de usuario dentro de `presupuesto` caracteres
    si se puede: se van quitando ejemplos, rechazos recordados, intentos antiguos y llamadas de ejemplo, en ese orden.
    La función, el objetivo, el último intento y el aviso no se quitan nunca."""
    usuario = _construir(ctx, MAX_INTENTOS_PREVIOS)
    intentos = MAX_INTENTOS_PREVIOS
    while len(usuario) > presupuesto:
        if ctx.ejemplos:
            ctx = replace(ctx, ejemplos=list(ctx.ejemplos)[:-1])
        elif ctx.rechazos_recordados:
            ctx = replace(ctx, rechazos_recordados=list(ctx.rechazos_recordados)[-MAX_INTENTOS_PREVIOS:][1:])
        elif intentos > 1 and len(ctx.intentos_previos) > 1:
            intentos = min(intentos, len(ctx.intentos_previos)) - 1
        elif len(ctx.ejemplos_io) > 2:
            ctx = replace(ctx, ejemplos_io=list(ctx.ejemplos_io)[:2])
        else:
            break
        usuario = _construir(ctx, intentos)
    return SISTEMA, usuario


def _construir(ctx: ContextoReforma, intentos: int) -> str:
    secciones: List[str] = [
        f"Función a optimizar: `{ctx.nombre_funcion}`",
        f"```python\n{ctx.codigo_funcion.strip()}\n```",
    ]
    if ctx.anti_patrones:
        secciones.append("Problemas detectados por el análisis estático:\n" + "\n".join(_linea_anti_patron(p) for p in ctx.anti_patrones))
    secciones.append(f"Objetivo: {ctx.instruccion.strip() or INSTRUCCION_POR_DEFECTO}")
    if ctx.lento_con:
        secciones.append(ctx.lento_con.strip())
    if ctx.ejemplos_io:
        llamadas = "\n".join(f"{ctx.nombre_simple}({args}) == {salida}" for args, salida in ctx.ejemplos_io)
        secciones.append(
            "Así se comporta HOY la función (llamadas reales); tu versión debe dar exactamente lo mismo, "
            f"casos límite incluidos:\n```python\n{llamadas}\n```"
        )
    if ctx.ejemplos:
        recortados = [_recortar(e) for e in ctx.ejemplos]
        secciones.append(
            "Optimizaciones que funcionaron antes en código parecido (como referencia, no para copiar):\n"
            + "\n\n".join(f"```python\n{e}\n```" for e in recortados)
        )
    if ctx.rechazos_recordados:
        bloques = [f"- {_motivo(motivo)}\n```python\n{_recortar(codigo.strip())}\n```"
                   for codigo, motivo in list(ctx.rechazos_recordados)[-MAX_INTENTOS_PREVIOS:]]
        secciones.append("En sesiones anteriores ya se probaron y RECHAZARON estas versiones; no las repitas, "
                         "busca otra estrategia:\n" + "\n".join(bloques))
    if ctx.intentos_previos:
        secciones.append(_seccion_intentos(ctx.intentos_previos, intentos))
    elif ctx.retroalimentacion:
        secciones.append(f"Tu intento anterior fue rechazado. {ctx.retroalimentacion.strip()}\nCorrígelo.")
    if ctx.aviso:
        secciones.append(ctx.aviso.strip())
    secciones.append(f"Devuelve la función completa `{ctx.nombre_simple}` en un único bloque ```python```.")
    return "\n\n".join(secciones)
