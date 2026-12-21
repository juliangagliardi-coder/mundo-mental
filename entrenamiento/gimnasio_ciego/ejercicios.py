"""Gimnasio ciego: 20 problemas escritos DESPUÉS del estrés dirigido y de las reglas del 2026-11-19.

Sirve para medir si esas mejoras generalizan a problemas que nadie ha mirado al diseñarlas (como la prueba ciega del
gimnasio difícil). Técnicas distintas de los otros gimnasios: árboles de conteo o mezcla (menores a la derecha),
expandir desde el centro (palíndromos), sumas prefijas con conjunto, extremos tras ordenar, pila, ventana deslizante...

Reglas, como siempre: funciones puras, correctas y deliberadamente lentas; reciben listas o cadenas (ningún entero
controla un bucle: el sondeo prueba enteros de hasta 2**31) y están anotadas.
"""


def primer_unico(texto: str) -> int:
    """Índice del primer carácter que aparece una sola vez; -1 si no hay."""
    for i in range(len(texto)):
        veces = 0
        for c in texto:
            if c == texto[i]:
                veces += 1
        if veces == 1:
            return i
    return -1


def diferencia_simetrica(a: list, b: list) -> list:
    """Valores que están en una sola de las dos listas, sin repetir: primero los de a, luego los de b, en orden de
    primera aparición."""
    resultado = []
    for x in a:
        if x not in b and x not in resultado:
            resultado.append(x)
    for x in b:
        if x not in a and x not in resultado:
            resultado.append(x)
    return resultado


def suma_ventana_maxima(nums: list[int], ancho: int):
    """La mayor suma de `ancho` elementos seguidos; None si ancho <= 0 o es mayor que la lista."""
    if ancho <= 0 or ancho > len(nums):
        return None
    mejor = None
    for i in range(len(nums) - ancho + 1):
        s = 0
        for x in nums[i:i + ancho]:
            s += x
        if mejor is None or s > mejor:
            mejor = s
    return mejor


def pares_iguales(lista: list) -> int:
    """Cuántos pares de posiciones i < j tienen el mismo valor (comparando con ==)."""
    total = 0
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] == lista[j]:
                total += 1
    return total


def agrupar_por_longitud(palabras: list[str]) -> dict:
    """Diccionario longitud -> palabras de esa longitud (en su orden, con repeticiones); claves de menor a mayor."""
    longitudes = []
    for p in palabras:
        if len(p) not in longitudes:
            longitudes.append(len(p))
    for i in range(len(longitudes)):
        for j in range(len(longitudes) - 1 - i):
            if longitudes[j] > longitudes[j + 1]:
                longitudes[j], longitudes[j + 1] = longitudes[j + 1], longitudes[j]
    resultado = {}
    for n in longitudes:
        resultado[n] = [p for p in palabras if len(p) == n]
    return resultado


def comunes_ordenados(a: list[int], b: list[int]) -> list[int]:
    """Valores presentes en las dos listas, sin repetir y de menor a mayor."""
    comunes = []
    for x in a:
        for y in b:
            if x == y and x not in comunes:
                comunes.append(x)
    for i in range(len(comunes)):
        for j in range(len(comunes) - 1 - i):
            if comunes[j] > comunes[j + 1]:
                comunes[j], comunes[j + 1] = comunes[j + 1], comunes[j]
    return comunes


def es_anagrama(a: str, b: str) -> bool:
    """¿Tienen a y b exactamente los mismos caracteres con las mismas repeticiones (distinguiendo mayúsculas)?"""
    if len(a) != len(b):
        return False
    for c in a:
        if a.count(c) != b.count(c):
            return False
    return True


def invertir_cada_palabra(texto: str) -> str:
    """Cada palabra (separada por espacios en blanco) al revés, en su sitio, unidas por un solo espacio."""
    resultado = ""
    for p in texto.split():
        al_reves = ""
        for c in p:
            al_reves = c + al_reves
        if resultado:
            resultado = resultado + " "
        resultado = resultado + al_reves
    return resultado


