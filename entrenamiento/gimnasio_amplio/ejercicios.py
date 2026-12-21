"""Gimnasio amplio: problemas nuevos y variados para entrenamientos largos (el modo intensivo de `entrenar.py`).

El gimnasio básico ya está casi dominado: repetirlo no enseña nada. Aquí cada ejercicio pide una técnica distinta
(conjuntos, diccionarios, sumas prefijas, ventanas deslizantes, pilas, `join`, ordenar una sola vez, dos punteros,
Kadane, mezcla ordenada...), de modo que cada reforma adoptada deja en la memoria un ejemplo que no tenía.

Reglas, como en el gimnasio básico: funciones puras, correctas y deliberadamente lentas; reciben listas o cadenas
(ningún entero controla un bucle: el sondeo prueba enteros de hasta 2**31) y están anotadas.
"""


def indices_de(lista: list, x) -> list:
    """Índices de todas las apariciones de x (comparando con ==), en orden."""
    resultado = []
    for i in range(len(lista)):
        if lista[: i + 1].count(x) > lista[:i].count(x):
            resultado.append(i)
    return resultado


def maximo_acumulado(nums: list[int]) -> list[int]:
    """En cada posición, el mayor valor visto hasta ahí (incluida)."""
    resultado = []
    for i in range(len(nums)):
        resultado.append(max(nums[: i + 1]))
    return resultado


def segundo_mayor(nums: list[int]):
    """El segundo valor distinto más grande, o None si hay menos de dos valores distintos."""
    distintos = []
    for x in nums:
        if x not in distintos:
            distintos.append(x)
    if len(distintos) < 2:
        return None
    for i in range(len(distintos)):
        for j in range(len(distintos) - 1 - i):
            if distintos[j] > distintos[j + 1]:
                distintos[j], distintos[j + 1] = distintos[j + 1], distintos[j]
    return distintos[-2]


def agrupar_anagramas(palabras: list[str]) -> list:
    """Agrupa las palabras que son anagramas entre sí. Los grupos, en orden de primera aparición; dentro de cada
    grupo, las palabras en su orden original (con repeticiones)."""
    claves = []
    grupos = []
    for p in palabras:
        clave = "".join(sorted(p))
        encontrado = -1
        for k in range(len(claves)):
            if claves[k] == clave:
                encontrado = k
        if encontrado == -1:
            claves.append(clave)
            grupos.append([p])
        else:
            grupos[encontrado].append(p)
    return grupos


def codificar_rachas(texto: str) -> str:
    """Codificación por rachas: «aaabcc» -> «a3b1c2»."""
    resultado = ""
    i = 0
    while i < len(texto):
        j = i
        veces = 0
        while j < len(texto) and texto[j] == texto[i]:
            veces += 1
            j += 1
        resultado = resultado + texto[i] + str(veces)
        i = j
    return resultado


def palabras_unicas(texto: str) -> list[str]:
    """Las palabras (separadas por espacios en blanco) sin repetir, en orden de primera aparición."""
    resultado = []
    for p in texto.split():
        if p not in resultado:
            resultado.append(p)
    return resultado


def invertir_palabras(texto: str) -> str:
    """Las palabras en orden inverso, separadas por un solo espacio."""
    resultado = ""
    for p in texto.split():
        if resultado == "":
            resultado = p
        else:
            resultado = p + " " + resultado
    return resultado


def es_subsecuencia(a: str, b: str) -> bool:
    """¿Aparecen los caracteres de a en b, en el mismo orden (no necesariamente seguidos)?"""
    resto = b
    for c in a:
        pos = -1
        for k in range(len(resto)):
            if resto[k] == c:
                pos = k
                break
        if pos == -1:
            return False
        resto = resto[pos + 1:]
    return True


def pares_con_suma(nums: list[int], objetivo: int) -> int:
    """Cuántos pares de posiciones i < j cumplen nums[i] + nums[j] == objetivo."""
    total = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == objetivo:
                total += 1
    return total


