"""Tests de regresión de la Fase 1: un test por cada error corregido (ver PLAN_MEJORAS.md)."""
import json
import tempfile
import typing
import unittest
from pathlib import Path
from unittest import mock

from mundo_mental.autoridad import Autoridad
from mundo_mental.banco_tareas import TAREAS_BANCO
from mundo_mental.corazon import Corazon
from mundo_mental.curiosidad import Curiosidad
from mundo_mental.genoma_vivo import GenomaVivo
from mundo_mental.observacion import Centinela, Guardian
from mundo_mental.sistema_nervioso import Bandeja
from mundo_mental.tierra import crear_tierra
from mundo_mental.tipos import Alarma, Impulso, NivelAlarma, OrdenDeTrabajo, Urgencia

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent


class BaseConTmp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def crear_autoridad(self, **kwargs) -> Autoridad:
        guardian = Guardian(self.raiz)
        return Autoridad(self.raiz, Centinela(guardian.buzon), guardian, **kwargs)


class TestIdentificadores(unittest.TestCase):
    def test_alarma_id_unico_aunque_se_creen_en_el_mismo_instante(self):
        ids = {Alarma("o", "m", "z", NivelAlarma.INFO).alarma_id for _ in range(500)}
        self.assertEqual(len(ids), 500)

    def test_impulso_derivar_propaga_correlacion_estable_no_basada_en_id_de_objeto(self):
        raiz = Impulso("a", "t", ["x"], {})
        hijo = raiz.derivar("b", "t", {})
        nieto = hijo.derivar("c", "t", {})
        self.assertEqual(hijo.correlacion_id, raiz.impulso_id)
        self.assertEqual(nieto.correlacion_id, raiz.impulso_id)
        self.assertNotIn(str(id(raiz)), raiz.impulso_id)
        self.assertNotEqual(raiz.impulso_id, Impulso("a", "t", ["x"], {}).impulso_id)

    def test_impulsos_con_los_mismos_datos_son_iguales_aunque_tengan_distinto_id(self):
        a = Impulso("a", "t", ["x"], {}, momento="2026-01-01T00:00:00+00:00")
        b = Impulso("a", "t", ["x"], {}, momento="2026-01-01T00:00:00+00:00")
        self.assertNotEqual(a.impulso_id, b.impulso_id)
        self.assertEqual(a, b)


class TestBandeja(unittest.TestCase):
    def test_bandeja_llena_desaloja_el_impulso_de_menor_prioridad_real(self):
        bandeja = Bandeja(capacidad=3)
        # En el heap resultante el último elemento del arreglo (ALTA) no es el peor (BAJA).
        for origen, urgencia in (("critica", Urgencia.CRITICA), ("baja", Urgencia.BAJA), ("alta", Urgencia.ALTA)):
            self.assertTrue(bandeja.depositar(Impulso(origen, "t", ["x"], {}, importancia=0.0, urgencia=urgencia)))

        aceptado = bandeja.depositar(Impulso("media", "t", ["x"], {}, importancia=0.0, urgencia=Urgencia.MEDIA))

        self.assertTrue(aceptado)
        extraidos = []
        while len(bandeja):
            extraidos.append(bandeja.extraer().origen)
        self.assertEqual(extraidos, ["critica", "alta", "media"])  # "baja" fue el desalojado

    def test_bandeja_llena_rechaza_impulso_peor_que_todos(self):
        bandeja = Bandeja(capacidad=2)
        for origen in ("a", "b"):
            bandeja.depositar(Impulso(origen, "t", ["x"], {}, importancia=0.0, urgencia=Urgencia.ALTA))
        self.assertFalse(bandeja.depositar(Impulso("c", "t", ["x"], {}, importancia=0.0, urgencia=Urgencia.BAJA)))
        self.assertEqual(len(bandeja), 2)


