"""Fase 3.4: prompt general y Corazón reorganizado (proponer → evaluar aislado → decidir → aplicar)."""
import tempfile
import unittest
from pathlib import Path

from mundo_mental.autoridad import Autoridad
from mundo_mental.biblioteca_v3 import ClaseMemoria
from mundo_mental.corazon import Corazon
from mundo_mental.curiosidad import Curiosidad
from mundo_mental.evaluador import EvaluadorAislado, InformeEvaluacion
from mundo_mental.modelos import ModeloGuionado
from mundo_mental.observacion import Centinela, Guardian
from mundo_mental.prompt_reforma import ContextoReforma, construir_prompt
from mundo_mental.tipos import OrdenDeTrabajo

MODULO = '''"""Módulo sembrado: deduplicar es O(N²) y usa una función auxiliar del módulo."""


def _clave(x):
    return x


def deduplicar(lista):
    resultado = []
    for x in lista:
        if _clave(x) not in resultado:
            resultado.append(_clave(x))
    return resultado


class Util:
    @staticmethod
    def suma(xs):
        total = 0
        for x in xs:
            total = total + x
        return total

    def con_estado(self, x):
        return x
'''

BUENO = '''```python
def deduplicar(lista):
    vistos = set()
    resultado = []
    for x in lista:
        k = _clave(x)
        if k not in vistos:
            vistos.add(k)
            resultado.append(k)
    return resultado
```'''
MALO = "```python\ndef deduplicar(lista):\n    return sorted(set(lista))\n```"
LENTO = '''```python
def deduplicar(lista):
    resultado = []
    for x in lista:
        if _clave(x) not in resultado:
            resultado.append(_clave(x))
    for _ in range(3):
        copia = []
        for x in lista:
            if x not in copia:
                copia.append(x)
    return resultado
```'''
COLGADO = "```python\ndef deduplicar(lista):\n    while True:\n        pass\n```"
SEMILLAS = [([3, 1, 3, 2],), ([],), (list(range(800)) * 2,)]


