"""Datos que el visor enseña: la estructura del código (neuronas y conexiones), el estado de las mentes y sus eventos.

Todo es de solo lectura sobre el proyecto y las mentes. La estructura se cachea y se vuelve a calcular cuando cambia
algún archivo fuente.
"""
from __future__ import annotations

import ast
import hashlib
import json
import random
import sqlite3
import textwrap
import threading
import time
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from mundo_mental import actividad, pulso
from mundo_mental.escaner_ast import EscanerASTIndustrial

MAX_RECUERDOS = 1200
MAX_BITACORA = 80


@dataclass(frozen=True)
class RaizCodigo:
    """Una carpeta de código que se dibuja en el cerebro. `prefijo` distingue sus archivos de los de otras raíces."""
    nombre: str
    raiz: Path
    subdirectorio: str = "."
    prefijo: str = ""
    sin_tests: bool = True  # los tests no son código que se reforme: no se dibujan como neuronas


def _es_de_tests(relativo: str) -> bool:
    return EscanerASTIndustrial.es_archivo_de_tests(relativo)


# Cada clase de sentencia del código suena (brilla) distinto en la neurona: un bucle es un pulso fuerte, una condición
# uno medio, una llamada uno suave... El ritmo de luz de una función es su flujo de control, en el orden del código.
_INTENSIDAD_DE_LUZ = (
    ((ast.For, ast.AsyncFor, ast.While), 15),
    ((ast.Raise,), 14),
    ((ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp), 13),
    ((ast.Return, ast.Yield, ast.YieldFrom), 12),
    ((ast.If, ast.IfExp), 9),
    ((ast.Try, ast.With, ast.AsyncWith), 7),
    ((ast.Call,), 5),
    ((ast.Assign, ast.AugAssign, ast.AnnAssign), 3),
)
PULSOS = 16


def _en_orden(nodo: ast.AST):
    for hijo in ast.iter_child_nodes(nodo):
        yield hijo
        yield from _en_orden(hijo)


def firma_de_luz(fuente: str) -> Dict[str, Any]:
    """Rasgos de una función para dibujar su neurona: su ritmo de luz (16 pulsos de 0 a 15 sacados de la secuencia
    de bucles, condiciones, retornos, llamadas y asignaciones de su cuerpo), parámetros, llamadas y bucles.

    Una función corta deja silencios en el ritmo; una larga se comprime (cada pulso es el más fuerte de su tramo).
    """
    vacia = {"ritmo": [0] * PULSOS, "parametros": 0, "llamadas": 0, "bucles": 0}
    try:
        arbol = ast.parse(textwrap.dedent(fuente))
    except (SyntaxError, ValueError):
        return vacia
    funcion = next((n for n in ast.walk(arbol) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))), None)
    if funcion is None:
        return vacia
    secuencia: List[int] = []
    llamadas = bucles = 0
    for nodo in _en_orden(funcion):
        for tipos, intensidad in _INTENSIDAD_DE_LUZ:
            if isinstance(nodo, tipos):
                secuencia.append(intensidad)
                llamadas += isinstance(nodo, ast.Call)
                bucles += intensidad == 15
                break
    ritmo = [0] * PULSOS
    if secuencia:
        n = len(secuencia)
        for i in range(PULSOS):
            tramo = secuencia[i * n // PULSOS:(i + 1) * n // PULSOS]
            ritmo[i] = max(tramo) if tramo else 0
    a = funcion.args
    nombres = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs] + [x.arg for x in (a.vararg, a.kwarg) if x]
    return {"ritmo": ritmo, "parametros": len([x for x in nombres if x not in ("self", "cls")]),
            "llamadas": llamadas, "bucles": bucles}


@dataclass(frozen=True)
class Mente:
    nombre: str
    ruta: Path


def _leer_json(ruta: Path) -> Any:
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _lineas_jsonl(ruta: Path, ultimas: Optional[int] = None) -> List[Dict[str, Any]]:
    try:
        lineas = ruta.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    if ultimas is not None:
        lineas = lineas[-ultimas:]
    registros = []
    for linea in lineas:
        try:
            dato = json.loads(linea)
        except ValueError:
            continue
        if isinstance(dato, dict):
            registros.append(dato)
    return registros


