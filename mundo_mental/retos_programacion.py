'''Retos concretos de programacion. Cada reto: tema -> (nombre, enunciado, pruebas).
Las pruebas (assert) se ejecutan despues del codigo de Tierra con el Verificador.
El tema es la ultima parte del id, por ejemplo programacion.nivel1.variables -> variables.
'''

RETOS = {
    'variables': ('intercambiar', 'una funcion intercambiar(a, b) que devuelva la tupla (b, a).',
                  '''assert intercambiar(1, 2) == (2, 1)
assert intercambiar('x', 'y') == ('y', 'x')'''),
    'tipos_de_datos': ('nombre_tipo', 'una funcion nombre_tipo(x) que devuelva entero, decimal, texto u otro segun el tipo (un booleano cuenta como otro).',
                       '''assert nombre_tipo(3) == 'entero'
assert nombre_tipo(2.5) == 'decimal'
assert nombre_tipo('a') == 'texto'
assert nombre_tipo(True) == 'otro'
assert nombre_tipo(None) == 'otro’'.replace('’', '')'''),
    'operadores': ('es_par_y_positivo', 'una funcion es_par_y_positivo(n) que devuelva True solo si n es par y mayor que cero.',
                   '''assert es_par_y_positivo(4) is True
assert es_par_y_positivo(-2) is False
assert es_par_y_positivo(3) is False
assert es_par_y_positivo(0) is False'''),
    'condicionales': ('clasificar_edad', 'una funcion clasificar_edad(e): menos de 13 es nino, de 13 a 17 adolescente, de 18 a 64 adulto, 65 o mas mayor.',
                      '''assert clasificar_edad(12) == 'nino'
assert clasificar_edad(13) == 'adolescente'
assert clasificar_edad(17) == 'adolescente'
assert clasificar_edad(18) == 'adulto'
assert clasificar_edad(64) == 'adulto'
assert clasificar_edad(65) == 'mayor’'.replace('’', '')'''),
    'bucles_for': ('suma_hasta', 'una funcion suma_hasta(n) que devuelva la suma de los enteros de 1 a n (0 si n es 0), usando un bucle for.',
                   '''assert suma_hasta(4) == 10
assert suma_hasta(0) == 0
assert suma_hasta(100) == 5050'''),
    'bucles_while': ('contar_digitos', 'una funcion contar_digitos(n) para enteros no negativos, usando un bucle while (el cero tiene 1 digito).',
                     '''assert contar_digitos(0) == 1
assert contar_digitos(7) == 1
assert contar_digitos(12345) == 5'''),
    'funciones_simples': ('area_triangulo', 'una funcion area_triangulo(base, altura) que devuelva base por altura entre 2.',
                          '''assert area_triangulo(4, 3) == 6
assert area_triangulo(10, 0) == 0'''),
    'casos_limite': ('maximo_o_none', 'una funcion maximo_o_none(lista) que devuelva el mayor elemento, o None si la lista esta vacia.',
                     '''assert maximo_o_none([]) is None
assert maximo_o_none([3, 9, 2]) == 9
assert maximo_o_none([-5, -2]) == -2'''),
    'cadenas': ('es_palindromo', 'una funcion es_palindromo(texto) que ignore mayusculas y espacios (el texto vacio es palindromo).',
                '''assert es_palindromo('Anita lava la tina') is True
assert es_palindromo('hola') is False
assert es_palindromo('') is True'''),
    'listas': ('sin_duplicados', 'una funcion sin_duplicados(lista) que devuelva una lista nueva sin repetidos y conservando el orden de la primera aparicion.',
               '''assert sin_duplicados([3, 1, 3, 2, 1]) == [3, 1, 2]
assert sin_duplicados([]) == []'''),
    'tuplas': ('minimo_y_maximo', 'una funcion minimo_y_maximo(lista) que devuelva la tupla (minimo, maximo).',
               '''assert minimo_y_maximo([4, 2, 9]) == (2, 9)
assert minimo_y_maximo([5]) == (5, 5)'''),
    'diccionarios': ('contar_palabras', 'una funcion contar_palabras(texto) que devuelva un diccionario palabra -> veces, en minusculas, separando por espacios.',
                     '''assert contar_palabras('a b A') == {'a': 2, 'b': 1}
assert contar_palabras('') == {}'''),
    'conjuntos': ('comunes_ordenados', 'una funcion comunes_ordenados(a, b) que devuelva la lista ordenada de elementos presentes en ambas listas, sin repetir.',
                  '''assert comunes_ordenados([3, 1, 2], [2, 3, 4]) == [2, 3]
assert comunes_ordenados([1, 1], [1]) == [1]
assert comunes_ordenados([], [1]) == []'''),
    'comprensiones': ('cuadrados_pares', 'una funcion cuadrados_pares(n) que devuelva, con una comprension, la lista de i*i para los i pares de range(n).',
                      '''assert cuadrados_pares(7) == [0, 4, 16, 36]
assert cuadrados_pares(0) == []'''),
    'slicing': ('ultimos', 'una funcion ultimos(lista, n) que devuelva los ultimos n elementos (lista vacia si n es 0, toda la lista si n es mayor que su largo).',
                '''assert ultimos([1, 2, 3], 2) == [2, 3]
assert ultimos([1, 2, 3], 0) == []
assert ultimos([1], 5) == [1]'''),
    'ordenar_con_key': ('ordenar_por_longitud', 'una funcion ordenar_por_longitud(palabras) que ordene por longitud y, a igual longitud, alfabeticamente.',
                        '''assert ordenar_por_longitud(['pera', 'fe', 'sol', 'a']) == ['a', 'fe', 'sol', 'pera']
assert ordenar_por_longitud([]) == []'''),
    'funciones_con_argumentos': ('saludar', 'una funcion saludar(nombre, saludo=Hola) (el valor por defecto es el texto Hola) que devuelva por ejemplo Hola, Ana!',
                                 '''assert saludar('Ana') == 'Hola, Ana!'
assert saludar('Luis', 'Buenas') == 'Buenas, Luis!’'.replace('’', '')'''),
    'retorno_multiple': ('cociente_y_resto', 'una funcion cociente_y_resto(a, b) que devuelva la tupla (a//b, a%b), o None si b es 0.',
                         '''assert cociente_y_resto(17, 5) == (3, 2)
assert cociente_y_resto(4, 0) is None'''),
    'excepciones': ('a_entero', 'una funcion a_entero(texto) que devuelva el entero o None si no se puede convertir, usando try/except.',
                    '''assert a_entero('42') == 42
assert a_entero('abc') is None
assert a_entero('') is None'''),
    'recursion_basica': ('factorial', 'una funcion recursiva factorial(n).',
                         '''assert factorial(0) == 1
assert factorial(5) == 120
assert factorial(10) == 3628800'''),
    'funciones_de_orden_superior': ('aplicar_dos_veces', 'una funcion aplicar_dos_veces(f, x) que devuelva f(f(x)).',
                                    '''assert aplicar_dos_veces(lambda a: a + 3, 1) == 7
assert aplicar_dos_veces(lambda s: s + '!', 'hi') == 'hi!!’'.replace('’', '')'''),
    'copias_y_referencias': ('agregar_sin_modificar', 'una funcion agregar_sin_modificar(lista, x) que devuelva una lista nueva con x al final sin modificar la original.',
                             '''o = [1, 2]
r = agregar_sin_modificar(o, 3)
assert o == [1, 2]
assert r == [1, 2, 3]'''),
    'json_y_csv': ('suma_desde_json', 'una funcion suma_desde_json(texto) que reciba un texto JSON con una lista de numeros y devuelva su suma (usa import json).',
                   '''assert suma_desde_json('[1, 2, 3.5]') == 6.5
assert suma_desde_json('[]') == 0'''),
    'clases_y_objetos': ('Contador', 'una clase Contador con atributo valor que empieza en 0 y un metodo sumar(n=1) que aumenta valor en n.',
                         '''c = Contador()
c.sumar()
c.sumar(5)
assert c.valor == 6'''),
    'herencia': ('Perro', 'una clase Animal con metodo hablar() que devuelva tres puntos, y una clase Perro que herede de Animal y cuyo hablar() devuelva guau.',
                 '''assert Animal().hablar() == '...'
assert Perro().hablar() == 'guau'
assert isinstance(Perro(), Animal)'''),
    'dataclasses': ('Punto', 'una dataclass Punto con campos x e y (usa from dataclasses import dataclass).',
                    '''assert Punto(1, 2) == Punto(1, 2)
assert Punto(1, 2).x == 1
assert Punto(1, 2) != Punto(2, 1)'''),
    'expresiones_regulares': ('extraer_numeros', 'una funcion extraer_numeros(texto) que devuelva la lista de enteros que aparecen en el texto, usando el modulo re.',
                              '''assert extraer_numeros('tengo 3 gatos y 12 peces') == [3, 12]
assert extraer_numeros('nada') == []'''),
    'fechas_y_horas': ('dias_entre', 'una funcion dias_entre(a, b) con fechas en formato AAAA-MM-DD que devuelva la diferencia absoluta en dias (usa datetime).',
                       '''assert dias_entre('2024-01-01', '2024-03-01') == 60
assert dias_entre('2024-03-01', '2024-01-01') == 60
assert dias_entre('2024-05-05', '2024-05-05') == 0'''),
    'generadores': ('pares_hasta', 'un generador pares_hasta(n) que produzca con yield los pares de 0 a n inclusive.',
                    '''assert list(pares_hasta(7)) == [0, 2, 4, 6]
assert list(pares_hasta(0)) == [0]'''),
    'ordenacion_burbuja': ('burbuja', 'una funcion burbuja(lista) que devuelva una lista nueva ordenada de menor a mayor con el metodo de la burbuja, sin usar sorted ni sort, y sin modificar la original.',
                           '''o = [5, 2, 9, 1]
assert burbuja(o) == [1, 2, 5, 9]
assert o == [5, 2, 9, 1]
assert burbuja([]) == []
assert burbuja([3, 3, 1]) == [1, 3, 3]'''),
    'busqueda_lineal_y_binaria': ('busqueda_binaria', 'una funcion busqueda_binaria(lista_ordenada, x) que devuelva el indice de x o -1.',
                                  '''assert busqueda_binaria([1, 3, 5, 7], 5) == 2
assert busqueda_binaria([1, 3, 5, 7], 4) == -1
assert busqueda_binaria([], 1) == -1'''),
    'pilas': ('parentesis_balanceados', 'una funcion parentesis_balanceados(texto) que use una pila y compruebe los pares (), [] y {} (el texto vacio es valido).',
              '''assert parentesis_balanceados('([]{})') is True
assert parentesis_balanceados('(]') is False
assert parentesis_balanceados('((') is False
assert parentesis_balanceados('') is True'''),
    'programacion_dinamica': ('fibonacci', 'una funcion fibonacci(n) eficiente (sin recursion ingenua): fibonacci(0)=0, fibonacci(1)=1.',
                              '''assert fibonacci(0) == 0
assert fibonacci(1) == 1
assert fibonacci(10) == 55
assert fibonacci(50) == 12586269025'''),
    'backtracking': ('contar_subconjuntos', 'una funcion contar_subconjuntos(lista, objetivo) que cuente los subconjuntos (por posicion, incluido el vacio) cuya suma es objetivo.',
                     '''assert contar_subconjuntos([1, 2, 3], 3) == 2
assert contar_subconjuntos([1, 1, 1], 2) == 3
assert contar_subconjuntos([], 0) == 1'''),
    'bfs': ('camino_mas_corto', 'una funcion camino_mas_corto(grafo, a, b) con un grafo como diccionario nodo -> lista de vecinos, que devuelva el numero de aristas del camino mas corto o -1 si no hay camino (usa BFS).',
            '''g = {'a': ['b', 'c'], 'b': ['d'], 'c': ['d'], 'd': []}
assert camino_mas_corto(g, 'a', 'd') == 2
assert camino_mas_corto(g, 'a', 'a') == 0
assert camino_mas_corto(g, 'd', 'a') == -1'''),
    'dijkstra': ('distancia_minima', 'una funcion distancia_minima(grafo, a, b) con un grafo como diccionario nodo -> {vecino: peso}, que devuelva la distancia minima o None si no hay camino (usa heapq).',
                 '''g = {'a': {'b': 1, 'c': 4}, 'b': {'c': 2}, 'c': {}}
assert distancia_minima(g, 'a', 'c') == 3
assert distancia_minima(g, 'c', 'a') is None
assert distancia_minima(g, 'a', 'a') == 0'''),
    'dos_punteros': ('hay_par_con_suma', 'una funcion hay_par_con_suma(lista_ordenada, objetivo) que diga con dos punteros si hay dos elementos distintos (por posicion) que suman objetivo.',
                     '''assert hay_par_con_suma([1, 2, 4, 7], 9) is True
assert hay_par_con_suma([1, 2, 4, 7], 20) is False
assert hay_par_con_suma([], 1) is False
assert hay_par_con_suma([3], 6) is False'''),
    'bits_y_mascaras': ('contar_bits', 'una funcion contar_bits(n) que devuelva cuantos bits valen 1 en n (n entero no negativo).',
                        '''assert contar_bits(7) == 3
assert contar_bits(8) == 1
assert contar_bits(0) == 0
assert contar_bits(255) == 8'''),
    'voraces': ('monedas_minimas', 'una funcion monedas_minimas(cantidad) con monedas de 1, 5, 10 y 25 usando el metodo voraz, que devuelva cuantas monedas hacen falta.',
                '''assert monedas_minimas(63) == 6
assert monedas_minimas(30) == 2
assert monedas_minimas(0) == 0
assert monedas_minimas(4) == 4'''),
    'memoizacion': ('caminos_cuadricula', 'una funcion caminos_cuadricula(filas, columnas) que cuente los caminos de la esquina superior izquierda a la inferior derecha moviendo solo a la derecha o abajo, usando memoizacion.',
                    '''assert caminos_cuadricula(1, 1) == 1
assert caminos_cuadricula(2, 2) == 2
assert caminos_cuadricula(3, 3) == 6
assert caminos_cuadricula(3, 7) == 28'''),
    'ventana_deslizante': ('max_suma_ventana', 'una funcion max_suma_ventana(lista, k) con ventana deslizante que devuelva la mayor suma de k elementos seguidos, o None si k es mayor que la lista.',
                           '''assert max_suma_ventana([1, 2, 3, 4, 5], 2) == 9
assert max_suma_ventana([5, -1, 3], 3) == 7
assert max_suma_ventana([1, 2], 3) is None'''),
    'tablas_hash': ('dos_sumas', 'una funcion dos_sumas(lista, objetivo) con un diccionario, que devuelva la tupla (i, j) con i menor que j de dos posiciones cuyos valores suman objetivo, o None.',
                    '''assert dos_sumas([2, 7, 11, 15], 9) == (0, 1)
assert dos_sumas([3, 3], 6) == (0, 1)
assert dos_sumas([1, 2], 10) is None'''),
    'heaps': ('k_mayores', 'una funcion k_mayores(lista, k) con heapq que devuelva los k mayores en orden descendente (todos si hay menos de k).',
              '''assert k_mayores([5, 1, 9, 3], 2) == [9, 5]
assert k_mayores([1], 3) == [1]
assert k_mayores([], 2) == []'''),
    'validar_entradas': ('validar_edad', 'una funcion validar_edad(x) que devuelva True solo si x es un entero (no bool) entre 0 y 120.',
                         '''assert validar_edad(30) is True
assert validar_edad(-1) is False
assert validar_edad(121) is False
assert validar_edad('30') is False
assert validar_edad(True) is False
assert validar_edad(0) is True'''),
}
