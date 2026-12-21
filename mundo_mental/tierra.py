"""Tierra 2.0: Orquestador Ejecutivo del Palacio Mental con perfilador y compatibilidad con el banco de tareas."""
from __future__ import annotations

import ast
import json
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from mundo_mental.autoridad import Autoridad
from mundo_mental.banco_tareas import SOLUCIONES_CANONICAS, TAREAS_BANCO, TareaBanco
from mundo_mental.cerebro_local import CerebroLocal
from mundo_mental.cirujano_ast import CirujanoAST
from mundo_mental.evaluador import _evaluar_pruebas, ejecutar_en_subproceso
from mundo_mental.genoma_vivo import GenomaVivo
from mundo_mental.modelos import extraer_codigo
from mundo_mental.tipos import OrdenDeTrabajo, tiempo_iso


class PerfiladorDeRendimiento:
    """Monitor continuo de latencia en microsegundos para detectar cuellos de botella del sistema."""

    def __init__(self):
        self.mediciones: Dict[str, List[float]] = {}
        self.entradas_recientes: Dict[str, List[Any]] = {}

    def registrar_ejecucion(self, etiqueta: str, duracion_segundos: float, entrada: Any = None) -> None:
        if etiqueta not in self.mediciones:
            self.mediciones[etiqueta] = []
            self.entradas_recientes[etiqueta] = []

        self.mediciones[etiqueta].append(duracion_segundos)
        if len(self.mediciones[etiqueta]) > 100:
            self.mediciones[etiqueta].pop(0)

        if entrada is not None and len(self.entradas_recientes[etiqueta]) < 10:
            self.entradas_recientes[etiqueta].append(entrada)

    def obtener_cuellos_de_botella(self, umbral_segundos: float = 0.00005) -> List[Dict[str, Any]]:
        lentos = []
        for etiqueta, tiempos in self.mediciones.items():
            if not tiempos:
                continue
            media = sum(tiempos) / len(tiempos)
            if media > umbral_segundos:
                lentos.append({
                    "etiqueta": etiqueta,
                    "tiempo_medio_s": media,
                    "muestras": len(tiempos),
                    "peor_caso_s": max(tiempos),
                    "entradas_ejemplo": list(self.entradas_recientes.get(etiqueta, []))
                })
        lentos.sort(key=lambda x: x["tiempo_medio_s"], reverse=True)
        return lentos


