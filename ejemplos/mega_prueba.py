"""Mega-Prueba de Evaluación Continua: 15 desafíos profundos, memoria episódica y fuzzing masivo."""
from __future__ import annotations

import ast
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from mundo_mental import Autoridad, Centinela, CerebroLocal, Guardian

# =====================================================================
# BANCO DE ALGORITMOS EXIGENTES (Familias de problemas)
# =====================================================================

@dataclass
class Desafio:
    id_numero: int
    categoria: str
    nombre: str
    funcion: str
    codigo_ingenuo: str
    instruccion_directa: str
    generador_casos: Callable[[], List[Tuple[Any, Any]]]


DESAFIOS: List[Desafio] = [
    # --- FAMILIA 1: TABLAS HASH Y DEDUPLICACIÓN ---
    Desafio(
        id_numero=1,
        categoria="Hash y Orden",
        nombre="Deduplicar preservando orden estricto",
        funcion="deduplicar_orden",
        codigo_ingenuo='''def deduplicar_orden(lista):
    resultado = []
    for x in lista:
        if x not in resultado:
            resultado.append(x)
    return resultado''',
        instruccion_directa="Optimiza de O(N^2) a O(N) preservando estrictamente el orden de inserción original.",
        generador_casos=lambda: [
            ([5, 1, 3, 5, 2, 1], [5, 1, 3, 2]),
            ([], []),
            ([1] * 200, [1]),
            (list(range(50)) + list(range(50)), list(range(50))),
            ([random.randint(-100, 100) for _ in range(150)], None),
        ]
    ),
    Desafio(
        id_numero=2,
        categoria="Hash y Orden",
        nombre="Intersección de dos listas manteniendo orden",
        funcion="interseccion_ordenada",
        codigo_ingenuo='''def interseccion_ordenada(l1, l2):
    res = []
    for x in l1:
        if x in l2 and x not in res:
            res.append(x)
    return res''',
        instruccion_directa="Optimiza de O(N*M) a O(N+M) usando un conjunto para l2 pero manteniendo orden de l1.",
        generador_casos=lambda: [
            (([4, 9, 5], [9, 4, 9, 8, 4]), [4, 9]),
            (([1, 2, 2, 1], [2, 2]), [2]),
            (([], [1, 2]), []),
            (([random.randint(0, 50) for _ in range(80)], [random.randint(0, 50) for _ in range(80)]), None),
        ]
    ),
    Desafio(
        id_numero=3,
        categoria="Hash y Orden",
        nombre="Primer carácter no repetido",
        funcion="primer_no_repetido",
        codigo_ingenuo='''def primer_no_repetido(cadena):
    for i in range(len(cadena)):
        repetido = False
        for j in range(len(cadena)):
            if i != j and cadena[i] == cadena[j]:
                repetido = True
                break
        if not repetido:
            return cadena[i]
    return None''',
        instruccion_directa="Optimiza de O(N^2) a O(N) contando frecuencias en un solo recorrido previo.",
        generador_casos=lambda: [
            ("abacabad", "c"),
            ("abcabc", None),
            ("z", "z"),
            ("", None),
            ("aabbccddef", "e"),
        ]
    ),

    # --- FAMILIA 2: PREFIX SUMS Y SUBARRAYS ---
    Desafio(
        id_numero=4,
        categoria="Prefix Sums",
        nombre="Existe subarray con suma cero",
        funcion="subarray_suma_cero",
        codigo_ingenuo='''def subarray_suma_cero(nums):
    for i in range(len(nums)):
        acumulado = 0
        for j in range(i, len(nums)):
            acumulado += nums[j]
            if acumulado == 0:
                return True
    return False''',
        instruccion_directa="Optimiza de O(N^2) a O(N) usando un conjunto de sumas de prefijos acumulados.",
        generador_casos=lambda: [
            ([4, 2, -3, 1, 6], True),
            ([4, 2, 0, 1, 6], True),
            ([1, 2, 3], False),
            ([], False),
            ([random.randint(-10, 10) for _ in range(100)], None),
        ]
    ),
    Desafio(
        id_numero=5,
        categoria="Prefix Sums",
        nombre="Número de subarrays que suman K",
        funcion="subarrays_que_suman_k",
        codigo_ingenuo='''def subarrays_que_suman_k(nums, k):
    total = 0
    for i in range(len(nums)):
        suma = 0
        for j in range(i, len(nums)):
            suma += nums[j]
            if suma == k:
                total += 1
    return total''',
        instruccion_directa="Optimiza de O(N^2) a O(N) usando una tabla hash para contar frecuencias de sumas previas.",
        generador_casos=lambda: [
            (([1, 1, 1], 2), 2),
            (([1, 2, 3], 3), 2),
            (([1, -1, 0], 0), 3),
            (([], 5), 0),
        ]
    ),
    Desafio(
        id_numero=6,
        categoria="Prefix Sums",
        nombre="Producto del array excepto el elemento actual",
        funcion="producto_excepto_actual",
        codigo_ingenuo='''def producto_excepto_actual(nums):
    res = []
    for i in range(len(nums)):
        prod = 1
        for j in range(len(nums)):
            if i != j:
                prod *= nums[j]
        res.append(prod)
    return res''',
        instruccion_directa="Optimiza de O(N^2) a O(N) calculando productos hacia adelante y hacia atrás sin división.",
        generador_casos=lambda: [
            ([1, 2, 3, 4], [24, 12, 8, 6]),
            ([0, 0], [0, 0]),
            ([1, 0], [0, 1]),
            ([-1, 1, 0, -3, 3], [0, 0, 9, 0, 0]),
        ]
    ),

    # --- FAMILIA 3: DOS PUNTEROS Y VENTANA DESLIZANTE ---
    Desafio(
        id_numero=7,
        categoria="Dos Punteros",
        nombre="Par que suma K en lista ordenada",
        funcion="dos_suma_ordenada",
        codigo_ingenuo='''def dos_suma_ordenada(nums, k):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == k:
                return (nums[i], nums[j])
    return None''',
        instruccion_directa="Optimiza de O(N^2) a O(N) usando punteros desde los extremos izquierdo y derecho.",
        generador_casos=lambda: [
            (([1, 2, 3, 4, 6], 6), (2, 4)),
            (([2, 5, 9, 11], 11), (2, 9)),
            (([1, 3], 10), None),
            (([], 0), None),
        ]
    ),
    Desafio(
        id_numero=8,
        categoria="Dos Punteros",
        nombre="Mover ceros al final preservando orden relativo",
        funcion="mover_ceros",
        codigo_ingenuo='''def mover_ceros(nums):
    resultado = [x for x in nums if x != 0]
    ceros = [0] * nums.count(0)
    return resultado + ceros''',
        instruccion_directa="Optimiza el paso en un solo bucle O(N) eficiente sin llamar a count() ni crear múltiples listas intermedias.",
        generador_casos=lambda: [
            ([0, 1, 0, 3, 12], [1, 3, 12, 0, 0]),
            ([0], [0]),
            ([1, 2, 3], [1, 2, 3]),
            ([random.choice([0, 1, 2]) for _ in range(120)], None),
        ]
    ),
    Desafio(
        id_numero=9,
        categoria="Dos Punteros",
        nombre="Atrapar agua de lluvia (altura de barras)",
        funcion="atrapar_agua",
        codigo_ingenuo='''def atrapar_agua(alturas):
    n = len(alturas)
    agua = 0
    for i in range(n):
        max_izq = max(alturas[:i+1]) if alturas[:i+1] else 0
        max_der = max(alturas[i:]) if alturas[i:] else 0
        agua += max(0, min(max_izq, max_der) - alturas[i])
    return agua''',
        instruccion_directa="Optimiza de O(N^2) a O(N) usando dos punteros en los extremos reduciendo el espacio a O(1).",
        generador_casos=lambda: [
            ([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1], 6),
            ([4, 2, 0, 3, 2, 5], 9),
            ([1, 1, 1], 0),
            ([], 0),
        ]
    ),

    # --- FAMILIA 4: PILAS Y PARÉNTESIS ---
    Desafio(
        id_numero=10,
        categoria="Pilas y Secuencias",
        nombre="Validar paréntesis, corchetes y llaves",
        funcion="parentesis_validos",
        codigo_ingenuo='''def parentesis_validos(s):
    anterior = None
    while s != anterior:
        anterior = s
        s = s.replace("()", "").replace("[]", "").replace("{}", "")
    return len(s) == 0''',
        instruccion_directa="Optimiza eliminando el bucle replace O(N^2) utilizando una pila (stack) en tiempo O(N).",
        generador_casos=lambda: [
            ("()[]{}", True),
            ("([)]", False),
            ("{[]}", True),
            ("", True),
            ("(((((((((())))))))))", True),
            ("(", False),
        ]
    ),
    Desafio(
        id_numero=11,
        categoria="Pilas y Secuencias",
        nombre="Evaluar Notación Polaca Inversa (Postfijo)",
        funcion="evaluar_rpn",
        codigo_ingenuo='''def evaluar_rpn(tokens):
    pila = []
    for t in tokens:
        if t in "+-*/":
            b = pila.pop()
            a = pila.pop()
            if t == "+": pila.append(a + b)
            elif t == "-": pila.append(a - b)
            elif t == "*": pila.append(a * b)
            elif t == "/": pila.append(int(a / b))
        else:
            pila.append(int(t))
    return pila[0] if pila else 0''',
        instruccion_directa="Optimiza el manejo de operadores y asegura robustez frente a listas vacías.",
        generador_casos=lambda: [
            (["2", "1", "+", "3", "*"], 9),
            (["4", "13", "5", "/", "+"], 6),
            (["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"], 22),
            ([], 0),
        ]
    ),

    # --- FAMILIA 5: INTERVALOS Y ORDENAMIENTO ---
    Desafio(
        id_numero=12,
        categoria="Intervalos",
        nombre="Fusionar intervalos solapados",
        funcion="fusionar_intervalos",
        codigo_ingenuo='''def fusionar_intervalos(intervalos):
    if not intervalos:
        return []
    res = []
    for intervalo in intervalos:
        fusionado = False
        for i in range(len(res)):
            if not (intervalo[1] < res[i][0] or intervalo[0] > res[i][1]):
                res[i] = [min(res[i][0], intervalo[0]), max(res[i][1], intervalo[1])]
                fusionado = True
                break
        if not fusionado:
            res.append(list(intervalo))
    res.sort(key=lambda x: x[0])
    return res''',
        instruccion_directa="Optimiza ordenando una sola vez al inicio O(N log N) e iterando linealmente.",
        generador_casos=lambda: [
            ([[1, 3], [2, 6], [8, 10], [15, 18]], [[1, 6], [8, 10], [15, 18]]),
            ([[1, 4], [4, 5]], [[1, 5]]),
            ([], []),
            ([[1, 4], [0, 4]], [[0, 4]]),
        ]
    ),
    Desafio(
        id_numero=13,
        categoria="Intervalos",
        nombre="Insertar nuevo intervalo y fusionar",
        funcion="insertar_intervalo",
        codigo_ingenuo='''def insertar_intervalo(intervalos, nuevo):
    todos = sorted(intervalos + [nuevo], key=lambda x: x[0])
    if not todos:
        return []
    res = [todos[0]]
    for act in todos[1:]:
        if act[0] <= res[-1][1]:
            res[-1][1] = max(res[-1][1], act[1])
        else:
            res.append(act)
    return res''',
        instruccion_directa="Optimiza en un solo paso O(N) sin concatenar ni reordenar toda la lista.",
        generador_casos=lambda: [
            (([[1, 3], [6, 9]], [2, 5]), [[1, 5], [6, 9]]),
            (([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]), [[1, 2], [3, 10], [12, 16]]),
            (([], [5, 7]), [[5, 7]]),
        ]
    ),

    # --- FAMILIA 6: PROGRAMACIÓN DINÁMICA / MATRICES ---
    Desafio(
        id_numero=14,
        categoria="Dinámica",
        nombre="Caminos únicos en cuadrícula MxN",
        funcion="caminos_unicos",
        codigo_ingenuo='''def caminos_unicos(m, n):
    if m <= 0 or n <= 0:
        return 0
    if m == 1 or n == 1:
        return 1
    return caminos_unicos(m - 1, n) + caminos_unicos(m, n - 1)''',
        instruccion_directa="Optimiza la recursión exponencial O(2^(M+N)) a O(M*N) usando programación dinámica tabular.",
        generador_casos=lambda: [
            ((3, 7), 28),
            ((3, 2), 3),
            ((1, 1), 1),
            ((7, 3), 28),
            ((0, 5), 0),
        ]
    ),
    Desafio(
        id_numero=15,
        categoria="Dinámica",
        nombre="Subcadena común más larga (LCS Longitud)",
        funcion="longitud_lcs",
        codigo_ingenuo='''def longitud_lcs(s1, s2):
    def aux(i, j):
        if i == len(s1) or j == len(s2):
            return 0
        if s1[i] == s2[j]:
            return 1 + aux(i + 1, j + 1)
        return max(aux(i + 1, j), aux(i, j + 1))
    return aux(0, 0)''',
        instruccion_directa="Optimiza la recursión exponencial a O(len(s1)*len(s2)) usando matriz dinámica o memoización.",
        generador_casos=lambda: [
            (("abcde", "ace"), 3),
            (("abc", "abc"), 3),
            (("abc", "def"), 0),
            (("", "a"), 0),
        ]
    ),
]

