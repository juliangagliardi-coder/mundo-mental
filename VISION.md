# Visión: Mundo Mental es la IA

## Rumbo desde el 2026-12-15 (decisiones de Julián)

1. **Mundo Mental es la IA en sí, no una herramienta que usa una IA.** Su inteligencia vive en su código: funciones =
   neuronas, llamadas = sinapsis, reglas y memoria = conocimiento. Corazón es la plasticidad (propone → verifica →
   adopta → recuerda). Los modelos son solo una zona del cerebro. La meta es que sea **original e impresionante**:
   que se le vea crecer y se pueda aprender de él. Ser útil no es prioritario en los primeros meses.
2. **Sistema respiratorio** (idea de Julián): cada idea de Corazón, también las descartadas, se rompe en
   **moléculas** (cambios mínimos antes → después) que circulan. Cada función lleva una **etiqueta** matemática de lo
   que necesita: exponente de complejidad medido, zona caliente, huella de comportamiento y forma del árbol. Las
   moléculas se emparejan con las funciones por encaje de patrones, sin IA. Para adoptar varias a la vez: un
   **e-grafo** (equality saturation: aplicar moléculas juntas y extraer la versión de menor coste), verificado con el
   evaluador. Primer experimento: sacar pares antes → después de los candidatos **rechazados** del historial,
   aplicarlos a otras funciones del gimnasio y medir cuántas ideas muertas reviven.
3. **Modelo propio**: dejar el 3B (demasiado lento). Un modelo de 5–50 M entrenado desde cero en Kaggle (gratis; no
   pagar GPU todavía: el cuello de botella son los datos). Debe:
   - hablar un **minilenguaje (DSL) de jugadas**, no lenguaje humano;
   - funcionar **al estilo AlphaZero**: política + valor + búsqueda en árbol, con el evaluador como juez;
   - tener un **vocabulario que crece sin reentrenar** (cada jugada como vector de su definición);
   - **abstraer su biblioteca** al estilo DreamCoder;
   - aprender por **autojuego con currículo**;
   - adoptar una versión nueva del modelo **solo si gana** a la anterior.
4. **Prioridad para que sea revolucionario: crecimiento autónomo visible.** Que nazcan neuronas nuevas sin que las
   escribamos nosotros, verlas en el visor, y un **diario y un timelapse automáticos**.
5. **Precedentes a citar:** Darwin Gödel Machine (Sakana, 2025), Máquina de Gödel (Schmidhuber), Tierra (Tom Ray,
   1991; el nombre del módulo `tierra.py` es coincidencia), Avida, AlphaDev.

## Visión anterior (2026-11-17): que un modelo de 3B o menos rinda muy por encima de su tamaño

La finalidad de Mundo Mental ya no es solo «optimizar funciones». Es demostrar que **el código puede expandir los
límites de un modelo pequeño** hasta que mejore archivos grandes y cree código complejo con precisión quirúrgica, sin
cambiar a un modelo más grande ni hacer el proyecto veinte veces más pesado.

Principio: un 3B falla cuando se le pide todo a la vez. Si el código hace el trabajo pesado y verificable (ver,
recortar, ejecutar, recordar, juzgar) y el modelo solo toma decisiones pequeñas, la barrera se aleja muchísimo.
Nosotros controlamos el contexto: podemos cambiar la finalidad de cada papel desde la raíz.

## Los muros de un modelo pequeño y las ideas para cada uno

| # | Muro | Ideas (de Julián y de Claude) | Estado |
|---|------|-------------------------------|--------|
| 1 | Vocabulario y errores tontos | Si en un punto solo hay una continuación posible, la escribe el programa (decodificación con gramática de llama.cpp + avance forzado). Prohibir nombres que no existen. | **en marcha**: gramática GBNF en el crítico (sin ella cazaba 0/16) |
| 2 | Contexto corto | Darle solo lo imprescindible: firmas, resúmenes, las funciones que la tocada llama. | pendiente |
| 3 | Razonar en muchos pasos | Partir la tarea en microdecisiones que el código encadena. Minilenguaje de órdenes para su **salida** (no para la entrada: inventar un idioma le cuesta más de lo que ahorra). | **en parte**: minilenguaje de entradas del crítico (`+`, `* N`) |
| 4 | No sabe si acertó | **Crítico con finalidad de romper**: solo puntúa con entradas ejecutables; el código decide quién gana. | **en marcha (taller.py)** |
| 5 | Editar archivos grandes | Órdenes tipo `REEMPLAZA bucle@L4 POR comprension` que el código aplica sobre el AST. | pendiente |
| 6 | Crear cosas complejas | Director con papeles: juez → archivista → estratega → obrero, con el crítico entre cada paso. | **en marcha (taller.py)** |
| 7 | Olvida entre llamadas | Recordar sus errores típicos, qué prompt funcionó con qué tipo de función y los ataques del crítico que rompieron. | **en marcha**: recetario aprendido (aciertos reales por receta, ofrecidos a otras funciones) |
| 8 | Sus aciertos se pierden | Generalizar cada mejora adoptada en una regla AST determinista que se aplica sin modelo. Pedirle tras cada tarea qué le faltó (como pista, sin fiarse). | **en parte**: los aciertos se guardan por receta (`recetas_aprendidas.jsonl`); falta generalizarlos en reglas AST |
| 9 | Lentitud en CPU | Caché del prompt fijo, prompts cortos, menos preguntas al modelo (lo que pueda decidir una regla). | pendiente |
| 10 | Dónde trabajar | Investigar más allá antes que perfeccionar: capacidades nuevas, no microajustes. | pendiente |
| 11 | No conoce el proyecto | Recuperar el ejemplo justo del propio repositorio. | pendiente |
| 12 | Especialización | Escalones «pasito a pasito» como ejemplos en el prompt y, más adelante, como datos de ajuste (LoRA). | pendiente |

## El taller (puntos 4 y 6)

`mundo_mental/taller.py`:

- **Juez (código):** ejecuta el original y muestra ejemplos reales de entrada → salida, priorizando vacíos, repetidos y
  casos de un elemento.
- **Estratega (modelo):** una frase con el plan.
- **Crítico del plan (modelo):** propone entradas que romperían el plan. No se le cree: el código ejecuta el original en
  ellas y se las da al obrero como **ejemplos trampa con la salida verdadera**.
- **Obrero (modelo):** escribe la función respetando todos los ejemplos.
- **Crítico del código (modelo):** propone entradas que rompan el código; el código las ejecuta y deriva variaciones
  (vaciar, duplicar, insertar vacíos, invertir…). Si rompe de verdad, el obrero recibe el contraejemplo real; si no, la
  crítica se descarta.
- **Fiscal (código):** batería de fuzzing completa y medición de velocidad.

Cada ataque se atribuye a quien lo dio (crítico, variación del código o sondeo del fiscal), para medir cuánto aporta el
crítico y mejorarlo con datos. Experimento: `python entrenamiento/taller_experimento.py <ejercicio>` (y
`--sin-critico` para comparar); el registro queda en `entrenamiento/.mente/taller.jsonl`.

## Diario de experimentos del taller

Ejercicios donde el camino normal (un prompt, tres intentos) lleva 0 de 20+ rondas: `unir_con_comas`, `prefijo_comun`.
Qwen2.5-Coder 3B Q4 en CPU (i3, 8 GB). Cada tanda = 2 repeticiones por ejercicio.

| Tanda | Cambio | Éxitos reales | Lo que se aprendió |
|-------|--------|---------------|--------------------|
| 1 | Taller básico | 0/4 | El crítico se llamaba en vano: el sondeo del fiscal ya rompía el código (15–50 s perdidos por intento). Un «éxito» era 35 % más lento. |
| 2 | Fiscal barato antes del crítico, pares mínimos, exigir velocidad | 0/4 | El obrero reinterpreta la lógica («no poner coma mientras el texto siga vacío» → «quitar todos los vacíos») y repite el mismo código 3 veces aunque reciba contraejemplos. |
| 3 | «Pasito a pasito» (conservar condiciones, cambiar solo lo lento) + antirrepetición por huella AST | 0/4 | Primera versión **correcta** de `unir_con_comas` (aún no más rápida). Los dos «éxitos» eran el original devuelto tal cual con ruido de medición → ahora se rechaza y la mejora se confirma dos veces (≥10 %). |

| 4 | Recetario (el código detecta el patrón lento y da la transformación con un ejemplo), gramática en el crítico, formato de entradas | 2/4 | `unir_con_comas` **sale las dos veces** (+64 % y +69 %, 3 llamadas al modelo, frente a 0/31 rondas del camino clásico). `prefijo_comun` sigue sin salir (una versión correcta pero 37 % más lenta). **Ojo**: el ejemplo de la receta `unir_al_final` se escribió después de ver este ejercicio y se parece a la solución; la generalización se mide en la prueba ciega. |

Conclusión provisional: el cuello de botella no es la verificación (el fiscal y el crítico nunca dejaron pasar un
fallo) sino que el obrero **encuentre** la transformación; el recetario es la palanca que más movió.

### Prueba ciega

`entrenamiento/gimnasio_dificil/`: 8 ejercicios con trampas semánticas escritos DESPUÉS de congelar el recetario
(commit 68e4bb6). Se comparan el camino clásico y el taller con el mismo arnés (`entrenar.py --gimnasio ... [--taller]`).

