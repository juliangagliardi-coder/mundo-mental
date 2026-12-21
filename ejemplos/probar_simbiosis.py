"""Prueba de Simbiosis: Tierra detecta cuello de botella -> Corazón refactoriza -> Curiosidad fiscaliza."""
from pathlib import Path
from mundo_mental import Autoridad, Centinela, CerebroLocal, Corazon, Curiosidad, Guardian, TierraViva

# Función deliberadamente cuadrática que simula un filtro de eventos lento en el Sistema Nervioso
CODIGO_SISTEMA_NERVIOSO_LENTO = '''def filtrar_eventos_prioritarios(eventos, umbral_prioridad):
    resultado = []
    for ev in eventos:
        es_duplicado = False
        for r in resultado:
            if r["id"] == ev["id"]:
                es_duplicado = True
                break
        if not es_duplicado and ev.get("prioridad", 0) >= umbral_prioridad:
            resultado.append(ev)
    return resultado'''

def main():
    print("=" * 80)
    print("        MUNDO MENTAL · SIMBIOSIS REAL (TIERRA + CORAZÓN + CURIOSIDAD 2.0)       ")
    print("=" * 80)
    raiz = Path(".mente")
    guardian = Guardian(raiz)
    autoridad = Autoridad(raiz, Centinela(guardian.buzon), guardian)
    
    print("1. Inicializando Cerebro Local (Qwen2.5-Coder-0.5B)...")
    cerebro = CerebroLocal("modelos/qwen2.5-coder-0.5b.gguf")
    curiosidad = Curiosidad(raiz, guardian.buzon)
    corazon = Corazon(autoridad, cerebro, curiosidad)
    tierra = TierraViva(raiz, autoridad, None, cerebro)

    # 1. Tierra ejecutando y perfilando
    print("\n2. Tierra ejecutando latidos y perfilando operaciones del sistema...")
    eventos_simulados = [
        {"id": f"ev_{i % 30}", "prioridad": (i * 7) % 10, "datos": "impulse_payload"}
        for i in range(150)
    ]
    
    ns = {}
    exec(CODIGO_SISTEMA_NERVIOSO_LENTO, {}, ns)
    fn_filtrar = ns["filtrar_eventos_prioritarios"]

    # Tierra ejecuta 25 veces la función lenta
    for _ in range(25):
        tierra.perfilar_operacion("filtrar_eventos_prioritarios", fn_filtrar, eventos_simulados, 5)

    # 2. Tierra emite la orden de trabajo para Corazón
    catalogo = {"filtrar_eventos_prioritarios": CODIGO_SISTEMA_NERVIOSO_LENTO}
    ordenes = tierra.diagnosticar_y_emitir_ordenes(catalogo)
    
    if not ordenes:
        print("   [!] No se detectaron cuellos de botella por encima del umbral.")
        return

    orden = ordenes[0]
    print(f"   -> Tierra detectó cuello de botella en: {orden.nombre_funcion}")
    print(f"   -> ID de Orden: {orden.id_orden}")
    print(f"   -> Motivo: {orden.motivo}")

    # 3. Corazón procesa la orden y Curiosidad 2.0 ataca la propuesta con Fuzzing
    print("\n3. Corazón refactorizando bajo el asedio destructivo de Curiosidad 2.0 (150 casos)...")
    semillas = [
        (eventos_simulados[:10], 4),
        ([], 0),
        ([{"id": "a", "prioridad": 10}, {"id": "a", "prioridad": 10}], 5),
        ([{"id": "z", "prioridad": 1}], 10)
    ]
    
    resultado = corazon.procesar_orden_de_tierra(orden, semillas, max_reintentos=3)

    print("\n" + "=" * 80)
    print("                           DICTAMEN DE AUTORIDAD                                ")
    print("=" * 80)
    print(f"Resultado final : {resultado['resultado']}")
    if resultado["resultado"] == "adoptado":
        print(f"Autoridad       : {resultado['autoridad']}")
        print(f"Aceleración     : {resultado['aceleracion_pct']}")
        print(f"Tiempo original : {resultado['tiempo_orig_s']}")
        print(f"Tiempo nuevo    : {resultado['tiempo_nuevo_s']}")
        print("\nCódigo optimizado y verificado contra 150 pruebas de Curiosidad:")
        print(resultado["codigo_adoptado"])
    else:
        print(f"Motivo del rechazo: {resultado.get('motivo')}")
    print("=" * 80)

if __name__ == "__main__":
    main()