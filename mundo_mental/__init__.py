"""Mundo Mental: Sistema cognitivo modular neurosimbólico y auto-evolutivo.

Los nombres públicos se importan de forma perezosa (PEP 562): `from mundo_mental import Corazon` sigue funcionando,
pero importar un submódulo ligero (p. ej. en los subprocesos del evaluador) no arrastra numpy ni todo el paquete.
"""
from __future__ import annotations

import importlib
from typing import Any, Dict, List

_ORIGEN: Dict[str, str] = {
    "Alarma": "tipos",
    "CasoPrueba": "tipos",
    "DictamenEvidencia": "tipos",
    "Impulso": "tipos",
    "NivelAlarma": "tipos",
    "OrdenDeTrabajo": "tipos",
    "Pregunta": "tipos",
    "ResultadoExperimento": "tipos",
    "Urgencia": "tipos",
    "VeredictoCuriosidad": "tipos",
    "Autoridad": "autoridad",
    "BibliotecaV3": "biblioteca_v3",
    "Configuracion": "biblioteca_v3",
    "EmbeddingsHibridos": "biblioteca_v3",
    "IndiceLSH": "biblioteca_v3",
    "CerebroLocal": "cerebro_local",
    "CirujanoAST": "cirujano_ast",
    "Curiosidad": "curiosidad",
    "GeneradorEntradasAdversarias": "curiosidad",
    "GeneradorEstrategiasFuzzing": "curiosidad",
    "ValidadorEvidencia": "evidencia",
    "GenomaVivo": "genoma_vivo",
    "BuzonAlarmas": "observacion",
    "Centinela": "observacion",
    "Guardian": "observacion",
    "ConfiguracionLLM": "razonador",
    "RazonadorHTTP": "razonador",
    "crear_razonador": "razonador",
    "Bandeja": "sistema_nervioso",
    "SistemaNervioso": "sistema_nervioso",
    "PerfiladorDeRendimiento": "tierra",
    "TierraViva": "tierra",
    "crear_tierra": "tierra",
    "Corazon": "corazon",
}

__all__ = sorted(_ORIGEN)


def __getattr__(nombre: str) -> Any:
    modulo = _ORIGEN.get(nombre)
    if modulo is None:
        raise AttributeError(f"module 'mundo_mental' has no attribute {nombre!r}")
    valor = getattr(importlib.import_module(f"mundo_mental.{modulo}"), nombre)
    globals()[nombre] = valor  # caché: el siguiente acceso no pasa por aquí
    return valor


def __dir__() -> List[str]:
    return sorted(set(globals()) | set(_ORIGEN))
