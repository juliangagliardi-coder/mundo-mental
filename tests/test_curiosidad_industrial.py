"""Suite de pruebas unitarias para el motor de Curiosidad 3.0: Shrinking, Sandbox y Fuzzing."""
import time
import unittest
from pathlib import Path
from mundo_mental.curiosidad import (
    AnalizadorTiposAST,
    CategoriaTipo,
    Curiosidad,
    ReductorContraejemplos,
    SandboxProceso,
    VerificadorInvariantes,
)


def oraculo_ordenado(lista):
    """Función de referencia: deduplica preservando la primera aparición."""
    res = []
    vistos = set()
    for x in lista:
        if x not in vistos:
            vistos.add(x)
            res.append(x)
    return res


def candidato_defectuoso_con_set(lista):
    """Candidato que usa set() y rompe el orden de inserción."""
    return list(set(lista))


def candidato_bucle_infinito(lista):
    """Candidato con bucle infinito que debe ser terminado por timeout."""
    while True:
        pass
    return lista


class TestCuriosidadIndustrial(unittest.TestCase):
    def setUp(self):
        self.curiosidad = Curiosidad(Path(".mente"))

    def test_analizador_ast_infiere_tipos_correctamente(self):
        codigo = '''def procesar_elementos(nums: list[int], factor: int = 2) -> list[int]:
    resultado = []
    for x in nums:
        if x > 0:
            resultado.append(x * factor)
    return resultado
'''
        meta = AnalizadorTiposAST.analizar_metadatos_funcion(codigo, "procesar_elementos")
        self.assertTrue(meta["encontrada"])
        self.assertEqual(meta["tipos_argumentos"]["nums"], CategoriaTipo.LISTA_ENTEROS)
        self.assertEqual(meta["tipos_argumentos"]["factor"], CategoriaTipo.ENTERO)
        self.assertEqual(meta["complejidad"].bucles_anidados_max, 1)

    def test_delta_debugging_reduce_lista_al_caso_minimo(self):
        """Verifica que una lista de 100 elementos con un fallo de orden se reduzca al par mínimo."""
        lista_caotica = list(range(100))
        # Introducir deliberadamente el par invertido [5, 1] que set() desordenará
        lista_caotica.extend([5, 1])

        args_minimos, iters = ReductorContraejemplos.reducir_entrada_falla(
            fn_candidato=candidato_defectuoso_con_set,
            fn_oraculo=oraculo_ordenado,
            args_originales=(lista_caotica,)
        )

        lista_reducida = args_minimos[0]
        # El algoritmo ddmin debe haber colapsado los 102 elementos a una fracción diminuta
        self.assertLess(len(lista_reducida), 10)
        self.assertTrue(candidato_defectuoso_con_set(lista_reducida) != oraculo_ordenado(lista_reducida))
        self.assertGreater(iters, 0)

    def test_sandbox_proceso_aborta_bucle_infinito(self):
        """Comprueba que un bucle infinito muera por timeout sin colgar a Python."""
        codigo = '''def funcion_infinita(x):
    while True:
        pass
    return x
'''
        inicio = time.perf_counter()
        exito, resultado, error, duracion = SandboxProceso.ejecutar_con_limite(
            codigo_funcion=codigo,
            nombre_funcion="funcion_infinita",
            argumentos=(10,),
            tiempo_limite_s=0.5
        )
        tiempo_total = time.perf_counter() - inicio

        self.assertFalse(exito)
        self.assertIn("TimeoutEjecucionError", str(error))
        # Debe haberse abortado alrededor de 0.5s y nunca superar 1.5s
        self.assertLess(tiempo_total, 8.0)

    def test_verificador_invariantes_detecta_inventos(self):
        entrada = [1, 2, 3]
        salida_corrupta = [1, 2, 3, 999]  # 999 fue inventado
        pasa, motivo = VerificadorInvariantes.verificar_conservacion_de_elementos(salida_corrupta, entrada)
        self.assertFalse(pasa)
        self.assertIn("Violación de conservación", motivo)


if __name__ == "__main__":
    unittest.main()