"""DaemonEvolutivo: bucle autónomo escanear → triage → reforma → suite → confirmar o revertir → anotar.

- Se detiene si aparece el archivo `<mente>/PARAR` (lo comprueba entre ciclos y durante las pausas; al atenderlo lo
  borra) o con Ctrl+C.
- Presupuesto de intentos por función, persistido en `<mente>/daemon/estado.json` y reiniciado cuando el código de
  la función cambia (huella SHA-256). Bitácora de cada ciclo en `<mente>/daemon/bitacora.jsonl`.
- Candado de instancia única (`<mente>/daemon/candado`): dos daemons no operan a la vez sobre la misma mente.
- `simular=True` hace todo menos escribir en disco.

Uso provisional (el comando `mundo-mental daemon` llega en la Fase 4):
    python -m mundo_mental.daemon --proyecto . --ciclos 5 --simular
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, FrozenSet, List, Optional

from mundo_mental.adopcion import CriterioAdopcion
from mundo_mental import actividad
from mundo_mental.autoridad import Autoridad
from mundo_mental.biblioteca_v3 import BibliotecaV3
from mundo_mental.cirujano_ast import CirujanoAST, ErrorCirugiaAST
from mundo_mental.corazon import Corazon
from mundo_mental.curiosidad import Curiosidad
from mundo_mental.pulso import emitir
from mundo_mental.evaluador import EvaluadorAislado
from mundo_mental.modelos import ModeloCodigo, crear_modelo
from mundo_mental.observacion import Centinela, Guardian
from mundo_mental.tipos import tiempo_iso
from mundo_mental.triage_evolutivo import CandidatoOptimizacion, MotorTriageEvolutivo

logger = logging.getLogger(__name__)


class CandadoOcupado(RuntimeError):
    pass


# Código que decide si un cambio se adopta o que protege los archivos: reformarlo por sí solo sería dejar que el
# sistema reescriba a quien lo vigila. Se excluye por defecto (`--incluir-nucleo` lo permite; `--proteger` añade más).
NUCLEO_PROTEGIDO: FrozenSet[str] = frozenset({
    "evaluador.py", "sondeo.py", "adopcion.py", "curiosidad.py",   # comparación, batería y criterio de adopción
    "autoridad.py", "cirujano_ast.py", "observacion.py",           # transacciones, edición del AST y guardián
    "corazon.py", "daemon.py",                                     # el cirujano y el bucle
})


def comprobar_subdirectorio(raiz_proyecto: Path, subdirectorio: str) -> None:
    """Falla si la carpeta de código no existe: si no, el escáner ampliaría el alcance a todo el proyecto en silencio."""
    if not (Path(raiz_proyecto) / subdirectorio).is_dir():
        raise ValueError(
            f"No existe la carpeta de código '{subdirectorio}' en {Path(raiz_proyecto).resolve()}: indica la correcta "
            "con --subdirectorio (usa '.' para escanear todo el proyecto)."
        )


def _bloquear(archivo: Any) -> None:
    if os.name == "nt":
        import msvcrt

        archivo.seek(0)
        msvcrt.locking(archivo.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(archivo.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def _desbloquear(archivo: Any) -> None:
    if os.name == "nt":
        import msvcrt

        archivo.seek(0)
        msvcrt.locking(archivo.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(archivo.fileno(), fcntl.LOCK_UN)


class CandadoInstancia:
    """Candado del sistema operativo sobre `ruta` (msvcrt en Windows, flock en POSIX).

    El sistema lo suelta solo si el proceso muere, así que no hay candados abandonados que recuperar ni carreras al
    hacerlo. El pid del dueño se anota en `<ruta>.pid`, solo como información para el mensaje de error.
    """

    def __init__(self, ruta: Path):
        self.ruta = Path(ruta)
        self.ruta_pid = self.ruta.with_name(self.ruta.name + ".pid")
        self._archivo: Any = None

    def adquirir(self) -> None:
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        archivo = open(self.ruta, "a+b")
        try:
            _bloquear(archivo)
        except OSError:
            archivo.close()
            try:
                dueno = self.ruta_pid.read_text(encoding="utf-8").strip() or "?"
            except OSError:
                dueno = "?"
            raise CandadoOcupado(f"Otro daemon (pid {dueno}) ya opera sobre esta mente: {self.ruta}") from None
        self._archivo = archivo
        self.ruta_pid.write_text(str(os.getpid()), encoding="utf-8")

    def esta_ocupado(self) -> bool:
        """¿Otro proceso tiene el candado? No crea ni modifica archivos (para el comando `estado`)."""
        if not self.ruta.is_file():
            return False
        try:
            with open(self.ruta, "rb") as archivo:
                _bloquear(archivo)
                _desbloquear(archivo)
        except OSError:
            return True
        return False

    def liberar(self) -> None:
        if self._archivo is not None:
            self.ruta_pid.unlink(missing_ok=True)
            try:
                _desbloquear(self._archivo)
            finally:
                self._archivo.close()
                self._archivo = None

    def __enter__(self) -> "CandadoInstancia":
        self.adquirir()
        return self

    def __exit__(self, *_: object) -> None:
        self.liberar()


@dataclass
class ConfiguracionDaemon:
    max_intentos_por_funcion: int = 3   # reformas fallidas antes de dejar una función (hasta que cambie su código)
    reintentos_por_reforma: int = 3     # propuestas del modelo dentro de una misma reforma
    pausa_s: float = 5.0
    limite_candidatos: int = 20
    simular: bool = False
    tiempo_limite_suite_s: float = 600.0
    taller: bool = False  # reformar con el taller (papeles cortos, crítico, recetas) en vez del prompt único
    hibrido: bool = True   # por defecto: clásico primero y, si no lo logra, el taller (17/18 vs ~16/18 del clásico)
    clasico: bool = False  # solo el prompt único de siempre (para comparar o si se quiere lo mínimo)
    # Archivos (por nombre) que el daemon no toca. Por defecto, el núcleo de seguridad de este mismo paquete.
    protegidos: FrozenSet[str] = NUCLEO_PROTEGIDO


class DaemonEvolutivo:
    def __init__(
        self,
        raiz_proyecto: str | Path,
        raiz_mente: Optional[str | Path] = None,
        modelo: Optional[ModeloCodigo] = None,
        directorio_tests: Optional[str | Path] = None,
        config: Optional[ConfiguracionDaemon] = None,
        subdirectorio: str = "mundo_mental",
        evaluador: Optional[EvaluadorAislado] = None,
        criterio: Optional[CriterioAdopcion] = None,
    ):
        self.raiz_proyecto = Path(raiz_proyecto).resolve()
        comprobar_subdirectorio(self.raiz_proyecto, subdirectorio)
        self.raiz_mente = Path(raiz_mente).resolve() if raiz_mente else self.raiz_proyecto / ".mente"
        self.directorio_tests = Path(directorio_tests).resolve() if directorio_tests else None
        self.config = config or ConfiguracionDaemon()

        guardian = Guardian(self.raiz_mente)
        autoridad = Autoridad(self.raiz_mente, Centinela(guardian.buzon), guardian)
        self.biblioteca = BibliotecaV3.en_raiz(self.raiz_mente)
        self.corazon = Corazon(
            autoridad,
            modelo or crear_modelo(self.raiz_mente, raiz_proyecto=self.raiz_proyecto),
            Curiosidad(self.raiz_mente, guardian.buzon),
            biblioteca=self.biblioteca,
            evaluador=evaluador,
            criterio=criterio,
        )
        self.corazon.tiempo_limite_suite_s = self.config.tiempo_limite_suite_s
        self.corazon.modo = ("taller" if self.config.taller else "clasico" if self.config.clasico or not self.config.hibrido
                             else "hibrido")
        self.triage = MotorTriageEvolutivo(self.raiz_proyecto, subdirectorio)

        self.dir_daemon = self.raiz_mente / "daemon"
        self.dir_daemon.mkdir(parents=True, exist_ok=True)
        self.archivo_estado = self.dir_daemon / "estado.json"
        self.archivo_bitacora = self.dir_daemon / "bitacora.jsonl"
        self.archivo_parar = self.raiz_mente / "PARAR"
        self.candado = CandadoInstancia(self.dir_daemon / "candado")
        self._simuladas: set[str] = set()  # funciones ya simuladas en esta ejecución (no se persiste)

    # ---- control -----------------------------------------------------------------------------

    def _pulso(self, tipo: str, **datos: Any) -> None:
        """Evento en vivo para el visor (ver `mundo_mental.pulso`). Nunca lanza."""
        emitir(self.raiz_mente, tipo, **datos)

    def parar_solicitado(self) -> bool:
        return self.archivo_parar.exists()

    def _atender_parar(self) -> bool:
        """Si hay `PARAR`, lo consume (lo borra) y devuelve True: la próxima ejecución arranca con normalidad."""
        if not self.parar_solicitado():
            return False
        self.archivo_parar.unlink(missing_ok=True)
        logger.info("Archivo PARAR atendido y eliminado.")
        return True

    def ejecutar(self, max_ciclos: Optional[int] = None) -> List[Dict[str, Any]]:
        """Corre ciclos hasta `max_ciclos`, `PARAR`, Ctrl+C o que no quede nada que intentar."""
        informes: List[Dict[str, Any]] = []
        with self.candado:
            self._pulso("daemon_inicio", proyecto=str(self.raiz_proyecto), simular=self.config.simular, max_ciclos=max_ciclos)
            try:
                while max_ciclos is None or len(informes) < max_ciclos:
                    informe = self.ciclo()
                    informes.append(informe)
                    if informe["estado"] in ("detenido", "sin_candidatos"):
                        break
                    if max_ciclos is None or len(informes) < max_ciclos:
                        self._pulso("daemon_pausa", segundos=self.config.pausa_s)
                        if self._esperar(self.config.pausa_s):
                            informes.append(self._anotar({"estado": "detenido", "motivo": "Archivo PARAR"}))
                            break
            except KeyboardInterrupt:
                informes.append(self._anotar({"estado": "detenido", "motivo": "Interrumpido con Ctrl+C"}))
            self._pulso("daemon_fin", ciclos=len(informes), ultimo=informes[-1].get("estado") if informes else None)
        return informes

    def _esperar(self, segundos: float) -> bool:
        """Pausa interrumpible: True si durante la espera apareció PARAR."""
        limite = time.monotonic() + segundos
        while time.monotonic() < limite:
            if self._atender_parar():
                return True
            time.sleep(min(0.2, max(0.0, limite - time.monotonic())))
        return self._atender_parar()

    # ---- un ciclo ----------------------------------------------------------------------------

    def ciclo(self) -> Dict[str, Any]:
        if self._atender_parar():
            return self._anotar({"estado": "detenido", "motivo": "Archivo PARAR"})

        estado = self._cargar_estado()
        self._pulso("escaneo_inicio", proyecto=str(self.raiz_proyecto))
        candidatos = self.triage.compilar_candidatos(limite_candidatos=self.config.limite_candidatos)
        self._pulso("escaneo", candidatos=len(candidatos), mejores=[c.funcion for c in candidatos[:5]])
        elegido = self._elegir(candidatos, estado)
        if elegido is None:
            return self._anotar({"estado": "sin_candidatos", "motivo": "Todas las funciones operables agotaron su presupuesto."})
        candidato, clave, registro = elegido
        self._pulso("candidato_elegido", funcion=candidato.funcion, archivo=candidato.archivo,
                    puntuacion=round(candidato.puntuacion_triage, 2), motivo=candidato.motivo_prioridad)

        resultado = self.reformar(candidato)

        if self.config.simular:
            # Simular no gasta el presupuesto real, pero dentro de esta ejecución cada función se prueba una sola vez
            # (si no, todos los ciclos repetirían la misma).
            self._simuladas.add(clave)
        else:
            registro["intentos"] += 1
            registro["resultados"].append({"momento": tiempo_iso(), "resultado": resultado["resultado"]})
            if resultado["resultado"] == "adoptado_y_escrito_en_disco":
                registro = self._registro_tras_adopcion(candidato, registro)
            estado[clave] = registro
            self._guardar_estado(estado)

        motivo = resultado.get("motivo") or resultado.get("reforma", {}).get("motivo_adopcion", "")
        return self._anotar({
            "estado": "reforma",
            "funcion": candidato.funcion,
            "archivo": candidato.archivo,
            "resultado": resultado["resultado"],
            "motivo": motivo,
            "intento": registro["intentos"],
            # Lo que se propone (en simulación, lo único que hay que revisar): la función completa del candidato.
            **({"codigo": resultado["codigo"]} if resultado.get("codigo") else {}),
        })

    def _registro_tras_adopcion(self, candidato: CandidatoOptimizacion, registro: Dict[str, Any]) -> Dict[str, Any]:
        """El código adoptado cambia la huella de la función: se marca como ya optimizado (presupuesto agotado) para
        no gastar llamadas al modelo en reformar de nuevo lo que acaba de reformarse. Si el código vuelve a cambiar,
        recupera su presupuesto."""
        try:
            fuente = (self.raiz_proyecto / candidato.archivo).read_text(encoding="utf-8")
            nuevo = CirujanoAST.extraer_codigo_funcion(fuente, candidato.funcion)
        except (OSError, ValueError, ErrorCirugiaAST):
            return registro
        return {
            "huella": hashlib.sha256(nuevo.encode("utf-8")).hexdigest(),
            "intentos": self.config.max_intentos_por_funcion,
            "resultados": registro["resultados"],
            "optimizada": True,
        }

    def evolucionar_candidato(self, candidato: CandidatoOptimizacion) -> Dict[str, Any]:
        """Reforma manual de un candidato (comando `evolucionar`): toma el candado y anota en la bitácora.

        No gasta el presupuesto automático de la función. Lanza `CandadoOcupado` si hay otro daemon operando.
        """
        with self.candado:
            resultado = self.reformar(candidato)
        self._anotar({
            "estado": "reforma_manual",
            "funcion": candidato.funcion,
            "archivo": candidato.archivo,
            "resultado": resultado["resultado"],
            "motivo": resultado.get("motivo") or resultado.get("reforma", {}).get("motivo_adopcion", ""),
        })
        return resultado

    def reformar(self, candidato: CandidatoOptimizacion) -> Dict[str, Any]:
        """Una reforma de `candidato`, sin presupuesto ni bitácora. No lanza: un error vuelve como resultado `error`."""
        orden = self.triage.emitir_orden_de_trabajo_formal(candidato)
        logger.info("Reformando %s (%s)", candidato.funcion, candidato.motivo_prioridad)
        # Entradas reales (muestras de llamadas de verdad, ver `actividad`): la batería y la medición incluyen el uso
        # real, no solo entradas sintéticas.
        reales = actividad.entradas_reales(self.raiz_mente, candidato.archivo, candidato.funcion)
        if reales:
            logger.info("%d entradas reales registradas para %s", len(reales), candidato.funcion)
        try:
            return self.corazon.ejecutar_reforma_fisica(
                self.raiz_proyecto / candidato.archivo,
                orden,
                reales,
                directorio_tests=self.directorio_tests,
                max_reintentos=self.config.reintentos_por_reforma,
                simular=self.config.simular,
                raiz_proyecto=self.raiz_proyecto,
            )
        except Exception as err:  # Corazon ya revirtió la transacción física antes de relanzar
            logger.exception("La reforma de %s falló", candidato.funcion)
            return {"resultado": "error", "motivo": f"{type(err).__name__}: {err}"}

    def _elegir(self, candidatos: List[CandidatoOptimizacion], estado: Dict[str, Any]):
        for candidato in candidatos:
            clave = f"{candidato.archivo}::{candidato.funcion}"
            if clave in self._simuladas or Path(candidato.archivo).name in self.config.protegidos:
                continue
            huella = hashlib.sha256(candidato.codigo_fuente.encode("utf-8")).hexdigest()
            registro = estado.get(clave)
            if registro is None or registro.get("huella") != huella:
                registro = {"huella": huella, "intentos": 0, "resultados": []}  # código nuevo: presupuesto nuevo
            if registro["intentos"] < self.config.max_intentos_por_funcion:
                return candidato, clave, registro
        return None

    # ---- persistencia ------------------------------------------------------------------------

    def _cargar_estado(self) -> Dict[str, Any]:
        if not self.archivo_estado.is_file():
            return {}
        try:
            datos = json.loads(self.archivo_estado.read_text(encoding="utf-8"))
            return datos if isinstance(datos, dict) else {}
        except (OSError, ValueError):
            destino = CirujanoAST.apartar_archivo_corrupto(self.archivo_estado)
            logger.error("Estado del daemon ilegible; apartado en %s", destino)
            return {}

    def _guardar_estado(self, estado: Dict[str, Any]) -> None:
        CirujanoAST.escribir_archivo_atomico(self.archivo_estado, json.dumps(estado, ensure_ascii=False, indent=2))

    def _anotar(self, informe: Dict[str, Any]) -> Dict[str, Any]:
        informe = {"momento": tiempo_iso(), "simulacion": self.config.simular, **informe}
        with self.archivo_bitacora.open("a", encoding="utf-8") as f:
            f.write(json.dumps(informe, ensure_ascii=False) + "\n")
        return informe


def agregar_argumentos(parser: argparse.ArgumentParser) -> None:
    """Opciones comunes al daemon y a los comandos `mundo-mental daemon` / `evolucionar`."""
    parser.add_argument("--proyecto", default=".", help="Raíz del proyecto a optimizar")
    parser.add_argument("--subdirectorio", default="mundo_mental", help="Carpeta del código dentro del proyecto")
    parser.add_argument("--mente", default=None, help="Carpeta de estado (por defecto <proyecto>/.mente)")
    parser.add_argument("--tests", default=None, help="Carpeta de tests del proyecto (por defecto <proyecto>/tests)")
    parser.add_argument("--intentos", type=int, default=3, help="Reformas fallidas por función antes de dejarla")
    parser.add_argument("--simular", action="store_true", help="Hace todo menos escribir en disco")
    parser.add_argument("--proteger", action="append", default=[], metavar="ARCHIVO",
                        help="Nombre de un archivo que no se debe tocar (repetible)")
    parser.add_argument("--incluir-nucleo", action="store_true",
                        help="Permite reformar el núcleo de seguridad de Mundo Mental (evaluador, autoridad, corazón...)")
    parser.add_argument("--hibrido", action="store_true",
                        help="Camino clásico primero y, si no lo logra, el taller (es el modo por defecto)")
    parser.add_argument("--clasico", action="store_true",
                        help="Solo el camino clásico (un prompt por intento), sin caer al taller")
    parser.add_argument("--taller", action="store_true",
                        help="Reforma con el taller: papeles cortos, recetas y un crítico que solo puntúa con entradas "
                             "ejecutables (ver VISION.md)")


def construir_desde_args(args: argparse.Namespace, pausa_s: float = 5.0) -> DaemonEvolutivo:
    proyecto = Path(args.proyecto).resolve()
    tests = Path(args.tests) if args.tests else (proyecto / "tests" if (proyecto / "tests").is_dir() else None)
    protegidos = frozenset(args.proteger) | (frozenset() if args.incluir_nucleo else NUCLEO_PROTEGIDO)
    config = ConfiguracionDaemon(max_intentos_por_funcion=args.intentos, pausa_s=pausa_s, simular=args.simular, protegidos=protegidos,
                                 taller=getattr(args, "taller", False), clasico=getattr(args, "clasico", False))
    return DaemonEvolutivo(proyecto, args.mente, directorio_tests=tests, config=config, subdirectorio=args.subdirectorio)


def ejecutar_desde_args(args: argparse.Namespace) -> int:
    try:
        daemon = construir_desde_args(args, pausa_s=args.pausa)
        informes = daemon.ejecutar(args.ciclos)
    except CandadoOcupado as err:
        print(err, file=sys.stderr)
        return 2
    for informe in informes:
        print(json.dumps(informe, ensure_ascii=False))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Daemon evolutivo de Mundo Mental (reforma funciones puras).")
    agregar_argumentos(parser)
    parser.add_argument("--ciclos", type=int, default=None, help="Número máximo de ciclos (por defecto, sin límite)")
    parser.add_argument("--pausa", type=float, default=5.0, help="Segundos entre ciclos")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    return ejecutar_desde_args(args)


if __name__ == "__main__":
    sys.exit(main())