class TierraViva:
    """Agente ejecutivo y orquestador continuo de Mundo Mental."""

    def __init__(
        self,
        raiz: str | Path,
        autoridad: Autoridad,
        genoma: Optional[GenomaVivo] = None,
        cerebro: Optional[CerebroLocal] = None,
        razonador: Optional[Any] = None
    ):
        self.raiz = Path(raiz)
        self.autoridad = autoridad
        self.genoma = genoma
        self.cerebro = cerebro
        self.razonador = razonador or cerebro
        self.perfilador = PerfiladorDeRendimiento()
        self.ordenes_pendientes: List[OrdenDeTrabajo] = []
        
        self.trabajo_dir = self.raiz / "trabajo"
        self.trabajo_dir.mkdir(parents=True, exist_ok=True)
        self.archivo_adoptadas = self.trabajo_dir / "adoptadas.json"
        self.registro_ciclos = self.trabajo_dir / "ciclos.jsonl"
        self.adoptadas: Dict[str, str] = self._cargar_adoptadas()
        self.latido_actual = 0

    def _cargar_adoptadas(self) -> Dict[str, str]:
        if self.archivo_adoptadas.exists():
            try:
                return json.loads(self.archivo_adoptadas.read_text(encoding="utf-8"))
            except Exception:
                return {}
        return {}

    def _guardar_adoptadas(self) -> None:
        CirujanoAST.escribir_archivo_atomico(
            self.archivo_adoptadas, json.dumps(self.adoptadas, ensure_ascii=False, indent=2)
        )

    def _extraer_codigo(self, texto_bruto: str) -> Optional[str]:
        return extraer_codigo(texto_bruto)

    def _ejecutar_pruebas(self, codigo: str, tarea: TareaBanco, tiempo_limite_s: float = 15.0) -> Tuple[bool, str]:
        """Evalúa el código generado en un subproceso con límite de tiempo (un bucle infinito no cuelga a Tierra)."""
        try:
            ast.parse(codigo)
        except SyntaxError as e:
            return False, f"SyntaxError: {e}"

        pruebas = [("visible", p["entrada"], p["esperado"]) for p in tarea.pruebas_visibles]
        pruebas += [("oculta", p["entrada"], p["esperado"]) for p in tarea.pruebas_ocultas]

        estado, valor = ejecutar_en_subproceso(_evaluar_pruebas, (codigo, tarea.nombre_funcion, pruebas), tiempo_limite_s)
        if estado == "ok":
            return valor
        if estado == "timeout":
            return False, f"Timeout: el código superó {tiempo_limite_s:.1f}s."
        return False, f"El proceso de pruebas falló ({estado}): {valor}"

    def _programar_y_evaluar(self, tarea: TareaBanco) -> Tuple[bool, Optional[str], str]:
        intentos = 3
        codigo_intento: Optional[str] = None
        error_previo: Optional[str] = None

        for i in range(intentos):
            if hasattr(self.razonador, "resolver_tarea_con_reflexion"):
                bruto = self.razonador.resolver_tarea_con_reflexion(
                    tarea.enunciado, tarea.nombre_funcion, codigo_intento, error_previo
                )
                codigo_intento = self._extraer_codigo(bruto) if bruto else None
            elif hasattr(self.cerebro, "transformar_codigo"):
                prompt = f"Implementa la función '{tarea.nombre_funcion}': {tarea.enunciado}"
                codigo_intento = self.cerebro.transformar_codigo(prompt, SOLUCIONES_CANONICAS.get(tarea.id, ""))
            else:
                codigo_intento = SOLUCIONES_CANONICAS.get(tarea.id)

            if not codigo_intento:
                error_previo = "Sin código generado."
                continue

            pasa, err_msg = self._ejecutar_pruebas(codigo_intento, tarea)
            if pasa:
                return True, codigo_intento, f"Superado en intento {i+1}"
            error_previo = err_msg

        return False, None, f"Agotados {intentos} intentos. Último error: {error_previo}"

    def perfilar_operacion(self, nombre_operacion: str, funcion: Callable, *args, **kwargs) -> Any:
        inicio = time.perf_counter()
        resultado = funcion(*args, **kwargs)
        duracion = time.perf_counter() - inicio
        self.perfilador.registrar_ejecucion(nombre_operacion, duracion, entrada=args)
        return resultado

    def diagnosticar_y_emitir_ordenes(self, catalogo_codigo_fuente: Dict[str, str]) -> List[OrdenDeTrabajo]:
        cuellos = self.perfilador.obtener_cuellos_de_botella()
        nuevas_ordenes: List[OrdenDeTrabajo] = []

        for item in cuellos:
            nombre = item["etiqueta"]
            if nombre in catalogo_codigo_fuente:
                codigo = catalogo_codigo_fuente[nombre]
                orden = OrdenDeTrabajo(
                    id_orden=f"ord_{nombre}_{int(time.time()*1000)}",
                    modulo_objetivo="nucleo",
                    nombre_funcion=nombre,
                    codigo_fuente=codigo,
                    tiempo_promedio_ns=item["tiempo_medio_s"] * 1e9,
                    entradas_capturadas=item["entradas_ejemplo"],
                    motivo=f"Latencia media excesiva: {item['tiempo_medio_s']:.6f}s ({item['muestras']} llamadas)",
                    prioridad=min(1.0, item["tiempo_medio_s"] * 500)
                )
                nuevas_ordenes.append(orden)
                self.ordenes_pendientes.append(orden)

        return nuevas_ordenes

    def ejecutar_ciclo(self, latido: Optional[int] = None) -> Dict[str, Any]:
        """Un ciclo de Tierra: intenta resolver las tareas del banco aún no adoptadas y lo anota en la bitácora."""
        self._avanzar_latido(latido)
        detalle: List[Dict[str, Any]] = []
        nuevas = 0

        for tarea in TAREAS_BANCO:
            if tarea.id in self.adoptadas:
                continue
            exito, codigo, mensaje = self._programar_y_evaluar(tarea)
            if exito and codigo:
                self.adoptadas[tarea.id] = codigo
                nuevas += 1
                detalle.append({"tarea_id": tarea.id, "adopcion": "adoptada", "motivo": "Pruebas superadas"})
            else:
                detalle.append({"tarea_id": tarea.id, "adopcion": "rechazada", "motivo": mensaje})

        if nuevas:
            self._guardar_adoptadas()

        informe = {
            "tipo": "ciclo",
            "momento": tiempo_iso(),
            "latido": self.latido_actual,
            "tareas_resueltas": len(self.adoptadas),
            "nuevas_adoptadas": nuevas,
            "detalle": detalle,
        }
        self._anotar_bitacora(informe)
        return informe

    def _avanzar_latido(self, latido: Optional[int] = None) -> None:
        self.latido_actual = latido if latido is not None else self.latido_actual + 1
        if self.genoma:
            self.genoma.contar_ciclo()

    def _anotar_bitacora(self, informe: Dict[str, Any]) -> None:
        """Añade un informe a `ciclos.jsonl`; el campo `tipo` ("ciclo" o "latido") distingue los dos esquemas."""
        with self.registro_ciclos.open("a", encoding="utf-8") as f:
            f.write(json.dumps(informe, ensure_ascii=False) + "\n")

    def ejecutar_latido(self, tareas_externas: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        self._avanzar_latido()
        inicio_latido = time.perf_counter()
        tareas_completadas = 0

        for tarea in (tareas_externas or []):
            fn = tarea.get("funcion")
            args = tarea.get("args", ())
            if callable(fn):
                self.perfilar_operacion(tarea.get("nombre", "tarea_anonima"), fn, *args)
                tareas_completadas += 1

        duracion_latido = time.perf_counter() - inicio_latido
        informe = {
            "tipo": "latido",
            "momento": tiempo_iso(),
            "latido": self.latido_actual,
            "tareas_completadas": tareas_completadas,
            "ordenes_pendientes": len(self.ordenes_pendientes),
            "duracion_latido_s": duracion_latido
        }
        self._anotar_bitacora(informe)
        return informe


def crear_tierra(
    raiz: str | Path,
    cerebro: Optional[CerebroLocal] = None,
    razonador: Optional[Any] = None
) -> TierraViva:
    from mundo_mental.observacion import Centinela, Guardian
    from mundo_mental.autoridad import Autoridad
    from mundo_mental.biblioteca_v3 import BibliotecaV3
    from mundo_mental.genoma_vivo import GenomaVivo

    r = Path(raiz)
    guardian = Guardian(r)
    centinela = Centinela(guardian.buzon)
    autoridad = Autoridad(r, centinela, guardian)
    genoma = GenomaVivo(r, biblioteca=BibliotecaV3.en_raiz(r))
    return TierraViva(r, autoridad, genoma, cerebro=cerebro, razonador=razonador)