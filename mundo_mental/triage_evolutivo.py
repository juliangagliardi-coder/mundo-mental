"""Motor de Triage Cognitivo: fusiona telemetría dinámica con análisis estático para dirigir a Corazón."""
from __future__ import annotations

import json
import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from mundo_mental.escaner_ast import EscanerASTIndustrial, MetricasFuncion, SeveridadPeligro
from mundo_mental.tipos import OrdenDeTrabajo, tiempo_iso


@dataclass
class CandidatoOptimizacion:
    funcion: str
    archivo: str
    puntuacion_triage: float
    tiempo_cpu_medio_s: float
    complejidad_ciclomatica: int
    complejidad_cognitiva: int
    anti_patrones_criticos: int
    fan_in: int
    motivo_prioridad: str
    instruccion_refactor: str
    codigo_fuente: str
    # `funcion` es el nombre calificado: `Clase.metodo` para métodos.
    es_metodo: bool = False
    es_async: bool = False
    anti_patrones: List[Dict[str, Any]] = field(default_factory=list)
    efectos: List[str] = field(default_factory=list)  # vacío = función pura
    operable: bool = True  # dentro del alcance del ciclo evolutivo (`MetricasFuncion.operable`): la única fuente de verdad


class MotorTriageEvolutivo:
    """El cerebro estratega que decide qué función debe ser operada quirúrgicamente en cada ciclo."""

    def __init__(self, raiz_proyecto: str | Path, subdirectorio: str = "mundo_mental"):
        """`subdirectorio`: carpeta del código a escanear (si no existe, se escanea toda la raíz)."""
        self.raiz = Path(raiz_proyecto).resolve()
        self.subdirectorio = subdirectorio
        self.escaner = EscanerASTIndustrial(self.raiz)
        self.archivo_alarmas = self.raiz / ".mente" / "observacion" / "alarmas.jsonl"
        self.archivo_ciclos = self.raiz / ".mente" / "trabajo" / "ciclos.jsonl"

    def cargar_telemetria_alarmas(self) -> Dict[str, int]:
        frecuencias: Dict[str, int] = {}
        if not self.archivo_alarmas.exists():
            return frecuencias

        with open(self.archivo_alarmas, "r", encoding="utf-8", errors="replace") as f:
            for linea in f:
                linea = linea.strip()
                if not linea:
                    continue
                try:
                    obj = json.loads(linea)
                    origen = obj.get("origen", "")
                    motivo = obj.get("motivo", "")
                    clave = f"{origen}:{motivo}"
                    frecuencias[clave] = frecuencias.get(clave, 0) + 1
                except ValueError:
                    continue
        return frecuencias

    def compilar_candidatos(
        self,
        telemetria_perfilador: Optional[Dict[str, float]] = None,
        limite_candidatos: int = 5,
        incluir_metodos: bool = False,
        solo_puras: bool = True
    ) -> List[CandidatoOptimizacion]:
        """Ejecuta la auditoría estática, lee la telemetría dinámica y prioriza los objetivos.

        Por defecto solo lo que el ciclo evolutivo puede operar (alcance decidido: funciones puras): funciones de
        nivel superior y `@staticmethod` sin efectos. `incluir_metodos=True` añade los métodos con estado y
        `solo_puras=False` las funciones con efectos (útil para informes, no para reformar).
        """
        reportes = self.escaner.escanear_directorio(self.subdirectorio)
        alarmas = self.cargar_telemetria_alarmas()
        tiempos = telemetria_perfilador or {}

        candidatos: List[CandidatoOptimizacion] = []

        for ruta_relativa, reporte in reportes.items():
            if EscanerASTIndustrial.es_archivo_de_tests(ruta_relativa):
                continue  # los tests validan cada reforma: reformarlos debilitaría la propia red de seguridad
            ruta_absoluta = self.raiz / ruta_relativa
            lineas_archivo = ruta_absoluta.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)

            for nombre_fn, fn in reporte.funciones.items():
                if fn.es_metodo and not fn.es_estatica and not incluir_metodos:
                    continue
                if solo_puras and fn.efectos:
                    continue
                tiempo_cpu = tiempos.get(nombre_fn, tiempos.get(fn.nombre_simple, 0.0))
                conteo_alarmas = sum(v for k, v in alarmas.items() if nombre_fn in k)

                score, motivo, instruccion = self._calcular_score_triage(fn, tiempo_cpu, conteo_alarmas)

                # Extraer código fuente exacto
                codigo_fn = textwrap.dedent("".join(lineas_archivo[fn.linea_inicio - 1 : fn.linea_fin]))

                criticos = sum(1 for p in fn.anti_patrones if p.severidad in (SeveridadPeligro.CRITICA, SeveridadPeligro.ALTA))

                candidato = CandidatoOptimizacion(
                    funcion=nombre_fn,
                    archivo=ruta_relativa,
                    puntuacion_triage=round(score, 2),
                    tiempo_cpu_medio_s=tiempo_cpu,
                    complejidad_ciclomatica=fn.complejidad_ciclomatica,
                    complejidad_cognitiva=fn.complejidad_cognitiva,
                    anti_patrones_criticos=criticos,
                    fan_in=fn.llamadas_entrantes_fan_in,
                    motivo_prioridad=motivo,
                    instruccion_refactor=instruccion,
                    codigo_fuente=codigo_fn,
                    es_metodo=fn.es_metodo,
                    es_async=fn.es_async,
                    anti_patrones=[
                        {
                            "tipo": p.tipo,
                            "severidad": p.severidad.value,
                            "linea": p.linea - fn.linea_inicio + 1,  # relativa a la función
                            "descripcion": p.descripcion,
                            "sugerencia": p.sugerencia_refactor,
                        }
                        for p in fn.anti_patrones
                    ],
                    efectos=list(fn.efectos),
                    operable=fn.operable,
                )
                candidatos.append(candidato)

        candidatos.sort(key=lambda c: c.puntuacion_triage, reverse=True)
        return candidatos[:limite_candidatos]

    def emitir_orden_de_trabajo_formal(self, candidato: CandidatoOptimizacion) -> OrdenDeTrabajo:
        """Convierte el candidato número uno de la lista en una Orden de Trabajo constitucional para Corazón."""
        return OrdenDeTrabajo(
            id_orden=f"ord_triage_{candidato.funcion}_{int(candidato.puntuacion_triage*100)}",
            modulo_objetivo=candidato.archivo,
            nombre_funcion=candidato.funcion,
            codigo_fuente=candidato.codigo_fuente,
            tiempo_promedio_ns=candidato.tiempo_cpu_medio_s * 1e9,
            entradas_capturadas=[],
            motivo=candidato.motivo_prioridad,
            prioridad=min(1.0, candidato.puntuacion_triage / 100.0),
            fecha=tiempo_iso(),
            instruccion_refactor=candidato.instruccion_refactor,
            anti_patrones=list(candidato.anti_patrones),
        )

    def _calcular_score_triage(
        self,
        fn: MetricasFuncion,
        tiempo_cpu_s: float,
        alarmas: int
    ) -> Tuple[float, str, str]:
        """Fórmula matemática multivariable de decisión evolutiva."""
        # Factor 1: Anti-patrones algorítmicos críticos (peso 40)
        puntuacion_patrones = 0.0
        sugerencias = []
        for p in fn.anti_patrones:
            if p.severidad == SeveridadPeligro.CRITICA:
                puntuacion_patrones += 30.0
                sugerencias.append(p.sugerencia_refactor)
            elif p.severidad == SeveridadPeligro.ALTA:
                puntuacion_patrones += 15.0
                sugerencias.append(p.sugerencia_refactor)
            elif p.severidad == SeveridadPeligro.MEDIA:
                puntuacion_patrones += 5.0

        # Factor 2: Latencia de CPU demostrada (peso 35)
        # 1 milisegundo = 10 puntos de score
        puntuacion_cpu = min(40.0, tiempo_cpu_s * 10000.0)

        # Factor 3: Complejidad estructural (peso 25)
        puntuacion_complejidad = (fn.complejidad_cognitiva * 1.5) + (fn.complejidad_ciclomatica * 1.0)

        # Factor 4: Historial de fallos y alarmas (peso 20)
        puntuacion_alarmas = min(30.0, alarmas * 10.0)

        score_total = puntuacion_patrones + puntuacion_cpu + puntuacion_complejidad + puntuacion_alarmas

        # Deducción de motivos para la telemetría
        motivos = []
        if puntuacion_patrones >= 15.0:
            motivos.append("Anti-patrones cuadráticos en AST")
        if tiempo_cpu_s > 0.0001:
            motivos.append(f"Cuello de botella de CPU ({tiempo_cpu_s:.6f}s)")
        if fn.complejidad_cognitiva >= 8:
            motivos.append(f"Alta complejidad cognitiva ({fn.complejidad_cognitiva})")
        if alarmas > 0:
            motivos.append(f"Inestabilidad ({alarmas} alarmas registradas)")

        texto_motivo = ", ".join(motivos) if motivos else "Mantenimiento preventivo de código"

        instruccion = (
            f"Optimiza '{fn.nombre}'. "
            + (" ".join(sugerencias[:2]) if sugerencias else "Reduce complejidad ciclomática preservando contratos.")
            # Las sugerencias son pistas de rendimiento; el contrato manda (con «convierte a set» a secas, el 3B
            # perdía el orden tres veces seguidas).
            + " El resultado debe ser idéntico al original para cualquier entrada."
        )

        return score_total, texto_motivo, instruccion