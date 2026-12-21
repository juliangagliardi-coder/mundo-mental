"""Autoridad 2.0: Transacciones reversibles a bajo nivel, libro de auditoría y rollback físico garantizado."""
from __future__ import annotations

import json
import logging
import os
import shutil
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from mundo_mental.cirujano_ast import CirujanoAST
from mundo_mental.observacion import Centinela, Guardian
from mundo_mental.tipos import tiempo_iso

logger = logging.getLogger(__name__)


@dataclass
class EntradaTransaccionFisica:
    id_transaccion: str
    actor: str
    archivo_objetivo: str
    sha256_previo: str
    sha256_posterior: Optional[str]
    ruta_respaldo: str
    momento_inicio: str = field(default_factory=tiempo_iso)
    momento_fin: Optional[str] = None
    estado: str = "iniciada"
    motivo_reversion: Optional[str] = None
    pid: int = 0  # proceso que abrió la transacción; 0 en registros antiguos (se consideran abandonados)


def _proceso_vivo(pid: int) -> bool:
    """True si hay un proceso en ejecución con ese pid (nunca usa os.kill: en Windows mataría el proceso)."""
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return ctypes.get_last_error() == 5  # acceso denegado: existe pero es de otro usuario
        try:
            codigo = ctypes.c_ulong()
            return bool(kernel32.GetExitCodeProcess(handle, ctypes.byref(codigo))) and codigo.value == 259
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class Autoridad:
    ZONAS_PROTEGIDAS = {"constitucional", "identidad"}

    def __init__(self, raiz: str | Path, centinela: Centinela, guardian: Guardian, max_respaldos: int = 20):
        """`max_respaldos`: cuántos `.bak` conservar (los de transacciones activas nunca se podan).

        Al construirse, revierte las transacciones físicas que quedaron en estado `iniciada`
        (el proceso murió a mitad de una cirugía). Se omiten las de procesos que siguen vivos
        (otra instancia o proceso sobre la misma raíz); un pid reutilizado por otro proceso las
        dejaría sin recuperar hasta el siguiente arranque.
        """
        self.raiz = Path(raiz)
        self.centinela = centinela
        self.guardian = guardian
        self.max_respaldos = max_respaldos

        self.dir_autoridad = self.raiz / "autoridad"
        self.dir_respaldos = self.dir_autoridad / "respaldos"
        self.registro_ruta = self.dir_autoridad / "registro.jsonl"
        self.registro_transacciones = self.dir_autoridad / "transacciones_fisicas.jsonl"

        self.dir_respaldos.mkdir(parents=True, exist_ok=True)
        self.transacciones_activas: Dict[str, EntradaTransaccionFisica] = {}
        self.transacciones_recuperadas: List[str] = []
        self._recuperar_transacciones_pendientes()

    def _recuperar_transacciones_pendientes(self) -> None:
        """Lee el libro de transacciones y revierte las que su último estado sigue siendo `iniciada`."""
        if not self.registro_transacciones.is_file():
            return
        ultimas: Dict[str, Dict[str, Any]] = {}
        contenido = self.registro_transacciones.read_text(encoding="utf-8")
        for linea in contenido.splitlines():
            linea = linea.strip()
            if not linea:
                continue
            try:
                reg = json.loads(linea)
            except json.JSONDecodeError:
                continue  # línea truncada por un cierre abrupto
            if isinstance(reg, dict) and "id_transaccion" in reg:
                ultimas[reg["id_transaccion"]] = reg
        if contenido and not contenido.endswith("\n"):
            # Una línea cortada sin salto final se pegaría al siguiente registro y lo corrompería.
            with self.registro_transacciones.open("a", encoding="utf-8") as f:
                f.write("\n")

        # De la más reciente a la más antigua: el respaldo de la última transacción puede contener la cirugía
        # a medias de la anterior, así que el original (el más antiguo) debe restaurarse al final.
        for reg in reversed(list(ultimas.values())):
            if reg.get("estado") != "iniciada":
                continue
            try:
                tx = EntradaTransaccionFisica(**reg)
            except TypeError:
                logger.error("Registro de transacción ilegible, se omite: %s", reg.get("id_transaccion"))
                continue
            if _proceso_vivo(tx.pid):
                continue  # su dueño sigue trabajando (otra instancia o proceso): no es una transacción abandonada
            self._revertir_por_recuperacion(tx)

    def _revertir_por_recuperacion(self, tx: EntradaTransaccionFisica) -> None:
        ruta_archivo = Path(tx.archivo_objetivo)
        ruta_respaldo = Path(tx.ruta_respaldo)
        try:
            if not ruta_respaldo.is_file():
                raise FileNotFoundError(f"el respaldo {ruta_respaldo} no existe")
            shutil.copy2(ruta_respaldo, ruta_archivo)
            if CirujanoAST.calcular_sha256(ruta_archivo) != tx.sha256_previo:
                raise IOError("SHA-256 tras restaurar no coincide con el previo")
            tx.estado = "revertida"
            tx.motivo_reversion = "recuperacion_tras_cierre_anomalo"
            self.transacciones_recuperadas.append(tx.id_transaccion)
        except Exception as err:
            tx.estado = "fallida"
            tx.motivo_reversion = f"recuperacion_fallida: {err}"
            logger.error("No se pudo recuperar la transacción %s: %s", tx.id_transaccion, err)
        tx.momento_fin = tiempo_iso()
        self._registrar_transaccion_disco(tx)

    def _podar_respaldos(self) -> None:
        """Conserva solo los `max_respaldos` respaldos más recientes (más los de transacciones activas)."""
        activos = {Path(t.ruta_respaldo).name for t in self.transacciones_activas.values()}
        # Los nombres nuevos empiezan con time_ns relleno a 20 dígitos (orden alfabético = cronológico);
        # los de formato antiguo (`tx_*.bak`) son anteriores a todos ellos y se podan primero.
        candidatos = sorted(
            (p for p in self.dir_respaldos.glob("*.bak") if p.name not in activos),
            key=lambda p: (p.name[:20].isdigit(), p.name),
        )
        for p in candidatos[: max(0, len(candidatos) - self.max_respaldos)]:
            p.unlink(missing_ok=True)

    def actuar(
        self,
        actor: str,
        zona: str,
        operacion: str,
        hacer: Callable[[], Any],
        deshacer: Callable[[], Any],
        metadatos: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        if zona in self.guardian.zonas_congeladas:
            resultado = {"resultado": "bloqueado_zona_congelada", "actor": actor, "zona": zona}
            self._registrar(operacion, resultado)
            return resultado

        if zona in self.ZONAS_PROTEGIDAS and actor != "constitucion":
            resultado = {"resultado": "rechazado_zona_protegida", "actor": actor, "zona": zona}
            self._registrar(operacion, resultado)
            return resultado

        try:
            valor = hacer()
            resultado = {
                "resultado": "exito",
                "actor": actor,
                "zona": zona,
                "operacion": operacion,
                "salida": str(valor)[:200]
            }
            self._registrar(operacion, resultado)
            return resultado
        except Exception as err:
            error_reversa = None
            try:
                deshacer()
            except Exception as rev_err:
                error_reversa = str(rev_err)

            resultado = {
                "resultado": "fallo_y_revertido",
                "actor": actor,
                "zona": zona,
                "operacion": operacion,
                "error": str(err),
                "error_reversa": error_reversa
            }
            self._registrar(operacion, resultado)
            return resultado

    def iniciar_transaccion_fisica(self, actor: str, ruta_archivo: Path) -> EntradaTransaccionFisica:
        ruta_archivo = Path(ruta_archivo).resolve()
        if not ruta_archivo.is_file():
            raise FileNotFoundError(f"No se puede iniciar transacción sobre archivo inexistente: {ruta_archivo}")

        sha_previo = CirujanoAST.calcular_sha256(ruta_archivo)
        id_tx = f"tx_{ruta_archivo.stem}_{int(os.getpid())}_{int(time.time()*1000)}_{uuid.uuid4().hex[:8]}"

        ruta_respaldo = self.dir_respaldos / f"{time.time_ns():020d}_{uuid.uuid4().hex[:6]}_{ruta_archivo.name}.bak"
        shutil.copy2(ruta_archivo, ruta_respaldo)

        tx = EntradaTransaccionFisica(
            id_transaccion=id_tx,
            actor=actor,
            archivo_objetivo=str(ruta_archivo),
            sha256_previo=sha_previo,
            sha256_posterior=None,
            ruta_respaldo=str(ruta_respaldo),
            estado="iniciada",
            pid=os.getpid(),
        )
        self.transacciones_activas[id_tx] = tx
        self._registrar_transaccion_disco(tx)
        self._podar_respaldos()
        return tx

    def confirmar_transaccion_fisica(self, id_tx: str) -> Dict[str, Any]:
        tx = self.transacciones_activas.get(id_tx)
        if not tx:
            raise KeyError(f"Transacción '{id_tx}' no encontrada.")

        ruta_archivo = Path(tx.archivo_objetivo)
        tx.sha256_posterior = CirujanoAST.calcular_sha256(ruta_archivo)
        tx.momento_fin = tiempo_iso()
        tx.estado = "confirmada"

        self._registrar_transaccion_disco(tx)
        del self.transacciones_activas[id_tx]
        self._podar_respaldos()
        return asdict(tx)

    def revertir_transaccion_fisica(self, id_tx: str, motivo: str) -> Dict[str, Any]:
        tx = self.transacciones_activas.get(id_tx)
        if not tx:
            raise KeyError(f"Transacción '{id_tx}' no encontrada.")

        ruta_archivo = Path(tx.archivo_objetivo)
        ruta_respaldo = Path(tx.ruta_respaldo)

        if not ruta_respaldo.is_file():
            tx.estado = "fallida"
            tx.motivo_reversion = f"Fallo catastrófico: el archivo de respaldo {ruta_respaldo} no existe."
            self._registrar_transaccion_disco(tx)
            raise FileNotFoundError(tx.motivo_reversion)

        shutil.copy2(ruta_respaldo, ruta_archivo)

        sha_restaurado = CirujanoAST.calcular_sha256(ruta_archivo)
        if sha_restaurado != tx.sha256_previo:
            tx.estado = "fallida"
            tx.motivo_reversion = "Corrupción durante la reversión: SHA-256 no coincide."
            self._registrar_transaccion_disco(tx)
            raise IOError(tx.motivo_reversion)

        tx.momento_fin = tiempo_iso()
        tx.estado = "revertida"
        tx.motivo_reversion = motivo

        self._registrar_transaccion_disco(tx)
        del self.transacciones_activas[id_tx]
        return asdict(tx)

    def _registrar(self, operacion: str, payload: Dict[str, Any]) -> None:
        entrada = {"momento": tiempo_iso(), "operacion": operacion, **payload}
        with self.registro_ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entrada, ensure_ascii=False) + "\n")

    def _registrar_transaccion_disco(self, tx: EntradaTransaccionFisica) -> None:
        with self.registro_transacciones.open("a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(tx), ensure_ascii=False) + "\n")
