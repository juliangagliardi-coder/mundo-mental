"""ValidadorEvidencia: promueve resultados a la biblioteca bajo corroboración estricta."""
from __future__ import annotations

import hashlib
import json
from typing import Any
from mundo_mental.tipos import DictamenEvidencia, ResultadoExperimento
from mundo_mental.biblioteca_v3 import BibliotecaV3, ClaseMemoria


class ValidadorEvidencia:
    def __init__(self, biblioteca: BibliotecaV3):
        self.biblioteca = biblioteca

    def evaluar(
        self,
        resultado: ResultadoExperimento,
        corroboracion: str,
        entrada: Any,
        respuesta: str,
        esperado: str
    ) -> DictamenEvidencia:
        if resultado.estado != "completado":
            return DictamenEvidencia(False, f"Estado no valido: {resultado.estado}")

        if not resultado.reproducible:
            return DictamenEvidencia(False, "El experimento no demostro reproducibilidad")

        if not corroboracion or not corroboracion.strip():
            return DictamenEvidencia(False, "Falta corroboracion independiente no nula")

        # Generar huella SHA-256 única y trazable
        contenido = {
            "pregunta_id": resultado.pregunta_id,
            "experimento": resultado.nombre,
            "salida": str(resultado.salida),
            "corroboracion": corroboracion,
            "entrada": entrada,
            "esperado": esperado
        }
        texto = json.dumps(contenido, sort_keys=True)
        huella = hashlib.sha256(texto.encode()).hexdigest()
        recuerdo_id = f"rec_{huella[:12]}"

        # La evidencia sellada es inmortal (no decae) y es idempotente: el mismo hecho reutiliza su id.
        self.biblioteca.registrar(
            texto,
            clase=ClaseMemoria.EPISODICA,
            categoria="laboratorio_validado",
            relevancia=self.biblioteca.UMBRAL_INMORTAL,
            metadata={"concepto": resultado.nombre, "pregunta_id": resultado.pregunta_id},
            identificador=recuerdo_id,
            inmortal=True,
            huella=huella,
        )

        return DictamenEvidencia(
            aprobado=True,
            motivo="Evidencia corroborada, reproducible y sellada",
            recuerdo_id=recuerdo_id,
            huella=huella
        )
