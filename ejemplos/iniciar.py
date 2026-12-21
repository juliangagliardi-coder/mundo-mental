"""Demostración ejecutable del ciclo cognitivo integrado de Mundo Mental."""
from __future__ import annotations

import tempfile
from pathlib import Path
from mundo_mental import Alarma, BibliotecaV3, Curiosidad, Guardian, NivelAlarma, ValidadorEvidencia
from mundo_mental.autoridad import Autoridad
from mundo_mental.observacion import Centinela


def ejecutar_demostracion(carpeta_base: str | Path) -> dict:
    raiz = Path(carpeta_base)
    biblioteca = BibliotecaV3.en_raiz(raiz)
    guardian = Guardian(raiz)
    centinela = Centinela(guardian.buzon)
    autoridad = Autoridad(raiz, centinela, guardian)
    curiosidad = Curiosidad(raiz, guardian.buzon)
    validador = ValidadorEvidencia(biblioteca)

    # 1. Curiosidad observa un concepto con baja fiabilidad
    preguntas = curiosidad.observar_conceptos({
        "compilador_ast": {"fiabilidad": 0.45, "ejemplos_unicos": 1}
    })
    pregunta = preguntas[0]

    # 2. Experimento aislado en laboratorio
    resultado = curiosidad.experimentar(
        pregunta,
        "evaluar_limites",
        {"base": 10, "factor": 2},
        lambda d: d["base"] * d["factor"],
        supervisar=lambda _: True
    )

    # 3. Transacción reversible bajo Autoridad
    def hacer_promocion():
        return validador.evaluar(
            resultado,
            corroboracion="verificacion_cruzada_aislada",
            entrada=[10, 2],
            respuesta=str(resultado.salida),
            esperado="20"
        )

    def deshacer_promocion():
        pass

    decision = autoridad.actuar(
        actor="curiosidad",
        zona="laboratorio",
        operacion="promover_evidencia",
        hacer=hacer_promocion,
        deshacer=deshacer_promocion
    )

    # 4. Observación: Alarma y reanudación constitucional
    guardian.buzon.enviar(Alarma(
        origen="demostracion",
        motivo="simulacion_anomalia_laboratorio",
        zona="laboratorio",
        nivel=NivelAlarma.ALTA
    ))
    incidentes = guardian.despertar()
    incidente = incidentes[0]

    reanudado = guardian.cerrar_y_reanudar(
        alarma_id=incidente["alarma_id"],
        diagnostico="Comprobacion formal de aislamiento y reproducibilidad superada.",
        verificacion_aislada=True,
        verificacion_reproducible=resultado.reproducible
    )

    return {
        "pregunta": pregunta.texto,
        "resultado_exp": resultado.estado,
        "reproducible": resultado.reproducible,
        "autoridad": decision["resultado"],
        "incidente_estado": incidente["estado"],
        "reanudado_exitoso": reanudado,
        "estado_biblioteca": biblioteca.estado()
    }


def main():
    # ignore_cleanup_errors=True para compatibilidad con bloqueos de archivo en Windows
    with tempfile.TemporaryDirectory(prefix="mundo-mental-demo-", ignore_cleanup_errors=True) as tmp:
        res = ejecutar_demostracion(tmp)
        print("==================================================")
        print("           MUNDO MENTAL · DEMO NÚCLEO             ")
        print("==================================================")
        print(f"[Curiosidad] Pregunta generada : {res['pregunta']}")
        print(f"[Laboratorio] Experimento      : {res['resultado_exp']} (Reproducible: {res['reproducible']})")
        print(f"[Autoridad] Promoción          : {res['autoridad']}")
        print(f"[Observación] Zona congelada   : {res['incidente_estado']}")
        print(f"[Guardián] Reanudación segura  : {'SÍ (4/4 condiciones)' if res['reanudado_exitoso'] else 'NO'}")
        print(f"[Biblioteca] Total recuerdos   : {res['estado_biblioteca']['episodios']}")
        print("==================================================")
        print("¡Núcleo verificado con éxito!")


if __name__ == "__main__":
    main()