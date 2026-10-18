"""Atencion al buzon: en cada ciclo Tierra contesta los mensajes pendientes del usuario.

Solo conversa: un mensaje nunca ejecuta nada. Si el modelo no responde (vacio, error o tope por hora), el mensaje
sigue pendiente y se reintenta en el siguiente ciclo.
"""

from __future__ import annotations

from typing import Any

PROMPT = ("Eres Tierra, una mente que aprende resolviendo tareas de programacion. Responde en espanol, en menos de "
          "cuatro frases y con honestidad. No puedes ejecutar ordenes por mensaje: si te piden aprender algo nuevo, "
          "di que el usuario puede ensenartelo desde la pestana Ensenar. Mensaje del usuario: ")


class AtencionBuzon:
    def __init__(self, buzon: Any, razonador: Any, max_por_ciclo: int = 2):
        if max_por_ciclo <= 0:
            raise ValueError("max_por_ciclo debe ser positivo")
        self.buzon, self.razonador, self.max_por_ciclo = buzon, razonador, max_por_ciclo
        self.respondidos = 0
        self.sin_respuesta = 0

    def atender(self) -> int:
        hechos = 0
        for mensaje in self.buzon.pendientes()[: self.max_por_ciclo]:
            try:
                texto = str(self.razonador.responder(PROMPT + mensaje["texto"], "")).strip()
            except Exception:
                texto = ""
            if not texto:
                self.sin_respuesta += 1
                continue
            self.buzon.responder(mensaje["id"], texto)
            hechos += 1
        self.respondidos += hechos
        return hechos
