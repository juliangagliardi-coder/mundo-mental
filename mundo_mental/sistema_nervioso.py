"""Sistema Nervioso 0.3: transporte de impulsos desacoplado, colas por prioridad y cuarentena."""
from __future__ import annotations

import heapq
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from mundo_mental.tipos import Impulso, Urgencia


@dataclass(order=True)
class _ElementoBandeja:
    prioridad_orden: int
    antiguedad: float
    impulso: Impulso = field(compare=False)


class Bandeja:
    """Bandeja con capacidad finita que prioriza urgencia > importancia > antigüedad."""

    def __init__(self, capacidad: int = 50):
        self.capacidad = capacidad
        self._cola: List[_ElementoBandeja] = []
        self._contador = 0
        self.desplazados = 0

    def depositar(self, impulso: Impulso) -> bool:
        peso_urgencia = {
            Urgencia.CRITICA: 10,
            Urgencia.ALTA: 20,
            Urgencia.MEDIA: 30,
            Urgencia.BAJA: 40,
        }.get(impulso.urgencia if isinstance(impulso.urgencia, Urgencia) else Urgencia.MEDIA, 30)
        
        peso_total = peso_urgencia - int(impulso.importancia * 5)
        self._contador += 1
        elemento = _ElementoBandeja(peso_total, self._contador, impulso)

        if len(self._cola) >= self.capacidad:
            # En un heap el último elemento del arreglo NO es el peor: hay que buscar el máximo real.
            peor = max(self._cola)
            if elemento < peor:
                self._cola.remove(peor)
                heapq.heapify(self._cola)
                heapq.heappush(self._cola, elemento)
                self.desplazados += 1
                return True
            self.desplazados += 1
            return False

        heapq.heappush(self._cola, elemento)
        return True

    def extraer(self) -> Optional[Impulso]:
        if not self._cola:
            return None
        return heapq.heappop(self._cola).impulso

    def __len__(self) -> int:
        return len(self._cola)


class SistemaNervioso:
    """Distribuye impulsos hacia suscriptores sin acoplar emisor con receptor."""

    def __init__(self, max_reintentos: int = 3):
        self.max_reintentos = max_reintentos
        self._suscripciones: Dict[str, List[Callable[[Impulso], None]]] = defaultdict(list)
        self.cuarentena: List[Dict[str, Any]] = []
        self.historial_trazas: List[Impulso] = []

    def suscribir(self, tema: str, receptor: Callable[[Impulso], None]) -> None:
        self._suscripciones[tema].append(receptor)

    def publicar(self, impulso: Impulso) -> int:
        self.historial_trazas.append(impulso)
        if len(self.historial_trazas) > 500:
            self.historial_trazas.pop(0)
        entregas = 0
        destinatarios = set()
        for tema in impulso.temas:
            destinatarios.update(self._suscripciones.get(tema, ()))
        for receptor in destinatarios:
            intentos = 0
            exito = False
            while intentos < self.max_reintentos and (not exito):
                try:
                    receptor(impulso)
                    entregas += 1
                    exito = True
                except Exception as err:
                    intentos += 1
                    if intentos >= self.max_reintentos:
                        self.cuarentena.append({'impulso': impulso, 'error': str(err), 'receptor': getattr(receptor, '__name__', str(receptor))})
        return entregas
