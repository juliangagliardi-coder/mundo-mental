"""El explorador de Corazón: el modelo propio de Mundo Mental, ejecutado en numpy (sin torch ni GPU).

Entrenado en Kaggle (`entrenamiento/modelo_propio/`) con el autojuego: lee una función, el cambio concreto que
propone una jugada y la definición de la jugada, y da la probabilidad de que gane (equivalente y ≥ 1,5× más rápida).
Con varias semillas (`cerebro_v1_s*.npz`) promedia: más estable.

Uso: `ordenar(codigo, [(jugada, codigo_nuevo), ...])` devuelve la lista ordenada de más a menos prometedora. Si no
hay pesos o algo falla, devuelve la lista tal cual (el orden fijo de siempre): el explorador ayuda, nunca estorba.
"""
from __future__ import annotations

import difflib
import hashlib
import logging
import os
from contextlib import closing
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

log = logging.getLogger(__name__)

L_CODIGO, L_CAMBIO, L_DEF = 640, 512, 256
PAD, INI, SEP = 0, 1, 2
# Los pesos (~20 MB por semilla) van en `modelos/cerebro/` (fuera de git, como los demás modelos).
CARPETA = Path(os.environ.get("MUNDO_MENTAL_CEREBRO", Path(__file__).resolve().parent.parent / "modelos" / "cerebro"))


def _bytes(texto: str, largo: int) -> List[int]:
    return [x + 3 for x in texto.encode("utf-8")[:largo]]


def entrada(codigo: str, cambio: str, definicion: str) -> List[int]:
    return [INI] + _bytes(codigo, L_CODIGO) + [SEP] + _bytes(cambio, L_CAMBIO) + [SEP] + _bytes(definicion, L_DEF)


def diff(antes: str, despues: str) -> str:
    lineas = difflib.unified_diff(antes.splitlines(), despues.splitlines(), lineterm="", n=0)
    return "\n".join(l for l in lineas if l[:1] in "+-" and not l.startswith(("+++", "---")))


def _ln(x, g, b):
    m = x.mean(-1, keepdims=True)
    v = ((x - m) ** 2).mean(-1, keepdims=True)
    return (x - m) / np.sqrt(v + 1e-5) * g + b


def _gelu(x):
    return 0.5 * x * (1 + np.tanh(0.7978845608028654 * (x + 0.044715 * x ** 3)))


class Red:
    """Un conjunto de pesos (una semilla). Misma arquitectura que `Cerebro` del kernel."""

    def __init__(self, ruta: Path):
        with np.load(ruta, allow_pickle=False) as z:
            self.w = {k: z[k] for k in z.files}
        self.capas = len({k.split(".")[1] for k in self.w if k.startswith("bloques.")})
        cfg = self.w.get("_config", np.array([L_CODIGO, L_CAMBIO, L_DEF, 8]))
        self.largos, self.cabezas = tuple(int(v) for v in cfg[:3]), int(cfg[3])

    def representar(self, x: np.ndarray) -> np.ndarray:
        """Representación por entrada, promediada sobre las posiciones válidas."""
        w = self.w
        B, L = x.shape
        seg = np.minimum(np.cumsum(x == SEP, 1), 2)
        h = w["emb.weight"][x] + w["pos.weight"][np.arange(L)][None] + w["seg.weight"][seg]
        valido = x != PAD
        sesgo = np.where(valido, 0.0, -1e9)[:, None, None, :].astype(np.float32)
        D = h.shape[-1]
        dh = D // self.cabezas
        for i in range(self.capas):
            p = f"bloques.{i}."
            a = _ln(h, w[p + "ln1.weight"], w[p + "ln1.bias"]) @ w[p + "qkv.weight"].T + w[p + "qkv.bias"]
            q, k, v = a.reshape(B, L, 3, self.cabezas, dh).transpose(2, 0, 3, 1, 4)
            s = q @ k.transpose(0, 1, 3, 2) * np.float32(dh ** -0.5) + sesgo
            s = np.exp(s - s.max(-1, keepdims=True))
            s /= s.sum(-1, keepdims=True)
            o = (s @ v).transpose(0, 2, 1, 3).reshape(B, L, D)
            h = h + o @ w[p + "proj.weight"].T + w[p + "proj.bias"]
            f = _gelu(_ln(h, w[p + "ln2.weight"], w[p + "ln2.bias"]) @ w[p + "ff1.weight"].T + w[p + "ff1.bias"])
            h = h + f @ w[p + "ff2.weight"].T + w[p + "ff2.bias"]
        h = _ln(h, w["ln.weight"], w["ln.bias"])
        m = valido[..., None].astype(np.float32)
        return (h * m).sum(1) / m.sum(1)

    def logits(self, x: np.ndarray) -> np.ndarray:
        """x: (B, L) enteros con PAD=0 → (B,) logits."""
        w = self.w
        return (self.representar(x) @ w["cabeza.weight"].T + w["cabeza.bias"])[:, 0]


