"""Gimnasio de Mundo Mental: funciones puras, correctas y deliberadamente lentas.

`entrenamiento/entrenar.py` copia este proyecto a una carpeta de trabajo y deja que el modelo las optimice. Las
reformas adoptadas quedan en la memoria de entrenamiento y sirven de ejemplo en los prompts siguientes. Todas reciben
listas o cadenas (nunca un entero que controle un bucle: el sondeo prueba enteros de hasta 2**31) y están
anotadas, como el código real: la anotación acota el contrato que comprueba el evaluador.
"""


def deduplicar(lista: list) -> list:
    """Quita duplicados conservando el orden de primera aparición."""
    resultado = []
    for x in lista:
        if x not in resultado:
            resultado.append(x)
    return resultado


def interseccion(a: list, b: list) -> list:
    """Elementos de a que también están en b, sin repetir y en el orden de a."""
    resultado = []
    for x in a:
        for y in b:
            if x == y and x not in resultado:
                resultado.append(x)
    return resultado


def diferencia(a: list, b: list) -> list:
    """Elementos de a que no están en b, conservando orden y repeticiones de a."""
    resultado = []
    for x in a:
        encontrado = False
        for y in b:
            if x == y:
                encontrado = True
        if not encontrado:
            resultado.append(x)
    return resultado


def contar_repetidos(lista: list) -> int:
    """Cuántas apariciones repiten un valor ya visto antes."""
    repetidos = 0
    vistos = []
    for x in lista:
        if x in vistos:
            repetidos += 1
        vistos.append(x)
    return repetidos


def frecuencias(lista: list) -> dict:
    """Diccionario valor -> número de apariciones, con las claves en orden de primera aparición."""
    resultado = {}
    for x in lista:
        if x not in resultado:
            resultado[x] = lista.count(x)
    return resultado


def mas_frecuente(lista: list):
    """El valor que más aparece (en empate, el primero en aparecer); None si la lista está vacía."""
    mejor = None
    mejor_cuenta = 0
    for x in lista:
        cuenta = 0
        for y in lista:
            if y == x:
                cuenta += 1
        if cuenta > mejor_cuenta:
            mejor = x
            mejor_cuenta = cuenta
    return mejor


def pares_que_suman_cero(lista: list[int]) -> int:
    """Número de pares de posiciones i < j con lista[i] + lista[j] == 0."""
    total = 0
    for i in range(len(lista)):
        for j in range(len(lista)):
            if i < j and lista[i] + lista[j] == 0:
                total += 1
    return total


def hay_duplicados(lista: list) -> bool:
    """True si algún valor aparece más de una vez."""
    for i in range(len(lista)):
        for j in range(len(lista)):
            if i != j and lista[i] == lista[j]:
                return True
    return False


def unir_con_comas(partes: list) -> str:
    """Une con comas; ojo: no pone coma mientras el texto acumulado siga vacío."""
    texto = ""
    for p in partes:
        if texto:
            texto += ","
        texto += str(p)
    return texto


def invertir_cadena(texto: str) -> str:
    """La cadena al revés."""
    resultado = ""
    for c in texto:
        resultado = c + resultado
    return resultado


def caracteres_unicos(texto: str) -> str:
    """Los caracteres de la cadena sin repetir, en orden de primera aparición."""
    resultado = ""
    for c in texto:
        if c not in resultado:
            resultado += c
    return resultado


def acumulados(lista: list[int]) -> list[int]:
    """Sumas parciales: [a, a+b, a+b+c, ...]."""
    resultado = []
    for i in range(len(lista)):
        total = 0
        for j in range(i + 1):
            total += lista[j]
        resultado.append(total)
    return resultado


def primeros_unicos(lista: list) -> list:
    """Los valores que aparecen exactamente una vez, en su orden original."""
    resultado = []
    for x in lista:
        if lista.count(x) == 1:
            resultado.append(x)
    return resultado


def ordenar_burbuja(lista: list[int]) -> list[int]:
    """Copia ordenada de menor a mayor (sin tocar la original)."""
    copia = list(lista)
    n = len(copia)
    for i in range(n):
        for j in range(n - 1 - i):
            if copia[j] > copia[j + 1]:
                copia[j], copia[j + 1] = copia[j + 1], copia[j]
    return copia


def contar_palabras(texto: str) -> dict:
    """Palabra (separada por espacios) -> veces que aparece, en orden de primera aparición."""
    palabras = texto.split()
    resultado = {}
    for p in palabras:
        if p not in resultado:
            resultado[p] = palabras.count(p)
    return resultado


def prefijo_comun(palabras: list[str]) -> str:
    """El prefijo más largo que comparten todas las cadenas ('' si la lista está vacía)."""
    if not palabras:
        return ""
    prefijo = ""
    for i in range(len(palabras[0])):
        c = palabras[0][i]
        for p in palabras:
            if i >= len(p) or p[i] != c:
                return prefijo
        prefijo = prefijo + c
    return prefijo


def maximo(lista: list[int]):
    """El mayor valor, o None si la lista está vacía."""
    for x in lista:
        es_maximo = True
        for y in lista:
            if y > x:
                es_maximo = False
        if es_maximo:
            return x
    return None


def contar_vocales(texto: str) -> int:
    """Cuántas vocales (a, e, i, o, u, sin tilde, en minúscula o mayúscula) tiene la cadena."""
    vocales = ["a", "e", "i", "o", "u", "A", "E", "I", "O", "U"]
    total = 0
    for c in texto:
        if c in vocales:
            total += 1
    return total
