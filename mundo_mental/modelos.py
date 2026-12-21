"""Capa de modelos: una interfaz única para cualquier LLM que escriba código.

- `ModeloCodigo`: protocolo con `generar(sistema, usuario, temperatura) -> str | None`.
- `ModeloHTTP`: cualquier servidor compatible con OpenAI (`llama-server`, Ollama, LM Studio...).
- `ModeloLocalGGUF`: un archivo GGUF cargado en proceso con llama-cpp-python (extra opcional `llm`).
- `ModeloGuionado`: respuestas fijas, para pruebas y simulaciones sin LLM.
- `crear_modelo`: elige y configura el modelo desde el entorno o `.mente/config.json`.
- `extraer_codigo`: saca el bloque de código de una respuesta del modelo.
"""
from __future__ import annotations

import ast
import json
import logging
import os
import random
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Protocol, runtime_checkable

from mundo_mental.razonador import ConfiguracionLLM, RazonadorHTTP

logger = logging.getLogger(__name__)

# Decisión del usuario (2026-11-16): Qwen2.5-Coder 3B como modelo por defecto.
MODELO_HTTP_POR_DEFECTO = "qwen2.5-coder:3b"
RUTA_GGUF_POR_DEFECTO = Path("modelos") / "qwen2.5-coder-3b-instruct-q4_k_m.gguf"
CACHE_MB_POR_DEFECTO = 400  # caché de prompts del GGUF (MB): con papeles alternos, llamadas 2-3x más rápidas tras calentar
# Tokens adivinados del prompt por pasada (ver ModeloLocalGGUF._cargar). Apagado: con el 0.5B ganó 1,37× reescribiendo
# un archivo entero, pero con el 3B en este i3 PIERDE (5,9 → 4,7 tok/s con k=4; 2,4 con k=2): verificar varios tokens
# por pasada cuesta más de lo que ahorra cuando la CPU ya va al límite. Volver a medir si cambia el equipo.
LOOKUP_POR_DEFECTO = 0
RUTA_GGUF_PRUEBAS =Path("modelos") / "qwen2.5-coder-0.5b.gguf"
RAIZ_REPOSITORIO = Path(__file__).resolve().parent.parent  # instalación editable: la carpeta del repositorio

_BLOQUE = re.compile(r"```[ \t]*(?:python|py)?[ \t]*\n?([\s\S]*?)```", re.IGNORECASE)


@runtime_checkable
class ModeloCodigo(Protocol):
    def generar(self, sistema: str, usuario: str, temperatura: float = 0.2) -> Optional[str]:
        """Devuelve el texto de la respuesta, o None si el modelo no respondió."""
        ...


def extraer_codigo(texto: Optional[str]) -> Optional[str]:
    """Código de una respuesta: el primer bloque ``` que define una función (o el primero que haya).

    Sin bloques: el texto entero si es Python válido; si no, desde la primera línea que empieza por `def`/`async def`.
    """
    if not texto or not texto.strip():
        return None
    bloques = [b.strip() for b in _BLOQUE.findall(texto) if b.strip()]
    if bloques:
        return next((b for b in bloques if re.search(r"^\s*(async\s+)?def\s", b, re.MULTILINE)), bloques[0])
    limpio = texto.strip()
    try:
        ast.parse(limpio)
        return limpio
    except SyntaxError:
        pass
    lineas = limpio.splitlines()
    inicio = next((i for i, l in enumerate(lineas) if re.match(r"\s*(async\s+)?def\s", l)), None)
    return "\n".join(lineas[inicio:]).strip() if inicio is not None else limpio