class TestGenomaVivo(BaseConTmp):
    def test_genoma_corrupto_se_aparta_y_no_se_sobrescribe(self):
        archivo = self.raiz / "genoma" / "genoma.json"
        archivo.parent.mkdir(parents=True)
        archivo.write_text("{ esto no es json", encoding="utf-8")
        alarmas = []

        genoma = GenomaVivo(self.raiz, callback_alarma=lambda msg, nivel: alarmas.append((msg, nivel)))

        self.assertEqual(genoma.recuerdos, {})
        self.assertEqual(len(alarmas), 1)
        self.assertEqual(alarmas[0][1], NivelAlarma.CRITICA)
        corrupto = archivo.with_name("genoma.json.corrupto")
        self.assertEqual(genoma.archivo_corrupto, corrupto)
        self.assertEqual(corrupto.read_text(encoding="utf-8"), "{ esto no es json")

        # Persistir después no destruye la copia corrupta.
        genoma.guardar_recuerdo("r1", "detalle", "contenido")
        self.assertEqual(corrupto.read_text(encoding="utf-8"), "{ esto no es json")
        self.assertIn("r1", GenomaVivo(self.raiz).recuerdos)

    def test_dos_corrupciones_seguidas_no_pisan_la_copia_anterior(self):
        archivo = self.raiz / "genoma" / "genoma.json"
        archivo.parent.mkdir(parents=True)
        for texto in ("primero", "segundo"):
            archivo.write_text(texto, encoding="utf-8")
            GenomaVivo(self.raiz)
        contenidos = sorted(p.read_text(encoding="utf-8") for p in archivo.parent.glob("genoma.json.corrupto*"))
        self.assertEqual(contenidos, ["primero", "segundo"])

    def test_los_recuerdos_sobreviven_a_un_reinicio_y_no_quedan_temporales(self):
        genoma = GenomaVivo(self.raiz)
        genoma.guardar_recuerdo("r1", "detalle", "original")
        genoma.guardar_recuerdo("r2", "hito", "inmortal")

        reiniciado = GenomaVivo(self.raiz)

        self.assertEqual(set(reiniciado.recuerdos), {"r1", "r2"})
        self.assertTrue(reiniciado.recuerdos["r2"].protegido_para_siempre)
        self.assertEqual(list(self.raiz.rglob(".tmp_*")), [])

    def test_guardar_recuerdo_no_pisa_un_recuerdo_ajeno_de_la_biblioteca_compartida(self):
        from mundo_mental.biblioteca_v3 import BibliotecaV3
        biblioteca = BibliotecaV3.en_raiz(self.raiz)
        biblioteca.registrar_episodio("evidencia sellada", identificador="rec_ab12", inmortal=True)
        genoma = GenomaVivo(self.raiz, biblioteca=biblioteca)

        with self.assertRaises(ValueError):
            genoma.guardar_recuerdo("rec_ab12", "detalle", "intruso")

        self.assertEqual(biblioteca.obtener("rec_ab12").contenido, "evidencia sellada")
        self.assertTrue(biblioteca.obtener("rec_ab12").inmortal)
        genoma.guardar_recuerdo("propio", "detalle", "uno")
        genoma.guardar_recuerdo("propio", "detalle", "dos")  # reemplazar el propio sí vale
        self.assertEqual(genoma.obtener("propio").contenido, "dos")
        self.assertIsNone(genoma.obtener("rec_ab12"))  # no es del genoma
        self.assertEqual(set(genoma.recuerdos), {"propio"})

    def test_genoma_json_antiguo_se_migra_una_sola_vez(self):
        archivo = self.raiz / "genoma" / "genoma.json"
        archivo.parent.mkdir(parents=True)
        huella = "a" * 64
        archivo.write_text(json.dumps({
            "generacion": 5,
            "ciclos_en_generacion": 3,
            "recuerdos": {
                "viejo": {"id": "viejo", "categoria": "hito", "generacion": 2, "relevancia": 3.0, "usos": 4,
                          "huella": huella, "contenido": "algo importante", "protegido_para_siempre": True},
                "olvidado": {"id": "olvidado", "categoria": "detalle", "generacion": 1, "relevancia": 0.4, "usos": 1,
                             "huella": huella, "contenido": None, "protegido_para_siempre": False},
            },
        }), encoding="utf-8")

        genoma = GenomaVivo(self.raiz)

        self.assertEqual(genoma.generacion_actual, 5)
        self.assertEqual(genoma.ciclos_en_generacion, 3)
        self.assertEqual(genoma.recuerdos["viejo"].contenido, "algo importante")
        self.assertEqual(genoma.recuerdos["viejo"].usos, 4)
        self.assertTrue(genoma.recuerdos["viejo"].protegido_para_siempre)
        self.assertIsNone(genoma.recuerdos["olvidado"].contenido)
        self.assertFalse(archivo.exists())
        self.assertTrue(archivo.with_name("genoma.json.migrado").is_file())
        self.assertEqual(len(GenomaVivo(self.raiz).recuerdos), 2)  # no se importa dos veces


