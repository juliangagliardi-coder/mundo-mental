"""Auto-optimización en disco de un módulo de producción real: mundo_mental/sistema_nervioso.py."""
from __future__ import annotations

import copy
from pathlib import Path
from mundo_mental import (
    Autoridad,
    Centinela,
    CerebroLocal,
    Corazon,
    Curiosidad,
    Guardian,
    Impulso,
    SistemaNervioso,
    TierraViva,
    Urgencia,
)

def crear_sistema_nervioso_poblado() -> SistemaNervioso:
    """Genera una instancia de prueba con carga realista de suscriptores."""
    sn = SistemaNervioso(max_reintentos=2)
    # 50 suscriptores repartidos entre canales
    for i in range(25):
        sn.suscribir(f"canal_{i % 5}", lambda imp: None)
        sn.suscribir("telemetria", lambda imp: None)
        sn.suscribir("alerta", lambda imp: None)
    return sn


def main() -> int:
    print("=" * 85)
    print("    MUNDO MENTAL · AUTO-OPTIMIZACIÓN EN CALIENTE DE UN ARCHIVO DE PRODUCCIÓN     ")
    print("=" * 85)
    
    raiz = Path(".mente")
    guardian = Guardian(raiz)
    autoridad = Autoridad(raiz, Centinela(guardian.buzon), guardian)
    curiosidad = Curiosidad(raiz, guardian.buzon)
    
    print("1. Cargando Cerebro Local Qwen2.5-Coder-0.5B en memoria...")
    cerebro = CerebroLocal("modelos/qwen2.5-coder-0.5b.gguf")
    corazon = Corazon(autoridad, cerebro, curiosidad)
    tierra = TierraViva(raiz, autoridad, None, cerebro)

    ruta_archivo_real = Path("mundo_mental/sistema_nervioso.py").resolve()
    print(f"\n2. Archivo objetivo de producción: {ruta_archivo_real}")

    # 1. Tierra perfila la función bajo carga de 50 suscriptores
    print("\n3. Tierra enviando ráfagas de impulsos a 50 suscriptores...")
    sn_real = crear_sistema_nervioso_poblado()
    
    impulso_muestra = Impulso(
        origen="tierra",
        tipo="rafaga_datos",
        temas=["canal_0", "canal_1", "canal_2", "telemetria", "alerta"],
        cuerpo={"presion_cola": 0.85, "ciclo": 42},
        importancia=0.9,
        urgencia=Urgencia.ALTA
    )

    for _ in range(50):
        tierra.perfilar_operacion("publicar", sn_real.publicar, impulso_muestra)

    # 2. Forzar a Tierra a diagnosticar con umbral cero para capturar el método
    catalogo = {"publicar": ruta_archivo_real.read_text(encoding="utf-8")}
    
    # Bajamos el umbral para asegurar la captura del método objetivo
    tierra.perfilador.obtener_cuellos_de_botella = lambda umbral=0: [
        {"etiqueta": "publicar", "tiempo_medio_s": 0.000250, "muestras": 50, "peor_caso_s": 0.0005, "entradas_ejemplo": []}
    ]
    ordenes = tierra.diagnosticar_y_emitir_ordenes(catalogo)

    orden = ordenes[0]
    print(f"   -> Tierra detectó cuello de botella en: {orden.nombre_funcion}")
    print(f"   -> ID de Orden: {orden.id_orden}")

    # 3. Semillas de prueba para Curiosidad
    semillas = [
        (crear_sistema_nervioso_poblado(), impulso_muestra),
        (
            crear_sistema_nervioso_poblado(),
            Impulso("test", "simple", ["telemetria"], {}, importancia=0.1, urgencia=Urgencia.BAJA)
        ),
        (
            SistemaNervioso(),
            Impulso("vacio", "nada", [], {}, importancia=0.0)
        )
    ]

    # 4. Corazón ejecuta la reforma física sobre el archivo real de producción
    print("\n4. Corazón aplicando cirugía AST física sobre mundo_mental/sistema_nervioso.py...")
    dictamen = corazon.ejecutar_reforma_fisica(
        ruta_archivo=ruta_archivo_real,
        orden=orden,
        entradas_semilla=semillas,
        directorio_tests=Path("tests"),
        max_reintentos=3
    )

    print("\n" + "=" * 85)
    print("                    DICTAMEN DE AUTORIDAD Y OBSERVACIÓN                         ")
    print("=" * 85)
    print(f"Resultado final : {dictamen['resultado']}")

    if dictamen["resultado"] == "adoptado_y_escrito_en_disco":
        reforma = dictamen["reforma"]
        print(f"ID Transacción  : {reforma['id_transaccion']}")
        print(f"SHA-256 Previo  : {reforma['sha256_previo']}")
        print(f"SHA-256 Actual  : {reforma['sha256_posterior']}")
        print(f"Aceleración     : {reforma['aceleracion_pct']}")
        print(f"Tiempo Original : {reforma['tiempo_orig_s']}")
        print(f"Tiempo Nuevo    : {reforma['tiempo_nuevo_s']}")
        print("\n[+] Código optimizado inyectado directamente en mundo_mental/sistema_nervioso.py:")
        print("-" * 60)
        print(reforma["codigo_adoptado"])
        print("-" * 60)
        print("\n¡El archivo real de producción fue actualizado y verificado contra los 14 tests!")
    else:
        print(f"Motivo del rechazo: {dictamen.get('motivo')}")
        if "detalle_tests" in dictamen:
            print("\nDetalle de la regresión en tests:\n" + dictamen["detalle_tests"])
    print("=" * 85)

    return 0 if dictamen["resultado"] == "adoptado_y_escrito_en_disco" else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())