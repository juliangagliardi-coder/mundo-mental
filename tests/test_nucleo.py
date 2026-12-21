"""Suite de pruebas unitarias del núcleo de Mundo Mental."""
import tempfile
import unittest
from pathlib import Path

from mundo_mental.autoridad import Autoridad
from mundo_mental.banco_tareas import TAREAS_BANCO
from mundo_mental.genoma_vivo import GenomaVivo
from mundo_mental.observacion import Centinela, Guardian
from mundo_mental.sistema_nervioso import Bandeja
from mundo_mental.tierra import crear_tierra
from mundo_mental.tipos import Alarma, Impulso, NivelAlarma, Urgencia


class TestMundoMentalNucleo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_sistema_nervioso_prioridad(self):
        bandeja = Bandeja(capacidad=2)
        imp_baja = Impulso("a", "t", ["x"], {}, importancia=0.1, urgencia=Urgencia.BAJA)
        imp_critica = Impulso("b", "t", ["x"], {}, importancia=0.9, urgencia=Urgencia.CRITICA)
        bandeja.depositar(imp_baja)
        bandeja.depositar(imp_critica)
        extraido = bandeja.extraer()
        self.assertEqual(extraido.origen, "b")  # La crítica debe salir primero

    def test_autoridad_rollback_ante_excepcion(self):
        guardian = Guardian(self.raiz)
        centinela = Centinela(guardian.buzon)
        autoridad = Autoridad(self.raiz, centinela, guardian)

        estado = {"valor": 10}
        def accion_con_fallo():
            estado["valor"] = 50
            raise RuntimeError("Fallo simulado en operacion")

        def revertir():
            estado["valor"] = 10

        res = autoridad.actuar("test", "temporal", "modificar", accion_con_fallo, revertir)
        self.assertEqual(res["resultado"], "fallo_y_revertido")
        self.assertEqual(estado["valor"], 10)  # Revertido intacto

    def test_guardian_cuatro_condiciones_reanudacion(self):
        guardian = Guardian(self.raiz)
        guardian.buzon.enviar(Alarma("test", "fallo_grave", "laboratorio", NivelAlarma.CRITICA))
        inc = guardian.despertar()[0]
        self.assertIn("laboratorio", guardian.zonas_congeladas)

        # Intento 1: Sin diagnóstico (debe fallar)
        self.assertFalse(guardian.cerrar_y_reanudar(inc["alarma_id"], "", True, True))
        self.assertIn("laboratorio", guardian.zonas_congeladas)

        # Intento 2: Con las 4 condiciones cumplidas
        self.assertTrue(guardian.cerrar_y_reanudar(inc["alarma_id"], "Causa aislada y resuelta", True, True))
        self.assertNotIn("laboratorio", guardian.zonas_congeladas)

    def test_genoma_decaimiento_y_proteccion(self):
        genoma = GenomaVivo(self.raiz, ciclos_por_generacion=2)
        genoma.guardar_recuerdo("rec1", "detalle", "Contenido efimero que decae")
        genoma.guardar_recuerdo("rec2", "hito", "Hito constitucional que nunca se borra")

        # Avanzar 8 generaciones
        for _ in range(16):
            genoma.contar_ciclo()

        self.assertIsNone(genoma.recuerdos["rec1"].contenido)  # Olvidado (contenido vacío)
        self.assertIsNotNone(genoma.recuerdos["rec2"].contenido)  # Inmortal

    def test_tierra_resuelve_tareas_criticas_sin_atasco(self):
        """Verifica que Tierra resuelve las 4 tareas críticas donde antes se atascaba."""
        tierra = crear_tierra(self.raiz, razonador=None)  # Modo canónico determinista
        for tarea in TAREAS_BANCO:
            exito, codigo, msg = tierra._programar_y_evaluar(tarea)
            self.assertTrue(exito, f"Fallo al resolver {tarea.id}: {msg}")
            self.assertIsNotNone(codigo)


if __name__ == "__main__":
    unittest.main()