class TestAutoridad(BaseConTmp):
    def setUp(self):
        super().setUp()
        self.objetivo = self.raiz / "modulo.py"
        self.objetivo.write_text("VALOR = 1\n", encoding="utf-8")

    def test_transaccion_iniciada_y_abandonada_se_revierte_al_arrancar(self):
        autoridad = self.crear_autoridad()
        tx = autoridad.iniciar_transaccion_fisica("test", self.objetivo)
        self.objetivo.write_text("VALOR = 999  # cirugía a medias\n", encoding="utf-8")
        # Simula la muerte del proceso: nunca se confirma ni se revierte. Arranca otra Autoridad.

        with mock.patch("mundo_mental.autoridad._proceso_vivo", return_value=False):
            nueva = self.crear_autoridad()

        self.assertEqual(self.objetivo.read_text(encoding="utf-8"), "VALOR = 1\n")
        self.assertEqual(nueva.transacciones_recuperadas, [tx.id_transaccion])
        self.assertEqual(nueva.transacciones_activas, {})
        ultimo = json.loads(nueva.registro_transacciones.read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual(ultimo["estado"], "revertida")
        self.assertEqual(ultimo["motivo_reversion"], "recuperacion_tras_cierre_anomalo")
        # Y no se vuelve a recuperar en el siguiente arranque.
        self.assertEqual(self.crear_autoridad().transacciones_recuperadas, [])

    def test_transaccion_de_un_proceso_vivo_no_se_revierte(self):
        autoridad = self.crear_autoridad()
        tx = autoridad.iniciar_transaccion_fisica("test", self.objetivo)
        self.objetivo.write_text("VALOR = 999  # cirugía en curso\n", encoding="utf-8")

        otra = self.crear_autoridad()  # otra instancia sobre la misma raíz; el dueño (este proceso) sigue vivo

        self.assertEqual(self.objetivo.read_text(encoding="utf-8"), "VALOR = 999  # cirugía en curso\n")
        self.assertEqual(otra.transacciones_recuperadas, [])
        autoridad.confirmar_transaccion_fisica(tx.id_transaccion)

    def test_dos_transacciones_abandonadas_sobre_el_mismo_archivo_restauran_el_original(self):
        autoridad = self.crear_autoridad()
        autoridad.iniciar_transaccion_fisica("test", self.objetivo)
        self.objetivo.write_text("VALOR = 2  # cirugía a medias de T1\n", encoding="utf-8")
        autoridad.iniciar_transaccion_fisica("test", self.objetivo)  # su respaldo ya contiene lo de T1
        self.objetivo.write_text("VALOR = 3\n", encoding="utf-8")

        with mock.patch("mundo_mental.autoridad._proceso_vivo", return_value=False):
            nueva = self.crear_autoridad()

        self.assertEqual(self.objetivo.read_text(encoding="utf-8"), "VALOR = 1\n")
        self.assertEqual(len(nueva.transacciones_recuperadas), 2)

    def test_la_poda_elimina_primero_los_respaldos_con_formato_antiguo(self):
        autoridad = self.crear_autoridad(max_respaldos=2)
        for i in range(3):
            (autoridad.dir_respaldos / f"tx_modulo_1_{i}_modulo.py.bak").write_text("viejo", encoding="utf-8")
        for i in range(2):
            tx = autoridad.iniciar_transaccion_fisica("test", self.objetivo)
            autoridad.confirmar_transaccion_fisica(tx.id_transaccion)

        nombres = sorted(p.name for p in autoridad.dir_respaldos.glob("*.bak"))
        self.assertEqual(len(nombres), 2)
        self.assertTrue(all(n[:20].isdigit() for n in nombres), nombres)

    def test_nombre_de_respaldo_no_repite_el_nombre_del_archivo_en_el_id(self):
        autoridad = self.crear_autoridad()
        tx = autoridad.iniciar_transaccion_fisica("test", self.objetivo)
        self.assertEqual(Path(tx.ruta_respaldo).name.count("modulo"), 1)
        autoridad.revertir_transaccion_fisica(tx.id_transaccion, "prueba")

    def test_transaccion_confirmada_no_se_revierte_al_arrancar(self):
        autoridad = self.crear_autoridad()
        tx = autoridad.iniciar_transaccion_fisica("test", self.objetivo)
        self.objetivo.write_text("VALOR = 2\n", encoding="utf-8")
        autoridad.confirmar_transaccion_fisica(tx.id_transaccion)

        nueva = self.crear_autoridad()

        self.assertEqual(self.objetivo.read_text(encoding="utf-8"), "VALOR = 2\n")
        self.assertEqual(nueva.transacciones_recuperadas, [])

    def test_recuperacion_tolera_linea_truncada_y_respaldo_perdido(self):
        autoridad = self.crear_autoridad()
        tx = autoridad.iniciar_transaccion_fisica("test", self.objetivo)
        Path(tx.ruta_respaldo).unlink()
        with autoridad.registro_transacciones.open("a", encoding="utf-8") as f:
            f.write('{"id_transaccion": "tx_trunc')  # línea cortada por un cierre abrupto

        with mock.patch("mundo_mental.autoridad._proceso_vivo", return_value=False):
            nueva = self.crear_autoridad()

        self.assertEqual(nueva.transacciones_recuperadas, [])
        ultimo = json.loads(
            [l for l in nueva.registro_transacciones.read_text(encoding="utf-8").splitlines() if l.endswith("}")][-1]
        )
        self.assertEqual(ultimo["estado"], "fallida")

    def test_solo_se_conservan_los_ultimos_respaldos(self):
        autoridad = self.crear_autoridad(max_respaldos=3)
        for i in range(8):
            tx = autoridad.iniciar_transaccion_fisica("test", self.objetivo)
            self.objetivo.write_text(f"VALOR = {i}\n", encoding="utf-8")
            autoridad.confirmar_transaccion_fisica(tx.id_transaccion)
        respaldos = sorted(autoridad.dir_respaldos.glob("*.bak"))
        self.assertEqual(len(respaldos), 3)

    def test_la_poda_no_borra_el_respaldo_de_una_transaccion_activa(self):
        autoridad = self.crear_autoridad(max_respaldos=0)
        tx = autoridad.iniciar_transaccion_fisica("test", self.objetivo)
        self.assertTrue(Path(tx.ruta_respaldo).is_file())
        autoridad.revertir_transaccion_fisica(tx.id_transaccion, "prueba")


class TestGuardianPersistencia(BaseConTmp):
    def test_zonas_congeladas_e_incidentes_sobreviven_a_un_reinicio(self):
        guardian = Guardian(self.raiz)
        guardian.buzon.enviar(Alarma("test", "fallo_grave", "laboratorio", NivelAlarma.CRITICA))
        incidente = guardian.despertar()[0]

        reiniciado = Guardian(self.raiz)

        self.assertIn("laboratorio", reiniciado.zonas_congeladas)
        self.assertEqual([i["alarma_id"] for i in reiniciado.incidentes], [incidente["alarma_id"]])

        self.assertTrue(reiniciado.cerrar_y_reanudar(incidente["alarma_id"], "causa resuelta", True, True))
        despues = Guardian(self.raiz)
        self.assertNotIn("laboratorio", despues.zonas_congeladas)
        self.assertEqual(despues.incidentes[0]["estado"], "cerrado")

    def test_incidentes_abiertos_lista_los_que_mantienen_una_zona_congelada(self):
        guardian = Guardian(self.raiz)
        guardian.buzon.enviar(Alarma("test", "fallo", "modulos", NivelAlarma.CRITICA))
        incidente = guardian.despertar()[0]

        abiertos = Guardian(self.raiz).incidentes_abiertos()
        self.assertEqual([i["alarma_id"] for i in abiertos], [incidente["alarma_id"]])

        guardian.cerrar_y_reanudar(incidente["alarma_id"], "resuelto", True, True)
        self.assertEqual(guardian.incidentes_abiertos(), [])

    def test_autoridad_respeta_zona_congelada_tras_reinicio(self):
        guardian = Guardian(self.raiz)
        guardian.buzon.enviar(Alarma("test", "fallo", "modulos", NivelAlarma.ALTA))
        guardian.despertar()

        autoridad = self.crear_autoridad()  # crea un Guardian nuevo sobre la misma raíz
        res = autoridad.actuar("test", "modulos", "op", lambda: 1, lambda: None)
        self.assertEqual(res["resultado"], "bloqueado_zona_congelada")

    def test_estado_corrupto_se_aparta_y_el_guardian_arranca_limpio(self):
        archivo = self.raiz / "observacion" / "estado_guardian.json"
        archivo.parent.mkdir(parents=True)
        archivo.write_text("no json", encoding="utf-8")

        guardian = Guardian(self.raiz)

        self.assertEqual(guardian.zonas_congeladas, set())
        self.assertTrue(archivo.with_name("estado_guardian.json.corrupto").is_file())
        self.assertEqual(len(guardian.buzon.pendientes()), 1)

    def test_firmas_de_observacion_resuelven_sus_anotaciones(self):
        # Antes fallaba con NameError: 'Tuple' no estaba importado.
        typing.get_type_hints(Guardian.ejecutar_suite_de_pruebas)


class TestCorazonRollbackPorRegresion(BaseConTmp):
    def test_rollback_por_regresion_emite_alarma_y_restaura_el_archivo(self):
        original = (
            "def deduplicar(lista):\n"
            "    resultado = []\n"
            "    for x in lista:\n"
            "        if x not in resultado:\n"
            "            resultado.append(x)\n"
            "    return resultado\n"
        )
        modulo = self.raiz / "modulo_demo.py"
        modulo.write_text(original, encoding="utf-8")
        tests_dir = self.raiz / "tests_falsos"
        tests_dir.mkdir()
        (tests_dir / "test_siempre_falla.py").write_text(
            "import unittest\n"
            "class T(unittest.TestCase):\n"
            "    def test_falla(self):\n"
            "        self.fail('regresion simulada')\n",
            encoding="utf-8",
        )

        class CerebroFalso:
            def transformar_codigo(self, prompt, codigo, temperatura=0.2):
                return (
                    "def deduplicar(lista):\n"
                    "    vistos = set()\n"
                    "    resultado = []\n"
                    "    for x in lista:\n"
                    "        if x not in vistos:\n"
                    "            vistos.add(x)\n"
                    "            resultado.append(x)\n"
                    "    return resultado\n"
                )

        autoridad = self.crear_autoridad()
        corazon = Corazon(autoridad, CerebroFalso(), Curiosidad(self.raiz))
        orden = OrdenDeTrabajo("o1", "modulo_demo", "deduplicar", original, 1000.0, [], "demo", 0.5)

        resultado = corazon.ejecutar_reforma_fisica(
            modulo, orden, [([1, 2, 2, 3, 1],), ([],)], directorio_tests=tests_dir
        )

        self.assertEqual(resultado["resultado"], "revertido_por_regresion_global")
        self.assertEqual(modulo.read_text(encoding="utf-8"), original)
        alarmas = autoridad.guardian.buzon.pendientes()
        self.assertEqual([a.motivo for a in alarmas], ["Regresion en disco"])
        self.assertEqual(alarmas[0].nivel, NivelAlarma.CRITICA)


class TestTierra(BaseConTmp):
    def test_funcion_que_lanza_excepcion_se_reporta_como_fallo_en_vez_de_propagarse(self):
        tierra = crear_tierra(self.raiz)
        tarea = next(t for t in TAREAS_BANCO if t.id == "segundo_mayor")
        codigo = "def segundo_mayor(numeros):\n    raise ValueError('boom')\n"

        pasa, mensaje = tierra._ejecutar_pruebas(codigo, tarea)

        self.assertFalse(pasa)
        self.assertIn("ValueError", mensaje)

    def test_bucle_infinito_generado_se_corta_por_tiempo_y_no_cuelga_a_tierra(self):
        tierra = crear_tierra(self.raiz)
        tarea = next(t for t in TAREAS_BANCO if t.id == "segundo_mayor")
        codigo = "def segundo_mayor(numeros):\n    while True:\n        pass\n"

        pasa, mensaje = tierra._ejecutar_pruebas(codigo, tarea, tiempo_limite_s=5.0)

        self.assertFalse(pasa)
        self.assertIn("Timeout", mensaje)

    def test_comparacion_que_lanza_excepcion_se_reporta_como_fallo(self):
        tierra = crear_tierra(self.raiz)
        tarea = next(t for t in TAREAS_BANCO if t.id == "segundo_mayor")
        codigo = (
            "class Raro:\n"
            "    def __ne__(self, otro):\n"
            "        raise RuntimeError('ne roto')\n"
            "def segundo_mayor(numeros):\n"
            "    return Raro()\n"
        )

        pasa, mensaje = tierra._ejecutar_pruebas(codigo, tarea)

        self.assertFalse(pasa)
        self.assertIn("RuntimeError", mensaje)

    def test_bitacora_distingue_ciclos_de_latidos(self):
        tierra = crear_tierra(self.raiz)
        tierra.ejecutar_ciclo(1)
        tierra.ejecutar_latido()
        tipos = [
            json.loads(l)["tipo"]
            for l in (self.raiz / "trabajo" / "ciclos.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        self.assertEqual(tipos, ["ciclo", "latido"])
        self.assertEqual(tierra.latido_actual, 2)

    def test_ejecutar_ciclo_adopta_las_tareas_del_banco_y_deja_bitacora(self):
        tierra = crear_tierra(self.raiz)

        informe = tierra.ejecutar_ciclo(1)

        self.assertEqual(informe["nuevas_adoptadas"], len(TAREAS_BANCO))
        self.assertEqual(informe["tareas_resueltas"], len(TAREAS_BANCO))
        segundo = tierra.ejecutar_ciclo(2)
        self.assertEqual(segundo["nuevas_adoptadas"], 0)
        lineas = (self.raiz / "trabajo" / "ciclos.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lineas), 2)
        adoptadas = json.loads((self.raiz / "trabajo" / "adoptadas.json").read_text(encoding="utf-8"))
        self.assertEqual(set(adoptadas), {t.id for t in TAREAS_BANCO})


class TestArrancarTierra(BaseConTmp):
    def test_main_sin_modelo_completa_los_latidos_sin_fallar(self):
        from mundo_mental.cli import main  # `arrancar_tierra.py` pasó a ser el comando `mundo-mental tierra`

        codigo = main(["tierra", "--raiz", str(self.raiz), "--latidos", "2", "--pausa", "0", "--sin-modelo"])

        self.assertEqual(codigo, 0)
        lineas = (self.raiz / "trabajo" / "ciclos.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lineas), 2)
        self.assertEqual(json.loads(lineas[0])["nuevas_adoptadas"], len(TAREAS_BANCO))


if __name__ == "__main__":
    unittest.main()