class FuenteDatos:
    def __init__(self, raices: Sequence[RaizCodigo], mentes: Sequence[Mente]):
        if not raices or not mentes:
            raise ValueError("El visor necesita al menos una raíz de código y una mente")
        self.raices = list(raices)
        self.mentes = list(mentes)
        self._candado = threading.Lock()
        self._estructura: Optional[Dict[str, Any]] = None
        self._firma: Optional[Tuple] = None
        self._ultima_comprobacion = 0.0
        self._fuentes: Dict[str, Path] = {}  # archivo (con prefijo) → ruta real

    # ---- estructura: funciones (neuronas) y grafo de llamadas (conexiones) -------------------

    def _archivos(self, raiz: RaizCodigo) -> List[Path]:
        base = raiz.raiz / raiz.subdirectorio
        if not base.is_dir():
            base = raiz.raiz
        return sorted(
            p for p in base.rglob("*.py")
            if not EscanerASTIndustrial._ignorada(p.relative_to(raiz.raiz))  # noqa: SLF001 - misma regla que el escáner
        )

    def _firma_actual(self) -> Tuple:
        firma = []
        for raiz in self.raices:
            for p in self._archivos(raiz):
                try:
                    st = p.stat()
                except OSError:
                    continue
                firma.append((str(p), st.st_mtime_ns, st.st_size))
        return tuple(firma)

    def estructura(self) -> Dict[str, Any]:
        """Funciones y aristas del grafo de llamadas de todas las raíces. Se recalcula si cambia algún `.py`."""
        with self._candado:
            ahora = time.monotonic()
            if self._estructura is not None and ahora - self._ultima_comprobacion < 4.0:
                return self._estructura
            firma = self._firma_actual()
            self._ultima_comprobacion = ahora
            if self._estructura is None or firma != self._firma:
                revision = (self._estructura or {}).get("revision", 0) + 1
                self._estructura = self._escanear(revision)
                self._firma = firma
            return self._estructura

    def _escanear(self, revision: int) -> Dict[str, Any]:
        funciones: List[Dict[str, Any]] = []
        aristas: List[List[int]] = []
        modulos: List[Dict[str, Any]] = []
        fuentes: Dict[str, Path] = {}
        for raiz in self.raices:
            escaner = EscanerASTIndustrial(raiz.raiz)
            try:
                reportes = escaner.escanear_directorio(raiz.subdirectorio)
            except Exception:  # noqa: BLE001 - un proyecto que no se puede escanear no debe tumbar el visor
                continue
            indice: Dict[str, int] = {}
            for ruta_archivo, reporte in sorted(reportes.items()):
                ruta = Path(ruta_archivo)
                real = ruta if ruta.is_absolute() else raiz.raiz / ruta
                try:
                    relativo = real.resolve().relative_to(raiz.raiz.resolve()).as_posix()
                except ValueError:
                    relativo = ruta.as_posix()
                if raiz.sin_tests and _es_de_tests(relativo):
                    continue
                archivo = raiz.prefijo + relativo
                fuentes[archivo] = real
                modulos.append({"archivo": archivo, "raiz": raiz.nombre, "lineas": reporte.total_lineas,
                                "funciones": len(reporte.funciones)})
                try:
                    lineas_archivo = real.read_text(encoding="utf-8", errors="replace").splitlines()
                except OSError:
                    lineas_archivo = []
                for nombre, m in sorted(reporte.funciones.items(), key=lambda par: par[1].linea_inicio):
                    indice.setdefault(nombre, len(funciones))
                    # Huella del texto de la función: el visor la compara entre revisiones para ver qué cambió.
                    texto = lineas_archivo[m.linea_inicio - 1:m.linea_fin]
                    cuerpo = "\n".join(l.strip() for l in texto)
                    funciones.append({
                        **firma_de_luz("\n".join(texto)),
                        "lineas": max(1, m.linea_fin - m.linea_inicio + 1),
                        "huella": hashlib.sha1(cuerpo.encode("utf-8")).hexdigest()[:12],
                        "id": f"{archivo}::{nombre}",
                        "nombre": nombre,
                        "archivo": archivo,
                        "raiz": raiz.nombre,
                        "linea": m.linea_inicio,
                        "fin": m.linea_fin,
                        "cc": m.complejidad_ciclomatica,
                        "cog": m.complejidad_cognitiva,
                        "pura": not m.efectos,
                        "operable": bool(getattr(m, "operable", not m.efectos)),
                        "efectos": list(m.efectos)[:4],
                        "anti": sorted({a.tipo for a in m.anti_patrones}),
                        "fan_in": m.llamadas_entrantes_fan_in,
                        "riesgo": round(float(m.riesgo_mutacion), 2),
                    })
            vistas = set()
            for origen, info in escaner.grafo_llamadas_global.items():
                i = indice.get(origen)
                if i is None:
                    continue
                for destino in info.get("fan_out", []):
                    j = indice.get(destino)
                    if j is not None and j != i and (i, j) not in vistas:
                        vistas.add((i, j))
                        aristas.append([i, j])
        self._fuentes = fuentes
        return {
            "revision": revision,
            "raices": [{"nombre": r.nombre, "ruta": str(r.raiz)} for r in self.raices],
            "modulos": modulos,
            "funciones": funciones,
            "aristas": aristas,
        }

    def codigo_funcion(self, identificador: str) -> Optional[Dict[str, Any]]:
        """Código fuente de una función de la estructura (por su `id`)."""
        for f in self.estructura()["funciones"]:
            if f["id"] == identificador:
                ruta = self._fuentes.get(f["archivo"])
                if ruta is None:
                    return None
                try:
                    lineas = ruta.read_text(encoding="utf-8", errors="replace").splitlines()
                except OSError:
                    return None
                return {**f, "codigo": "\n".join(lineas[f["linea"] - 1:f["fin"]])}
        return None

    def codigo_de_fondo(self, fragmentos: int = 24, lineas_por_fragmento: int = 14) -> List[str]:
        """Trozos reales del código fuente, al azar, para el fondo del visor."""
        self.estructura()
        rutas = list(self._fuentes.items())
        salida: List[str] = []
        if not rutas:
            return salida
        for _ in range(fragmentos):
            archivo, ruta = random.choice(rutas)
            try:
                lineas = [l.rstrip()[:90] for l in ruta.read_text(encoding="utf-8", errors="replace").splitlines()]
            except OSError:
                continue
            lineas = [l for l in lineas if l.strip()]
            if not lineas:
                continue
            inicio = random.randrange(max(1, len(lineas) - lineas_por_fragmento))
            salida.append(f"# {archivo}\n" + "\n".join(lineas[inicio:inicio + lineas_por_fragmento]))
        return salida

    # ---- estado de las mentes ---------------------------------------------------------------

    def estado(self) -> Dict[str, Any]:
        from mundo_mental.cli import recopilar_estado  # perezoso: la CLI importa medio paquete

        mentes = []
        for mente in self.mentes:
            try:
                resumen = recopilar_estado(self.raices[0].raiz, mente.ruta)
            except Exception as err:  # noqa: BLE001
                resumen = {"error": f"{type(err).__name__}: {err}", "mente": str(mente.ruta), "mente_existe": False}
            resumen["nombre"] = mente.nombre
            resumen["recuerdos"] = self._recuerdos(mente.ruta)
            resumen["bitacora"] = _lineas_jsonl(mente.ruta / "daemon" / "bitacora.jsonl", MAX_BITACORA)
            resumen["alarmas"] = _lineas_jsonl(mente.ruta / "observacion" / "alarmas.jsonl", 20)
            resumen["entrenamiento"] = self._entrenamiento(mente.ruta)
            mentes.append(resumen)
        return {"momento": time.time(), "mentes": mentes}

    @staticmethod
    def _recuerdos(mente: Path) -> List[Dict[str, Any]]:
        base = mente / "memoria" / "biblioteca.sqlite3"
        if not base.is_file():
            return []
        try:
            con = sqlite3.connect(f"{base.as_uri()}?mode=ro", uri=True, timeout=1)
        except sqlite3.Error:
            return []
        try:
            filas = con.execute(
                "SELECT id, clase, categoria, contenido, metadata, relevancia, usos FROM recuerdos "
                "ORDER BY rowid DESC LIMIT ?", (MAX_RECUERDOS,)
            ).fetchall()
        except sqlite3.Error:
            return []
        finally:
            con.close()
        recuerdos = []
        for ident, clase, categoria, contenido, metadata, relevancia, usos in filas:
            try:
                meta = json.loads(metadata) if metadata else {}
            except ValueError:
                meta = {}
            recuerdos.append({
                "id": ident, "clase": clase, "categoria": categoria,
                "funcion": meta.get("funcion") if isinstance(meta, dict) else None,
                "resultado": meta.get("resultado") if isinstance(meta, dict) else None,
                "mejora": meta.get("mejora") if isinstance(meta, dict) else None,
                "relevancia": round(float(relevancia or 0), 3), "usos": usos,
                "texto": (contenido or "")[:400],
            })
        return recuerdos

    @staticmethod
    def _entrenamiento(mente: Path) -> Optional[Dict[str, Any]]:
        filas = _lineas_jsonl(mente / "historial_entrenamiento.jsonl")
        if not filas:
            return None
        por_ronda: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
        por_funcion: Dict[str, List[int]] = defaultdict(list)
        for r in filas:
            por_ronda[int(r.get("ronda", 0))].append(r)
            # 1 = adoptada por velocidad, 2 = adoptada solo por ser más simple sin perder rendimiento, 0 = no.
            adoptada = str(r.get("resultado", "")).startswith(("adoptado", "simulado"))
            simple = str(r.get("motivo") or "").startswith("Menos complejo")
            por_funcion[str(r.get("funcion"))].append((2 if simple else 1) if adoptada else 0)
        rondas = []
        for n in sorted(por_ronda):
            grupo = por_ronda[n]
            rondas.append({
                "ronda": n,
                "adoptadas": sum(str(r.get("resultado", "")).startswith(("adoptado", "simulado")) for r in grupo),
                "total": len(grupo),
                "segundos": round(sum(float(r.get("segundos", 0)) for r in grupo)),
            })
        return {"rondas": rondas, "funciones": dict(por_funcion)}

    # ---- eventos en vivo --------------------------------------------------------------------

    def eventos(self, cursores: Optional[Dict[str, Any]] = None) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """Eventos nuevos de todas las mentes, ordenados por tiempo, y los cursores para la próxima llamada."""
        cursores = cursores if isinstance(cursores, dict) else {}
        todos: List[Dict[str, Any]] = []
        nuevos: Dict[str, Any] = {}
        for mente in self.mentes:
            cursor = cursores.get(mente.nombre)
            eventos, nuevos[mente.nombre] = pulso.leer(mente.ruta, cursor if isinstance(cursor, dict) else None, limite=400)
            for e in eventos:
                e["mente"] = mente.nombre
            todos.extend(eventos)
        todos.sort(key=lambda e: e.get("t", 0))
        return todos, nuevos

    def actividad(self, cursores: Optional[Dict[str, Any]] = None) -> Tuple[List[List[Any]], Dict[str, Any], Dict[str, float]]:
        """Llamadas reales nuevas de todas las mentes, sumadas por (origen, destino), los cursores para la próxima
        llamada y, por mente, el instante de la última línea leída (para saber de quién hay datos frescos)."""
        cursores = cursores if isinstance(cursores, dict) else {}
        suma: Dict[Tuple[str, str], int] = defaultdict(int)
        nuevos: Dict[str, Any] = {}
        ultima: Dict[str, float] = {}
        for mente in self.mentes:
            cursor = cursores.get(mente.nombre)
            # Sin cursor (primera lectura) solo interesa lo reciente: lo viejo ya no está pasando.
            lineas, nuevos[mente.nombre] = actividad.leer(mente.ruta, cursor if isinstance(cursor, dict) else None,
                                                         limite=4 if cursor is None else 200)
            for linea in lineas:
                for registro in linea.get("llamadas") or []:
                    if isinstance(registro, list) and len(registro) == 3:
                        origen, destino, n = registro
                        suma[(str(origen), str(destino))] += int(n)
                ultima[mente.nombre] = max(ultima.get(mente.nombre, 0.0), float(linea.get("t", 0)))
        llamadas = sorted(([o, d, n] for (o, d), n in suma.items()), key=lambda x: -x[2])[:800]
        return llamadas, nuevos, ultima

