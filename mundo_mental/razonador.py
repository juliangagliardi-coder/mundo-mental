"""Cliente HTTP local resiliente con inyección de reflexión de errores para desatasco."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class ConfiguracionLLM:
    url_base: str = "http://127.0.0.1:8080/v1"
    modelo: str = "modelo-local"
    api_key: str = "local"
    timeout: float = 30.0


class RazonadorHTTP:
    def __init__(self, config: ConfiguracionLLM, max_llamadas: int = 100):
        self.config = config
        self.max_llamadas = max_llamadas
        self.llamadas_realizadas = 0
        self.ultimo_error: Optional[str] = None

    def responder(self, mensaje_sistema: str, prompt: str, temperatura: float = 0.2) -> Optional[str]:
        if self.llamadas_realizadas >= self.max_llamadas:
            self.ultimo_error = "Presupuesto maximo de llamadas alcanzado"
            return None

        url = f"{self.config.url_base}/chat/completions"
        cuerpo = {
            "model": self.config.modelo,
            "messages": [
                {"role": "system", "content": mensaje_sistema},
                {"role": "user", "content": prompt}
            ],
            "temperature": temperatura,
            "max_tokens": 1024
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(cuerpo).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {self.config.api_key}"},
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=self.config.timeout) as res:
                self.llamadas_realizadas += 1
                datos = json.loads(res.read().decode("utf-8"))
                return datos["choices"][0]["message"]["content"]
        except urllib.error.HTTPError as err:
            try:  # el cuerpo suele explicar el motivo (p. ej. «llama-server binary not found»)
                cuerpo = err.read().decode("utf-8", errors="replace").strip()[:400]
            except Exception:
                cuerpo = ""
            self.ultimo_error = f"HTTPError: {err}" + (f" — {cuerpo}" if cuerpo else "")
            return None
        except Exception as err:
            self.ultimo_error = f"{type(err).__name__}: {err}"
            return None

    def resolver_tarea_con_reflexion(
        self,
        enunciado: str,
        nombre_funcion: str,
        intento_previo: Optional[str] = None,
        error_previo: Optional[str] = None
    ) -> Optional[str]:
        """Inyecta retroalimentación de fallos previos para evitar el atasco iterativo."""
        sistema = (
            "Eres el aspecto programador de Mundo Mental. Responde UNICAMENTE con un bloque de codigo Python valido "
            "encerrado entre ```python y ```. Sin explicaciones previas ni posteriores. La funcion debe llamarse exactamente "
            f"'{nombre_funcion}'."
        )
        prompt = f"Tarea a implementar:\n{enunciado}\n"
        if intento_previo and error_previo:
            prompt += (
                "\n[ATENCION: TU INTENTO ANTERIOR FALLO]\n"
                f"Codigo previo con fallo:\n{intento_previo}\n"
                f"Error obtenido:\n{error_previo}\n"
                "ANALIZA EL ERROR. Corrige las aserciones, limites de listas o casos extremos y genera la solucion corregida.\n"
            )

        return self.responder(sistema, prompt, temperatura=0.3 if intento_previo else 0.1)


def crear_razonador(env: Dict[str, str], max_llamadas: int = 50) -> RazonadorHTTP:
    cfg = ConfiguracionLLM(
        url_base=env.get("MUNDO_MENTAL_API_URL", "http://127.0.0.1:8080/v1"),
        modelo=env.get("MUNDO_MENTAL_MODELO", "modelo-local"),
        api_key=env.get("MUNDO_MENTAL_API_KEY", "local"),
    )
    return RazonadorHTTP(cfg, max_llamadas=max_llamadas)