| Ejercicio | Clásico | Taller |
|-----------|---------|--------|
| comprimir_espacios | +37 % | +37 % |
| ultimo_indice | sin mejora | sin mejora |
| sufijo_comun | no | sin mejora |
| alternar_mayusculas | +10 % (en el límite) | +5 % (no llega) |
| contar_solapadas | +51 % | +70 % |
| primer_repetido | +81 % | +80 % |
| quitar_consecutivos | +84 % | +80 % |
| rangos | no | no |
| **Total** | **5/8** | **4/8** |

Lectura honesta: en problemas nuevos **el taller no supera al clásico** (resuelven casi los mismos; el clásico es más
rápido). El salto de `unir_con_comas` venía en buena parte de una receta escrita con ese ejercicio a la vista. Lo que sí
aporta el taller: verificación más estricta (nunca adopta el original ni ruido), recetas cuando aciertan y un crítico
para código con entradas estructuradas. Siguiente paso: **modo híbrido** (clásico primero, taller si fracasa).

### El crítico, medido (`entrenamiento/critico_gimnasio.py`)

- En los ejercicios del gimnasio, el fuzzing del fiscal caza **todo**: 71 de 71 mutantes de un cambio y todas las
  trampas plantadas (comas dentro, `ñ`, espacios en los bordes, enteros de 64 bits…). Ahí el crítico no aporta.
- En funciones reales del proyecto con entradas estructuradas (`extraer_codigo`, `parsear_entradas`, `firma_de_luz`,
  `_recortar`…) quedan **16 fallos sutiles** que el fiscal no ve. Es el terreno del crítico.

