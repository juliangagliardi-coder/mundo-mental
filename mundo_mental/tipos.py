"""Tipos de datos fundamentales, contratos inmutables e interfaces de Mundo Mental."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


def tiempo_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def nuevo_id(prefijo: str) -> str:
    """Identificador único (uuid4) con prefijo legible; no colisiona aunque se genere en el mismo instante."""
    return f"{prefijo}_{uuid.uuid4().hex}"


class Urgencia(Enum):
    BAJA = 1
    MEDIA = 2
    ALTA = 3
    CRITICA = 4


class NivelAlarma(Enum):
    INFO = "info"
    MEDIA = "media"
    ALTA = "alta"
    CRITICA = "critica"


@dataclass(frozen=True)
class Alarma:
    origen: str
    motivo: str
    zona: str
    nivel: NivelAlarma | str
    momento: str = field(default_factory=tiempo_iso)
    evidencias: Dict[str, Any] = field(default_factory=dict)
    alarma_id: str = field(default_factory=lambda: nuevo_id("al"))


@dataclass(frozen=True)
class Impulso:
    origen: str
    tipo: str
    temas: List[str]
    cuerpo: Dict[str, Any]
    importancia: float = 0.5
    urgencia: Urgencia = Urgencia.MEDIA
    momento: str = field(default_factory=tiempo_iso)
    correlacion_id: Optional[str] = None
    ruta: List[str] = field(default_factory=list)
    impulso_id: str = field(default_factory=lambda: nuevo_id("imp"), compare=False)

    def derivar(self, nuevo_origen: str, tipo: str, cuerpo: Dict[str, Any]) -> Impulso:
        return Impulso(
            origen=nuevo_origen,
            tipo=tipo,
            temas=list(self.temas),
            cuerpo=cuerpo,
            importancia=self.importancia,
            urgencia=self.urgencia,
            correlacion_id=self.correlacion_id or self.impulso_id,
            ruta=self.ruta + [self.origen],
        )


@dataclass(frozen=True)
class Pregunta:
    id: str
    texto: str
    prioridad: float
    contexto: Dict[str, Any]
    fecha_creacion: str = field(default_factory=tiempo_iso)


@dataclass(frozen=True)
class ResultadoExperimento:
    pregunta_id: str
    nombre: str
    estado: str
    salida: Any
    reproducible: bool
    entrada_copia: Dict[str, Any]
    error: Optional[str] = None


@dataclass(frozen=True)
class DictamenEvidencia:
    aprobado: bool
    motivo: str
    recuerdo_id: Optional[str] = None
    huella: Optional[str] = None


@dataclass
class CasoPrueba:
    entrada: Tuple[Any, ...]
    esperado: Any = None
    es_estres: bool = False
    descripcion: str = ""


@dataclass
class VeredictoCuriosidad:
    pasa: bool
    casos_evaluados: int
    contraejemplo: Optional[Tuple[Any, ...]] = None
    salida_candidato: Any = None
    salida_oraculo: Any = None
    error: Optional[str] = None
    falla_por_regresion: bool = False


@dataclass
class OrdenDeTrabajo:
    id_orden: str
    modulo_objetivo: str
    nombre_funcion: str
    codigo_fuente: str
    tiempo_promedio_ns: float
    entradas_capturadas: List[Any]
    motivo: str
    prioridad: float
    fecha: str = field(default_factory=tiempo_iso)
    # Del triage: qué pedir al modelo y qué problemas detectó el análisis estático (tipo, severidad, linea, ...).
    instruccion_refactor: str = ""
    anti_patrones: List[Dict[str, Any]] = field(default_factory=list)
