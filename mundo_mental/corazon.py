"""Corazón 3.0: reforma de funciones con un modelo cualquiera, evaluación aislada y adopción solo si mejora.

Pasos de `ejecutar_reforma_fisica`:
1. preparar: lee el módulo, extrae la función y genera la batería adversaria (Curiosidad);
2. proponer: construye el prompt general (`prompt_reforma`) y pide un candidato al modelo;
3. evaluar: compara candidato y original en un subproceso con el módulo completo (`EvaluadorAislado`);
4. decidir: equivalencia + mejora medible o menor complejidad (`adopcion.decidir`);
5. aplicar: transacción física de Autoridad, suite de tests del proyecto, confirmación o rollback, memoria.
Si un paso falla, la causa vuelve al modelo como retroalimentación en el siguiente intento.
"""
from __future__ import annotations

import ast
import hashlib
import logging
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from mundo_mental.adopcion import Complejidad, CriterioAdopcion, DecisionAdopcion, decidir, medir_complejidad
from mundo_mental.autoridad import Autoridad
from mundo_mental.biblioteca_v3 import BibliotecaV3, ClaseMemoria
from mundo_mental.cirujano_ast import CirujanoAST, ErrorCirugiaAST
from mundo_mental.curiosidad import Curiosidad
from mundo_mental import estres
from mundo_mental.escaner_ast import DetectorAntiPatronesAlgoritmicos
from mundo_mental.evaluador import EvaluadorAislado, InformeEvaluacion
from mundo_mental.imports_conocidos import IMPORTS_CONOCIDOS, completar_imports
from mundo_mental.modelos import ModeloCodigo, adaptar_modelo, extraer_codigo
from mundo_mental.prompt_reforma import ContextoReforma, construir_prompt
from mundo_mental.pulso import emitir
from mundo_mental.tipos import Alarma, CasoPrueba, NivelAlarma, OrdenDeTrabajo

logger = logging.getLogger(__name__)

CATEGORIA_OPTIMIZACION = "optimizacion"
CATEGORIA_INTENTO = "intento_reforma"
MAX_RECHAZOS_RECORDADOS = 3
MAX_CODIGO_RECORDADO = 1500
MAX_MOTIVO_RECORDADO = 400


def _huella_ast(codigo: str) -> str:
    """Identidad de un candidato ignorando formato y comentarios (el texto si no compila)."""
    try:
        return ast.dump(ast.parse(codigo))
    except (SyntaxError, ValueError, RecursionError):
        return codigo.strip()


def _faltaba_un_import(motivo: str) -> bool:
    """¿El rechazo fue un NameError de un nombre que `completar_imports` ya repara? Entonces la idea no era mala."""
    m = re.search(r"NameError: name '(\w+)' is not defined", motivo)
    return bool(m and m.group(1) in IMPORTS_CONOCIDOS)


def _huella_texto(codigo: str) -> str:
    return hashlib.sha256(_huella_ast(codigo).encode("utf-8")).hexdigest()


def _acotar_texto(texto: str, largo: int) -> str:
    return texto if len(texto) <= largo else texto[: largo - 3] + "..."


def anti_patrones_restantes(codigo: str) -> str:
    """Los anti-patrones algorítmicos que el análisis estático aún ve en un candidato correcto pero no más rápido."""
    try:
        detector = DetectorAntiPatronesAlgoritmicos()
        detector.visit(ast.parse(codigo))
    except (SyntaxError, ValueError, RecursionError):
        return ""
    vistos: Dict[str, str] = {}
    for p in detector.peligros:
        vistos.setdefault(p.tipo, f"{p.descripcion} (línea {p.linea}). {p.sugerencia_refactor}")
    return " ".join(vistos.values())


def pista_de_divergencia(codigo: str, contraejemplo: Optional[Tuple[Any, ...]]) -> str:
    """Pista genérica a partir del contraejemplo y de la forma del candidato (nada escrito para un caso concreto).

    Los modelos pequeños tienden a repetir el mismo atajo (un `set`, un `join`) aunque vean el contraejemplo; nombrar
    el mecanismo del fallo les ayuda a salir de él.
    """
    if not contraejemplo:
        return ""
    secuencias = [a for a in contraejemplo if isinstance(a, (list, tuple, str))]

    def repetidos(s: Any) -> bool:
        try:
            return len(set(s)) < len(s)
        except TypeError:  # elementos no hashables
            return False

    pistas = []
    if re.search(r"\bset\s*\(|\{\s*\}|\.add\(", codigo) and any(repetidos(s) for s in secuencias):
        pistas.append("La entrada tiene elementos repetidos y tu versión usa un set: un set pierde el orden y cuántas "
                      "veces aparece cada valor. Si el resultado depende de eso, cuenta las apariciones con un dict "
                      "(o collections.Counter) o conserva la secuencia.")
    if ".join(" in codigo and any(isinstance(s, (list, tuple)) and "" in s for s in secuencias):
        pistas.append("La entrada contiene cadenas vacías: fíjate en la condición exacta con la que el original decide "
                      "añadir cada separador; un join los pone siempre. Si el original solo añade separador cuando lo "
                      "acumulado ya no está vacío, los elementos vacíos del principio no generan separador: sáltalos "
                      "antes de unir el resto.")
    return " ".join(pistas)