class ModeloHTTP:
    """Modelo servido por HTTP con la API de chat de OpenAI."""

    def __init__(self, url_base: str, modelo: str, api_key: str = "local", timeout: float = 120.0, max_llamadas: int = 1000):
        self.config = ConfiguracionLLM(url_base=url_base.rstrip("/"), modelo=modelo, api_key=api_key, timeout=timeout)
        self._cliente = RazonadorHTTP(self.config, max_llamadas=max_llamadas)

    @property
    def ultimo_error(self) -> Optional[str]:
        return self._cliente.ultimo_error

    @property
    def llamadas_realizadas(self) -> int:
        return self._cliente.llamadas_realizadas

    def generar(self, sistema: str, usuario: str, temperatura: float = 0.2) -> Optional[str]:
        respuesta = self._cliente.responder(sistema, usuario, temperatura=temperatura)
        if respuesta is None:
            logger.warning("El modelo HTTP no respondió: %s", self._cliente.ultimo_error)
        return respuesta

    def __repr__(self) -> str:
        return f"ModeloHTTP({self.config.modelo!r} en {self.config.url_base})"


class ModeloLocalGGUF:
    """Modelo GGUF en proceso (llama-cpp-python). Se carga al primer uso."""

    def __init__(self, ruta_modelo: str | Path, n_ctx: int = 4096, n_threads: Optional[int] = None, max_tokens: int = 1024):
        self.ruta = Path(ruta_modelo)
        self.n_ctx = n_ctx
        self.n_threads = n_threads or max(1, (os.cpu_count() or 4) - 1)
        self.max_tokens = max_tokens
        # Caché de prompts (MB de RAM): guarda el estado de los prompts ya procesados y, si el siguiente empieza
        # igual (mismo papel del taller, misma función), retoma desde ahí en vez de reprocesarlo. 0 = desactivada.
        self.cache_mb = int(os.environ.get("MUNDO_MENTAL_CACHE_MB", CACHE_MB_POR_DEFECTO) or 0)
        self._llm: Any = None

    def _cargar(self) -> Any:
        if self._llm is None:
            try:
                from llama_cpp import Llama
            except ImportError as err:
                raise RuntimeError("Falta llama-cpp-python: instala el extra con `pip install -e .[llm]`.") from err
            if not self.ruta.is_file():
                raise FileNotFoundError(f"No se encuentra el modelo GGUF: {self.ruta}")
            # Prompt lookup decoding: adivina los siguientes tokens copiándolos del propio prompt y el modelo solo los
            # confirma (varios por pasada). Reescribir código copia mucho del original: medido con el 0.5B en CPU,
            # 21,6 → 29,6 tok/s (k=4) con salida idéntica, también con gramática y caché; k=2 era más lento.
            # Se activa con MUNDO_MENTAL_LOOKUP=4.
            k = int(os.environ.get("MUNDO_MENTAL_LOOKUP", LOOKUP_POR_DEFECTO) or 0)
            borrador = None
            if k > 0:
                from llama_cpp.llama_speculative import LlamaPromptLookupDecoding
                borrador = LlamaPromptLookupDecoding(num_pred_tokens=k)
            self._llm = Llama(model_path=str(self.ruta), n_ctx=self.n_ctx, n_threads=self.n_threads, verbose=False,
                              draft_model=borrador)
            if self.cache_mb > 0:
                from llama_cpp import LlamaRAMCache
                self._llm.set_cache(LlamaRAMCache(capacity_bytes=self.cache_mb * 2**20))
        return self._llm

    def generar(self, sistema: str, usuario: str, temperatura: float = 0.2,
                gramatica: Optional[str] = None) -> Optional[str]:
        """`gramatica`: GBNF de llama.cpp. El modelo SOLO puede escribir texto que la cumpla (cada token que la
        violaría se descarta antes de elegir), así que la respuesta siempre se puede interpretar."""
        # En streaming: cada token que llega pasa por `_recibir_token`, una llamada real que el visor dibuja (sin
        # esto, los 10–60 s que el modelo pasa escribiendo no dejaban rastro: todo ocurre dentro de llama.cpp).
        trozos = self._cargar().create_chat_completion(
            messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}],
            temperature=temperatura,
            max_tokens=self.max_tokens,
            # Semilla nueva en cada llamada: con la fija de la instancia, el 3B devolvía el mismo código en los tres
            # reintentos aunque cambiaran el prompt y la temperatura.
            seed=random.randrange(1, 2**31 - 1),
            stream=True,
            **({"grammar": self._gramatica(gramatica)} if gramatica else {}),
        )
        partes: List[str] = []
        for trozo in trozos:
            self._recibir_token(trozo, partes)
        return "".join(partes)

    def _gramatica(self, texto: str) -> Any:
        """Compila la GBNF una sola vez por texto (compilar cuesta milisegundos, pero se pide en cada ataque)."""
        cache = self.__dict__.setdefault("_gramaticas", {})
        if texto not in cache:
            from llama_cpp import LlamaGrammar
            cache[texto] = LlamaGrammar.from_string(texto, verbose=False)
        return cache[texto]

    @staticmethod
    def _recibir_token(trozo: Dict[str, Any], partes: List[str]) -> None:
        """Añade a `partes` el texto de un trozo del streaming de llama-cpp (`choices[0].delta.content`)."""
        delta = ((trozo.get("choices") or [{}])[0] or {}).get("delta") or {}
        texto = delta.get("content")
        if texto:
            partes.append(texto)

    def __repr__(self) -> str:
        return f"ModeloLocalGGUF({self.ruta.name!r})"