def menores_a_la_derecha(nums: list[int]) -> list[int]:
    """Para cada posición, cuántos elementos posteriores son estrictamente menores."""
    resultado = []
    for i in range(len(nums)):
        c = 0
        for j in range(i + 1, len(nums)):
            if nums[j] < nums[i]:
                c += 1
        resultado.append(c)
    return resultado


def colapsar_repetidos(texto: str) -> str:
    """Cada racha de caracteres iguales seguidos se queda en uno: «aaabccd» -> «abcd»."""
    resultado = ""
    for c in texto:
        if resultado[-1:] != c:
            resultado = resultado + c
    return resultado


def producto_maximo(nums: list[int]):
    """El mayor producto de dos elementos en posiciones distintas; None si hay menos de dos."""
    mejor = None
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            p = nums[i] * nums[j]
            if mejor is None or p > mejor:
                mejor = p
    return mejor


def subcadenas_palindromas(texto: str) -> int:
    """Cuántas subcadenas no vacías (contando cada posición por separado) se leen igual al revés."""
    total = 0
    for i in range(len(texto)):
        for j in range(i + 1, len(texto) + 1):
            trozo = texto[i:j]
            if trozo == trozo[::-1]:
                total += 1
    return total


def suma_digitos(texto: str) -> int:
    """Suma de todos los dígitos ASCII 0-9 que aparecen en el texto."""
    total = 0
    for d in "0123456789":
        for c in texto:
            if c == d:
                total += int(d)
    return total


def union_ordenada(a: list[int], b: list[int]) -> list[int]:
    """Todos los valores de a y b, sin repetir y de menor a mayor."""
    todos = []
    for x in a + b:
        if x not in todos:
            todos.append(x)
    for i in range(len(todos)):
        menor = i
        for j in range(i + 1, len(todos)):
            if todos[j] < todos[menor]:
                menor = j
        todos[i], todos[menor] = todos[menor], todos[i]
    return todos


def hay_tramo_suma_cero(nums: list[int]) -> bool:
    """¿Hay algún tramo contiguo no vacío que sume 0?"""
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            if sum(nums[i:j + 1]) == 0:
                return True
    return False


def palabra_mas_larga(texto: str) -> str:
    """La palabra más larga (separadas por espacios en blanco); a igual longitud, la primera; "" si no hay."""
    palabras = texto.split()
    orden = list(range(len(palabras)))
    for i in range(len(orden)):
        for j in range(len(orden) - 1 - i):
            if len(palabras[orden[j]]) < len(palabras[orden[j + 1]]):
                orden[j], orden[j + 1] = orden[j + 1], orden[j]
    return palabras[orden[0]] if orden else ""


def ceros_al_final(nums: list[int]) -> list[int]:
    """Los ceros al final; el resto conserva su orden."""
    resultado = list(nums)
    i = 0
    vistos = 0
    while i < len(resultado) - vistos:
        if resultado[i] == 0:
            resultado.append(resultado.pop(i))
            vistos += 1
        else:
            i += 1
    return resultado


def comprimir_lista(lista: list) -> list:
    """Rachas de valores iguales seguidos como pares [valor, veces]: [1, 1, 2] -> [[1, 2], [2, 1]]."""
    resultado = []
    for x in lista:
        if resultado and resultado[len(resultado) - 1][0] == x:
            resultado = resultado[:-1] + [[x, resultado[len(resultado) - 1][1] + 1]]
        else:
            resultado = resultado + [[x, 1]]
    return resultado


def mayoritarios_tercio(lista: list) -> list:
    """Valores que aparecen en más de un tercio de las posiciones, en orden de primera aparición."""
    resultado = []
    for x in lista:
        if lista.count(x) * 3 > len(lista) and x not in resultado:
            resultado.append(x)
    return resultado


def pico(nums: list[int]) -> int:
    """Índice del primer elemento mayor que sus vecinos (en los extremos basta con el único vecino; con un solo
    elemento, 0); -1 si no hay ninguno o la lista está vacía."""
    for i in range(len(nums)):
        izquierda = nums[:i]
        derecha = nums[i + 1:]
        ok_i = len(izquierda) == 0 or izquierda[len(izquierda) - 1] < nums[i]
        ok_d = len(derecha) == 0 or derecha[0] < nums[i]
        if ok_i and ok_d:
            return i
    return -1
