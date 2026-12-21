"""Gimnasio difícil (prueba ciega): funciones lentas con una trampa semántica cada una.

Escritas DESPUÉS de congelar el recetario del taller (commit 68e4bb6), para medir si el método generaliza a
problemas que nadie ajustó: el camino clásico y el taller se comparan aquí en igualdad de condiciones.
"""


def comprimir_espacios(texto: str) -> str:
    """Colapsa cada racha de espacios ' ' en uno solo, salvo la racha inicial, que se conserva tal cual."""
    resultado = ""
    previo_espacio = False
    inicio = True
    for c in texto:
        if c == " ":
            if inicio:
                resultado += c
            elif not previo_espacio:
                resultado += c
            previo_espacio = True
        else:
            inicio = False
            previo_espacio = False
            resultado += c
    return resultado


def ultimo_indice(lista: list, x) -> int:
    """Índice de la última aparición de x (comparando con ==), o -1 si no está."""
    encontrado = -1
    for i in range(len(lista)):
        if lista[i] == x:
            encontrado = i
    return encontrado


def sufijo_comun(palabras: list[str]) -> str:
    """El sufijo más largo que comparten todas las cadenas ('' si la lista está vacía)."""
    if not palabras:
        return ""
    sufijo = ""
    for i in range(1, len(palabras[0]) + 1):
        c = palabras[0][-i]
        for p in palabras:
            if i > len(p) or p[-i] != c:
                return sufijo
        sufijo = c + sufijo
    return sufijo


def alternar_mayusculas(texto: str) -> str:
    """Mayúscula en las letras de posición par y minúscula en las impares, contando SOLO las letras."""
    resultado = ""
    n = 0
    for c in texto:
        if c.isalpha():
            resultado += c.upper() if n % 2 == 0 else c.lower()
            n += 1
        else:
            resultado += c
    return resultado


def contar_solapadas(texto: str, sub: str) -> int:
    """Cuántas veces aparece sub en texto, contando apariciones que se solapan ('aaa' tiene 2 'aa'). 0 si sub es ''."""
    if not sub:
        return 0
    n = 0
    for i in range(len(texto)):
        if texto[i:i + len(sub)] == sub:
            n += 1
    return n


def primer_repetido(lista: list):
    """El primer elemento que ya había aparecido antes (recorriendo de izquierda a derecha), o None."""
    for i in range(len(lista)):
        for j in range(i):
            if lista[j] == lista[i]:
                return lista[i]
    return None


def quitar_consecutivos(lista: list) -> list:
    """Quita solo los repetidos CONSECUTIVOS: [1, 1, 2, 1] → [1, 2, 1]."""
    resultado = []
    for x in lista:
        if len(resultado) == 0 or resultado[len(resultado) - 1] != x:
            resultado = resultado + [x]
    return resultado


def rangos(nums: list[int]) -> str:
    """Enteros ordenados a texto compacto: [1, 2, 3, 5, 7, 8] → '1-3,5,7-8'. Los repetidos no cortan un rango."""
    texto = ""
    i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] - nums[j] in (0, 1):
            j += 1
        parte = str(nums[i]) if nums[i] == nums[j] else f"{nums[i]}-{nums[j]}"
        texto = texto + ("," if texto else "") + parte
        i = j + 1
    return texto