class ModeloGuionado:
    """Devuelve respuestas fijas en orden (la última se repite). Registra cada petición en `peticiones`."""

    def __init__(self, respuestas: Iterable[Optional[str]]):
        self.respuestas: List[Optional[str]] = list(respuestas)
        if not self.respuestas:
            raise ValueError("ModeloGuionado necesita al menos una respuesta")
        self.peticiones: List[dict] = []
        # Sin ninguna respuesta con contenido es el «sin modelo de lenguaje» del entrenamiento (sin 3B).
        self.mudo = not any(self.respuestas)

    def generar(self, sistema: str, usuario: str, temperatura: float = 0.2,
                gramatica: Optional[str] = None) -> Optional[str]:
        self.peticiones.append({"sistema": sistema, "usuario": usuario, "temperatura": temperatura,
                                "gramatica": gramatica})
        indice = min(len(self.peticiones) - 1, len(self.respuestas) - 1)
        return self.respuestas[indice]


class _AdaptadorTransformar:
    """Envuelve objetos antiguos con `transformar_codigo(prompt, codigo, temperatura)` como `ModeloCodigo`."""

    def __init__(self, antiguo: Any):
        self.antiguo = antiguo

    def generar(self, sistema: str, usuario: str, temperatura: float = 0.2) -> Optional[str]:
        return self.antiguo.transformar_codigo(usuario, "", temperatura=temperatura)


def adaptar_modelo(objeto: Any) -> ModeloCodigo:
    """Acepta un `ModeloCodigo` o un cerebro antiguo con `transformar_codigo`."""
    if hasattr(objeto, "generar"):
        return objeto
    if hasattr(objeto, "transformar_codigo"):
        return _AdaptadorTransformar(objeto)
    raise TypeError(f"{type(objeto).__name__} no es un modelo de código (falta `generar`)")


def leer_configuracion(raiz_mente: Optional[str | Path]) -> dict:
    """Lee `<raiz_mente>/config.json` si existe (claves: proveedor, modelo, url, api_key, ruta_gguf)."""
    if raiz_mente is None:
        return {}
    ruta = Path(raiz_mente) / "config.json"
    if not ruta.is_file():
        return {}
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise ValueError(f"Configuración ilegible en {ruta}: {err}") from err
    if not isinstance(datos, dict):
        return {}
    # Dos formatos: plano ({"proveedor": "http", "modelo": "qwen2.5-coder:3b", ...}) o anidado ({"modelo": {...}}).
    return dict(datos["modelo"]) if isinstance(datos.get("modelo"), dict) else dict(datos)


