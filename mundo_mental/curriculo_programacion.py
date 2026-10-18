"""Curriculo de programacion por niveles, pensado como se aprende de verdad: primero pensar,
luego estructuras, luego oficio, luego algoritmos y al final ingenieria. Solo datos.

Cada nivel: (titulo, temas, proyecto final). Los temas van separados por espacios.
"""

CURRICULO = {
    1: ("Pensar como programador",
        "variables tipos_de_datos operadores entrada_y_salida condicionales bucles_for bucles_while "
        "leer_mensajes_de_error depurar_con_print descomponer_problemas pseudocodigo trazar_a_mano "
        "funciones_simples casos_limite nombres_claros comentarios_utiles",
        "Adivina el numero y una calculadora de consola"),
    2: ("Estructuras de datos y funciones",
        "cadenas listas tuplas diccionarios conjuntos comprensiones slicing ordenar_con_key funciones_con_argumentos "
        "retorno_multiple alcance_de_variables modulos_e_imports archivos_de_texto json_y_csv excepciones "
        "recursion_basica funciones_de_orden_superior mutabilidad copias_y_referencias",
        "Agenda de contactos guardada en JSON"),
    3: ("Oficio de programador",
        "pruebas_unitarias asserts desarrollo_guiado_por_pruebas depurador entornos_virtuales git_basico "
        "clases_y_objetos herencia composicion dataclasses anotaciones_de_tipos expresiones_regulares "
        "fechas_y_horas argparse logging generadores iteradores decoradores context_managers legibilidad "
        "documentar_con_docstrings",
        "Gestor de tareas por linea de comandos con pruebas"),
    4: ("Algoritmos y estructuras clasicas",
        "complejidad_big_o ordenacion_burbuja ordenacion_merge ordenacion_quick busqueda_lineal_y_binaria "
        "pilas colas listas_enlazadas arboles_binarios arboles_de_busqueda heaps tablas_hash grafos bfs dfs "
        "dijkstra programacion_dinamica backtracking voraces tries union_find ventana_deslizante dos_punteros "
        "bits_y_mascaras memoizacion",
        "Resolvedor de laberintos y sudokus"),
    5: ("Ingenieria de software",
        "patrones_de_diseno principios_solid refactorizar medir_rendimiento perfiladores concurrencia hilos_y_procesos "
        "asyncio sql_y_sqlite apis_http seguridad_basica validar_entradas empaquetar_proyectos integracion_continua "
        "revisar_codigo_ajeno arquitectura_por_capas manejo_de_errores_robusto migraciones diseno_de_apis "
        "leer_codigo_grande contribuir_a_proyectos",
        "Mini interprete, servidor web o motor de ajedrez con pruebas"),
}

LENGUAJES = {
    "javascript": "variables funciones arrays objetos dom eventos promesas async_await modulos fetch",
    "sql": "select where join group_by subconsultas indices transacciones disenar_tablas",
    "bash": "comandos tuberias variables bucles scripts permisos grep_sed_awk",
    "c": "punteros memoria_dinamica estructuras cadenas_de_caracteres archivos make",
    "rust": "propiedad prestamos enums_y_match traits errores_con_result iteradores",
    "html_css": "estructura_semantica flexbox grid responsive accesibilidad variables_css",
    "git": "commits ramas fusiones conflictos rebase pull_requests",
}

METODO = (
    "Para cada tema: 1) explica la idea en dos frases, 2) muestra un ejemplo minimo, 3) propone tres ejercicios "
    "de menos a mas dificiles, 4) provoca un error tipico y explica como se lee, 5) pide al aprendiz que lo "
    "reescriba sin mirar, 6) anota una leccion corta."
)
