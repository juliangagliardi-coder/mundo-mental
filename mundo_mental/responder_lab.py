"""Voz de Tierra: responde los mensajes del buzon usando el razonador real.

Dos usos, sin modificar nada existente:
  1) Como respondedor de TierraViva:  TierraViva(..., buzon=Buzon(raiz), respondedor=Conversador(razonador, raiz))
  2) Como proceso aparte:  python -m mundo_mental.responder_lab --raiz .mente
     (no lo uses a la vez que un TierraViva con respondedor sobre la misma raiz: se pisarian las respuestas)

El razonador se configura con MUNDO_MENTAL_API_KEY, MUNDO_MENTAL_MODELO y MUNDO_MENTAL_API_URL.
"""

from __future__ import annotations

import argparse
import time
from collections import deque
from pathlib import Path
from typing import Any

from .buzon import Buzon
from .lab_tierra import Lecciones
from .razonador import crear_razonador

PERSONA = ("Eres Tierra, una IA que aprende en un laboratorio: estudia programacion, ajedrez, juegos, dibujo y mas. "
           "REGLA DE IDIOMA: escribe SOLO en espanol. No uses portugues, ingles ni otras lenguas, "
           "ni siquiera en una palabra suelta. Respuestas breves: maximo 8 frases. "
           "Si no sabes algo o no puedes comprobarlo, dilo; no inventes datos. "
           "Cuando te manden estudiar un tema, responde con este formato: "
           "1) Idea principal en dos frases. 2) Un ejemplo concreto con numeros. "
           "3) Un ejercicio corto para que el usuario lo resuelva. "
           "No digas que has aprendido algo para siempre: solo has leido y explicado el tema.")


class Conversador:
    def __init__(self, razonador: Any, raiz: str | Path = ".mente", memoria: int = 6):
        self.razonador = razonador
        self.lecciones = Lecciones(raiz)
        self.historial: deque[tuple[str, str]] = deque(maxlen=max(1, memoria))

    def __call__(self, texto: str) -> str:
        partes = [PERSONA, self.lecciones.bloque_prompt("chat", 5)]
        if self.historial:
            partes.append("Conversacion reciente:\n" + "\n".join(f"Usuario: {u}\nTierra: {t}" for u, t in self.historial))
        respuesta = str(self.razonador.responder(texto, "\n\n".join(p for p in partes if p))).strip()
        if not respuesta:
            motivo = getattr(self.razonador, "ultimo_error", "") or "sin modelo configurado"
            return f"No pude pensar una respuesta ({motivo})."
        self.historial.append((texto[:300], respuesta[:600]))
        return respuesta


def atender(buzon: Buzon, conversador: Conversador, limite: int = 3) -> int:
    hechos = 0
    for mensaje in buzon.pendientes()[:limite]:
        try:
            respuesta = conversador(mensaje["texto"])
        except Exception as error:
            respuesta = f"No pude responder: {type(error).__name__}"
        buzon.responder(mensaje["id"], respuesta)
        hechos += 1
    return hechos


def main() -> None:
    p = argparse.ArgumentParser(description="Responde el buzon de Tierra con el razonador")
    p.add_argument("--raiz", default=".mente")
    p.add_argument("--pausa", type=float, default=2.0)
    a = p.parse_args()
    razonador = crear_razonador()
    if type(razonador).__name__ == "RazonadorNulo":
        print("Aviso: faltan MUNDO_MENTAL_API_KEY o MUNDO_MENTAL_MODELO; respondere que no puedo pensar.")
    conversador, buzon, raiz = Conversador(razonador, a.raiz), Buzon(a.raiz), Path(a.raiz)
    print("Atendiendo el buzon. Crea el archivo PARAR o pulsa Ctrl+C para detener.")
    try:
        while not (raiz / "PARAR").exists():
            if not atender(buzon, conversador):
                time.sleep(max(0.2, a.pausa))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