def _resolver_ruta(ruta: Path, raiz_proyecto: Optional[str | Path]) -> Path:
    """Ruta absoluta del archivo: las relativas se buscan en la raíz del proyecto, en el directorio actual y, por
    último, junto al propio paquete (el `modelos/` de este repositorio), para que el modelo descargado sirva también al
    optimizar otros proyectos lanzando el comando desde cualquier carpeta."""
    if ruta.is_absolute():
        return ruta
    bases = ([Path(raiz_proyecto)] if raiz_proyecto is not None else []) + [Path.cwd(), RAIZ_REPOSITORIO]
    for base in bases:
        if (base / ruta).is_file():
            return base / ruta
    return bases[0] / ruta  # no existe: se devuelve donde se esperaba, para que el mensaje de error sea útil


def crear_modelo(
    raiz_mente: Optional[str | Path] = None,
    entorno: Optional[Mapping[str, str]] = None,
    max_llamadas: int = 1000,
    raiz_proyecto: Optional[str | Path] = None,
) -> ModeloCodigo:
    """Construye el modelo configurado. Prioridad: variables de entorno > `config.json` > valores por defecto.

    Variables: `MUNDO_MENTAL_PROVEEDOR` (`http` | `gguf` | `guionado`), `MUNDO_MENTAL_MODELO`,
    `MUNDO_MENTAL_API_URL`, `MUNDO_MENTAL_API_KEY`, `MUNDO_MENTAL_GGUF`, `MUNDO_MENTAL_RESPUESTAS`.
    Sin proveedor explícito se usa `gguf` si existe el archivo del modelo y, si no, `http` (por defecto Ollama en
    `http://127.0.0.1:11434/v1`). Una ruta GGUF relativa se busca primero en `raiz_proyecto` y después en el directorio
    de trabajo, así que no depende de desde dónde se lance el comando.
    """
    entorno = os.environ if entorno is None else entorno
    config = leer_configuracion(raiz_mente)

    def valor(variable: str, clave: str, defecto: Optional[str] = None) -> Optional[str]:
        return entorno.get(variable) or config.get(clave) or defecto

    ruta_gguf = _resolver_ruta(Path(valor("MUNDO_MENTAL_GGUF", "ruta_gguf", str(RUTA_GGUF_POR_DEFECTO))), raiz_proyecto)
    explicito = valor("MUNDO_MENTAL_PROVEEDOR", "proveedor")
    proveedor = (explicito or ("gguf" if ruta_gguf.is_file() else "http")).lower()
    if not explicito and proveedor == "http":
        logger.info("No hay modelo GGUF en %s: se usa el proveedor http (indica MUNDO_MENTAL_GGUF o MUNDO_MENTAL_PROVEEDOR).", ruta_gguf)

    if proveedor == "guionado":
        # Sin LLM: respuestas fijas de un archivo JSON (lista de textos). Sirve para demos y pruebas de extremo a extremo.
        origen = valor("MUNDO_MENTAL_RESPUESTAS", "respuestas")
        if isinstance(origen, list):
            return ModeloGuionado(origen)
        if not origen:
            raise ValueError("El proveedor 'guionado' necesita MUNDO_MENTAL_RESPUESTAS (archivo JSON con una lista de textos)")
        respuestas = json.loads(Path(origen).read_text(encoding="utf-8"))
        if not isinstance(respuestas, list):
            raise ValueError(f"{origen} debe contener una lista de respuestas")
        return ModeloGuionado(respuestas)
    if proveedor == "gguf":
        return ModeloLocalGGUF(ruta_gguf)
    if proveedor == "http":
        return ModeloHTTP(
            url_base=valor("MUNDO_MENTAL_API_URL", "url", "http://127.0.0.1:11434/v1"),
            modelo=valor("MUNDO_MENTAL_MODELO", "modelo", MODELO_HTTP_POR_DEFECTO),
            api_key=valor("MUNDO_MENTAL_API_KEY", "api_key", "local"),
            max_llamadas=max_llamadas,
        )
    raise ValueError(f"Proveedor de modelo desconocido: {proveedor!r} (usa 'http', 'gguf' o 'guionado')")
