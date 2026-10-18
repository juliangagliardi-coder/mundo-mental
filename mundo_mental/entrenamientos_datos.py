"""Datos del catalogo de entrenamientos. Solo datos: (categoria, subcategoria, temas, verificable, plantilla).

Los temas van separados por espacios; el guion bajo hace de espacio en el nombre.
"""

SECCIONES = [
    ("ajedrez", "aperturas", "italiana espanola siciliana francesa caro_kann escandinava gambito_de_dama india_de_rey "
     "nimzoindia inglesa reti londres escocesa viena holandesa pirc grunfeld benoni eslava catalana gambito_de_rey "
     "petrov alekhine dragon najdorf bird larsen gambito_evans dos_caballos tarrasch colle", True,
     "Aprende la apertura {tema}: jugadas, ideas y errores comunes. Nivel {nivel}."),
    ("ajedrez", "tacticas", "clavada horquilla ensartada rayos_x jaque_descubierto desviacion atraccion senuelo "
     "doble_jaque mate_del_pasillo mate_de_la_coz mate_de_anastasia mate_pastor mate_arabe sacrificio_de_calidad "
     "jugada_intermedia peon_pasado promocion ahogado_defensivo eliminar_defensor mate_de_boden mate_de_legal "
     "mate_de_damiano mate_con_dos_alfiles", True, "Resuelve problemas de ajedrez del tema {tema}. Nivel {nivel}."),
    ("ajedrez", "finales", "rey_y_dama_vs_rey rey_y_torre_vs_rey dos_alfiles_vs_rey alfil_y_caballo_vs_rey "
     "rey_y_peon_vs_rey oposicion regla_del_cuadrado posicion_de_lucena posicion_de_philidor torre_vs_peon "
     "alfil_malo caballo_vs_alfil peones_conectados triangulacion finales_de_torre alfiles_de_distinto_color", True,
     "Juega o analiza el final {tema}. Nivel {nivel}."),
    ("ajedrez", "conceptos", "control_del_centro desarrollo_rapido seguridad_del_rey estructura_de_peones "
     "columnas_abiertas casillas_debiles pareja_de_alfiles iniciativa cambio_de_piezas actividad_de_piezas "
     "peon_aislado peon_doblado cadena_de_peones enroques_opuestos espacio_y_tempo profilaxis", False,
     "Explica y practica el concepto de ajedrez {tema}. Nivel {nivel}."),
    ("ajedrez", "partidas", "contra_azar contra_minimax_1 contra_minimax_2 contra_minimax_3 autojuego "
     "analizar_partida_propia solo_con_peones sin_dama ajedrez_960 mate_en_1 mate_en_2 mate_en_3 "
     "leer_notacion_pgn escribir_fen validar_jugadas generar_jugadas_legales detectar_jaque_mate", True,
     "Practica ajedrez en modo {tema}. Nivel {nivel}."),
    ("juegos_mesa", "clasicos", "tres_en_raya conecta_cuatro damas reversi go_9x9 go_13x13 mancala nim hex "
     "backgammon domino hundir_la_flota ajedrez_de_peones lobos_y_ovejas tablut halma gomoku "
     "fanorona ajedrez_chino shogi_basico ur_real", True, "Aprende a jugar {tema} cumpliendo las reglas. Nivel {nivel}."),
    ("juegos_mesa", "cartas", "blackjack poker_simple escoba mus truco brisca guinyote siete_y_media solitario uno",
     False, "Aprende las reglas y la estrategia de {tema}. Nivel {nivel}."),
    ("puzzles", "solitarios", "sudoku buscaminas 2048 laberinto torres_de_hanoi n_reinas salto_del_caballo "
     "rompecabezas_de_8 cubo_de_lados nonogramas kakuro lights_out sokoban solitario_de_pegs cruce_del_rio", True,
     "Resuelve el puzzle {tema}. Nivel {nivel}."),
    ("programacion", "basico", "cadenas listas diccionarios conjuntos tuplas bucles condicionales funciones "
     "recursion excepciones fechas_y_horas archivos_json expresiones_regulares clases_y_objetos generadores "
     "decoradores comprensiones lambdas modulos", True, "Escribe funciones de Python sobre {tema}. Nivel {nivel}."),
    ("programacion", "algoritmos", "ordenacion busqueda_binaria pilas_y_colas grafos_bfs grafos_dfs dijkstra "
     "programacion_dinamica backtracking greedy arboles_binarios heaps tries union_find ventana_deslizante "
     "dos_punteros bits_y_mascaras kmp_texto ", True, "Implementa el algoritmo {tema}. Nivel {nivel}."),
    ("programacion", "oficio", "corregir_errores escribir_pruebas refactorizar leer_codigo_ajeno optimizar_codigo "
     "documentar_codigo depurar_con_trazas medir_rendimiento revisar_codigo diseno_de_apis", False,
     "Practica el oficio de programar: {tema}. Nivel {nivel}."),
    ("matematicas", "numeros", "primos divisibilidad mcd_mcm fracciones potencias raices bases_numericas combinatoria "
     "probabilidad estadistica_basica secuencias_numericas fibonacci perfectos_y_amigos modulos geometria_basica "
     "matrices_pequenas", True, "Resuelve ejercicios de {tema}. Nivel {nivel}."),
    ("dibujo", "vectorial", "casa arbol cara paisaje logo_geometrico mandala tablero_de_ajedrez patron_repetido "
     "degradado icono_minimalista diagrama_de_flujo grafico_de_barras reloj mapa_simple animal_esquematico", False,
     "Dibuja en SVG: {tema}. Nivel {nivel}."),
    ("dibujo", "ascii", "gato perro casa barco arbol cohete cara tren flor luna", False,
     "Dibuja con caracteres ASCII: {tema}. Nivel {nivel}."),
    ("musica", "teoria", "notas_y_escalas intervalos acordes ritmo compases tonalidades transponer melodia_simple",
     False, "Practica musica: {tema}. Nivel {nivel}."),
    ("lenguaje", "texto", "resumir explicar_a_un_nino traducir_es_en corregir_ortografia definir_conceptos "
     "sinonimos preguntas_de_comprension reescribir_formal", False, "Practica lenguaje: {tema}. Nivel {nivel}."),
    ("escritura", "creativa", "cuento_corto poema dialogo carta_formal descripcion_de_escena chiste adivinanza",
     False, "Escribe: {tema}. Nivel {nivel}."),
    ("mente", "razonamiento", "silogismos acertijos secuencias deduccion paradojas recordar_listas "
     "recordar_conversacion dividir_un_problema priorizar plan_de_estudio detectar_riesgos hacer_preguntas "
     "proponer_experimentos comparar_hipotesis explicar_sus_errores", False,
     "Entrena el razonamiento: {tema}. Nivel {nivel}."),
    ("ciencia", "general", "fisica_basica quimica_basica biologia astronomia geografia historia economia_basica "
     "ecologia anatomia clima", False, "Aprende y explica ciencia: {tema}. Nivel {nivel}."),
]
