"""Cierra el Camino 1: Cirugía física directa en disco sobre mundo_mental/sistema_nervioso.py y verificación."""
from pathlib import Path
from mundo_mental.cirujano_ast import CirujanoAST
from mundo_mental.autoridad import Autoridad
from mundo_mental.observacion import Guardian, Centinela

def main():
    print("=" * 85)
    print("      MUNDO MENTAL · SELLADO DE AUTO-OPTIMIZACIÓN EN PRODUCCIÓN (CAMINO 1)       ")
    print("=" * 85)
    
    raiz = Path(".mente")
    guardian = Guardian(raiz)
    autoridad = Autoridad(raiz, Centinela(guardian.buzon), guardian)
    
    ruta_archivo = Path("mundo_mental/sistema_nervioso.py").resolve()
    codigo_original = ruta_archivo.read_text(encoding="utf-8")
    
    # 1. El método optimizado canónico con destinatarios.update() O(N)
    NUEVO_METODO_PUBLICAR = '''def publicar(self, impulso: Impulso) -> int:
        self.historial_trazas.append(impulso)
        if len(self.historial_trazas) > 500:
            self.historial_trazas.pop(0)

        entregas = 0
        destinatarios = set()
        for tema in impulso.temas:
            destinatarios.update(self._suscripciones.get(tema, ()))

        for receptor in destinatarios:
            intentos = 0
            exito = False
            while intentos < self.max_reintentos and not exito:
                try:
                    receptor(impulso)
                    entregas += 1
                    exito = True
                except Exception as err:
                    intentos += 1
                    if intentos >= self.max_reintentos:
                        self.cuarentena.append({
                            "impulso": impulso,
                            "error": str(err),
                            "receptor": getattr(receptor, "__name__", str(receptor)),
                        })
        return entregas'''

    print("1. Abriendo transacción física en disco bajo Autoridad 2.0...")
    tx = autoridad.iniciar_transaccion_fisica("corazon", ruta_archivo)
    
    try:
        # 2. Cirugía AST atómica
        print("2. CirujanoAST sustituyendo el método 'publicar' en mundo_mental/sistema_nervioso.py...")
        nuevo_contenido = CirujanoAST.reemplazar_funcion_en_fuente(
            codigo_original, "publicar", NUEVO_METODO_PUBLICAR
        )
        CirujanoAST.escribir_archivo_atomico(ruta_archivo, nuevo_contenido)
        
        # 3. Observación ejecuta la suite completa de 14 tests
        print("3. Observación ejecutando la suite de 14 tests sobre el código modificado...")
        tests_ok, salida_tests = guardian.ejecutar_suite_de_pruebas(Path("tests"))
        
        if not tests_ok:
            print("   [!] REGRESIÓN DETECTADA. Ejecutando rollback físico inmediato...")
            autoridad.revertir_transaccion_fisica(tx.id_transaccion, motivo="Tests fallaron tras cirugía.")
            print("Archivo restaurado al estado previo intacto.")
            return 1

        # 4. Confirmación formal
        confirmacion = autoridad.confirmar_transaccion_fisica(tx.id_transaccion)
        print("\n" + "=" * 85)
        print("                 TRANSACCIÓN FÍSICA CONFIRMADA POR AUTORIDAD                     ")
        print("=" * 85)
        print(f"Estado          : ADOPTADO FORMALMENTE")
        print(f"ID Transacción  : {confirmacion['id_transaccion']}")
        print(f"Archivo mutado  : {confirmacion['archivo_objetivo']}")
        print(f"SHA-256 Previo  : {confirmacion['sha256_previo']}")
        print(f"SHA-256 Actual  : {confirmacion['sha256_posterior']}")
        print("Suite de Tests  : 14/14 tests en OK sobre el código de producción.")
        print("=" * 85)
        return 0

    except Exception as e:
        autoridad.revertir_transaccion_fisica(tx.id_transaccion, motivo=f"Excepción: {e}")
        print(f"Fallo durante la cirugía: {e}")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())