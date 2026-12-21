"""Memoria local de Mundo Mental. Python >= 3.10 y NumPy >= 1.24.

LSH ofrece búsqueda aproximada; exacta=True habilita k-NN exhaustivo.
WAL/NORMAL mantiene consistencia y protege frente a concurrencia.
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import re
import sqlite3
import struct
import threading
import uuid
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from enum import Enum
from functools import lru_cache
from pathlib import Path
from typing import Any, TypeVar

import numpy as np
from numpy.typing import ArrayLike, NDArray

Vector = NDArray[np.float32]
T = TypeVar("T")

_CERO = "0" * 64
_HEX = re.compile(r"^[0-9a-f]{64}$")
_PALABRAS = re.compile(r"[^\W\d]\w*", re.UNICODE)
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_MAX_BYTES = 2_000_000


class ErrorBiblioteca(RuntimeError):
    pass


class ErrorIntegridad(ErrorBiblioteca):
    pass


class ErrorBloqueo(ErrorBiblioteca):
    pass


class BibliotecaCerrada(ErrorBiblioteca):
    pass


class ClaseMemoria(str, Enum):
    EPISODICA = "episodica"
    SEMANTICA = "semantica"
    PROCEDIMENTAL = "procedimental"


class NivelDetalle(str, Enum):
    DETALLADO = "detallado"
    RESUMIDO = "resumido"
    HUELLA = "huella"


def _json(valor: Any) -> str:
    return json.dumps(
        valor,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )


def sha256(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _texto(valor: str, nombre: str, limite: int = _MAX_BYTES) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{nombre} debe ser texto no vacío")
    if len(valor.encode("utf-8")) > limite:
        raise ValueError(f"{nombre} excede {limite} bytes")
    return valor


def _entero(valor: int, nombre: str, minimo: int, maximo: int) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"{nombre} debe ser entero")
    if not minimo <= valor <= maximo:
        raise ValueError(f"{nombre} fuera de rango [{minimo}, {maximo}]")
    return valor


def _real(valor: float, nombre: str, minimo: float, maximo: float) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValueError(f"{nombre} debe ser numérico")
    resultado = float(valor)
    if not math.isfinite(resultado) or not minimo <= resultado <= maximo:
        raise ValueError(f"{nombre} fuera de rango [{minimo}, {maximo}]")
    return resultado


def _huella(valor: str) -> str:
    if not isinstance(valor, str) or _HEX.fullmatch(valor) is None:
        raise ValueError("Huella SHA-256 hexadecimal no válida")
    return valor


def _normalizar(datos: ArrayLike, dimension: int) -> Vector:
    try:
        a = np.asarray(datos, dtype=np.float64)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Vector no numérico") from exc

    if a.shape != (dimension,) or not np.isfinite(a).all():
        raise ValueError("Forma de vector incorrecta o valores no finitos")

    escala = float(np.max(np.abs(a)))
    if escala == 0.0:
        raise ValueError("El coseno del vector nulo no está definido")

    a = a / escala
    a /= math.sqrt(float(np.dot(a, a)))
    return np.ascontiguousarray(a, dtype=np.float32)


def codificar_vector(vector: ArrayLike) -> bytes:
    a = np.asarray(vector, dtype=np.float32)
    if a.ndim != 1 or not 1 <= a.size <= 16384 or not np.isfinite(a).all():
        raise ValueError("Vector inválido para serialización")

    indices = np.flatnonzero(a).astype("<u4")
    valores = a[indices].astype("<f4")

    cuerpo = struct.pack("<4sII", b"MMV3", a.size, indices.size)
    cuerpo += indices.tobytes() + valores.tobytes()
    return bytes(cuerpo) + hashlib.sha256(cuerpo).digest()


def decodificar_vector(blob: bytes, dimension: int) -> Vector:
    _entero(dimension, "dimension", 1, 16384)
    if not isinstance(blob, bytes) or len(blob) < 44:
        raise ErrorIntegridad("BLOB vectorial incompleto")

    cuerpo, sello = blob[:-32], blob[-32:]
    if hashlib.sha256(cuerpo).digest() != sello:
        raise ErrorIntegridad("BLOB vectorial alterado")

    magia, d, n = struct.unpack("<4sII", cuerpo[:12])
    if magia != b"MMV3" or d != dimension or n > d or len(cuerpo) != 12 + 8 * n:
        raise ErrorIntegridad("Cabecera vectorial inválida")

    indices = np.frombuffer(cuerpo, dtype="<u4", count=n, offset=12)
    valores = np.frombuffer(cuerpo, dtype="<f4", count=n, offset=12 + 4 * n)

    if n and (int(indices[-1]) >= d or np.any(indices[1:] <= indices[:-1])):
        raise ErrorIntegridad("Índices dispersos inválidos")

    resultado = np.zeros(d, dtype=np.float32)
    resultado[indices] = valores
    return resultado


@dataclass(frozen=True)
class Configuracion:
    dimension: int = 256
    tablas: int = 8
    bits: int = 12
    semilla: int = 2026
    max_candidatos: int = 2048
    ngrama_maximo: int = 3
    peso_lexico: float = 0.6
    k1: float = 1.5
    b: float = 0.75

    def __post_init__(self) -> None:
        _entero(self.dimension, "dimension", 32, 16384)
        if self.dimension % 2:
            raise ValueError("dimension debe ser par")
        _entero(self.tablas, "tablas", 1, 64)
        _entero(self.bits, "bits", 1, 24)
        _entero(self.semilla, "semilla", 0, 2**32 - 1)
        _entero(self.max_candidatos, "max_candidatos", 1, 1_000_000)
        _entero(self.ngrama_maximo, "ngrama_maximo", 1, 5)
        _real(self.peso_lexico, "peso_lexico", 0.01, 0.99)
        _real(self.k1, "k1", 0.01, 10.0)
        _real(self.b, "b", 0.0, 1.0)


@lru_cache(maxsize=65536)
def _cubeta(termino: str, dimension: int) -> tuple[int, float]:
    digest = hashlib.blake2b(termino.encode("utf-8"), digest_size=8, person=b"MM-LEX-V3").digest()
    valor = int.from_bytes(digest, "little")
    posicion = (valor >> 1) % dimension
    signo = 1.0 if valor & 1 else -1.0
    return posicion, signo


class EmbeddingsHibridos:
    def __init__(self, configuracion: Configuracion = Configuracion()) -> None:
        self.configuracion = configuracion
        self.documentos = 0
        self.longitud_media = 1.0
        self.frecuencias: dict[str, int] = {}

    def extraer(self, codigo: str) -> Counter[str]:
        _texto(codigo, "codigo")
        identificadores: list[str] = []
        estructura: list[str] = []

        try:
            arbol = ast.parse(codigo)
        except SyntaxError:
            identificadores.extend(_PALABRAS.findall(codigo))
        except (RecursionError, MemoryError) as exc:
            raise ValueError("Código demasiado complejo") from exc
        else:
            pila: list[tuple[ast.AST, bool]] = [(arbol, False)]
            while pila:
                nodo, salida = pila.pop()
                if salida:
                    estructura.append("/")
                    continue
                estructura.append(type(nodo).__name__)
                pila.append((nodo, True))
                hijos = list(ast.iter_child_nodes(nodo))
                pila.extend((hijo, False) for hijo in reversed(hijos))
                if isinstance(nodo, ast.Name):
                    identificadores.append(nodo.id)
                elif isinstance(nodo, ast.arg):
                    identificadores.append(nodo.arg)
                elif isinstance(nodo, ast.Attribute):
                    identificadores.append(nodo.attr)
                elif isinstance(nodo, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    identificadores.append(nodo.name)

        resultado: Counter[str] = Counter()
        for identificador in identificadores:
            normalizado = _CAMEL.sub("_", identificador)
            for palabra in _PALABRAS.findall(normalizado):
                for parte in palabra.split("_"):
                    if parte:
                        resultado["L:" + parte.casefold()] += 1

        for n in range(1, self.configuracion.ngrama_maximo + 1):
            for i in range(len(estructura) - n + 1):
                termino = "A:" + ":".join(estructura[i : i + n])
                resultado[termino] += 1

        if not resultado:
            resultado["A:TextoSinIdentificadores"] = 1
        return resultado

    def ajustar(self, corpus: Iterable[str]) -> EmbeddingsHibridos:
        df: Counter[str] = Counter()
        total = 0
        documentos = 0
        for codigo in corpus:
            terminos = self.extraer(codigo)
            df.update(terminos.keys())
            total += sum(f for t, f in terminos.items() if t.startswith("L:"))
            documentos += 1
        self.documentos = documentos
        self.longitud_media = max(1.0, total / max(1, documentos))
        self.frecuencias = dict(df)
        return self

    def transformar(self, codigo: str) -> Vector:
        terminos = self.extraer(codigo)
        c = self.configuracion
        mitad = c.dimension // 2
        resultado = np.zeros(c.dimension, dtype=np.float64)
        longitud = sum(f for t, f in terminos.items() if t.startswith("L:"))

        for termino, frecuencia in terminos.items():
            df = self.frecuencias.get(termino, 0)
            if termino.startswith("L:"):
                idf = math.log1p((self.documentos - df + 0.5) / (df + 0.5))
                denominador = frecuencia + c.k1 * (1 - c.b + c.b * longitud / self.longitud_media)
                peso = idf * frecuencia * (c.k1 + 1) / denominador
                desplazamiento = 0
            else:
                idf = 1 + math.log((1 + self.documentos) / (1 + df))
                peso = (1 + math.log(frecuencia)) * idf
                desplazamiento = mitad

            posicion, signo = _cubeta(termino, mitad)
            resultado[desplazamiento + posicion] += signo * peso

        for inicio, peso in ((0, c.peso_lexico), (mitad, 1 - c.peso_lexico)):
            bloque = resultado[inicio : inicio + mitad]
            norma = float(np.linalg.norm(bloque))
            if norma:
                bloque *= math.sqrt(peso) / norma

        return _normalizar(resultado, c.dimension)

    def serializar(self) -> str:
        return _json({"configuracion": asdict(self.configuracion), "documentos": self.documentos, "media": self.longitud_media, "df": self.frecuencias})

    @classmethod
    def deserializar(cls, estado: str) -> EmbeddingsHibridos:
        try:
            datos = json.loads(estado)
            instancia = cls(Configuracion(**datos["configuracion"]))
            instancia.documentos = _entero(datos["documentos"], "documentos", 0, 2**63 - 1)
            instancia.longitud_media = _real(datos["media"], "media", 1.0, float(2**63 - 1))
            instancia.frecuencias = {k: _entero(v, "df", 1, instancia.documentos) for k, v in datos["df"].items()}
            return instancia
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            raise ErrorIntegridad("Estado de embeddings inválido") from exc


@dataclass(frozen=True)
class Vecino:
    identificador: str
    similitud: float
    distancia: float


class IndiceLSH:
    def __init__(self, vectores: ArrayLike, identificadores: Sequence[str], configuracion: Configuracion = Configuracion()) -> None:
        self.configuracion = configuracion
        ids = tuple(identificadores)
        a = np.asarray(vectores, dtype=np.float64)
        self._matriz = np.ascontiguousarray(a, dtype=np.float32)
        self._matriz.flags.writeable = False
        self.identificadores = ids
        rng = np.random.Generator(np.random.PCG64(configuracion.semilla))
        self._planos = rng.standard_normal((configuracion.tablas, configuracion.bits, configuracion.dimension)).astype(np.float32)
        self._planos.flags.writeable = False
        self._potencias = np.uint32(1) << np.arange(configuracion.bits, dtype=np.uint32)

        temporales: list[dict[int, list[int]]] = [{} for _ in range(configuracion.tablas)]
        for inicio in range(0, len(ids), 256):
            proyecciones = np.einsum("nd,tbd->ntb", self._matriz[inicio : inicio + 256], self._planos, optimize=False)
            firmas = np.sum((proyecciones >= 0) * self._potencias, axis=2, dtype=np.uint32)
            for fila, firmas_fila in enumerate(firmas, inicio):
                for tabla, firma in enumerate(firmas_fila):
                    temporales[tabla].setdefault(int(firma), []).append(fila)
        self._tablas = tuple({firma: tuple(filas) for firma, filas in tabla.items()} for tabla in temporales)

    def __len__(self) -> int:
        return len(self.identificadores)

    def buscar(self, vector: ArrayLike, k: int = 10, *, radio_deduplicacion: float = 1e-6, distancia_maxima: float = 2.0, exacta: bool = False) -> list[Vecino]:
        _entero(k, "k", 1, 1_000_000)
        q = _normalizar(vector, self.configuracion.dimension)
        if not len(self):
            return []

        posiciones = np.arange(len(self), dtype=np.intp) if exacta else self._candidatos(q, k)
        candidatos = self._matriz[posiciones]
        puntuaciones = np.clip(np.einsum("nd,d->n", candidatos, q, optimize=False), -1, 1)
        orden = np.lexsort((posiciones, -puntuaciones))

        aceptados: list[int] = []
        resultados: list[Vecino] = []
        for indice_np in orden:
            indice = int(indice_np)
            similitud = float(puntuaciones[indice])
            distancia = max(0.0, 1.0 - similitud)
            if distancia > distancia_maxima + 1e-7:
                break
            # Deduplicación: descarta vectores prácticamente idénticos a uno ya aceptado.
            if aceptados and float(np.max(candidatos[aceptados] @ candidatos[indice])) >= 1.0 - radio_deduplicacion:
                continue
            aceptados.append(indice)
            resultados.append(Vecino(self.identificadores[int(posiciones[indice])], similitud, distancia))
            if len(resultados) == k:
                break
        return resultados

    def _candidatos(self, q: Vector, k: int) -> NDArray[np.intp]:
        """Filas que comparten cubeta con la consulta en alguna tabla LSH; si son pocas, búsqueda exhaustiva."""
        proyecciones = np.einsum("tbd,d->tb", self._planos, q, optimize=False)
        firmas = np.sum((proyecciones >= 0) * self._potencias, axis=1, dtype=np.uint32)
        colisiones: Counter[int] = Counter()
        for tabla, firma in zip(self._tablas, firmas):
            colisiones.update(tabla.get(int(firma), ()))
        if len(colisiones) < k:
            return np.arange(len(self), dtype=np.intp)
        # Si hay demasiados, se conservan los que colisionan en más tablas (los más cercanos a la consulta).
        mejores = [fila for fila, _ in colisiones.most_common(self.configuracion.max_candidatos)]
        return np.asarray(sorted(mejores), dtype=np.intp)


class AlmacenSQLite:
    def __init__(
        self, ruta: str | Path, *, reintentos: int = 8, espera_inicial: float = 0.005, modo_diario: str | None = None
    ) -> None:
        self.ruta = Path(ruta).expanduser().resolve()
        self.reintentos = reintentos
        self.espera_inicial = espera_inicial
        # WAL deja archivos `-wal`/`-shm` abiertos que la sincronización de OneDrive bloquea o copia a medias:
        # bajo una carpeta de OneDrive se usa el diario clásico (DELETE), que es seguro con sincronización.
        en_onedrive = any("onedrive" in parte.lower() for parte in self.ruta.parts)
        self.modo_diario = (modo_diario or ("DELETE" if en_onedrive else "WAL")).upper()
        self.ruta.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def transaccion(self, *, escritura: bool = False) -> Iterator[sqlite3.Connection]:
        con = sqlite3.connect(str(self.ruta), timeout=5, isolation_level=None)
        con.row_factory = sqlite3.Row
        try:
            con.execute("BEGIN IMMEDIATE" if escritura else "BEGIN")
            yield con
            con.commit()
        except BaseException:
            if con.in_transaction:
                con.rollback()
            raise
        finally:
            con.close()

    def configurar_diario(self) -> None:
        if self.modo_diario not in ("WAL", "DELETE", "TRUNCATE", "PERSIST"):
            raise ValueError(f"Modo de diario no válido: {self.modo_diario}")
        con = sqlite3.connect(str(self.ruta), timeout=5, isolation_level=None)
        try:
            con.execute(f"PRAGMA journal_mode={self.modo_diario}")
        finally:
            con.close()




@dataclass(frozen=True)
class Recuerdo:
    identificador: str
    clase: ClaseMemoria
    categoria: str
    huella: str
    contenido: str | None
    metadata_json: str
    relevancia: float
    inmortal: bool
    generacion_creacion: int
    ultimo_refuerzo: int
    nivel: NivelDetalle
    usos: int = 1

    @property
    def metadata(self) -> dict[str, Any]:
        return dict(json.loads(self.metadata_json))


@dataclass(frozen=True)
class ResultadoBusqueda:
    recuerdo: Recuerdo
    similitud: float
    distancia: float


_COLUMNAS = (
    "id, clase, categoria, huella, contenido, metadata, relevancia, inmortal, "
    "generacion_creacion, ultimo_refuerzo, nivel, usos"
)


def _recuerdo(fila: sqlite3.Row) -> Recuerdo:
    return Recuerdo(
        identificador=fila["id"],
        clase=ClaseMemoria(fila["clase"]),
        categoria=fila["categoria"],
        huella=fila["huella"],
        contenido=fila["contenido"],
        metadata_json=fila["metadata"],
        relevancia=float(fila["relevancia"]),
        inmortal=bool(fila["inmortal"]),
        generacion_creacion=int(fila["generacion_creacion"]),
        ultimo_refuerzo=int(fila["ultimo_refuerzo"]),
        nivel=NivelDetalle(fila["nivel"]),
        usos=int(fila["usos"]),
    )


class BibliotecaV3:
    """Almacén único de memoria: episodios, conocimiento y procedimientos, con búsqueda por similitud.

    - La búsqueda usa embeddings híbridos (léxico + estructura AST) sobre un índice LSH que se reconstruye
      cuando cambia la `revision` guardada en la base (cualquier escritura la incrementa).
    - La memoria envejece por generaciones: el decaimiento, el resumen y el olvido (solo queda la huella)
      aplican a los recuerdos no inmortales; un recuerdo se vuelve inmortal al alcanzar relevancia 3.0.
    """

    UMBRAL_INMORTAL = 3.0
    DECAIMIENTO = 0.90
    EDAD_RESUMEN = 3
    EDAD_OLVIDO = 8
    LONGITUD_RESUMEN = 60

    def __init__(self, ruta: str | Path, configuracion: Configuracion = Configuracion()) -> None:
        self.configuracion = configuracion
        self.almacen = AlmacenSQLite(ruta)
        self._lock = threading.RLock()
        self._cerrada = False
        self._revision = -1
        self._encoder = EmbeddingsHibridos(configuracion)
        self._indice: IndiceLSH | None = None
        self._recuerdos: dict[str, Recuerdo] = {}
        self.almacen.configurar_diario()
        with self.almacen.transaccion(escritura=True) as con:
            con.execute("CREATE TABLE IF NOT EXISTS meta (clave TEXT PRIMARY KEY, valor TEXT NOT NULL)")
            con.execute(
                "CREATE TABLE IF NOT EXISTS recuerdos (id TEXT PRIMARY KEY, clase TEXT, categoria TEXT, huella TEXT, "
                "contenido TEXT, metadata TEXT, relevancia REAL, inmortal INTEGER, generacion_creacion INTEGER, "
                "ultimo_refuerzo INTEGER, nivel TEXT, usos INTEGER NOT NULL DEFAULT 1)"
            )
            columnas = {fila["name"] for fila in con.execute("PRAGMA table_info(recuerdos)")}
            if "usos" not in columnas:
                con.execute("ALTER TABLE recuerdos ADD COLUMN usos INTEGER NOT NULL DEFAULT 1")
            con.execute("CREATE INDEX IF NOT EXISTS idx_recuerdos_clase ON recuerdos(clase, categoria)")
            con.execute(
                "INSERT OR IGNORE INTO meta (clave, valor) VALUES "
                "('revision','0'), ('generacion','1'), ('ciclos_en_generacion','0')"
            )

    @classmethod
    def en_raiz(cls, raiz: str | Path, configuracion: Configuracion = Configuracion()) -> BibliotecaV3:
        """La biblioteca estándar de una mente: `<raiz>/memoria/biblioteca.sqlite3`.

        Si la raíz conserva el `biblioteca.sqlite3` de la antigua `Biblioteca`, sus episodios se importan una vez
        (los archivos antiguos no se tocan).
        """
        biblioteca = cls(Path(raiz) / "memoria" / "biblioteca.sqlite3", configuracion)
        biblioteca.importar_biblioteca_antigua(raiz)
        return biblioteca

    def importar_biblioteca_antigua(self, raiz: str | Path) -> int:
        """Importa los episodios de `<raiz>/biblioteca.sqlite3` (formato de la clase `Biblioteca` retirada).

        Idempotente: usa los ids originales y deja una marca en la base. Devuelve cuántos episodios importó.
        """
        self._vivo()
        origen = Path(raiz) / "biblioteca.sqlite3"
        if not origen.is_file():
            return 0
        with self.almacen.transaccion() as con:
            if self._meta(con, "biblioteca_antigua_importada", "") == str(origen.resolve()):
                return 0
        antigua = sqlite3.connect(f"{origen.resolve().as_uri()}?mode=ro", uri=True, timeout=5)
        try:
            antigua.row_factory = sqlite3.Row
            filas = antigua.execute(
                "SELECT id, categoria, concepto, contenido, momento, huella FROM episodios"
            ).fetchall()
        except sqlite3.DatabaseError:
            return 0  # no es una base de la biblioteca antigua
        finally:
            antigua.close()

        importados = 0
        for f in filas:
            try:
                validado = f["categoria"] == "laboratorio_validado"
                huella = f["huella"] if isinstance(f["huella"], str) and _HEX.fullmatch(f["huella"]) else None
                self.registrar(
                    f["contenido"],
                    clase=ClaseMemoria.EPISODICA,
                    categoria=f["categoria"] or "importado",
                    relevancia=self.UMBRAL_INMORTAL if validado else 1.0,
                    metadata={"concepto": f["concepto"], "momento": f["momento"], "origen": "biblioteca_antigua"},
                    identificador=f["id"],
                    huella=huella,
                )
                importados += 1
            except ValueError:
                continue  # fila inválida (contenido vacío o demasiado grande): se omite
        with self.almacen.transaccion(escritura=True) as con:
            self._poner_meta(con, "biblioteca_antigua_importada", str(origen.resolve()))
        return importados

    def __enter__(self) -> BibliotecaV3:
        return self

    def __exit__(self, *_: object) -> None:
        self.cerrar()

    def cerrar(self) -> None:
        with self._lock:
            self._cerrada = True
            self._indice = None
            self._recuerdos.clear()

    def _vivo(self) -> None:
        if self._cerrada:
            raise BibliotecaCerrada("La biblioteca está cerrada")

    # ---- metadatos y revisión -------------------------------------------------------------

    @staticmethod
    def _meta(con: sqlite3.Connection, clave: str, defecto: str) -> str:
        fila = con.execute("SELECT valor FROM meta WHERE clave=?", (clave,)).fetchone()
        return fila["valor"] if fila else defecto

    @staticmethod
    def _poner_meta(con: sqlite3.Connection, clave: str, valor: Any) -> None:
        con.execute("INSERT OR REPLACE INTO meta (clave, valor) VALUES (?, ?)", (clave, str(valor)))

    def _tocar(self, con: sqlite3.Connection) -> None:
        """Marca que el contenido cambió: los índices en memoria con otra revisión se reconstruyen."""
        self._poner_meta(con, "revision", int(self._meta(con, "revision", "0")) + 1)

    @property
    def generacion(self) -> int:
        self._vivo()
        with self.almacen.transaccion() as con:
            return int(self._meta(con, "generacion", "1"))

    @property
    def ciclos_en_generacion(self) -> int:
        self._vivo()
        with self.almacen.transaccion() as con:
            return int(self._meta(con, "ciclos_en_generacion", "0"))

    # ---- escritura -------------------------------------------------------------------------

    def registrar(
        self,
        contenido: str | None,
        *,
        clase: ClaseMemoria = ClaseMemoria.EPISODICA,
        categoria: str = "laboratorio",
        relevancia: float = 1.0,
        metadata: Mapping[str, Any] | None = None,
        identificador: str | None = None,
        inmortal: bool | None = None,
        reemplazar: bool = False,
        generacion: int | None = None,
        usos: int = 1,
        huella: str | None = None,
        nivel: NivelDetalle | None = None,
    ) -> str:
        """Guarda un recuerdo y devuelve su identificador.

        Con `identificador` repetido no hace nada (idempotente) salvo `reemplazar=True`. `contenido=None` solo
        vale para recuerdos ya olvidados (importados): exige `huella`.
        """
        self._vivo()
        if contenido is None:
            if huella is None:
                raise ValueError("Un recuerdo sin contenido necesita huella")
            huella = _huella(huella)
            nivel = NivelDetalle.HUELLA
        else:
            _texto(contenido, "contenido")
            huella = huella or sha256(contenido)
            nivel = nivel or NivelDetalle.DETALLADO
        _texto(categoria, "categoria", 256)
        relevancia = _real(relevancia, "relevancia", 0.0, 1_000_000.0)
        usos = _entero(usos, "usos", 0, 2**31 - 1)
        identificador = _texto(identificador, "identificador", 256) if identificador is not None else uuid.uuid4().hex
        verbo = "INSERT OR REPLACE" if reemplazar else "INSERT OR IGNORE"

        with self.almacen.transaccion(escritura=True) as con:
            actual = int(self._meta(con, "generacion", "1"))
            nacimiento = actual if generacion is None else _entero(generacion, "generacion", 0, 2**31 - 1)
            cursor = con.execute(
                f"{verbo} INTO recuerdos ({_COLUMNAS}) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    identificador, clase.value, categoria, huella, contenido, _json(metadata or {}), relevancia,
                    int(relevancia >= self.UMBRAL_INMORTAL if inmortal is None else inmortal),
                    nacimiento, nacimiento, nivel.value, usos,
                ),
            )
            if cursor.rowcount > 0:  # un registro repetido e ignorado no cambia nada: no invalida el índice
                self._tocar(con)
        return identificador

    def registrar_episodio(
        self,
        contenido: str,
        *,
        categoria: str = "laboratorio",
        relevancia: float = 1.0,
        metadata: Mapping[str, Any] | None = None,
        identificador: str | None = None,
        inmortal: bool | None = None,
    ) -> str:
        return self.registrar(
            contenido, clase=ClaseMemoria.EPISODICA, categoria=categoria, relevancia=relevancia,
            metadata=metadata, identificador=identificador, inmortal=inmortal,
        )

    def reforzar(self, identificador: str, delta: float = 1.0) -> Recuerdo:
        """Sube la relevancia de un recuerdo (y su contador de usos); al llegar a 3.0 se vuelve inmortal."""
        self._vivo()
        delta = _real(delta, "delta", 0.0, 1000.0)
        with self.almacen.transaccion(escritura=True) as con:
            fila = con.execute(f"SELECT {_COLUMNAS} FROM recuerdos WHERE id=?", (identificador,)).fetchone()
            if fila is None:
                raise KeyError(identificador)
            nueva = float(fila["relevancia"]) + delta
            con.execute(
                "UPDATE recuerdos SET relevancia=?, inmortal=?, ultimo_refuerzo=?, usos=usos+1 WHERE id=?",
                (
                    nueva,
                    int(bool(fila["inmortal"]) or nueva >= self.UMBRAL_INMORTAL),
                    int(self._meta(con, "generacion", "1")),
                    identificador,
                ),
            )
            # No se toca la revisión: reforzar no cambia el contenido ni los vectores del índice.
            return _recuerdo(con.execute(f"SELECT {_COLUMNAS} FROM recuerdos WHERE id=?", (identificador,)).fetchone())

    def cerrar_generacion(self) -> int:
        """Avanza una generación aplicando decaimiento, resumen y olvido. Devuelve la nueva generación."""
        self._vivo()
        with self.almacen.transaccion(escritura=True) as con:
            return self._cerrar_generacion_en(con)

    def fijar_generacion(self, generacion: int, ciclos: int = 0) -> None:
        """Restaura el contador de generaciones (al importar una memoria anterior)."""
        self._vivo()
        _entero(generacion, "generacion", 1, 2**31 - 1)
        _entero(ciclos, "ciclos", 0, 2**31 - 1)
        with self.almacen.transaccion(escritura=True) as con:
            self._poner_meta(con, "generacion", generacion)
            self._poner_meta(con, "ciclos_en_generacion", ciclos)

    def contar_ciclo(self, ciclos_por_generacion: int) -> bool:
        """Cuenta un ciclo; al completar `ciclos_por_generacion` cierra la generación. True si la cerró."""
        self._vivo()
        _entero(ciclos_por_generacion, "ciclos_por_generacion", 1, 1_000_000)
        with self.almacen.transaccion(escritura=True) as con:
            ciclos = int(self._meta(con, "ciclos_en_generacion", "0")) + 1
            if ciclos >= ciclos_por_generacion:
                self._cerrar_generacion_en(con)
                return True
            self._poner_meta(con, "ciclos_en_generacion", ciclos)
            return False

    def _cerrar_generacion_en(self, con: sqlite3.Connection) -> int:
        generacion = int(self._meta(con, "generacion", "1")) + 1
        self._poner_meta(con, "generacion", generacion)
        self._poner_meta(con, "ciclos_en_generacion", 0)
        filas = con.execute(
            "SELECT id, relevancia, contenido, generacion_creacion, nivel FROM recuerdos WHERE inmortal=0"
        ).fetchall()
        contenido_cambio = False
        for fila in filas:
            edad = generacion - int(fila["generacion_creacion"])
            contenido, nivel = fila["contenido"], fila["nivel"]
            if edad >= self.EDAD_OLVIDO:
                contenido, nivel = None, NivelDetalle.HUELLA.value
            elif edad >= self.EDAD_RESUMEN and contenido and len(contenido) > self.LONGITUD_RESUMEN:
                contenido, nivel = contenido[: self.LONGITUD_RESUMEN - 3] + "...", NivelDetalle.RESUMIDO.value
            contenido_cambio = contenido_cambio or contenido != fila["contenido"]
            con.execute(
                "UPDATE recuerdos SET relevancia=?, contenido=?, nivel=? WHERE id=?",
                (round(float(fila["relevancia"]) * self.DECAIMIENTO, 4), contenido, nivel, fila["id"]),
            )
        if contenido_cambio:  # el decaimiento de relevancia por sí solo no altera el índice
            self._tocar(con)
        return generacion

    # ---- lectura ---------------------------------------------------------------------------

    def obtener(self, identificador: str) -> Recuerdo | None:
        self._vivo()
        with self.almacen.transaccion() as con:
            fila = con.execute(f"SELECT {_COLUMNAS} FROM recuerdos WHERE id=?", (identificador,)).fetchone()
        return _recuerdo(fila) if fila else None

    def listar(
        self, *, clase: ClaseMemoria | None = None, categoria: str | None = None, fuente: str | None = None
    ) -> list[Recuerdo]:
        """Recuerdos filtrados; `fuente` compara la clave `fuente` de la metadata (filtrada en SQL)."""
        self._vivo()
        condiciones: list[str] = []
        parametros: list[Any] = []
        if fuente is not None:
            condiciones.append("json_extract(metadata, '$.fuente')=?")
            parametros.append(fuente)
        if clase is not None:
            condiciones.append("clase=?")
            parametros.append(clase.value)
        if categoria is not None:
            condiciones.append("categoria=?")
            parametros.append(categoria)
        donde = f" WHERE {' AND '.join(condiciones)}" if condiciones else ""
        with self.almacen.transaccion() as con:
            filas = con.execute(
                f"SELECT {_COLUMNAS} FROM recuerdos{donde} ORDER BY generacion_creacion, id", parametros
            ).fetchall()
        return [_recuerdo(f) for f in filas]

    def estado(self) -> dict[str, Any]:
        self._vivo()
        with self.almacen.transaccion() as con:
            total = con.execute("SELECT COUNT(*) FROM recuerdos").fetchone()[0]
            episodios = con.execute("SELECT COUNT(*) FROM recuerdos WHERE clase=?", (ClaseMemoria.EPISODICA.value,)).fetchone()[0]
            return {
                "recuerdos": total,
                "episodios": episodios,
                "generacion": int(self._meta(con, "generacion", "1")),
                "revision": int(self._meta(con, "revision", "0")),
            }

    def buscar(
        self,
        consulta: str,
        k: int = 5,
        *,
        clase: ClaseMemoria | None = None,
        categoria: str | None = None,
        exacta: bool = False,
    ) -> list[ResultadoBusqueda]:
        """Los `k` recuerdos con contenido más parecido a `consulta` (código o texto), mejor primero.

        Solo busca entre recuerdos que conservan contenido (los olvidados quedan fuera). `exacta=True`
        desactiva el índice LSH y compara contra todos.
        """
        self._vivo()
        _texto(consulta, "consulta")
        _entero(k, "k", 1, 1000)
        with self._lock:
            self._asegurar_indice()
            if self._indice is None:
                return []
            filtrando = clase is not None or categoria is not None
            vecinos = self._indice.buscar(
                self._encoder.transformar(consulta), len(self._indice) if filtrando else k, exacta=exacta
            )
            resultados: list[ResultadoBusqueda] = []
            for vecino in vecinos:
                recuerdo = self._recuerdos[vecino.identificador]
                if (clase is not None and recuerdo.clase != clase) or (categoria is not None and recuerdo.categoria != categoria):
                    continue
                resultados.append(ResultadoBusqueda(recuerdo, vecino.similitud, vecino.distancia))
                if len(resultados) == k:
                    break
        # El índice puede llevar relevancia/usos antiguos (reforzar no lo invalida): se devuelve el estado actual.
        frescos = {r.identificador: r for r in (self.obtener(x.recuerdo.identificador) for x in resultados) if r}
        return [
            ResultadoBusqueda(frescos.get(x.recuerdo.identificador, x.recuerdo), x.similitud, x.distancia)
            for x in resultados
        ]

    def _asegurar_indice(self) -> None:
        """Reconstruye encoder e índice si la revisión de la base cambió desde la última vez."""
        with self.almacen.transaccion() as con:
            revision = int(self._meta(con, "revision", "0"))
            if revision == self._revision:
                return
            filas = con.execute(
                f"SELECT {_COLUMNAS} FROM recuerdos WHERE contenido IS NOT NULL ORDER BY id"
            ).fetchall()
        recuerdos = {fila["id"]: _recuerdo(fila) for fila in filas}
        encoder = EmbeddingsHibridos(self.configuracion)
        indice: IndiceLSH | None = None
        if recuerdos:
            contenidos = [r.contenido for r in recuerdos.values() if r.contenido is not None]
            encoder.ajustar(contenidos)
            vectores = np.vstack([encoder.transformar(c) for c in contenidos])
            indice = IndiceLSH(vectores, list(recuerdos), self.configuracion)
        self._encoder, self._indice, self._recuerdos, self._revision = encoder, indice, recuerdos, revision