# =====================================================================
# MEMORIA EPISÓDICA ACTIVA (APRENDIZAJE CONTINUO ENTRE DESAFÍOS)
# =====================================================================

class MemoriaEpisodica:
    """Conserva el código de reformas exitosas indexado por familia/categoría."""

    def __init__(self):
        self._antecedentes: Dict[str, List[Dict[str, str]]] = {}

    def registrar_victoria(self, categoria: str, funcion: str, codigo: str):
        if categoria not in self._antecedentes:
            self._antecedentes[categoria] = []
        self._antecedentes[categoria].append({"funcion": funcion, "codigo": codigo})

    def buscar_antecedente(self, categoria: str) -> Optional[str]:
        if categoria in self._antecedentes and self._antecedentes[categoria]:
            ultimo = self._antecedentes[categoria][-1]
            return f"# Antecedente verificado en '{categoria}' ({ultimo['funcion']}):\n{ultimo['codigo']}"
        return None


# =====================================================================
# ARBITRAJE DE PRUEBAS ADVERSARIAS (FUZZING)
# =====================================================================

def ejecutar_fuzzing(fn_propuesta, fn_original, casos) -> Tuple[bool, str]:
    for entrada, salida_esperada in casos:
        args = entrada if isinstance(entrada, tuple) else (entrada,)
        try:
            res_propuesta = fn_propuesta(*args)
        except Exception as e:
            return False, f"Excepción en runtime para entrada {str(args)[:50]}: {type(e).__name__} ({e})"

        # Comprobación contra oráculo o contra resultado fijo
        res_esperado = salida_esperada if salida_esperada is not None else fn_original(*args)

        if res_propuesta != res_esperado:
            return False, (
                f"Contrato violado con entrada: {str(args)[:50]}\n"
                f"Obtenido: {str(res_propuesta)[:40]} != Esperado: {str(res_esperado)[:40]}"
            )
    return True, "OK"


