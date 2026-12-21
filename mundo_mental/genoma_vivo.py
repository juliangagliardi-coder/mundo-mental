"""Genoma Vivo: vista de la memoria generacional (decaimiento del 10%, anclaje por relevancia) sobre BibliotecaV3.

Ya no guarda estado propio: los recuerdos viven en la biblioteca única de la mente y el envejecimiento por
generaciones lo aplica `BibliotecaV3`. Si existe un `genoma/genoma.json` del formato antiguo se importa una vez
y se renombra a `genoma.json.migrado`.
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, Optional

from mundo_mental.biblioteca_v3 import BibliotecaV3, ClaseMemoria, Recuerdo
from mundo_mental.cirujano_ast import CirujanoAST
from mundo_mental.tipos import NivelAlarma

logger = logging.getLogger(__name__)

FUENTE = "genoma"  # marca en la metadata de los recuerdos que pertenecen a esta vista


@dataclass
class RecuerdoGenoma:
    id: str
    categoria: str
    generacion: int
    relevancia: float
    usos: int
    huella: str
    contenido: Optional[str]
    protegido_para_siempre: bool = False


def _vista(r: Recuerdo) -> RecuerdoGenoma:
    return RecuerdoGenoma(
        id=r.identificador,
        categoria=r.categoria,
        generacion=r.generacion_creacion,
        relevancia=r.relevancia,
        usos=r.usos,
        huella=r.huella,
        contenido=r.contenido,
        protegido_para_siempre=r.inmortal,
    )


class GenomaVivo:
    CATEGORIAS_INMORTALES = {"origen", "hito", "biblioteca", "decision", "incidente_grave", "identidad"}

    def __init__(
        self,
        raiz: str | Path,
        ciclos_por_generacion: int = 20,
        callback_alarma: Optional[Callable[[str, NivelAlarma], None]] = None,
        biblioteca: Optional[BibliotecaV3] = None,
    ):
        self.raiz = Path(raiz) / "genoma"
        self.ciclos_por_generacion = ciclos_por_generacion
        self.callback_alarma = callback_alarma
        self.biblioteca = biblioteca or BibliotecaV3.en_raiz(raiz)
        self.archivo_estado = self.raiz / "genoma.json"  # formato antiguo; solo se lee para migrar
        self.archivo_corrupto: Optional[Path] = None
        self._migrar_json_antiguo()

    @property
    def generacion_actual(self) -> int:
        return self.biblioteca.generacion

    @property
    def ciclos_en_generacion(self) -> int:
        return self.biblioteca.ciclos_en_generacion

    @property
    def recuerdos(self) -> Dict[str, RecuerdoGenoma]:
        return {
            r.identificador: _vista(r)
            for r in self.biblioteca.listar(clase=ClaseMemoria.SEMANTICA, fuente=FUENTE)
        }

    def obtener(self, id_recuerdo: str) -> Optional[RecuerdoGenoma]:
        """Un recuerdo del genoma por id, sin cargar los demás."""
        r = self.biblioteca.obtener(id_recuerdo)
        return _vista(r) if r is not None and r.metadata.get("fuente") == FUENTE else None

    def _id_disponible(self, id_recuerdo: str) -> bool:
        """El id está libre o ya es del genoma (la biblioteca es compartida con evidencia y optimizaciones)."""
        existente = self.biblioteca.obtener(id_recuerdo)
        return existente is None or existente.metadata.get("fuente") == FUENTE

    def guardar_recuerdo(self, id_recuerdo: str, categoria: str, contenido: str) -> RecuerdoGenoma:
        if not self._id_disponible(id_recuerdo):
            raise ValueError(f"El id '{id_recuerdo}' ya pertenece a otro recuerdo de la biblioteca (no es del genoma)")
        inmortal = categoria in self.CATEGORIAS_INMORTALES
        self.biblioteca.registrar(
            contenido,
            clase=ClaseMemoria.SEMANTICA,
            categoria=categoria,
            relevancia=3.0 if inmortal else 1.0,
            metadata={"fuente": FUENTE},
            identificador=id_recuerdo,
            inmortal=inmortal,
            reemplazar=True,
        )
        recuerdo = self.obtener(id_recuerdo)
        if recuerdo is None:
            raise RuntimeError(f"No se pudo guardar el recuerdo '{id_recuerdo}'")
        return recuerdo

    def reforzar(self, id_recuerdo: str, delta: float = 1.0) -> None:
        try:
            self.biblioteca.reforzar(id_recuerdo, delta)
        except KeyError:
            return

    def contar_ciclo(self) -> None:
        self.biblioteca.contar_ciclo(self.ciclos_por_generacion)

    def cerrar_generacion(self) -> None:
        self.biblioteca.cerrar_generacion()

    def _migrar_json_antiguo(self) -> None:
        """Importa `genoma.json` (formato anterior) a la biblioteca. Si está corrupto lo aparta y avisa."""
        if not self.archivo_estado.is_file():
            return
        try:
            datos = json.loads(self.archivo_estado.read_text(encoding="utf-8"))
            generacion = int(datos.get("generacion", 1))
            ciclos = int(datos.get("ciclos_en_generacion", 0))
            antiguos = [RecuerdoGenoma(**v) for v in datos.get("recuerdos", {}).values()]
        except Exception as err:
            destino = CirujanoAST.apartar_archivo_corrupto(self.archivo_estado)
            self.archivo_corrupto = destino
            mensaje = f"Genoma corrupto al cargar ({type(err).__name__}); apartado en {destino}. Se arranca vacío."
            logger.error(mensaje)
            if self.callback_alarma:
                self.callback_alarma(mensaje, NivelAlarma.CRITICA)
            return

        for r in antiguos:
            if not self._id_disponible(r.id):
                logger.error("Recuerdo del genoma antiguo no importado: el id %s ya es de otro recuerdo", r.id)
                continue
            try:
                self.biblioteca.registrar(
                    r.contenido,
                    clase=ClaseMemoria.SEMANTICA,
                    categoria=r.categoria,
                    relevancia=r.relevancia,
                    metadata={"fuente": FUENTE},
                    identificador=r.id,
                    inmortal=r.protegido_para_siempre,
                    reemplazar=True,
                    generacion=r.generacion,
                    usos=r.usos,
                    huella=r.huella,
                )
            except ValueError as err:
                logger.error("Recuerdo del genoma antiguo no importable (%s): %s", r.id, err)
        if generacion > self.biblioteca.generacion:
            self.biblioteca.fijar_generacion(generacion, ciclos)
        CirujanoAST.apartar_archivo_corrupto(self.archivo_estado, "migrado")
