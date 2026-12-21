"""Observación 2.0: Guardián con verificación de suites de prueba, congelamiento de zonas y centinela."""
from __future__ import annotations

import importlib.util
import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
from mundo_mental.cirujano_ast import CirujanoAST
from mundo_mental.tipos import Alarma, NivelAlarma, tiempo_iso

logger = logging.getLogger(__name__)


class BuzonAlarmas:
    def __init__(self, ruta_registro: Optional[Path] = None):
        self.ruta_registro = ruta_registro
        self._alarmas: List[Alarma] = []
        self._oyentes: List[Callable[[Alarma], None]] = []

    def enviar(self, alarma: Alarma) -> None:
        self._alarmas.append(alarma)
        if self.ruta_registro:
            self.ruta_registro.parent.mkdir(parents=True, exist_ok=True)
            with self.ruta_registro.open("a", encoding="utf-8") as f:
                f.write(json.dumps({
                    "alarma_id": alarma.alarma_id,
                    "origen": alarma.origen,
                    "motivo": alarma.motivo,
                    "zona": alarma.zona,
                    "nivel": str(alarma.nivel),
                    "momento": alarma.momento,
                    "evidencias": alarma.evidencias
                }, ensure_ascii=False) + "\n")
        for o in self._oyentes:
            o(alarma)

    def pendientes(self) -> List[Alarma]:
        return list(self._alarmas)

    def limpiar(self) -> None:
        self._alarmas.clear()


class Centinela:
    """Supervisión reactiva y continua. Al detectar anomalías, despierta al Guardián."""

    def __init__(self, buzon: BuzonAlarmas):
        self.buzon = buzon

    def vigilar_limite(self, zona: str, actual: float, maximo: float, metrica: str) -> bool:
        if actual > maximo:
            self.buzon.enviar(Alarma(
                origen="centinela",
                motivo=f"Limite superado en {metrica}: {actual} > {maximo}",
                zona=zona,
                nivel=NivelAlarma.ALTA
            ))
            return False
        return True