@dataclass
class _Preparacion:
    ruta: Path
    fuente: str
    codigo_funcion: str
    nombre_simple: str
    bateria: List[CasoPrueba]
    complejidad: Optional[Complejidad]
    fin_de_linea: str = "\n"  # el del archivo original: CRLF se conserva al reescribirlo


class Corazon:
    def __init__(
        self,
        autoridad: Autoridad,
        cerebro: Any,
        curiosidad: Curiosidad,
        biblioteca: Optional[BibliotecaV3] = None,
        evaluador: Optional[EvaluadorAislado] = None,
        criterio: Optional[CriterioAdopcion] = None,
    ):
        """`cerebro`: cualquier `ModeloCodigo` (ver `mundo_mental.modelos`) o un cerebro antiguo con `transformar_codigo`."""
        self.autoridad = autoridad
        self.cerebro = cerebro
        self.modelo: ModeloCodigo = adaptar_modelo(cerebro)
        self.curiosidad = curiosidad
        self.evaluador = evaluador or EvaluadorAislado(reintento_por_tiempo=3)
        self.criterio = criterio or CriterioAdopcion()
        self.confirmaciones: int = 1  # mediciones independientes adicionales antes de adoptar (0 = una sola)
        self.tiempo_limite_suite_s: float = 600.0  # la suite completa del proyecto puede tardar minutos
        self.remuestreos_si_repite: int = 2  # muestras extra (sin gastar intento) si el modelo repite un rechazado
        self.modo: str = "clasico"  # "taller": papeles cortos, recetas y crítico (ver mundo_mental/taller.py)
        # Cirujano determinista antes del modelo (MUNDO_MENTAL_REGLAS=0 lo desactiva: p. ej. para medir el modelo solo).
        reglas = os.environ.get("MUNDO_MENTAL_REGLAS", "1") != "0"
        self.taller_reglas: bool = reglas  # en modo taller
        self.reglas_primero: bool = reglas  # en los demás modos, también: una regla verificada ahorra el modelo entero
        # Si no se inyecta, se abre la biblioteca de la mente en el primer uso (el constructor no toca el disco).
        self._biblioteca = biblioteca
        self.reformas_historicas: List[Dict[str, Any]] = []

    @property
    def biblioteca(self) -> BibliotecaV3:
        if self._biblioteca is None:
            self._biblioteca = BibliotecaV3.en_raiz(self.autoridad.raiz)
        return self._biblioteca

    def _pulso(self, tipo: str, **datos: Any) -> None:
        """Evento en vivo para el visor (ver `mundo_mental.pulso`). Solo observabilidad: nunca lanza."""
        emitir(self.autoridad.raiz, tipo, **datos)

    def ejemplos_previos(self, codigo: str, k: int = 2) -> List[str]:
        """Optimizaciones adoptadas antes sobre código parecido (las consultadas ganan relevancia).

        Como mucho una por función: en el entrenamiento la misma optimización llegó a guardarse 28 veces, y los dos
        huecos de ejemplos del prompt se llenaban con copias de un mismo recuerdo.
        """
        ejemplos: List[str] = []
        vistas = set()
        for r in self.biblioteca.buscar(codigo, k * 6, clase=ClaseMemoria.PROCEDIMENTAL, categoria=CATEGORIA_OPTIMIZACION):
            recuerdo = r.recuerdo
            funcion = recuerdo.metadata.get("funcion", "?")
            huella = _huella_ast(recuerdo.contenido or "")
            if funcion in vistas or huella in vistas:
                continue
            vistas.update((funcion, huella))
            self.biblioteca.reforzar(recuerdo.identificador, 0.5)
            ejemplos.append(f"# Estrategia adoptada previamente en {funcion}:\n{recuerdo.contenido}")
            if len(ejemplos) >= k:
                break
        return ejemplos

    # ---- flujo principal ---------------------------------------------------------------------

    def ejecutar_reforma_fisica(
        self,
        ruta_archivo: Path,
        orden: OrdenDeTrabajo,
        entradas_semilla: List[Tuple[Any, ...]],
        directorio_tests: Optional[Path] = None,
        max_reintentos: int = 3,
        simular: bool = False,
        raiz_proyecto: Optional[Path] = None,
    ) -> Dict[str, Any]:
        """Intenta reformar `orden.nombre_funcion` en `ruta_archivo`.

        `resultado`: adoptado_y_escrito_en_disco | simulado_adoptable | revertido_por_regresion_global |
        rechazado_por_curiosidad | rechazado_sin_mejora | bateria_insuficiente | error_oraculo |
        archivo_modificado_durante_la_reforma.
        Con `simular=True` hace todo salvo escribir en disco.
        """
        nombre = orden.nombre_funcion
        resultado = self._reformar(ruta_archivo, orden, entradas_semilla, directorio_tests, max_reintentos, simular, raiz_proyecto)
        # Sin modelo de lenguaje el taller solo repetiría las mismas reglas (medido: la mitad del tiempo de cada
        # ejercicio rechazado, 16-dic): el segundo camino solo tiene sentido si alguien propone código.
        if (self.modo == "hibrido" and not getattr(self.modelo, "mudo", False)
                and resultado.get("resultado") in ("rechazado_por_curiosidad", "rechazado_sin_mejora")):
            # Prueba ciega: el clásico es más rápido e igual de bueno en lo general; el taller gana en trampas
            # semánticas con recetas. Híbrido: clásico primero y el taller solo si el clásico no lo logró.
            self._pulso("taller", funcion=nombre, paso="[taller] el camino clásico no lo logró: entra el taller")
            self.modo = "taller"
            try:
                segundo = self._reformar(ruta_archivo, orden, entradas_semilla, directorio_tests, max_reintentos,
                                         simular, raiz_proyecto)
            finally:
                self.modo = "hibrido"
            segundo["intentos"] = list(resultado.get("intentos") or []) + list(segundo.get("intentos") or [])
            resultado = segundo
        self._pulso("reforma_fin", funcion=nombre, resultado=resultado.get("resultado"),
                    motivo=resultado.get("motivo") or resultado.get("reforma", {}).get("motivo_adopcion"))
        return resultado

    def _reformar(
        self,
        ruta_archivo: Path,
        orden: OrdenDeTrabajo,
        entradas_semilla: List[Tuple[Any, ...]],
        directorio_tests: Optional[Path],
        max_reintentos: int,
        simular: bool,
        raiz_proyecto: Optional[Path],
    ) -> Dict[str, Any]:
        nombre = orden.nombre_funcion
        self._pulso("reforma_inicio", funcion=nombre, archivo=str(ruta_archivo), simular=simular,
                    instruccion=orden.instruccion_refactor)
        try:
            prep = self._preparar(Path(ruta_archivo), orden, entradas_semilla)
        except (OSError, ValueError, SyntaxError, ErrorCirugiaAST) as err:  # ValueError incluye UnicodeDecodeError
            return {"resultado": "error_oraculo", "motivo": f"No se pudo leer la función original: {err}"}
        self._pulso("bateria", funcion=nombre, casos=len(prep.bateria), codigo=prep.codigo_funcion)

        # Antes de gastar llamadas al modelo (minutos con un modelo local): ¿se puede siquiera probar esta función?
        previo = self.evaluador.evaluar(prep.fuente, prep.fuente, nombre, prep.bateria, ruta_modulo=prep.ruta, solo_validar=True)
        if previo.estado == "error_original":
            return {"resultado": "error_oraculo", "motivo": f"La función original no se puede evaluar: {previo.error}"}
        if previo.estado == "bateria_insuficiente":
            self._anotar_intento(nombre, "bateria_insuficiente", previo.error or "")
            return {"resultado": "bateria_insuficiente", "motivo": previo.error}

        if previo.estres_dirigido:
            # Dónde es lento el original (estrés dirigido): se mide y se verifica también ahí, y se le cuenta al modelo.
            self._pulso("estres_dirigido", funcion=nombre, lento=previo.estres_dirigido[:4])
        if self.modo == "taller":
            return self._reformar_con_taller(prep, nombre, orden, directorio_tests, max_reintentos, simular, raiz_proyecto)
        if self.reglas_primero:
            por_regla = self._intentar_reglas(prep, nombre, orden, directorio_tests, simular, raiz_proyecto)
            if por_regla is not None:
                return por_regla

        ejemplos = self._ejemplos_seguros(prep.codigo_funcion)
        self._pulso("memoria_consulta", funcion=nombre, ejemplos=len(ejemplos))
        retroalimentacion: Optional[str] = None
        hubo_equivalente = False
        intentos: List[Dict[str, Any]] = []
        previos: List[Tuple[str, str]] = []  # (código, motivo) de cada rechazo: el modelo ve toda la historia

        # Lo que ya se rechazó en sesiones anteriores sobre esta misma versión de la función: sin esto, cada ronda
        # de entrenamiento empezaba de cero y el 3B volvía a proponer el mismo atajo fallido.
        recordados = self._rechazos_recordados(nombre, prep.codigo_funcion)
        if recordados:
            self._pulso("memoria_rechazos", funcion=nombre, rechazos=len(recordados))
        ya_propuestos: Dict[str, int] = {_huella_ast(c): 0 for c, _ in recordados}  # huella AST → intento (0 = antes)
        # Rechazos que se recordarán: divergentes y sin mejora. No los «no confirmados», que pueden ser ruido de medición.
        firmes: List[Tuple[str, str]] = []

        def contexto(aviso: Optional[str] = None) -> ContextoReforma:
            return ContextoReforma(nombre, prep.codigo_funcion, orden.instruccion_refactor, orden.anti_patrones,
                                   ejemplos, retroalimentacion, list(previos), ejemplos_io=previo.ejemplos,
                                   aviso=aviso, rechazos_recordados=recordados,
                                   lento_con=estres.explicar(previo.estres_dirigido))

        def cuando(anterior: int) -> str:
            return f"el intento {anterior}" if anterior else "una sesión anterior"

        # Entrada mínima de cada divergencia → intento que la produjo. Si otro candidato distinto falla con la MISMA
        # entrada, es el mismo error con otra forma (el 3B variaba `filter(None, ...)` de cinco maneras).
        fallos_vistos: Dict[str, int] = {}

        for intento in range(1, max_reintentos + 1):
            extra, aviso = 0, None
            while True:
                # Un modelo pequeño repite el mismo atajo aunque se le diga que falló: en vez de gastar el intento,
                # se le pide otra muestra al momento, más caliente y con ese código prohibido explícitamente.
                codigo, fuente_candidata, error = self._proponer(contexto(aviso), prep, intento, calor_extra=0.3 * extra)
                quedan = extra < self.remuestreos_si_repite
                aviso, informe = None, None
                if error and error.startswith("Devolviste el mismo código que el original"):
                    if quedan:
                        self._pulso("remuestreo", funcion=nombre, intento=intento, repite="original", muestra=extra + 2)
                        aviso = ("ATENCIÓN: acabas de devolver la función original sin cambios. Hay que cambiar el "
                                 "ALGORITMO, no solo el formato: busca una estructura de datos mejor (set, dict, "
                                 "collections) o una función integrada de Python que haga lo mismo (sorted, sum, min, "
                                 "max, str.join, any, all) manteniendo exactamente el mismo resultado.")
                elif not error and _huella_ast(codigo) in ya_propuestos:
                    if quedan:
                        anterior = ya_propuestos[_huella_ast(codigo)]
                        self._pulso("remuestreo", funcion=nombre, intento=intento, repite=anterior, muestra=extra + 2)
                        aviso = (f"ATENCIÓN: acabas de devolver otra vez el código rechazado en {cuando(anterior)}. "
                                 "PROHIBIDO repetirlo: escribe una estrategia DIFERENTE que corrija el motivo del rechazo.")
                elif not error:
                    ya_propuestos[_huella_ast(codigo)] = intento
                    informe = self._evaluar_candidato(prep, nombre, intento, fuente_candidata, codigo, intentos)
                    clave = informe.contraejemplo_repr if informe.estado == "divergente" else None
                    if quedan and clave and clave in fallos_vistos:
                        anterior = fallos_vistos[clave]
                        self._pulso("remuestreo", funcion=nombre, intento=intento, repite=anterior,
                                    muestra=extra + 2, mismo_fallo=_acotar_texto(clave, 120))
                        intentos[-1]["estado"] = "mismo_fallo"
                        firmes.append((codigo, informe.resumen()))
                        aviso = (f"ATENCIÓN: tu versión acaba de fallar con la MISMA entrada que {cuando(anterior)}: "
                                 f"{_acotar_texto(clave, 240)}. Es el mismo error con otra forma. No cambies solo la "
                                 "sintaxis: sigue paso a paso lo que hace el original con esa entrada y reproduce "
                                 "exactamente esa lógica.")
                if not aviso:
                    break
                extra += 1

            if error:
                logger.info("Intento %d sobre %s: propuesta inválida: %s", intento, nombre, error)
                self._pulso("propuesta_invalida", funcion=nombre, intento=intento, detalle=error)
                retroalimentacion = error
                previos.append(("", error))
                intentos.append({"intento": intento, "estado": "propuesta_invalida", "detalle": error})
                continue

            if informe is None:
                # El mismo código que un intento ya rechazado: evaluarlo otra vez no aporta nada (y cuesta segundos).
                anterior = ya_propuestos[_huella_ast(codigo)]
                error = (f"Devolviste exactamente el mismo código que en {cuando(anterior)}, que ya fue rechazado. "
                         "Escribe una versión distinta que corrija ese fallo.")
                logger.info("Intento %d sobre %s: repite el intento %d", intento, nombre, anterior)
                self._pulso("propuesta_invalida", funcion=nombre, intento=intento, detalle=error)
                retroalimentacion = error
                previos.append((codigo, error))
                intentos.append({"intento": intento, "estado": "propuesta_repetida", "detalle": error, "codigo": codigo})
                continue

            if informe.estado == "error_original":
                return {"resultado": "error_oraculo", "motivo": f"La función original no se puede evaluar: {informe.error}", "intentos": intentos}
            if informe.estado == "bateria_insuficiente":
                # Pedir otro candidato no ayuda: faltan entradas de ejemplo para poder comparar.
                self._anotar_intento(nombre, "bateria_insuficiente", informe.error or "")
                return {"resultado": "bateria_insuficiente", "motivo": informe.error, "intentos": intentos}
            if not informe.equivalente:
                if informe.contraejemplo is not None:
                    self.curiosidad._anotar_contraejemplo(prep.nombre_simple, informe.contraejemplo)
                if informe.estado == "divergente" and informe.contraejemplo_repr:
                    fallos_vistos.setdefault(informe.contraejemplo_repr, intento)
                retroalimentacion = informe.resumen()
                pista = pista_de_divergencia(codigo, informe.contraejemplo)
                if pista:
                    retroalimentacion += " " + pista
                previos.append((codigo, retroalimentacion))
                firmes.append((codigo, retroalimentacion))
                continue

            decision = decidir(informe, self.criterio, prep.complejidad, medir_complejidad(codigo, prep.nombre_simple))
            self._pulso("decision", funcion=nombre, intento=intento, adoptar=decision.adoptar, motivo=decision.motivo,
                        mejora=round(decision.mejora, 4))
            if not decision.adoptar:
                hubo_equivalente = True
                retroalimentacion = f"Es correcto, pero no basta: {decision.motivo} Busca una versión realmente más eficiente."
                restos = anti_patrones_restantes(codigo)
                if restos:
                    retroalimentacion += f" Tu versión todavía tiene: {restos}"
                previos.append((codigo, retroalimentacion))
                firmes.append((codigo, retroalimentacion))
                intentos[-1]["estado"] = "sin_mejora"
                continue

            self._pulso("confirmacion_inicio", funcion=nombre, intento=intento, mediciones=self.confirmaciones)
            informe, decision, no_confirmada = self._confirmar(prep, fuente_candidata, codigo, nombre, informe, decision)
            self._pulso("confirmacion", funcion=nombre, intento=intento, confirmada=not no_confirmada,
                        detalle=no_confirmada or decision.motivo, mejora=round(decision.mejora, 4))
            if no_confirmada:
                hubo_equivalente = True
                retroalimentacion = f"Es correcto, pero no basta: {no_confirmada} Busca una versión realmente más eficiente."
                previos.append((codigo, retroalimentacion))
                intentos[-1]["estado"] = "sin_mejora"
                intentos[-1]["detalle"] = no_confirmada
                continue

            if simular:
                return {"resultado": "simulado_adoptable", "motivo": decision.motivo, "codigo": codigo, "intentos": intentos}
            resultado = self._aplicar(prep, nombre, fuente_candidata, codigo, informe, decision, orden, directorio_tests, raiz_proyecto)
            resultado["intentos"] = intentos
            return resultado

        resultado = "rechazado_sin_mejora" if hubo_equivalente else "rechazado_por_curiosidad"
        motivo = f"Falló los {max_reintentos} intentos. Último: {retroalimentacion}"
        self._anotar_intento(nombre, resultado, motivo, rechazos=list(recordados) + firmes, original=prep.codigo_funcion)
        return {"resultado": resultado, "motivo": motivo, "intentos": intentos}

    def _reformar_con_taller(self, prep: "_Preparacion", nombre: str, orden: OrdenDeTrabajo,
                             directorio_tests: Optional[Path], max_reintentos: int, simular: bool,
                             raiz_proyecto: Optional[Path]) -> Dict[str, Any]:
        """La misma reforma, pero el candidato lo produce el taller (juez, recetas, estratega, obrero, crítico).

        El taller solo PROPONE: su candidato pasa por el mismo camino que el del modo clásico (criterio de adopción,
        confirmación con otra medición, suite completa del proyecto y vuelta atrás si algo se rompe).
        """
        from mundo_mental.recetas import RecetarioAprendido
        from mundo_mental.taller import ENSAMBLE_CRITICOS, Taller

        def informar(texto: str) -> None:
            self._pulso("taller", funcion=nombre, paso=texto.strip()[:200])

        aprendido = RecetarioAprendido(Path(self.autoridad.raiz) / "recetas_aprendidas.jsonl")
        taller = Taller(self.modelo, evaluador=self.evaluador, intentos=max(2, max_reintentos + 1), informar=informar,
                        aprendido=aprendido, ensamble=ENSAMBLE_CRITICOS,
                        usar_reglas=self.taller_reglas,
                        al_romper=lambda ce: self.curiosidad._anotar_contraejemplo(prep.nombre_simple, ce))
        taller.ruta_modulo = str(prep.ruta)
        res = taller.ejecutar(prep.fuente, nombre, [c.entrada for c in prep.bateria])
        resumen = res.resumen()
        intentos = [{"intento": 1, "estado": "taller", "detalle": {k: resumen[k] for k in
                     ("plan", "llamadas_modelo", "segundos", "ataques_por_origen", "mejora")}}]
        if not res.exito or not res.codigo:
            resultado = "rechazado_sin_mejora" if res.informe is not None and res.informe.equivalente                 else "rechazado_por_curiosidad"
            motivo = f"El taller no encontró una versión más rápida y equivalente ({res.llamadas_modelo} llamadas)."
            self._anotar_intento(nombre, resultado, motivo)
            return {"resultado": resultado, "motivo": motivo, "intentos": intentos}
        return self._adoptar_candidato(prep, nombre, res.codigo, orden, directorio_tests, simular, raiz_proyecto,
                                       intentos)

    def _intentar_reglas(self, prep: "_Preparacion", nombre: str, orden: OrdenDeTrabajo,
                         directorio_tests: Optional[Path], simular: bool,
                         raiz_proyecto: Optional[Path]) -> Optional[Dict[str, Any]]:
        """Cirujano determinista antes del modelo (todos los modos): segundos frente a minutos si una regla basta.

        Devuelve el resultado si una regla se adopta (por el camino seguro de siempre); None para seguir con el modelo.
        """
        from mundo_mental.taller import ResultadoTaller, Taller

        taller = Taller(self.modelo, evaluador=self.evaluador,
                        informar=lambda t: self._pulso("taller", funcion=nombre, paso=t.strip()[:200]))
        taller.ruta_modulo = str(prep.ruta)
        res = ResultadoTaller(exito=False)
        regla = taller._probar_reglas(res, prep.fuente, nombre, prep.codigo_funcion,
                                      [c.entrada for c in prep.bateria])
        if regla is None or not res.codigo:
            return None
        intentos = [{"intento": 0, "estado": "regla", "detalle": {"regla": regla, "mejora": res.resumen()["mejora"]}}]
        resultado = self._adoptar_candidato(prep, nombre, res.codigo, orden, directorio_tests, simular, raiz_proyecto,
                                            intentos)
        return resultado if resultado["resultado"] in ("adoptado_y_escrito_en_disco", "simulado_adoptable") else None

    def _adoptar_candidato(self, prep: "_Preparacion", nombre: str, codigo_bruto: str, orden: OrdenDeTrabajo,
                           directorio_tests: Optional[Path], simular: bool, raiz_proyecto: Optional[Path],
                           intentos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Un candidato ya propuesto (taller o regla) recorre el camino seguro: equivalencia, criterio, confirmación,
        suite completa y vuelta atrás."""
        try:
            codigo = CirujanoAST.aislar_y_normalizar_funcion(codigo_bruto, nombre)
            codigo, _ = completar_imports(codigo, prep.fuente)
            fuente_candidata = CirujanoAST.reemplazar_funcion_en_fuente(prep.fuente, nombre, codigo)
        except ErrorCirugiaAST as err:
            return {"resultado": "rechazado_por_curiosidad", "motivo": f"Candidato del taller inválido: {err}",
                    "intentos": intentos}
        informe = self.evaluador.evaluar(prep.fuente, fuente_candidata, nombre, prep.bateria, ruta_modulo=prep.ruta)
        if not informe.equivalente:
            return {"resultado": "rechazado_por_curiosidad", "motivo": informe.resumen(), "intentos": intentos}
        decision = decidir(informe, self.criterio, prep.complejidad, medir_complejidad(codigo, prep.nombre_simple))
        self._pulso("decision", funcion=nombre, intento=1, adoptar=decision.adoptar, motivo=decision.motivo,
                    mejora=round(decision.mejora, 4))
        if decision.adoptar:
            informe, decision, no_confirmada = self._confirmar(prep, fuente_candidata, codigo, nombre, informe, decision)
        else:
            no_confirmada = decision.motivo
        if no_confirmada:
            self._anotar_intento(nombre, "rechazado_sin_mejora", no_confirmada)
            return {"resultado": "rechazado_sin_mejora", "motivo": no_confirmada, "intentos": intentos}
        if simular:
            return {"resultado": "simulado_adoptable", "motivo": decision.motivo, "codigo": codigo, "intentos": intentos}
        resultado = self._aplicar(prep, nombre, fuente_candidata, codigo, informe, decision, orden, directorio_tests,
                                  raiz_proyecto)
        resultado["intentos"] = intentos
        return resultado

    def _evaluar_candidato(self, prep: "_Preparacion", nombre: str, intento: int, fuente_candidata: str, codigo: str,
                           intentos: List[Dict[str, Any]]) -> InformeEvaluacion:
        self._pulso("evaluacion_inicio", funcion=nombre, intento=intento, casos=len(prep.bateria))
        informe = self.evaluador.evaluar(prep.fuente, fuente_candidata, nombre, prep.bateria, ruta_modulo=prep.ruta)
        logger.info("Intento %d sobre %s: %s", intento, nombre, informe.resumen())
        self._pulso("evaluacion", funcion=nombre, intento=intento, estado=informe.estado, detalle=informe.resumen(),
                    casos=informe.casos_evaluados, mejora=round(informe.mejora, 4) if informe.equivalente else None)
        intentos.append({"intento": intento, "estado": informe.estado, "detalle": informe.resumen(), "codigo": codigo})
        return informe

    # ---- pasos -------------------------------------------------------------------------------

    def _preparar(self, ruta: Path, orden: OrdenDeTrabajo, entradas_semilla: List[Tuple[Any, ...]]) -> _Preparacion:
        ruta = ruta.resolve()
        fuente = ruta.read_text(encoding="utf-8")
        if "." in orden.nombre_funcion:
            # Alcance decidido (2026-11-16): solo funciones puras. De las clases, solo @staticmethod.
            nodo = CirujanoAST._buscar_funcion(CirujanoAST.validar_sintaxis(fuente), orden.nombre_funcion)
            estatico = nodo is not None and any(
                isinstance(d, ast.Name) and d.id == "staticmethod" for d in nodo.decorator_list  # type: ignore[attr-defined]
            )
            if nodo is not None and not estatico:
                raise ErrorCirugiaAST(f"'{orden.nombre_funcion}' es un método con estado: fuera del alcance (solo funciones puras).")
        codigo = CirujanoAST.extraer_codigo_funcion(fuente, orden.nombre_funcion)
        simple = orden.nombre_funcion.split(".")[-1]
        semillas = list(entradas_semilla) + [e for e in orden.entradas_capturadas if isinstance(e, tuple)]
        bateria = self.curiosidad.generar_bateria_adversaria(simple, semillas, volumen_fuzz=120, codigo_fuente_oraculo=codigo)
        return _Preparacion(
            ruta, fuente, codigo, simple, bateria, medir_complejidad(codigo, simple),
            fin_de_linea=CirujanoAST.detectar_fin_de_linea(ruta),
        )

    def _confirmar(
        self,
        prep: _Preparacion,
        fuente_candidata: str,
        codigo: str,
        nombre: str,
        informe: InformeEvaluacion,
        decision: DecisionAdopcion,
    ) -> Tuple[InformeEvaluacion, DecisionAdopcion, Optional[str]]:
        """Repite la medición `self.confirmaciones` veces, cada una en un subproceso nuevo.

        Una mejora que solo aparece una vez suele ser ruido (con 3B se vieron «+11 %» que no se reproducían). Se
        adopta solo si TODAS las mediciones cumplen el criterio, y se conserva la menos favorable para el informe.
        Devuelve (informe, decisión, motivo de rechazo o None).
        """
        peor_informe, peor_decision = informe, decision
        mejoras = [decision.mejora]
        for _ in range(self.confirmaciones):
            otro = self.evaluador.evaluar(prep.fuente, fuente_candidata, nombre, prep.bateria, ruta_modulo=prep.ruta)
            if not otro.equivalente:
                return informe, decision, f"La segunda medición dio «{otro.estado}»: {otro.resumen()}"
            otra = decidir(otro, self.criterio, prep.complejidad, medir_complejidad(codigo, prep.nombre_simple))
            mejoras.append(otra.mejora)
            if not otra.adoptar:
                serie = " → ".join(f"{m:+.1%}" for m in mejoras)
                return informe, decision, f"La mejora no se confirmó en una segunda medición ({serie}): {otra.motivo}"
            if otra.mejora < peor_decision.mejora:
                peor_informe, peor_decision = otro, otra
        return peor_informe, peor_decision, None

    def _proponer(self, ctx: ContextoReforma, prep: _Preparacion, intento: int,
                  calor_extra: float = 0.0) -> Tuple[str, str, Optional[str]]:
        """(código normalizado, módulo con el candidato, error o None)."""
        sistema, usuario = construir_prompt(ctx)
        temperatura = min(1.1, 0.2 + 0.25 * (intento - 1) + calor_extra)
        self._pulso("modelo_inicio", funcion=ctx.nombre_funcion, intento=intento, temperatura=round(temperatura, 2),
                    modelo=repr(self.modelo), prompt=len(usuario), ejemplos=len(ctx.ejemplos),
                    intentos_previos=len(ctx.intentos_previos))
        inicio = time.monotonic()
        try:
            texto = self.modelo.generar(sistema, usuario, temperatura)
        except Exception as err:
            self._pulso("modelo_fin", funcion=ctx.nombre_funcion, intento=intento, ok=False, error=f"{type(err).__name__}: {err}")
            return "", "", f"El modelo falló: {type(err).__name__}: {err}"
        codigo = extraer_codigo(texto)
        self._pulso("modelo_fin", funcion=ctx.nombre_funcion, intento=intento, ok=bool(codigo), codigo=codigo,
                    segundos=round(time.monotonic() - inicio, 2))
        if not codigo:
            return "", "", "No devolviste código."
        try:
            normalizado = CirujanoAST.aislar_y_normalizar_funcion(codigo, ctx.nombre_funcion)
            original = CirujanoAST.aislar_y_normalizar_funcion(prep.codigo_funcion, ctx.nombre_funcion)
        except ErrorCirugiaAST as err:
            return "", "", f"La respuesta no contiene una función `{ctx.nombre_simple}` válida: {err}"
        normalizado, imports_nuevos = completar_imports(normalizado, prep.fuente)
        if imports_nuevos:
            self._pulso("imports_completados", funcion=ctx.nombre_funcion, intento=intento, imports=imports_nuevos)
        if ast.dump(ast.parse(normalizado)) == ast.dump(ast.parse(original)):
            return "", "", "Devolviste el mismo código que el original: hay que cambiarlo."
        try:
            fuente_candidata = CirujanoAST.reemplazar_funcion_en_fuente(prep.fuente, ctx.nombre_funcion, normalizado)
        except ErrorCirugiaAST as err:
            return "", "", f"El módulo con tu función no compila: {err}"
        return normalizado, fuente_candidata, None

    def _aplicar(
        self,
        prep: _Preparacion,
        nombre: str,
        fuente_candidata: str,
        codigo: str,
        informe: InformeEvaluacion,
        decision: DecisionAdopcion,
        orden: OrdenDeTrabajo,
        directorio_tests: Optional[Path],
        raiz_proyecto: Optional[Path],
    ) -> Dict[str, Any]:
        if prep.ruta.read_text(encoding="utf-8") != prep.fuente:
            return {"resultado": "archivo_modificado_durante_la_reforma",
                    "motivo": "El archivo cambió mientras se evaluaba el candidato; no se escribe nada."}

        tx = self.autoridad.iniciar_transaccion_fisica("corazon", prep.ruta)
        self._pulso("transaccion_inicio", funcion=nombre, archivo=str(prep.ruta), id=tx.id_transaccion)
        try:
            CirujanoAST.escribir_archivo_atomico(prep.ruta, fuente_candidata, fin_de_linea=prep.fin_de_linea)
            self._pulso("escritura", funcion=nombre, archivo=str(prep.ruta))

            if directorio_tests and Path(directorio_tests).is_dir():
                self._pulso("suite_inicio", funcion=nombre, tests=str(directorio_tests))
                tests_ok, salida_tests = self.autoridad.guardian.ejecutar_suite_de_pruebas(
                    directorio_tests, raiz_proyecto=raiz_proyecto, tiempo_limite_s=self.tiempo_limite_suite_s
                )
                self._pulso("suite_fin", funcion=nombre, ok=tests_ok)
                if not tests_ok:
                    self.autoridad.revertir_transaccion_fisica(
                        tx.id_transaccion, motivo=f"Suite de pruebas falló tras modificación física:\n{salida_tests}"
                    )
                    self.autoridad.guardian.buzon.enviar(
                        Alarma("corazon", "Regresion en disco", "modulos", NivelAlarma.CRITICA)
                    )
                    self._pulso("revertido", funcion=nombre, motivo="La suite del proyecto falló.")
                    self._pulso("alarma", zona="modulos", nivel="critica", mensaje="Regresión en disco", funcion=nombre)
                    self._anotar_intento(nombre, "revertido_por_regresion_global", "La suite del proyecto falló.")
                    return {
                        "resultado": "revertido_por_regresion_global",
                        "motivo": "Suite de pruebas falló. Rollback ejecutado.",
                        "detalle_tests": salida_tests,
                    }

            confirmacion = self.autoridad.confirmar_transaccion_fisica(tx.id_transaccion)
        except Exception as err:
            self.autoridad.revertir_transaccion_fisica(tx.id_transaccion, motivo=f"Excepción durante cirugía: {err}")
            self._pulso("revertido", funcion=nombre, motivo=f"Excepción durante cirugía: {err}")
            raise
        self._pulso("adoptado", funcion=nombre, archivo=str(prep.ruta), mejora=round(decision.mejora, 4),
                    motivo=decision.motivo, codigo=codigo)

        try:
            # Identificador determinista (función + AST del código): la misma optimización adoptada otra vez refuerza
            # el recuerdo que ya había en lugar de duplicarlo.
            identificador = "optimizacion:" + _huella_texto(nombre + "\n" + _huella_ast(codigo))[:32]
            if self.biblioteca.obtener(identificador) is not None:
                self.biblioteca.reforzar(identificador, 0.5)
            else:
                self.biblioteca.registrar(
                    codigo,
                    clase=ClaseMemoria.PROCEDIMENTAL,
                    categoria=CATEGORIA_OPTIMIZACION,
                    identificador=identificador,
                    metadata={"funcion": nombre, "instruccion": orden.instruccion_refactor or orden.motivo,
                              "codigo_previo": prep.codigo_funcion, "motivo_adopcion": decision.motivo,
                              "mejora": round(decision.mejora, 4)},
                )
            self._pulso("recuerdo_guardado", funcion=nombre, categoria=CATEGORIA_OPTIMIZACION)
        except Exception as err:  # la cirugía ya está confirmada: un fallo de memoria no debe revertirla
            logger.warning("No se pudo registrar la optimización de %s en la biblioteca: %s", nombre, err)

        reforma = {
            "id_transaccion": tx.id_transaccion,
            "archivo": str(prep.ruta),
            "funcion": nombre,
            "sha256_previo": confirmacion["sha256_previo"],
            "sha256_posterior": confirmacion["sha256_posterior"],
            "aceleracion_pct": f"{decision.mejora * 100:+.2f}%",
            "tiempo_orig_s": f"{informe.mediana_original:.6f}s",
            "tiempo_nuevo_s": f"{informe.mediana_candidato:.6f}s",
            "motivo_adopcion": decision.motivo,
            "mediciones": 1 + self.confirmaciones,  # la cifra de tiempos es la menos favorable de todas
            "codigo_adoptado": codigo,
        }
        self.reformas_historicas.append(reforma)
        return {"resultado": "adoptado_y_escrito_en_disco", "reforma": reforma}

    # ---- memoria -----------------------------------------------------------------------------

    def _ejemplos_seguros(self, codigo: str) -> List[str]:
        try:
            return self.ejemplos_previos(codigo)
        except Exception as err:
            logger.warning("No se pudieron recuperar ejemplos previos: %s", err)
            return []

    def _rechazos_recordados(self, nombre: str, original: str) -> List[Tuple[str, str]]:
        """(código, motivo) rechazados en la sesión más reciente sobre esta misma versión de `nombre`."""
        try:
            huella = _huella_texto(original)
            propios = [r for r in self.biblioteca.listar(clase=ClaseMemoria.EPISODICA, categoria=CATEGORIA_INTENTO)
                       if r.metadata.get("funcion") == nombre and r.metadata.get("huella_original") == huella
                       and isinstance(r.metadata.get("rechazos"), list)]
            if not propios:
                return []
            ultimo = max(propios, key=lambda r: float(r.metadata.get("t") or 0))
            return [(str(x["codigo"]), str(x["motivo"])) for x in ultimo.metadata["rechazos"]
                    if isinstance(x, dict) and x.get("codigo")
                    and not _faltaba_un_import(str(x.get("motivo")))][-MAX_RECHAZOS_RECORDADOS:]
        except Exception as err:  # la memoria ayuda, pero nunca debe impedir una reforma
            logger.warning("No se pudieron recuperar los rechazos previos de %s: %s", nombre, err)
            return []

    def _anotar_intento(self, nombre: str, resultado: str, motivo: str,
                        rechazos: Sequence[Tuple[str, str]] = (), original: Optional[str] = None) -> None:
        metadata: Dict[str, Any] = {"funcion": nombre, "resultado": resultado}
        if original is not None and rechazos:
            # Los rechazos (distintos, los más recientes) quedan ligados a ESTA versión de la función: si el código
            # original cambia, dejan de aplicarse.
            unicos: Dict[str, Tuple[str, str]] = {}
            for codigo, porque in rechazos:
                unicos.pop(_huella_ast(codigo), None)
                unicos[_huella_ast(codigo)] = (codigo, porque)
            metadata.update(
                huella_original=_huella_texto(original), t=time.time(),
                rechazos=[{"codigo": c[:MAX_CODIGO_RECORDADO], "motivo": m[:MAX_MOTIVO_RECORDADO]}
                          for c, m in list(unicos.values())[-MAX_RECHAZOS_RECORDADOS:]],
            )
        try:
            self.biblioteca.registrar(
                f"Reforma de {nombre}: {resultado}. {motivo}"[:4000],
                clase=ClaseMemoria.EPISODICA,
                categoria=CATEGORIA_INTENTO,
                metadata=metadata,
            )
            self._pulso("recuerdo_guardado", funcion=nombre, categoria=CATEGORIA_INTENTO, resultado=resultado)
        except Exception as err:
            logger.warning("No se pudo anotar el intento sobre %s: %s", nombre, err)