# =====================================================================
# EJECUTOR PRINCIPAL DEL GAUNTLET
# =====================================================================

def main():
    print("=" * 80)
    print("      MUNDO MENTAL · MEGA-PRUEBA DE EVALUACIÓN CONTINUA (15 DESAFÍOS)       ")
    print("=" * 80)
    print("Iniciando motor de inferencia en proceso (Qwen2.5-Coder-0.5B)...")
    cerebro = CerebroLocal("modelos/qwen2.5-coder-0.5b.gguf")
    guardian = Guardian(".mente")
    autoridad = Autoridad(".mente", Centinela(guardian.buzon), guardian)
    memoria = MemoriaEpisodica()

    total_desafios = len(DESAFIOS)
    adoptados = 0
    rechazados = 0
    auto_correcciones = 0
    antecedentes_usados = 0
    aceleraciones: List[float] = []

    tiempo_global_inicio = time.time()

    for d in DESAFIOS:
        print(f"\n[{d.id_numero:02d}/{total_desafios:02d}] {d.categoria.upper()} -> {d.nombre}")
        casos = d.generador_casos()

        # Compilar código ingenuo
        ns_orig: dict = {}
        exec(d.codigo_ingenuo, {}, ns_orig)
        fn_orig = ns_orig[d.funcion]

        # Consultar antecedentes en Memoria Episódica
        antecedente = memoria.buscar_antecedente(d.categoria)
        if antecedente:
            antecedentes_usados += 1
            print(f"   [Memoria] Reutilizando antecedente previo de '{d.categoria}'...")

        exito = False
        error_contexto = None

        # Bucle de hasta 3 intentos con auto-corrección reflexiva
        for intento in range(1, 4):
            # Prompt directo, conciso, sin sermones
            prompt = (
                f"Instrucción: {d.instruccion_directa}\n"
                f"Nombre obligatorio de la función: '{d.funcion}'."
            )
            if antecedente:
                prompt += f"\nPatrón de referencia verificado:\n{antecedente}"
            if error_contexto:
                prompt += (
                    f"\n[FALLO EN INTENTO ANTERIOR - CORRIGE EXACTAMENTE ESTE CASO]:\n"
                    f"{error_contexto}"
                )

            t0_gen = time.perf_counter()
            codigo_candidato = cerebro.transformar_codigo(prompt, d.codigo_ingenuo)
            t_gen = time.perf_counter() - t0_gen

            # 1. Validación AST
            try:
                ast.parse(codigo_candidato)
            except SyntaxError as e:
                error_contexto = f"Error de sintaxis AST en línea {e.lineno}: {e.msg}"
                print(f"   [Intento {intento}] Fallo de sintaxis ({t_gen:.1f}s)")
                continue

            # 2. Carga en espacio estéril
            ns_cand: dict = {}
            try:
                exec(codigo_candidato, {}, ns_cand)
            except Exception as e:
                error_contexto = f"Error de ejecución al compilar: {type(e).__name__}: {e}"
                print(f"   [Intento {intento}] Error de carga: {e} ({t_gen:.1f}s)")
                continue

            fn_cand = ns_cand.get(d.funcion)
            if not callable(fn_cand):
                error_contexto = f"No definiste la función '{d.funcion}'"
                print(f"   [Intento {intento}] Función no encontrada ({t_gen:.1f}s)")
                continue

            # 3. Fuzzing agresivo contra el oráculo
            pasa_fuzz, motivo_fuzz = ejecutar_fuzzing(fn_cand, fn_orig, casos)
            if not pasa_fuzz:
                error_contexto = motivo_fuzz
                print(f"   [Intento {intento}] Regresión detectada por Curiosidad ({t_gen:.1f}s)")
                continue

            # Si llegó aquí en intento > 1, es una auto-corrección exitosa
            if intento > 1:
                auto_correcciones += 1
                print(f"   -> ¡Auto-corrección lograda en intento {intento}!")

            # 4. Benchmarking (50 ejecuciones)
            inicio = time.perf_counter()
            for _ in range(50):
                for entrada, _ in casos[:2]:
                    args = entrada if isinstance(entrada, tuple) else (entrada,)
                    fn_orig(*args)
            t_orig = time.perf_counter() - inicio

            inicio = time.perf_counter()
            for _ in range(50):
                for entrada, _ in casos[:2]:
                    args = entrada if isinstance(entrada, tuple) else (entrada,)
                    fn_cand(*args)
            t_cand = time.perf_counter() - inicio

            mejora_pct = ((t_orig - t_cand) / max(1e-7, t_orig)) * 100

            # Criterio de Autoridad: no empeorar el rendimiento
            if t_cand <= t_orig * 1.15:
                adoptados += 1
                aceleraciones.append(mejora_pct)
                memoria.registrar_victoria(d.categoria, d.funcion, codigo_candidato)
                exito = True
                print(f"   ✓ ADOPTADO | T.Orig: {t_orig:.6f}s -> T.Nuevo: {t_cand:.6f}s | Aceleración: {mejora_pct:+.1f}%")
                break
            else:
                error_contexto = f"Fue más lento que el original ({t_cand:.6f}s vs {t_orig:.6f}s)"
                print(f"   [Intento {intento}] Descartado por viabilidad ({mejora_pct:.1f}%)")

        if not exito:
            rechazados += 1
            print(f"   ✗ RECHAZADO por Autoridad tras 3 intentos exhaustivos.")

    tiempo_total = time.time() - tiempo_global_inicio

    # =====================================================================
    # INFORME CONSTITUCIONAL Y DE TELEMETRÍA
    # =====================================================================
    print("\n" + "=" * 80)
    print("                     INFORME CONSTITUCIONAL DE RENDIMIENTO                    ")
    print("=" * 80)
    print(f"Tiempo total de la prueba    : {tiempo_total:.1f} s ({tiempo_total / 60:.2f} minutos)")
    print(f"Desafíos totales evaluados   : {total_desafios}")
    print(f"Reformas adoptadas formalmente: {adoptados} ({adoptados/total_desafios*100:.1f}%)")
    print(f"Reformas vetadas por Autoridad: {rechazados} ({rechazados/total_desafios*100:.1f}%)")
    print(f"Auto-correcciones en bucle   : {auto_correcciones}")
    print(f"Antecedentes de memoria usados: {antecedentes_usados}")
    if aceleraciones:
        print(f"Aceleración promedio del software : {sum(aceleraciones)/len(aceleraciones):+.2f}%")
        print(f"Aceleración máxima alcanzada      : {max(aceleraciones):+.2f}%")
    print("=" * 80)


if __name__ == "__main__":
    main()