class Guardian:
    """Aisla zonas bajo alarma y ejecuta suites de regresión sobre el software en disco.

    Las zonas congeladas y los incidentes se persisten y se restauran al reiniciar: una zona congelada
    sigue bloqueada hasta que se cierra su incidente con `cerrar_y_reanudar`. `incidentes_abiertos()`
    lista los `alarma_id` pendientes.
    """

    def __init__(self, raiz: str | Path):
        self.raiz = Path(raiz)
        self.buzon = BuzonAlarmas(self.raiz / "observacion" / "alarmas.jsonl")
        self.incidentes: List[Dict[str, Any]] = []
        self.zonas_congeladas: set[str] = set()
        self.archivo_estado = self.raiz / "observacion" / "estado_guardian.json"
        self._cargar_estado()

    def incidentes_abiertos(self) -> List[Dict[str, Any]]:
        """Incidentes que aún mantienen una zona congelada o aislada."""
        return [i for i in self.incidentes if i["estado"] in ("congelada", "aislamiento_mantenido")]

    def _persistir_estado(self) -> None:
        datos = {"zonas_congeladas": sorted(self.zonas_congeladas), "incidentes": self.incidentes}
        CirujanoAST.escribir_archivo_atomico(self.archivo_estado, json.dumps(datos, ensure_ascii=False, indent=2))

    def _cargar_estado(self) -> None:
        """Restaura zonas congeladas e incidentes; un archivo ilegible se aparta como `.corrupto`."""
        if not self.archivo_estado.is_file():
            return
        try:
            datos = json.loads(self.archivo_estado.read_text(encoding="utf-8"))
            zonas = set(datos["zonas_congeladas"])
            incidentes = list(datos["incidentes"])
        except Exception as err:
            destino = CirujanoAST.apartar_archivo_corrupto(self.archivo_estado)
            logger.error("Estado del Guardián corrupto (%s); apartado en %s", type(err).__name__, destino)
            self.buzon.enviar(Alarma(
                "guardian", f"Estado del Guardian corrupto, apartado en {destino.name}", "observacion", NivelAlarma.MEDIA
            ))
            return
        self.zonas_congeladas = zonas
        self.incidentes = incidentes

    def despertar(self) -> List[Dict[str, Any]]:
        alarmas = self.buzon.pendientes()
        nuevos_incidentes = []
        for al in alarmas:
            nivel = al.nivel.value if isinstance(al.nivel, NivelAlarma) else str(al.nivel)
            if nivel in ("alta", "critica"):
                self.zonas_congeladas.add(al.zona)
                estado = "congelada"
            else:
                estado = "observacion"

            incidente = {
                "alarma_id": al.alarma_id,
                "zona": al.zona,
                "motivo": al.motivo,
                "estado": estado,
                "momento": tiempo_iso(),
                "diagnostico": None,
                "senales_reanudacion": {}
            }
            self.incidentes.append(incidente)
            nuevos_incidentes.append(incidente)
        self.buzon.limpiar()
        if nuevos_incidentes:
            self._persistir_estado()
        return nuevos_incidentes

    @staticmethod
    def _elegir_ejecutor(directorio_tests: Path, raiz_proyecto: Optional[Path]) -> str:
        """`pytest` si el proyecto lo configura (pytest.ini, conftest.py o [tool.pytest]) y está instalado."""
        if importlib.util.find_spec("pytest") is None:
            return "unittest"
        base = Path(raiz_proyecto) if raiz_proyecto is not None else directorio_tests.parent
        if any((base / nombre).is_file() for nombre in ("pytest.ini", "conftest.py")) or (directorio_tests / "conftest.py").is_file():
            return "pytest"
        pyproject = base / "pyproject.toml"
        try:
            return "pytest" if pyproject.is_file() and "[tool.pytest" in pyproject.read_text(encoding="utf-8") else "unittest"
        except OSError:
            return "unittest"

    def ejecutar_suite_de_pruebas(
        self,
        directorio_tests: Path,
        raiz_proyecto: Optional[Path] = None,
        tiempo_limite_s: float = 60,
        ejecutor: str = "auto",
    ) -> Tuple[bool, str]:
        """Ejecuta los tests en un subproceso aislado para verificar que el repositorio no tiene regresiones.

        `ejecutor`: `unittest`, `pytest` o `auto` (pytest si el proyecto lo configura y está instalado). Con
        `raiz_proyecto`, los tests corren desde esa carpeta y la raíz se hace importable.
        """
        directorio_tests = Path(directorio_tests).resolve()
        if not directorio_tests.is_dir():
            return False, f"El directorio de pruebas '{directorio_tests}' no existe."
        if ejecutor not in ("auto", "unittest", "pytest"):
            return False, f"Ejecutor de pruebas desconocido: {ejecutor!r}"
        if ejecutor == "auto":
            ejecutor = self._elegir_ejecutor(directorio_tests, raiz_proyecto)

        if ejecutor == "pytest":
            comando = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", str(directorio_tests)]
        else:
            comando = [sys.executable, "-m", "unittest", "discover", "-s", str(directorio_tests), "-v"]
        entorno = None
        if raiz_proyecto is not None:
            raiz = str(Path(raiz_proyecto).resolve())
            if ejecutor == "unittest" and (directorio_tests / "__init__.py").is_file():
                comando += ["-t", raiz]  # `-t` exige que la carpeta de tests sea un paquete
            # Sin paquete, la raíz del proyecto se hace importable por PYTHONPATH.
            entorno = dict(os.environ)
            entorno["PYTHONPATH"] = os.pathsep.join(filter(None, [raiz, entorno.get("PYTHONPATH")]))
        try:
            proceso = subprocess.run(
                comando,
                capture_output=True,
                text=True,
                timeout=tiempo_limite_s,
                check=False,
                cwd=str(Path(raiz_proyecto).resolve()) if raiz_proyecto is not None else None,
                env=entorno,
            )
            salida = proceso.stdout + "\n" + proceso.stderr
            exito = (proceso.returncode == 0)
            return exito, salida
        except subprocess.TimeoutExpired:
            return False, f"La suite de pruebas excedió el tiempo límite de {tiempo_limite_s:.0f} segundos."
        except Exception as e:
            return False, f"Error inesperado al ejecutar la suite: {type(e).__name__}: {e}"

    def cerrar_y_reanudar(
        self,
        alarma_id: str,
        diagnostico: str,
        verificacion_aislada: bool,
        verificacion_reproducible: bool
    ) -> bool:
        """Aplica las cuatro condiciones constitucionales para descongelar una zona."""
        inc = next((i for i in self.incidentes if i["alarma_id"] == alarma_id), None)
        if not inc:
            return False

        zona = inc["zona"]
        alarmas_activas = [
            i for i in self.incidentes
            if i["zona"] == zona and i["estado"] in ("congelada", "aislamiento_mantenido") and i["alarma_id"] != alarma_id
        ]
        sin_alarmas_criticas = len(alarmas_activas) == 0

        condiciones_cumplidas = (
            bool(diagnostico.strip()) and
            verificacion_aislada and
            verificacion_reproducible and
            sin_alarmas_criticas
        )

        inc["diagnostico"] = diagnostico
        inc["senales_reanudacion"] = {
            "diagnostico_presente": bool(diagnostico.strip()),
            "verificacion_aislada": verificacion_aislada,
            "verificacion_reproducible": verificacion_reproducible,
            "sin_alarmas_criticas": sin_alarmas_criticas
        }

        if condiciones_cumplidas:
            inc["estado"] = "cerrado"
            inc["accion_final"] = "reanudar"
            inc["momento_cierre"] = tiempo_iso()
            self.zonas_congeladas.discard(zona)
            self._persistir_estado()
            return True

        inc["estado"] = "aislamiento_mantenido"
        self._persistir_estado()
        return False