class TestPromptGeneral(unittest.TestCase):
    def test_incluye_todos_los_ingredientes_y_ningun_caso_escrito_a_mano(self):
        ctx = ContextoReforma(
            "Util.suma", "def suma(xs):\n    return sum(xs)",
            instruccion="Optimiza 'Util.suma'. Convierte la colección a set.",
            anti_patrones=[{"tipo": "LINEAR_SEARCH_IN_LOOP", "severidad": "CRITICA", "linea": 3,
                            "descripcion": "Búsqueda lineal en bucle.", "sugerencia": "Usa un set."}],
            ejemplos=["def f():\n    return 1"],
            retroalimentacion="Resultado distinto para la entrada ([1],).",
        )
        sistema, usuario = construir_prompt(ctx)

        self.assertIn("SIN cambiar su comportamiento", sistema)
        for fragmento in ("`Util.suma`", "LINEAR_SEARCH_IN_LOOP", "línea 3", "Usa un set.", "Convierte la colección",
                          "def f():", "Tu intento anterior fue rechazado", "función completa `suma`"):
            self.assertIn(fragmento, usuario)
        self.assertNotIn("publicar", usuario)
        self.assertNotIn("O(N^2) a O(N)", usuario)

    def test_pistas_genericas_de_divergencia(self):
        from mundo_mental.corazon import pista_de_divergencia

        con_set = "def f(l):\n    vistos = set()\n    for x in l:\n        vistos.add(x)\n    return len(vistos)"
        self.assertIn("set", pista_de_divergencia(con_set, ([155, -155, 155],)))
        self.assertEqual(pista_de_divergencia(con_set, ([1, 2],)), "")  # sin repetidos, el set no es el problema
        self.assertIn("cadenas vacías", pista_de_divergencia("def u(p):\n    return ','.join(p)", (["", "aa"],)))
        self.assertEqual(pista_de_divergencia("def f(l):\n    return sorted(l)", ([[1], [1]],)), "")
        self.assertEqual(pista_de_divergencia("def f(l):\n    return set(l)", ([[1], [1]],)), "")  # no hashables: sin pista
        self.assertEqual(pista_de_divergencia("x", None), "")

    def test_los_ejemplos_reales_del_original_van_en_el_prompt(self):
        _, usuario = construir_prompt(ContextoReforma("unir", "def unir(p):\n    return ''", ejemplos_io=[("['', 'aa']", "'aa'")]))
        self.assertIn("unir(['', 'aa']) == 'aa'", usuario)
        self.assertIn("casos límite incluidos", usuario)
        self.assertNotIn("Así se comporta", construir_prompt(ContextoReforma("f", "def f():\n    return 1"))[1])

    def test_la_historia_de_intentos_muestra_codigo_y_motivo_y_se_acota(self):
        previos = [(f"def f():\n    return {i}", f"motivo {i}") for i in range(1, 6)] + [("", "No devolviste código.")]
        _, usuario = construir_prompt(ContextoReforma("f", "def f():\n    return 0", retroalimentacion="ignorada",
                                                      intentos_previos=previos))

        self.assertIn("se omiten los 3 más antiguos", usuario)
        self.assertNotIn("motivo 3", usuario)
        for fragmento in ("Intento 4: motivo 4", "return 4", "Intento 5: motivo 5", "Intento 6: No devolviste código."):
            self.assertIn(fragmento, usuario)
        self.assertNotIn("ignorada", usuario)  # la historia sustituye al último motivo suelto

    def test_el_prompt_cabe_en_el_presupuesto_quitando_primero_lo_menos_valioso(self):
        largo = "def g(x):\n" + "    x = x + 1\n" * 120 + "    return x\n"  # se recorta a 1500 caracteres
        motivo = "Resultado distinto " + "z" * 2000
        ctx = ContextoReforma(
            "f", "def f(x):\n    return x", ejemplos=[largo, largo],
            rechazos_recordados=[(largo, motivo)] * 4, intentos_previos=[(largo, motivo)] * 3,
            ejemplos_io=[(str(i), str(i)) for i in range(6)], aviso="AVISO FINAL",
        )
        _, completo = construir_prompt(ctx, presupuesto=10**6)
        self.assertGreater(len(completo), 15000)  # el peor caso sin presupuesto desbordaría el contexto del 3B

        _, usuario = construir_prompt(ctx)
        self.assertLessEqual(len(usuario), 8500)
        self.assertNotIn("Optimizaciones que funcionaron antes", usuario)
        self.assertNotIn("En sesiones anteriores", usuario)
        for imprescindible in ("def f(x):", "Objetivo:", "Intento 3:", "AVISO FINAL", "Devuelve la función completa"):
            self.assertIn(imprescindible, usuario)

        _, holgado = construir_prompt(ContextoReforma("f", "def f(x):\n    return x", ejemplos=[largo]))
        self.assertIn("Optimizaciones que funcionaron antes", holgado)  # sin necesidad, no se recorta nada

    def test_sin_datos_del_triage_usa_un_objetivo_generico(self):
        _, usuario = construir_prompt(ContextoReforma("f", "def f():\n    return 1"))
        self.assertIn("Objetivo: Hazla más rápida o más simple", usuario)
        self.assertNotIn("Problemas detectados", usuario)


