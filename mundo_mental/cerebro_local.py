"""Motor de inferencia en proceso para modelos GGUF (compatibilidad; lo nuevo está en `mundo_mental.modelos`)."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from mundo_mental.modelos import extraer_codigo

try:
    from llama_cpp import Llama
    HAY_LLAMA = True
except ImportError:
    HAY_LLAMA = False


class CerebroLocal:
    def __init__(self, ruta_modelo: str | Path = "modelos/qwen2.5-coder-0.5b.gguf", n_ctx: int = 2048):
        self.ruta = Path(ruta_modelo)
        if not HAY_LLAMA:
            raise RuntimeError("Falta llama-cpp-python. Instálalo con pip.")
        if not self.ruta.exists():
            raise FileNotFoundError(f"No se encuentra el archivo del modelo en: {self.ruta}")

        self.llm = Llama(
            model_path=str(self.ruta),
            n_ctx=n_ctx,
            n_threads=4,
            verbose=False
        )

    def transformar_codigo(
        self,
        prompt_instruccion: str,
        codigo_origen: str,
        temperatura: float = 0.1
    ) -> Optional[str]:
        sistema = (
            "Eres el aspecto Corazón de Mundo Mental: un compilador semántico y optimizador de código. "
            "Tu tarea es reescribir la función según la instrucción, asegurando idéntica salida lógica. "
            "Responde ÚNICAMENTE con el bloque ```python ... ``` sin explicaciones ni texto adicional."
        )
        mensajes = [
            {"role": "system", "content": sistema},
            {"role": "user", "content": f"{prompt_instruccion}\n\nCódigo actual:\n```python\n{codigo_origen}\n```"}
        ]

        salida = self.llm.create_chat_completion(
            messages=mensajes,
            temperature=temperatura,
            max_tokens=1024
        )
        return extraer_codigo(salida["choices"][0]["message"]["content"])

    def generar(self, sistema: str, usuario: str, temperatura: float = 0.2) -> Optional[str]:
        """Interfaz `ModeloCodigo` (ver `mundo_mental.modelos`)."""
        salida = self.llm.create_chat_completion(
            messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}],
            temperature=temperatura,
            max_tokens=1024,
        )
        return salida["choices"][0]["message"]["content"]
