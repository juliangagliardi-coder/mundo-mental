"""Script ejecutable: Audita estática y dinámicamente el repositorio de Mundo Mental y emite el informe de Triage."""
import json
import sys
from pathlib import Path

from mundo_mental.escaner_ast import EscanerASTIndustrial, SeveridadPeligro
from mundo_mental.triage_evolutivo import MotorTriageEvolutivo


def imprimir_separador(titulo: str = "") -> None:
    ancho = 85
    if titulo:
        espacio = (ancho - len(titulo) - 2) // 2
        print("=" * espacio + f" {titulo} " + "=" * espacio)
    else:
        print("=" * ancho)


def main() -> int:
    print("\n" + "=" * 85)
    print("      MUNDO MENTAL · AUDITORÍA ESTÁTICA Y TRIAGE EVOLUTIVO DE ARQUITECTURA         ")
    print("=" * 85)

    raiz = Path(".").resolve()
    print(f"Directorio de inspección: {raiz}")

    print("\n1. Escaneando árboles sintácticos (AST), grafos de llamadas y métricas Halstead...")
    escaner = EscanerASTIndustrial(raiz)
    modulos = escaner.escanear_directorio("mundo_mental")

    if not modulos:
        print("Error: No se encontraron módulos en 'mundo_mental/'.")
        return 1

    total_lineas = sum(m.total_lineas for m in modulos.values())
    total_funciones = sum(m.total_funciones for m in modulos.values())
    total_anti_patrones = sum(len(m.anti_patrones_globales) for m in modulos.values())

    print(f"   -> Módulos auditados         : {len(modulos)}")
    print(f"   -> Líneas de código reales   : {total_lineas}")
    print(f"   -> Funciones indexadas       : {total_funciones}")
    print(f"   -> Anti-patrones detectados  : {total_anti_patrones}")

    # 2. Desglose de Anti-Patrones encontrados
    print("\n2. Peligros algorítmicos identificados en el código:")
    imprimir_separador("REGISTRO DE INEFICIENCIAS DETECTADAS")
    print(f"{'Severidad':<10} | {'Archivo':<28} | {'Línea':<6} | {'Tipo de Anti-Patrón':<28}")
    print("-" * 85)

    hay_patrones = False
    for mod in modulos.values():
        for p in mod.anti_patrones_globales:
            hay_patrones = True
            color = "[!]" if p.severidad in (SeveridadPeligro.CRITICA, SeveridadPeligro.ALTA) else "[*]"
            print(f"{p.severidad.value:<10} | {mod.ruta_archivo:<28} | {p.linea:<6} | {p.tipo:<28}")
    if not hay_patrones:
        print("   (No se detectaron anti-patrones críticos en el código actual)")
    print("-" * 85)

    # 3. Compilación de Triage para Corazón
    print("\n3. Calculando Matriz de Triage Evolutivo (Prioridad de Refactorización):")
    triage = MotorTriageEvolutivo(raiz)
    candidatos = triage.compilar_candidatos(limite_candidatos=5)

    imprimir_separador("OBJETIVOS DE CIRUGÍA PRIORIZADOS PARA CORAZÓN")
    print(f"{'Rank':<5} | {'Score':<7} | {'Función':<30} | {'Archivo':<20} | {'Motivo':<15}")
    print("-" * 85)

    for i, c in enumerate(candidatos, start=1):
        print(f"#{i:<4} | {c.puntuacion_triage:<7.1f} | {c.funcion:<30} | {c.archivo:<20} | {c.motivo_prioridad[:15]}")
    print("-" * 85)

    # 4. Generación de Orden de Trabajo formal para el primer candidato
    if candidatos:
        primer_objetivo = candidatos[0]
        orden = triage.emitir_orden_de_trabajo_formal(primer_objetivo)
        print(f"\n[+] Orden de Trabajo Formal generada para el Objetivo #1:")
        print(f"    - ID Orden   : {orden.id_orden}")
        print(f"    - Función    : {orden.nombre_funcion} ({orden.modulo_objetivo})")
        print(f"    - Instrucción: {primer_objetivo.instruccion_refactor}")

        # Persistir informe formal en .mente
        dir_mente = raiz / ".mente" / "auditoria"
        dir_mente.mkdir(parents=True, exist_ok=True)
        ruta_reporte = dir_mente / "informe_triage.json"
        
        datos_guardar = {
            "momento": orden.fecha,
            "metricas_globales": {
                "modulos": len(modulos),
                "lineas": total_lineas,
                "funciones": total_funciones,
                "anti_patrones": total_anti_patrones
            },
            "candidatos": [
                {
                    "funcion": c.funcion,
                    "archivo": c.archivo,
                    "score": c.puntuacion_triage,
                    "complejidad_ciclomatica": c.complejidad_ciclomatica,
                    "complejidad_cognitiva": c.complejidad_cognitiva,
                    "motivo": c.motivo_prioridad,
                    "instruccion": c.instruccion_refactor
                }
                for c in candidatos
            ]
        }
        ruta_reporte.write_text(json.dumps(datos_guardar, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"    - Informe guardado en: {ruta_reporte.resolve()}")

    print("\n" + "=" * 85)
    print("Auditoría completada exitosamente. Corazón dispone de objetivos de cirugía demostrados.")
    print("=" * 85)
    return 0


if __name__ == "__main__":
    sys.exit(main())