class TestCorazonGeneral(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self.tmp.name)
        self.modulo = self.raiz / "sembrado.py"
        self.modulo.write_text(MODULO, encoding="utf-8")
        guardian = Guardian(self.raiz / ".mente")
        self.autoridad = Autoridad(self.raiz / ".mente", Centinela(guardian.buzon), guardian)

    def tearDown(self):
        self.tmp.cleanup()

    def corazon(self, respuestas, limite=30):
        modelo = ModeloGuionado(respuestas)
        evaluador = EvaluadorAislado(tiempo_limite_s=limite, rondas=5, presupuesto_benchmark_s=3)
        return Corazon(self.autoridad, modelo, Curiosidad(self.raiz), evaluador=evaluador), modelo

    def orden(self, nombre="deduplicar"):
        return OrdenDeTrabajo("o1", "sembrado", nombre, "", 0.0, [], "triage", 0.5,
                              instruccion_refactor=f"Optimiza '{nombre}'. Convierte la colección a 'set'.",
                              anti_patrones=[{"tipo": "LINEAR_SEARCH_IN_LOOP", "severidad": "CRITICA", "linea": 4}])

    def test_un_candidato_malo_y_luego_uno_bueno_se_adopta_con_retroalimentacion(self):
        corazon, modelo = self.corazon([MALO, BUENO])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual([i["estado"] for i in resultado["intentos"]], ["divergente", "equivalente"])
        self.assertIn("vistos = set()", self.modulo.read_text(encoding="utf-8"))
        self.assertIn("def _clave(x):", self.modulo.read_text(encoding="utf-8"))  # el resto del módulo intacto
        segundo_prompt = modelo.peticiones[1]["usuario"]
        self.assertIn("Tus intentos anteriores fueron rechazados", segundo_prompt)
        self.assertIn("se esperaba", segundo_prompt)
        self.assertIn("return sorted(set(lista))", segundo_prompt)  # ve el código que ya falló
        self.assertIn("LINEAR_SEARCH_IN_LOOP", modelo.peticiones[0]["usuario"])
        self.assertIn("deduplicar([", modelo.peticiones[0]["usuario"])  # llamadas reales al original desde el primer intento
        self.assertIn("Más rápido", resultado["reforma"]["motivo_adopcion"])

    def test_modo_taller_receta_critico_y_el_mismo_camino_de_adopcion(self):
        # Receta detectada por el código (pertenencia en lista) → sin estratega; crítico del plan; obrero malo (lo
        # rompe el fiscal barato); obrero bueno; crítico que no lo rompe; y después el camino normal de Corazón.
        corazon, modelo = self.corazon(["INPUT: [1, 1]", MALO, BUENO, "INPUT: [2, 2, 3]"])
        corazon.modo = "taller"
        corazon.taller_reglas = False  # aquí se prueba el camino del modelo

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertIn("vistos = set()", self.modulo.read_text(encoding="utf-8"))
        self.assertIn("def _clave(x):", self.modulo.read_text(encoding="utf-8"))
        self.assertIn("Build a set ONCE", modelo.peticiones[1]["usuario"])  # la receta como plan
        self.assertEqual(resultado["intentos"][0]["estado"], "taller")
        # 3 críticos en conjunto (ninguno rompe al bueno): receta + crítico del plan + 2 obreros + 3 críticos.
        self.assertEqual(len(modelo.peticiones), 6)
        self.assertEqual(sum("Find inputs" in p["usuario"] for p in modelo.peticiones), 3)

    def test_modo_hibrido_el_taller_entra_solo_si_el_clasico_fracasa(self):
        # Clásico: un intento malo → rechazado. Taller: receta, crítico del plan, obrero bueno, crítico → adoptado.
        corazon, modelo = self.corazon([MALO, "INPUT: [1, 1]", BUENO, "INPUT: [2, 2, 3]"])
        corazon.modo = "hibrido"
        corazon.taller_reglas = False
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, max_reintentos=1)
        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual([i["estado"] for i in resultado["intentos"]], ["divergente", "taller"])
        self.assertEqual(corazon.modo, "hibrido")  # vuelve a su modo para la siguiente reforma

    def test_modo_hibrido_si_el_clasico_acierta_no_llama_al_taller(self):
        corazon, modelo = self.corazon([BUENO])
        corazon.modo = "hibrido"
        corazon.taller_reglas = False
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, max_reintentos=1)
        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual(len(modelo.peticiones), 1)

    def test_modo_hibrido_sin_modelo_no_repite_el_camino_en_el_taller(self):
        corazon, modelo = self.corazon([""])  # el «sin modelo» del entrenamiento: respuestas vacías
        corazon.modo = "hibrido"
        corazon.taller_reglas = False
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, max_reintentos=1)
        self.assertIn(resultado["resultado"], ("rechazado_por_curiosidad", "rechazado_sin_mejora"), resultado)
        self.assertNotIn("taller", [i["estado"] for i in resultado["intentos"]])

    def test_modo_taller_el_cirujano_determinista_lo_resuelve_sin_llamar_al_modelo(self):
        corazon, modelo = self.corazon([MALO])
        corazon.modo = "taller"
        corazon.taller_reglas = True  # la suite las desactiva por defecto (conftest)
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)
        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual(modelo.peticiones, [])  # ni una llamada: lo hizo una regla, verificada y medida
        self.assertIn("_resultado_vistos", self.modulo.read_text(encoding="utf-8"))
        self.assertIn("def _clave(x):", self.modulo.read_text(encoding="utf-8"))

    def test_modo_clasico_tambien_prueba_antes_las_reglas(self):
        corazon, modelo = self.corazon([MALO])
        corazon.reglas_primero = True
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)
        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual(resultado["intentos"][0]["estado"], "regla")
        self.assertEqual(modelo.peticiones, [])

    def test_modo_taller_sin_exito_no_toca_el_archivo(self):
        corazon, _ = self.corazon(["INPUT: [1]", MALO])
        corazon.modo = "taller"
        corazon.taller_reglas = False  # aquí se prueba el camino del modelo
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, max_reintentos=1)
        self.assertEqual(resultado["resultado"], "rechazado_por_curiosidad", resultado)
        self.assertEqual(self.modulo.read_text(encoding="utf-8"), MODULO)

    def test_un_candidato_repetido_se_remuestrea_sin_gastar_el_intento(self):
        corazon, modelo = self.corazon([MALO, MALO, BUENO])
        evaluaciones = []
        evaluar = corazon.evaluador.evaluar
        corazon.evaluador.evaluar = lambda *a, **k: evaluaciones.append(1) or evaluar(*a, **k)

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual([i["estado"] for i in resultado["intentos"]], ["divergente", "equivalente"])
        extra = modelo.peticiones[2]
        self.assertIn("código rechazado en el intento 1. PROHIBIDO repetirlo", extra["usuario"])
        self.assertIn("return sorted(set(lista))", extra["usuario"])
        self.assertGreater(extra["temperatura"], modelo.peticiones[1]["temperatura"])  # más caliente
        self.assertEqual(len(evaluaciones), 4)  # previa + intento 1 + candidato bueno + confirmación

    def test_el_mismo_fallo_con_otra_forma_se_remuestrea_sin_gastar_el_intento(self):
        otra_forma = "```python\ndef deduplicar(lista):\n    unicos = set(lista)\n    return sorted(unicos)\n```"
        corazon, modelo = self.corazon([MALO, otra_forma, BUENO])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        # El intento 2 se gasta una sola vez: su primera muestra falla igual que el intento 1 y se pide otra.
        self.assertEqual([(i["intento"], i["estado"]) for i in resultado["intentos"]],
                         [(1, "divergente"), (2, "mismo_fallo"), (2, "equivalente")])
        tercera = modelo.peticiones[2]["usuario"]
        self.assertIn("MISMA entrada que el intento 1", tercera)
        self.assertGreater(modelo.peticiones[2]["temperatura"], modelo.peticiones[1]["temperatura"])

    def test_un_import_olvidado_de_la_biblioteca_estandar_se_completa(self):
        sin_import = "```python\ndef deduplicar(lista):\n    return list(OrderedDict.fromkeys(_clave(x) for x in lista))\n```"
        corazon, _ = self.corazon([sin_import])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertIn("from collections import OrderedDict", self.modulo.read_text(encoding="utf-8"))

    def test_la_mente_recuerda_entre_sesiones_lo_ya_rechazado(self):
        primero, _ = self.corazon([MALO])  # siempre el mismo atajo fallido
        self.assertEqual(primero.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)["resultado"],
                         "rechazado_por_curiosidad")

        segundo, modelo = self.corazon([MALO, BUENO])  # otra sesión, misma mente
        evaluaciones = []
        evaluar = segundo.evaluador.evaluar
        segundo.evaluador.evaluar = lambda *a, **k: evaluaciones.append(1) or evaluar(*a, **k)
        resultado = segundo.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual([i["estado"] for i in resultado["intentos"]], ["equivalente"])
        inicial = modelo.peticiones[0]["usuario"]
        self.assertIn("En sesiones anteriores ya se probaron y RECHAZARON", inicial)
        self.assertIn("return sorted(set(lista))", inicial)
        self.assertIn("una sesión anterior", modelo.peticiones[1]["usuario"])  # el remuestreo lo dice
        self.assertEqual(len(evaluaciones), 3)  # previa + candidato bueno + confirmación: MALO ni se evalúa

    def test_los_rechazos_recordados_caducan_si_cambia_la_funcion(self):
        primero, _ = self.corazon([MALO])
        primero.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)
        self.assertTrue(primero._rechazos_recordados("deduplicar", primero._preparar(
            self.modulo, self.orden(), SEMILLAS).codigo_funcion))
        self.assertEqual(primero._rechazos_recordados("deduplicar", "def deduplicar(lista):\n    return lista\n"), [])

    def test_un_candidato_repetido_no_se_vuelve_a_evaluar(self):
        corazon, modelo = self.corazon([MALO, MALO, BUENO])
        corazon.remuestreos_si_repite = 0
        evaluaciones = []
        evaluar = corazon.evaluador.evaluar
        corazon.evaluador.evaluar = lambda *a, **k: evaluaciones.append(1) or evaluar(*a, **k)

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual([i["estado"] for i in resultado["intentos"]], ["divergente", "propuesta_repetida", "equivalente"])
        self.assertIn("mismo código que en el intento 1", modelo.peticiones[2]["usuario"])
        # previa (solo validar) + intento 1 + intento 3 + confirmación: el repetido no se evalúa
        self.assertEqual(len(evaluaciones), 4)

    def test_el_tercer_intento_ve_los_dos_rechazos_anteriores(self):
        corazon, modelo = self.corazon(["sin código", MALO, BUENO])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        tercero = modelo.peticiones[2]["usuario"]
        self.assertIn("Intento 1:", tercero)
        self.assertIn("Intento 2: Resultado distinto", tercero)
        self.assertIn("return sorted(set(lista))", tercero)

    def test_un_candidato_equivalente_pero_mas_lento_no_se_escribe(self):
        corazon, modelo = self.corazon([LENTO])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, max_reintentos=2)

        self.assertEqual(resultado["resultado"], "rechazado_sin_mejora", resultado)
        self.assertEqual(self.modulo.read_text(encoding="utf-8"), MODULO)
        # El análisis estático del propio candidato le dice qué anti-patrón conserva.
        self.assertIn("Tu versión todavía tiene", modelo.peticiones[1]["usuario"])
        intentos = corazon.biblioteca.listar(categoria="intento_reforma")
        self.assertEqual(intentos[0].metadata["resultado"], "rechazado_sin_mejora")

    def test_un_bucle_infinito_se_corta_y_no_se_escribe(self):
        corazon, _ = self.corazon([COLGADO], limite=5)

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, max_reintentos=1)

        self.assertEqual(resultado["resultado"], "rechazado_por_curiosidad")
        self.assertEqual(resultado["intentos"][0]["estado"], "timeout")
        self.assertEqual(self.modulo.read_text(encoding="utf-8"), MODULO)

    def test_una_funcion_que_no_se_puede_probar_se_descarta_sin_llamar_al_modelo(self):
        # Recibe un objeto con atributo (ninguna familia de tipos sirve) y la batería no aporta entradas válidas.
        self.modulo.write_text(MODULO + "\n\ndef lee(obj):\n    return obj.valor\n", encoding="utf-8")
        corazon, modelo = self.corazon([BUENO])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden("lee"), [])

        self.assertEqual(resultado["resultado"], "error_oraculo", resultado)
        self.assertEqual(modelo.peticiones, [])  # ni una llamada al modelo

    def corazon_con_mediciones(self, mediciones):
        """Un evaluador falso: 1.ª llamada = validación previa; las siguientes devuelven `mediciones` en orden."""
        pendientes = list(mediciones)

        class EvaluadorDeGuion:
            llamadas = 0

            def evaluar(self, *args, **kwargs):
                EvaluadorDeGuion.llamadas += 1
                if kwargs.get("solo_validar"):
                    return InformeEvaluacion("equivalente", casos_evaluados=30)
                mejora = pendientes.pop(0) if len(pendientes) > 1 else pendientes[0]
                return InformeEvaluacion(
                    "equivalente", casos_evaluados=30,
                    tiempos_original=[1.0] * 7, tiempos_candidato=[1.0 - mejora] * 7,
                )

        modelo = ModeloGuionado([BUENO])
        return Corazon(self.autoridad, modelo, Curiosidad(self.raiz), evaluador=EvaluadorDeGuion()), modelo, EvaluadorDeGuion

    def test_una_mejora_que_no_se_repite_en_la_segunda_medicion_no_se_adopta(self):
        corazon, modelo, evaluador = self.corazon_con_mediciones([0.30, 0.02])  # 30 % y luego 2 %: era ruido

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, max_reintentos=1)

        self.assertEqual(resultado["resultado"], "rechazado_sin_mejora", resultado)
        self.assertIn("no se confirmó", resultado["motivo"])
        self.assertIn("+30.0% → +2.0%", resultado["motivo"])
        self.assertEqual(self.modulo.read_text(encoding="utf-8"), MODULO)
        self.assertEqual(evaluador.llamadas, 3)  # validación previa + medición + confirmación

    def test_una_mejora_que_se_repite_se_adopta_con_la_cifra_menos_favorable(self):
        corazon, _, _ = self.corazon_con_mediciones([0.50, 0.30])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual(resultado["reforma"]["mediciones"], 2)
        self.assertEqual(resultado["reforma"]["aceleracion_pct"], "+30.00%")  # la peor de las dos

    def test_sin_confirmaciones_basta_una_medicion(self):
        corazon, _, evaluador = self.corazon_con_mediciones([0.30, 0.02])
        corazon.confirmaciones = 0

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        self.assertEqual(evaluador.llamadas, 2)

    def test_la_confirmacion_tambien_rige_en_simulacion(self):
        corazon, _, _ = self.corazon_con_mediciones([0.30, 0.02])
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, simular=True, max_reintentos=1)
        self.assertEqual(resultado["resultado"], "rechazado_sin_mejora")

    def test_simular_no_escribe_en_disco(self):
        corazon, _ = self.corazon([BUENO])
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS, simular=True)
        self.assertEqual(resultado["resultado"], "simulado_adoptable")
        self.assertEqual(self.modulo.read_text(encoding="utf-8"), MODULO)

    def test_devolver_el_mismo_codigo_o_basura_se_explica_al_modelo(self):
        mismo = "```python\n" + MODULO.split("def deduplicar")[1].join(["def deduplicar", ""]).split("\n\n\nclass")[0] + "\n```"
        corazon, modelo = self.corazon([mismo, "no sé hacerlo", BUENO])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        # Devolver el original no gasta el intento: se remuestrea al momento, más caliente y con un aviso.
        self.assertIn("la función original sin cambios", modelo.peticiones[1]["usuario"])
        self.assertGreater(modelo.peticiones[1]["temperatura"], modelo.peticiones[0]["temperatura"])
        self.assertEqual([i["estado"] for i in resultado["intentos"]], ["propuesta_invalida", "equivalente"])
        self.assertIn("no contiene una función", modelo.peticiones[2]["usuario"])

        self.modulo.write_text(MODULO, encoding="utf-8")  # vuelve a la versión lenta
        corazon, modelo = self.corazon([mismo, BUENO])
        corazon.remuestreos_si_repite = 0  # sin remuestreo, el intento se gasta y el motivo se explica
        corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)
        self.assertIn("mismo código que el original", modelo.peticiones[1]["usuario"])

    def test_metodo_estatico_se_reforma_sin_duplicar_el_decorador(self):
        candidato = "```python\n@staticmethod\ndef suma(xs):\n    return sum(xs)\n```"
        corazon, _ = self.corazon([candidato])

        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden("Util.suma"), [(list(range(5000)),), ([],)])

        self.assertEqual(resultado["resultado"], "adoptado_y_escrito_en_disco", resultado)
        texto = self.modulo.read_text(encoding="utf-8")
        self.assertEqual(texto.count("@staticmethod"), 1)
        self.assertIn("return sum(xs)", texto)

    def test_un_metodo_con_estado_da_error_de_oraculo_sin_romper_nada(self):
        corazon, _ = self.corazon(["```python\ndef con_estado(self, x):\n    return x + 0\n```"])
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden("Util.con_estado"), [(1,)])
        self.assertEqual(resultado["resultado"], "error_oraculo")
        self.assertEqual(self.modulo.read_text(encoding="utf-8"), MODULO)

    def test_si_el_archivo_cambia_durante_la_evaluacion_no_se_escribe(self):
        modulo = self.modulo

        class EvaluadorQueTocaElArchivo:
            def evaluar(self, *args, **kwargs):
                modulo.write_text(MODULO + "\n# editado a mano\n", encoding="utf-8")
                return InformeEvaluacion("equivalente", casos_evaluados=1, tiempos_original=[1.0] * 5, tiempos_candidato=[0.1] * 5)

        corazon = Corazon(self.autoridad, ModeloGuionado([BUENO]), Curiosidad(self.raiz), evaluador=EvaluadorQueTocaElArchivo())
        resultado = corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)
        self.assertEqual(resultado["resultado"], "archivo_modificado_durante_la_reforma")
        self.assertTrue(self.modulo.read_text(encoding="utf-8").endswith("# editado a mano\n"))

    def test_los_ejemplos_previos_entran_en_el_prompt(self):
        corazon, _ = self.corazon([BUENO])
        corazon.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)
        self.modulo.write_text(MODULO, encoding="utf-8")
        segundo, modelo = self.corazon([BUENO])
        segundo._biblioteca = corazon.biblioteca

        segundo.ejecutar_reforma_fisica(self.modulo, self.orden(), SEMILLAS)

        self.assertIn("Optimizaciones que funcionaron antes", modelo.peticiones[0]["usuario"])
        # La misma optimización adoptada dos veces no se duplica: refuerza el recuerdo que ya había.
        guardados = corazon.biblioteca.listar(clase=ClaseMemoria.PROCEDIMENTAL)
        self.assertEqual(len(guardados), 1)
        self.assertGreater(guardados[0].relevancia, 1.0)

    def test_los_ejemplos_no_repiten_funcion(self):
        corazon, _ = self.corazon([BUENO])
        cuerpo = BUENO.replace("```python", "").replace("```", "").strip() + "\n"
        for variante in ("vistos", "vistas", "ya"):  # tres versiones distintas de la optimización de una misma función
            corazon.biblioteca.registrar(cuerpo.replace("vistos", variante), clase=ClaseMemoria.PROCEDIMENTAL,
                                         categoria="optimizacion", metadata={"funcion": "deduplicar"})
        corazon.biblioteca.registrar("def otra(lista):\n    return sorted(set(lista))\n", clase=ClaseMemoria.PROCEDIMENTAL,
                                     categoria="optimizacion", metadata={"funcion": "otra"})
        ejemplos = corazon.ejemplos_previos(MODULO)
        self.assertEqual(len(ejemplos), 2)
        self.assertEqual(sum("en deduplicar" in e for e in ejemplos), 1)


if __name__ == "__main__":
    unittest.main()