class Explorador:
    def __init__(self, carpeta: Path = CARPETA):
        self.carpeta = Path(carpeta)
        rutas = sorted(self.carpeta.glob("cerebro_v*_s*.npz"))
        self.redes = [Red(r) for r in rutas]
        # otros pesos = otras respuestas: la huella separa la caché de cada modelo instalado
        self.huella = "|".join(f"{r.name}:{r.stat().st_size}:{int(r.stat().st_mtime)}" for r in rutas)
        defs = Path(carpeta) / "jugadas.json"
        import json
        self.defs: Dict[str, str] = json.loads(defs.read_text(encoding="utf-8")) if defs.is_file() else {}

    def __bool__(self) -> bool:
        return bool(self.redes)

    def definicion(self, jugada: str) -> str:
        # combinaciones («a+b») y jugadas sin definición guardada (nacidas después): sus partes o el nombre
        partes = jugada.split("+")
        return "\n".join(self.defs.get(p, p) for p in partes)

    def probabilidades(self, codigo: str, opciones: Sequence[Tuple[str, str]]) -> List[float]:
        if not opciones:
            return []
        # Los mismos ejercicios vuelven en cada pasada: lo ya preguntado se lee de disco en vez de recalcularse.
        claves = [self._clave(codigo, j, nuevo) for j, nuevo in opciones]
        hechas = self._cache_leer(claves)
        faltan = [i for i, c in enumerate(claves) if c not in hechas]
        if faltan:
            nuevas = self._calcular(codigo, [opciones[i] for i in faltan])
            self._cache_escribir([(claves[i], q) for i, q in zip(faltan, nuevas)])
            hechas.update((claves[i], q) for i, q in zip(faltan, nuevas))
        return [hechas[c] for c in claves]

    def _clave(self, codigo: str, jugada: str, nuevo: str) -> str:
        return hashlib.sha1("\0".join((self.huella, codigo, jugada, self.definicion(jugada), nuevo))
                            .encode("utf-8", "replace")).hexdigest()

    def _db(self):
        import sqlite3
        db = sqlite3.connect(str(self.carpeta / "cache.sqlite"), timeout=30)
        db.execute("CREATE TABLE IF NOT EXISTS p (k TEXT PRIMARY KEY, v REAL)")
        return db

    def _cache_leer(self, claves: Sequence[str]) -> Dict[str, float]:
        try:
            with closing(self._db()) as db:
                marcas = ",".join("?" * len(claves))
                return dict(db.execute(f"SELECT k, v FROM p WHERE k IN ({marcas})", list(claves)))
        except Exception as err:  # noqa: BLE001  (sin caché se calcula igual)
            log.warning("Caché del explorador ilegible: %s", err)
            return {}

    def _cache_escribir(self, filas: Sequence[Tuple[str, float]]) -> None:
        try:
            with closing(self._db()) as db, db:
                db.executemany("INSERT OR REPLACE INTO p VALUES (?, ?)", [(k, float(v)) for k, v in filas])
        except Exception as err:  # noqa: BLE001
            log.warning("Caché del explorador sin guardar: %s", err)

    def _calcular(self, codigo: str, opciones: Sequence[Tuple[str, str]]) -> List[float]:
        textos = [(diff(codigo, nuevo), self.definicion(j)) for j, nuevo in opciones]
        total = np.zeros(len(opciones))
        for red in self.redes:
            lc, la, ld = red.largos
            xs = [[INI] + _bytes(codigo, lc) + [SEP] + _bytes(c, la) + [SEP] + _bytes(d, ld) for c, d in textos]
            largo = max(map(len, xs))
            x = np.array([s + [PAD] * (largo - len(s)) for s in xs], dtype=np.int64)
            for k in range(0, len(xs), 8):  # lotes pequeños: poca RAM
                total[k:k + 8] += red.logits(x[k:k + 8])
        return list(1 / (1 + np.exp(-total / len(self.redes))))


_EXPLORADOR: Optional[Explorador] = None


def explorador() -> Optional[Explorador]:
    global _EXPLORADOR
    if _EXPLORADOR is None and os.environ.get("MUNDO_MENTAL_SIN_EXPLORADOR") != "1":
        try:
            _EXPLORADOR = Explorador()
        except Exception as e:  # noqa: BLE001
            log.warning("Explorador sin cargar: %s", e)
            _EXPLORADOR = Explorador.__new__(Explorador)
            _EXPLORADOR.redes, _EXPLORADOR.defs = [], {}
    return _EXPLORADOR if _EXPLORADOR else None


def ordenar(codigo: str, opciones: Sequence[Tuple[str, str]]) -> List[Tuple[str, str]]:
    """Las opciones (jugada, código nuevo) de más a menos prometedora según el explorador; sin él, tal cual."""
    e = explorador()
    if e is None or len(opciones) < 2:
        return list(opciones)
    try:
        p = e.probabilidades(codigo, opciones)
    except Exception as err:  # noqa: BLE001
        log.warning("Explorador falló, uso el orden fijo: %s", err)
        return list(opciones)
    orden = sorted(range(len(opciones)), key=lambda i: -p[i])  # estable: empates mantienen el orden fijo
    return [opciones[i] for i in orden]