def aplanar(listas: list) -> list:
    """Aplana un nivel: cada elemento que sea una lista se sustituye por sus elementos; el resto se queda igual."""
    resultado = []
    for x in listas:
        if isinstance(x, list):
            resultado = resultado + x
        else:
            resultado = resultado + [x]
    return resultado


def fusionar_ordenadas(a: list[int], b: list[int]) -> list[int]:
    """Todos los elementos de a y b, de menor a mayor (a y b pueden venir desordenadas)."""
    resultado = a + b
    for i in range(len(resultado)):
        for j in range(len(resultado) - 1 - i):
            if resultado[j] > resultado[j + 1]:
                resultado[j], resultado[j + 1] = resultado[j + 1], resultado[j]
    return resultado


def mediana(nums: list[int]):
    """Mediana: el elemento central (tal cual) si hay un número impar; la media de los dos centrales si es par;
    None si la lista está vacía."""
    if not nums:
        return None
    copia = list(nums)
    for i in range(len(copia)):
        menor = i
        for j in range(i + 1, len(copia)):
            if copia[j] < copia[menor]:
                menor = j
        copia[i], copia[menor] = copia[menor], copia[i]
    n = len(copia)
    if n % 2 == 1:
        return copia[n // 2]
    return (copia[n // 2 - 1] + copia[n // 2]) / 2


def menor_ausente(nums: list[int]) -> int:
    """El menor entero no negativo que no está en la lista."""
    k = 0
    while k in nums:
        k += 1
    return k


def racha_mas_larga(lista: list) -> int:
    """Longitud de la racha más larga de elementos iguales seguidos (0 si la lista está vacía)."""
    mejor = 0
    for i in range(len(lista)):
        largo = 0
        for j in range(i, len(lista)):
            if lista[j] == lista[i]:
                largo += 1
            else:
                break
        if largo > mejor:
            mejor = largo
    return mejor


def parentesis_balanceados(texto: str) -> bool:
    """¿Están bien emparejados y anidados los (), [] y {}? El resto de caracteres no cuenta."""
    solo = ""
    for c in texto:
        if c in "()[]{}":
            solo = solo + c
    cambio = True
    while cambio:
        cambio = False
        for k in range(len(solo) - 1):
            if solo[k:k + 2] in ("()", "[]", "{}"):
                solo = solo[:k] + solo[k + 2:]
                cambio = True
                break
    return solo == ""


def mas_frecuentes(lista: list, k: int) -> list:
    """Los k valores más frecuentes, de más a menos frecuente; a igual frecuencia, el que apareció antes."""
    distintos = []
    for x in lista:
        if x not in distintos:
            distintos.append(x)
    veces = [lista.count(x) for x in distintos]
    for i in range(len(distintos)):
        for j in range(len(distintos) - 1 - i):
            if veces[j] < veces[j + 1]:
                veces[j], veces[j + 1] = veces[j + 1], veces[j]
                distintos[j], distintos[j + 1] = distintos[j + 1], distintos[j]
    return distintos[:k] if k > 0 else []


def es_palindromo(texto: str) -> bool:
    """¿Se lee igual al revés, mirando solo letras y dígitos y sin distinguir mayúsculas?"""
    limpio = ""
    for c in texto:
        if c.isalnum():
            limpio = limpio + c.lower()
    al_reves = ""
    for c in limpio:
        al_reves = c + al_reves
    return limpio == al_reves


def posiciones_por_caracter(texto: str) -> dict:
    """Diccionario carácter -> lista de sus posiciones; claves en orden de primera aparición."""
    resultado = {}
    vistos = []
    for c in texto:
        if c not in vistos:
            vistos.append(c)
    for c in vistos:
        resultado[c] = [i for i in range(len(texto)) if texto[i] == c]
    return resultado


def suma_de_unicos(nums: list[int]) -> int:
    """Suma de los valores que aparecen exactamente una vez."""
    total = 0
    for x in nums:
        if nums.count(x) == 1:
            total += x
    return total


def interseccion_multiple(a: list, b: list) -> list:
    """Elementos comunes contando repeticiones (cada uno, tantas veces como el mínimo de sus apariciones en a y en
    b), en el orden en que aparecen en a."""
    disponibles = list(b)
    resultado = []
    for x in a:
        if x in disponibles:
            disponibles.pop(disponibles.index(x))
            resultado.append(x)
    return resultado


def ordenar_por_frecuencia(lista: list) -> list:
    """Los valores distintos, del más frecuente al menos; a igual frecuencia, en orden de primera aparición."""
    distintos = []
    for x in lista:
        if x not in distintos:
            distintos.append(x)
    for i in range(len(distintos)):
        for j in range(len(distintos) - 1 - i):
            if lista.count(distintos[j]) < lista.count(distintos[j + 1]):
                distintos[j], distintos[j + 1] = distintos[j + 1], distintos[j]
    return distintos


def subcadena_sin_repetir(texto: str) -> int:
    """Longitud de la subcadena más larga sin caracteres repetidos."""
    mejor = 0
    for i in range(len(texto)):
        vistos = ""
        for j in range(i, len(texto)):
            if texto[j] in vistos:
                break
            vistos = vistos + texto[j]
        if len(vistos) > mejor:
            mejor = len(vistos)
    return mejor


def contar_inversiones(nums: list[int]) -> int:
    """Cuántos pares de posiciones i < j cumplen nums[i] > nums[j]."""
    total = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] > nums[j]:
                total += 1
    return total


def suma_maxima_contigua(nums: list[int]) -> int:
    """La mayor suma de un tramo contiguo no vacío; 0 si la lista está vacía."""
    if not nums:
        return 0
    mejor = nums[0]
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            s = sum(nums[i: j + 1])
            if s > mejor:
                mejor = s
    return mejor


def repetidos_distintos(lista: list) -> int:
    """Cuántos valores distintos aparecen al menos dos veces."""
    contados = []
    total = 0
    for x in lista:
        if x not in contados and lista.count(x) >= 2:
            contados.append(x)
            total += 1
    return total


def cuadrados_ordenados(nums: list[int]) -> list[int]:
    """Los cuadrados de los números, de menor a mayor."""
    resultado = []
    for x in nums:
        c = x * x
        pos = 0
        while pos < len(resultado) and resultado[pos] <= c:
            pos += 1
        resultado.insert(pos, c)
    return resultado


def mayoritario(lista: list):
    """El valor que aparece en más de la mitad de las posiciones, o None si no hay ninguno."""
    for x in lista:
        if lista.count(x) * 2 > len(lista):
            return x
    return None


def intercalar(a: list, b: list) -> list:
    """Alterna elementos de a y b (empezando por a); lo que sobre de la más larga va al final."""
    resultado = list(a)
    pos = 1
    for x in b:
        if pos <= len(resultado):
            resultado.insert(pos, x)
            pos += 2
        else:
            resultado.append(x)
    return resultado


def quitar_valor(lista: list, x) -> list:
    """La lista sin ninguna aparición de x (comparando con ==), conservando el orden del resto."""
    copia = list(lista)
    while x in copia:
        copia.pop(copia.index(x))
    return copia


def indice_equilibrio(nums: list[int]) -> int:
    """La primera posición cuya suma a la izquierda es igual a la suma a la derecha (sin contarla); -1 si no hay."""
    for i in range(len(nums)):
        if sum(nums[:i]) == sum(nums[i + 1:]):
            return i
    return -1


def veces_del_maximo(nums: list[int]) -> int:
    """Cuántas veces aparece el valor máximo (0 si la lista está vacía)."""
    total = 0
    for x in nums:
        if x == max(nums):
            total += 1
    return total


def letras_mas_comunes(texto: str) -> str:
    """Las letras (sin distinguir mayúsculas) que más se repiten, ordenadas y sin separador; "" si no hay letras."""
    minus = texto.lower()
    mejor = 0
    for c in minus:
        if c.isalpha() and minus.count(c) > mejor:
            mejor = minus.count(c)
    elegidas = []
    for c in minus:
        if c.isalpha() and minus.count(c) == mejor and c not in elegidas:
            elegidas.append(c)
    return "".join(sorted(elegidas))
