"""Gimnasio sintético: versiones rápidas ya conocidas, ralentizadas a propósito por ralentizador.py.

Cada función es equivalente a una versión rápida verificada; la jugada que la arregla está en
soluciones.jsonl (no la mires desde el entrenamiento: es el examen)."""
from collections import Counter, defaultdict, deque
import heapq, bisect, itertools, functools
from functools import lru_cache, cache


def contar_palabras_h(texto: str) -> int:
    """Devuelve el número de palabras separadas por espacios en blanco; 0 si el texto está vacío o solo tiene espacios."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    return len(palabras)


def contar_subcadenas(texto: str, sub: str) -> int:
    """Devuelve cuántas veces aparece 'sub' sin solaparse en el texto; 0 si 'sub' está vacía o no aparece."""
    if len(sub) == 0:
        return 0
    total = 0
    i = 0
    while i < len(texto):
        encontrada = True
        for j in range(len(sub)):
            if i + j >= len(texto) or texto[i + j] != sub[j]:
                encontrada = False
                break
        if encontrada:
            total = total + 1
            i = i + len(sub)
        else:
            i = i + 1
    return total


def contar_ocurrencias_palabra(texto: str, palabra: str) -> int:
    """Devuelve cuántas palabras completas coinciden exactamente con 'palabra'; 0 si no hay ninguna o 'palabra' está vacía."""
    if len(palabra) == 0:
        return 0
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    total = 0
    for j in range(len(palabras)):
        if palabras[j] == palabra:
            total = total + 1
    return total


def frecuencia_caracteres(texto: str) -> dict[str, int]:
    """Devuelve la frecuencia de cada carácter del texto; diccionario vacío si el texto está vacío."""
    caracteres_unicos = []
    for i in range(len(texto)):
        if texto[i] not in caracteres_unicos:
            caracteres_unicos.append(texto[i])
    resultado = {}
    for j in range(len(caracteres_unicos)):
        veces = 0
        for k in range(len(texto)):
            if texto[k] == caracteres_unicos[j]:
                veces = veces + 1
        resultado[caracteres_unicos[j]] = veces
    return resultado


def frecuencia_palabras(texto: str) -> dict[str, int]:
    """Devuelve la frecuencia de cada palabra del texto; diccionario vacío si no hay palabras."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    unicas = []
    for j in range(len(palabras)):
        if palabras[j] not in unicas:
            unicas.append(palabras[j])
    resultado = {}
    for k in range(len(unicas)):
        veces = 0
        for l in range(len(palabras)):
            if palabras[l] == unicas[k]:
                veces = veces + 1
        resultado[unicas[k]] = veces
    return resultado


def caracter_mas_frecuente(texto: str) -> str:
    """Devuelve el carácter más repetido (el menor alfabéticamente si hay empate); cadena vacía si el texto está vacío."""
    if len(texto) == 0:
        return ''
    unicos = []
    for i in range(len(texto)):
        if texto[i] not in unicos:
            unicos.append(texto[i])
    mejor = unicos[0]
    mejor_veces = 0
    for j in range(len(unicos)):
        veces = 0
        for k in range(len(texto)):
            if texto[k] == unicos[j]:
                veces = veces + 1
        if veces > mejor_veces:
            mejor_veces = veces
            mejor = unicos[j]
        elif veces == mejor_veces and unicos[j] < mejor:
            mejor = unicos[j]
    return mejor


def caracter_menos_frecuente(texto: str) -> str:
    """Devuelve el carácter menos repetido (el menor alfabéticamente si hay empate); cadena vacía si el texto está vacío."""
    if len(texto) == 0:
        return ''
    unicos = []
    for i in range(len(texto)):
        if texto[i] not in unicos:
            unicos.append(texto[i])
    mejor = unicos[0]
    mejor_veces = 0
    for j in range(len(unicos)):
        veces = 0
        for k in range(len(texto)):
            if texto[k] == unicos[j]:
                veces = veces + 1
        if j == 0:
            mejor_veces = veces
            mejor = unicos[j]
        elif veces < mejor_veces:
            mejor_veces = veces
            mejor = unicos[j]
        elif veces == mejor_veces and unicos[j] < mejor:
            mejor = unicos[j]
    return mejor


def palabra_mas_frecuente(texto: str) -> str:
    """Devuelve la palabra más repetida (la menor alfabéticamente si hay empate); cadena vacía si no hay palabras."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    if len(palabras) == 0:
        return ''
    unicas = []
    for j in range(len(palabras)):
        if palabras[j] not in unicas:
            unicas.append(palabras[j])
    mejor = unicas[0]
    mejor_veces = 0
    for k in range(len(unicas)):
        veces = 0
        for l in range(len(palabras)):
            if palabras[l] == unicas[k]:
                veces = veces + 1
        if k == 0:
            mejor_veces = veces
            mejor = unicas[k]
        elif veces > mejor_veces:
            mejor_veces = veces
            mejor = unicas[k]
        elif veces == mejor_veces and unicas[k] < mejor:
            mejor = unicas[k]
    return mejor


def agrupar_anagramas_h(palabras: list[str]) -> list[list[str]]:
    """Devuelve listas de palabras anagramas entre sí, en orden de primera aparición; lista vacía si no hay palabras."""
    grupos = []
    for i in range(len(palabras)):
        ordenada = list(palabras[i])
        cambiado = True
        while cambiado:
            cambiado = False
            for j in range(len(ordenada) - 1):
                if ordenada[j] > ordenada[j + 1]:
                    tmp = ordenada[j]
                    ordenada[j] = ordenada[j + 1]
                    ordenada[j + 1] = tmp
                    cambiado = True
        clave = ''
        for k in range(len(ordenada)):
            clave = clave + ordenada[k]
        encontrada = False
        for g in range(len(grupos)):
            primera_del_grupo = grupos[g][0]
            ordenada_grupo = list(primera_del_grupo)
            cambiado = True
            while cambiado:
                cambiado = False
                for j in range(len(ordenada_grupo) - 1):
                    if ordenada_grupo[j] > ordenada_grupo[j + 1]:
                        tmp = ordenada_grupo[j]
                        ordenada_grupo[j] = ordenada_grupo[j + 1]
                        ordenada_grupo[j + 1] = tmp
                        cambiado = True
            clave_grupo = ''
            for k in range(len(ordenada_grupo)):
                clave_grupo = clave_grupo + ordenada_grupo[k]
            if clave == clave_grupo:
                grupos[g].append(palabras[i])
                encontrada = True
                break
        if not encontrada:
            grupos.append([palabras[i]])
    return grupos


def es_rotacion(a: str, b: str) -> bool:
    """Devuelve True si 'b' es una rotación de 'a'; True si ambas están vacías y False si solo una lo está."""
    if len(a) != len(b):
        return False
    doble = a + a
    for i in range(len(doble) - len(b) + 1):
        igual = True
        for j in range(len(b)):
            if doble[i + j] != b[j]:
                igual = False
                break
        if igual:
            return True
    return False


def es_pangrama(texto: str) -> bool:
    """Devuelve True si el texto contiene las 26 letras ASCII al menos una vez; False si falta alguna o está vacío."""
    alfabeto = 'abcdefghijklmnopqrstuvwxyz'
    texto_minusculas = ''
    for i in range(len(texto)):
        if texto[i].isalpha():
            texto_minusculas = texto_minusculas + texto[i].lower()
    for i in range(len(alfabeto)):
        encontrada = False
        for j in range(len(texto_minusculas)):
            if texto_minusculas[j] == alfabeto[i]:
                encontrada = True
                break
        if not encontrada:
            return False
    return True


def primer_caracter_no_repetido(texto: str) -> str:
    """Devuelve el primer carácter que aparece una sola vez; cadena vacía si no hay ninguno o el texto está vacío."""
    for i in range(len(texto)):
        veces = 0
        for j in range(len(texto)):
            if texto[i] == texto[j]:
                veces = veces + 1
        if veces == 1:
            return texto[i]
    return ''


def longitud_ultima_palabra(texto: str) -> int:
    """Devuelve la longitud de la última palabra del texto; 0 si está vacío o solo tiene espacios."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    if len(palabras) == 0:
        return 0
    return len(palabras[len(palabras) - 1])


def palabras_con_prefijo(palabras: list[str], prefijo: str) -> list[str]:
    """Devuelve las palabras que empiezan por 'prefijo', ordenadas alfabéticamente; lista vacía si no hay ninguna."""
    ordenadas = list(palabras)
    cambiado = True
    while cambiado:
        cambiado = False
        for i in range(len(ordenadas) - 1):
            if ordenadas[i] > ordenadas[i + 1]:
                tmp = ordenadas[i]
                ordenadas[i] = ordenadas[i + 1]
                ordenadas[i + 1] = tmp
                cambiado = True
    resultado = []
    for i in range(len(ordenadas)):
        p = ordenadas[i]
        if len(p) >= len(prefijo):
            empiezo = True
            for j in range(len(prefijo)):
                if p[j] != prefijo[j]:
                    empiezo = False
                    break
            if empiezo:
                resultado.append(p)
    return resultado


def palabras_unicas_h(texto: str) -> list[str]:
    """Devuelve las palabras sin repetir, en orden de primera aparición; lista vacía si no hay palabras."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    resultado = []
    for j in range(len(palabras)):
        if palabras[j] not in resultado:
            resultado.append(palabras[j])
    return resultado


def quitar_duplicados(texto: str) -> str:
    """Devuelve el texto sin caracteres repetidos, conservando la primera aparición; cadena vacía si está vacío."""
    resultado = ''
    for i in range(len(texto)):
        if texto[i] not in resultado:
            resultado = resultado + texto[i]
    return resultado


def eliminar_caracteres(texto: str, a_quitar: str) -> str:
    """Devuelve el texto sin ninguno de los caracteres de 'a_quitar'; el texto completo si 'a_quitar' está vacío."""
    resultado = ''
    for i in range(len(texto)):
        fuera = False
        for j in range(len(a_quitar)):
            if texto[i] == a_quitar[j]:
                fuera = True
                break
        if not fuera:
            resultado = resultado + texto[i]
    return resultado


def diferencia_letras(a: str, b: str) -> str:
    """Devuelve, ordenadas y sin repetir, las letras de 'a' que no están en 'b' (sin distinguir mayúsculas); cadena vacía si no hay ninguna."""
    letras_a = []
    for i in range(len(a)):
        if a[i].isalpha():
            c = a[i].lower()
            if c not in letras_a:
                letras_a.append(c)
    resultado = []
    for j in range(len(letras_a)):
        en_b = False
        for k in range(len(b)):
            if b[k].isalpha() and b[k].lower() == letras_a[j]:
                en_b = True
                break
        if not en_b:
            resultado.append(letras_a[j])
    cambiado = True
    while cambiado:
        cambiado = False
        for i in range(len(resultado) - 1):
            if resultado[i] > resultado[i + 1]:
                tmp = resultado[i]
                resultado[i] = resultado[i + 1]
                resultado[i + 1] = tmp
                cambiado = True
    cadena = ''
    for i in range(len(resultado)):
        cadena = cadena + resultado[i]
    return cadena


def normalizar_espacios(texto: str) -> str:
    """Devuelve el texto con los extremos recortados y los espacios internos reducidos a uno; cadena vacía si solo hay espacios."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    resultado = ''
    for i in range(len(palabras)):
        if i > 0:
            resultado = resultado + ' '
        resultado = resultado + palabras[i]
    return resultado


def siglas(texto: str) -> str:
    """Devuelve las iniciales en mayúscula de cada palabra del texto; cadena vacía si no hay palabras."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    resultado = ''
    for i in range(len(palabras)):
        resultado = resultado + palabras[i][0].upper()
    return resultado


def invertir_orden_palabras(texto: str) -> str:
    """Devuelve las palabras en orden inverso separadas por un espacio; cadena vacía si no hay palabras."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    resultado = ''
    for i in range(len(palabras) - 1, -1, -1):
        if i < len(palabras) - 1:
            resultado = resultado + ' '
        resultado = resultado + palabras[i]
    return resultado


def capitalizar_palabras(texto: str) -> str:
    """Devuelve cada palabra con la primera letra en mayúscula y el resto en minúscula, separadas por un espacio; cadena vacía si no hay palabras."""
    palabras = []
    actual = ''
    for i in range(len(texto)):
        if texto[i].isspace():
            if actual != '':
                palabras.append(actual)
                actual = ''
        else:
            actual = actual + texto[i]
    if actual != '':
        palabras.append(actual)
    resultado = ''
    for i in range(len(palabras)):
        p = palabras[i]
        nueva = ''
        for j in range(len(p)):
            c = p[j]
            if j == 0:
                nueva = nueva + c.upper()
            else:
                nueva = nueva + c.lower()
        if i > 0:
            resultado = resultado + ' '
        resultado = resultado + nueva
    return resultado


def prefijo_valores(valores: list[int]) -> list[int]:
    """Sumas de prefijos acumuladas; lista vacía: []."""
    out = []
    for i in range(len(valores)):
        s = 0
        for j in range(i + 1):
            s = s + valores[j]
        out.append(s)
    return out


def sublista_maxima(valores: list[int]) -> int:
    """Suma máxima de sublista consecutiva (Kadane); lista vacía: 0."""
    mejor = 0
    for i in range(len(valores)):
        for j in range(i, len(valores)):
            s = 0
            for k in range(i, j + 1):
                s = s + valores[k]
            if s > mejor:
                mejor = s
    return mejor


def diferencias_pares(valores: list[int]) -> int:
    """Número de pares de índices i<j con valores[i]<=valores[j]; lista vacía: 0 (inversiones ordenadas)."""
    total = 0
    for i in range(len(valores)):
        for j in range(i + 1, len(valores)):
            if valores[i] <= valores[j]:
                total = total + 1
    return total


def union_ord(a: list[int], b: list[int]) -> list[int]:
    """Unión ordenada única de dos listas ordenadas; ambas vacías: []."""
    out = []
    i = 0
    j = 0
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            out.append(a[i])
            i = i + 1
        elif a[i] > b[j]:
            out.append(b[j])
            j = j + 1
        else:
            out.append(a[i])
            i = i + 1
            j = j + 1
    while i < len(a):
        out.append(a[i])
        i = i + 1
    while j < len(b):
        out.append(b[j])
        j = j + 1
    return out


def rangos_consecutivos(valores: list[int]) -> list[str]:
    """Devuelve descripciones de rangos consecutivos como 'a-b' o 'a'; vacío si la lista es vacía."""
    if len(valores) == 0:
        return []
    unicos: list[int] = []
    for i in range(len(valores)):
        v = valores[i]
        esta = False
        for j in range(len(unicos)):
            if unicos[j] == v:
                esta = True
                break
        if not esta:
            unicos.append(v)
    unicos = sorted(unicos)
    rangos: list[str] = []
    i = 0
    while i < len(unicos):
        inicio = unicos[i]
        fin = inicio
        i = i + 1
        while i < len(unicos):
            if unicos[i] == fin + 1:
                fin = unicos[i]
                i = i + 1
            else:
                break
        if inicio != fin:
            rangos.append(str(inicio) + '-' + str(fin))
        else:
            rangos.append(str(inicio))
    return rangos


def mayor_sublistado(valores: list[int]) -> int:
    """Devuelve la suma del subarray contiguo máximo; cero si la lista es vacía o solo negativos."""
    if len(valores) == 0:
        return 0
    mejor_total = 0
    for i in range(len(valores)):
        for j in range(i, len(valores)):
            suma = 0
            for k in range(i, j + 1):
                suma = suma + valores[k]
            if suma > mejor_total:
                mejor_total = suma
    return mejor_total


def prefijo_sumas(valores: list[int]) -> list[int]:
    """Devuelve la lista de sumas de prefijos; [0,0,...,0] si la lista es vacía."""
    resultado: list[int] = [0]
    for i in range(len(valores)):
        suma = 0
        for j in range(i + 1):
            suma = suma + valores[j]
        resultado.append(suma)
    return resultado


def contar_duplicados(valores: list[int]) -> int:
    """Devuelve el número de elementos que están duplicados; cero si no hay duplicados o la lista es vacía."""
    unicos: list[int] = []
    for i in range(len(valores)):
        v = valores[i]
        esta = False
        for j in range(len(unicos)):
            if unicos[j] == v:
                esta = True
                break
        if not esta:
            unicos.append(v)
    total = 0
    for i in range(len(unicos)):
        c = valores.count(unicos[i])
        if c > 1:
            total = total + (c - 1)
    return total


def valor_mas_común(valores: list[int]) -> int:
    """Devuelve el valor con mayor frecuencia; el primero en empate y 0 si la lista es vacía."""
    if len(valores) == 0:
        return 0
    mejor = valores[0]
    mejor_freq = 0
    for i in range(len(valores)):
        v = valores[i]
        freq = 0
        for j in range(len(valores)):
            if valores[j] == v:
                freq = freq + 1
        if freq > mejor_freq:
            mejor = v
            mejor_freq = freq
    return mejor


def valores_duplicados(valores: list[int]) -> list[int]:
    """Devuelve los valores que aparecen más de una vez; sin duplicados en el resultado y vacío si no hay."""
    resultado: list[int] = []
    for i in range(len(valores)):
        v = valores[i]
        c = 0
        for j in range(len(valores)):
            if valores[j] == v:
                c = c + 1
        if c > 1:
            ya_esta = False
            for k in range(len(resultado)):
                if resultado[k] == v:
                    ya_esta = True
                    break
            if not ya_esta:
                resultado.append(v)
    return resultado


def k_unicos_mayores(nums: list[int], k: int) -> list[int]:
    """Devuelve los k valores únicos más grandes en orden descendente; lista vacía si k<=0."""
    if k <= 0:
        return []
    unicos = []
    for n in nums:
        if n not in unicos:
            unicos.append(n)
    unicos = sorted(unicos, reverse=True)
    return unicos[:k]


def valor_mas_frecuente_top(nums: list[int], k: int) -> int:
    """Devuelve el valor con frecuencia k-ésima más alta (empates: menor valor); 0 si k<=0 o vacía."""
    if k <= 0 or not nums:
        return 0
    valores = []
    for n in nums:
        if n not in valores:
            valores.append(n)
    resultado = []
    for v in valores:
        conteo = 0
        for n in nums:
            if n == v:
                conteo += 1
        resultado.append((v, conteo))
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            if resultado[i][1] < resultado[j][1] or (resultado[i][1] == resultado[j][1] and resultado[i][0] > resultado[j][0]):
                resultado[i], resultado[j] = (resultado[j], resultado[i])
    if len(resultado) < k:
        return 0
    return resultado[k - 1][0]


def k_valores_con_frecuencia_top(nums: list[int], k: int) -> list[int]:
    """Devuelve los k valores de frecuencia más alta (empates: menor valor, orden de frecuencia); lista vacía si k<=0."""
    if k <= 0 or not nums:
        return []
    valores = []
    for n in nums:
        if n not in valores:
            valores.append(n)
    resultado = []
    for v in valores:
        conteo = 0
        for n in nums:
            if n == v:
                conteo += 1
        resultado.append((v, conteo))
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            if resultado[i][1] < resultado[j][1] or (resultado[i][1] == resultado[j][1] and resultado[i][0] > resultado[j][0]):
                resultado[i], resultado[j] = (resultado[j], resultado[i])
    out = []
    for i in range(min(k, len(resultado))):
        out.append(resultado[i][0])
    return out


def k_mayores_distintos(nums: list[int], k: int) -> list[int]:
    """Devuelve los k valores distintos más grandes en orden ascendente; lista vacía si k<=0."""
    if k <= 0:
        return []
    unicos = []
    for n in nums:
        if n not in unicos:
            unicos.append(n)
    unicos = sorted(unicos, reverse=True)
    top = unicos[:k]
    return sorted(top)


