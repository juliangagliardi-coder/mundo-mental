"""Voz de Tierra: convierte el razonador en el `respondedor` que espera TierraViva.

Uso (con el PR del buzon):
    TierraViva(..., buzon=Buzon(raiz), respondedor=crear_respondedor(crear_razonador()))
"""

from __future__ import annotations

from typing import Any, Callable

INSTRUCCION = ("Responde en espanol, en pocas frases y con claridad, al siguiente mensaje de tu usuario:\n")
SIN_VOZ = "Recibi tu mensaje, pero ahora no pude pensar una respuesta ({motivo})."


def crear_respondedor(razonador: Any) -> Callable[[str], str]:
    def responder(mensaje: str) -> str:
        texto = str(razonador.responder(INSTRUCCION + mensaje) or "").strip()
        if texto:
            return texto
        motivo = getattr(razonador, "ultimo_error", "") or "no hay un modelo configurado"
        return SIN_VOZ.format(motivo=motivo)

    return responder