| Variante | Cazados | Nota |
|----------|---------|------|
| completo (gramática + variaciones) | 2/16 | solo `firma_de_luz` |
| sin variaciones | 2/16 | las variaciones del código no aportaron aquí |
| sin gramática | 0/16 | **la gramática importa**: sin ella sus respuestas no se podían ejecutar |
| + formato + minilenguaje + mutaciones de estructura | 3/16 | los 2 de `extraer_codigo` (envolver en bloques ```) y 1 de `parsear_entradas`; la primera vez encontró un bug real del minilenguaje (`'' * 10**30`), ya arreglado |
| + formato + estructura + diff | 4/16 | 3 de `parsear_entradas` y `_recortar` (entradas largas con el minilenguaje) |
| **conjunto** (3 encuadres: ejemplos / diff / otra temperatura, hasta que uno rompe) | **6/16** | el mejor: cada encuadre caza mutantes distintos y el 3B varía mucho entre llamadas; Corazón lo usa por defecto en modo taller |

Lecciones del crítico: (1) sin gramática no sirve; (2) el modelo solo no razona cómo llegar a una línea concreta, pero
sí da buenas *semillas*: el código las deforma (mutaciones de estructura) y es ahí donde caza; (3) la varianza entre
llamadas es enorme, así que varios encuadres baratos valen más que un prompt perfecto.

### Otras piezas del taller (después de la prueba ciega)

- **Modo híbrido** (`--hibrido`): clásico primero, taller solo si el clásico no lo logra.
- **Recetario aprendido**: los aciertos reales por receta se ofrecen como ejemplo a otras funciones.
- **Escalón verificado**: si una versión es correcta pero lenta, los intentos siguientes parten de ella.
- **Tres enfoques** del estratega en una llamada (bajo gramática), probados en orden.
- **Receta `empujar_a_c`** (bucles de búsqueda → métodos en C como `list.index`): con ella `ultimo_indice` salió en
  1 de 2 repeticiones (+57 %, `len(lista) - lista[::-1].index(x) - 1`). Añadida después de la prueba ciega, así que no
  cuenta como resultado ciego. Con tres enfoques + escalón también salió `alternar_mayusculas` (+14 %).
- Siguen sin salir: `sufijo_comun`, `prefijo_comun`, `rangos` (el obrero rompe la corrección con palabras cortas o se
  encalla repitiendo).

## Cirujano determinista y otras palancas sin modelo (2026-11-18)

Lo que una regla sabe hacer ya no se le pregunta al 3B (`mundo_mental/reglas.py`). Cada regla reescribe un patrón lento
conocido sobre el AST y su candidato pasa por la MISMA verificación que uno del modelo (fiscal + doble medición +
suite); la variante «con respaldo» ejecuta el original ante un `TypeError` (datos que no caben en un `set`).

| Regla | Patrón |
|-------|--------|
| set_espejo | `x in L` sobre una lista construida con append → set paralelo |
| append_en_vez_de_mas | `L = L + [x]` → `L.append(x)` |
| texto_en_lista | `T += x` / `T = x + T` sin leer T en el bucle → lista y join |
| indice_negativo | `L[len(L) - k]` → `L[-k]` |
| counter_para_count | `L.count(x)` en un bucle → Counter una vez |
| bandera_de_busqueda | bucle interior que solo enciende una bandera → `x in set(B)` |
| conteo_interior | bucle interior que cuenta apariciones → Counter una vez |

Resultado (`entrenamiento/reglas_experimento.py`, antes de las dos últimas reglas): **9 de 26 ejercicios resueltos sin
una sola llamada al modelo**, en 3–20 s cada uno (el 3B tarda minutos), con mejoras de hasta +96 %. Todos los modos de
Corazón las prueban primero (`MUNDO_MENTAL_REGLAS=0` lo desactiva).

Otras piezas:
- **Caché de prompts** del GGUF (400 MB por defecto): con papeles alternos, cada llamada pasa de 90–160 s a 15–46 s
  tras calentar.
- **Entradas reales**: el registro de actividad guarda muestras literales de los argumentos con que se llama de verdad
  a cada función (`<mente>/entradas_reales.jsonl`) y el daemon las usa de semillas: se optimiza para el uso real.
- **Crítico con memoria**: los contraejemplos que rompieron un candidato persisten (`<mente>/contraejemplos.json`) y
  entran primero en las baterías siguientes (antes se perdían en cada proceso).
- **Escalada con ediciones pequeñas** (`mundo_mental/escalada.py`): el 3B edita líneas numeradas de una versión ya
  verificada (`REPLACE n:`, `INSERT AFTER n:`, `DELETE n`, bajo gramática); cada edición se verifica y se mide y nunca
  se pierde lo ganado. Opcional (`pasos_escalada`), pendiente de medir con el modelo real.

### Modo híbrido, ronda completa (2026-11-18)

| Gimnasio | Híbrido | Referencia |
|----------|---------|------------|
| Principal (18) | **17/18** | clásico ~16/18 en sus últimas rondas (`unir_con_comas` 0/31, `prefijo_comun` 0/23) |
| Difícil (8) | 5/8 | clásico 5/8, taller 4/8 |

Mejor ronda de la historia del proyecto en el gimnasio principal: `unir_con_comas` sale por el camino real (+48 %) gracias
a la caída al taller. Solo falla `prefijo_comun`. En el difícil (que ya tenía el cirujano determinista)
`comprimir_espacios` y `quitar_consecutivos` se resolvieron en 2–3 s en vez de 60–100 s. Siguen sin salir
`prefijo_comun`, `ultimo_indice`, `sufijo_comun` y `rangos`.

## Estrés dirigido: el cuello de botella era la medición, no el modelo (2026-11-19)

Tras el intensivo de 8 h (51/73 adoptados) quedaron 8 ejercicios atascados. Antes de tocar prompts se midió qué gana
una versión **óptima escrita a mano** con el mismo evaluador (`oraculo`, en el diario de la sesión):

| Ejercicio | Óptima, medición antigua | Óptima, con estrés dirigido |
|-----------|--------------------------|-----------------------------|
| prefijo_comun | +97 % | +97 % |
| subcadena_sin_repetir | +70 % | +99 % |
| posiciones_por_caracter | +78 % | +99 % |
| menor_ausente | **−25 %** | **+95 %** |
| parentesis_balanceados | **−51 %** | **+98 %** |
| quitar_valor | **−207 %** | +11 % (con camino rápido) |
| sufijo_comun | −12383 % | +99 % en el peor caso (versión con `endswith`) |
| ultimo_indice | +3 % | +6 % (sin camino lento: es un problema de búsqueda) |

Con entradas al azar, la mitad de estos ejercicios **nunca pisa su camino lento** (`while k in nums` termina a la
primera si el 0 no está; `while x in copia` no entra si x no aparece): la versión buena salía más lenta y era imposible
adoptarla. Ningún prompt lo habría arreglado.

`mundo_mental/estres.py` deforma las entradas grandes que el original acepta con operadores generales de «peor caso»
(todos iguales, 0..n-1, el valor buscado en todas partes o al final, sin repetidos, un solo carácter, los delimitadores
que aparecen en el propio código, anidados, sufijo común…), cada uno creciendo de 1/8 al tamaño completo con tope por
llamada, y se queda con los que más ralentizan al original (hasta ×3931). Esas entradas:

1. entran en la **equivalencia** (los atajos que fallan justo en el camino lento quedan al descubierto);
2. entran en el **benchmark**, junto a las típicas; la guarda `TOLERANCIA_TIPICA` impide adoptar algo más del doble de
   lento con las entradas normales;
3. se le **cuentan al modelo** («Measured: the original is SLOW with deeply nested delimiters (x279 slower)…») en
   Corazón, el estratega y el obrero del taller: ya no adivina qué acelerar.

Dos reglas nuevas del cirujano determinista, que solo ahora se pueden medir: `pertenencia_invariante` (`x in P` en un
bucle o comprensión sobre una colección que no cambia → `set(P)` una vez) y `quitar_todas` (`while x in L: L.remove(x)`
→ `if x in L:` + comprensión con la misma comparación `is`/`==`).

Y el entrenamiento intensivo recoge el código nuevo **en cada commit**, no solo al empezar pasada (una pasada puede
durar toda la noche).

### Resultado con el modelo real (intensivo del 2026-11-19, pasada 38)

Misma mente y mismos ejercicios que la noche anterior, ya con estrés dirigido, las reglas nuevas y la mejor regla como
escalón: **22 de 27 adoptados (81 %)** frente a 51/73 (70 %) de la víspera, y la pasada entera en 70 minutos (muchos en
3 s, sin modelo). Salieron por primera vez `parentesis_balanceados` (+97 %), `posiciones_por_caracter` (+96 %),
`subcadena_sin_repetir`, `sufijo_comun` y `menor_ausente` (+85 %, regla `pertenencia_invariante` en 3 s, tras ajustar
la guarda típica). `veces_del_maximo` cayó con `calculo_invariante` (+97 %, 3 s). Siguen sin salir `prefijo_comun`,
`contar_inversiones`, `ultimo_indice` y `quitar_valor` (esta última, mejora real pero pequeña y ruidosa: el criterio de
victorias la frena, como debe).

El cirujano determinista sobre el propio código (`entrenamiento/autorreglas.py`, con entradas reales del entrenamiento):
de 147 funciones puras de Mundo Mental, solo una tiene un patrón que las reglas conocen, y no mejora. El código del
proyecto ya es idiomático; su automejora pasa por el modelo, no por reglas de patrones lentos.

Gimnasio ciego (`entrenamiento/gimnasio_ciego/`, 20 problemas escritos después de todo lo anterior y comprobados contra
versiones de referencia en 3000 entradas cada uno): 18 de 20 adoptados en el intensivo de 7 h. Siguen sin salir `pico`
y `subcadenas_palindromas`.

## Hacia la colmena: datos, ejercicios con solución y supervivencia (2026-12-14)

Plan completo y 774 ideas en `IDEAS_COLMENA.md`. La tesis: una IA de pocos millones de parámetros no sabe programar,
pero sí puede aprender a **elegir jugadas** (reglas, recetas) que Mundo Mental ya sabe aplicar y verificar. Primeros
pasos, medidos:

- **Minero** (`entrenamiento/minar_datos.py`): 146 mejoras únicas adoptadas, de 75 funciones. Alguna regla se aplica
  al 72 % de los "antes", pero solo en el 15 % da exactamente el "después". Con 146 ejemplos no se entrena nada: hacen
  falta miles. De los pares sin regla salió `prefijo_corriente` (sumas y máximos de prefijo → acumulador corriente,
  con las mismas operaciones en el mismo orden; `sum()` de flotantes queda fuera porque desde 3.12 compensa redondeo).
- **Ralentizador** (`entrenamiento/ralentizador.py`): deshace optimizaciones de versiones rápidas ya adoptadas
  (set→lista, Counter→count, get→búsqueda, deque→lista, quitar caché, meter invariantes en el bucle). Primera tanda:
  22 ejercicios verificados (equivalentes en ≥ 20 entradas, de 1,5× a 88× más lentos) en `gimnasio_sintetico/`, cada
  uno con la jugada que lo resuelve en `soluciones.jsonl`: datos etiquetados para el futuro explorador.
- **Supervivencia**: el entrenamiento de 4 días de noviembre murió a las 5,5 h (apagado) sin dejar rastro. Ahora el
  supervisor guarda la hora de fin, late cada minuto y `--reanudar` sigue donde iba.
- **Thompson sampling sobre reglas**: descartado por ahora; cada función recibe 2-3 candidatos, no hay qué ordenar.
- **Explorador v0** (`entrenamiento/explorador.py`, rasgos AST + logística en numpy): predice la jugada mirando solo el
  código lento. Con ejercicios del ralentizador: 91 % (azar 25 %), pero **5 % al pasar a código lento real**: las
  inversas mecánicas dejan huellas artificiales (`list(...)` donde había `set(...)`) que el código humano no tiene.
  Entrenado con los 100 pares reales etiquetados: **59 % en funciones nunca vistas** (clase mayoritaria 39 %). Hay señal,
  pero los datos tienen que parecer código lento humano. Siguiente paso: pares (rápida, ingenua) escritos por modelos
  gratis y verificados por el ralentizador (`--fuente rapidas.py --lentas ingenuas.py`).
- `calculo_invariante` ahora reconoce `Counter` (también con alias) y métodos de texto sin argumentos (`lower`,
  `strip`…): destrabó dos ejercicios sintéticos que agotaban 20 min con el modelo.
- Observación: con el 3B cargado quedan ~440 MB de RAM libre y Windows comprime memoria; una llamada al modelo tardó
  650 s (lo normal, 50-110 s). Candidata a investigar si se repite.
- **Fábrica de datos** (`entrenamiento/fabrica_datos.py`): bucle por temas que pide a modelos gratis 40 funciones
  rápidas, luego su versión ingenua "de principiante", verifica cada par en subproceso (ralentizador) y, si diverge, le
  devuelve la entrada que falla para que lo repare. Lo verificado va a `entrenamiento/datos/fabrica/pares.jsonl` y
  `--gimnasio` lo vuelca a `gimnasio_humano` (ya en el intensivo). Rinde ~20-30 % de pares válidos por tema.
  Explorador con 122 pares reales: 42 % (mayoritaria 32 %); entrenado solo con el gimnasio humano y probado en real:
  25 % (mayoritaria 11 %), frente al 5 % de las inversas mecánicas. Va en la buena dirección; falta volumen.
- Recetas nuevas `expandir_desde_el_centro` (palíndromos O(n³) → O(n²)) e `indices_en_vez_de_rebanadas` (copias
  `xs[:i]` dentro del bucle) para `subcadenas_palindromas` y `pico`, atascados desde noviembre.
- **Las 6 mejoras "simuladas adoptables" del propio Mundo Mental (noviembre) eran todas regresiones** (`firma_de_luz`
  lanzaba TypeError siempre; `argumentos_literales` usaba `eval`; `_entero` aceptaba bool...). En modo real la suite
  las habría revertido, pero la equivalencia no las vio: a un parámetro `fuente: str` la curiosidad le daba cadenas al
  azar que nunca pasan de `ast.parse`. Ahora los parámetros que son código reciben trozos de Python (y el nombre de una
  función que exista en ellos) y los `int` reciben bool a veces: atrapa `firma_de_luz` (61/150) y `constantes_de`
  (18/150). Lección: "simulado_adoptable" no es "correcto" hasta pasar la suite.
- (2026-12-15) Las propuestas del proyecto ahora pasan, en una copia, los tests que nombran la función o su módulo
  (`verificar_con_tests` en `entrenar.py`); si fallan, `rechazado_por_tests`. Faltaban tests para 3 de los 6 contratos
  rotos de noviembre: `tests/test_contratos_pequenos.py`. Anoche salió otra propuesta mala (`_evaluadas_siempre`
  vaciada): la curiosidad no puede generar nodos AST, así que solo los tests la delatan.
- Regla `rebanadas_a_indices`: `izq = L[:i]` / `der = L[i + 1:]` usadas con `len`, `[k]`, `[-k]` o como condición se
  leen de L por índice. `pico` pasa a resolverse sin modelo (35× más rápido).
- Gimnasio humano: 118 ejercicios. Explorador con rasgos de reglas y recetas aplicables: 70 % dentro del humano;
  real+humano 49 % frente a 43 % solo real (mayoritaria 32 %). Aún no se integra en el taller: falta una medida de que
  ordenar recetas con él ayude al modelo.
- RAM: con el 3B, la fábrica y el navegador quedan ~190 MB libres y 2,7 GB comprimidos. Cada ejercicio del proyecto
  hace ~7 llamadas al taller: con el tope de 10 min ninguno terminaba (sin modelo tarda 30 s). Tope subido a 25 min.
- **Reglas desde datos humanos** (2026-12-15): el gimnasio humano mostró qué escribe un principiante, y cada patrón
  repetido se volvió regla determinista. Normalización previa (`n = n + 1` → `+=`, `for i in range(len(L))` con solo
  `L[i]` → `for x in L`), `burbuja_a_sort` (bandera, dos `for`, intercambio i<j; con clave y orden inverso),
  `separar_a_mano` (→ `split()`), `conteo_a_count`, `largo_a_mano`, `suma_de_prefijo_en_bucle` (acumulado en el mismo
  orden: exacto con floats) y segunda pasada en `candidatos` (una regla vale tras otra). Ejercicios humanos resueltos
  SIN modelo (candidato equivalente y ≥1,5× más rápido): 0 → 47 → 71 → 76 → 79 de 118. Los 19 donde la regla vale pero
  no basta (quedan otras lentitudes) pasan al modelo con ese candidato como escalón.
- (2026-12-15, mañana) En 24 h el entrenamiento adoptó 144 de 198 (gimnasio humano 114/118). La fábrica llegó a 363
  pares y el gimnasio humano a 363 ejercicios. Medido en código lento REAL minado: las reglas resuelven 25 de 83 (antes
  23): lo aprendido del gimnasio humano transfiere poco; el código real necesita sus propias reglas. La fábrica ahora
  pide funciones válidas con cualquier entrada (la búsqueda binaria daba 0/41 por suponer listas ordenadas) y no
  repetir las del tema. El proyecto solo propone funciones con bucles. Tarea programada
  `mundo-mental-seguir-trabajando` (cada 2 h) retoma el trabajo si no hubo commits en 50 min.
- Explorador con 363 pares humanos: humano→real 37 % top-1 / 64 % top-3 (con 118: 25 %; mayoritaria 13 %);
  real+humano 53 % / 85 % frente a 44 % / 78 % solo con reales. Más datos de la fábrica = mejor explorador: la
  tendencia sigue. Reglas nuevas para código real (`busqueda_lineal`, `conteo_con_count_en_dict`): 26/83 reales sin
  modelo; casi todos los candidatos reales que fallan son equivalentes pero no bastan (1-1,4×): el resto es del modelo.
- Propuestas del proyecto esta noche: la verificación con tests rechazó 3 (`_rebanada_de`, `_es_lista_nueva`,
  `_es_docstring`), pero se colaron `DetectorEfectos._es_coleccion` (perdía comprensiones y `list(...)`) y `describir`
  (fallaba con descripción None) por falta de tests. Añadidos sus contratos. Patrón: el 3B "acelera" quitando casos
  límite; cada función del proyecto que reciba nodos AST u objetos solo está protegida por sus tests. Pendiente:
  contratos automáticos (p. ej., guardar ejemplos reales de entrada/salida al pasar la suite).
- Extra: regla `extremo_de_prefijo_en_bucle` (máximo/mínimo del prefijo recalculado → solo los nuevos, con `_hasta`;
  solo con `>`/`<`, exacto). La fábrica reintenta respuestas vacías y lo registra aparte.
- Contrato automático (`entrenamiento/sombra_pytest.py`): al verificar una propuesta del proyecto, los tests corren con
  ella y cada llamada real ejecuta TAMBIÉN el original; si difieren, falla. Pilla regresiones que ningún test escrito
  comprueba. En 14 funciones reales con su propio código: 12 pasan; los 2 fallos eran falsos (id() tras copiar los
  argumentos → ahora mismos argumentos; un test de tiempos con la CPU ocupada → un reintento).
- A/B de la pista del explorador en el entrenamiento: la mitad de los ejercicios del gimnasio lleva la jugada sugerida
  al estratega (`ab_pista` en el historial; el informe compara adopción e intentos cuando trabajó el modelo). Modelos
  con validación cruzada en dos mitades: 72 % de acierto en el gimnasio humano sin haberlo visto.
- Reglas `pares_con_diccionario` (pares i<j iguales o con suma dada → O(n)) y `suma_de_prefijo_en_bucle` generalizada
  con `_hasta` (vale dentro de `if` y tras `continue`). Ningún candidato de regla diverge en los 363 humanos.
- (15/12, media mañana) Más reglas sacadas de patrones repetidos, humanos Y reales: `kadane` (máx./mín. de tramo),
  `tramo_con_suma` (sumas de prefijo), `pertenencia_en_prefijo` (`x in L[:i]`), `inversiones` (merge sort),
  `bucle_a_comprension`, `invertir_a_mano`, `suma_de_rebanadas` (`sum(L[:i])` en bucle), y `conteo_a_count` /
  `counter_para_count` con textos cuando se cuenta UN carácter. Medido: humano 176 → 212/363 sin modelo (aún sin las
  cuatro últimas), real 26 → 30/83. Todas exactas por construcción (solo `list[int]`/`str` donde importa el tipo) y
  comprobadas con miles de entradas; ningún candidato diverge en los 363 humanos.
- El A/B de la pista tenía un sesgo (el control incluía ejercicios sin sugerencia): ahora solo entran los que la
  tienen, en los dos grupos (`ab_grupo`, `ab_jugada`).
- Primer fallo de corrección de una regla en meses, encontrado por la comprobación sistemática (`distintos`: cada
  candidato de cada regla contra el original en el gimnasio humano): `counter_para_count` precalculaba `Counter(L)`
  al principio de la función aunque L se reasignaba en cada vuelta de un bucle. Salía solo al combinarse con
  `bucle_a_comprension` (antes, el `append` lo descartaba). Arreglado y con test; la comprobación pasa a hacerse
  también sobre los pares reales tras cada tanda de reglas. Lección: cada regla nueva cambia lo que ven las demás.
- `unicos_con_fromkeys`: deduplicar con `list(dict.fromkeys(L))`, 12× (set_espejo daba 1,4×). Real: 37/83 sin modelo.
- Medida corregida: la cobertura «sin modelo» la estaba juzgando `ralentizador.validar`, que mide con las entradas
  pequeñas del fuzz; ahí un paso de O(n²) a O(n) no se nota (`inversiones`, 0,95×). Con el mismo criterio que decide
  la adopción en el entrenamiento (EvaluadorAislado + decidir, con entradas de estrés), 38 de los 72 «candidatos que no
  valen» sí se adoptan: las reglas solas cubren ~251/363 del gimnasio humano. También salió que `texto_en_lista`
  suele EMPEORAR (−33 %) con textos cortos (CPython ya optimiza `s += t`), y que sacar `len()` de un bucle no gana
  nada y estorbaba a otras reglas (quitado).
- Reglas de la tarde: pliegue_de_prefijo (generaliza la suma de prefijo a cualquier pliegue puro: rachas, máximos
  con reinicio…), racha_que_acaba_en_i, suma_de_los_demas, extremo_por_dominancia, suma_a_mano (solo enteros: `sum`
  de floats compensa el redondeo desde Python 3.12), palindromo_a_mano, seleccion_a_sort, y normalizaciones (bandera
  de búsqueda → `in`, `range(0, n)`, recorrido al revés → `reversed`).
- Reglas del 15 por la mañana: tramos con guarda (`comparar_tramo`, `texto_por_tramos`, `suma_de_tramo_por_indices`,
  `busqueda_en_tramo`: si el tramo cabe se usa la rebanada en C; si no, el bucle original tal cual, así el resultado
  o la excepción son los mismos), `tramo_con_suma` con múltiplos de K y tramo más largo, `extremo_de_sufijo`,
  `suma_de_tramo_creciente`, `ultima_posicion_con_dict`, `conteo_ponderado`, `copiar_texto_a_mano` y textos seguros
  más amplios (acumuladores anidados, caracteres). Las pruebas exhaustivas con índices negativos y fuera de rango
  cazaron dos fallos antes de guardar (`B` negativo en una rebanada; evaluar `T - S` con el bucle vacío): probar
  siempre los bordes, no solo entradas al azar. Gimnasio humano: de 78 sin candidato a 27.
- Medida completa (15, mediodía): el primer candidato de las reglas se adopta en 325 de 363 ejercicios humanos (antes
  ~251). Tres «timeout» no eran de las reglas sino de la medición: para `list[list[int]]` el sondeo usaba como estrés
  480 cadenas de ~80 caracteres (las cadenas hacen de listas interiores), 38 000 elementos aplanados, y el original
  cuadrático tardaba 51 s por llamada. Arreglado en `sondeo`. Otras «lentas» eran ruido: el candidato `normalizar`
  solo cambiaba `x = x + 1` por `x += 1` (ya no se ofrece si el cambio es cosmético).
- Tarde del 15: el gimnasio humano creció a 473 (110 de la fábrica) y sin candidato quedaban 52. Familias nuevas:
  `agrupar_por_*` (contar por clave para cada elemento → `Counter` perezoso, ahora con claves str/bool y parámetros
  fijos), `racha_mas_larga_*` (rachas de un predicado, con el índice o comparando con el anterior → tabla de derecha a
  izquierda), prefijos de máximo/mínimo que empiezan en `L[0]` (inicio evaluado en la primera vuelta) y el siguiente
  menor/mayor con pila monótona. 16 de 17 nuevas cubiertas se adoptan (+11 % a +98 %). Comprobación de
  divergencias: 1 humana, solo con una entrada que incumple la anotación (`texto=[-147]` con `texto: str`); la
  cubre el respaldo, como la conocida de los reales.
- Noche del 15: sin candidato 37 → 27 de 473. Reglas nuevas: `siguiente_con_pila` (siguiente menor/mayor con pila
  monótona), `producto_maximo_ordenando` (mayor producto de 2 o 3 ordenando una vez), `lis_con_bisect` (subsecuencia
  creciente: la programación dinámica O(n²) da los mismos D[i] que la paciencia con bisect), `subcadena_a_in`; y
  ampliaciones: listas locales anotadas o que se reasignan a sí mismas (`u = sorted(u)`), rachas con temporales
  (`p == p[::-1]`), claves de dict int en `in`. Dos fallos viejos cazados: `burbuja_a_sort` con clave evaluaba la
  clave con un solo elemento (`sort` la llama; la burbuja no compara nada) y `set_espejo` no duplicaba una
  inicialización anotada (variable sin valor). Lección: cada ampliación de la inferencia de tipos despierta reglas
  viejas sobre código nuevo; probar todos los candidatos, no solo el de la regla tocada.
- Noche del 15 (2): trozos dentro de bucles. `suma_de_rebanada_con_tabla` (`sum(L[a:b])` → prefijos, con el `sum`
  original si el trozo no cabe), `conteo_en_rebanada_con_tabla` (contar con condición en un trozo; la condición se
  evalúa de antemano en todos los elementos, así que solo se aceptan condiciones que no pueden lanzar),
  `extremo_de_rebanada_con_tabla` (máximo/mínimo de ventanas con tabla dispersa, O(1) por consulta),
  `dominancia_en_tramo` y `conteo_de_subcadena` (apariciones solapadas con `str.find`). Componen con las viejas:
  `suma_de_tramo_por_indices` deja `sum(L[a:b])` y la tabla lo vuelve O(1). Divergencias: las 2 conocidas.
- Medida completa del 15 por la noche (gimnasio humano de 473): **427 adoptadas** (por la mañana 325 de 363), 19
  lentas y 2 «timeout». Los timeout eran originales cúbicos que no acaban en 60 s con el equipo cargado (3B +
  fábrica + medida): ahora el evaluador del taller y de Corazón repite una vez con el triple de límite, y los dos se
  adoptan (+97 %, +100 %). Remedidas las 21 no adoptadas con el código de la noche: 12 pasan (p. ej.
  `ultima_ocurrencia_de_sub` de −7 % a +54 % con `startswith` en vez de copiar el trozo; los `agrupar_por_*` al quitar
  un `set_espejo` que llenaba un conjunto entero para una sola consulta por vuelta). Total: ~439 de 473 (93 %).
  Las 9 restantes rondan ±8 %: ganancia marginal.
- La fábrica estuvo horas parada sin gastar CPU: al agotar los 30 min de una petición, Python mataba solo al hijo y
  el nieto (`claude.exe`) seguía con la tubería abierta, así que `communicate` esperaba para siempre. Ahora se mata
  el árbol entero (`taskkill /T`).
- Más tarde: `racha_sin_repetidos` (racha sin repetidos desde cada inicio → mínimo de sufijo de la siguiente
  aparición, O(n); +99 %), listas llenadas con `append(1)` y `L[-1] = L[-1] + 1` cuentan como `list[int]`
  (`bloques_de_repetidos` +56 %), `separador_a_mano` (texto con separador → trozos y `join`; exacta aunque algún
  trozo sea '', pero en el gimnasio pierde −11 %: textos cortos) y `texto_en_lista` con `t = t + a + b`
  (`codificar_rachas`, real). Herramienta `verificar_cambios.py COMMIT`: valida solo los candidatos que cambian
  respecto a un commit; 0 fallos en 18 funciones afectadas.
- **Prueba de generalización (noche del 15):** la fábrica trajo 70 funciones nuevas que ninguna regla había visto.
  67 tienen candidato y **66 se adoptan** (94 % de las 70): las reglas no estaban hechas a medida del gimnasio.
  Nueva `distancia_minima_con_bisect` (mínimo |x − y| entre dos listas: solo los dos vecinos en B ordenada, 7×).
  Explorador v0 con el gimnasio de 543: dentro del gimnasio top-1 78 % (azar 12 %); entrenado solo con el gimnasio y
  probado en código real, **44 %** (mayoritaria 13 %; con 122 pares era 25 %). Más datos humanos = mejor
  transferencia, como se esperaba. Falta medir el criterio de la fase 2 (resolver con su orden ≥ 1,5× más que al azar).
- **A/B de la pista del explorador (historial del entrenamiento, 321 ejercicios con sugerencia):** las reglas
  resuelven 286 al primer intento en los dos grupos, así que la pista solo cuenta en los 35 difíciles (el 3B trabaja,
  ~12 min cada uno). Ahí: **con pista 10/18 adoptados (56 %), sin pista 5/17 (29 %)**, 1,9×. Va en la dirección del
  criterio de la fase 2 (≥ 1,5×), pero con tan pocos casos no es concluyente (Fisher unilateral p = 0,11) y el control
  es «sin pista», no «pista al azar». Seguir acumulando; con ~100 difíciles por grupo se podrá decidir.
- **Primer paso hacia «se escribe sus propias reglas» (`entrenamiento/plantillas.py`):** de cada par verificado
  (lento → rápido) se aprende una plantilla: el tramo de sentencias que cambia, con los nombres normalizados. Se aplica
  a otra función si tiene un tramo con la misma forma bajo un renombrado biyectivo; la verificación decide. Deja-uno-
  fuera con los 543 pares de la fábrica: 321 plantillas; casan en 79 funciones ajenas y **57 se verifican** (72 %;
  las incorrectas las rechaza el fiscal, como debe). Pero las 79 ya tenían candidato de las reglas escritas a mano:
  v0 **redescubre** sin ayuda una parte (~11 %) de lo que costó escribir a mano, y no amplía la cobertura. Sobre el
  propio código de Mundo Mental, las reglas tampoco encuentran nada (261 funciones puras, 0 aceleradas): ya es
  idiomático. Siguiente: plantillas con huecos (anti-unificación de varios pares) y alimentarlas con los aciertos del
  3B del historial, que es donde el sistema aprendería algo que nadie le escribió.
- **Sistema respiratorio v0 (`entrenamiento/respiratorio.py`), primer experimento del rumbo nuevo:** la memoria
  episódica guarda 603 candidatos rechazados del 3B. Rotos en moléculas (tramo cambiado, nombres normalizados): 388
  distintas. Ofrecidas por encaje de forma, sin IA, a las otras 652 funciones de los gimnasios: casan en 95, se
  prueban 193 combinaciones y **reviven 3 ideas en 4 funciones** (1,6×–3×; p. ej. la idea que murió en
  `k_mas_peq_por_fila` acelera `k_mas_peq_uenos` y `k_menores_no_ordenado`). Lo demás sigue muerto: 113 dan otro
  resultado (la mayoría de los rechazos eran incorrectos, no solo lentos) y ~70 mejoran menos de 1,5×. Ninguna de las
  4 estaba fuera del alcance de las reglas. Lectura: el mecanismo funciona (ideas muertas que reviven en otra función,
  verificadas), pero las moléculas de tramo exacto encajan poco; el siguiente paso es la «etiqueta» de cada función
  (exponente medido, zona caliente) para ofrecer moléculas donde hace falta y moléculas con huecos para que encajen más.
- **Primeras neuronas nacidas solas (15-dic, noche).** `entrenamiento/nacer.py` rompe en moléculas
  (`mundo_mental/moleculas.py`) las mejoras adoptadas de la memoria, los candidatos rechazados (sistema
  respiratorio) y los pares de la fábrica: 1 095 moléculas. Cada una se ofrece, por encaje de forma y sin IA, a las
  funciones que no la originaron (un índice por la forma de la primera sentencia evita probarlas todas). Si acelera
  alguna de verdad (verificada), **nace como función nueva** en `mundo_mental/reglas_aprendidas.py`, código que nadie
  escribió a mano, y se anota en `DIARIO.md`. Primera pasada (tope 30): 30 nacimientos, de 1,5× a 122× (la mejora que
  el 3B logró en `sublista_maxima` acelera `mayor_sublistado` 104×). Ya entran en `candidatos()` (detrás de las
  reglas exactas, sobre el código tal cual) y proponen en 186 de las 543 funciones del gimnasio; como no prometen
  exactitud, el evaluador las juzga y el test de exactitud de reglas las excluye. El visor ya las muestra como
  neuronas nuevas del hemisferio derecho.
- **Crecimiento autónomo y modos de RAM (15-dic, noche).** El intensivo llama a `nacer.py` al empezar cada pasada:
  las neuronas que nacen se guardan en git una a una con autor «Mundo Mental» (el historial de git es ya el timelapse
  de su crecimiento) y en `DIARIO.md`; las moléculas probadas sin éxito se recuerdan para no repetirlas. Modos de RAM
  (`mundo_mental/memoria_ram.py`, `python -m mundo_mental ram [bajo|medio|alto|auto]`, se aplican en la pasada
  siguiente sin parar nada). **Sin 3B** (decisión de Julián): el entrenamiento corre siempre sin modelo de
  lenguaje y todo lo que adopta sale de reglas escritas y aprendidas. Los modos deciden cuántas verificaciones van en
  paralelo y cuánto tiempo se dedica a nacer: `bajo` 1 (~0,3 GB), `medio` 2 (~0,6 GB), `alto` 4 (~1,2 GB), `auto`
  según la RAM libre en cada pasada.
- **Modelo propio v0 (15-dic, noche).** Primer cerebro propio, sin 3B: transformer de bytes de 5,07 M parámetros
  entrenado en Kaggle (T4, 11 min) con el autojuego (`entrenamiento/autojuego.py`: cada jugada aplicable probada en las
  652 funciones de los gimnasios, 1.907 pares). Lee la función y la DEFINICIÓN de la jugada, y predice si gana. En 132
  funciones que nunca vio: la jugada que pone primera gana en el **88 %** de las que tienen alguna ganadora, frente al
  56 % del orden fijo actual y el 60 % del azar; distingue si una función tiene arreglo con AUC 0,70. En jugadas
  nacidas que nunca vio: 9 de 9 (muestra pequeñísima). Ojo: la mejor época se eligió mirando la prueba (sesgo
  pequeño) y con 1.440 pares sobreajusta desde la época 12. Siguiente: más datos (cada nacimiento y cada pasada
  generan más), usarlo para ordenar las jugadas en el intensivo y en `nacer.py`, y búsqueda en árbol (encadenar
  jugadas). Métricas en `entrenamiento/modelo_propio/metricas_v0.json`.
- **Explorador v1 y v1.2 (16-dic).** v1: el mismo tipo de red, con preentreno en código Python y conjunto de 3
  semillas, medido con validación cruzada de 5 particiones agrupadas por familia de función (607 funciones reales,
  ninguna vista en el entrenamiento de su partición). La jugada que pone primera gana en el **89,6 %** (orden fijo
  65,1 %, azar 62,7 %); hacen falta 1,19 intentos de media frente a 1,50; cuando dice >0,9 acierta el 89,4 %; en
  jugadas nacidas que nunca vio, 86 %. Instalado en `modelos/cerebro/` (fuera de git) y conectado al taller y a
  `nacer.py`. v1.2 añadió 963 funciones sintéticas y 9.745 mutantes (12.750 pares) y **no mejoró** (88,7 %): más datos
  parecidos no enseñan más; lo que falta son funciones de verdad distintas. Problema práctico: en este PC cada consulta
  tarda ~20 s con el entrenamiento en marcha, más que verificar las jugadas. Por eso solo se consulta cuando ahorra
  algo, y se entrenan alumnos más pequeños (v1.3 y v1.4) para que el explorador sea rápido.

## Curiosidad de verdad: medir antes de creer (2026-12-16)

Lluvia de ideas para que Curiosidad experimente en vez de disparar al azar. Se probaron las cuatro más baratas; cada una
con su medida, y solo se adopta lo que gana.

| Idea | Medida | Resultado | Decisión |
|---|---|---|---|
| Probar exhaustivamente las entradas pequeñas y guiar el fuzzing por cobertura | `entrenamiento/precision.py`: 231 mutantes que rompen 60 funciones | La batería actual ya caza 197 de 197 cazables; los 34 vivos son equivalentes (3.000 entradas a fuerza bruta no los distinguen). Ninguna variante caza uno más | Descartado (coste sin ganancia) |
| Progreso de aprendizaje por zona (Oudeyer) para elegir qué intentar | `mundo_mental/fiebre.py`, validación retrospectiva sobre 2.250 intentos | Zonas de peso alto 69 % de adopción frente a 67 %: no predice | Queda como herramienta; no se usa en el plan |
| Ideas por 1.000 intentos | `fiebre.ideas_por_mil_por_dia`, en `entrenamiento/informe.py` | 599 el 15/12 → 228 el 16/12. Causa: 180 reintentos tras un fallo sin ningún cambio en `mundo_mental/` dieron 3 adopciones (ruido) | **Aburrimiento** (`entrenar.aburridas`): sin conocimiento nuevo no se reintenta; tras k fallos seguidos se exigen 2^(k-2) cambios |
| Condiciones aprendidas de los contraejemplos (CEGIS) | `entrenamiento/condiciones.py`: 94 neuronas en 853 sitios donde encajan | Ya aciertan el 96 %; con condiciones (dejando uno fuera) el 98 %: evitan 19 de 36 fallos y pierden 4 de 817 aciertos | Adoptado en 3 neuronas; `nacer.py` las conserva. Ninguna muere (todas aciertan en algún sitio) |

Lecciones:
- El cuello de botella ya no es la precisión del juez (caza todo lo cazable) ni la corrección de las neuronas (96 %):
  es **descubrir cosas nuevas**. Las neuronas aprendidas redescubren lo que ya cubren las reglas escritas.
- Sin modelo de lenguaje todo es determinista: repetir con el mismo conocimiento es tiempo perdido.
- Selección natural (`neuronas_muertas.json`): una neurona sin ningún acierto donde encaja muere y no vuelve a nacer;
  sus muertes y sus condiciones quedan en `DIARIO.md`.
- **Eurekas** (`entrenamiento/eurekas.py`, criterio de adopción real): de 241 funciones donde alguna neurona es
  correcta, 23 no tienen regla escrita que encaje; en 20 de ellas una regla escrita gana igualmente tras normalizar,
  1 no la resuelve nadie y **2 solo las resuelve una neurona aprendida** (`aprendida_0f0b60`: búsqueda lineal en un
  dict con `next(...)` → `in` + `+= 1`, +95 %). Matiz honesto: la neurona nació de una mejora que el 3B consiguió el
  14/12 en `frecuencias_get_a_busqueda`; en esa función el eureka es circular y en `primeros_unicos_get_a_busqueda`
  es transferencia de verdad. Es conocimiento del modelo **destilado** en una regla que ya no lo necesita, no una
  invención desde cero. Primer eureka medido: 1 transferencia real de 241.
- **Explorador v1.4 y caché (16-dic, tarde).** Alumno de 4 capas (d=192) con preentreno: el **89,8 %** de acierto en la
  primera jugada (v1: 89,6 %) y 3 veces más rápido en el PC (7,5 s frente a 22,6 s por función con el entrenamiento en
  marcha). El tiny (v1.3, 3,2 s) baja al 88,1 %. Instalado v1.4; v1 queda en `modelos/cerebro_v1_respaldo/`. Caché
  sqlite junto a los pesos: un ejercicio repetido pasa de 7,3 s a 0,5 s, y como el intensivo repite sus ~280
  ejercicios en cada pasada, desde la segunda el explorador sale casi gratis. Visto actuando en el entrenamiento real
  (`pulso.jsonl`: «[explorador] aprendida_9e3ee4, burbuja_a_sort…»). Fallo arreglado de paso: al recongelar el código a
  mitad de pasada, el entorno perdía el «sin modelo» y volvía a cargar el 3B; ahora `congelar_codigo` lo impone siempre.

## Generalizar: fundir neuronas en reglas con huecos (2026-12-16)

`mundo_mental/generalizacion.py` antiunifica (Plotkin) dos mejoras verificadas: donde sus árboles coinciden se
conserva el código y donde difieren dos expresiones queda un hueco que casa con cualquier expresión.
`entrenamiento/generalizar.py` ofrece cada regla general a las 652 funciones de los gimnasios y la evalúa (criterio de
adopción real) solo donde encaja y **ninguna de sus dos madres** encaja: cobertura nueva.

Primera medida (madres: 94 neuronas + 1.927 mejoras verificadas de la memoria y la fábrica): 42 reglas generales;
13 cubren funciones nuevas; **23 de 35 evaluaciones ganan (66 %)**; 9 reglas nacen (`reglas_generales.py`, que el
cirujano usa junto a las aprendidas). **2 eurekas de verdad**: `general_5dc1cb` aprendió a sacar del bucle una
invariante (`if c in list('aeiou')` → `s = set('aeiou')` antes del bucle) y resolvió `contar_vocales_set_a_lista_meter_invariante`
y `suma_digitos_meter_invariante`, que solo el 3B había resuelto (14/12) y que sin él fallaban 8 veces seguidas;
ninguna regla escrita a mano las resuelve. Es la primera vez que el sistema crea, sin modelo, una regla que cubre lo
que nadie le escribió ni le enseñó con un ejemplo de esa forma.

Desde ahora el entrenamiento generaliza en cada pasada, después de los nacimientos (lo ya evaluado no se repite).

## Supernova del 16-dic: arqueología, abstracciones de abstracciones y la librería estándar

Finalistas de la supernova (100+ ideas, 7 familias de técnicas): 1) arqueología de commits de expertos, 2) gimnasio
coevolutivo de composición anclado a código real, 3) abstracción recursiva, 4) árbol genealógico visible; salvaje:
el cirujano sobre la librería estándar de Python.

- **Arqueología** (`entrenamiento/arqueologia.py`): de los historiales de CPython (1.347 commits de rendimiento), sympy
  (1.179), networkx (231) y more-itertools (57) salen **1.189 funciones** que cambian en esos commits (pares lento →
  rápido escritos por expertos, con su contrato real). Clones parciales en `<HOME>\Proyectos\repos_ajenos`;
  las versiones se bajan por lotes (por argumentos: por stdin, en Windows, el `\r` las invalidaba). Pendiente: la
  verificación ejecuta código descargado y el modo automático la bloqueó; necesita permiso explícito de Julián.
  Los pares verificados entran en `nacer` y `generalizar` como «par humano real».
- **Abstracciones de abstracciones**: `generalizar.py` funde también las reglas generales ya nacidas (6 nuevas de
  segundo nivel posibles con 104 madres).
- **Librería estándar** (salvaje): de 425 funciones con bucles, 14 reciben propuestas; 1 «adoptable»
  (`typing._deduplicate_unhashable` → `dict.fromkeys`, +96 %) que en realidad es **falsa**: la función existe para
  elementos NO hashables y el juez solo la probó con números y textos. Lección: en código real el juez necesita
  entradas del contrato real (los tests del proyecto, llamadas reales), no solo las del sondeo; los pares de la
  arqueología lo traen de serie.

## Entradas reales, gimnasio real y genealogía (16-dic, noche)

- **Incidentes y protecciones.** Verificar código ajeno con entradas inventadas abrió páginas en el navegador
  (`webbrowser`) y una función de sympy pidió 21 GB: Windows se quedó sin memoria virtual y cayeron el escritorio y
  MacDock. Desde entonces: filtro de seguridad (`arqueologia.es_segura`: nada que toque navegador, archivos, red,
  procesos o consola), jaula (carpeta vacía propia) y **límite de 1,5 GB por subproceso del evaluador** (también en el
  entrenamiento normal; `MM_LIMITE_MEMORIA_MB`).
- **Verificación de la arqueología**: 19 pares de expertos verificados (de CPython: `textwrap.dedent` +87 %,
  `difflib.IS_LINE_JUNK` +75 %, `os.path.join` +54 %, `shlex.quote` +42 %...; sympy `gcd_terms` +28 %;
  more-itertools `ilen` +41 %). La mayoría de los de sympy no se podían probar: el juez no sabe inventar sus objetos.
- **Entradas reales** (`entrenamiento/entradas_reales.py` + `grabador_entradas.py`): los tests de cada proyecto se
  ejecutan grabando con qué argumentos llaman a las funciones candidatas; el evaluador trata esas entradas como el
  contrato (`ENTRADA_REAL`). Hace falta `hypothesis` para la suite de sympy y la versión en desarrollo de cada
  proyecto (`repos_ajenos/actual_*`; a sympy hay que darle un `sympy/_version.py`).
- **Gimnasio real** (`entrenamiento/gimnasio_real/`, generado por `gimnasio_real.py`): el ancla. 11 ejercicios =
  versiones lentas de esas mejoras de expertos, con lo que necesitan de su módulo importado de la versión instalada y
  el contrato sacado de la versión del experto. Entra en el entrenamiento intensivo. Si el sistema mejora en sus
  gimnasios y no aquí, se engaña a sí mismo.
- **Las moléculas de expertos no transfieren tal cual**: se probaron todas en los 652 ejercicios y ninguna encajó
  (son demasiado específicas de su función). Su valor está en el gimnasio real y como madres para generalizar.
- **Genealogía** (`entrenamiento/genealogia.py` → `genealogia.html`): de qué idea nació cada neurona y qué reglas
  generales nacieron de fundirlas, con los eurekas marcados; se rehace tras cada generalización.

## Paseo nocturno (16-dic): reglas que nadie escribió, por enumeración y por mutación

Paseo por biología, JEPA y síntesis de programas. Lo que más sirvió:

- **Ruler (OOPSLA 2021) y QuickSpec**: descubrir leyes enumerando términos pequeños y agrupándolos por su «vector
  característico» (salidas con las mismas entradas). Aplicado a rendimiento en `entrenamiento/identidades.py`: dentro
  de cada grupo, la forma lenta y la rápida dan una regla candidata, que se verifica con más entradas. Sin modelo:
  1.090 identidades de expresiones sobre listas y 956 sobre textos (p. ej. `max` o `0 in` de una lista sin repetidos
  = de la original; quitar repetidos a mano y contarlos = `len(set(...))`). Las de expresiones casi no aparecen en
  código real (escrito con bucles: 1 de 703 encaja), así que se enumeran también **bucles** al estilo real
  (acumulador, condición, acción, retorno): 57 pares sobre listas y 31 sobre textos (salir con `break` en cuanto se
  sabe la respuesta, hasta 760×; quitar repetidos al revés = `list(dict.fromkeys(xs))[::-1]`; construir al revés =
  `xs[::-1]`). Entran en `nacer.py` como «identidad descubierta». Se descartan las que devuelven la propia entrada en
  vez de una copia (aliasing que el juez no ve).
- **Duplicación y divergencia de genes**: `generalizacion.mutantes_con_hueco` copia cada neurona y convierte en hueco
  una subexpresión que aparece en los dos lados; la copia encaja donde la original no. `generalizar.py` las evalúa
  como a las generales (204 posibles con las madres actuales).
- **Ancla**: el gimnasio real da **0 de 11** en su primera pasada: el sistema aún no sabe hacer ninguna de las mejoras
  que hicieron los expertos de CPython. Es la línea base honesta.
- Descartado por ahora: JEPA (el trabajo que encontré, LLM-JEPA, es para modelos de lenguaje con datos texto-código;
  aquí no hay GPU ni ese tipo de datos), STOKE (búsqueda MCMC; caro en el i3 para funciones con bucles).
- Fuentes: Ruler https://arxiv.org/abs/2108.10436 · QuickSpec https://www.cse.chalmers.se/~jomoa/papers/quickspec-JFP.pdf ·
  Stitch https://arxiv.org/abs/2211.16605 · FunSearch https://www.nature.com/articles/s41586-023-06924-6 ·
  LLM-JEPA https://arxiv.org/abs/2509.14252 · STOKE https://arxiv.org/abs/1211.0557 ·
  neofuncionalización https://en.wikipedia.org/wiki/Neofunctionalization

### Primer eureka por enumeración (17-dic, madrugada)
`aprendida_545b03` nació de una identidad descubierta enumerando bucles (`identidades.py`): dos bucles anidados que
cuentan pares iguales ≡ `sum(c * (c - 1) // 2 for c in Counter(xs).values())`. Acelera `pares_iguales` (4,1× en la
versión con huecos) y **ninguna regla escrita a mano lo resuelve** (`eurekas.py`, que ahora cuenta como propias también
las reglas generales). El 3B la había resuelto en noviembre; sin modelo nadie lo hacía. Matiz honesto: la fórmula con
`Counter` estaba en el banco de formas rápidas de la gramática (escrito a mano); lo que el sistema descubrió solo es la
equivalencia con el doble bucle y que aplicarla acelera una función real. Esa noche nacieron otras 3 neuronas de
identidades (`deduplicar`, `conteo_distintos`) y 2 reglas generales de fundir/mutar identidades.

Después del eureka se quitaron las fórmulas escritas a mano del banco: las formas basadas en contar se componen desde
piezas mínimas (`c`, `c - 1`, `c + 1`, `1`, `2` con `*`, `// 2`, `% 2` y comparaciones, dentro de `sum/max/any` sobre
`Counter(xs).values()` o de selectores sobre `.items()`). La fórmula de pares iguales sale sola: `(c - 1) * c // 2`.

### Recuento completo de eurekas (17-dic, ~04 h)
`eurekas.py` sobre las 277 funciones de los gimnasios donde alguna regla propia (neurona o general) propone algo:
**8 eurekas** (ninguna regla escrita a mano consigue adoptarse; una propia sí). `general_5dc1cb` (sacar del bucle una
invariante) resuelve 4; `aprendida_0f0b60` (búsqueda lineal en dict → `in`) 2; `aprendida_65753b` `interseccion`;
`aprendida_545b03` `pares_iguales` (la de la enumeración). El 16 por la mañana eran 0. Además se añadieron dos
familias más al descubrimiento: prefijos (dos bucles → `accumulate` con sum/max/min) y dos listas (dobles bucles →
operaciones de conjuntos compuestas); en total ~780 pares descubiertos por enumeración.

### Redescubrir lo escrito a mano (17-dic, ~06 h)
Con las familias de frecuencias, prefijos, pares y dos listas, nacieron 14 neuronas de identidades descubiertas (115
neuronas en total). En las 6 funciones que aceleran (`frecuencias`, `primeros_unicos`, `prefijo_valores`,
`deduplicar`, `conteo_distintos`, `es_palabra_moda`) ya ganaba una regla escrita a mano (`counter_para_count`,
`suma_de_prefijo_en_bucle`, `unicos_con_fromkeys`...): no son eurekas, pero el sistema **redescubrió desde cero**,
enumerando y verificando, el conocimiento de esas reglas sin haberlas visto. Lo que hasta ahora escribíamos a mano,
ahora lo puede aprender solo.
- **Autonomía** (`entrenamiento/autonomia.py`, muestra de 80 funciones que resuelven las reglas escritas a mano): el
  sistema resolvería **31 (39 %)** solo con sus reglas propias (neuronas y generales). Es la medida de «borrar las
  reglas escritas y ver cuánto re-aprende»; debe subir.
- Autonomía repetida a las 8 h con la misma muestra: **40 %** (32 de 80). Familias añadidas por la mañana: frecuencias,
  join de texto, transformar/filtrar e invariantes (la versión con guarda `if xs else None` la elige la comparación de
  salidas, porque la otra falla con la lista vacía).
- **Explorador v1.5 y ejercicios el doble de rápidos (17-dic).** La fábrica de datos aportó 504 funciones reales
  nuevas; jugadas en Kaggle dieron 1.171 pares (+57 % de datos reales). Con ellas, v1.5 (mismo tamaño que v1.4) acierta
  la primera jugada en el **90,6 %** (v1.4: 89,8 %) sobre las mismas 607 funciones de prueba: mejora pequeña pero en la
  dirección que predecía v1.2 (lo que enseña son funciones distintas de verdad). Instalado; v1.4 en
  `modelos/cerebro_v14_respaldo/`. Además, sin modelo de lenguaje el Corazón ya no repite el camino entero en el
  taller cuando el clásico falla (solo repetía las mismas reglas): el ejercicio rechazado medio pasó de 25 s a ~11 s.
- Tercera medida de autonomía: **42 %** (34 de 80); 148 reglas propias (117 neuronas, 31 generales). El filtro por
  palabras necesarias de `generalizar` permitió evaluar muchas más reglas por pasada (8 generales nacidas de golpe).

### Búsqueda por comportamiento (17-dic, mañana)
`entrenamiento/comportamiento.py`: para cada función de un parámetro (lista o texto) se calcula su vector de salidas
con las entradas fijas de `identidades.py` y se busca en la tabla de expresiones enumeradas un grupo con el mismo
vector; la más rápida del grupo reescribe la función entera y pasa por el juez real. **65 de 75 coincidencias se
adoptan**, sin ninguna regla escrita (p. ej. `hay_duplicados` → `len(set(xs)) < len(xs)`, `ordenar_burbuja` →
`sorted(xs)`, `frecuencias` → `dict(Counter(xs))`). **6 eurekas** (ninguna regla escrita se adopta): dos nuevos,
`hay_duplicados` y `sin_repetir_ordenado`. Las adoptadas van como pares a `nacer.py`; el entrenamiento la ejecuta en
la fase de aburrimiento con las funciones que aún no ha mirado.
Ampliada después a dos listas (operaciones de conjuntos: 21 más), a listas de palabras y a un vocabulario de
respuestas por defecto para la lista vacía (`... if xs else 0`), suma de los únicos y el más común con desempate: **91
funciones reescritas** en total. Autonomía combinada (reglas propias o búsqueda por comportamiento) sobre la muestra de
80: **48-50 %** (solo reglas propias: 42 %).
Lista + número (con guardas para `k <= 0`), dos textos y vocabulario de palabras: **124 funciones reescritas**. La
búsqueda destapó un **hueco del juez**: aceptó `texto.count(sub)` para contar apariciones solapadas, porque sus casos
al azar casi nunca juntaban `"aaa"` y `"aa"`. Arreglado en `sondeo.py` (textos de alfabeto mínimo y parejas fijas
con solapamientos para funciones de dos textos; test `test_sondeo_textos.py`); las 124 adopciones se re-verificaron
con el juez corregido: 0 fallos. Ninguna neurona había nacido del par falso. Autonomía combinada: ~51 % (41 de 80).
- **Fragmentos** (`comportamiento.fragmentos`): bucles puros `r = inicio` + `for v in parámetro` dentro de funciones
  más grandes, sustituidos por `r = <expresión>`: 80 adopciones más. Destapó otro hueco del juez: **aliasing**
  (devolver la propia entrada en vez de una copia; comparar valores no lo ve). El juez ahora lo detecta (`_alias`;
  test en `test_sondeo_textos.py`), 4 adopciones se anularon y murió `aprendida_e94d8a` (`return lista`). Suite:
  487 tests en verde.
- Fragmentos sobre variables locales y bucles por índice (arreglado un fallo: `dir(__builtins__)` en un módulo
  importado no da los nombres integrados): **266 funciones** con solución por comportamiento. Autonomía
  combinada sobre la muestra de 80: **48 (60 %)**; al empezar el 17-dic, 39 %.

## Consolidación (17-dic, tarde): todo lo construido, medido y en su punto

| Pieza | Estado medido |
|---|---|
| Juez | caza 198 de 232 mutantes; los 34 vivos son equivalentes (igual que antes de los cambios de hoy). Dos huecos cerrados hoy: solapamientos en textos y aliasing |
| Neuronas | 179; aciertan en el 98 % de los 940 sitios donde encajan; ninguna condición nueva mejora eso validando dejando uno fuera; ninguna muere |
| Reglas generales | 34; aciertan en el 93,5 % de 556 sitios; `seleccion_generales.py` les da selección natural y condiciones (la peor, `general_53246a`, evita 14 de sus 34 fallos sin perder aciertos); ninguna muere |
| Búsqueda por comportamiento | 280 funciones con solución (expresiones, dos listas, lista + número, textos, fragmentos y programas de una pasada con estado); corre sola en el entrenamiento; registro de rechazadas para no re-juzgar |
| Autonomía (muestra fija de 80) | **61 %** en total; **50 % solo con reglas propias** (42 % por la mañana: las neuronas nacidas de los pares de comportamiento ya transfieren) |
| Tests | `test_descubrimiento.py` (identidades, comportamiento, arqueología), `test_sondeo_textos.py` (huecos del juez), suite completa en verde |

Pendiente de verdad (no de pulido): algoritmos que comparan vecinos o necesitan dos punteros, y el ancla de código real
de expertos (0 de 11).
- Recuento completo de eurekas (17-dic, tarde): **12 con reglas propias** (eran 8 de madrugada y 0 el 16 por la
  mañana) + 3 más que solo resuelve la búsqueda por comportamiento (`sin_repetir_ordenado`, `racha_mas_larga`,
  `primer_repetido`): **15 funciones que ninguna regla escrita a mano resuelve**. 199 neuronas.

## Ancla real y autonomía (17-dic, noche)

**Ancla** (`entrenamiento/ancla.py`; resuelta = la candidata se adopta en 2 de 3 medidas; mediana de mejora):

| Función (experto) | Mecanismo de Mundo Mental | Mejora | Experto |
|---|---|---|---|
| difflib.IS_LINE_JUNK | parámetro por defecto especializado + literales propios (`line.strip() in '#'`, la misma del experto) | +56 % | +75 % |
| shlex.quote | regex `[^...]` → `str.translate` sintetizado de la propia regex (mismos bytes que el experto) | +27 % | +42 % |
| textwrap.dedent | regex por líneas → métodos de texto (Codex, revisado) | +93 % | +87 % |
| _pylong.int_to_decimal_string | atajo por tamaño `bit_length() < 1000 → str(n)` (el umbral del experto) | +95 % | +72 % |
| ntpath._isreservedname | `devolver_condicion` (se adopta por simplificar; ganancia ≈ 0) | ±0 % | +13 % |
| copy.copy | `issubclass` sin `try` (Codex) | +3 % | +20 % |
| more_itertools.ilen | contar consumiendo con `deque(zip(it, count()))` (la del experto) | +30 % | +41 % |
| textwrap.indent | incrustar el `lambda` por defecto: gana en algunas medidas (+14/+20 %), no en 2 de 3 | — | +15 % |
| _pyrepl.wlen | atajo `len(s) == 1 → str_width(s)`: gana solo a veces; su ventaja depende de cuántas entradas son de un carácter | — | +16 % |
| dataclasses._astuple_inner | comprensión con temporal: +1-2 %, dentro del ruido | — | +2 % |

**7 de 10 robustas** (10 de 10 al menos en una medida). `gcd_terms` (sympy) salió del ancla: el cambio del experto
no era una optimización equivalente (`gcd_terms(x/2 + 1)` pasa de `(x + 2)/2` a `x/2 + 1`); entró porque el juez
solo sabía probarla con números.

**Autonomía oficial** (muestra fija de 80): **99 %** (79/80) con todos los mecanismos propios; **80 %** solo con
reglas propias. Mañana del 17: 42 %.

**Generalidad, honesta**: en 724 funciones de la stdlib que nunca se miraron, fuera de las del ancla no apareció
ninguna mejora nueva real; los mecanismos funcionan pero cubren pocos patrones. El juez se reforzó hoy cinco veces
(solapamientos, aliasing, diccionario de literales, mayúsculas, piezas fijas); cada refuerzo anuló adopciones falsas.

- **Sobre la versión del experto** (`ancla.py --sobre-expertos`): Mundo Mental mejora el código ya optimizado por el experto en **2 de 10** (`int_to_decimal_string` +70 %: atajo temprano para enteros pequeños, que el experto solo aplicaba dentro de su función auxiliar; `copy` +8 %).

### Ancla 10/10 (17-dic, madrugada del 18)
Midiendo con el entrenamiento congelado (`medir_tranquilo`: suspende y reanuda los procesos) y mayoría real de 3:
**10 de 10 resueltas en una medida y 9 de 10 en la siguiente** (`isreservedname` es la frágil: su ganancia es
≈0 %). Mundo Mental **supera al experto en 4**: `wlen` **+97 %** (experto +16 %; guarda nueva «ASCII imprimible →
len(s)»), `dedent` +92 % (+87 %), `int_to_decimal_string` +95 % (+72 %), `indent` +17-28 % (+15 %). Por debajo:
`IS_LINE_JUNK` +60 % (+75 %), `ilen` +33 % (+41 %), `quote` +32 % (+42 %), `copy` +10 % (+20 %), y `astuple_inner` e
`isreservedname` ≈0 % (adoptadas por simplificar). Medido: `t[-1:] in (...)` es MÁS lento que `t.endswith(...)` en
3.13 (0,143 s frente a 0,064 s por 2 M), así que la ganancia del experto en `isreservedname` no venía de ahí.
- Sobre la versión del experto, medida tranquila y mayoría de 3: Mundo Mental la mejora en **2 de 10** (`wlen` +43 % sobre el código del experto, `int_to_decimal_string` +74 %).

### Imports al módulo, guardas seguras y primera mejora nueva en la stdlib (18-dic)
- Las formas del vocabulario importaban en cada llamada (`__import__('itertools').count()`); ahora el import sube al
  módulo con alias (`from itertools import count as _mm_count`), como lo escribe un programador.
- **Guardas seguras**: un atajo no puede añadir errores que el original no tenía. Se comprueba con valores de muchos
  tipos (iteradores incluidos) o con los del tipo anotado. Cazó `operator.length_hint` (`len(obj)` delante de todo
  rompía los iteradores) y un atajo con `len()` en `ilen`.
- Librería estándar con todos los mecanismos: **primera mejora nueva real fuera del ancla**, `ast._pad_whitespace`
  +20 % (concatenar en bucle → lista + `join`). El resto: las del ancla (en 3.13 siguen las versiones viejas) y el
  falso positivo conocido de `typing._deduplicate_unhashable`, que solo cazarían entradas reales.

### Mecanismos que el sistema saca solo de los expertos (18-dic)
`entrenamiento/minar_mecanismos.py` (Codex, revisado): antiunifica las ediciones de 1.189 funciones de commits de
rendimiento en 27 plantillas con huecos, sin transformaciones escritas a mano. Con entradas reales de los tests de
CPython (`entradas_stdlib.py`) como contrato, la prueba sobre 724 funciones de la stdlib da **3 mejoras nuevas reales**
fuera del ancla: `ast._pad_whitespace` +29-36 % (lista + join), `dis.findlabels` +10 % (conjunto espejo) y
`dataclasses._astuple_inner` +18 % (plantilla minada: lista en vez de generador en un constructor). Cazadas dos
falsas de las plantillas minadas (`getopt.getopt`, `types.resolve_bases`: quitaban una copia defensiva `list(x)`);
regla nueva: nunca quitar una copia defensiva. Sigue colándose `typing._deduplicate_unhashable` (limitación conocida:
sus entradas grabadas no traen elementos no hasheables).