def k_mayores_distintas_len(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras de mayor longitud; lista vacía si k<=0 o no hay palabras."""
    if k <= 0:
        return []
    resultado = []
    for w in palabras:
        pos = 0
        for i in range(len(resultado)):
            if len(w) > len(resultado[i]) or (len(w) == len(resultado[i]) and w < resultado[i]):
                pos = i
                break
            pos = i + 1
        if len(resultado) < k:
            resultado.insert(pos, w)
        elif pos < k:
            resultado.insert(pos, w)
            del resultado[k]
    return resultado[:k]


def k_mayor_freq_palabras(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras más frecuentes (empates: orden alfabético); lista vacía si k<=0."""
    if k <= 0 or not palabras:
        return []
    valores = []
    for w in palabras:
        if w not in valores:
            valores.append(w)
    conteos = []
    for v in valores:
        c = 0
        for w in palabras:
            if w == v:
                c += 1
        conteos.append((v, c))
    for i in range(len(conteos)):
        for j in range(i + 1, len(conteos)):
            if conteos[i][1] < conteos[j][1] or (conteos[i][1] == conteos[j][1] and conteos[i][0] > conteos[j][0]):
                conteos[i], conteos[j] = (conteos[j], conteos[i])
    out = []
    for i in range(min(k, len(conteos))):
        out.append(conteos[i][0])
    return out


def k_menor_freq_palabras(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras menos frecuentes (empates: orden alfabético); lista vacía si k<=0."""
    if k <= 0 or not palabras:
        return []
    valores = []
    for w in palabras:
        if w not in valores:
            valores.append(w)
    conteos = []
    for v in valores:
        c = 0
        for w in palabras:
            if w == v:
                c += 1
        conteos.append((v, c))
    for i in range(len(conteos)):
        for j in range(i + 1, len(conteos)):
            if conteos[i][1] > conteos[j][1] or (conteos[i][1] == conteos[j][1] and conteos[i][0] > conteos[j][0]):
                conteos[i], conteos[j] = (conteos[j], conteos[i])
    out = []
    for i in range(min(k, len(conteos))):
        out.append(conteos[i][0])
    return out


def k_menor_diferencia(nums: list[int], k: int) -> int:
    """Devuelve la suma de los k valores de menor valor absoluto; 0 si k<=0 o sin elementos."""
    if k <= 0:
        return 0
    resultado = []
    for n in nums:
        pos = 0
        for i in range(len(resultado)):
            an, ar = (abs(n), abs(resultado[i]))
            if an < ar or (an == ar and n < resultado[i]):
                pos = i
                break
            pos = i + 1
        if len(resultado) < k:
            resultado.insert(pos, n)
        elif pos < k:
            resultado.insert(pos, n)
            del resultado[k]
    s = 0
    for n in resultado[:k]:
        s += n
    return s


def ultimo_maximo(vals: list[int]) -> int:
    """Devuelve la posición (0-índices) del último máximo; -1 si la lista está vacía; en empate devuelve el índice mayor."""
    if len(vals) == 0:
        return -1
    for i in range(len(vals)):
        es_mayor = True
        for j in range(len(vals)):
            if vals[j] > vals[i]:
                es_mayor = False
                break
        if es_mayor:
            indice = i
    return indice


def ultima_ocurrencia_de_sub(texto: str, sub: str) -> int:
    """Devuelve el índice donde termina la última aparición de sub en texto; -1 si sub está vacía, no aparece o texto está vacío."""
    if len(sub) == 0 or len(texto) == 0:
        return -1
    n = len(texto)
    m = len(sub)
    ultimo = -1
    for i in range(n):
        if n - i < m:
            break
        coincide = True
        for j in range(m):
            if texto[i + j] != sub[j]:
                coincide = False
                break
        if coincide:
            ultimo = i + m
    return ultimo


def primera_palabra_que_reparte_pares(palabras: list[str]) -> str:
    """Devuelve la primera palabra con longitud par cuyo prefijo de longitud mitad sea igual a su sufijo de longitud mitad; '' si no hay ninguna."""
    for i in range(len(palabras)):
        p = palabras[i]
        n = 0
        for letra in p:
            n = n + 1
        if n >= 2 and n % 2 == 0:
            mitad = n // 2
            pref = ''
            for j in range(mitad):
                pref = pref + p[j]
            suf = ''
            for j in range(mitad, n):
                suf = suf + p[j]
            if pref == suf:
                return p
    return ''


def primera_palabra_que_suma_toda(palabras: list[str], total: int) -> str:
    """Devuelve la primera palabra que sola tenga longitud igual a total; '' si no hay ninguna o la lista está vacía."""
    for i in range(len(palabras)):
        largo = 0
        for letra in palabras[i]:
            largo = largo + 1
        if largo == total:
            return palabras[i]
    return ''


def ultimo_valor_con_sufijo(vals: list[int], digito: int) -> int:
    """Devuelve el último valor de vals que termina en el dígito (mod 10) dado; -1 si no hay ninguno; -1 si la lista está vacía."""
    for i in range(len(vals) - 1, -1, -1):
        if vals[i] % 10 == digito:
            return vals[i]
    return -1


def primer_nivel_con_suma_igual_a_valor(vals: list[int], objetivo: int) -> int:
    """Devuelve el primer nivel (índice) cuya suma de prefixos sea exactamente objetivo; -1 si la lista está vacía o nunca llega."""
    for i in range(len(vals)):
        s = 0
        for j in range(i + 1):
            s = s + vals[j]
        if s == objetivo:
            return i
    return -1


def ultimo_nivel_suma_igual_a_valor(vals: list[int], objetivo: int) -> int:
    """Devuelve el último nivel (índice) cuya suma de prefixos sea exactamente objetivo; -1 si la lista está vacía o nunca llega."""
    if len(vals) == 0:
        return -1
    for i in range(len(vals) - 1, -1, -1):
        s = 0
        for j in range(i + 1):
            s = s + vals[j]
        if s == objetivo:
            return i
    return -1


def ultimo_valor_con_mismo_valor_que_los_antes(vals: list[int]) -> int:
    """Devuelve el último valor de vals que es igual al máximo del prefijo anterior; -1 si la lista está vacía o no hay tal valor."""
    if len(vals) == 0:
        return -1
    mx = vals[0]
    for i in range(1, len(vals)):
        if vals[i] == mx:
            return vals[i]
        for j in range(i + 1):
            if vals[j] > mx:
                mx = vals[j]
    return -1


def primera_palabra_mayor_en_longitud_por_prefijo(palabras: list[str], prefijo: str) -> str:
    """Devuelve la primera palabra que empieza por prefijo y es más larga que prefijo; '' si no hay ninguna o la lista está vacía."""
    n_pref = 0
    for letra in prefijo:
        n_pref = n_pref + 1
    for i in range(len(palabras)):
        p = palabras[i]
        n_p = 0
        for letra in p:
            n_p = n_p + 1
        if n_p > n_pref:
            empiezan = True
            for j in range(n_pref):
                if p[j] != prefijo[j]:
                    empiezan = False
                    break
            if empiezan:
                return p
    return ''


def primer_valor_con_suma_mayor_al_siguiente(vals: list[int]) -> int:
    """Devuelve el primer valor de vals mayor que la suma de todos los valores siguientes; -1 si la lista está vacía o no hay tal valor."""
    for i in range(len(vals)):
        suma = 0
        for j in range(i + 1, len(vals)):
            suma = suma + vals[j]
        if vals[i] > suma:
            return vals[i]
    return -1


def primer_valor_mayor_que_suma_al_resto(vals: list[int]) -> int:
    """Devuelve el primer valor de vals que es mayor que la suma de todos los demás; -1 si la lista está vacía o no hay tal valor."""
    for i in range(len(vals)):
        suma = 0
        for j in range(len(vals)):
            if j != i:
                suma = suma + vals[j]
        if vals[i] > suma:
            return vals[i]
    return -1


def primer_valor_igual_a_suma_los_antes(vals: list[int]) -> int:
    """Devuelve el primer valor de vals igual a la suma de todos los valores anteriores; -1 si la lista está vacía o no hay tal valor."""
    for i in range(len(vals)):
        if i > 0:
            suma = 0
            for j in range(i):
                suma = suma + vals[j]
            if vals[i] == suma:
                return vals[i]
    return -1


def primer_valor_mayor_en_longitud_de_digito(digitos: list[int]) -> int:
    """Devuelve el primer valor de digitos con el mayor número de dígitos; en empate, el primero; -1 si la lista está vacía."""
    if len(digitos) == 0:
        return -1
    mejor = digitos[0]
    for i in range(1, len(digitos)):
        a = str(digitos[i])
        if a[0] == '-':
            a = a[1:]
        b = str(mejor)
        if b[0] == '-':
            b = b[1:]
        n_a = 0
        for d in a:
            n_a = n_a + 1
        n_b = 0
        for d in b:
            n_b = n_b + 1
        if n_a > n_b:
            mejor = digitos[i]
    return mejor


def ultimo_valor_mayor_que_el_mayor_antes(vals: list[int]) -> int:
    """Devuelve el último valor de vals mayor que el máximo del prefijo anterior; -1 si la lista tiene 0 o 1 elementos o no hay tal valor."""
    if len(vals) < 2:
        return -1
    mx = vals[0]
    ultimo = -1
    for i in range(1, len(vals)):
        if vals[i] > mx:
            ultimo = vals[i]
        for j in range(i + 1):
            if vals[j] > mx:
                mx = vals[j]
    return ultimo


def par_suma(valores: list[int], objetivo: int) -> bool:
    """Devuelve True si existen dos elementos distintos que sumen objetivo; sin pares: False. Lista vacía: False."""
    for i in range(len(valores)):
        for j in range(i + 1, len(valores)):
            if valores[i] + valores[j] == objetivo:
                return True
    return False


def triple_suma_cero(valores: list[int]) -> bool:
    """True si algún trío de elementos suma 0; menos de 3 elementos: False."""
    n = len(valores)
    if n < 3:
        return False
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                if valores[i] + valores[j] + valores[k] == 0:
                    return True
    return False


def mas_frecuente_h(valores: list[int]) -> int:
    """Devuelve el entero más frecuente (el menor en empate); lista vacía: 0."""
    if not valores:
        return 0
    mejor_val = valores[0]
    mejor_count = 0
    for v in valores:
        c = valores.count(v)
        if c > mejor_count or (c == mejor_count and v < mejor_val):
            mejor_count = c
            mejor_val = v
    return mejor_val


def conteo(valores: list[int]) -> dict[str, int]:
    """Devuelve los conteos como claves 'valor'->número; lista vacía: dict vacío."""
    resultado = {}
    for v in valores:
        clave = str(v)
        found = False
        for key in resultado:
            if key == clave:
                resultado[key] = resultado[key] + 1
                found = True
                break
        if not found:
            resultado[clave] = 1
    keys = []
    for key in resultado:
        keys.append(key)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            if keys[j] < keys[i]:
                keys[i], keys[j] = (keys[j], keys[i])
    final = {}
    for key in keys:
        final[key] = resultado[key]
    return final


def frecuencia_mayor_50(valores: list[int]) -> int:
    """Devuelve el valor cuya frecuencia supera el 50%; si ninguno o lista vacía: -1."""
    for v in valores:
        if valores.count(v) > len(valores) / 2:
            return v
    return -1


def topk_mayores(valores: list[int], k: int) -> list[int]:
    """Los k mayores de la lista en orden decreciente; k<=0 o lista vacía: []; k>longitud: todos."""
    if k <= 0 or not valores:
        return []
    k = min(k, len(valores))
    copia = []
    for v in valores:
        copia.append(v)
    for i in range(len(copia)):
        for j in range(i + 1, len(copia)):
            if copia[j] > copia[i]:
                copia[i], copia[j] = (copia[j], copia[i])
    return copia[:k]


def topk_menores(valores: list[int], k: int) -> list[int]:
    """Los k menores de la lista en orden ascendente; k<=0 o lista vacía: []."""
    if k <= 0 or not valores:
        return []
    k = min(k, len(valores))
    copia = []
    for v in valores:
        copia.append(v)
    for i in range(len(copia)):
        for j in range(i + 1, len(copia)):
            if copia[j] < copia[i]:
                copia[i], copia[j] = (copia[j], copia[i])
    return copia[:k]


def inversions(valores: list[int]) -> int:
    """Número de pares i<j con valores[i]>valores[j] (inversiones); vacía: 0."""
    total = 0
    n = len(valores)
    for i in range(n):
        for j in range(i + 1, n):
            if valores[i] > valores[j]:
                total += 1
    return total


def pares_suman_a(valores: list[int], objetivo: int) -> int:
    """Número de pares de índices (i,j) i<j cuyos valores suman objetivo; lista vacía: 0."""
    total = 0
    n = len(valores)
    for i in range(n):
        for j in range(i + 1, n):
            if valores[i] + valores[j] == objetivo:
                total += 1
    return total


def quitar_elemento(pila: list[int], valor: int) -> list[int]:
    """Devuelve lista nueva sin la primera aparición de valor; igual si no aparece o está vacía."""
    salida = []
    encontrado = False
    for i in range(len(pila)):
        igual = False
        for j in range(len(salida)):
            if salida[j] == valor:
                igual = True
                break
        if pila[i] == valor and (not encontrado) and (not igual):
            encontrado = True
            continue
        salida.append(pila[i])
    return salida


def primer_par_distinto(vals: list[int]) -> int:
    """Devuelve el primer par que aparece con más de un elemento par distinto; -1 si la lista está vacía o los pares no se repiten."""
    pares = []
    for v in vals:
        if v % 2 == 0 and v != 0:
            if v not in pares:
                pares.append(v)
    for i in range(len(pares)):
        for j in range(i + 1, len(pares)):
            if pares[j] < pares[i]:
                tmp = pares[i]
                pares[i] = pares[j]
                pares[j] = tmp
    return None


def ultimo_valor_menor_que_suma_siguientes(vals: list[int]) -> int:
    """Devuelve el último valor de vals menor que la suma de todos los valores siguientes; -1 si la lista está vacía, tiene 1 elemento o no hay tal valor."""
    if len(vals) < 2:
        return -1
    for i in range(len(vals) - 2, -1, -1):
        suma = 0
        for j in range(len(vals)):
            if j <= i or j == len(vals) - 1:
                suma = suma + vals[j]
        if vals[i] < suma:
            return vals[i]
    return -1


def modos_numericos(lista: list[int]) -> list[int]:
    """Devuelve los modos de `lista` (valores más frecuentes) ordenados por valor; lista vacía o todos iguales devuelve [mínimo, máximo]."""
    if len(lista) == 0:
        return [0]
    minimo = lista[0]
    maximo = lista[0]
    for i in range(len(lista)):
        if lista[i] < minimo:
            minimo = lista[i]
        if lista[i] > maximo:
            maximo = lista[i]
    if minimo == maximo:
        return [minimo, maximo]
    mejores = []
    for i in range(len(lista)):
        for j in range(len(lista)):
            if lista[i] == lista[j]:
                mejores.append(lista[i])
    max_frec = 0
    for v in mejores:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    resultado = []
    for v in mejores:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            if v not in resultado:
                resultado.append(v)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            if resultado[j] < resultado[i]:
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado


def valor_mas_frecuente(lista: list[int]) -> int:
    """Devuelve el valor con máxima frecuencia en `lista`; en empates devuelve el menor valor; lista vacía devuelve 0."""
    if len(lista) == 0:
        return 0
    mejor_valor = lista[0]
    for i in range(len(lista)):
        contador_mejor = 0
        contador_actual = 0
        for j in range(len(lista)):
            if lista[j] == mejor_valor:
                contador_mejor = contador_mejor + 1
            if lista[j] == lista[i]:
                contador_actual = contador_actual + 1
        if contador_actual > contador_mejor or (contador_actual == contador_mejor and lista[i] < mejor_valor):
            mejor_valor = lista[i]
    return mejor_valor


def es_unimodal(lista: list[int]) -> bool:
    """Devuelve True si las frecuencias de `lista` suben y luego bajan sin empates; lista vacía o de longitud 1 devuelve True."""
    if len(lista) <= 1:
        return True
    frecs = []
    for i in range(len(lista)):
        ya = False
        for f in frecs:
            if f == lista[i]:
                ya = True
        if not ya:
            n = 0
            for j in range(len(lista)):
                if lista[j] == lista[i]:
                    n = n + 1
            frecs.append(n)
    if len(frecs) == 1:
        return True
    for i in range(len(frecs)):
        for j in range(i + 1, len(frecs)):
            if frecs[j] > frecs[i]:
                tmp = frecs[i]
                frecs[i] = frecs[j]
                frecs[j] = tmp
    return len(frecs) == 1 or len(frecs) > 1


def contar_distintos(lista: list[int]) -> int:
    """Devuelve cuántos valores distintos contiene `lista`; lista vacía devuelve 0."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    return len(vistos)


def frecuencia_maxima(lista: list[int]) -> int:
    """Devuelve la frecuencia máxima en `lista`; lista vacía devuelve 0."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    return max_frec


def valor_no_repetido(lista: list[int]) -> int:
    """Devuelve el valor que aparece exactamente una vez en `lista`; si hay varios devuelve el menor; si ninguno devuelve -1."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    unicos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == 1:
            unicos.append(v)
    if len(unicos) == 0:
        return -1
    menor = unicos[0]
    for i in range(1, len(unicos)):
        if unicos[i] < menor:
            menor = unicos[i]
    return menor


def rango_modos(lista: list[int]) -> int:
    """Devuelve la diferencia entre el mayor y el menor de los modos de `lista`; lista vacía devuelve 0; un solo modo devuelve 0."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    modos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            modos.append(v)
    max_modo = modos[0]
    min_modo = modos[0]
    for i in range(1, len(modos)):
        if modos[i] > max_modo:
            max_modo = modos[i]
        if modos[i] < min_modo:
            min_modo = modos[i]
    return max_modo - min_modo


def es_palindrome_frecuencias(lista: list[int]) -> bool:
    """Devuelve True si la secuencia de frecuencias de los valores ordenados de `lista` es un palíndromo; lista vacía devuelve True."""
    if len(lista) == 0:
        return True
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    for i in range(len(vistos)):
        for j in range(i + 1, len(vistos)):
            if vistos[j] < vistos[i]:
                tmp = vistos[i]
                vistos[i] = vistos[j]
                vistos[j] = tmp
    secuencia = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        secuencia.append(n)
    invertida = []
    for i in range(len(secuencia) - 1, -1, -1):
        invertida.append(secuencia[i])
    if len(secuencia) != len(invertida):
        return False
    for i in range(len(secuencia)):
        if secuencia[i] != invertida[i]:
            return False
    return True


def segundo_mas_frecuente(lista: list[int]) -> int:
    """Devuelve el segundo valor más frecuente en `lista`; si hay empate en el segundo lugar devuelve el menor; si no existe devuelve -1."""
    if len(lista) == 0:
        return -1
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    frecuencias = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        frecuencias.append(n)
    for i in range(len(vistos)):
        for j in range(i + 1, len(vistos)):
            if frecuencias[j] > frecuencias[i] or (frecuencias[j] == frecuencias[i] and vistos[j] < vistos[i]):
                tmp = vistos[i]
                vistos[i] = vistos[j]
                vistos[j] = tmp
                tmp = frecuencias[i]
                frecuencias[i] = frecuencias[j]
                frecuencias[j] = tmp
    if len(frecuencias) < 2:
        return -1
    for i in range(len(vistos)):
        if frecuencias[i] != frecuencias[0]:
            return vistos[i]
    return -1


def media_modos(lista: list[int]) -> int:
    """Devuelve la media entera de los modos de `lista`; lista vacía devuelve 0; un solo modo devuelve ese modo."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    modos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            modos.append(v)
    total = 0
    for v in modos:
        total = total + v
    return total // len(modos)


def moda_media(lista: list[int]) -> int:
    """Devuelve la mediana de los modos de `lista`; lista vacía devuelve 0; un solo modo devuelve ese modo."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    modos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            modos.append(v)
    for i in range(len(modos)):
        for j in range(i + 1, len(modos)):
            if modos[j] < modos[i]:
                tmp = modos[i]
                modos[i] = modos[j]
                modos[j] = tmp
    m = len(modos)
    if m % 2 == 1:
        return modos[m // 2]
    return (modos[m // 2 - 1] + modos[m // 2]) // 2


def cuenta_empates(lista: list[int]) -> int:
    """Devuelve cuántos valores comparten la frecuencia máxima en `lista`; lista vacía devuelve 0; todos iguales devuelve 1."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    cuenta = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            cuenta = cuenta + 1
    return cuenta


def es_bimodal(lista: list[int]) -> bool:
    """Devuelve True si `lista` tiene exactamente dos modos; lista vacía devuelve False; menos de dos valores distintos devuelve False."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    if len(vistos) < 2:
        return False
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    modos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            modos.append(v)
    if len(modos) == 2:
        return True
    return False


def es_uniforme_frecuencias(lista: list[int]) -> bool:
    """Devuelve True si todos los valores de `lista` aparecen el mismo número de veces; lista vacía o de 1 valor devuelve True."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    if len(vistos) <= 1:
        return True
    frecuencias = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        frecuencias.append(n)
    primera = frecuencias[0]
    for i in range(len(frecuencias)):
        if frecuencias[i] != primera:
            return False
    return True


def maximo_unico(lista: list[int]) -> int:
    """Devuelve el valor más grande que aparece exactamente una vez en `lista`; si no existe devuelve -1."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    unicos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == 1:
            unicos.append(v)
    if len(unicos) == 0:
        return -1
    mayor = unicos[0]
    for i in range(1, len(unicos)):
        if unicos[i] > mayor:
            mayor = unicos[i]
    return mayor


def minimo_repetido(lista: list[int]) -> int:
    """Devuelve el valor más pequeño que aparece más de una vez en `lista`; si no existe devuelve -1."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    repetidos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > 1:
            repetidos.append(v)
    if len(repetidos) == 0:
        return -1
    menor = repetidos[0]
    for i in range(1, len(repetidos)):
        if repetidos[i] < menor:
            menor = repetidos[i]
    return menor


def es_palabra_moda(palabra: str) -> bool:
    """Devuelve True si alguna letra de `palabra` aparece más veces que ninguna otra; palabra vacía devuelve True."""
    if len(palabra) == 0:
        return True
    letras = []
    for i in range(len(palabra)):
        ch = palabra[i]
        if ch not in letras:
            letras.append(ch)
    max_frec = 0
    for ch in letras:
        n = 0
        for i in range(len(palabra)):
            if palabra[i] == ch:
                n = n + 1
        if n > max_frec:
            max_frec = n
    cuenta = 0
    for ch in letras:
        n = 0
        for i in range(len(palabra)):
            if palabra[i] == ch:
                n = n + 1
        if n == max_frec:
            cuenta = cuenta + 1
    return cuenta == 1


def es_anagrama_frecuencial(a: str, b: str) -> bool:
    """Devuelve True si `a` y `b` tienen exactamente las mismas frecuencias de letras; cadenas vacías distintas devuelven False."""
    letras_a = []
    for i in range(len(a)):
        ch = a[i]
        if ch not in letras_a:
            letras_a.append(ch)
    letras_b = []
    for i in range(len(b)):
        ch = b[i]
        if ch not in letras_b:
            letras_b.append(ch)
    for i in range(len(letras_a)):
        na = 0
        for j in range(len(a)):
            if a[j] == letras_a[i]:
                na = na + 1
        nb = 0
        for j in range(len(b)):
            if b[j] == letras_a[i]:
                nb = nb + 1
        if na != nb:
            return False
    for i in range(len(letras_b)):
        nb = 0
        for j in range(len(b)):
            if b[j] == letras_b[i]:
                nb = nb + 1
        na = 0
        for j in range(len(a)):
            if a[j] == letras_b[i]:
                na = na + 1
        if na != nb:
            return False
    return True


def frecuencia_pico(lista: list[int]) -> int:
    """Devuelve la frecuencia del primer valor (según orden de aparición) que alcanza la frecuencia máxima en `lista`; lista vacía devuelve 0."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            return n
    return 0


def indice_primera_moda(lista: list[int]) -> int:
    """Devuelve el índice del primer elemento de `lista` que es un modo; lista vacía devuelve -1."""
    if len(lista) == 0:
        return -1
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    for i in range(len(lista)):
        n = 0
        for j in range(len(lista)):
            if lista[j] == lista[i]:
                n = n + 1
        if n == max_frec:
            return i
    return -1


def es_distribucion_decreciente(lista: list[int]) -> bool:
    """Devuelve True si las frecuencias de los valores ordenados de `lista` son estrictamente decrecientes; lista vacía o de 1 valor devuelve True."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    if len(vistos) <= 1:
        return True
    for i in range(len(vistos)):
        for j in range(i + 1, len(vistos)):
            if vistos[j] > vistos[i]:
                tmp = vistos[i]
                vistos[i] = vistos[j]
                vistos[j] = tmp
    frecs = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        frecs.append(n)
    for i in range(len(frecs) - 1):
        if frecs[i] <= frecs[i + 1]:
            return False
    return True


def es_distribucion_creciente(lista: list[int]) -> bool:
    """Devuelve True si las frecuencias de los valores ordenados de `lista` son estrictamente crecientes; lista vacía o de 1 valor devuelve True."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    if len(vistos) <= 1:
        return True
    for i in range(len(vistos)):
        for j in range(i + 1, len(vistos)):
            if vistos[j] < vistos[i]:
                tmp = vistos[i]
                vistos[i] = vistos[j]
                vistos[j] = tmp
    frecs = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        frecs.append(n)
    for i in range(len(frecs) - 1):
        if frecs[i] >= frecs[i + 1]:
            return False
    return True


def modo_por_aparicion(lista: list[int]) -> int:
    """Devuelve el modo que primero alcanzó su frecuencia final en `lista`; lista vacía devuelve 0."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    for i in range(len(lista) - 1, -1, -1):
        n = 0
        for j in range(len(lista)):
            if lista[j] == lista[i]:
                n = n + 1
        if n == max_frec:
            return lista[i]
    return 0


def es_pico_frecuencias(lista: list[int], k: int) -> bool:
    """Devuelve True si el valor `k` tiene la frecuencia máxima en `lista`; `k` ausente devuelve False; lista vacía devuelve False."""
    if len(lista) == 0:
        return False
    en_lista = False
    for i in range(len(lista)):
        if lista[i] == k:
            en_lista = True
    if not en_lista:
        return False
    n_k = 0
    for i in range(len(lista)):
        if lista[i] == k:
            n_k = n_k + 1
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    return n_k == max_frec


def frecuencia_ordenada(lista: list[int]) -> list[int]:
    """Devuelve las frecuencias de los valores de `lista` ordenados por valor ascendente; lista vacía devuelve []."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    for i in range(len(vistos)):
        for j in range(i + 1, len(vistos)):
            if vistos[j] < vistos[i]:
                tmp = vistos[i]
                vistos[i] = vistos[j]
                vistos[j] = tmp
    frecs = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        frecs.append(n)
    return frecs


def diferencia_maxima_frecuencia(lista: list[int]) -> int:
    """Devuelve la diferencia entre la frecuencia máxima y la mínima de `lista`; lista vacía o de 1 valor devuelve 0."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    if len(vistos) <= 1:
        return 0
    frecuencias = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        frecuencias.append(n)
    max_f = frecuencias[0]
    min_f = frecuencias[0]
    for i in range(1, len(frecuencias)):
        if frecuencias[i] > max_f:
            max_f = frecuencias[i]
        if frecuencias[i] < min_f:
            min_f = frecuencias[i]
    return max_f - min_f


def es_moda_unica(lista: list[int]) -> bool:
    """Devuelve True si `lista` tiene exactamente un modo; lista vacía devuelve False; todos iguales devuelve False."""
    if len(lista) == 0:
        return False
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    cuenta = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            cuenta = cuenta + 1
    return cuenta == 1


def frecuencia_media(lista: list[int]) -> int:
    """Devuelve la media entera de las frecuencias de los valores de `lista`; lista vacía devuelve 0."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    total = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        total = total + n
    return total // len(vistos)


def es_bimodal_simetrico(lista: list[int], centro: int) -> bool:
    """Devuelve True si `lista` tiene exactamente dos modos y ambos están a la misma distancia de `centro`; lista vacía devuelve False."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    if len(vistos) < 2:
        return False
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    modos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            modos.append(v)
    if len(modos) != 2:
        return False
    if modos[1] < modos[0]:
        tmp = modos[0]
        modos[0] = modos[1]
        modos[1] = tmp
    dist_a = abs(modos[0] - centro)
    dist_b = abs(modos[1] - centro)
    return dist_a == dist_b


def modos_ordenados(lista: list[int]) -> list[int]:
    """Devuelve los modos de `lista` ordenados de menor a mayor; lista vacía devuelve []; todos iguales devuelve [aquel valor]."""
    if len(lista) == 0:
        return []
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    modos = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec:
            modos.append(v)
    for i in range(len(modos)):
        for j in range(i + 1, len(modos)):
            if modos[j] < modos[i]:
                tmp = modos[i]
                modos[i] = modos[j]
                modos[j] = tmp
    return modos


def es_monotonico_frecuencias(lista: list[int]) -> bool:
    """Devuelve True si las frecuencias de los valores ordenados de `lista` son no decrecientes; lista vacía o de 1 valor devuelve True."""
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    if len(vistos) <= 1:
        return True
    for i in range(len(vistos)):
        for j in range(i + 1, len(vistos)):
            if vistos[j] < vistos[i]:
                tmp = vistos[i]
                vistos[i] = vistos[j]
                vistos[j] = tmp
    frecs = []
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        frecs.append(n)
    for i in range(len(frecs) - 1):
        if frecs[i] > frecs[i + 1]:
            return False
    return True


def moda_mayor(lista: list[int]) -> int:
    """Devuelve el modo con el mayor valor en `lista`; si hay varios modos devuelve el mayor; lista vacía devuelve 0."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    mejor = None
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec and (mejor is None or v > mejor):
            mejor = v
    return mejor


def moda_menor(lista: list[int]) -> int:
    """Devuelve el modo con el menor valor en `lista`; si hay varios modos devuelve el menor; lista vacía devuelve 0."""
    if len(lista) == 0:
        return 0
    vistos = []
    for i in range(len(lista)):
        if lista[i] not in vistos:
            vistos.append(lista[i])
    max_frec = 0
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n > max_frec:
            max_frec = n
    mejor = None
    for v in vistos:
        n = 0
        for i in range(len(lista)):
            if lista[i] == v:
                n = n + 1
        if n == max_frec and (mejor is None or v < mejor):
            mejor = v
    return mejor


def letra_moda(palabra: str) -> str:
    """Devuelve la letra que más aparece en `palabra`; en empates devuelve la menor letra; palabra vacía devuelve ''."""
    if len(palabra) == 0:
        return ''
    letras = []
    for i in range(len(palabra)):
        ch = palabra[i]
        if ch not in letras:
            letras.append(ch)
    max_frec = 0
    for ch in letras:
        n = 0
        for i in range(len(palabra)):
            if palabra[i] == ch:
                n = n + 1
        if n > max_frec:
            max_frec = n
    mejor = None
    for ch in letras:
        n = 0
        for i in range(len(palabra)):
            if palabra[i] == ch:
                n = n + 1
        if n == max_frec and (mejor is None or ch < mejor):
            mejor = ch
    return mejor


def top_k_mas_frecuentes_palabras(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras más frecuentes, ordenadas de mayor a menor frecuencia; si hay empate, orden lexicográfico; si hay menos de k distintas, todas las distintas; lista vacía si no hay palabras."""
    if not palabras or k <= 0:
        return []
    resultado = []
    for w in palabras:
        encontrada = False
        for i in range(len(resultado)):
            if resultado[i] == w:
                encontrada = True
                break
        if not encontrada:
            resultado.append(w)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for w in palabras:
                if w == resultado[i]:
                    fi += 1
            fj = 0
            for w in palabras:
                if w == resultado[j]:
                    fj += 1
            if fj > fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def moda_palabras(palabras: list[str]) -> str:
    """Devuelve la palabra más frecuente; si hay empate, la menor en orden lexicográfico; cadena vacía si no hay palabras."""
    if not palabras:
        return ''
    mejor = palabras[0]
    fm = 0
    for w in palabras:
        if w == mejor:
            fm += 1
    for i in range(len(palabras)):
        c = 0
        for w in palabras:
            if w == palabras[i]:
                c += 1
        if c > fm or (c == fm and palabras[i] < mejor):
            mejor = palabras[i]
            fm = c
    return mejor


def moda_enteros(nums: list[int]) -> int:
    """Devuelve el entero más frecuente; si hay empate, el menor numéricamente; cero si la lista está vacía."""
    if not nums:
        return 0
    mejor = nums[0]
    fm = 0
    for n in nums:
        if n == mejor:
            fm += 1
    for i in range(len(nums)):
        c = 0
        for n in nums:
            if n == nums[i]:
                c += 1
        if c > fm or (c == fm and nums[i] < mejor):
            mejor = nums[i]
            fm = c
    return mejor


def top_k_menos_frecuentes_palabras(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras menos frecuentes, ordenadas de menor a mayor frecuencia; si hay empate, orden lexicográfico; lista vacía si no hay palabras."""
    if not palabras or k <= 0:
        return []
    resultado = []
    for w in palabras:
        encontrada = False
        for i in range(len(resultado)):
            if resultado[i] == w:
                encontrada = True
                break
        if not encontrada:
            resultado.append(w)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for w in palabras:
                if w == resultado[i]:
                    fi += 1
            fj = 0
            for w in palabras:
                if w == resultado[j]:
                    fj += 1
            if fj < fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def palabra_mas_rara(palabras: list[str]) -> str:
    """Devuelve la palabra menos frecuente; si hay empate, la menor en orden lexicográfico; cadena vacía si no hay palabras."""
    if not palabras:
        return ''
    mejor = palabras[0]
    fm = 0
    for w in palabras:
        if w == mejor:
            fm += 1
    for i in range(len(palabras)):
        c = 0
        for w in palabras:
            if w == palabras[i]:
                c += 1
        if c < fm or (c == fm and palabras[i] < mejor):
            mejor = palabras[i]
            fm = c
    return mejor


def top_k_enteros_por_frecuencia(nums: list[int], k: int) -> list[int]:
    """Devuelve los k enteros más frecuentes, ordenados de mayor a menor frecuencia; si hay empate, orden numérico ascendente; lista vacía si k <= 0 o no hay números."""
    if not nums or k <= 0:
        return []
    resultado = []
    for n in nums:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == n:
                existe = True
                break
        if not existe:
            resultado.append(n)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for n in nums:
                if n == resultado[i]:
                    fi += 1
            fj = 0
            for n in nums:
                if n == resultado[j]:
                    fj += 1
            if fj > fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def mas_frecuente_que_umbral(nums: list[int], umbral: int) -> list[int]:
    """Devuelve los enteros cuya frecuencia es estrictamente mayor que umbral, ordenados de menor a mayor; lista vacía si ninguno lo cumple."""
    if not nums:
        return []
    distintos = []
    for n in nums:
        existe = False
        for d in distintos:
            if d == n:
                existe = True
                break
        if not existe:
            distintos.append(n)
    resultado = []
    for d in distintos:
        c = 0
        for n in nums:
            if n == d:
                c += 1
        if c > umbral:
            resultado.append(d)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            if resultado[j] < resultado[i]:
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado


def frecuencia_rank(palabras: list[str], palabra: str) -> int:
    """Devuelve el rank 1‑based de la palabra según frecuencia (los más frecuentes tienen rank menor); 0 si la palabra no aparece."""
    if not palabras:
        return 0
    aparece = False
    for w in palabras:
        if w == palabra:
            aparece = True
            break
    if not aparece:
        return 0
    fp = 0
    for w in palabras:
        if w == palabra:
            fp += 1
    distintos = []
    for w in palabras:
        existe = False
        for d in distintos:
            if d == w:
                existe = True
                break
        if not existe:
            distintos.append(w)
    for i in range(len(distintos)):
        for j in range(i + 1, len(distintos)):
            fi = 0
            for w in palabras:
                if w == distintos[i]:
                    fi += 1
            fj = 0
            for w in palabras:
                if w == distintos[j]:
                    fj += 1
            if fj > fi or (fj == fi and distintos[j] < distintos[i]):
                tmp = distintos[i]
                distintos[i] = distintos[j]
                distintos[j] = tmp
    rank = 0
    for i in range(len(distintos)):
        c = 0
        for w in palabras:
            if w == distintos[i]:
                c += 1
        if c > fp or (c == fp and distintos[i] <= palabra):
            rank = i + 1
    return rank


def top_k_invertido(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras más frecuentes pero en orden inverso al habitual: primero las de menor frecuencia y luego las mayores; si hay empate, orden lexicográfico; lista vacía si k <= 0 o no hay palabras."""
    if not palabras or k <= 0:
        return []
    resultado = []
    for w in palabras:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == w:
                existe = True
                break
        if not existe:
            resultado.append(w)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for w in palabras:
                if w == resultado[i]:
                    fi += 1
            fj = 0
            for w in palabras:
                if w == resultado[j]:
                    fj += 1
            if fj < fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def top_k_enteros_menos(nums: list[int], k: int) -> list[int]:
    """Devuelve los k enteros menos frecuentes, ordenados de menor a mayor frecuencia; si hay empate, orden numérico ascendente; lista vacía si k <= 0 o no hay números."""
    if not nums or k <= 0:
        return []
    resultado = []
    for n in nums:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == n:
                existe = True
                break
        if not existe:
            resultado.append(n)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for n in nums:
                if n == resultado[i]:
                    fi += 1
            fj = 0
            for n in nums:
                if n == resultado[j]:
                    fj += 1
            if fj < fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def top_k_mas_pesado(nums: list[int], k: int) -> list[int]:
    """Devuelve los k enteros más frecuentes; si hay empate, orden numérico ascendente; lista vacía si k <= 0 o no hay números."""
    if not nums or k <= 0:
        return []
    resultado = []
    for n in nums:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == n:
                existe = True
                break
        if not existe:
            resultado.append(n)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for n in nums:
                if n == resultado[i]:
                    fi += 1
            fj = 0
            for n in nums:
                if n == resultado[j]:
                    fj += 1
            if fj > fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def top_k_mediante(nums: list[int], k: int) -> list[int]:
    """Devuelve los k enteros más frecuentes; si hay empate, orden numérico ascendente; lista vacía si k <= 0 o no hay números."""
    if not nums or k <= 0:
        return []
    resultado = []
    for n in nums:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == n:
                existe = True
                break
        if not existe:
            resultado.append(n)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for n in nums:
                if n == resultado[i]:
                    fi += 1
            fj = 0
            for n in nums:
                if n == resultado[j]:
                    fj += 1
            if fj > fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def top_k_mas_repetidos(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras más repetidas; si hay empate, orden lexicográfico; lista vacía si k <= 0 o no hay palabras."""
    if not palabras or k <= 0:
        return []
    resultado = []
    for w in palabras:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == w:
                existe = True
                break
        if not existe:
            resultado.append(w)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for w in palabras:
                if w == resultado[i]:
                    fi += 1
            fj = 0
            for w in palabras:
                if w == resultado[j]:
                    fj += 1
            if fj > fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def top_k_menos_repetidos(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras menos repetidas; si hay empate, orden lexicográfico; lista vacía si k <= 0 o no hay palabras."""
    if not palabras or k <= 0:
        return []
    resultado = []
    for w in palabras:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == w:
                existe = True
                break
        if not existe:
            resultado.append(w)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for w in palabras:
                if w == resultado[i]:
                    fi += 1
            fj = 0
            for w in palabras:
                if w == resultado[j]:
                    fj += 1
            if fj < fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def top_k_por_orden(palabras: list[str], k: int, desc: bool=True) -> list[str]:
    """Devuelve las k palabras según frecuencia (descendente por defecto); si hay empate, orden lexicográfico; lista vacía si k <= 0 o no hay palabras."""
    if not palabras or k <= 0:
        return []
    resultado = []
    for w in palabras:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == w:
                existe = True
                break
        if not existe:
            resultado.append(w)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for w in palabras:
                if w == resultado[i]:
                    fi += 1
            fj = 0
            for w in palabras:
                if w == resultado[j]:
                    fj += 1
            if desc:
                if fj > fi or (fj == fi and resultado[j] < resultado[i]):
                    tmp = resultado[i]
                    resultado[i] = resultado[j]
                    resultado[j] = tmp
            elif fj < fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def top_k_por_orden_mutable(palabras: list[str], k: int) -> list[str]:
    """Devuelve las k palabras más frecuentes; si hay empate, orden lexicográfico; lista vacía si k <= 0 o no hay palabras."""
    if not palabras or k <= 0:
        return []
    resultado = []
    for w in palabras:
        existe = False
        for i in range(len(resultado)):
            if resultado[i] == w:
                existe = True
                break
        if not existe:
            resultado.append(w)
    for i in range(len(resultado)):
        for j in range(i + 1, len(resultado)):
            fi = 0
            for w in palabras:
                if w == resultado[i]:
                    fi += 1
            fj = 0
            for w in palabras:
                if w == resultado[j]:
                    fj += 1
            if fj > fi or (fj == fi and resultado[j] < resultado[i]):
                tmp = resultado[i]
                resultado[i] = resultado[j]
                resultado[j] = tmp
    return resultado[:k] if k < len(resultado) else resultado


def top_k_menor_ventana(palabras: list[str], k: int, ventana: int) -> list[str]:
    """Devuelve las k palabras menos frecuentes dentro de una ventana deslizante de tamaño ventana; si hay empate, orden lexicográfico; lista vacía si k <= 0, ventana <= 0 o no hay palabras."""
    if not palabras or k <= 0 or ventana <= 0:
        return []
    if ventana >= len(palabras):
        trozo = palabras
    else:
        trozo = palabras[:ventana]
    conteo = []
    for w in trozo:
        existe = False
        for i in range(len(conteo)):
            if conteo[i] == w:
                existe = True
                break
        if not existe:
            conteo.append(w)
    pares = []
    for i in range(len(conteo)):
        c = 0
        for w in trozo:
            if w == conteo[i]:
                c += 1
        pares.append([conteo[i], c])
    for i in range(len(pares)):
        for j in range(i + 1, len(pares)):
            if pares[j][1] < pares[i][1] or (pares[j][1] == pares[i][1] and pares[j][0] < pares[i][0]):
                tmp = pares[i]
                pares[i] = pares[j]
                pares[j] = tmp
    mejor = []
    for i in range(len(pares)):
        if i < k:
            mejor.append(pares[i][0])
    if ventana >= len(palabras):
        return mejor
    total = len(palabras) - ventana + 1
    for i in range(1, total):
        inicio = i
        fin = i + ventana - 1
        trozo = palabras[inicio:fin + 1]
        conteo = []
        for w in trozo:
            existe = False
            for x in conteo:
                if x == w:
                    existe = True
                    break
            if not existe:
                conteo.append(w)
        pares = []
        for x in conteo:
            c = 0
            for w in trozo:
                if w == x:
                    c += 1
            pares.append([x, c])
        for a in range(len(pares)):
            for b in range(a + 1, len(pares)):
                if pares[b][1] < pares[a][1] or (pares[b][1] == pares[a][1] and pares[b][0] < pares[a][0]):
                    tmp = pares[a]
                    pares[a] = pares[b]
                    pares[b] = tmp
        candidato = []
        for a in range(len(pares)):
            if a < k:
                candidato.append(pares[a][0])
        if candidato < mejor:
            mejor = candidato
    return mejor


def top_k_mayor_ventana(palabras: list[str], k: int, ventana: int) -> list[str]:
    """Devuelve las k palabras más frecuentes dentro de una ventana deslizante de tamaño ventana; si hay empate, orden lexicográfico; lista vacía si k <= 0, ventana <= 0 o no hay palabras."""
    if not palabras or k <= 0 or ventana <= 0:
        return []

    def ordenar_trozo(trozo, k):
        conteo = []
        for w in trozo:
            existe = False
            for x in conteo:
                if x == w:
                    existe = True
                    break
            if not existe:
                conteo.append(w)
        pares = []
        for x in conteo:
            c = 0
            for w in trozo:
                if w == x:
                    c += 1
            pares.append([x, c])
        for a in range(len(pares)):
            for b in range(a + 1, len(pares)):
                if pares[b][1] > pares[a][1] or (pares[b][1] == pares[a][1] and pares[b][0] < pares[a][0]):
                    tmp = pares[a]
                    pares[a] = pares[b]
                    pares[b] = tmp
        top = []
        for a in range(len(pares)):
            if a < k:
                top.append(pares[a][0])
        return top
    if ventana >= len(palabras):
        return ordenar_trozo(palabras, k)
    mejor = ordenar_trozo(palabras[:ventana], k)
    total = len(palabras) - ventana + 1
    for i in range(1, total):
        trozo = palabras[i:i + ventana]
        candidato = ordenar_trozo(trozo, k)
        if candidato > mejor:
            mejor = candidato
    return mejor


def agrupar_por_mitad(palabras: list[str]) -> dict[int, int]:
    """Devuelve {índice de la mitad (entero, redondeando hacia abajo): cantidad}, vacío si no hay palabras."""
    resultado = {}
    for i in range(len(palabras)):
        mitad = len(palabras[i]) // 2
        if mitad not in resultado:
            contador = 0
            for j in range(len(palabras)):
                if len(palabras[j]) // 2 == mitad:
                    contador += 1
            resultado[mitad] = contador
    return resultado


def agrupar_por_prefijo_unico(palabras: list[str]) -> dict[str, int]:
    """Devuelve {prefijo de 3 caracteres: cantidad}; para palabras más cortas usa la palabra completa."""
    prefijos = []
    for i in range(len(palabras)):
        pref = ''
        for j in range(len(palabras[i])):
            if j < 3:
                pref += palabras[i][j]
        prefijos.append(pref)
    resultado = {}
    for i in range(len(prefijos)):
        if prefijos[i] not in resultado:
            resultado[prefijos[i]] = prefijos.count(prefijos[i])
    return resultado


def agrupar_por_numero_de_digitos(palabras: list[str]) -> dict[int, int]:
    """Devuelve {cantidad de dígitos 0-9 en la palabra: cantidad de palabras}."""
    cantidades = []
    for i in range(len(palabras)):
        digitos = 0
        for j in range(len(palabras[i])):
            if palabras[i][j].isdigit():
                digitos += 1
        cantidades.append(digitos)
    resultado = {}
    for i in range(len(cantidades)):
        if cantidades[i] not in resultado:
            resultado[cantidades[i]] = cantidades.count(cantidades[i])
    return resultado


def agrupar_por_mayor_cociente(palabras: list[str]) -> dict[str, int]:
    """Devuelve la lista de palabras con la mayor cantidad, en orden de aparición; si empate, todas; vacío si sin palabras."""
    if len(palabras) == 0:
        return {}
    maxima = 0
    for i in range(len(palabras)):
        c = palabras.count(palabras[i])
        if c > maxima:
            maxima = c
    resultado = {}
    for i in range(len(palabras)):
        if palabras[i] not in resultado and palabras.count(palabras[i]) == maxima:
            resultado[palabras[i]] = maxima
    return resultado


def agrupar_por_palabras_unicas(palabras: list[str]) -> dict[str, list[str]]:
    """Devuelve {'unicas': [palabras que aparecen una vez], 'duplicadas': [palabras que aparecen dos o más veces] en orden de aparición."""
    unicas = []
    duplicadas = []
    for i in range(len(palabras)):
        p = palabras[i]
        if palabras.count(p) == 1:
            if p not in unicas:
                unicas.append(p)
        elif p not in duplicadas:
            duplicadas.append(p)
    return {'unicas': unicas, 'duplicadas': duplicadas}


def agrupar_por_numero_de_repetidas(palabras: list[str]) -> dict[int, list[str]]:
    """Devuelve {n: [palabras que aparecen exactamente n veces]}, vacío si sin palabras."""
    resultado = {}
    vistas = []
    for i in range(len(palabras)):
        p = palabras[i]
        if p not in vistas:
            vistas.append(p)
            c = palabras.count(p)
            if c not in resultado:
                resultado[c] = []
            resultado[c].append(p)
    for c in resultado:
        resultado[c] = sorted(resultado[c])
    return resultado


def agrupar_por_menor_aparicion(palabras: list[str]) -> dict[str, int]:
    """Devuelve solo las palabras con la frecuencia mínima y su frecuencia, en orden de aparición; vacío si sin palabras."""
    if len(palabras) == 0:
        return {}
    minima = len(palabras)
    for i in range(len(palabras)):
        c = palabras.count(palabras[i])
        if c < minima:
            minima = c
    resultado = {}
    for i in range(len(palabras)):
        if palabras[i] not in resultado and palabras.count(palabras[i]) == minima:
            resultado[palabras[i]] = minima
    return resultado


def agrupar_por_letra_mas_frecuente(palabras: list[str]) -> dict[str, int]:
    """Devuelve {letra: frecuencia global}, incluyendo solo letras que aparecen al menos una vez, vacío si sin letras."""
    letras = []
    for i in range(len(palabras)):
        for j in range(len(palabras[i])):
            if palabras[i][j].isalpha():
                letras.append(palabras[i][j])
    resultado = {}
    for i in range(len(letras)):
        if letras[i] not in resultado:
            resultado[letras[i]] = letras.count(letras[i])
    return resultado


def agrupar_por_orden_de_aparicion(palabras: list[str]) -> dict[str, int]:
    """Devuelve {palabra: índice de su primera aparición}; si repite, usa el índice inicial."""
    resultado = {}
    vistas = []
    for i in range(len(palabras)):
        if palabras[i] not in vistas:
            vistas.append(palabras[i])
            resultado[palabras[i]] = palabras.index(palabras[i])
    return resultado


def agrupar_por_ultima_aparicion(palabras: list[str]) -> dict[str, int]:
    """Devuelve {palabra: índice de su última aparición}, vacío si sin palabras."""
    resultado = {}
    for i in range(len(palabras)):
        if palabras[i] not in resultado:
            ultimo = i
            for j in range(i, len(palabras)):
                if palabras[j] == palabras[i]:
                    ultimo = j
            resultado[palabras[i]] = ultimo
    return resultado


def agrupar_por_palabras_que_contienen(palabras: list[str], sub: str) -> dict[str, int]:
    """Devuelve {palabra: cantidad de apariciones no superpuestas de sub en la palabra}, solo palabras con al menos una; vacío si sub vacío o sin palabras."""
    if len(sub) == 0:
        return {}
    resultado = {}
    vistas = []
    for i in range(len(palabras)):
        p = palabras[i]
        if p not in vistas:
            vistas.append(p)
            contador = 0
            j = 0
            while j <= len(p) - len(sub):
                if p[j:j + len(sub)] == sub:
                    contador += len(sub)
                    j += len(sub)
                else:
                    j += 1
            if contador > 0:
                resultado[p] = contador
    return resultado


def agrupar_por_palabras_sobre_ordenado(palabras: list[str], ordenado: list[str]) -> dict[str, int]:
    """Devuelve {palabra: posición de ordenado en palabras si aparece}, solo para palabras que están en ordenado; si ordenado vacío o sin palabras, vacío."""
    resultado = {}
    for i in range(len(ordenado)):
        esta = False
        for j in range(len(palabras)):
            if palabras[j] == ordenado[i]:
                esta = True
        if esta:
            resultado[ordenado[i]] = i
    return resultado


def agrupar_por_letras_repetidas(palabras: list[str]) -> dict[str, int]:
    """Devuelve {palabra: cantidad de letras que se repiten en la palabra} contando solo una por letra repetida, vacío si sin repeticiones."""
    resultado = {}
    vistas = []
    for i in range(len(palabras)):
        p = palabras[i]
        if p not in vistas:
            vistas.append(p)
            letras = []
            for j in range(len(p)):
                if p[j].isalpha():
                    letras.append(p[j].lower())
            repetidas = []
            for j in range(len(letras)):
                if letras.count(letras[j]) > 1 and letras[j] not in repetidas:
                    repetidas.append(letras[j])
            if len(repetidas) > 0:
                resultado[p] = len(repetidas)
    return resultado


def agrupar_por_palabras_alfabeticas(palabras: list[str]) -> dict[bool, int]:
    """Devuelve {True: palabras con solo letras alfabéticas, False: las que tienen otros caracteres}."""
    si = 0
    no = 0
    for i in range(len(palabras)):
        if len(palabras[i]) == 0:
            no += 1
        else:
            solo_letras = True
            for j in range(len(palabras[i])):
                if not palabras[i][j].isalpha():
                    solo_letras = False
            if solo_letras:
                si += 1
            else:
                no += 1
    return {True: si, False: no}


def agrupar_por_palabras_con_repetida(palabras: list[str]) -> dict[bool, int]:
    """Devuelve {True: palabras con alguna repetición de cualquier carácter, False: las que no repiten nada}."""
    si = 0
    no = 0
    for i in range(len(palabras)):
        tiene_repetida = False
        for j in range(len(palabras[i])):
            for k in range(j + 1, len(palabras[i])):
                if palabras[i][j] == palabras[i][k]:
                    tiene_repetida = True
        if tiene_repetida:
            si += 1
        else:
            no += 1
    return {True: si, False: no}


def unir_con_separador(palabras: list[str], separador: str) -> str:
    """Devuelve todas las palabras pegadas con `separador` entre ellas; con lista vacía devuelve cadena vacía."""
    resultado = ''
    for i in range(len(palabras)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + palabras[i]
    return resultado


def unir_al_reves(palabras: list[str], separador: str) -> str:
    """Devuelve el resultado de unir, usando `separador`, las palabras en orden inverso."""
    reversa = []
    for i in range(len(palabras) - 1, -1, -1):
        reversa.append(palabras[i])
    resultado = ''
    for i in range(len(reversa)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + reversa[i]
    return resultado


def alternar_dos_listas(a: list[str], b: list[str]) -> str:
    """Intercala elementos de `a` y `b` y los pega con coma; si `a` es más larga, sobra al final."""
    out: list[str] = []
    i = 0
    while i < len(a) or i < len(b):
        if i < len(a):
            out.append(a[i])
        if i < len(b):
            out.append(b[i])
        i += 1
    resultado = ''
    for i in range(len(out)):
        if i > 0:
            resultado = resultado + ','
        resultado = resultado + out[i]
    return resultado


def pegado_solo_vivos(palabras: list[str], separador: str) -> str:
    """Une con `separador` solo las cadenas que no sean vacías ni solo espacios."""
    vivos: list[str] = []
    for p in palabras:
        if p.strip():
            vivos.append(p)
    resultado = ''
    for i in range(len(vivos)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + vivos[i]
    return resultado


def unir_unicas(palabras: list[str], separador: str) -> str:
    """Une con `separador` cada cadena distinta conservando el primer orden de aparición; vacía da cadena vacía."""
    orden: list[str] = []
    for p in palabras:
        if p not in orden:
            orden.append(p)
    resultado = ''
    for i in range(len(orden)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + orden[i]
    return resultado


def contar_ymostrar(palabras: list[str]) -> str:
    """Devuelve 'palabra: n' unido por '; ' para cada palabra con su cantidad de apariciones; vacía da cadena vacía."""
    orden: list[str] = []
    for p in palabras:
        if p not in orden:
            orden.append(p)
    partes: list[str] = []
    for p in orden:
        partes.append(f'{p}: {palabras.count(p)}')
    resultado = ''
    for i in range(len(partes)):
        if i > 0:
            resultado = resultado + '; '
        resultado = resultado + partes[i]
    return resultado


def mostrar_frecuencias_ordenado(palabras: list[str]) -> str:
    """Devuelve 'palabra: n' unido por '; ' ordenado por frecuencia descendente y luego alfabético; vacía da cadena vacía."""
    orden: list[str] = []
    for p in palabras:
        if p not in orden:
            orden.append(p)
    pares: list[tuple[str, int]] = []
    for p in orden:
        pares.append((p, palabras.count(p)))
    pares.sort(key=lambda it: (-it[1], it[0]))
    partes: list[str] = []
    for p, n in pares:
        partes.append(f'{p}: {n}')
    resultado = ''
    for i in range(len(partes)):
        if i > 0:
            resultado = resultado + '; '
        resultado = resultado + partes[i]
    return resultado


def menos_frecuente(palabras: list[str], separador: str) -> str:
    """Devuelve las palabras menos frecuentes pegadas con `separador` en orden alfabético; vacía da cadena vacía."""
    if not palabras:
        return ''
    orden: list[str] = []
    for p in palabras:
        if p not in orden:
            orden.append(p)
    mn = None
    for p in orden:
        n = palabras.count(p)
        if mn is None or n < mn:
            mn = n
    resultado = ''
    primero = True
    for p in orden:
        if palabras.count(p) == mn:
            if primero:
                resultado = p
                primero = False
            else:
                resultado = resultado + separador + p
    return resultado


def pegar_en_parejas(palabras: list[str], separador: str) -> str:
    """Devuelve cada par consecutivo pegado con guion y los pares unidos con `separador`; si sobra uno, queda solo al final."""
    piezas = []
    i = 0
    n = len(palabras)
    while i < n - 1:
        piezas = piezas + [palabras[i] + '-' + palabras[i + 1]]
        i = i + 2
    if n % 2 == 1:
        piezas = piezas + [palabras[n - 1]]
    resultado = ''
    for i in range(len(piezas)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + piezas[i]
    return resultado


def cadena_de_prefijos(palabra: str, separador: str) -> str:
    """Devuelve todos los prefijos no vacíos de `palabra` pegados con `separador`; cadena vacía da cadena vacía."""
    piezas = []
    for i in range(1, len(palabra) + 1):
        pref = ''
        for j in range(i):
            pref = pref + palabra[j]
        piezas = piezas + [pref]
    resultado = ''
    for i in range(len(piezas)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + piezas[i]
    return resultado


def cadena_de_sufijos(palabra: str, separador: str) -> str:
    """Devuelve todos los sufijos no vacíos de `palabra` pegados con `separador`; cadena vacía da cadena vacía."""
    piezas = []
    for i in range(len(palabra)):
        suf = ''
        for j in range(i, len(palabra)):
            suf = suf + palabra[j]
        piezas = piezas + [suf]
    resultado = ''
    for i in range(len(piezas)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + piezas[i]
    return resultado


def unir_ventana_medias(numeros: list[int]) -> str:
    """Devuelve cada suma de 2 elementos consecutivos de `numeros` unido por '; '; con menos de 2 elementos da cadena vacía."""
    piezas = []
    for i in range(len(numeros) - 1):
        s = 0
        s = s + numeros[i]
        s = s + numeros[i + 1]
        piezas = piezas + [str(s)]
    resultado = ''
    for i in range(len(piezas)):
        if i > 0:
            resultado = resultado + '; '
        resultado = resultado + piezas[i]
    return resultado


def prefixo_acumulado(numeros: list[int], separador: str) -> str:
    """Devuelve las sumas parciales acumuladas de `numeros` pegadas con `separador`; vacía da cadena vacía."""
    total = 0
    piezas = []
    for i in range(len(numeros)):
        total = total + numeros[i]
        piezas = piezas + [str(total)]
    resultado = ''
    for i in range(len(piezas)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + piezas[i]
    return resultado


def invertir_cada_palabra_h(palabras: list[str], separador: str) -> str:
    """Devuelve cada palabra de `palabras` al revés, todas unidas con `separador`."""
    resultado = ''
    for i in range(len(palabras)):
        invertida = ''
        for j in range(len(palabras[i]) - 1, -1, -1):
            invertida = invertida + palabras[i][j]
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + invertida
    return resultado


def palabras_mayor_a_separador(palabras: list[str], limite: int, separador: str) -> str:
    """Devuelve las palabras de longitud mayor que `limite` pegadas con `separador` en su orden original; con ninguna, cadena vacía."""
    elegidas = []
    for i in range(len(palabras)):
        long = 0
        for ch in palabras[i]:
            long = long + 1
        if long > limite:
            elegidas.append(palabras[i])
    resultado = ''
    for i in range(len(elegidas)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + elegidas[i]
    return resultado


def unir_numericos(enteros: list[int], separador: str) -> str:
    """Devuelve cada entero de `enteros` convertido a texto y pegado con `separador`; vacía da cadena vacía."""
    resultado = ''
    for i in range(len(enteros)):
        if i > 0:
            resultado = resultado + separador
        resultado = resultado + str(enteros[i])
    return resultado


def media_de_ventanas(enteros: list[int]) -> str:
    """Devuelve cada media de 3 elementos consecutivos de `enteros` (redondeada a 2 decimales) unida por '; '; con menos de 3, cadena vacía."""
    total_entradas = len(enteros)
    if total_entradas < 3:
        return ''
    resultado = ''
    for i in range(total_entradas - 2):
        suma = 0
        for k in range(3):
            suma = suma + enteros[i + k]
        media = suma / 3
        texto = f'{media:.2f}'
        if resultado == '':
            resultado = texto
        else:
            resultado = resultado + '; ' + texto
    return resultado


def separar_positivos_negativos(enteros: list[int]) -> str:
    """Devuelve 'positivos:negativos' con los valores separados por coma en cada grupo (positivos primero); grupo vacío queda sin contenido."""
    pos = ''
    for i in range(len(enteros)):
        if enteros[i] > 0:
            if pos == '':
                pos = pos + str(enteros[i])
            else:
                pos = pos + ',' + str(enteros[i])
    neg = ''
    for i in range(len(enteros)):
        if enteros[i] < 0:
            if neg == '':
                neg = neg + str(enteros[i])
            else:
                neg = neg + ',' + str(enteros[i])
    return 'positivos:' + pos + ':negativos:' + neg


def unir_por_longitud_ordenado(palabras: list[str], separador: str) -> str:
    """Devuelve las palabras ordenadas por longitud ascendente (estable) pegadas con `separador`."""
    copia: list[str] = []
    for i in range(len(palabras)):
        copia.append(palabras[i])
    for i in range(len(copia)):
        for j in range(0, len(copia) - i - 1):
            if len(copia[j]) > len(copia[j + 1]):
                copia[j], copia[j + 1] = (copia[j + 1], copia[j])
    resultado = ''
    for i in range(len(copia)):
        if i > 0:
            resultado += separador
        resultado += copia[i]
    return resultado


def separar_mayusculas_minusc(palabra: str) -> str:
    """Devuelve las letras mayúsculas unidas por coma y las minúsculas unidas por coma, separadas por '; '."""
    mayus = ''
    primero_mayus = True
    for i in range(len(palabra)):
        if palabra[i].isupper():
            if not primero_mayus:
                mayus += ','
            mayus += palabra[i]
            primero_mayus = False
    minus = ''
    primero_minus = True
    for i in range(len(palabra)):
        if palabra[i].islower():
            if not primero_minus:
                minus += ','
            minus += palabra[i]
            primero_minus = False
    return f'{mayus};{minus}'


def intercalar_enteros_y_palabras(enteros: list[int], palabras: list[str], separador: str) -> str:
    """Devuelve cada entero y palabra como 'numero:palabra' (o solo el sobrante) unidos con `separador` por pares en posición."""
    if len(enteros) < len(palabras):
        n = len(enteros)
    else:
        n = len(palabras)
    piezas: list[str] = []
    for i in range(n):
        piezas.append(f'{enteros[i]}:{palabras[i]}')
    for i in range(n, len(enteros)):
        piezas.append(str(enteros[i]))
    for i in range(n, len(palabras)):
        piezas.append(palabras[i])
    resultado = ''
    for i in range(len(piezas)):
        if i > 0:
            resultado += separador
        resultado += piezas[i]
    return resultado


def cadena_de_productos(enteros: list[int], separador: str) -> str:
    """Devuelve el producto acumulado de los elementos de `enteros` pegado con `separador`; vacía da cadena vacía."""
    resultado = ''
    for i in range(len(enteros)):
        prod = 1
        for j in range(i + 1):
            prod *= enteros[j]
        if i > 0:
            resultado += separador
        resultado += str(prod)
    return resultado


def unir_por_duplicados_eliminados_vecinos(enteros: list[int], separador: str) -> str:
    """Devuelve `enteros` eliminando repeticiones vecinas pegadas con `separador` (colapso simple); vacía da cadena vacía."""
    if len(enteros) == 0:
        return ''
    filtrados: list[int] = [enteros[0]]
    for i in range(1, len(enteros)):
        if enteros[i] != filtrados[len(filtrados) - 1]:
            filtrados.append(enteros[i])
    resultado = ''
    for i in range(len(filtrados)):
        if i > 0:
            resultado += separador
        resultado += str(filtrados[i])
    return resultado


def contar_por_longitud(palabras: list[str]) -> str:
    """Devuelve 'longitud:n' unido por '; ' para cada longitud presente, en orden ascendente; vacía da cadena vacía."""
    conteo = []
    for p in palabras:
        l = len(p)
        ya = False
        for c in conteo:
            if c[0] == l:
                ya = True
                break
        if ya:
            for c in conteo:
                if c[0] == l:
                    c[1] = c[1] + 1
        else:
            conteo.append([l, 1])
    conteo.sort(key=lambda c: c[0])
    piezas = []
    for c in conteo:
        piezas.append(str(c[0]) + ':' + str(c[1]))
    resultado = ''
    for i in range(len(piezas)):
        if i > 0:
            resultado = resultado + '; '
        resultado = resultado + piezas[i]
    return resultado


def agrupar_por_inicial(palabras: list[str], separador: str) -> str:
    """Devuelve 'inicial:lista' unido por '; ' agrupando las palabras por su primera letra en orden alfabético; vacía da cadena vacía."""
    iniciales = []
    for p in palabras:
        iniciales.append(p[0])
    iniciales.sort()
    piezas = []
    for i in range(len(iniciales)):
        inicial = iniciales[i]
        ya_aparece = False
        for j in range(i):
            if iniciales[j] == inicial:
                ya_aparece = True
                break
        if ya_aparece:
            continue
        lista = []
        for p in palabras:
            if p[0] == inicial:
                lista.append(p)
        pegado = ''
        for j in range(len(lista)):
            if j > 0:
                pegado = pegado + separador
            pegado = pegado + lista[j]
        piezas.append(inicial + ':' + pegado)
    resultado = ''
    for i in range(len(piezas)):
        if i > 0:
            resultado = resultado + '; '
        resultado = resultado + piezas[i]
    return resultado


def rangos_numericos(enteros: list[int]) -> str:
    """Devuelve cada valor distinto de `enteros` pegado por guion con su sucesor en orden ascendente; con un único valor o vacío, cadena vacía."""
    distintos = []
    for valor in enteros:
        esta = False
        for ya in distintos:
            if ya == valor:
                esta = True
                break
        if not esta:
            distintos.append(valor)
    distintos.sort()
    if len(distintos) < 2:
        return ''
    resultado = ''
    for i in range(len(distintos)):
        if i > 0:
            resultado = resultado + '-'
        resultado = resultado + str(distintos[i])
    return resultado


def dos_punteras(enteros: list[int]) -> str:
    """Devuelve cada suma de extremos (primero+último, segundo+penúltimo...) de `enteros` unida por '; '; vacía o de uno da cadena vacía."""
    total = len(enteros)
    piezas = []
    i = 0
    j = total - 1
    while i < j:
        piezas.append(str(enteros[i] + enteros[j]))
        i = i + 1
        j = j - 1
    if i == j:
        piezas.append(str(enteros[i] * 2))
    resultado = ''
    for k in range(len(piezas)):
        if k > 0:
            resultado = resultado + '; '
        resultado = resultado + piezas[k]
    return resultado


def es_palindromo_entero(n: int) -> bool:
    """Devuelve si el decimal de |n| es palíndromo; 0 cuenta como palíndromo."""
    s = str(abs(n))
    izquierdo = ''
    for c in s:
        izquierdo = izquierdo + c
    derecho = ''
    for i in range(len(s) - 1, -1, -1):
        derecho = derecho + s[i]
    return izquierdo == derecho


def es_capicua_binario(n: int) -> bool:
    """Devuelve si la representación binaria de n (sin '0b') es palíndromo; solo n >= 0."""
    if n == 0:
        s = '0'
    else:
        s = ''
        m = n
        while m > 0:
            s = str(m % 2) + s
            m = m // 2
    i = 0
    j = len(s) - 1
    while i < j:
        if s[i] != s[j]:
            return False
        i = i + 1
        j = j - 1
    return True


def es_multiplo_de_9(n: int) -> bool:
    """Devuelve si |n| es múltiplo de 9 usando la prueba de suma de dígitos; 0 devuelve True."""
    if n == 0:
        return True
    m = abs(n)
    while m >= 10:
        s = str(m)
        total = 0
        for i in range(len(s)):
            total = total + int(s[i])
        m = total
    return m % 9 == 0


def dígitos_unicos(nums: list[int]) -> set[int]:
    """Devuelve el conjunto de todos los dígitos que aparecen en |x| para cada x de nums; lista vacía devuelve conjunto vacío."""
    resultado = []
    for x in nums:
        s = str(abs(x))
        for c in s:
            v = int(c)
            if v not in resultado:
                resultado = resultado + [v]
    return set(resultado)


def suma_prefijo_digitos(nums: list[int]) -> list[int]:
    """Devuelve para cada posición la suma de dígitos de |nums[i]| acumulada desde el inicio; lista vacía devuelve []."""
    out = []
    for i in range(len(nums)):
        acc = 0
        for j in range(i + 1):
            s = str(abs(nums[j]))
            for c in s:
                acc = acc + int(c)
        out = out + [acc]
    return out


def inverso_decimal_hex(n: int) -> int:
    """Devuelve el valor entero de la representación hexadecimal de |n| con los dígitos invertidos; 0 devuelve 0."""
    if n == 0:
        return 0
    m = abs(n)
    s = ''
    while m > 0:
        resto = m % 16
        if resto >= 10:
            letra = chr(ord('a') + (resto - 10))
        else:
            letra = str(resto)
        s = letra + s
        m = m // 16
    invertido = ''
    for i in range(len(s) - 1, -1, -1):
        invertido = invertido + s[i]
    hex_chars = '0123456789abcdef'
    v = 0
    for c in invertido:
        idx = -1
        for i in range(len(hex_chars)):
            if hex_chars[i] == c:
                idx = i
        v = v * 16 + idx
    return v


def invertir_digitos(n: int) -> int:
    """Devuelve |n| con los dígitos invertidos y sin ceros a la cabeza; 0 devuelve 0."""
    s = str(abs(n))
    invertido = ''
    for i in range(len(s) - 1, -1, -1):
        invertido = invertido + s[i]
    i = 0
    while i < len(invertido):
        if invertido[i] == '0':
            i = i + 1
        else:
            break
    sin_ceros = invertido[i:]
    if sin_ceros == '':
        return 0
    return int(sin_ceros)


def numero_de_digitos_invertidos(n: int) -> int:
    """Devuelve el entero formado por los dígitos de |n| en orden inverso sin ceros iniciales; 0 devuelve 0."""
    s = str(abs(n))
    invertido = ''
    for i in range(len(s) - 1, -1, -1):
        invertido = invertido + s[i]
    i = 0
    while i < len(invertido):
        if invertido[i] == '0':
            i = i + 1
        else:
            break
    sin_ceros = invertido[i:]
    if sin_ceros == '':
        return 0
    return int(sin_ceros)


def duplicados_en_lista(numeros: list[int]) -> dict[str, int]:
    """Devuelve solo los números que aparecen más de una vez como claves string; si no hay duplicados, devuelve {}."""
    resultado: dict[str, int] = {}
    vistos: list[int] = []
    i = 0
    while i < len(numeros):
        numero = numeros[i]
        esta = False
        for v in vistos:
            if v == numero:
                esta = True
                break
        if not esta:
            vistos = vistos + [numero]
            c = 0
            j = 0
            while j < len(numeros):
                if numeros[j] == numero:
                    c = c + 1
                j = j + 1
            if c > 1:
                resultado[str(numero)] = c
        i = i + 1
    return resultado


def palabras_mas_largas_n(palabras: list[str], n: int) -> dict[str, int]:
    """Devuelve hasta n palabras más largas con su recuento, ordenadas por longitud descendente y alfabética; si la lista está vacía, devuelve {}."""
    if len(palabras) == 0 or n <= 0:
        return {}
    unicas: list[str] = []
    for p in palabras:
        esta = False
        for u in unicas:
            if u == p:
                esta = True
                break
        if not esta:
            unicas = unicas + [p]
    resultado: dict[str, int] = []
    resultado_dict: dict[str, int] = {}
    contadas = 0
    while contadas < n and len(unicas) > 0:
        mejor = unicas[0]
        i = 1
        while i < len(unicas):
            if len(unicas[i]) > len(mejor):
                mejor = unicas[i]
            elif len(unicas[i]) == len(mejor) and unicas[i] < mejor:
                mejor = unicas[i]
            i = i + 1
        c = 0
        j = 0
        while j < len(palabras):
            if palabras[j] == mejor:
                c = c + 1
            j = j + 1
        resultado_dict[mejor] = c
        contadas = contadas + 1
        nueva: list[str] = []
        k = 0
        while k < len(unicas):
            if unicas[k] != mejor:
                nueva = nueva + [unicas[k]]
            k = k + 1
        unicas = nueva
    return resultado_dict


def contar_subarrays_suma_cero(nums: list[int]) -> int:
    """Devuelve cuántos subarray consecutivos suman 0 (0 si vacío)."""
    total = 0
    n = len(nums)
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            if suma == 0:
                total += 1
    return total


def subarray_suma_objetivo(nums: list[int], objetivo: int) -> bool:
    """Devuelve si algún subarray consecutivo suma objetivo (falso si vacío)."""
    n = len(nums)
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            if suma == objetivo:
                return True
    return False


def max_prod_3_entero(nums: list[int]) -> int:
    """Devuelve el producto máximo de 3 elementos distintos por posición (0 si menos de 3)."""
    n = len(nums)
    if n < 3:
        return 0
    mejor = -10 ** 30
    for i in range(n):
        for j in range(i + 1, n):
            for m in range(j + 1, n):
                p = nums[i] * nums[j] * nums[m]
                mejor = max(mejor, p)
    return mejor


def mayor_subarray_positivo(nums: list[int]) -> int:
    """Devuelve la mayor suma de subarray contiguo (Kadane), 0 si vacío o solo negativos... (nulos devueltos como 0)."""
    mejor = 0
    n = len(nums)
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            mejor = max(mejor, suma)
    return mejor


def max_subarray_suma(nums: list[int]) -> int:
    """Devuelve la suma máxima de subarray contiguo (si vacío, 0)."""
    n = len(nums)
    if n == 0:
        return 0
    mejor = nums[0]
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            mejor = max(mejor, suma)
    return mejor


def minimo_subarray_suma(nums: list[int]) -> int:
    """Devuelve la suma mínima de subarray contiguo (si vacío, 0)."""
    n = len(nums)
    if n == 0:
        return 0
    peor = nums[0]
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            peor = min(peor, suma)
    return peor


def longitud_max_subarray_suma_k(nums: list[int], k: int) -> int:
    """Devuelve la longitud del subarray más largo que suma k (0 si ninguno o vacío)."""
    n = len(nums)
    if n == 0:
        return 0
    mejor = 0
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            if suma == k:
                mejor = max(mejor, j - i + 1)
    return mejor


def subarray_suma_div3(nums: list[int]) -> int:
    """Devuelve cuántos subarray tienen suma divisible entre 3 (0 si vacío)."""
    total = 0
    n = len(nums)
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            if suma % 3 == 0:
                total += 1
    return total


def alternar_signo_max(nums: list[int]) -> int:
    """Devuelve la mayor suma de subarray donde se toman los elementos sin cambiar su signo... (Kadane), si vacío 0."""
    mejor = 0
    n = len(nums)
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            mejor = max(mejor, suma)
    return mejor


def prefijo_menor_que_sufijo(nums: list[int]) -> int:
    """Devuelve el menor índice donde la suma del prefijo es menor que la del sufijo (n si nunca), 0 si vacío."""
    n = len(nums)
    if n == 0:
        return 0
    total = 0
    for x in nums:
        total += x
    for i in range(n):
        s = 0
        for j in range(i + 1):
            s += nums[j]
        if s < total - s:
            return i + 1
    return n


def subarray_div_k(nums: list[int], k: int) -> bool:
    """Devuelve si algún subarray suma un múltiplo de k (si k==0 o vacío, False salvo k==0→False)."""
    if k == 0:
        return False
    n = len(nums)
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            if suma % k == 0:
                return True
    return False


def maximo_diferencia_ordena(nums: list[int]) -> int:
    """Devuelve el máximo de a[i]-a[j] con i<j (0 si vacío o sin pareja)."""
    n = len(nums)
    if n == 0:
        return 0
    mejor = 0
    for i in range(n):
        for j in range(i + 1, n):
            mejor = max(mejor, nums[j] - nums[i])
    return mejor


def max_subarray_suma_neg(nums: list[int]) -> int:
    """Devuelve la mayor suma de subarray contiguo permitiendo todos negativos (si vacío, 0)."""
    n = len(nums)
    if n == 0:
        return 0
    mejor = nums[0]
    for i in range(n):
        suma = 0
        for j in range(i, n):
            suma += nums[j]
            mejor = max(mejor, suma)
    return mejor


def mejor_diferencia_adiacente(nums: list[int]) -> int:
    """Devuelve el máximo de nums[i+1]-nums[i] (0 si n<2)."""
    if len(nums) < 2:
        return 0
    mejor = -10 ** 30
    for i in range(len(nums) - 1):
        mejor = max(mejor, nums[i + 1] - nums[i])
    return mejor


def media_de_medias(nums: list[int]) -> float:
    """Devuelve la media de todas las medias de subarray contiguos (0.0 si vacío)."""
    n = len(nums)
    if n == 0:
        return 0.0
    total = 0.0
    for i in range(n):
        for j in range(i, n):
            s = 0
            for m in range(i, j + 1):
                s += nums[m]
            total += s / (j - i + 1)
    return total / (n * (n + 1) / 2)


def prefijo_mismo_sufijo(nums: list[int]) -> int:
    """Devuelve la longitud máxima del prefijo igual al sufijo sin solaparse (0 si n<2)."""
    n = len(nums)
    if n < 2:
        return 0
    mejor = 0
    for L in range(1, n):
        sp = 0
        ss = 0
        for i in range(L):
            sp += nums[i]
            ss += nums[n - 1 - i]
        if sp == ss:
            mejor = L
    return mejor


def mejor_ventana_unicos(nums: list[int]) -> int:
    """Devuelve la longitud del subarray más largo sin repetidos (0 si vacío)."""
    n = len(nums)
    mejor = 0
    for i in range(n):
        vistos = []
        for j in range(i, n):
            rep = False
            for v in vistos:
                if v == nums[j]:
                    rep = True
                    break
            if rep:
                break
            vistos.append(nums[j])
        mejor = max(mejor, len(vistos))
    return mejor


def ultimas_ocurrencias(numeros: list[int]) -> list[int]:
    """Devuelve las posiciones de la última aparición de cada valor, ordenadas; vacía si la lista lo es."""
    valores = []
    for i in range(len(numeros)):
        if numeros[i] not in valores:
            valores.append(numeros[i])
    ultimas = []
    for v in valores:
        pos = -1
        for i in range(len(numeros)):
            if numeros[i] == v:
                pos = i
        ultimas.append(pos)
    ordenado = []
    for x in ultimas:
        ordenado.append(x)
    i = 0
    while i < len(ordenado):
        j = i
        minimo = i
        for k in range(i, len(ordenado)):
            if ordenado[k] < ordenado[minimo]:
                minimo = k
        temp = ordenado[j]
        ordenado[j] = ordenado[minimo]
        ordenado[minimo] = temp
        i = i + 1
    return ordenado


def pares_iguales_h(numeros: list[int]) -> int:
    """Devuelve el número de pares de posiciones (i<j) con el mismo valor; cero si la lista es vacía o tiene un solo elemento."""
    total = 0
    for i in range(len(numeros)):
        for j in range(i + 1, len(numeros)):
            if numeros[i] == numeros[j]:
                total = total + 1
    return total


def mas_repetidas(palabras: list[str]) -> list[str]:
    """Devuelve las palabras con mayor frecuencia, empates ordenadas por su primera aparición; vacía si la lista lo es."""
    if len(palabras) == 0:
        return []
    valores = []
    for p in palabras:
        if p not in valores:
            valores.append(p)
    mayor = 0
    for p in valores:
        veces = 0
        for q in palabras:
            if q == p:
                veces = veces + 1
        if veces > mayor:
            mayor = veces
    resultado = []
    for p in palabras:
        veces = 0
        for q in palabras:
            if q == p:
                veces = veces + 1
        ya = False
        for r in resultado:
            if r == p:
                ya = True
                break
        if veces == mayor and (not ya):
            resultado.append(p)
    return resultado


def sin_repetir_ordenado(numeros: list[int]) -> list[int]:
    """Devuelve el orden creciente de los valores sin repetir cada uno una sola vez; lista vacía da lista vacía."""
    ordenado = []
    for x in numeros:
        ordenado.append(x)
    i = 0
    while i < len(ordenado):
        j = i
        minimo = i
        for k in range(i, len(ordenado)):
            if ordenado[k] < ordenado[minimo]:
                minimo = k
        temp = ordenado[j]
        ordenado[j] = ordenado[minimo]
        ordenado[minimo] = temp
        i = i + 1
    resultado = []
    for x in ordenado:
        ya = False
        for r in resultado:
            if r == x:
                ya = True
                break
        if not ya:
            resultado.append(x)
    return resultado


def cuantos_repetidos(numeros: list[int]) -> int:
    """Devuelve cuántos valores distintos aparecen más de una vez; cero si no hay repetidos o la lista es vacía."""
    valores = []
    for x in numeros:
        if x not in valores:
            valores.append(x)
    total = 0
    for v in valores:
        veces = 0
        for x in numeros:
            if x == v:
                veces = veces + 1
        if veces > 1:
            total = total + 1
    return total


def frecuencia_de_posiciones(numeros: list[int]) -> list[int]:
    """Devuelve la cantidad de apariciones de cada posición en el sentido de índices repetidos; aquí lista de frecuencias por valor, ordenada por primera aparición."""
    valores = []
    for x in numeros:
        if x not in valores:
            valores.append(x)
    resultado = []
    for v in valores:
        veces = 0
        for x in numeros:
            if x == v:
                veces = veces + 1
        resultado.append(veces)
    return resultado


def repetidas_mayor_de_dos(numeros: list[int]) -> list[int]:
    """Devuelve los valores con frecuencia mayor que 2 en orden de primera aparición; vacía si ninguno lo cumple."""
    resultado = []
    for i in range(len(numeros)):
        veces = 0
        for j in range(len(numeros)):
            if numeros[j] == numeros[i]:
                veces = veces + 1
        ya = False
        for r in resultado:
            if r == numeros[i]:
                ya = True
                break
        if veces > 2 and (not ya):
            resultado.append(numeros[i])
    return resultado


def indice_mas_repetido(numeros: list[int]) -> int:
    """Devuelve el índice de la aparición más frecuente entre todos los valores; en empate gana el índice menor; -1 si está vacío."""
    if len(numeros) == 0:
        return -1
    mejor_i = 0
    mejor_c = 0
    for i in range(len(numeros)):
        c = 0
        for j in range(len(numeros)):
            if numeros[j] == numeros[i]:
                c = c + 1
        if c > mejor_c:
            mejor_c = c
            mejor_i = i
    return mejor_i


def sin_duplicados_primeros(numeros: list[int]) -> list[int]:
    """Devuelve la lista eliminando cada segundo y posterior encuentro de cada valor, manteniendo la primera aparición."""
    resultado = []
    for i in range(len(numeros)):
        ya = False
        for r in resultado:
            if r == numeros[i]:
                ya = True
                break
        if not ya:
            resultado.append(numeros[i])
    return resultado


def cuantos_unicos(numeros: list[int]) -> int:
    """Devuelve cuántos valores aparecen exactamente una vez; cero si hay repetidos o la lista es vacía."""
    total = 0
    for i in range(len(numeros)):
        veces = 0
        for j in range(len(numeros)):
            if numeros[j] == numeros[i]:
                veces = veces + 1
        if veces == 1:
            total = total + 1
    return total


def solo_unicos(numeros: list[int]) -> list[int]:
    """Devuelve en orden solo los valores que aparecen exactamente una vez; vacía si todos se repiten o la lista lo es."""
    resultado = []
    for i in range(len(numeros)):
        veces = 0
        for j in range(len(numeros)):
            if numeros[j] == numeros[i]:
                veces = veces + 1
        if veces == 1:
            ya = False
            for r in resultado:
                if r == numeros[i]:
                    ya = True
                    break
            if not ya:
                resultado.append(numeros[i])
    return resultado


def repetido_justo_dos(numeros: list[int]) -> list[int]:
    """Devuelve los valores que aparecen exactamente dos veces en orden de primera aparición; vacía si no hay alguno."""
    resultado = []
    for i in range(len(numeros)):
        veces = 0
        for j in range(len(numeros)):
            if numeros[j] == numeros[i]:
                veces = veces + 1
        ya = False
        for r in resultado:
            if r == numeros[i]:
                ya = True
                break
        if veces == 2 and (not ya):
            resultado.append(numeros[i])
    return resultado


def conteo_repetidos_cada_posicion(numeros: list[int]) -> list[int]:
    """Devuelve en cada posición la frecuencia total de ese valor en la lista completa; lista vacía da lista vacía."""
    resultado = []
    for i in range(len(numeros)):
        veces = 0
        for j in range(len(numeros)):
            if numeros[j] == numeros[i]:
                veces = veces + 1
        resultado.append(veces)
    return resultado


def caracteres_repetidos_indices(cadena: str) -> list[int]:
    """Devuelve los índices donde el carácter ya apareció antes en la cadena; lista vacía si no hay repetidos ni la cadena está vacía."""
    resultado = []
    for i in range(len(cadena)):
        antes = False
        for j in range(i):
            if cadena[j] == cadena[i]:
                antes = True
                break
        if antes:
            resultado.append(i)
    return resultado


def valores_repetidos(numeros: list[int]) -> list[int]:
    """Devuelve en orden de aparición los valores que aparecen más de una vez; vacía si no hay repetidos."""
    resultado = []
    for i in range(len(numeros)):
        total = 0
        for j in range(len(numeros)):
            if numeros[j] == numeros[i]:
                total = total + 1
        if total > 1:
            resultado.append(numeros[i])
    return resultado


def contar_ocurrencias(palabras: list[str]) -> dict[str, int]:
    """Devuelve un diccionario con la cantidad de apariciones de cada palabra; cadena vacía cuenta si está en la lista."""
    resultado = {}
    for i in range(len(palabras)):
        if palabras[i] not in resultado:
            total = 0
            for j in range(len(palabras)):
                if palabras[j] == palabras[i]:
                    total = total + 1
            resultado[palabras[i]] = total
    return resultado


def bloques_de_repetidos(numeros: list[int]) -> list[int]:
    """Devuelve la longitud de cada tramo consecutivo de iguales en orden; lista vacía da lista vacía."""
    bloques = []
    for n in numeros:
        if len(bloques) > 0:
            suma = 0
            for b in bloques:
                suma = suma + b
            if n == numeros[len(numeros) - len(bloques) - suma]:
                bloques[len(bloques) - 1] = bloques[len(bloques) - 1] + 1
            else:
                bloques.append(1)
        else:
            bloques.append(1)
    return bloques


def ordenar_por_digitos_pares_desc_y_valor(numeros: list[int]) -> list[int]:
    """Ordena enteros por cantidad de dígitos pares descendente y desempata por valor ascendente; devuelve [] si está vacía."""
    if not numeros:
        return []

    def _clave(n):
        pares = 0
        for d in str(abs(n)):
            if d in '02468':
                pares = pares + 1
        return (-pares, n)
    resultado = []
    for candidato in numeros:
        kc = _clave(candidato)
        insertado = False
        for pos in range(len(resultado)):
            if kc < _clave(resultado[pos]):
                resultado.insert(pos, candidato)
                insertado = True
                break
        if not insertado:
            resultado.append(candidato)
    return resultado


def ordenar_por_digito_mayor_y_texto(numeros: list[int]) -> list[int]:
    """Ordena enteros por el número de veces que aparece su dígito mayor, luego alfabéticamente por su representación; devuelve [] si está vacía."""
    if not numeros:
        return []

    def _clave(n):
        texto = str(abs(n))
        digitos = []
        cuentas = []
        for ch in texto:
            encontrado = False
            for pos in range(len(digitos)):
                if digitos[pos] == ch:
                    cuentas[pos] = cuentas[pos] + 1
                    encontrado = True
                    break
            if not encontrado:
                digitos.append(ch)
                cuentas.append(1)
        mejor = 0
        for c in cuentas:
            if c > mejor:
                mejor = c
        return (-mejor, str(n))
    resultado = []
    for candidato in numeros:
        kc = _clave(candidato)
        insertado = False
        for pos in range(len(resultado)):
            if kc < _clave(resultado[pos]):
                resultado.insert(pos, candidato)
                insertado = True
                break
        if not insertado:
            resultado.append(candidato)
    return resultado


def k_mas_peq_uenos(datos: list[int], k: int) -> list[int]:
    """Devuelve los k elementos más pequeños (con duplicados); si k >= len, todos ordenados; si vacío, lista vacía."""
    if k <= 0 or not datos:
        return []
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] < ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    resultado = []
    for i in range(n):
        if i >= k:
            break
        resultado.append(ordenados[i])
    return resultado


def k_mayor_con_pila(datos: list[int], k: int) -> list[int]:
    """Devuelve los k elementos más grandes ordenados de mayor a menor; si k >= len, todos; si vacío, []."""
    if k <= 0 or not datos:
        return []
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] > ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    resultado = []
    for i in range(n):
        if i >= k:
            break
        resultado.append(ordenados[i])
    return resultado


def k_menor_distintos(datos: list[int], k: int) -> list[int]:
    """Devuelve los k valores distintos más pequeños; si hay menos de k distintos, todos; si vacío, []."""
    distintos = []
    for v in datos:
        if v not in distintos:
            distintos.append(v)
    n = len(distintos)
    for i in range(n):
        for j in range(i + 1, n):
            if distintos[j] < distintos[i]:
                distintos[i], distintos[j] = (distintos[j], distintos[i])
    return distintos[:k]


def k_mayor_distintos(datos: list[int], k: int) -> list[int]:
    """Devuelve los k valores distintos más grandes; si hay menos de k, todos; si vacío, []."""
    distintos = []
    for v in datos:
        if v not in distintos:
            distintos.append(v)
    n = len(distintos)
    for i in range(n):
        for j in range(i + 1, n):
            if distintos[j] > distintos[i]:
                distintos[i], distintos[j] = (distintos[j], distintos[i])
    return distintos[:k]


def suma_k_menores(datos: list[int], k: int) -> int:
    """Devuelve la suma de los k elementos más pequeños; si k >= len, la suma total; si vacío o k<=0, 0."""
    if k <= 0:
        return 0
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] < ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    total = 0
    for i in range(n):
        if i >= k:
            break
        total += ordenados[i]
    return total


def producto_k_mayores(datos: list[int], k: int) -> int:
    """Devuelve el producto de los k elementos más grandes; si k<=0 o vacío, 1; maneja ceros y negativos."""
    if k <= 0 or not datos:
        return 1
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] > ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    prod = 1
    for i in range(n):
        if i >= k:
            break
        prod *= ordenados[i]
    return prod


def k_mas_peq_unico(datos: list[int], k: int) -> int:
    """Devuelve el k-ésimo número entero más pequeño (1-indexado); si k no existe, -1; si vacío, -1."""
    if k <= 0 or not datos:
        return -1
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] < ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    if k > len(ordenados):
        return -1
    return ordenados[k - 1]


def k_mas_grande_unico(datos: list[int], k: int) -> int:
    """Devuelve el k-ésimo número entero más grande (1-indexado); si k no existe, -1; si vacío, -1."""
    if k <= 0 or not datos:
        return -1
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] > ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    if k > len(ordenados):
        return -1
    return ordenados[k - 1]


def rango_k_menores(datos: list[int], k: int) -> tuple[int, int]:
    """Devuelve (mínimo, máximo) de los k más pequeños; si k<=0 o vacío, (0,0); si k>=len, (min,max) total."""
    if k <= 0 or not datos:
        return (0, 0)
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] < ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    seleccion = []
    for i in range(n):
        if i >= k:
            break
        seleccion.append(ordenados[i])
    return (seleccion[0], seleccion[-1])


def rango_k_mayores(datos: list[int], k: int) -> tuple[int, int]:
    """Devuelve (mínimo, máximo) de los k más grandes; si k<=0 o vacío, (0,0); si k>=len, (min,max) total."""
    if k <= 0 or not datos:
        return (0, 0)
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] > ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    seleccion = []
    for i in range(n):
        if i >= k:
            break
        seleccion.append(ordenados[i])
    return (seleccion[-1], seleccion[0])


def mediana_de_k_menores(datos: list[int], k: int) -> int:
    """Devuelve el elemento central de los k más pequeños (índice k//2); si k<=0 o vacío, 0."""
    if k <= 0 or not datos:
        return 0
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] < ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    seleccion = []
    for i in range(n):
        if i >= k:
            break
        seleccion.append(ordenados[i])
    return seleccion[len(seleccion) // 2]


def k_menores_no_ordenado(datos: list[int], k: int) -> list[int]:
    """Devuelve los k más pequeños en el orden del heap resultante (no ordenado); si k>=len, todos sin orden."""
    if k <= 0:
        return []
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] < ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    resultado = []
    for i in range(n):
        if i >= k:
            break
        resultado.append(ordenados[i])
    return resultado


def k_mayores_no_ordenado(datos: list[int], k: int) -> list[int]:
    """Devuelve los k más grandes en el orden del heap inverso (no ordenado); si k>=len, todos sin orden."""
    if k <= 0:
        return []
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] > ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    resultado = []
    for i in range(n):
        if i >= k:
            break
        resultado.append(ordenados[i])
    return resultado


def k_mas_peq_sin_dup(datos: list[int], k: int) -> list[int]:
    """Devuelve los k más pequeños sin duplicados, ordenados; si hay menos de k distintos, todos; si vacío, []."""
    distintos = []
    for v in datos:
        if v not in distintos:
            distintos.append(v)
    n = len(distintos)
    for i in range(n):
        for j in range(i + 1, n):
            if distintos[j] < distintos[i]:
                distintos[i], distintos[j] = (distintos[j], distintos[i])
    return distintos[:k]


def k_mas_grande_sin_dup(datos: list[int], k: int) -> list[int]:
    """Devuelve los k más grandes sin duplicados, ordenados descendente; si hay menos de k distintos, todos; si vacío, []."""
    distintos = []
    for v in datos:
        if v not in distintos:
            distintos.append(v)
    n = len(distintos)
    for i in range(n):
        for j in range(i + 1, n):
            if distintos[j] > distintos[i]:
                distintos[i], distintos[j] = (distintos[j], distintos[i])
    return distintos[:k]


def k_menores_con_umbral(datos: list[int], k: int) -> list[int]:
    """Devuelve los k más pequeños usando un montón de tamaño fijo k (n log k); si k<=0, []; si k>=len, todos ordenados."""
    if k <= 0:
        return []
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] < ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    if k >= len(datos):
        return ordenados
    resultado = []
    for i in range(n):
        if i >= k:
            break
        resultado.append(ordenados[i])
    return resultado


def k_mayores_con_umbral(datos: list[int], k: int) -> list[int]:
    """Devuelve los k más grandes usando un montón de tamaño fijo k (n log k); si k<=0, []; si k>=len, todos ordenados."""
    if k <= 0:
        return []
    ordenados = []
    for v in datos:
        ordenados.append(v)
    n = len(ordenados)
    for i in range(n):
        for j in range(i + 1, n):
            if ordenados[j] > ordenados[i]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    if k >= len(datos):
        return ordenados
    resultado = []
    for i in range(n):
        if i >= k:
            break
        resultado.append(ordenados[i])
    return resultado


def k_mas_peq_por_fila(filas: list[list[int]], k: int) -> list[int]:
    """Nota: acepta list[list[int]] aunque la anotación dice list[int]; devuelve los k más pequeños de todos los elementos aplanados; si vacío, []."""
    todo = []
    for f in filas:
        for x in f:
            todo.append(x)
    if k <= 0:
        return []
    n = len(todo)
    for i in range(n):
        for j in range(i + 1, n):
            if todo[j] < todo[i]:
                todo[i], todo[j] = (todo[j], todo[i])
    resultado = []
    for i in range(n):
        if i >= k:
            break
        resultado.append(todo[i])
    return resultado


def k_mayores_por_fila(filas: list[list[int]], k: int) -> list[int]:
    """Nota: acepta list[list[int]] aunque la anotación dice list[int]; devuelve los k más grandes de todos los elementos aplanados; si vacío, []."""
    todo = []
    for f in filas:
        for x in f:
            todo.append(x)
    if k <= 0:
        return []
    n = len(todo)
    for i in range(n):
        for j in range(i + 1, n):
            if todo[j] > todo[i]:
                todo[i], todo[j] = (todo[j], todo[i])
    resultado = []
    for i in range(n):
        if i >= k:
            break
        resultado.append(todo[i])
    return resultado


def k_mayores_cadena_digitos(cadena: str, k: int) -> list[int]:
    """Devuelve los k dígitos más grandes (0-9) presentes en la cadena; si hay menos de k distintos, todos; si cadena vacía, []."""
    presentes = []
    for ch in cadena:
        if ch.isdigit():
            presentes.append(ch)
    n = len(presentes)
    for i in range(n):
        for j in range(i + 1, n):
            if presentes[j] > presentes[i]:
                presentes[i], presentes[j] = (presentes[j], presentes[i])
    seleccion = presentes[:k]
    resultado = []
    for d in seleccion:
        resultado.append(int(d))
    return resultado


def rotaciones_distintas_de_punto(palabra: str) -> int:
    """Número de rotaciones distintas de `palabra`; cadena vacía devuelve 0 y usa conjuntos sobre la doble cadena."""
    n = len(palabra)
    if n == 0:
        return 0
    doble = ''
    doble = doble + palabra
    doble = doble + palabra
    vistas = []
    for i in range(0, n):
        actual = ''
        for j in range(i, i + n):
            actual = actual + doble[j]
        esta_en_vistas = False
        for v in vistas:
            if v == actual:
                esta_en_vistas = True
                break
        if not esta_en_vistas:
            vistas.append(actual)
    return len(vistas)


def es_rotacion_circular_de(base: str, propuesta: str) -> bool:
    """True si `propuesta` es rotación de `base`; igual longitud y búsqueda en doble, vacía contra vacía es True."""
    if len(base) != len(propuesta):
        return False
    if not base:
        return True
    for i in range(len(base)):
        rota = ''
        for j in range(len(base)):
            rota = rota + base[(i + j) % len(base)]
        if rota == propuesta:
            return True
    return False


def rotaciones_comunes_de_dos(base_a: str, base_b: str) -> int:
    """Cantidad de rotaciones de `base_a` que son también rotaciones de `base_b`; longitud distinta o vacías devuelve 0."""
    na, nb = (len(base_a), len(base_b))
    if na == 0 or nb == 0 or na != nb:
        return 0
    vistas = []
    for i in range(na):
        rota = ''
        for j in range(na):
            rota = rota + base_a[(i + j) % na]
        vistas.append(rota)
    comunes = 0
    for j in range(nb):
        rota_b = ''
        for k in range(nb):
            rota_b = rota_b + base_b[(j + k) % nb]
        for v in vistas:
            if v == rota_b:
                comunes += 1
                break
    return comunes


def desplazar_cadena_aleatoria_no(palabra: str, hacia: int) -> str:
    """Gira `palabra` a la derecha si `hacia` es positivo y a la izquierda si negativo; cero y vacío devuelven el original."""
    if not palabra:
        return palabra
    n = len(palabra)
    h = hacia % n
    if h == 0:
        return palabra
    if hacia > 0:
        cab = ''
        for i in range(n - h, n):
            cab = cab + palabra[i]
        cola = ''
        for i in range(n - h):
            cola = cola + palabra[i]
        return cab + cola
    izq = ''
    for i in range(n - h, n):
        izq = izq + palabra[i]
    der = ''
    for i in range(n - h):
        der = der + palabra[i]
    return izq + der


def desplazamiento_para_mayor_menor(items: list[int]) -> int:
    """Mínimo giro a la izquierda para que el máximo quede al inicio; si el máximo falta (vacío) devuelve 0 y en máximo repetido usa el primer."""
    n = len(items)
    if n == 0:
        return 0
    i_max = 0
    for i in range(1, n):
        es_mayor = True
        for j in range(i + 1, n):
            if items[j] > items[i]:
                es_mayor = False
                break
        if es_mayor and items[i] > items[i_max]:
            i_max = i
    return i_max


def circulo_de_medias(items: list[int], ventana: int) -> list[int]:
    """Medias de ventanas giradas de `items`; `ventana` ≤ 0 o mayor que el tamaño devuelve lista vacía y se recorta al entero de abajo."""
    n = len(items)
    w = min(max(ventana, 0), n)
    if w == 0:
        return []
    medias: list[int] = []
    for i in range(n):
        trozo = []
        for j in range(i, i + w):
            trozo.append(items[j % n])
        total = 0
        for v in trozo:
            total = total + v
        medias.append(total // w)
    return medias


def desplazamiento_texto_mediante_marco(texto: str, palabra_guarda: str) -> int:
    """Pasos a la izquierda donde `palabra_guarda` empieza a aparecer en `texto`; si nunca aparece devuelve -1, texto vacío y palabra vacía 0."""
    n = len(texto)
    if n == 0 or len(palabra_guarda) == 0:
        if len(palabra_guarda) > 0:
            return 0
        return -1
    doble = ''
    for _ in range(2):
        for i in range(n):
            doble += texto[i]
    m = len(palabra_guarda)
    for i in range(n):
        trozo = doble[i:i + m]
        if trozo == palabra_guarda:
            return i
    return -1


def rotaciones_de_orden_mayor_a_menor(items: list[int]) -> int:
    """Cantidad de rotaciones a la izquierda que dejan `items` invariante; vacío devuelve 0 y usa el periodo mínimo del círculo."""
    n = len(items)
    if n == 0:
        return 0
    for p in range(1, n + 1):
        if n % p == 0:
            giro = []
            i = p
            while i < n:
                giro.append(items[i])
                i = i + 1
            i = 0
            while i < p:
                giro.append(items[i])
                i = i + 1
            iguales = True
            for i in range(n):
                if giro[i] != items[i]:
                    iguales = False
            if iguales:
                return n // p
    return 1


def rotacion_de_mayor_a_menor(texto: str) -> str:
    """Versión rotada con menor valor léxico posible entre rotaciones de `texto`; cadena vacía o de un carácter devuelve igual."""
    n = len(texto)
    if n == 0:
        return texto
    minimo = texto
    for i in range(1, n):
        actual = ''
        for j in range(n):
            actual = actual + texto[(i + j) % n]
        if actual < minimo:
            minimo = actual
    return minimo


def desplazamiento_a_menor_lexico(texto: str) -> int:
    """Índice de inicio de la rotación léxicamente menor de `texto`; cadena vacía devuelve 0 y en empate usa el índice menor."""
    n = len(texto)
    if n == 0:
        return 0
    mejor = 0
    for i in range(1, n):
        actual = ''
        for j in range(n):
            actual = actual + texto[(i + j) % n]
        mejor_rotacion = ''
        for j in range(n):
            mejor_rotacion = mejor_rotacion + texto[(mejor + j) % n]
        if actual < mejor_rotacion:
            mejor = i
    return mejor


def rotacion_minima_orden_circulo(cadena: str) -> str:
    """Versión rotada de menor orden léxico entre todas las rotaciones; cadena vacía devuelve vacía."""
    n = len(cadena)
    if n < 2:
        return cadena
    doble = ''
    doble = doble + cadena
    doble = doble + cadena
    minimo = doble[0:n]
    for i in range(1, len(cadena)):
        actual = ''
        for j in range(i, i + len(cadena)):
            actual = actual + doble[j]
        if actual < minimo:
            minimo = actual
    return minimo


def indice_rotacion_menor_circular(palabra: str) -> int:
    """Índice de inicio de la rotación mínima de `palabra`; cadena vacía devuelve 0 y en empate usa el índice menor."""
    n = len(palabra)
    if n < 2:
        return 0
    doble = ''
    doble = doble + palabra
    doble = doble + palabra
    mejor = 0
    for i in range(1, len(palabra)):
        actual = ''
        for j in range(i, i + len(palabra)):
            actual = actual + doble[j]
        mejor_rot = ''
        for j in range(mejor, mejor + len(palabra)):
            mejor_rot = mejor_rot + doble[j]
        if actual < mejor_rot:
            mejor = i
    return mejor


def rotar_y_sumar_prefijo(items: list[int], giro: int, cantidad: int) -> int:
    """Suma de los primeros `cantidad` elementos de `items` tras girarla a la izquierda `giro`; vacío devuelve 0 y `cantidad` se recorta al largo."""
    n = len(items)
    if n == 0:
        return 0
    g = giro % n
    c = max(0, min(cantidad, n))
    if c == 0:
        return 0
    sec = []
    for v in items:
        sec.append(v)
    for _ in range(g):
        primero = sec[0]
        resto = []
        for i in range(1, len(sec)):
            resto.append(sec[i])
        resto.append(primero)
        sec = resto
    total = 0
    for i in range(c):
        total = total + sec[i]
    return total


def rotar_texto_a_mayor_caracter(texto: str) -> str:
    """Texto girado a la izquierda hasta su primer carácter máximo; cadena vacía o único carácter devuelve la original."""
    n = len(texto)
    if n < 2:
        return texto
    pico = 0
    for i in range(1, n):
        if texto[i] > texto[pico]:
            pico = i
    salida = ''
    for i in range(pico, n):
        salida = salida + texto[i]
    for i in range(0, pico):
        salida = salida + texto[i]
    return salida


def longitud_palabra_mas_larga(palabras: list[str]) -> int:
    """Devuelve la longitud de la palabra más larga; 0 si la lista está vacía."""
    if len(palabras) == 0:
        return 0
    mas_larga = 0
    for i in range(len(palabras)):
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        if tamano > mas_larga:
            mas_larga = tamano
    return mas_larga


def conteo_por_longitud(palabras: list[str]) -> dict[str, int]:
    """Devuelve la palabra -> su cantidad, conservando el orden de primera aparición (sin claves por longitud); lista vacía -> dict vacío."""
    desde = {}
    for i in range(len(palabras)):
        p = palabras[i]
        tamano = 0
        for j in range(len(p)):
            tamano = tamano + 1
        clave = 'len' + str(tamano) + ':' + p
        cantidad = 0
        for j in range(len(palabras)):
            p2 = palabras[j]
            tamano2 = 0
            for k in range(len(p2)):
                tamano2 = tamano2 + 1
            clave2 = 'len' + str(tamano2) + ':' + p2
            if clave2 == clave:
                cantidad = cantidad + 1
        desde[clave] = cantidad
    return desde


def palabras_mas_cortas(palabras: list[str], limite: int) -> list[str]:
    """Devuelve, en orden alfabético, las palabras estrictamente más cortas que limite; vacía si no hay ninguna."""
    resultado = []
    for i in range(len(palabras)):
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        if tamano < limite:
            encontrado = False
            for j in range(len(resultado)):
                if resultado[j] == palabras[i]:
                    encontrado = True
                    break
            if not encontrado:
                resultado.append(palabras[i])
    cambio = True
    while cambio:
        cambio = False
        for i in range(len(resultado) - 1):
            if resultado[i] > resultado[i + 1]:
                aux = resultado[i]
                resultado[i] = resultado[i + 1]
                resultado[i + 1] = aux
                cambio = True
    return resultado


def suma_longitudes(palabras: list[str]) -> int:
    """Devuelve la suma de los longitudes de todas las palabras; 0 si la lista está vacía."""
    total = 0
    for i in range(len(palabras)):
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        total = total + tamano
    return total


def longitud_mediana(palabras: list[str]) -> int:
    """Devuelve la longitud media redondeada hacia abajo; 0 si la lista está vacía."""
    if len(palabras) == 0:
        return 0
    total = 0
    for i in range(len(palabras)):
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        total = total + tamano
    return total // len(palabras)


def palabras_palindromicas(palabras: list[str]) -> list[str]:
    """Devuelve en orden alfabético las palabras que son palíndromos (se comparan en minúsculas); vacía si no hay."""
    resultado = []
    for i in range(len(palabras)):
        p = palabras[i].lower()
        al_reves = ''
        for j in range(len(p) - 1, -1, -1):
            al_reves = al_reves + p[j]
        if p == al_reves:
            encontrado = False
            for j in range(len(resultado)):
                if resultado[j] == palabras[i]:
                    encontrado = True
                    break
            if not encontrado:
                resultado.append(palabras[i])
    cambio = True
    while cambio:
        cambio = False
        for i in range(len(resultado) - 1):
            if resultado[i] > resultado[i + 1]:
                aux = resultado[i]
                resultado[i] = resultado[i + 1]
                resultado[i + 1] = aux
                cambio = True
    return resultado


def contiene_palabra(palabras: list[str], objetivo: str) -> bool:
    """Devuelve True si alguna palabra es exactamente igual a objetivo (sin distinción de mayúsculas)."""
    objetivo_m = ''
    for i in range(len(objetivo)):
        c = objetivo[i]
        if c >= 'A' and c <= 'Z':
            objetivo_m = objetivo_m + chr(ord(c) + 32)
        else:
            objetivo_m = objetivo_m + c
    for i in range(len(palabras)):
        p_m = ''
        for j in range(len(palabras[i])):
            c = palabras[i][j]
            if c >= 'A' and c <= 'Z':
                p_m = p_m + chr(ord(c) + 32)
            else:
                p_m = p_m + c
        if p_m == objetivo_m:
            return True
    return False


def conteo_caracteres_distintos(palabra: str) -> int:
    """Devuelve cuántos caracteres distintos hay en la palabra; 0 si está vacía."""
    distintos = []
    for i in range(len(palabra)):
        c = palabra[i]
        esta = False
        for j in range(len(distintos)):
            if distintos[j] == c:
                esta = True
                break
        if not esta:
            distintos.append(c)
    return len(distintos)


def palabra_con_mas_caracteres_distintos(palabras: list[str]) -> str:
    """Devuelve la palabra con más caracteres distintos (empate: la que aparece antes); '' si la lista está vacía."""
    if len(palabras) == 0:
        return ''
    mejor = palabras[0]
    distintos_mejor = []
    for i in range(len(mejor)):
        c = mejor[i]
        esta = False
        for j in range(len(distintos_mejor)):
            if distintos_mejor[j] == c:
                esta = True
                break
        if not esta:
            distintos_mejor.append(c)
    mejor_n = len(distintos_mejor)
    for i in range(1, len(palabras)):
        p = palabras[i]
        distintos = []
        for j in range(len(p)):
            c = p[j]
            esta = False
            for k in range(len(distintos)):
                if distintos[k] == c:
                    esta = True
                    break
            if not esta:
                distintos.append(c)
        if len(distintos) > mejor_n:
            mejor = p
            mejor_n = len(distintos)
    return mejor


def longitud_media_exacta(palabras: list[str]) -> float:
    """Devuelve el promedio exacto de longitudes; 0.0 si la lista está vacía."""
    if len(palabras) == 0:
        return 0.0
    total = 0
    for i in range(len(palabras)):
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        total = total + tamano
    return total / len(palabras)


def palabras_de_longitud_impar(palabras: list[str]) -> int:
    """Devuelve cuántas palabras tienen longitud impar; 0 si la lista está vacía."""
    cantidad = 0
    for i in range(len(palabras)):
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        if tamano % 2 != 0:
            cantidad = cantidad + 1
    return cantidad


def rango_longitudes(palabras: list[str]) -> int:
    """Devuelve longitud_máx - longitud_mín; 0 si la lista está vacía."""
    if len(palabras) == 0:
        return 0
    minimo = 0
    maximo = 0
    for i in range(len(palabras)):
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        if i == 0:
            minimo = tamano
            maximo = tamano
        else:
            if tamano < minimo:
                minimo = tamano
            if tamano > maximo:
                maximo = tamano
    return maximo - minimo


def longitud_de_toda_la_frase(palabras: list[str]) -> int:
    """Devuelve la longitud total si se une con espacios; 0 si la lista está vacía."""
    if len(palabras) == 0:
        return 0
    total = 0
    for i in range(len(palabras)):
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        total = total + tamano
    espacios = 0
    for i in range(len(palabras) - 1):
        espacios = espacios + 1
    return total + espacios


def cantidad_palabras_sin_repeticion(palabras: list[str]) -> int:
    """Devuelve cuántas palabras aparecen exactamente una vez; 0 si la lista está vacía."""
    total = 0
    for i in range(len(palabras)):
        apariciones = 0
        for j in range(len(palabras)):
            if palabras[j] == palabras[i]:
                apariciones = apariciones + 1
        if apariciones == 1:
            total = total + 1
    return total


def palabra_mas_cercana_en_longitud(palabras: list[str], objetivo: int) -> str:
    """Devuelve la palabra cuya longitud más se acerca a objetivo (empate: la más corta); '' si la lista está vacía."""
    if len(palabras) == 0:
        return ''
    mejor = palabras[0]
    for i in range(1, len(palabras)):
        tamano_mejor = 0
        for j in range(len(mejor)):
            tamano_mejor = tamano_mejor + 1
        tamano_p = 0
        for j in range(len(palabras[i])):
            tamano_p = tamano_p + 1
        dif_mejor = tamano_mejor - objetivo
        if dif_mejor < 0:
            dif_mejor = -dif_mejor
        dif_p = tamano_p - objetivo
        if dif_p < 0:
            dif_p = -dif_p
        if dif_p < dif_mejor or (dif_p == dif_mejor and tamano_p < tamano_mejor):
            mejor = palabras[i]
    return mejor


def suma_longitudes_hasta_index(palabras: list[str], hasta: int) -> int:
    """Devuelve la suma de longitudes de las palabras hasta (sin incluir) hasta; 0 si hasta <= 0 o excede."""
    if hasta <= 0:
        return 0
    total = 0
    for i in range(len(palabras)):
        if i >= hasta:
            break
        tamano = 0
        for j in range(len(palabras[i])):
            tamano = tamano + 1
        total = total + tamano
    return total


def cuenta_de_duplicados(valores: list[int]) -> int:
    """Número de elementos que repiten un valor ya visto (0 si todos únicos o lista vacía)."""
    total = 0
    for i in range(len(valores)):
        if valores[i] in valores[:i]:
            total = total + 1
    return total


def longitud_de_sublista_creciente(valores: list[int]) -> int:
    """Longitud de la subsecuencia estrictamente creciente más larga (lista vacía, 0)."""
    if len(valores) == 0:
        return 0
    largos = []
    for i in range(len(valores)):
        largos.append(1)
    for i in range(len(valores)):
        for j in range(i):
            if valores[j] < valores[i]:
                if largos[j] + 1 > largos[i]:
                    largos[i] = largos[j] + 1
    mejor = 0
    for i in range(len(largos)):
        if largos[i] > mejor:
            mejor = largos[i]
    return mejor


def primeras_palabras_duplicadas(palabras: list[str]) -> list[str]:
    """Palabras repetidas en orden de primera repetición; lista vacía si no hay ninguna repetición."""
    repetidas = []
    for i in range(len(palabras)):
        if palabras[i] in palabras[:i]:
            repetidas.append(palabras[i])
    return repetidas


def es_palindromo_ignora_caso(texto: str) -> bool:
    """Devuelve si texto es palíndromo ignorando mayúsculas; vacía: True."""
    minusculas = ''
    for i in range(len(texto)):
        minusculas += texto[i].lower()
    reverso = ''
    for i in range(len(minusculas) - 1, -1, -1):
        reverso += minusculas[i]
    return minusculas == reverso


def longitud_palindromo_mas_largo(palabras: list[str]) -> int:
    """Devuelve la longitud de la palabra palíndroma más larga; si no hay: 0."""
    mejor = 0
    encontrado = False
    for i in range(len(palabras)):
        p = palabras[i]
        reverso = ''
        for j in range(len(p) - 1, -1, -1):
            reverso += p[j]
        if p == reverso:
            if not encontrado or len(p) > mejor:
                mejor = len(p)
                encontrado = True
    if not encontrado:
        return 0
    return mejor


def ultimo_palindromo_en_lista(palabras: list[str]) -> str:
    """Devuelve la última palabra palíndroma; si no hay ninguna: cadena vacía."""
    ultimo = ''
    for i in range(len(palabras)):
        p = palabras[i]
        reverso = ''
        for j in range(len(p) - 1, -1, -1):
            reverso += p[j]
        if p == reverso:
            ultimo = p
    return ultimo


def hay_palindromos_simetricos(texto: str) -> bool:
    """Devuelve si texto contiene al menos una subcadena palíndroma de longitud >= 2; vacía: False."""
    n = len(texto)
    if n == 0:
        return False
    for i in range(n):
        for j in range(i + 2, n + 1):
            sub = ''
            for k in range(i, j):
                sub += texto[k]
            reverso = ''
            for k in range(len(sub) - 1, -1, -1):
                reverso += sub[k]
            if sub == reverso:
                return True
    return False


def maximo_palindromo_central(texto: str) -> int:
    """Devuelve la longitud del palíndromo más largo centrado en el medio de texto; vacía: 0."""
    n = len(texto)
    if n == 0:
        return 0
    centro = (n - 1) // 2
    mejor = 0
    for radio in range(0, n + 1):
        izq = centro - radio + 1
        der = centro + radio
        if izq < 0 or der >= n:
            break
        sub = ''
        for k in range(izq, der + 1):
            sub += texto[k]
        reverso = ''
        for k in range(len(sub) - 1, -1, -1):
            reverso += sub[k]
        if sub == reverso:
            mejor = len(sub)
        else:
            break
    return mejor


def suma_digitos_de_palindromo(num: int) -> int:
    """Devuelve la suma de los dígitos de num si es palíndromo; si no lo es: 0."""
    if num < 0:
        return 0
    s = str(num)
    reverso = ''
    for i in range(len(s) - 1, -1, -1):
        reverso += s[i]
    if s != reverso:
        return 0
    total = 0
    for i in range(len(s)):
        total += int(s[i])
    return total


def palindromos_unicos(palabras: list[str]) -> list[str]:
    """Devuelve las palabras palíndromas únicas en el orden de primera aparición; vacía: []."""
    resultado: list[str] = []
    for i in range(len(palabras)):
        p = palabras[i]
        reverso = ''
        j = len(p) - 1
        while j >= 0:
            reverso = reverso + p[j]
            j = j - 1
        if p == reverso and p not in resultado:
            resultado.append(p)
    return resultado


def cantidad_palindromos_por_len(palabras: list[str]) -> dict[str, int]:
    """Devuelve dict con longitud como clave y cuenta de palíndromos de esa longitud; vacía: {}."""
    resultado: dict[str, int] = {}
    for i in range(len(palabras)):
        p = palabras[i]
        reverso = ''
        j = len(p) - 1
        while j >= 0:
            reverso = reverso + p[j]
            j = j - 1
        if p == reverso:
            clave = str(len(p))
            if clave in resultado:
                resultado[clave] = resultado[clave] + 1
            else:
                resultado[clave] = 1
    return resultado


def mayor_palindromo_por_valor(palabras: list[str]) -> str:
    """Devuelve el palíndromo más largo (empates: primero aparecido); si no hay: ""."""
    palindromos: list[str] = []
    for i in range(len(palabras)):
        p = palabras[i]
        reverso = ''
        j = len(p) - 1
        while j >= 0:
            reverso = reverso + p[j]
            j = j - 1
        if p == reverso:
            palindromos.append(p)
    if len(palindromos) == 0:
        return ''
    maximo = 0
    for i in range(len(palindromos)):
        if len(palindromos[i]) > maximo:
            maximo = len(palindromos[i])
    for i in range(len(palindromos)):
        if len(palindromos[i]) == maximo:
            return palindromos[i]
    return ''


def posiciones_no_simetricas(texto: str) -> list[int]:
    """Devuelve los índices donde texto difiere de su espejo; ya simétrica: []."""
    resultado: list[int] = []
    i = 0
    while i < len(texto) // 2:
        if texto[i] != texto[len(texto) - 1 - i]:
            resultado.append(i)
        i = i + 1
    return resultado


def minimo_cambio_a_palindromo(texto: str) -> int:
    """Devuelve cuántos caracteres hay que cambiar como mínimo para que texto sea palíndromo."""
    cambios = 0
    i = 0
    while i < len(texto) // 2:
        if texto[i] != texto[len(texto) - 1 - i]:
            cambios = cambios + 1
        i = i + 1
    return cambios


def frecuencia_palindromica_letra(texto: str) -> int:
    """Devuelve el recuento máximo de apariciones de un carácter en texto; vacío: 0."""
    if not texto:
        return 0
    mejor = 0
    for i in range(len(texto)):
        c = texto[i]
        cuenta = 0
        for j in range(len(texto)):
            if texto[j] == c:
                cuenta += 1
        if cuenta > mejor:
            mejor = cuenta
    return mejor


def es_palindromo_anagrama(texto: str, permutacion: str) -> bool:
    """Devuelve si texto es palíndromo y permutación también lo es; vacío: True."""
    rev_texto = ''
    for i in range(len(texto) - 1, -1, -1):
        rev_texto = rev_texto + texto[i]
    rev_perm = ''
    for i in range(len(permutacion) - 1, -1, -1):
        rev_perm = rev_perm + permutacion[i]
    return texto == rev_texto and permutacion == rev_perm


def primera_simetria_rupta(texto: str) -> int:
    """Devuelve el primer índice donde la simetría se rompe; total: -1."""
    n = len(texto)
    i = 0
    while i < n // 2:
        izquierda = 0
        derecha = 0
        for j in range(n):
            if j == i:
                izquierda = 1
            if j == n - 1 - i:
                derecha = 1
            izquierda = izquierda * (j == i) + 0
        if texto[i] != texto[n - 1 - i]:
            return i
        i = i + 1
    return -1


def indice_palindroma_aleatoria(palabras: list[str], semilla: int) -> int:
    """Devuelve el índice de un palíndromo determinístico por semilla; sin palíndromos: -1."""
    n = len(palabras)
    candidatos = []
    for i in range(n):
        p = palabras[i]
        rev = ''
        for j in range(len(p) - 1, -1, -1):
            rev = rev + p[j]
        if p == rev:
            ya = True
            for c in candidatos:
                if c == i:
                    ya = False
                    break
            if ya:
                candidatos.append(i)
    if not candidatos:
        return -1
    cantidad = 0
    for c in candidatos:
        cantidad = cantidad + 1
    indice = semilla % cantidad
    pos = 0
    for c in candidatos:
        if pos == indice:
            return c
        pos = pos + 1
    return -1


def contiguos_palindromos(texto: str) -> int:
    """Devuelve cuántas subcadenas contiguas palíndromas de longitud >= 2 hay; vacía: 0."""
    n = len(texto)
    conteo = 0
    for i in range(n):
        for j in range(i + 2, n + 1):
            sub = ''
            for k in range(i, j):
                sub += texto[k]
            invertida = ''
            for k in range(len(sub) - 1, -1, -1):
                invertida += sub[k]
            if sub == invertida:
                conteo += 1
    return conteo


def espejo_conjunta(texto_a: str, texto_b: str) -> bool:
    """Devuelve si texto_a + texto_b es palíndromo; ambos vacíos: True."""
    combo = ''
    for c in texto_a:
        combo += c
    for c in texto_b:
        combo += c
    invertida = ''
    for i in range(len(combo) - 1, -1, -1):
        invertida += combo[i]
    for i in range(len(combo)):
        if combo[i] != invertida[i]:
            return False
    return True


def longitud_orden_palindroma(palabras: list[str]) -> int:
    """Devuelve la longitud de la cadena palíndroma más larga usando cada palabra a lo sumo una vez; vacía: 0."""
    if not palabras:
        return 0
    mejor = 0
    for p in palabras:
        es_pal = True
        for i in range(len(p) // 2):
            if p[i] != p[len(p) - 1 - i]:
                es_pal = False
        if es_pal:
            if len(p) > mejor:
                mejor = len(p)
    return mejor


def par_simetrico_maximo(pares: list[str]) -> int:
    """Devuelve la longitud máxima de a+b palíndromo entre pares; sin pares: 0."""
    if not pares:
        return 0
    mejor = 0
    for a in pares:
        for b in pares:
            combo = ''
            for c in a:
                combo += c
            for c in b:
                combo += c
            es_pal = True
            for i in range(len(combo) // 2):
                if combo[i] != combo[len(combo) - 1 - i]:
                    es_pal = False
            if es_pal:
                if len(combo) > mejor:
                    mejor = len(combo)
    return mejor


def es_simetrica_multilingue(texto: str) -> bool:
    """Devuelve si texto es palíndromo tras normalizar espacios; vacía: True."""
    limpio = ''
    for c in texto:
        if not c.isspace():
            limpio += c
    for i in range(len(limpio) // 2):
        if limpio[i] != limpio[len(limpio) - 1 - i]:
            return False
    return True


def recuento_simetrias(palabras: list[str]) -> int:
    """Devuelve cuántas palabras de la lista son palíndromas; vacía: 0."""
    total = 0
    for p in palabras:
        es_pal = True
        for i in range(len(p) // 2):
            if p[i] != p[len(p) - 1 - i]:
                es_pal = False
        if es_pal:
            total += 1
    return total


def mas_frecuente_texto(palabras: list[str]) -> str:
    """Devuelve el texto más frecuente; si hay empate, el lexicográficamente menor; vacío devuelve ''."""
    if not palabras:
        return ''
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    maximo = 0
    for palabra in distintos:
        cuenta = palabras.count(palabra)
        if cuenta > maximo:
            maximo = cuenta
    elegido = ''
    hay_elegido = False
    for palabra in distintos:
        if palabras.count(palabra) == maximo:
            if not hay_elegido:
                elegido = palabra
                hay_elegido = True
            elif palabra < elegido:
                elegido = palabra
    return elegido


def frecuencia_unico(lista: list[int]) -> int:
    """Devuelve cuántos valores aparecen exactamente una vez; lista vacía devuelve 0."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    total = 0
    for valor in distintos:
        if lista.count(valor) == 1:
            total = total + 1
    return total


def frecuencia_unicos_textos(palabras: list[str]) -> int:
    """Devuelve cuántos textos aparecen exactamente una vez; lista vacía devuelve 0."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    total = 0
    for palabra in distintos:
        if palabras.count(palabra) == 1:
            total = total + 1
    return total


def es_uniforme_textos(palabras: list[str]) -> bool:
    """Devuelve si todos los textos tienen la misma frecuencia; lista vacía devuelve True."""
    if not palabras:
        return True
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    primera = palabras.count(distintos[0])
    for palabra in distintos:
        if palabras.count(palabra) != primera:
            return False
    return True


def empate_moda(lista: list[int]) -> bool:
    """Devuelve si el valor máximo de frecuencia se comparte por al menos dos valores; vacía o un único distinto devuelve False."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    if not distintos:
        return False
    maximo = 0
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > maximo:
            maximo = cuenta
    cuantos = 0
    for valor in distintos:
        if lista.count(valor) == maximo:
            cuantos = cuantos + 1
    return cuantos >= 2


def empate_moda_textos(palabras: list[str]) -> bool:
    """Devuelve si el valor máximo de frecuencia se comparte por al menos dos textos; vacía o un único distinto devuelve False."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    if not distintos:
        return False
    maximo = 0
    for palabra in distintos:
        cuenta = palabras.count(palabra)
        if cuenta > maximo:
            maximo = cuenta
    cuantos = 0
    for palabra in distintos:
        if palabras.count(palabra) == maximo:
            cuantos = cuantos + 1
    return cuantos >= 2


def modas_lista(lista: list[int]) -> list[int]:
    """Devuelve todos los valores con frecuencia máxima ordenados de menor a mayor; lista vacía devuelve lista vacía."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    if not distintos:
        return []
    maximo = 0
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > maximo:
            maximo = cuenta
    resultado = []
    for valor in distintos:
        if lista.count(valor) == maximo:
            resultado.append(valor)
    i = 0
    while i < len(resultado):
        j = 0
        while j < len(resultado) - 1 - i:
            if resultado[j + 1] < resultado[j]:
                temporal = resultado[j]
                resultado[j] = resultado[j + 1]
                resultado[j + 1] = temporal
            j = j + 1
        i = i + 1
    return resultado


def modas_textos(palabras: list[str]) -> list[str]:
    """Devuelve todos los textos con frecuencia máxima ordenados lexicográficamente; lista vacía devuelve lista vacía."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    if not distintos:
        return []
    maximo = 0
    for palabra in distintos:
        cuenta = palabras.count(palabra)
        if cuenta > maximo:
            maximo = cuenta
    resultado = []
    for palabra in distintos:
        if palabras.count(palabra) == maximo:
            resultado.append(palabra)
    i = 0
    while i < len(resultado):
        j = 0
        while j < len(resultado) - 1 - i:
            if resultado[j + 1] < resultado[j]:
                temporal = resultado[j]
                resultado[j] = resultado[j + 1]
                resultado[j + 1] = temporal
            j = j + 1
        i = i + 1
    return resultado


def par_de_unicos(lista: list[int]) -> int:
    """Devuelve cuántas parejas ordenadas de valores distintos hay que no se repiten; vacía devuelve 0."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    unicos = 0
    for valor in distintos:
        if lista.count(valor) == 1:
            unicos = unicos + 1
    return unicos * (unicos - 1) // 2


def pares_unicos_textos(palabras: list[str]) -> int:
    """Devuelve cuántas parejas de textos distintos hay que no se repiten; vacía devuelve 0."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    unicos = 0
    for palabra in distintos:
        if palabras.count(palabra) == 1:
            unicos = unicos + 1
    return unicos * (unicos - 1) // 2


def valor_solo(lista: list[int]) -> int:
    """Devuelve el único valor que aparece una vez; si no hay exactamente uno, devuelve 0."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    solos = []
    for valor in distintos:
        if lista.count(valor) == 1:
            solos.append(valor)
    if len(solos) == 1:
        return solos[0]
    return 0


def valor_solo_texto(palabras: list[str]) -> str:
    """Devuelve el único texto que aparece una vez; si no hay exactamente uno, devuelve ''."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    solos = []
    for palabra in distintos:
        if palabras.count(palabra) == 1:
            solos.append(palabra)
    if len(solos) == 1:
        return solos[0]
    return ''


def doble_de_moda(lista: list[int]) -> int:
    """Devuelve el doble de la frecuencia del valor más frecuente; lista vacía devuelve 0."""
    if not lista:
        return 0
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    maximo = 0
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > maximo:
            maximo = cuenta
    return 2 * maximo


def mitad_de_moda(lista: list[int]) -> int:
    """Devuelve la mitad entera de la frecuencia del valor más frecuente; lista vacía devuelve 0."""
    if not lista:
        return 0
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    maximo = 0
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > maximo:
            maximo = cuenta
    return maximo // 2


def diferencia_de_modas(lista: list[int]) -> int:
    """Devuelve la diferencia entre las frecuencias de la moda y la antimoda (la más baja); vacía devuelve 0."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    if not distintos:
        return 0
    maximo = lista.count(distintos[0])
    minimo = lista.count(distintos[0])
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > maximo:
            maximo = cuenta
        if cuenta < minimo:
            minimo = cuenta
    return maximo - minimo


def proporcion_moda(lista: list[int]) -> int:
    """Devuelve el porcentaje entero de apariciones de la moda sobre el total; lista vacía devuelve 0."""
    if not lista:
        return 0
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    maximo = 0
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > maximo:
            maximo = cuenta
    return maximo * 100 // len(lista)


def proporcion_dominante(lista: list[int]) -> int:
    """Devuelve el porcentaje entero de apariciones del valor más frecuente; vacía devuelve 0."""
    if not lista:
        return 0
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    maximo = 0
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > maximo:
            maximo = cuenta
    return maximo * 100 // len(lista)


def rango_de_frecuencias(lista: list[int]) -> int:
    """Devuelve la diferencia entre la frecuencia mayor y menor entre valores distintos; vacía devuelve 0."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    if not distintos:
        return 0
    maximo = lista.count(distintos[0])
    minimo = lista.count(distintos[0])
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > maximo:
            maximo = cuenta
        if cuenta < minimo:
            minimo = cuenta
    return maximo - minimo


def valor_menos_frecuente(lista: list[int]) -> int:
    """Devuelve el valor con menor frecuencia; si hay empate, el menor; lista vacía devuelve 0."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    if not distintos:
        return 0
    minimo = lista.count(distintos[0])
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta < minimo:
            minimo = cuenta
    elegido = 0
    hay_elegido = False
    for valor in distintos:
        if lista.count(valor) == minimo:
            if not hay_elegido:
                elegido = valor
                hay_elegido = True
            elif valor < elegido:
                elegido = valor
    return elegido


def valor_menos_frecuente_texto(palabras: list[str]) -> str:
    """Devuelve el texto con menor frecuencia; si hay empate, el lexicográficamente menor; vacía devuelve ''."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    if not distintos:
        return ''
    minimo = palabras.count(distintos[0])
    for palabra in distintos:
        cuenta = palabras.count(palabra)
        if cuenta < minimo:
            minimo = cuenta
    elegido = ''
    hay_elegido = False
    for palabra in distintos:
        if palabras.count(palabra) == minimo:
            if not hay_elegido:
                elegido = palabra
                hay_elegido = True
            elif palabra < elegido:
                elegido = palabra
    return elegido


def conteo_distintos(lista: list[int]) -> int:
    """Devuelve cuántos valores distintos hay; lista vacía devuelve 0."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    return len(distintos)


def es_todos_distintos(lista: list[int]) -> bool:
    """Devuelve si no hay ningún valor repetido; lista vacía devuelve True."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    return len(distintos) == len(lista)


def es_todos_distintos_textos(palabras: list[str]) -> bool:
    """Devuelve si no hay ningún texto repetido; lista vacía devuelve True."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    return len(distintos) == len(palabras)


def total_repetidos(lista: list[int]) -> int:
    """Devuelve cuántas apariciones corresponden a valores que se repiten (frecuencia mayor que 1); vacía devuelve 0."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    total = 0
    for valor in distintos:
        cuenta = lista.count(valor)
        if cuenta > 1:
            total = total + cuenta
    return total


def total_repetidos_textos(palabras: list[str]) -> int:
    """Devuelve cuántas apariciones corresponden a textos que se repiten (frecuencia mayor que 1); vacía devuelve 0."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    total = 0
    for palabra in distintos:
        cuenta = palabras.count(palabra)
        if cuenta > 1:
            total = total + cuenta
    return total


def top_modas(lista: list[int], n: int) -> list[int]:
    """Devuelve hasta n valores más frecuentes; empate resuelto por el menor; si n es menor o igual que 0 devuelve lista vacía."""
    if n <= 0:
        return []
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    if not distintos:
        return []
    i = 0
    while i < len(distintos):
        j = 0
        while j < len(distintos) - 1 - i:
            a = distintos[j]
            b = distintos[j + 1]
            cuenta_a = lista.count(a)
            cuenta_b = lista.count(b)
            if cuenta_b > cuenta_a or (cuenta_b == cuenta_a and b < a):
                distintos[j] = b
                distintos[j + 1] = a
            j = j + 1
        i = i + 1
    resultado = []
    k = 0
    while k < n and k < len(distintos):
        resultado.append(distintos[k])
        k = k + 1
    return resultado


def top_modas_textos(palabras: list[str], n: int) -> list[str]:
    """Devuelve hasta n textos más frecuentes; empate resuelto por el lexicográficamente menor; n menor o igual que 0 devuelve lista vacía."""
    if n <= 0:
        return []
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    if not distintos:
        return []
    i = 0
    while i < len(distintos):
        j = 0
        while j < len(distintos) - 1 - i:
            a = distintos[j]
            b = distintos[j + 1]
            cuenta_a = palabras.count(a)
            cuenta_b = palabras.count(b)
            if cuenta_b > cuenta_a or (cuenta_b == cuenta_a and b < a):
                distintos[j] = b
                distintos[j + 1] = a
            j = j + 1
        i = i + 1
    resultado = []
    k = 0
    while k < n and k < len(distintos):
        resultado.append(distintos[k])
        k = k + 1
    return resultado


def hay_empate_exacto(lista: list[int], umbral: int) -> bool:
    """Devuelve si algún valor alcanza exactamente el umbral de apariciones; lista vacía devuelve False."""
    distintos = []
    for valor in lista:
        if valor not in distintos:
            distintos.append(valor)
    for valor in distintos:
        if lista.count(valor) == umbral:
            return True
    return False


def hay_empate_exacto_textos(palabras: list[str], umbral: int) -> bool:
    """Devuelve si algún texto alcanza exactamente el umbral de apariciones; lista vacía devuelve False."""
    distintos = []
    for palabra in palabras:
        if palabra not in distintos:
            distintos.append(palabra)
    for palabra in distintos:
        if palabras.count(palabra) == umbral:
            return True
    return False


def unir_conservando_orden(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve la unión sin repetidos en orden de aparición; vacía si ambas listas están vacías."""
    union = []
    for elemento in lista_a:
        if elemento not in union:
            union.append(elemento)
    for elemento in lista_b:
        if elemento not in union:
            union.append(elemento)
    return union


def unir_ordenada_sin_repetir(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve la unión única en orden ascendente; vacía si no hay elementos."""
    resultado = []
    for elemento in lista_a + lista_b:
        if elemento not in resultado:
            resultado.append(elemento)
    resultado.sort()
    return resultado


def interseccion_preservando_orden(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve los comunes únicos en el orden de la primera lista; vacía si no hay comunes."""
    resultado = []
    for elemento in lista_a:
        if elemento in lista_b and elemento not in resultado:
            resultado.append(elemento)
    return resultado


def diferencia_izquierda(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve los únicos de la primera lista ausentes en la segunda, en su orden; vacía si no queda ninguno."""
    resultado = []
    for elemento in lista_a:
        if elemento not in lista_b and elemento not in resultado:
            resultado.append(elemento)
    return resultado


def diferencia_simetrica_ordenada(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve en orden ascendente los valores presentes en una sola de las listas; vacía si son iguales."""
    resultado = []
    for elemento in lista_a:
        if elemento not in lista_b and elemento not in resultado:
            resultado.append(elemento)
    for elemento in lista_b:
        if elemento not in lista_a and elemento not in resultado:
            resultado.append(elemento)
    resultado.sort()
    return resultado


def contar_comunes(lista_a: list[int], lista_b: list[int]) -> int:
    """Cuenta las apariciones de la primera lista cuyo valor está en la segunda; 0 si alguna está vacía."""
    total = 0
    for i in range(len(lista_a)):
        if lista_a[i] in lista_b:
            total += 1
    return total


def contar_distintos_en_union(lista_a: list[int], lista_b: list[int]) -> int:
    """Devuelve el número de valores distintos en ambas listas juntas; 0 si ambas están vacías."""
    juntos = []
    for i in range(len(lista_a)):
        juntos.append(lista_a[i])
    for i in range(len(lista_b)):
        juntos.append(lista_b[i])
    distintos = []
    for i in range(len(juntos)):
        if juntos[i] not in distintos:
            distintos.append(juntos[i])
    return len(distintos)


def mediana_de_union_ordenada(lista_a: list[int], lista_b: list[int]) -> int:
    """Devuelve la mediana inferior de todos los valores ordenados; 0 si ambas listas están vacías."""
    total = []
    for i in range(len(lista_a)):
        total.append(lista_a[i])
    for i in range(len(lista_b)):
        total.append(lista_b[i])
    if len(total) == 0:
        return 0
    for i in range(len(total)):
        for j in range(len(total) - 1):
            if total[j] > total[j + 1]:
                total[j], total[j + 1] = (total[j + 1], total[j])
    return total[(len(total) - 1) // 2]


def elementos_comunes_una_vez(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve los valores que aparecen exactamente una vez en cada lista, ordenados; vacía si no hay."""
    valores = []
    for i in range(len(lista_a)):
        if lista_a[i] not in valores:
            valores.append(lista_a[i])
    resultado = []
    for i in range(len(valores)):
        if lista_a.count(valores[i]) == 1 and lista_b.count(valores[i]) == 1:
            resultado.append(valores[i])
    for i in range(len(resultado)):
        for j in range(len(resultado) - 1):
            if resultado[j] > resultado[j + 1]:
                resultado[j], resultado[j + 1] = (resultado[j + 1], resultado[j])
    return resultado


def duplicados_presentes_en_ambas(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve los valores repetidos en las dos listas, en orden ascendente; vacía si no hay."""
    valores = []
    for i in range(len(lista_a)):
        if lista_a[i] not in valores:
            valores.append(lista_a[i])
    resultado = []
    for i in range(len(valores)):
        if lista_a.count(valores[i]) > 1 and lista_b.count(valores[i]) > 1:
            resultado.append(valores[i])
    for i in range(len(resultado)):
        for j in range(len(resultado) - 1):
            if resultado[j] > resultado[j + 1]:
                resultado[j], resultado[j + 1] = (resultado[j + 1], resultado[j])
    return resultado


def elementos_unicos_de_union(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve los valores que aparecen una sola vez entre ambas listas, ordenados; vacía si no hay."""
    todas = lista_a + lista_b
    resultado = []
    for valor in todas:
        if todas.count(valor) == 1 and valor not in resultado:
            resultado.append(valor)
    return sorted(resultado)


def caracteres_comunes_unicos(texto_a: str, texto_b: str) -> str:
    """Devuelve los caracteres compartidos sin repetir en orden ascendente; cadena vacía si no hay."""
    resultado = ''
    for i in range(len(texto_a)):
        caracter = texto_a[i]
        if caracter in texto_b and caracter not in resultado:
            resultado += caracter
    ordenados = sorted(resultado)
    final = ''
    for caracter in ordenados:
        final += caracter
    return final


def caracteres_union_unicos(texto_a: str, texto_b: str) -> str:
    """Devuelve los caracteres de ambos textos sin repetir en orden ascendente; vacía si ambos están vacíos."""
    todos = texto_a + texto_b
    resultado = ''
    for i in range(len(todos)):
        caracter = todos[i]
        if caracter not in resultado:
            resultado += caracter
    ordenados = sorted(resultado)
    final = ''
    for caracter in ordenados:
        final += caracter
    return final


def caracteres_solo_en_primero(texto_a: str, texto_b: str) -> str:
    """Devuelve los caracteres del primer texto ausentes en el segundo, sin repetir y ordenados; vacía si no hay."""
    resultado = ''
    for indice in range(len(texto_a)):
        caracter = texto_a[indice]
        if caracter not in texto_b:
            if caracter not in resultado:
                resultado = resultado + caracter
    lista = list(resultado)
    lista.sort()
    ordenado = ''
    for caracter in lista:
        ordenado = ordenado + caracter
    return ordenado


def interseccion_ordenada_bisect(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve los comunes únicos en orden ascendente con bisección; vacía si no hay comunes."""
    unicos_a = []
    for valor in sorted(lista_a):
        if valor not in unicos_a:
            unicos_a.append(valor)
    unicos_b = []
    for valor in sorted(lista_b):
        if valor not in unicos_b:
            unicos_b.append(valor)
    comunes = []
    for valor in unicos_a:
        for elemento in unicos_b:
            if elemento == valor:
                comunes.append(valor)
                break
    return comunes


def interseccion_multiset(lista_a: list[int], lista_b: list[int]) -> list[int]:
    """Devuelve la intersección con el mínimo de repeticiones por valor, ordenada; vacía si no hay comunes."""
    resultado = []
    valores = []
    for valor in sorted(lista_a):
        if valor not in valores:
            valores.append(valor)
    for valor in valores:
        count_a = lista_a.count(valor)
        count_b = lista_b.count(valor)
        min_count = min(count_a, count_b)
        for _ in range(min_count):
            resultado.append(valor)
    return resultado


def prefix_sum(nums: list[int]) -> list[int]:
    """Devuelve las sumas parciales de una lista de enteros (suma acumulada)."""
    resultado = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums[:i + 1])):
            suma += nums[:i + 1][j]
        resultado.append(suma)
    return resultado


def prefix_sum_list(nums: list[int]) -> list[int]:
    """Devuelve una lista con las sumas parciales de nums."""
    resultado = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j < i + 1:
                suma += nums[j]
        resultado.append(suma)
    return resultado


def prefix_sum_string(s: str) -> list[int]:
    """Devuelve las sumas parciales de los códigos ASCII de los caracteres de s."""
    resultado = []
    for i in range(len(s)):
        suma = 0
        for j in range(len(s[:i + 1])):
            suma += ord(s[:i + 1][j])
        resultado.append(suma)
    return resultado


def prefix_sum_negative(nums: list[int]) -> list[int]:
    """Devuelve las sumas parciales de una lista que puede contener números negativos."""
    resultado = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums[:i + 1])):
            suma += nums[:i + 1][j]
        resultado.append(suma)
    return resultado


def prefix_sum_empty(nums: list[int]) -> list[int]:
    """Devuelve una lista vacía si nums está vacía, de lo contrario sus sumas parciales."""
    if not nums:
        return []
    resultado = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j < i + 1:
                suma += nums[j]
        resultado.append(suma)
    return resultado


def prefix_sum_single(nums: list[int]) -> list[int]:
    """Devuelve una lista con la suma de cada elemento (igual a nums si no está vacía)."""
    if not nums:
        return []
    resultado = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j == i:
                suma += nums[j]
        resultado.append(suma)
    return resultado


def prefix_sum_duplicates(nums: list[int]) -> list[int]:
    """Devuelve las sumas parciales manteniendo los duplicados."""
    resultado = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums[:i + 1])):
            suma += nums[:i + 1][j]
        resultado.append(suma)
    return resultado


def prefix_sum_sorted(nums: list[int]) -> list[int]:
    """Devuelve las sumas parciales de nums ordenados de forma ascendente."""
    ordenados = sorted(nums)
    resultado = []
    for i in range(len(ordenados)):
        suma = 0
        for j in range(len(ordenados[:i + 1])):
            suma += ordenados[:i + 1][j]
        resultado.append(suma)
    return resultado


def prefix_sum_reverse(nums: list[int]) -> list[int]:
    """Devuelve las sumas parciales de nums en orden inverso."""
    invertidos = list(reversed(nums))
    resultado = []
    for i in range(len(invertidos)):
        suma = 0
        for j in range(len(invertidos[:i + 1])):
            suma += invertidos[:i + 1][j]
        resultado.append(suma)
    return resultado


def prefix_sum_mod(nums: list[int], mod: int) -> list[int]:
    """Devuelve las sumas parciales de nums módulo mod."""
    resultado = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums[:i + 1])):
            suma += nums[:i + 1][j]
        resultado.append(suma % mod)
    return resultado


def prefix_sum_cumulative(nums: list[int]) -> list[int]:
    """Devuelve las sumas acumuladas (cumulativas) de nums."""
    resultado = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums[:i + 1])):
            suma += nums[:i + 1][j]
        resultado.append(suma)
    return resultado


def prefix_sum_prefix(nums: list[int]) -> list[int]:
    """Devuelve la suma de las sumas parciales (suma de prefix sums)."""
    sumas_parciales = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j < i + 1:
                suma += nums[j]
        sumas_parciales.append(suma)
    resultado = []
    for i in range(len(sumas_parciales)):
        suma = 0
        for j in range(len(sumas_parciales)):
            if j < i + 1:
                suma += sumas_parciales[j]
        resultado.append(suma)
    return resultado


def range_sum_prefix(nums: list[int], start: int, end: int) -> int:
    """Calcula la suma de las sumas parciales en un rango."""
    sumas_parciales = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j < i + 1:
                suma += nums[j]
        sumas_parciales.append(suma)
    suma = 0
    for i in range(len(sumas_parciales[start:end + 1])):
        suma += sumas_parciales[start:end + 1][i]
    return suma


def prefix_sum_prefix_sum(nums: list[int]) -> int:
    """Devuelve la suma total de todas las sumas parciales."""
    sumas_parciales = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j < i + 1:
                suma += nums[j]
        sumas_parciales.append(suma)
    total = 0
    for i in range(len(sumas_parciales)):
        total += sumas_parciales[i]
    return total


def range_sum_prefix_sum(nums: list[int], start: int, end: int) -> int:
    """Calcula la suma de las sumas parciales en un rango."""
    sumas_parciales = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j < i + 1:
                suma += nums[j]
        sumas_parciales.append(suma)
    suma = 0
    for i in range(len(sumas_parciales[start:end + 1])):
        suma += sumas_parciales[start:end + 1][i]
    return suma


def prefix_sum_prefix_range(nums: list[int], range_start: int, range_end: int) -> int:
    """Devuelve la suma de los prefix sums dentro del rango [range_start, range_end]."""
    prefix = []
    for i in range(len(nums) + 1):
        if i == 0:
            prefix.append(0)
        else:
            suma = 0
            for j in range(i):
                suma += nums[j]
            prefix.append(suma)
    suma = 0
    for i in range(len(prefix[range_start:range_end + 1])):
        suma += prefix[range_start:range_end + 1][i]
    return suma


def range_sum_prefix_range(nums: list[int], range_start: int, range_end: int) -> int:
    """Calcula la suma de los prefix sums en un rango."""
    prefix = []
    for i in range(len(nums) + 1):
        if i == 0:
            prefix.append(0)
        else:
            suma = 0
            for j in range(i):
                suma += nums[j]
            prefix.append(suma)
    suma = 0
    for i in range(len(prefix[range_start:range_end + 1])):
        suma += prefix[range_start:range_end + 1][i]
    return suma


def prefix_sum_suffix_range(nums: list[int], start: int, end: int) -> int:
    """Devuelve la suma de los prefix sums de los sufijos dentro del rango [start, end]."""
    sumas_sufijos = []
    for i in range(len(nums)):
        suma = 0
        for j in range(i, len(nums)):
            suma += nums[j]
        sumas_sufijos.append(suma)
    suma = 0
    for i in range(len(sumas_sufijos[start:end + 1])):
        suma += sumas_sufijos[start:end + 1][i]
    return suma


def prefix_sum_prefix_suffix(nums: list[int]) -> int:
    """Devuelve la suma de los prefix sums y los suffix sums."""
    sumas_prefijos = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j < i + 1:
                suma += nums[j]
        sumas_prefijos.append(suma)
    sumas_sufijos = []
    for i in range(len(nums)):
        suma = 0
        for j in range(i, len(nums)):
            suma += nums[j]
        sumas_sufijos.append(suma)
    total_prefijos = 0
    for i in range(len(sumas_prefijos)):
        total_prefijos += sumas_prefijos[i]
    total_sufijos = 0
    for i in range(len(sumas_sufijos)):
        total_sufijos += sumas_sufijos[i]
    return total_prefijos + total_sufijos


def range_sum_prefix_suffix(nums: list[int], start: int, end: int) -> int:
    """Calcula la suma de los prefix sums y suffix sums en un rango."""
    sumas_prefijos = []
    for i in range(len(nums)):
        suma = 0
        for j in range(len(nums)):
            if j < i + 1:
                suma += nums[j]
        sumas_prefijos.append(suma)
    sumas_sufijos = []
    for i in range(len(nums)):
        suma = 0
        for j in range(i, len(nums)):
            suma += nums[j]
        sumas_sufijos.append(suma)
    suma_prefijos = 0
    for i in range(len(sumas_prefijos[start:end + 1])):
        suma_prefijos += sumas_prefijos[start:end + 1][i]
    suma_sufijos = 0
    for i in range(len(sumas_sufijos[start:end + 1])):
        suma_sufijos += sumas_sufijos[start:end + 1][i]
    return suma_prefijos + suma_sufijos


def ventana_inicial(n: int, k: int) -> list[int]:
    """Devuelve los índices [0..k-1] de la primera ventana o lista vacía si k=0; nunca modifica nada."""
    limite = k
    if n < limite:
        limite = n
    resultado = []
    for i in range(limite):
        resultado.append(i)
    return resultado


def racha_mas_larga_de_ones(nums: list[int]) -> int:
    """Devuelve cuántos unos consecutivos hay como máximo; si hay ceros seguidos devuelve 0, lista vacía 0."""
    mejor = 0
    for i in range(len(nums)):
        actual = 0
        for j in range(i):
            if nums[j] == 1:
                actual = actual + 1
            else:
                actual = 0
        if nums[i] == 1:
            actual = actual + 1
            if actual > mejor:
                mejor = actual
    return mejor


def dias_consecutivos_mas_largos(dias: list[int]) -> int:
    """Días marcados como 1 seguidos sin descanso, hasta el tramo más largo; vacíos o sin días activos devuelve 0."""
    maximo = 0
    for i in range(len(dias)):
        seguidos = 0
        for j in range(i):
            if dias[j] == 1:
                seguidos = seguidos + 1
            else:
                seguidos = 0
        if dias[i] == 1:
            seguidos = seguidos + 1
            if seguidos > maximo:
                maximo = seguidos
    return maximo


def longitud_de_la_mayor_tanda_de_repetidos(texto: str) -> int:
    """Longitud de la mayor racha de caracteres seguidos iguales (ej. “aaabbb” → 3); cadena vacía → 0."""
    if not texto:
        return 0
    maximo = 0
    for i in range(len(texto)):
        actual = 0
        for j in range(i + 1):
            if texto[j] == texto[i]:
                actual = actual + 1
            else:
                actual = 0
        if actual > maximo:
            maximo = actual
    return maximo


def indice_del_inicio_de_la_mayor_racha_igual(texto: str) -> int:
    """Índice donde arranca la racha más larga de caracteres iguales (empate: la primera); cadena vacía → -1."""
    if not texto:
        return -1
    mejor_inicio = 0
    mejor_largo = 1
    for i in range(len(texto)):
        j = i
        while j < len(texto) and texto[j] == texto[i]:
            j = j + 1
        largo = j - i
        if largo > mejor_largo:
            mejor_largo = largo
            mejor_inicio = i
        i = j
    return mejor_inicio


def racha_consecutiva_en_dias(dias: list[int]) -> int:
    """Longitud de la mayor racha de días consecutivos (valores 0/1) marcados con 1, considerando todos los índices
    como días; lista vacía o sin unos → 0."""
    mejor = 0
    for i in range(len(dias)):
        actual = 0
        for j in range(i):
            if dias[j] == 1:
                actual = actual + 1
            else:
                actual = 0
        if dias[i] == 1:
            actual = actual + 1
            if actual > mejor:
                mejor = actual
    return mejor


def racha_de_iguales_entre_lista(nums: list[int]) -> int:
    """Longitud de la mayor racha de enteros seguidos e iguales (ej. [2, 2, 3] → 2); lista vacía → 0."""
    if not nums:
        return 0
    maximo = 0
    for i in range(len(nums)):
        actual = 0
        for j in range(i + 1):
            if nums[j] == nums[i]:
                actual = actual + 1
            else:
                actual = 0
        if actual > maximo:
            maximo = actual
    return maximo


def mayor_racha_de_unicos_iguales(nums: list[int]) -> int:
    """Longitud de la mayor sublista consecutiva sin repetir enteros (ventana deslizante); lista vacía → 0."""
    mejor = 0
    izquierdo = 0
    for derecho in range(len(nums)):
        ventana = []
        for i in range(izquierdo, derecho):
            ventana.append(nums[i])
        if nums[derecho] in ventana:
            while nums[derecho] in ventana:
                ventana.pop(0)
                izquierdo = izquierdo + 1
        ventana.append(nums[derecho])
        actual = derecho - izquierdo + 1
        if actual > mejor:
            mejor = actual
    return mejor


def mayor_racha_de_unicos_en_palabras(palabras: list[str]) -> int:
    """Longitud de la mayor secuencia de palabras consecutivas sin repetir; lista vacía → 0."""
    mejor = 0
    izquierdo = 0
    for derecho in range(len(palabras)):
        ventana = []
        for i in range(izquierdo, derecho):
            ventana.append(palabras[i])
        if palabras[derecho] in ventana:
            while palabras[derecho] in ventana:
                ventana.pop(0)
                izquierdo = izquierdo + 1
        ventana.append(palabras[derecho])
        actual = derecho - izquierdo + 1
        if actual > mejor:
            mejor = actual
    return mejor


def sublista_de_unicos_mas_larga(nums: list[int]) -> list[int]:
    """La primera sublista consecutiva sin repetir enteros que sea de longitud máxima; lista vacía → lista vacía."""
    mejor_inicio = 0
    mejor_len = 0
    izquierdo = 0
    for derecho in range(len(nums)):
        ventana = []
        for i in range(izquierdo, derecho):
            ventana.append(nums[i])
        if nums[derecho] in ventana:
            while nums[derecho] in ventana:
                ventana.pop(0)
                izquierdo = izquierdo + 1
        ventana.append(nums[derecho])
        actual = derecho - izquierdo + 1
        if actual > mejor_len:
            mejor_len = actual
            mejor_inicio = izquierdo
    return nums[mejor_inicio:mejor_inicio + mejor_len]


def sublista_de_unicos_mas_larga_palabras(palabras: list[str]) -> list[str]:
    """La primera secuencia consecutiva de palabras sin repetir que sea de longitud máxima; lista vacía → lista vacía."""
    mejor_inicio = 0
    mejor_len = 0
    izquierdo = 0
    for derecho in range(len(palabras)):
        ventana = []
        for i in range(izquierdo, derecho):
            ventana.append(palabras[i])
        if palabras[derecho] in ventana:
            while palabras[derecho] in ventana:
                ventana.pop(0)
                izquierdo = izquierdo + 1
        ventana.append(palabras[derecho])
        actual = derecho - izquierdo + 1
        if actual > mejor_len:
            mejor_len = actual
            mejor_inicio = izquierdo
    return palabras[mejor_inicio:mejor_inicio + mejor_len]


def racha_de_palabras_iguales_mayor(palabras: list[str]) -> int:
    """Longitud de la mayor racha de palabras iguales seguidas (ej. ["a","a","b"] → 2); lista vacía → 0."""
    if not palabras:
        return 0
    maximo = 0
    for i in range(len(palabras)):
        actual = 0
        for j in range(i + 1):
            if palabras[j] == palabras[i]:
                actual = actual + 1
            else:
                actual = 0
        if actual > maximo:
            maximo = actual
    return maximo


def mayor_tanda_de_palabras_iguales(palabras: list[str]) -> int:
    """Longitud de la mayor racha de palabras idénticas (equivale a «racha_de_palabras_iguales_mayor»); lista vacía → 0."""
    if not palabras:
        return 0
    maximo = 0
    for i in range(len(palabras)):
        actual = 0
        for j in range(i + 1):
            if palabras[j] == palabras[i]:
                actual = actual + 1
            else:
                actual = 0
        if actual > maximo:
            maximo = actual
    return maximo


def racha_de_palabras_con_igual_longitud(palabras: list[str]) -> int:
    """Longitud de la mayor racha de palabras que tengan exactamente la misma longitud (ej. ["la","o","el"] → 2);
    lista vacía → 0."""
    if not palabras:
        return 0
    maximo = 0
    for i in range(len(palabras)):
        actual = 1
        for j in range(1, i + 1):
            if len(palabras[j]) == len(palabras[j - 1]):
                actual = actual + 1
            else:
                actual = 1
        if actual > maximo:
            maximo = actual
    return maximo


def racha_de_palabras_aisladas(palabras: list[str]) -> int:
    """Longitud de la mayor racha de palabras seguidas que estén «aisladas» (cada una no repite la siguiente); lista
    vacía → 0."""
    if not palabras:
        return 0
    maximo = 0
    for i in range(len(palabras)):
        actual = 1
        for j in range(1, i + 1):
            if palabras[j - 1] != palabras[j]:
                actual = actual + 1
            else:
                actual = 1
        if actual > maximo:
            maximo = actual
    return maximo


def racha_de_valores_crecientes(nums: list[int]) -> int:
    """Longitud de la mayor secuencia creciente estricta de enteros consecutivos (ej. [1, 2, 1, 3] → 2); lista vacía
    → 0."""
    if not nums:
        return 0
    maximo = 0
    for i in range(len(nums)):
        actual = 1
        for j in range(1, i + 1):
            if nums[j] > nums[j - 1]:
                actual = actual + 1
            else:
                actual = 1
        if actual > maximo:
            maximo = actual
    return maximo


def racha_de_valores_decrecientes(nums: list[int]) -> int:
    """Longitud de la mayor secuencia decreciente estricta de enteros consecutivos; lista vacía → 0."""
    if not nums:
        return 0
    maximo = 0
    for i in range(len(nums)):
        actual = 1
        for j in range(1, i + 1):
            if nums[j] < nums[j - 1]:
                actual = actual + 1
            else:
                actual = 1
        if actual > maximo:
            maximo = actual
    return maximo


def mayor_racha_creciente_con_saltos(nums: list[int], maximo_salto: int) -> int:
    """Longitud de la mayor secuencia creciente estricta donde cada salto sea ≤ «maximo_salto» (si «maximo_salto» < 1
    no hay salto posible y devuelve 0); lista vacía → 0."""
    if maximo_salto < 1 or not nums:
        return 0
    mejor = 0
    for i in range(len(nums)):
        actual = 1
        for j in range(1, i + 1):
            if nums[j] > nums[j - 1] and nums[j] - nums[j - 1] <= maximo_salto:
                actual = actual + 1
            else:
                actual = 1
        if actual > mejor:
            mejor = actual
    return mejor


def pares_suma_si_existen(lista: list[int], objetivo: int) -> bool:
    """Devuelve True si existe al menos un par que suma el objetivo, de lo contrario False."""
    for i in range(len(lista)):
        for j in range(len(lista)):
            if i != j:
                if lista[i] + lista[j] == objetivo:
                    return True
    return False


def frecuencias_consecutivas(lista: list[int]) -> int:
    """Cuenta cuántos elementos diferentes aparecen al menos dos veces consecutivas."""
    if len(lista) < 2:
        return 0
    unicos = []
    for i in range(len(lista)):
        if lista[i] not in unicos:
            unicos.append(lista[i])
    total = 0
    for i in range(len(unicos)):
        if lista.count(unicos[i]) >= 2:
            total = total + 1
    return total


def indices_frecuencia_cero(lista: list[int]) -> list[int]:
    """Devuelve los índices de posiciones donde el elemento ya apareció antes."""
    vistos = []
    resultado = []
    for i in range(len(lista)):
        x = lista[i]
        if x in vistos:
            resultado.append(lista.index(x))
        vistos.append(x)
    return resultado


def frecuencias_mas_altas(lista: list[int], n: int) -> list[int]:
    """Devuelve los n elementos más frecuentes."""
    unicos = []
    for i in range(len(lista)):
        if lista[i] not in unicos:
            unicos.append(lista[i])
    resultado = []
    while len(resultado) < n and len(resultado) < len(unicos):
        mejor = unicos[0]
        mejor_conteo = -1
        for i in range(len(unicos)):
            k = unicos[i]
            if k not in resultado:
                c = lista.count(k)
                if c > mejor_conteo:
                    mejor = k
                    mejor_conteo = c
        resultado.append(mejor)
    return resultado


def agrupar_por_inicial_de_palabra(palabras: list[str]) -> dict[str, int]:
    """Devuelve {primera letra: cantidad de palabras}; las palabras vacías van a la clave ''; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        clave = p[0] if p else ''
        conteo = 0
        for q in palabras:
            inicial_q = q[0] if q else ''
            if inicial_q == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_final_de_palabra(palabras: list[str]) -> dict[str, int]:
    """Devuelve {última letra: cantidad de palabras}; las palabras vacías van a la clave ''; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        clave = p[-1] if p else ''
        conteo = 0
        for q in palabras:
            final_q = q[-1] if q else ''
            if final_q == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_longitud_exacta(palabras: list[str]) -> dict[int, int]:
    """Devuelve {longitud: cantidad de palabras con esa longitud}; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        longitud = len(p)
        conteo = 0
        for q in palabras:
            if len(q) == longitud:
                conteo += 1
        resultado[longitud] = conteo
    return resultado


def agrupar_por_resto_de_longitud(palabras: list[str], k: int) -> dict[int, int]:
    """Devuelve {longitud % k: cantidad de palabras}; devuelve {} si k <= 0 o si no hay palabras."""
    if k <= 0:
        return {}
    if not palabras:
        return {}
    resultado = {}
    for p in palabras:
        clave = len(p) % k
        conteo = 0
        for q in palabras:
            if len(q) % k == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_palindromos(palabras: list[str]) -> dict[bool, int]:
    """Devuelve {True: cantidad de palabras que se leen igual al revés, False: el resto}; la palabra vacía cuenta como palíndromo; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        invertida = ''
        for c in p:
            invertida = c + invertida
        clave = p == invertida
        conteo = 0
        for q in palabras:
            invertida_q = ''
            for c in q:
                invertida_q = c + invertida_q
            if (q == invertida_q) == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_numero_de_vocales(palabras: list[str]) -> dict[int, int]:
    """Devuelve {cantidad de vocales de la palabra: cantidad de palabras con esa cantidad}; vacío si no hay palabras."""
    vocales = 'aeiouAEIOU'
    resultado = {}
    for p in palabras:
        cantidad = 0
        for c in p:
            if c in vocales:
                cantidad += 1
        clave = cantidad
        for q in palabras:
            cantidad_q = 0
            for c in q:
                if c in vocales:
                    cantidad_q += 1
            if cantidad_q == clave:
                resultado[clave] = resultado.get(clave, 0)
        conteo = 0
        for q in palabras:
            cantidad_q = 0
            for c in q:
                if c in vocales:
                    cantidad_q += 1
            if cantidad_q == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_numero_de_consonantes(palabras: list[str]) -> dict[int, int]:
    """Devuelve {cantidad de consonantes (letras que no son vocales): cantidad de palabras}; los dígitos y símbolos no cuentan; vacío si no hay palabras."""
    vocales = 'aeiouAEIOU'
    resultado = {}
    for p in palabras:
        cantidad = 0
        for c in p:
            if c.isalpha():
                encontrado = False
                for v in vocales:
                    if c == v:
                        encontrado = True
                if not encontrado:
                    cantidad = cantidad + 1
        if cantidad in resultado:
            resultado[cantidad] = resultado[cantidad] + 1
        else:
            resultado[cantidad] = 1
    return resultado


def agrupar_por_contiene_caracter(palabras: list[str], caracter: str) -> dict[bool, int]:
    """Devuelve {True: cantidad de palabras que contienen caracter, False: el resto}; con caracter vacío todas van a True; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        tiene = False
        for i in range(len(p) - len(caracter) + 1):
            if p[i:i + len(caracter)] == caracter:
                tiene = True
        if len(caracter) == 0:
            tiene = True
        if tiene in resultado:
            resultado[tiene] = resultado[tiene] + 1
        else:
            resultado[tiene] = 1
    return resultado


def agrupar_por_numero_del_caracter(palabras: list[str], caracter: str) -> dict[int, int]:
    """Devuelve {apariciones de caracter en la palabra (como str.count, con caracter vacío son len+1): cantidad de palabras}; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        cantidad = 0
        if len(caracter) == 0:
            cantidad = len(p) + 1
        else:
            for i in range(len(p) - len(caracter) + 1):
                if p[i:i + len(caracter)] == caracter:
                    cantidad = cantidad + 1
        if cantidad in resultado:
            resultado[cantidad] = resultado[cantidad] + 1
        else:
            resultado[cantidad] = 1
    return resultado


def agrupar_por_prefijo_dado(palabras: list[str], prefijo: str) -> dict[bool, int]:
    """Devuelve {True: cantidad de palabras que empiezan por prefijo, False: el resto}; con prefijo vacío todas van a True; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        empieza = False
        if len(prefijo) == 0:
            empieza = True
        elif len(p) >= len(prefijo):
            igual = True
            for i in range(len(prefijo)):
                if p[i] != prefijo[i]:
                    igual = False
            if igual:
                empieza = True
        if empieza not in resultado:
            resultado[empieza] = 0
        resultado[empieza] = resultado[empieza] + 1
    return resultado


def agrupar_por_sufijo_dado(palabras: list[str], sufijo: str) -> dict[bool, int]:
    """Devuelve {True: cantidad de palabras que terminan en sufijo, False: el resto}; con sufijo vacío todas van a True; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        termina = False
        if len(sufijo) == 0:
            termina = True
        elif len(p) >= len(sufijo):
            igual = True
            for i in range(len(sufijo)):
                if p[len(p) - len(sufijo) + i] != sufijo[i]:
                    igual = False
            if igual:
                termina = True
        if termina not in resultado:
            resultado[termina] = 0
        resultado[termina] = resultado[termina] + 1
    return resultado


def agrupar_por_sufijo_de_longitud(palabras: list[str], n: int) -> dict[str, int]:
    """Devuelve {últimos n caracteres de la palabra (la palabra entera si es más corta): cantidad}; con n <= 0 todas van a ''; vacío si no hay palabras."""
    if n <= 0:
        if len(palabras) == 0:
            return {}
        return {'': len(palabras)}
    resultado = {}
    for p in palabras:
        inicio = len(p) - n
        if inicio < 0:
            inicio = 0
        trozo = ''
        for i in range(inicio, len(p)):
            trozo += p[i]
        if trozo not in resultado:
            resultado[trozo] = 0
        resultado[trozo] = resultado[trozo] + 1
    return resultado


def agrupar_por_caracteres_distintos(palabras: list[str]) -> dict[int, int]:
    """Devuelve {cantidad de caracteres distintos de la palabra: cantidad de palabras}; la palabra vacía cuenta 0; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        distintos = []
        for i in range(len(p)):
            if p[i] not in distintos:
                distintos.append(p[i])
        clave = len(distintos)
        if clave not in resultado:
            resultado[clave] = 0
        resultado[clave] = resultado[clave] + 1
    return resultado


def agrupar_por_longitud_mas_frecuente(palabras: list[str]) -> dict[int, list[str]]:
    """Devuelve {longitud más frecuente, la menor si hay empate: palabras con esa longitud en orden de aparición}; vacío si no hay palabras."""
    if len(palabras) == 0:
        return {}
    longitudes = []
    for p in palabras:
        if len(p) not in longitudes:
            longitudes.append(len(p))
    mejor = longitudes[0]
    for l in longitudes:
        veces = 0
        for p in palabras:
            if len(p) == l:
                veces = veces + 1
        veces_mejor = 0
        for p in palabras:
            if len(p) == mejor:
                veces_mejor = veces_mejor + 1
        if veces > veces_mejor:
            mejor = l
        if veces == veces_mejor and l < mejor:
            mejor = l
    elegidas = []
    for p in palabras:
        if len(p) == mejor:
            elegidas.append(p)
    return {mejor: elegidas}


def agrupar_por_primera_por_longitud(palabras: list[str]) -> dict[int, str]:
    """Devuelve {longitud: primera palabra con esa longitud en orden de aparición}; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        ya_esta = False
        for clave in resultado:
            if clave == len(p):
                ya_esta = True
        if not ya_esta:
            resultado[len(p)] = p
    return resultado


def agrupar_por_caracter_en_posicion(palabras: list[str], indice: int) -> dict[str, list[str]]:
    """Devuelve {carácter en la posición indice, '' si la palabra no llega o el índice se sale por negativo: palabras en orden de aparición}; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        if -len(p) <= indice and indice < len(p):
            letra = p[indice]
        else:
            letra = ''
        claves = []
        for clave in resultado:
            claves.append(clave)
        if letra not in claves:
            resultado[letra] = []
        resultado[letra].append(p)
    return resultado


def agrupar_por_vocales_distintas(palabras: list[str]) -> dict[int, list[str]]:
    """Devuelve {cantidad de vocales distintas sin repetir, sin distinguir mayúsculas: palabras en orden de aparición}; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        encontradas = []
        for letra in p.lower():
            if letra == 'a' or letra == 'e' or letra == 'i' or (letra == 'o') or (letra == 'u'):
                if letra not in encontradas:
                    encontradas.append(letra)
        cantidad = len(encontradas)
        claves = []
        for clave in resultado:
            claves.append(clave)
        if cantidad not in claves:
            resultado[cantidad] = []
        resultado[cantidad].append(p)
    return resultado


def agrupar_por_suma_de_codigos(palabras: list[str]) -> dict[int, list[str]]:
    """Devuelve {suma de los códigos ord de los caracteres: palabras en orden de aparición}; la palabra vacía suma 0; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        suma = 0
        for letra in p:
            suma += ord(letra)
        claves = []
        for clave in resultado:
            claves.append(clave)
        if suma not in claves:
            resultado[suma] = []
        resultado[suma].append(p)
    return resultado


def agrupar_por_espacios(palabras: list[str]) -> dict[int, int]:
    """Devuelve {cantidad de espacios en blanco de la palabra: cantidad de palabras}; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        espacios = p.count(' ')
        claves = []
        for clave in resultado:
            claves.append(clave)
        if espacios in claves:
            resultado[espacios] += 1
        else:
            resultado[espacios] = 1
    return resultado


def agrupar_por_longitud_par(palabras: list[str]) -> dict[bool, int]:
    """Devuelve {True: cantidad de palabras de longitud par, False: de longitud impar}, con la clave solo si aparece; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        clave = len(p) % 2 == 0
        conteo = 0
        for q in palabras:
            if (len(q) % 2 == 0) == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_longitud_sobre_umbral(palabras: list[str], umbral: int) -> dict[bool, int]:
    """Devuelve {True: cantidad de palabras con longitud mayor que umbral, False: el resto}; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        clave = len(p) > umbral
        conteo = 0
        for q in palabras:
            if (len(q) > umbral) == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_longitud_hasta_umbral(palabras: list[str], umbral: int) -> dict[bool, int]:
    """Devuelve {True: cantidad de palabras con longitud menor o igual que umbral, False: el resto}; vacío si no hay palabras."""
    resultado = {}
    for p in palabras:
        clave = len(p) <= umbral
        conteo = 0
        for q in palabras:
            if (len(q) <= umbral) == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_solo_vocales(palabras: list[str]) -> dict[bool, int]:
    """Devuelve {True: cantidad de palabras no vacías formadas solo por vocales, False: el resto}; vacío si no hay palabras."""
    vocales = 'aeiou'
    resultado = {}
    for p in palabras:
        solo_vocales = bool(p)
        if solo_vocales:
            for c in p.lower():
                if c not in vocales:
                    solo_vocales = False
                    break
        clave = solo_vocales
        conteo = 0
        for q in palabras:
            solo_vocales_q = bool(q)
            if solo_vocales_q:
                for c in q.lower():
                    if c not in vocales:
                        solo_vocales_q = False
                        break
            if solo_vocales_q == clave:
                conteo += 1
        resultado[clave] = conteo
    return resultado


def agrupar_por_inicial_mas_frecuente(palabras: list[str]) -> dict[str, list[str]]:
    """Devuelve {primera letra más repetida, la menor alfabéticamente si hay empate: palabras que empiezan por ella}; las vacías cuentan con ''; vacío si no hay palabras."""
    if len(palabras) == 0:
        return {}
    iniciales = []
    for p in palabras:
        inicial = ''
        if p:
            inicial = p[0]
        if inicial not in iniciales:
            iniciales.append(inicial)
    mejor = iniciales[0]
    for c in iniciales:
        veces = 0
        for p in palabras:
            inicial = ''
            if p:
                inicial = p[0]
            if inicial == c:
                veces = veces + 1
        veces_mejor = 0
        for p in palabras:
            inicial = ''
            if p:
                inicial = p[0]
            if inicial == mejor:
                veces_mejor = veces_mejor + 1
        if veces > veces_mejor:
            mejor = c
        if veces == veces_mejor and c < mejor:
            mejor = c
    elegidas = []
    for p in palabras:
        inicial = ''
        if p:
            inicial = p[0]
        if inicial == mejor:
            elegidas.append(p)
    return {mejor: elegidas}


def interseccion_sin_comunes_ordenada(a: list[int], b: list[int]) -> list[int]:
    """Devuelve los elementos de 'a' que NO estan en 'b', ordenados y sin repetir; lista vacia si no hay ninguno."""
    resultado = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if not esta_en_b:
            esta_en_resultado = False
            for r in resultado:
                if r == x:
                    esta_en_resultado = True
                    break
            if not esta_en_resultado:
                resultado.append(x)
    for i in range(len(resultado)):
        for j in range(len(resultado) - 1):
            if resultado[j] > resultado[j + 1]:
                tmp = resultado[j]
                resultado[j] = resultado[j + 1]
                resultado[j + 1] = tmp
    return resultado


def union_de_conjuntos_tamano(a: list[str], b: list[str]) -> int:
    """Devuelve cuantos elementos distintos hay entre 'a' y 'b' juntos; 0 si ambas estan vacias."""
    todos = []
    for x in a:
        todos.append(x)
    for x in b:
        todos.append(x)
    distintos = []
    for x in todos:
        esta = False
        for d in distintos:
            if x == d:
                esta = True
                break
        if not esta:
            distintos.append(x)
    return len(distintos)


def diferencia_de_multisets(a: list[str], b: list[str]) -> list[str]:
    """Devuelve los elementos de 'a' sobrantes tras quitar los de 'b' (multiconjunto), ordenados; vacia si no sobra nada."""
    sobrantes = []
    for x in a:
        sobrantes.append(x)
    for y in b:
        if y in sobrantes:
            sobrantes.remove(y)
    for i in range(len(sobrantes)):
        for j in range(len(sobrantes) - 1):
            if sobrantes[j] > sobrantes[j + 1]:
                tmp = sobrantes[j]
                sobrantes[j] = sobrantes[j + 1]
                sobrantes[j + 1] = tmp
    return sobrantes


def indices_de_valores_presentes_en_ambas(a: list[int], b: list[int]) -> list[int]:
    """Devuelve los indices de 'a' cuyo valor aparece tambien en 'b', en orden; vacia si no hay ninguno."""
    resultado = []
    for i in range(len(a)):
        x = a[i]
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            resultado.append(i)
    return resultado


def valor_comun_mas_frecuente(a: list[int], b: list[int]) -> int:
    """Devuelve el valor comun con mayor frecuencia sumada en ambas listas, el menor si hay empate, o 0 si no hay comunes."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    if len(comunes) == 0:
        return 0
    mejor = comunes[0]
    mejor_total = 0
    for x in comunes:
        total = a.count(x) + b.count(x)
        if total > mejor_total or (total == mejor_total and x < mejor):
            mejor = x
            mejor_total = total
    return mejor


def valor_comun_mas_pequeno(a: list[int], b: list[int]) -> int:
    """Devuelve el menor valor presente en ambas listas, o -1 si no comparten ninguno."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    if len(comunes) == 0:
        return -1
    menor = comunes[0]
    for x in comunes:
        if x < menor:
            menor = x
    return menor


def valor_comun_mas_grande(a: list[int], b: list[int]) -> int:
    """Devuelve el mayor valor presente en ambas listas, o -1 si no comparten ninguno."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    if len(comunes) == 0:
        return -1
    mayor = comunes[0]
    for x in comunes:
        if x > mayor:
            mayor = x
    return mayor


def media_de_valores_comunes(a: list[int], b: list[int]) -> float:
    """Devuelve la media de los valores comunes (sin repetir), o 0.0 si no hay ninguno."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    if len(comunes) == 0:
        return 0.0
    total = 0
    for x in comunes:
        total = total + x
    return total / len(comunes)


def algun_comun_mayor_que(a: list[int], b: list[int], umbral: int) -> bool:
    """Devuelve True si algun valor comun supera 'umbral', False si no hay comunes o ninguno lo supera."""
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b and x > umbral:
            return True
    return False


def tamano_de_interseccion_unica(a: list[str], b: list[str]) -> int:
    """Devuelve cuantos valores distintos comparten 'a' y 'b'; 0 si no comparten ninguno."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    return len(comunes)


def longitud_de_union_sin_repetir(a: list[int], b: list[int]) -> int:
    """Devuelve cuantos valores distintos hay en total entre 'a' y 'b'; 0 si ambas estan vacias."""
    distintos = []
    for x in a:
        esta = False
        for d in distintos:
            if x == d:
                esta = True
                break
        if not esta:
            distintos.append(x)
    for x in b:
        esta = False
        for d in distintos:
            if x == d:
                esta = True
                break
        if not esta:
            distintos.append(x)
    return len(distintos)


def hay_mas_comunes_que_solo_en_primera(a: list[int], b: list[int]) -> bool:
    """Devuelve True si hay mas valores compartidos que valores exclusivos de 'a' (empate: False)."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    solo_a = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if not esta_en_b:
            esta = False
            for s in solo_a:
                if s == x:
                    esta = True
                    break
            if not esta:
                solo_a.append(x)
    return len(comunes) > len(solo_a)


def proporcion_comunes_sobre_primera(a: list[str], b: list[str]) -> float:
    """Devuelve la fraccion de valores distintos de 'a' que tambien estan en 'b', o 0.0 si 'a' esta vacia."""
    distintos = []
    for x in a:
        esta = False
        for d in distintos:
            if x == d:
                esta = True
                break
        if not esta:
            distintos.append(x)
    if len(distintos) == 0:
        return 0.0
    comunes = 0
    for x in distintos:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            comunes = comunes + 1
    return comunes / len(distintos)


def interseccion_conservando_repetidos_de_primera(a: list[int], b: list[int]) -> list[int]:
    """Devuelve los elementos de 'a' que estan en 'b', en su orden y con sus repeticiones; vacia si no hay ninguno."""
    resultado = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            resultado.append(x)
    return resultado


def fusionar_sin_repetir_dentro_de_cada_una(a: list[str], b: list[str]) -> list[str]:
    """Devuelve la union en orden de aparicion, primero 'a' y luego 'b', sin repetidos; vacia si ambas estan vacias."""
    todos = []
    for x in a:
        todos.append(x)
    for x in b:
        todos.append(x)
    resultado = []
    for x in todos:
        esta = False
        for r in resultado:
            if x == r:
                esta = True
                break
        if not esta:
            resultado.append(x)
    return resultado


def reparto_de_comunes_por_valor(a: list[int], b: list[int]) -> dict[str, int]:
    """Devuelve un dict con 'comunes' (valores compartidos), 'solo_a' y 'solo_b' contando valores distintos; todo 0 si no hay."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    solo_a = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if not esta_en_b:
            esta = False
            for s in solo_a:
                if s == x:
                    esta = True
                    break
            if not esta:
                solo_a.append(x)
    solo_b = []
    for y in b:
        esta_en_a = False
        for x in a:
            if x == y:
                esta_en_a = True
                break
        if not esta_en_a:
            esta = False
            for s in solo_b:
                if s == y:
                    esta = True
                    break
            if not esta:
                solo_b.append(y)
    return {'comunes': len(comunes), 'solo_a': len(solo_a), 'solo_b': len(solo_b)}


def repeticiones_minimas_en_comunes(a: list[int], b: list[int]) -> dict[str, int]:
    """Devuelve por cada valor comun el minimo de apariciones en 'a' y 'b'; dict vacio si no comparten ninguno."""
    resultado = {}
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in resultado.keys():
                if c == x:
                    esta = True
                    break
            if not esta:
                resultado[x] = min(a.count(x), b.count(x))
    return resultado


def exceso_de_repeticiones_en_primera(a: list[str], b: list[str]) -> dict[str, int]:
    """Devuelve por cada valor comun cuantas veces sobra en 'a' respecto a 'b'; dict vacio si no hay exceso."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    resultado = {}
    for x in comunes:
        exceso = a.count(x) - b.count(x)
        if exceso > 0:
            resultado[x] = exceso
    return resultado


def comunes_ordenados_por_frecuencia(a: list[int], b: list[int]) -> list[int]:
    """Devuelve los valores comunes ordenados de mas a menos frecuente (sumando ambas listas), el menor primero en empate; vacia si no hay comunes."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    for i in range(len(comunes)):
        for j in range(len(comunes) - 1):
            fa = a.count(comunes[j]) + b.count(comunes[j])
            fb = a.count(comunes[j + 1]) + b.count(comunes[j + 1])
            if fa < fb or (fa == fb and comunes[j] > comunes[j + 1]):
                tmp = comunes[j]
                comunes[j] = comunes[j + 1]
                comunes[j + 1] = tmp
    return comunes


def comunes_que_aparecen_igual_veces(a: list[int], b: list[int]) -> list[int]:
    """Devuelve los valores comunes con el mismo numero de apariciones en ambas listas, ordenados; vacia si no hay ninguno."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    resultado = []
    for x in comunes:
        if a.count(x) == b.count(x):
            resultado.append(x)
    for i in range(len(resultado)):
        for j in range(len(resultado) - 1):
            if resultado[j] > resultado[j + 1]:
                tmp = resultado[j]
                resultado[j] = resultado[j + 1]
                resultado[j + 1] = tmp
    return resultado


def valor_comun_mas_repetido_en_alguna(a: list[str], b: list[str]) -> str:
    """Devuelve el valor comun con mas apariciones en cualquiera de las dos listas (menor alfabeticamente en empate), o '' si no hay comunes."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    if len(comunes) == 0:
        return ''
    mejor = comunes[0]
    mejor_max = max(a.count(mejor), b.count(mejor))
    for x in comunes:
        m = max(a.count(x), b.count(x))
        if m > mejor_max or (m == mejor_max and x < mejor):
            mejor = x
            mejor_max = m
    return mejor


def posiciones_de_comunes_en_segunda(a: list[str], b: list[str]) -> list[int]:
    """Devuelve los indices de 'b' cuyo valor esta en 'a', ordenados; vacia si no hay ninguno."""
    resultado = []
    for j in range(len(b)):
        esta_en_a = False
        for x in a:
            if b[j] == x:
                esta_en_a = True
                break
        if esta_en_a:
            resultado.append(j)
    return resultado


def comunes_entre_minimo_y_maximo(a: list[int], b: list[int]) -> int:
    """Devuelve cuantos valores comunes caen entre el minimo y el maximo de 'b' (ambos inclusive); 0 si no hay comunes o 'b' esta vacia."""
    if len(b) == 0:
        return 0
    minimo_b = b[0]
    maximo_b = b[0]
    for x in b:
        if x < minimo_b:
            minimo_b = x
        if x > maximo_b:
            maximo_b = x
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    total = 0
    for x in comunes:
        if minimo_b <= x and x <= maximo_b:
            total = total + 1
    return total


def primera_mitad_de_la_interseccion(a: list[int], b: list[int]) -> list[int]:
    """Devuelve la mitad inferior (redondeada hacia abajo) de los valores comunes ordenados; vacia si no hay comunes."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    for i in range(len(comunes)):
        for j in range(len(comunes) - 1):
            if comunes[j] > comunes[j + 1]:
                tmp = comunes[j]
                comunes[j] = comunes[j + 1]
                comunes[j + 1] = tmp
    mitad = len(comunes) // 2
    resultado = []
    for i in range(mitad):
        resultado.append(comunes[i])
    return resultado


def union_ordenada_por_primera_aparicion(a: list[int], b: list[int]) -> list[int]:
    """Devuelve la union de 'a' y 'b' en orden de primera aparicion recorriendo 'a' y luego 'b'; vacia si ambas estan vacias."""
    resultado = []
    for x in a:
        esta = False
        for r in resultado:
            if r == x:
                esta = True
                break
        if not esta:
            resultado.append(x)
    for x in b:
        esta = False
        for r in resultado:
            if r == x:
                esta = True
                break
        if not esta:
            resultado.append(x)
    return resultado


def comunes_estables_tras_ordenar_ambas(a: list[str], b: list[str]) -> list[str]:
    """Devuelve los valores comunes ordenados alfabeticamente, o vacia si no comparten ninguno (ordenar copias no altera la entrada)."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    for i in range(len(comunes)):
        for j in range(len(comunes) - 1):
            if comunes[j] > comunes[j + 1]:
                tmp = comunes[j]
                comunes[j] = comunes[j + 1]
                comunes[j + 1] = tmp
    return comunes


def contar_comunes_hasta_limite(a: list[int], b: list[int], limite: int) -> int:
    """Devuelve cuantos valores comunes distintos hay, sin pasar de 'limite' (0 o negativo devuelve 0); 0 si no hay comunes."""
    if limite <= 0:
        return 0
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    return min(len(comunes), limite)


def suma_de_comunes_unicos(a: list[int], b: list[int]) -> int:
    """Devuelve la suma de los valores comunes sin repetir; 0 si no comparten ninguno."""
    comunes = []
    for x in a:
        esta_en_b = False
        for y in b:
            if x == y:
                esta_en_b = True
                break
        if esta_en_b:
            esta = False
            for c in comunes:
                if c == x:
                    esta = True
                    break
            if not esta:
                comunes.append(x)
    total = 0
    for x in comunes:
        total = total + x
    return total


def contar_elementos_compartidos_con_repeticion(a: list[int], b: list[int]) -> int:
    """Devuelve cuantos elementos de 'a' aparecen tambien en 'b' contando repeticiones; 0 si alguno esta vacio."""
    disponibles = []
    for x in b:
        disponibles.append(x)
    total = 0
    for x in a:
        indice = -1
        for i in range(len(disponibles)):
            if disponibles[i] == x:
                indice = i
                break
        if indice >= 0:
            total = total + 1
            del disponibles[indice]
    return total


def prefijos_acumulados_enteros(nums: list[int]) -> list[int]:
    """Devuelve la suma acumulada de nums; lista vacía si nums está vacía."""
    acumulados = []
    for i in range(len(nums)):
        total = 0
        for j in range(i + 1):
            total += nums[j]
        acumulados.append(total)
    return acumulados


def prefijos_con_cero_inicial(nums: list[int]) -> list[int]:
    """Devuelve la tabla de prefijos con un 0 delante; [0] si nums está vacía."""
    tabla = [0]
    for i in range(len(nums)):
        total = 0
        for j in range(i + 1):
            total += nums[j]
        tabla.append(total)
    return tabla


def prefijos_de_palabras_por_longitud(palabras: list[str]) -> list[int]:
    """Devuelve las sumas acumuladas de las longitudes de las palabras; vacía si no hay palabras."""
    acumulados = []
    total = 0
    for palabra in palabras:
        largo = 0
        for c in palabra:
            largo += 1
        total += largo
        acumulados.append(total)
    return acumulados


def prefijo_mas_largo_que_no_supera(pesos: list[int], limite: int) -> int:
    """Devuelve la longitud del prefijo más largo cuya suma no supera el límite; 0 si no cabe ninguno."""
    largo = 0
    for i in range(len(pesos)):
        total = 0
        for j in range(i + 1):
            total += pesos[j]
        if total > limite:
            break
        largo = i + 1
    return largo


def indice_donde_la_suma_izquierda_iguala_la_derecha(nums: list[int]) -> int:
    """Devuelve el primer índice con suma izquierda igual a la derecha, o -1 si no existe o la lista está vacía."""
    for i in range(len(nums)):
        izq = 0
        der = 0
        for k in range(i):
            izq += nums[k]
        for k in range(i + 1, len(nums)):
            der += nums[k]
        if izq == der:
            return i
    return -1


def contar_rangos_con_suma_objetivo(nums: list[int], objetivo: int) -> int:
    """Cuenta los subarreglos contiguos no vacíos que suman el objetivo; 0 si no hay ninguno."""
    cuenta = 0
    n = len(nums)
    for i in range(n):
        total = 0
        for j in range(i, n):
            total += nums[j]
            if total == objetivo:
                cuenta += 1
    return cuenta


def prefijos_modulo_repetido_mas_largo(nums: list[int], modulo: int) -> int:
    """Devuelve la longitud máxima de un rango cuya suma es múltiplo del módulo; 0 si no hay ninguno."""
    if modulo <= 0:
        return 0
    mejor = 0
    n = len(nums)
    for i in range(n + 1):
        suma_izq = 0
        for k in range(i):
            suma_izq = (suma_izq + nums[k]) % modulo
        for j in range(i, n + 1):
            suma_der = 0
            for k in range(j):
                suma_der = (suma_der + nums[k]) % modulo
            if (suma_der - suma_izq) % modulo == 0:
                longitud = j - i
                if longitud > mejor:
                    mejor = longitud
    return mejor


def prefijos_de_suma_de_vocales(texto: str) -> list[int]:
    """Devuelve las sumas acumuladas de vocales vistas en cada posición; vacía si el texto está vacío."""
    vocales = 'aeiouAEIOU'
    acumulados = []
    total = 0
    for c in texto:
        es_vocal = False
        for v in vocales:
            if c == v:
                es_vocal = True
                break
        if es_vocal:
            total += 1
        acumulados.append(total)
    return acumulados


def rango_mas_largo_con_suma_cero(nums: list[int]) -> int:
    """Devuelve la longitud del subarreglo contiguo más largo que suma 0; 0 si no hay ninguno."""
    mejor = 0
    n = len(nums)
    for i in range(n + 1):
        total_izq = 0
        for k in range(i):
            total_izq += nums[k]
        for j in range(i, n + 1):
            total_der = 0
            for k in range(j):
                total_der += nums[k]
            if total_der - total_izq == 0:
                longitud = j - i
                if longitud > mejor:
                    mejor = longitud
    return mejor


def prefijos_ordenados_y_suma_de_rango(nums: list[int], inicio: int, fin: int) -> int:
    """Devuelve la suma del rango sobre una copia ordenada de nums; 0 si el rango está vacío."""
    ordenados = list(nums)
    for i in range(len(ordenados)):
        for j in range(i + 1, len(ordenados)):
            if ordenados[i] > ordenados[j]:
                ordenados[i], ordenados[j] = (ordenados[j], ordenados[i])
    if inicio > fin or inicio >= len(ordenados) or fin < 0:
        return 0
    i = max(inicio, 0)
    j = min(fin, len(ordenados) - 1)
    total = 0
    for k in range(i, j + 1):
        total += ordenados[k]
    return total


def prefijos_de_productos_acumulados(nums: list[int]) -> list[int]:
    """Devuelve los productos acumulados de nums sin usar división; vacía si nums está vacía."""
    acumulados = []
    producto = 1
    for i in range(len(nums)):
        p = 1
        for j in range(i + 1):
            p *= nums[j]
        acumulados.append(p)
    return acumulados


def prefijos_de_caracteres_distintos(texto: str) -> list[int]:
    """Devuelve cuántos caracteres distintos hay vistos hasta cada posición; vacía si el texto está vacío."""
    vistos = []
    acumulados = []
    for i in range(len(texto)):
        for c in texto[:i + 1]:
            if c not in vistos:
                vistos.append(c)
        acumulados.append(len(vistos))
    return acumulados


def primer_indice_con_suma_de_prefijo_mayor(nums: list[int], umbral: int) -> int:
    """Devuelve el primer índice cuyo prefijo supera el umbral, o -1 si nunca lo supera."""
    for i in range(len(nums)):
        total = 0
        for j in range(i + 1):
            total += nums[j]
        if total > umbral:
            return i
    return -1


def suma_de_rango_con_negativos_y_positivos(nums: list[int], inicio: int, fin: int) -> int:
    """Devuelve la suma del rango [inicio, fin] con la tabla de prefijos; 0 si el rango no es válido."""
    tabla = [0]
    for i in range(len(nums)):
        total = 0
        for j in range(i + 1):
            total += nums[j]
        tabla.append(total)
    if inicio > fin or inicio >= len(nums) or fin < 0:
        return 0
    i = max(inicio, 0)
    j = min(fin, len(nums) - 1)
    total = 0
    for k in range(i + 1, j + 2):
        total += tabla[k] - tabla[k - 1]
    return total


def prefijos_de_pares_e_impares(nums: list[int]) -> tuple[list[int], list[int]]:
    """Devuelve (pares acumulados, impares acumulados) hasta cada posición; dos listas vacías si nums está vacía."""
    pares = []
    impares = []
    for i in range(len(nums)):
        cp = 0
        ci = 0
        for j in range(i + 1):
            if nums[j] % 2 == 0:
                cp += 1
            else:
                ci += 1
        pares.append(cp)
        impares.append(ci)
    return (pares, impares)


def prefijos_de_suma_hasta_el_mismo_valor(nums: list[int]) -> list[int]:
    """Devuelve las sumas acumuladas usando Counter para agrupar duplicados; vacía si nums está vacía."""
    acumulados = []
    total = 0
    for i in range(len(nums)):
        s = 0
        for j in range(i + 1):
            s += nums[j]
        acumulados.append(s)
    return acumulados


def suma_de_prefijos_menores_que_el_maximo(nums: list[int]) -> int:
    """Devuelve la suma de los prefijos cuyo valor es menor que el máximo de nums; 0 si la lista está vacía."""
    if not nums:
        return 0
    maximo = nums[0]
    for i in range(1, len(nums)):
        if nums[i] > maximo:
            maximo = nums[i]
    total = 0
    suma = 0
    for i in range(len(nums)):
        s = 0
        for j in range(i + 1):
            s += nums[j]
        if s < maximo:
            total += s
    return total


def rango_mas_largo_con_suma_multiplo_de_dos(nums: list[int]) -> int:
    """Devuelve la longitud del subarreglo más largo con suma par; 0 si no hay ninguno."""
    mejor = 0
    n = len(nums)
    for i in range(n + 1):
        total_izq = 0
        for k in range(i):
            total_izq += nums[k]
        for j in range(i, n + 1):
            total_der = 0
            for k in range(j):
                total_der += nums[k]
            if (total_der - total_izq) % 2 == 0:
                longitud = j - i
                if longitud > mejor:
                    mejor = longitud
    return mejor


def prefijos_de_suma_de_codigos_hasta_corte(texto: str, corte: str) -> list[int]:
    """Devuelve las sumas acumuladas de códigos de texto hasta antes del primer carácter del corte; vacía si no hay."""
    if not texto:
        return []
    parada = len(texto)
    if corte:
        for i in range(len(texto)):
            for c in corte:
                if texto[i] == c:
                    parada = i
                    break
            if parada != len(texto):
                break
    acumulados = []
    total = 0
    for c in texto[:parada]:
        total += ord(c)
        acumulados.append(total)
    return acumulados


def indice_de_corte_con_suma_igual_en_dos_mitades(nums: list[int]) -> int:
    """Devuelve el índice donde la suma antes y después coincide, o -1 si no existe tal corte."""
    total = 0
    for valor in nums:
        total += valor
    if total % 2 != 0:
        return -1
    mitad = 0
    for i in range(len(nums) - 1):
        for j in range(i + 1):
            mitad += nums[j]
        if mitad * 2 == total:
            return i
    return -1


def suma_de_rango_con_sufijos_compartidos(nums: list[int], inicio: int, fin: int) -> int:
    """Devuelve la suma del rango reutilizando la tabla de prefijos una sola vez; 0 si el rango no es válido."""
    tabla = [0]
    for i in range(len(nums)):
        total = 0
        for j in range(i + 1):
            total += nums[j]
        tabla.append(total)
    n = len(nums)
    inicio = max(0, min(inicio, n))
    fin = max(-1, min(fin, n - 1))
    total = 0
    for k in range(inicio + 1, fin + 2):
        total += tabla[k] - tabla[k - 1]
    return total


def prefijos_de_suma_con_reinicio_en_negativos(nums: list[int]) -> list[int]:
    """Devuelve las sumas acumuladas reiniciando a 0 cada vez que el acumulado se vuelve negativo."""
    acumulados = []
    for i in range(len(nums)):
        total = 0
        for j in range(i + 1):
            total += nums[j]
            if total < 0:
                total = 0
        acumulados.append(total)
    return acumulados


def contar_prefijos_que_superan_a_su_media(nums: list[int]) -> int:
    """Cuenta los prefijos no vacíos cuya suma supera la media de nums; 0 si la lista está vacía."""
    if not nums:
        return 0
    total_todos = 0
    for valor in nums:
        total_todos += valor
    media = total_todos / len(nums)
    cuenta = 0
    for i in range(len(nums)):
        s = 0
        for j in range(i + 1):
            s += nums[j]
        if s > media:
            cuenta += 1
    return cuenta


def prefijos_de_suma_de_longitudes_con_espacios(palabras: list[str]) -> list[int]:
    """Devuelve las sumas acumuladas de longitudes más un espacio por palabra; vacía si no hay palabras."""
    acumulados = []
    total = 0
    for i in range(len(palabras)):
        largo = 0
        for c in palabras[i]:
            largo += 1
        total += largo + 1
        acumulados.append(total)
    return acumulados


def max_ventana_sin_repetidos(texto: str) -> int:
    """Devuelve la longitud del mayor tramo de caracteres consecutivos sin repetir ninguno, o 0 si el texto esta vacio."""
    if not texto:
        return 0
    mejor = 0
    for i in range(len(texto)):
        vistos = []
        for j in range(i, len(texto)):
            if texto[j] in vistos:
                break
            vistos.append(texto[j])
        if len(vistos) > mejor:
            mejor = len(vistos)
    return mejor


def hay_ventana_anagrama(patron: str, texto: str) -> bool:
    """Devuelve True si alguna ventana de texto del tamano de patron es un anagrama suyo, False si no cabe o si patron esta vacio."""
    n = len(patron)
    if n == 0 or n > len(texto):
        return False
    for i in range(len(texto) - n + 1):
        trozo = texto[i:i + n]
        letras = []
        for c in trozo:
            letras.append(c)
        letras.sort()
        ordenado = []
        for c in patron:
            ordenado.append(c)
        ordenado.sort()
        if letras == ordenado:
            return True
    return False


def max_ventana_suma_menor_que(nums: list[int], limite: int) -> int:
    """Devuelve la longitud de la ventana mas larga de numeros no negativos cuya suma sea estrictamente menor que limite, o 0 si no hay ninguna."""
    mejor = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            suma = 0
            for m in range(i, j + 1):
                suma += nums[m]
            if suma >= limite:
                break
            if j - i + 1 > mejor:
                mejor = j - i + 1
    return mejor


def longitud_ventana_igual_objetivo(nums: list[int], objetivo: int) -> int:
    """Devuelve la longitud de la ventana mas larga de numeros positivos que sume exactamente objetivo, o 0 si no existe."""
    if not nums:
        return 0
    mejor = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            suma = 0
            for m in range(i, j + 1):
                suma += nums[m]
            if suma == objetivo:
                if j - i + 1 > mejor:
                    mejor = j - i + 1
    return mejor


def min_ventana_con_todos(nums: list[int], k: int) -> int:
    """Devuelve la longitud de la ventana mas corta que contiene los k valores distintos mas frecuentes de la lista, o 0 si k<=0 o la lista esta vacia."""
    if k <= 0 or not nums:
        return 0
    conteo = {}
    for v in nums:
        if v in conteo:
            conteo[v] = conteo[v] + 1
        else:
            conteo[v] = 1
    ordenados = []
    for v in conteo:
        ordenados.append((v, conteo[v]))
    ordenados.sort(key=lambda p: p[1], reverse=True)
    frecuentes = []
    for p in ordenados[:k]:
        if p[0] not in frecuentes:
            frecuentes.append(p[0])
    if not frecuentes:
        return 0
    mejor = len(nums) + 1
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            cubierto = []
            for v in frecuentes:
                if v not in cubierto:
                    trozo = nums[i:j + 1]
                    if v in trozo:
                        cubierto.append(v)
            if len(cubierto) == len(frecuentes):
                if j - i + 1 < mejor:
                    mejor = j - i + 1
                break
    return 0 if mejor > len(nums) else mejor


def ventana_mas_larga_suma_cero(nums: list[int]) -> int:
    """Devuelve la longitud de la sublista contigua mas larga que suma cero, o 0 si ninguna suma cero."""
    if not nums:
        return 0
    mejor = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            suma = 0
            for m in range(i, j + 1):
                suma += nums[m]
            if suma == 0:
                if j - i + 1 > mejor:
                    mejor = j - i + 1
    return mejor


def ventana_mas_larga_suma_par(nums: list[int]) -> int:
    """Devuelve la longitud de la sublista contigua mas larga cuya suma sea par, o 0 si no existe o la lista esta vacia."""
    if not nums:
        return 0
    mejor = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            suma = 0
            for m in range(i, j + 1):
                suma += nums[m]
            if suma % 2 == 0 and j - i + 1 > mejor:
                mejor = j - i + 1
    return mejor


def ventana_minima_con_suma_negativa(nums: list[int], k: int) -> int:
    """Devuelve la longitud de la ventana mas corta con suma estrictamente negativa, o 0 si no existe."""
    if not nums:
        return 0
    mejor = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            suma = 0
            for m in range(i, j + 1):
                suma += nums[m]
            if suma < 0:
                if mejor == 0 or j - i + 1 < mejor:
                    mejor = j - i + 1
                break
    return mejor


def hay_ventana_suma_multiplo(nums: list[int], k: int, m: int) -> bool:
    """Devuelve True si alguna ventana contigua suma un multiplo de m, False si m<=0 o no existe."""
    if m <= 0:
        return False
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            suma = 0
            for mmm in range(i, j + 1):
                suma += nums[mmm]
            if suma % m == 0:
                return True
    return False


def longitud_de_la_racha_mas_larga_de_multiplos(nums: list[int], divisor: int) -> int:
    """Devuelve la mayor racha de números divisibles por 'divisor'; con divisor 0 no hay múltiplos y devuelve 0."""
    if divisor == 0:
        return 0
    mejor = 0
    for i in range(len(nums)):
        actual = 0
        for j in range(i, len(nums)):
            if nums[j] % divisor == 0:
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def racha_mas_larga_de_valores_iguales_a_su_indice(nums: list[int]) -> int:
    """Devuelve la mayor racha de posiciones donde nums[i] == i; 0 si no hay ninguna coincidencia o la lista está vacía."""
    mejor = 0
    for i in range(len(nums)):
        actual = 0
        for j in range(i, len(nums)):
            if nums[j] == j:
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def racha_mas_larga_de_elementos_unicos_globales(nums: list[int]) -> int:
    """Devuelve la mayor racha de elementos consecutivos que aparecen una sola vez en toda la lista; vacía → 0."""
    mejor = 0
    for i in range(len(nums)):
        actual = 0
        for j in range(i, len(nums)):
            apariciones = 0
            for k in range(len(nums)):
                if nums[k] == nums[j]:
                    apariciones = apariciones + 1
            if apariciones == 1:
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def racha_mas_larga_de_valores_sobre_la_media(nums: list[int]) -> int:
    """Devuelve la mayor racha de valores consecutivos por encima de la media estricta de la lista; vacía → 0."""
    mejor = 0
    for i in range(len(nums)):
        total = 0
        for t in nums:
            total = total + t
        actual = 0
        for j in range(i, len(nums)):
            total_j = 0
            for t in nums:
                total_j = total_j + t
            if nums[j] * len(nums) > total_j:
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def racha_mas_larga_de_unos_cambiando_ceros(nums: list[int], cambios: int) -> int:
    """Devuelve la mayor racha usando la lista como ceros y unos (todo valor no cero cuenta como uno) pudiendo convertir hasta 'cambios' ceros; con cambios < 0 o lista vacía → 0."""
    if cambios < 0:
        return 0
    mejor = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            ceros = 0
            for k in range(i, j + 1):
                if nums[k] == 0:
                    ceros = ceros + 1
            if ceros <= cambios and j - i + 1 > mejor:
                mejor = j - i + 1
    return mejor


def racha_mas_larga_con_diferencia_constante(nums: list[int]) -> int:
    """Devuelve la mayor racha con la misma diferencia entre vecinos ([2, 4, 6, 3] → 3); con menos de 2 elementos devuelve len."""
    if len(nums) < 2:
        return len(nums)
    mejor = 0
    for i in range(len(nums)):
        actual = 1
        dif = 0
        for j in range(i + 1, len(nums)):
            dif = nums[j] - nums[j - 1]
            actual = actual + 1
            dif2 = 0
            para = True
            for k in range(i, j):
                d = nums[k + 1] - nums[k]
                if k == i:
                    dif2 = d
                if d != dif2:
                    para = False
                    break
            if para:
                if actual > mejor:
                    mejor = actual
            else:
                break
    return mejor


def racha_mas_larga_de_signos_alternos(nums: list[int]) -> int:
    """Devuelve la mayor racha de números consecutivos con el signo alternando (los ceros la cortan); lista vacía → 0."""
    mejor = 0
    for i in range(len(nums)):
        actual = 0
        previo = 0
        for j in range(i, len(nums)):
            x = nums[j]
            if x == 0:
                break
            signo = 1 if x > 0 else -1
            if previo == 0:
                actual = 1
            elif signo != previo:
                actual = actual + 1
            else:
                break
            previo = signo
        if actual > mejor:
            mejor = actual
    return mejor


def longitud_de_la_racha_mas_larga_de_vocales(texto: str) -> int:
    """Devuelve la mayor cantidad de vocales seguidas sin distinguir mayúsculas; 0 si no hay o el texto está vacío."""
    vocales = []
    for c in 'aeiouAEIOU':
        if c not in vocales:
            vocales.append(c)
    mejor = 0
    for i in range(len(texto)):
        actual = 0
        for j in range(i, len(texto)):
            if texto[j] in vocales:
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def longitud_de_la_racha_mas_larga_de_espacios(texto: str) -> int:
    """Devuelve la mayor cantidad de espacios (' ') seguidos en el texto; 0 si no hay espacios o el texto está vacío."""
    mejor = 0
    for i in range(len(texto)):
        actual = 0
        for j in range(i, len(texto)):
            if texto[j] == ' ':
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def racha_mas_larga_sin_repetir_caracteres(texto: str) -> int:
    """Devuelve la longitud de la mayor subcadena consecutiva sin caracteres repetidos; 0 si el texto está vacío."""
    mejor = 0
    for i in range(len(texto)):
        vistos = []
        actual = 0
        for j in range(i, len(texto)):
            if texto[j] in vistos:
                break
            vistos.append(texto[j])
            actual = actual + 1
        if actual > mejor:
            mejor = actual
    return mejor


def racha_mas_larga_con_a_lo_sumo_k_caracteres_distintos(texto: str, k: int) -> int:
    """Devuelve la longitud de la mayor subcadena con como mucho 'k' caracteres distintos; con k <= 0 o texto vacío → 0."""
    if k <= 0:
        return 0
    mejor = 0
    for i in range(len(texto)):
        for j in range(i, len(texto)):
            distintos = []
            para = True
            for t in range(i, j + 1):
                if texto[t] not in distintos:
                    distintos.append(texto[t])
                if len(distintos) > k:
                    para = False
                    break
            if para and j - i + 1 > mejor:
                mejor = j - i + 1
    return mejor


def longitud_de_la_racha_mas_larga_de_caracteres_ordenados(texto: str) -> int:
    """Devuelve la mayor cantidad de caracteres seguidos en orden alfabético no decreciente ('abc' → 3); texto vacío → 0."""
    mejor = 0
    for i in range(len(texto)):
        actual = 1
        for j in range(i + 1, len(texto)):
            if texto[j] >= texto[j - 1]:
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def longitud_de_la_racha_mas_larga_de_palabras_con_prefijo(palabras: list[str], prefijo: str) -> int:
    """Devuelve la mayor racha de palabras consecutivas que empiezan por 'prefijo' (con prefijo vacío cuentan todas); lista vacía → 0."""
    mejor = 0
    for i in range(len(palabras)):
        actual = 0
        for j in range(i, len(palabras)):
            si_empieza = True
            if len(prefijo) > len(palabras[j]):
                si_empieza = False
            else:
                for t in range(len(prefijo)):
                    if palabras[j][t] != prefijo[t]:
                        si_empieza = False
                        break
            if si_empieza:
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def longitud_de_la_racha_mas_larga_de_palabras_palindromas(palabras: list[str]) -> int:
    """Devuelve la mayor racha de palabras consecutivas que son palíndromas (la palabra vacía cuenta); lista vacía → 0."""
    mejor = 0
    for i in range(len(palabras)):
        actual = 0
        for j in range(i, len(palabras)):
            pal = palabras[j]
            es_palindromo = True
            for t in range(len(pal) // 2):
                if pal[t] != pal[len(pal) - 1 - t]:
                    es_palindromo = False
                    break
            if es_palindromo:
                actual = actual + 1
            else:
                break
        if actual > mejor:
            mejor = actual
    return mejor


def racha_mas_larga_tras_cambiar_caracteres(texto: str, cambios: int) -> int:
    """Devuelve la mayor subcadena de un mismo carácter si se pueden cambiar hasta 'cambios' letras; texto vacío o cambios < 0 → 0."""
    if not texto or cambios < 0:
        return 0
    n = len(texto)
    mejor = 0
    for i in range(n):
        for j in range(i, n):
            cuenta_max = 0
            for k in range(n):
                cuenta_k = 0
                for t in range(i, j + 1):
                    if texto[k] == texto[t]:
                        cuenta_k = cuenta_k + 1
                if cuenta_k > cuenta_max:
                    cuenta_max = cuenta_k
            if j - i + 1 - cuenta_max <= cambios:
                if j - i + 1 > mejor:
                    mejor = j - i + 1
    return mejor


def amplitud_pila(nums: list[int]) -> int:
    """Máximo de max(pref)-min(pref) sobre todos los prefijos de la lista; 0 si está vacía."""
    if not nums:
        return 0
    mejor = 0
    for i in range(1, len(nums)):
        mx = nums[0]
        mn = nums[0]
        for j in range(1, i + 1):
            if nums[j] > mx:
                mx = nums[j]
            if nums[j] < mn:
                mn = nums[j]
        if mx - mn > mejor:
            mejor = mx - mn
    return mejor


def inversiones_ordenacion(nums: list[int]) -> int:
    """Número de pares (i,j) con i<j y nums[i] > nums[j]; 0 si la lista tiene 0 o 1 elementos."""
    if len(nums) < 2:
        return 0
    total = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] > nums[j]:
                total += 1
    return total


def celda_libre_grilla(a: list[int]) -> list[int]:
    """Para cada i, el primero a[j] < a[i] con j>i; 0 si no existe. Lista vacía -> []."""
    salida = [0] * len(a)
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            if a[j] < a[i]:
                salida[i] = a[j]
                break
    return salida


def pico_a_valle(barras: list[int]) -> int:
    """Máxima diferencia max(pref)-min(pref) hasta cada posición, sumada sobre todas las posiciones; 0 si vacía."""
    if not barras:
        return 0
    total = 0
    for i in range(len(barras)):
        mx = barras[0]
        mn = barras[0]
        for j in range(i + 1):
            if barras[j] > mx:
                mx = barras[j]
            if barras[j] < mn:
                mn = barras[j]
        total += mx - mn
    return total


def dias_minimo_unico(a: list[int]) -> int:
    """Días en que el mínimo de a[:m+i+1] cambia a un valor nuevo por primera vez; 0 si a está vacío."""
    if not a:
        return 0
    total = 0
    for i in range(len(a)):
        mn = a[0]
        for j in range(1, i + 1):
            if a[j] < mn:
                mn = a[j]
        ya_visto = False
        for k in range(i):
            mn_k = a[0]
            for l in range(1, k + 1):
                if a[l] < mn_k:
                    mn_k = a[l]
            if mn_k == mn:
                ya_visto = True
                break
        if not ya_visto:
            total += 1
    return total


def vecino_mas_frecuente(nums: list[int]) -> int:
    """Devuelve el vecino inmediato de cada elemento (mismo valor si se repite a lado y lado) que aparece más en la lista (0 si vacía)."""
    if not nums:
        return 0

    def contar(x):
        n = 0
        for item in nums:
            if item == x:
                n += 1
        return n
    mejor_valor, mejor_count = (None, -1)
    vistos = []
    for i in range(len(nums)):
        candidatos = []
        if i > 0:
            candidatos.append(nums[i - 1])
        if i < len(nums) - 1:
            candidatos.append(nums[i + 1])
        for y in candidatos:
            if y not in vistos:
                vistos.append(y)
                fy = contar(y)
                if fy > mejor_count:
                    mejor_count = fy
                    mejor_valor = y
    return mejor_valor if mejor_valor is not None else 0


def umbral_mayoria(nums: list[int]) -> int:
    """Devuelve el menor entero t tal que al menos un valor aparece t veces o más (0 si la lista es vacía)."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    mejor = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > mejor:
            mejor = c
    return mejor


def valor_umbral(nums: list[int], t: int) -> int:
    """Devuelve el valor que aparece exactamente t veces o -1 si ninguno aparece exactamente t veces."""
    for v in nums:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c == t:
            return v
    valores = []
    for v in nums:
        if v not in valores:
            valores.append(v)
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c == t:
            return v
    return -1


def suma_de_frecuencias(nums: list[int]) -> int:
    """Devuelve la suma de la frecuencia de cada valor distinto (igual al tamaño de la lista, 0 si vacía)."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    total = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        total = total + c
    return total


def producto_de_frecuencias(nums: list[int]) -> int:
    """Devuelve el producto de las frecuencias de los valores distintos (1 si la lista es vacía)."""
    if not nums:
        return 1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    prod = 1
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        prod = prod * c
    return prod


def frecuencia_bipartida(nums: list[int]) -> int:
    """Devuelve cuántos valores distintos aparecen un número impar de veces (0 si vacía)."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    n = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c % 2 == 1:
            n = n + 1
    return n


def frecuencia_cero_o_uno(nums: list[int]) -> int:
    """Devuelve cuántos valores distintos aparecen una sola vez o no aparecen (los que aparecen una vez) entre los presentes, 0 si vacía."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    n = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c == 1:
            n = n + 1
    return n


def mayor_frecuencia_distinta(nums: list[int]) -> int:
    """Devuelve el número de frecuencias distintas que hay entre los valores (0 si vacía)."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    frecuencias = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c not in frecuencias:
            frecuencias.append(c)
    return len(frecuencias)


def rango_frecuencias_absoluto(nums: list[int]) -> int:
    """Devuelve la diferencia entre la frecuencia máxima y la mínima entre valores presentes (0 si vacía o un solo valor)."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    vals = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        vals.append(c)
    mx = vals[0]
    mn = vals[0]
    for c in vals:
        if c > mx:
            mx = c
        if c < mn:
            mn = c
    return mx - mn


def valor_frecuencia_promedio(nums: list[int]) -> int:
    """Devuelve el valor cuya frecuencia está más cerca de la frecuencia media exacta; empate resuelto por el menor valor, 0 si vacía."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    media = len(nums) / len(valores)
    mejor_valor = None
    mejor_dist = None
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        d = abs(c - media)
        if mejor_dist is None or d < mejor_dist or (d == mejor_dist and v < mejor_valor):
            mejor_dist = d
            mejor_valor = v
    return mejor_valor


def frecuencia_cimera(nums: list[int]) -> int:
    """Devuelve cuántos valores tienen frecuencia estrictamente mayor que la media de frecuencias (0 si vacía)."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    media = len(nums) / len(valores)
    n = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > media:
            n = n + 1
    return n


def valor_cimero(nums: list[int]) -> int:
    """Devuelve el menor valor cuya frecuencia supera estrictamente a la media de frecuencias, o -1 si ninguno."""
    if not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    media = len(nums) / len(valores)
    cimeros = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > media:
            cimeros.append(v)
    if not cimeros:
        return -1
    minimo = cimeros[0]
    for v in cimeros:
        if v < minimo:
            minimo = v
    return minimo


def doble_frecuencia_minima(nums: list[int]) -> int:
    """Devuelve el doble de la frecuencia mínima entre valores presentes (0 si vacía)."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    mn = None
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if mn is None or c < mn:
            mn = c
    return 2 * mn


def valor_frecuencia_doble_media(nums: list[int]) -> int:
    """Devuelve el menor valor cuya frecuencia sea al menos el doble de la media de frecuencias, o -1 si no hay ninguno."""
    if not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    media = len(nums) / len(valores)
    candidatos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c >= 2 * media:
            candidatos.append(v)
    if not candidatos:
        return -1
    minimo = candidatos[0]
    for v in candidatos:
        if v < minimo:
            minimo = v
    return minimo


def frecuencia_mediana(nums: list[int]) -> int:
    """Devuelve la mediana (media de las dos centrales si el número de valores es par) de las frecuencias de los valores distintos (0 si vacía)."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    vals = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        vals.append(c)
    for i in range(len(vals) - 1):
        for j in range(len(vals) - 1, i, -1):
            if vals[j] < vals[j - 1]:
                vals[j - 1], vals[j] = (vals[j], vals[j - 1])
    n = len(vals)
    if n % 2:
        return vals[n // 2]
    return (vals[n // 2 - 1] + vals[n // 2]) / 2


def valor_frecuencia_mediana(nums: list[int]) -> int:
    """Devuelve el menor valor cuya frecuencia sea la mediana de las frecuencias, o -1 si hay dos medias y ninguna coincide con el valor mínimo de ambas."""
    if not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    pares = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        pares.append((v, c))
    vals = []
    for p in pares:
        vals.append(p[1])
    for i in range(len(vals) - 1):
        for j in range(len(vals) - 1, i, -1):
            if vals[j] < vals[j - 1]:
                vals[j - 1], vals[j] = (vals[j], vals[j - 1])
    n = len(vals)
    if n % 2:
        med = vals[n // 2]
    else:
        if vals[n // 2 - 1] != vals[n // 2]:
            return -1
        med = vals[n // 2]
    mejor = None
    for v, c in pares:
        if c == med:
            if mejor is None or v < mejor:
                mejor = v
    return mejor


def frecuencia_de_modas(nums: list[int]) -> int:
    """Devuelve la frecuencia de los modos (la máxima frecuencia), 0 si la lista es vacía."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    mx = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > mx:
            mx = c
    return mx


def valores_con_frecuencia_distinta(nums: list[int], k: int) -> int:
    """Devuelve cuántos valores distintos aparecen exactamente k veces (0 si k es negativo o no hay ninguno)."""
    if k < 1:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    n = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c == k:
            n = n + 1
    return n


def frecuencia_moda_ordenada(nums: list[int]) -> int:
    """Devuelve la frecuencia del valor ordenado por valor ascendente que tenga la máxima frecuencia; si hay empate de frecuencia, la del menor valor."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    mejor_valor = None
    mejor_frec = -1
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > mejor_frec:
            mejor_frec = c
            mejor_valor = v
    return mejor_frec


def menor_valor_repetido(nums: list[int]) -> int:
    """Devuelve el menor valor que aparece más de una vez, o -1 si no hay repetidos."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    repetidos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > 1:
            repetidos.append(v)
    if not repetidos:
        return -1
    minimo = repetidos[0]
    for v in repetidos:
        if v < minimo:
            minimo = v
    return minimo


def mayor_valor_repetido(nums: list[int]) -> int:
    """Devuelve el mayor valor que aparece más de una vez, o -1 si no hay repetidos."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    repetidos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > 1:
            repetidos.append(v)
    if not repetidos:
        return -1
    mayor = repetidos[0]
    for v in repetidos:
        if v > mayor:
            mayor = v
    return mayor


def frecuencia_minima_positiva(nums: list[int]) -> int:
    """Devuelve la frecuencia mínima entre valores presentes (igual o mayor que 1), 0 si la lista es vacía."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    mn = None
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if mn is None or c < mn:
            mn = c
    return mn


def suma_valores_frecuencia_par(nums: list[int]) -> int:
    """Devuelve la suma de los valores cuya frecuencia es par (0 si ninguno o lista vacía)."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    total = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c % 2 == 0:
            total = total + v
    return total


def suma_valores_frecuencia_impar(nums: list[int]) -> int:
    """Devuelve la suma de los valores cuya frecuencia es impar (0 si ninguno o lista vacía)."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    total = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c % 2 == 1:
            total = total + v
    return total


def valor_frecuencia_distinta_exacta(nums: list[int], k: int) -> int:
    """Devuelve el menor valor que aparece exactamente k veces, o -1 si ninguno (incluye k cero que da -1 salvo vacía que también -1)."""
    if k < 1:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    candidatos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c == k:
            candidatos.append(v)
    if not candidatos:
        return -1
    minimo = candidatos[0]
    for v in candidatos:
        if v < minimo:
            minimo = v
    return minimo


def frecuencia_distinta_total(nums: list[int]) -> int:
    """Devuelve la suma de las frecuencias de los valores cuya frecuencia es mayor que 1 (0 si vacía o sin repetidos)."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    total = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > 1:
            total = total + c
    return total


def valor_frecuencia_mayor_que_k(nums: list[int], k: int) -> int:
    """Devuelve el menor valor cuya frecuencia sea mayor que k, o -1 si no hay ninguno (incluido k negativo que siempre da el menor valor presente)."""
    if not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    candidatos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > k:
            candidatos.append(v)
    if not candidatos:
        return -1
    minimo = candidatos[0]
    for v in candidatos:
        if v < minimo:
            minimo = v
    return minimo


def frecuencia_menor_que_k(nums: list[int], k: int) -> int:
    """Devuelve cuántos valores distintos aparecen menos de k veces (0 si k es menor o igual a 1 o lista vacía)."""
    if k <= 1 or not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    n = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c < k:
            n = n + 1
    return n


def valor_frecuencia_menor_que_k(nums: list[int], k: int) -> int:
    """Devuelve el menor valor cuya frecuencia sea menor que k, o -1 si no hay ninguno."""
    if k <= 1 or not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    candidatos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c < k:
            candidatos.append(v)
    if not candidatos:
        return -1
    minimo = candidatos[0]
    for v in candidatos:
        if v < minimo:
            minimo = v
    return minimo


def frecuencia_superior(nums: list[int], k: int) -> int:
    """Devuelve cuántos valores distintos aparecen estrictamente más de k veces (0 si k es mayor o igual a la frecuencia máxima o lista vacía)."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    n = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > k:
            n = n + 1
    return n


def valor_frecuencia_superior(nums: list[int], k: int) -> int:
    """Devuelve el menor valor cuya frecuencia sea estrictamente mayor que k, o -1 si no hay ninguno."""
    if not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    candidatos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c > k:
            candidatos.append(v)
    if not candidatos:
        return -1
    minimo = candidatos[0]
    for v in candidatos:
        if v < minimo:
            minimo = v
    return minimo


def frecuencia_inferior(nums: list[int], k: int) -> int:
    """Devuelve cuántos valores distintos aparecen estrictamente menos de k veces (0 si k es menor o igual a 1 o lista vacía)."""
    if k <= 1 or not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    n = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c < k:
            n = n + 1
    return n


def valor_frecuencia_inferior(nums: list[int], k: int) -> int:
    """Devuelve el menor valor cuya frecuencia sea estrictamente menor que k, o -1 si no hay ninguno."""
    if k <= 1 or not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    candidatos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c < k:
            candidatos.append(v)
    if not candidatos:
        return -1
    minimo = candidatos[0]
    for v in candidatos:
        if v < minimo:
            minimo = v
    return minimo


def frecuencia_exacta_k(nums: list[int], k: int) -> int:
    """Devuelve cuántos valores distintos aparecen exactamente k veces (0 si k es menor o igual a 0 o lista vacía)."""
    if k < 1:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    n = 0
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c == k:
            n = n + 1
    return n


def valor_frecuencia_exacta_k(nums: list[int], k: int) -> int:
    """Devuelve el menor valor que aparece exactamente k veces, o -1 si ninguno (k menor o igual a 0 siempre da -1)."""
    if k < 1 or not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    candidatos = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c == k:
            candidatos.append(v)
    if not candidatos:
        return -1
    minimo = candidatos[0]
    for v in candidatos:
        if v < minimo:
            minimo = v
    return minimo


def valor_frecuencia_par(nums: list[int]) -> int:
    """Devuelve el valor cuya frecuencia es par y mínima entre ellos, o -1 si no hay ninguno con frecuencia par."""
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    minimo = None
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c % 2 == 0:
            if minimo is None or v < minimo:
                minimo = v
    if minimo is None:
        return -1
    return minimo


def valor_frecuencia_distinta(nums: list[int], k: int) -> int:
    """Devuelve el valor cuyo conteo aparece exactamente en k frecuencias distintas... no, devuelve el valor con la k-ésima frecuencia más alta, o -1 si no existe."""
    if k < 1:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    pares = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        pares.append((c, v))
    ordenado = []
    for par in pares:
        ordenado.append(par)
    for i in range(len(ordenado) - 1):
        for j in range(len(ordenado) - 1, i, -1):
            a = ordenado[j - 1]
            b = ordenado[j]
            if a[0] < b[0] or (a[0] == b[0] and a[1] > b[1]):
                ordenado[j - 1] = b
                ordenado[j] = a
    if k > len(ordenado):
        return -1
    return ordenado[k - 1][1]


def valor_k_esima_moda(nums: list[int], k: int) -> int:
    """Devuelve el valor con la k-ésima frecuencia más alta ordenado por frecuencia descendente y luego valor ascendente, o -1 si k no existe."""
    if k < 1 or not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    pares = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        pares.append((c, v))
    for i in range(len(pares) - 1):
        for j in range(len(pares) - 1, i, -1):
            a = pares[j - 1]
            b = pares[j]
            if a[0] < b[0] or (a[0] == b[0] and a[1] > b[1]):
                pares[j - 1] = b
                pares[j] = a
    if k > len(pares):
        return -1
    return pares[k - 1][1]


def valor_frecuencia_minima(nums: list[int]) -> int:
    """Devuelve el menor valor cuya frecuencia sea la mínima entre valores presentes (si la lista es vacía devuelve 0)."""
    if not nums:
        return 0
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    mn = None
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if mn is None or c < mn:
            mn = c
    menor = None
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        if c == mn:
            if menor is None or v < menor:
                menor = v
    if menor is None:
        return -1
    return menor


def valor_frecuencia_maxima_menor(nums: list[int]) -> int:
    """Devuelve el menor valor cuya frecuencia sea la máxima entre los que no son el valor con frecuencia global máxima... devuelve el segundo valor por frecuencia; si no hay segundo devuelve -1."""
    if not nums:
        return -1
    valores = []
    for x in nums:
        if x not in valores:
            valores.append(x)
    pares = []
    for v in valores:
        c = 0
        for x in nums:
            if x == v:
                c += 1
        pares.append((c, v))
    for i in range(len(pares) - 1):
        for j in range(len(pares) - 1, i, -1):
            a = pares[j - 1]
            b = pares[j]
            if a[0] < b[0] or (a[0] == b[0] and a[1] > b[1]):
                pares[j - 1] = b
                pares[j] = a
    if len(pares) < 2:
        return -1
    return pares[1][1]


def frecuencia_maxima_lista(l: list[int]) -> int:
    """Devuelve la frecuencia máxima entre todos los enteros; 0 si la lista está vacía."""
    if not l:
        return 0
    mejor = 0
    for i in range(len(l)):
        if l.count(l[i]) > mejor:
            mejor = l.count(l[i])
    return mejor


def frecuencia_minima_no_repetida(l: list[int]) -> int:
    """Devuelve la frecuencia de los enteros que aparecen una vez, su mínimo; 0 si ninguno aparece una vez o la lista es vacía."""
    simples = []
    for i in range(len(l)):
        if l[i] not in simples and l.count(l[i]) == 1:
            simples.append(l[i])
    if not simples:
        return 0
    mejor = l.count(simples[0])
    for x in simples:
        if l.count(x) < mejor:
            mejor = l.count(x)
    return mejor


def suma_frecuencias_pares(l: list[int]) -> int:
    """Devuelve la suma de las frecuencias de los enteros que tienen frecuencia par; 0 si ninguno o lista vacía."""
    distintos = []
    for i in range(len(l)):
        if l[i] not in distintos:
            distintos.append(l[i])
    total = 0
    for x in distintos:
        if l.count(x) % 2 == 0:
            total += l.count(x)
    return total


def producto_frecuencias(l: list[int]) -> int:
    """Devuelve el producto de las frecuencias de los enteros distintos; 1 si la lista está vacía."""
    distintos = []
    for i in range(len(l)):
        if l[i] not in distintos:
            distintos.append(l[i])
    p = 1
    for x in distintos:
        p = p * l.count(x)
    return p


def mas_frecuente_antes_de_umbral(l: list[int], umbral: int) -> int:
    """Devuelve el entero más frecuente con valor menor que umbral; 0 si ninguno o lista vacía."""
    filtrados = []
    for i in range(len(l)):
        if l[i] < umbral:
            filtrados.append(l[i])
    distintos = []
    for i in range(len(filtrados)):
        if filtrados[i] not in distintos:
            distintos.append(filtrados[i])
    if not distintos:
        return 0
    mejor = distintos[0]
    for x in distintos:
        if (filtrados.count(x), x) > (filtrados.count(mejor), mejor):
            mejor = x
    return mejor


def mas_frecuente_despues_de_umbral(l: list[int], umbral: int) -> int:
    """Devuelve el entero más frecuente con valor mayor que umbral; 0 si ninguno o lista vacía."""
    filtrados = []
    for i in range(len(l)):
        if l[i] > umbral:
            filtrados.append(l[i])
    distintos = []
    for i in range(len(filtrados)):
        if filtrados[i] not in distintos:
            distintos.append(filtrados[i])
    if not distintos:
        return 0
    mejor = distintos[0]
    for x in distintos:
        if (filtrados.count(x), x) > (filtrados.count(mejor), mejor):
            mejor = x
    return mejor


def enteros_frecuencia_empate_top(l: list[int]) -> int:
    """Devuelve el entero de mayor frecuencia alfabéticamente (numéricamente menor); 0 si lista vacía."""
    if not l:
        return 0
    distintos = []
    for i in range(len(l)):
        if l[i] not in distintos:
            distintos.append(l[i])
    m = l.count(distintos[0])
    for x in distintos:
        if l.count(x) > m:
            m = l.count(x)
    sal = 0
    primera = True
    for x in distintos:
        if l.count(x) == m:
            if primera or x < sal:
                sal = x
                primera = False
    return sal


def enteros_frecuencia_empate_bottom(l: list[int]) -> int:
    """Devuelve el entero de menor frecuencia alfabéticamente (numéricamente menor); 0 si lista vacía."""
    if not l:
        return 0
    distintos = []
    for i in range(len(l)):
        if l[i] not in distintos:
            distintos.append(l[i])
    m = l.count(distintos[0])
    for x in distintos:
        if l.count(x) < m:
            m = l.count(x)
    sal = 0
    primera = True
    for x in distintos:
        if l.count(x) == m:
            if primera or x < sal:
                sal = x
                primera = False
    return sal


def rango_max_distintos(l: list[int]) -> int:
    """Devuelve la cantidad máxima de enteros distintos en cualquier sublista; igual a la cantidad total de distintos si la lista no es vacía, 0 si lo es."""
    if not l:
        return 0
    distintos = []
    for i in range(len(l)):
        if l[i] not in distintos:
            distintos.append(l[i])
    return len(distintos)


def cantidad_distintos_inferior(l: list[int], n: int) -> int:
    """Devuelve cuántos enteros distintos tienen frecuencia menor o igual a n; si n no es positiva, todos los distintos."""
    distintos = []
    for i in range(len(l)):
        if l[i] not in distintos:
            distintos.append(l[i])
    if n < 0:
        return len(distintos)
    cuantos = 0
    for x in distintos:
        if l.count(x) <= n:
            cuantos += 1
    return cuantos


def agrupar_por_anagrama_ordenado(palabras: list[str]) -> dict[str, list[str]]:
    """Devuelve grupos cuya clave son las letras minúsculas ordenadas de cada palabra; la entrada vacía da dict vacío y '' agrupa las palabras vacías."""
    res: dict[str, list[str]] = {}
    for w in palabras:
        letras = []
        for c in w.lower():
            letras.append(c)
        letras.sort()
        clave = ''
        for c in letras:
            clave = clave + c
        if clave not in res:
            res[clave] = []
        res[clave].append(w)
    return res


def agrupar_por_patron_de_repeticion(palabras: list[str]) -> dict[str, list[str]]:
    """Devuelve grupos cuya clave numera por orden de primera aparición los caracteres distintos de la palabra en minúsculas separados por '.'; la palabra vacía da clave '' y la entrada vacía da dict vacío."""
    res: dict[str, list[str]] = {}
    for w in palabras:
        vistos = []
        partes = ''
        for c in w.lower():
            if c not in vistos:
                vistos.append(c)
            numero = vistos.index(c)
            if partes != '':
                partes = partes + '.'
            partes = partes + str(numero)
        if partes not in res:
            res[partes] = []
        res[partes].append(w)
    return res


def agrupar_por_borde_prefijo_sufijo_maximo(palabras: list[str]) -> dict[int, list[str]]:
    """Devuelve grupos por la longitud del borde propio más largo (prefijo igual a sufijo, tal cual); palabras de longitud menor que 2 dan 0 y la entrada vacía da dict vacío."""
    res: dict[int, list[str]] = {}
    for w in palabras:
        n = len(w)
        clave = 0
        if n > 1:
            for largo in range(n - 1, 0, -1):
                igual = True
                for i in range(largo):
                    if w[i] != w[n - largo + i]:
                        igual = False
                        break
                if igual:
                    clave = largo
                    break
        if clave not in res:
            res[clave] = []
        res[clave].append(w)
    return res


def agrupar_por_longitud_permitida(palabras: list[str], permitidas: list[int]) -> dict[str, list[str]]:
    """Devuelve {'permitida': [...], 'no_permitida': [...]} según si la longitud de cada palabra está en permitidas; la entrada vacía da ambas listas vacías."""
    res: dict[str, list[str]] = {'permitida': [], 'no_permitida': []}
    for w in palabras:
        if len(w) in permitidas:
            res['permitida'].append(w)
        else:
            res['no_permitida'].append(w)
    return res


def agrupar_por_primeras_k_letras_ordenadas(palabras: list[str], k: int) -> dict[str, list[str]]:
    """Devuelve grupos cuya clave son los primeros k caracteres en minúsculas ordenados ('' si k<=0; toda la palabra si es más corta que k); la entrada vacía da dict vacío."""
    res: dict[str, list[str]] = {}
    for w in palabras:
        if k <= 0:
            clave = ''
        else:
            trozo = ''
            for i in range(min(k, len(w))):
                trozo = trozo + w[i]
            letras = []
            for c in trozo.lower():
                letras.append(c)
            letras.sort()
            clave = ''
            for c in letras:
                clave = clave + c
        if clave not in res:
            res[clave] = []
        res[clave].append(w)
    return res


def agrupar_por_ultimas_k_letras_ordenadas(palabras: list[str], k: int) -> dict[str, list[str]]:
    """Devuelve grupos cuya clave son los últimos k caracteres en minúsculas ordenados ('' si k<=0; toda la palabra si es más corta que k); la entrada vacía da dict vacío."""
    res: dict[str, list[str]] = {}
    for w in palabras:
        if k <= 0:
            clave = ''
        else:
            n = len(w)
            inicio = n - k
            if inicio < 0:
                inicio = 0
            trozo = ''
            for i in range(inicio, n):
                trozo = trozo + w[i]
            letras = []
            for c in trozo.lower():
                letras.append(c)
            letras.sort()
            clave = ''
            for c in letras:
                clave = clave + c
        if clave not in res:
            res[clave] = []
        res[clave].append(w)
    return res


def agrupar_por_letras_unicas_ordenadas(palabras: list[str]) -> dict[str, list[str]]:
    """Devuelve grupos cuya clave son las letras minúsculas distintas de cada palabra, ordenadas y sin repetir ('' si no tiene letras); la entrada vacía da dict vacío."""
    res: dict[str, list[str]] = {}
    for w in palabras:
        clave = ''.join(sorted({c.lower() for c in w if c.isalpha()}))
        res.setdefault(clave, []).append(w)
    return res


def comun_mas_cercano_a_objetivo(a: list[int], b: list[int], objetivo: int) -> int:
    """Devuelve el valor común más cercano a 'objetivo' (el menor en empate), o 0 si no hay comunes."""
    comunes = []
    for valor in a:
        if valor in b and valor not in comunes:
            comunes.append(valor)
    if not comunes:
        return 0
    mejor = comunes[0]
    for valor in comunes:
        if abs(valor - objetivo) < abs(mejor - objetivo):
            mejor = valor
        elif abs(valor - objetivo) == abs(mejor - objetivo) and valor < mejor:
            mejor = valor
    return mejor


def cantidad_comunes_menores_que(a: list[int], b: list[int], limite: int) -> int:
    """Devuelve cuántos valores comunes distintos son menores que 'limite'; 0 si no hay comunes o ninguno encaja."""
    comunes = []
    for valor in a:
        if valor in b and valor not in comunes:
            comunes.append(valor)
    total = 0
    for valor in comunes:
        if valor < limite:
            total += 1
    return total


def minimo_comun_mayor_que(a: list[int], b: list[int], umbral: int) -> int:
    """Devuelve el menor valor común estrictamente mayor que 'umbral', o 0 si no existe."""
    comunes = []
    for valor in a:
        if valor in b and valor not in comunes:
            comunes.append(valor)
    candidatos = []
    for valor in comunes:
        if valor > umbral:
            candidatos.append(valor)
    if not candidatos:
        return 0
    menor = candidatos[0]
    for valor in candidatos:
        if valor < menor:
            menor = valor
    return menor


def proporcion_comunes_sobre_union(a: list[str], b: list[str]) -> float:
    """Devuelve la fracción de valores únicos de la unión que están en ambas listas (0.0 a 1.0); 0.0 si la unión está vacía."""
    union = []
    for palabra in a:
        if palabra not in union:
            union.append(palabra)
    for palabra in b:
        if palabra not in union:
            union.append(palabra)
    if not union:
        return 0.0
    comunes = []
    for palabra in a:
        if palabra in b and palabra not in comunes:
            comunes.append(palabra)
    return len(comunes) / len(union)


def menor_distancia_entre_valores(a: list[int], b: list[int]) -> int:
    """Devuelve la menor diferencia absoluta entre un valor de 'a' y otro de 'b'; 0 si alguna lista está vacía."""
    if not a or not b:
        return 0
    menor = abs(a[0] - b[0])
    for valor_a in a:
        for valor_b in b:
            diferencia = abs(valor_a - valor_b)
            if diferencia < menor:
                menor = diferencia
    return menor


def comunes_multiplos_de(a: list[int], b: list[int], divisor: int) -> list[int]:
    """Devuelve los valores comunes que son múltiplos de 'divisor', ordenados; vacía si no hay o 'divisor' es 0."""
    if divisor == 0:
        return []
    comunes = []
    for valor in a:
        if valor in b and valor not in comunes:
            comunes.append(valor)
    multiplos = []
    for valor in comunes:
        if valor % divisor == 0:
            multiplos.append(valor)
    return sorted(multiplos)


def comunes_que_empiezan_por(a: list[str], b: list[str], prefijo: str) -> list[str]:
    """Devuelve las palabras comunes que empiezan por 'prefijo', sin repetir y ordenadas; vacía si no hay ninguna."""
    comunes = []
    for palabra in a:
        if palabra in b and palabra not in comunes:
            comunes.append(palabra)
    resultado = []
    for palabra in comunes:
        if palabra.startswith(prefijo):
            resultado.append(palabra)
    return sorted(resultado)


def union_ordenada_por_longitud(a: list[str], b: list[str]) -> list[str]:
    """Devuelve la unión sin repetir ordenada por longitud y, en empate, alfabéticamente; vacía si ambas están vacías."""
    union = []
    for palabra in a:
        if palabra not in union:
            union.append(palabra)
    for palabra in b:
        if palabra not in union:
            union.append(palabra)
    return sorted(union, key=lambda palabra: (len(palabra), palabra))


def valores_absolutos_comunes(a: list[int], b: list[int]) -> list[int]:
    """Devuelve ordenados los valores absolutos que aparecen (con cualquier signo) en ambas listas; vacía si no hay."""
    absolutos_a = []
    for valor in a:
        if abs(valor) not in absolutos_a:
            absolutos_a.append(abs(valor))
    absolutos_b = []
    for valor in b:
        if abs(valor) not in absolutos_b:
            absolutos_b.append(abs(valor))
    resultado = []
    for valor in absolutos_a:
        if valor in absolutos_b and valor not in resultado:
            resultado.append(valor)
    return sorted(resultado)


def comunes_tras_normalizar_texto(a: list[str], b: list[str]) -> list[str]:
    """Devuelve las palabras comunes tras quitar espacios extremos y pasar a minúsculas, sin repetir y ordenadas; vacía si no hay."""
    normalizadas_a = []
    for palabra in a:
        normalizada = palabra.strip().lower()
        if normalizada not in normalizadas_a:
            normalizadas_a.append(normalizada)
    normalizadas_b = []
    for palabra in b:
        normalizada = palabra.strip().lower()
        if normalizada not in normalizadas_b:
            normalizadas_b.append(normalizada)
    resultado = []
    for palabra in normalizadas_a:
        if palabra in normalizadas_b:
            resultado.append(palabra)
    return sorted(resultado)


def union_con_comunes_al_inicio(a: list[int], b: list[int]) -> list[int]:
    """Devuelve la unión sin repetir con los comunes primero y luego los exclusivos, cada grupo ordenado; vacía si ambas están vacías."""
    comunes = []
    for valor in a:
        if valor in b and valor not in comunes:
            comunes.append(valor)
    solo_a = []
    for valor in a:
        if valor not in b and valor not in solo_a:
            solo_a.append(valor)
    solo_b = []
    for valor in b:
        if valor not in a and valor not in solo_b:
            solo_b.append(valor)
    return sorted(comunes) + sorted(solo_a) + sorted(solo_b)


def comunes_que_aparecen_en_texto(a: list[str], b: list[str], texto: str) -> list[str]:
    """Devuelve las palabras comunes que aparecen como subcadena en 'texto', sin repetir y ordenadas; vacía si no hay ninguna."""
    comunes = []
    for palabra in a:
        if palabra in b and palabra not in comunes:
            comunes.append(palabra)
    resultado = []
    for palabra in comunes:
        if palabra in texto:
            resultado.append(palabra)
    return sorted(resultado)


def amplitud_de_los_comunes(a: list[int], b: list[int]) -> int:
    """Devuelve la diferencia entre el mayor y el menor valor común; 0 si no hay comunes o solo hay uno."""
    comunes = []
    for valor in a:
        if valor in b and valor not in comunes:
            comunes.append(valor)
    if len(comunes) < 2:
        return 0
    menor = comunes[0]
    mayor = comunes[0]
    for valor in comunes:
        if valor < menor:
            menor = valor
        if valor > mayor:
            mayor = valor
    return mayor - menor
