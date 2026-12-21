"""Demostración ejecutable de auto-reescritura física en disco con reversa constitucional."""
from pathlib import Path
from mundo_mental import (
    Autoridad,
    Centinela,
    CerebroLocal,
    Corazon,
    Curiosidad,
    Guardian,
    TierraViva,
)

# Módulo real que se escribirá físicamente en disco y que será mutado por la IA
CONTENIDO_MODULO_INICIAL = '''"""Módulo operativo sujeto a evolución física."""

def funcion_auxiliar_estable():
    return "preservada"

def consolidar_registros_duplicados(registros):
    resultado = []
    for r in registros:
        duplicado = False
        for x in resultado:
            if x["id"] == r["id"]:
                duplicado = True
                break
        if not duplicado:
            resultado.append(r)
    return resultado
'''

def main():
    print("=" * 80)
    print("     MUNDO MENTAL · DEMOSTRACIÓN DE AUTO-REESCRITURA FÍSICA EN DISCO          ")
    print("=" * 80)
    
    raiz = Path(".mente")
    guardian = Guardian(raiz)
    autoridad = Autoridad(raiz, Centinela(guardian.buzon), guardian)
    curiosidad = Curiosidad(raiz, guardian.buzon)
    
    print("1. Cargando Cerebro Local Qwen2.5-Coder-0.5B en memoria...")
    cerebro = CerebroLocal("modelos/qwen2.5-coder-0.5b.gguf")
    corazon = Corazon(autoridad, cerebro, curiosidad)
    tierra = TierraViva(raiz, autoridad, None, cerebro)

    # 1. Crear el archivo físico en disco
    ruta_modulo = Path("mundo_mental/modulo_evolutivo.py")
    ruta_modulo.write_text(CONTENIDO_MODULO_INICIAL, encoding="utf-8")
    print(f"\n2. Archivo físico preparado en disco: {ruta_modulo.resolve()}")

    # 2. Tierra perfila la operación ejecutándola en un bucle operativo
    print("3. Tierra ejecutando latidos y perfilando latencia...")
    registros_prueba = [{"id": f"reg_{i % 25}", "valor": i} for i in range(120)]
    
    ns_inicial = {}
    exec(ruta_modulo.read_text(encoding="utf-8"), {}, ns_inicial)
    fn_inicial = ns_inicial["consolidar_registros_duplicados"]

    for _ in range(25):
        tierra.perfilar_operacion("consolidar_registros_duplicados", fn_inicial, registros_prueba)

    # 3. Tierra emite orden de trabajo
    catalogo = {"consolidar_registros_duplicados": ruta_modulo.read_text(encoding="utf-8")}
    ordenes = tierra.diagnosticar_y_emitir_ordenes(catalogo)
    
    if not ordenes:
        print("   [!] No se detectó cuello de botella.")
        return

    orden = ordenes[0]
    print(f"   -> Cuello de botella detectado en: {orden.nombre_funcion}")
    print(f"   -> Motivo: {orden.motivo}")

    # 4. Corazón ejecuta la reforma física en disco
    print("\n4. Corazón aplicando cirugía AST física con fiscalización de Curiosidad...")
    semillas = [
        (registros_prueba[:10],),
        ([],),
        ([{"id": "a"}, {"id": "a"}],)
    ]
    
    dictamen = corazon.ejecutar_reforma_fisica(
        ruta_archivo=ruta_modulo,
        orden=orden,
        entradas_semilla=semillas,
        directorio_tests=Path("tests"),
        max_reintentos=3
    )

    print("\n" + "=" * 80)
    print("                      DICTAMEN DE AUTORIDAD Y DISCO                          ")
    print("=" * 80)
    print(f"Resultado final : {dictamen['resultado']}")
    
    if dictamen["resultado"] == "adoptado_y_escrito_en_disco":
        reforma = dictamen["reforma"]
        print(f"ID Transacción  : {reforma['id_transaccion']}")
        print(f"SHA-256 Previo  : {reforma['sha256_previo']}")
        print(f"SHA-256 Actual  : {reforma['sha256_posterior']}")
        print(f"Aceleración     : {reforma['aceleracion_pct']}")
        print(f"Tiempo Original : {reforma['tiempo_orig_s']}")
        print(f"Tiempo Nuevo    : {reforma['tiempo_nuevo_s']}")
        print("\n--- CONTENIDO FÍSICO FINAL DEL ARCHIVO EN DISCO ---")
        print(ruta_modulo.read_text(encoding="utf-8"))
        print("-" * 50)
        print("¡El archivo en disco fue mutado quirúrgicamente sin romper el repositorio!")
    else:
        print(f"Motivo: {dictamen.get('motivo')}")
    print("=" * 80)

if __name__ == "__main__":
    main()