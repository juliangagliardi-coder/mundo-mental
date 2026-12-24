# Mundo Mental

**Un optimizador de funciones Python que aprende solo y que no necesita un modelo de lenguaje.** Busca funciones lentas, genera versiones más rápidas o más simples con reglas sobre el árbol de sintaxis (AST), con reglas que él mismo aprendió ("neuronas") y con una búsqueda por comportamiento (adivinar qué hace la función por sus salidas y reescribirla), y solo adopta un cambio si un **juez** que ejecuta las dos versiones en un subproceso aislado comprueba que hacen lo mismo y que la nueva es de verdad más rápida (≥ 10 %) o más simple. Si algo falla, el archivo vuelve a su estado anterior. Un modelo de lenguaje local es opcional.

**Versión 1.0-rc2** (22 de diciembre de 2026). Todo número de abajo se midió **dos veces seguidas** con Python 3.13 y el PC en reposo, y se repite con comandos. Mundo Mental es un prototipo de investigación, no un producto terminado.

## Estado v1.0-rc2: qué funciona y qué no (cifras medidas)

| Qué | Resultado (dos corridas) | Cómo repetirlo |
| --- | --- | --- |
| Pruebas | **623 de 623**, las dos veces | `python -m pytest -q tests` |
| Juez ante mutantes | **198 de 236** cazados (196 divergentes, 1 timeout, 1 memoria). Los **38** vivos se comprobaron equivalentes: 20.000 entradas cada uno más un atacante dirigido, 0 contraejemplos (evidencia empírica, no demostración) | `python entrenamiento/precision.py` |
| Autonomía (80 funciones fijas por nombre) | **79 de 80** con todo lo que sabe; **56 de 80** solo con reglas que aprendió por sí mismo. **Cifras infladas: no prueban que generalice** (ver la corrección de abajo) | `python entrenamiento/autonomia.py` |
| Ancla: 10 funciones reales que expertos aceleraron (CPython, more-itertools) | mejora **9 y 8 de 10**, gana al experto en **6 de 10** y mejora el propio código del experto en **6 de 10** | `python entrenamiento/ancla.py` |
| Biblioteca estándar de Python | **8 mejoras en 724 funciones**, las mismas en las dos corridas; comprobadas además aparte, cada una contra su original con 20.000 entradas | `python entrenamiento/librerias.py` |
| Medición estable | 30 funciones × 5 corridas: 0 veredictos cambiantes (antes 1) | `python entrenamiento/estabilidad.py` |
| Reglas aprendidas | **443** neuronas y 32 reglas generales; se retiraron las que el juez actual refutó | `python entrenamiento/estado_entrenamiento.py` |
| Todo de una vez | — | `python entrenamiento/medir_todo.py` |

**Limitaciones que importan:**

- **CORRECCIÓN (24 de diciembre de 2026): las dos cifras de autonomía (79 y 56 de 80) están infladas.** Las reglas aprendidas de esta versión nombran a 37 de esas 80 funciones, porque nacieron de ellas o se comprobaron con ellas. Miden en parte lo que el sistema ya había visto, así que no deben leerse como capacidad ante funciones nuevas.
- **Las reglas propias no llegan a la meta** (56 de 80, no 76): para la mayoría de las que faltan ninguna regla aprendida encaja con su forma.
- **El ancla no es estable a 10 de 10**: oscila entre 8 y 9 por funciones marginales.

- **El ancla no mide generalidad pura.** Las plantillas minadas salen de commits de los mismos proyectos que el ancla usa como examen. La generalidad real la miden la biblioteca estándar (8 de 724) y el conjunto ciego del gimnasio vivo.
- **Gimnasio vivo (ejercicios nuevos y un conjunto ciego que nunca se entrena).** **Todavía no hay prueba de que el entrenamiento haga aprender algo nuevo**: tras 4 horas de entrenamiento, en los mismos 36 ejercicios ciegos pasa de 5 a 6 resueltos con reglas propias, dentro del ruido. Ver `docs/curva_aprendizaje.md`.
- **La equivalencia es empírica.** El juez compara salidas en las entradas que puede generar y atacar; no es una demostración. Hay funciones con tipos o dependencias que no entiende.
- **La medición de tiempos tiene ruido.** Algunas adopciones cercanas al 10 % cambian de una corrida a otra; por eso se usan tres medidas, mayoría y un test estadístico (bootstrap).
- El código de `entrenamiento/gimnasio_real/` incluye fragmentos de CPython y more-itertools bajo sus licencias: ver [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Una versión con todo el historial, los informes, las ideas y los datos de medición, pensada para que otras IAs lo revisen a fondo, está en el repositorio hermano **mundo-mental-completo**.

## Instalación

Requiere Python 3.10 o superior.

```bash
pip install -e ".[dev]"
```

`[dev]` añade pytest. Para cargar un modelo GGUF en proceso (opcional, necesita compilar `llama-cpp-python`) usa `".[llm]"`.

Quedan disponibles el comando `mundo-mental` y su equivalente `python -m mundo_mental`. Si tu shell no encuentra `mundo-mental`, la carpeta `Scripts` de Python no está en el `PATH`: usa la segunda forma.

## Uso

```bash
mundo-mental escanear                    # qué funciones se podrían mejorar, ordenadas por prioridad
mundo-mental evolucionar --simular       # intenta reformar la mejor candidata sin escribir nada
mundo-mental evolucionar deduplicar      # reforma una función concreta (o Clase.metodo_estatico)
mundo-mental evolucionar --taller        # el modelo trabaja en papeles cortos con recetas y un crítico (VISION.md)
mundo-mental daemon                      # por defecto híbrido: camino clásico primero y, si no lo logra, el taller (--clasico para solo el clásico)
mundo-mental daemon --ciclos 3 --simular # bucle autónomo; sin --ciclos corre hasta PARAR o Ctrl+C
mundo-mental estado                      # memoria, daemon, guardián y cirugías de este proyecto
mundo-mental tierra --sin-modelo         # orquestador Tierra sobre el banco de tareas
```

Todos aceptan `--proyecto` (raíz, por defecto `.`; la mente, memoria y bitácoras viven en `<proyecto>/.mente`); `escanear`, `evolucionar` y `daemon` también `--subdirectorio` (carpeta del código, por defecto `mundo_mental`: **si no existe el comando falla**, usa `--subdirectorio .` para escanear todo el proyecto; nunca se escanean `.venv`, `node_modules`, `build`, `site-packages`, etc.) y `--tests`. Una ruta de modelo GGUF relativa se busca en el proyecto, no en el directorio desde el que lances el comando. `estado` y `escanear` aceptan `--json`. Códigos de salida: `0` bien, `1` no se pudo / nada adoptado, `2` otro daemon ya opera sobre la mente.

### El modelo

La decisión del proyecto es **Qwen2.5-Coder 3B**. La forma más simple es [Ollama](https://ollama.com):

```bash
ollama pull qwen2.5-coder:3b
```

Si existe `modelos/qwen2.5-coder-3b-instruct-q4_k_m.gguf` en el proyecto, se carga **en proceso** (sin servidor; necesita `pip install -e ".[llm]"`, ya que usa `llama-cpp-python`). Si no, se usa `http://127.0.0.1:11434/v1` (la API compatible con OpenAI de Ollama). Si Ollama falla con `llama-server binary not found` (instalación incompleta), el modelo que descargó es un GGUF normal: cópialo desde `~/.ollama/models/blobs/` (el archivo de la capa `application/vnd.ollama.image.model` de su manifiesto) a esa ruta. Se configura con variables de entorno o `.mente/config.json` (el entorno manda):

| Variable | Significado |
|---|---|
| `MUNDO_MENTAL_PROVEEDOR` | `http` (por defecto), `gguf` (archivo en proceso) o `guionado` (respuestas fijas, sin LLM) |
| `MUNDO_MENTAL_MODELO`, `MUNDO_MENTAL_API_URL`, `MUNDO_MENTAL_API_KEY` | Servidor HTTP: `llama-server`, LM Studio, vLLM... |
| `MUNDO_MENTAL_GGUF` | Ruta del archivo `.gguf` (con el extra `llm`) |
| `MUNDO_MENTAL_RESPUESTAS` | JSON con una lista de textos, para el proveedor `guionado` (demos y tests) |

**Núcleo protegido:** por defecto el daemon no toca los archivos que deciden si un cambio se adopta o que protegen el código (`evaluador`, `sondeo`, `adopcion`, `curiosidad`, `autoridad`, `cirujano_ast`, `observacion`, `corazon`, `daemon`): dejar que el sistema reescriba a quien lo vigila anularía la red de seguridad. `--proteger ARCHIVO` añade más y `--incluir-nucleo` lo levanta. En simulación la bitácora (`.mente/daemon/bitacora.jsonl`) guarda el código propuesto para que lo revises.

Recomendación para empezar: trabaja con git limpio y usa primero `--simular`. Así cada cambio del daemon se puede revisar con `git diff` y deshacer con `git checkout`.

## Entrenamiento

`entrenamiento/gimnasio/` es un proyecto de juguete con 18 funciones puras, correctas y lentas (deduplicar, intersección, frecuencias, sumas acumuladas, ordenación por burbuja, prefijo común…), con su propia suite de tests. `entrenamiento/entrenar.py` lo recorre en rondas con el modelo real:

```bash
python entrenamiento/entrenar.py               # 3 rondas, los 18 ejercicios (≈20 min por ronda con el 3B)
python entrenamiento/entrenar.py --rondas 10
python entrenamiento/entrenar.py --funciones deduplicar,acumulados --rondas 1
python entrenamiento/entrenar.py --resumen     # tabla de adopción por ronda y por ejercicio
```

Cada ronda copia el gimnasio a `entrenamiento/.trabajo/` (las funciones vuelven a ser lentas) y ejecuta `mundo-mental evolucionar` sobre cada ejercicio, por el camino completo: evaluador aislado, dos mediciones, escritura y suite de tests. La mente (`entrenamiento/.mente/`) **no se borra entre rondas**: las reformas adoptadas quedan en su biblioteca y aparecen como ejemplos en los prompts siguientes, y los candidatos rechazados también se recuerdan (el modelo los ve como «ya probados» y, si los repite, no se vuelven a evaluar: se le pide otra muestra). Cada ronda corre sobre una copia congelada del paquete (`entrenamiento/.trabajo.codigo/`), así que se puede editar el código mientras entrena. Así el historial (`entrenamiento/.mente/historial_entrenamiento.jsonl`) muestra si la memoria ayuda al modelo. Con el 3B: de 7/12 en la primera ronda a 15–16/18 de forma estable desde la ronda 13, casi todas por velocidad. Dos ejercicios no salen nunca y sirven de control: `unir_con_comas` (el modelo insiste en un atajo incorrecto que el evaluador rechaza siempre) y `prefijo_comun` (hay margen real, pero el 3B no da con una versión correcta más rápida). No se reentrenan los pesos del modelo: lo que aprende es la memoria. Un proyecto tuyo puede aprovechar lo aprendido usando esa misma mente (`--mente entrenamiento/.mente`), a costa de compartir también su bitácora y sus respaldos.

## Visor: el cerebro 3D

```bash
mundo-mental visor                      # abre http://127.0.0.1:8765 en el navegador
mundo-mental visor --proyecto ruta/a/tu/proyecto --no-abrir
```

En Windows también vale doble clic en `abrir_visor.bat`. Es una página local (sin internet ni dependencias) con un cerebro 3D que se puede girar, acercar y tocar, y en el que **todo lo que se ve es un dato real**:

- **Cada neurona es una función** del código escaneado y vive dentro del volumen del cerebro, no sobre su superficie: cada módulo ocupa un área de su región y sus funciones se reparten por el grosor de la sustancia gris. Algunos módulos van a núcleos profundos: el genoma al hipocampo, la evidencia a la amígdala, `adopcion` (la decisión) al estriado, el Guardián al tálamo y el daemon al tronco. **Ninguna neurona es igual a otra**:
  - su tamaño depende de la longitud de su código, en escala logarítmica y con un mínimo visible;
  - su matiz va de cian, si sobre todo llama a otras funciones, a índigo, si sobre todo calcula en bucles;
  - sus dendritas tienen la forma de una neurona piramidal real, con una apical hacia la superficie y basales alrededor; cuántas son y si se bifurcan depende de sus parámetros y su complejidad;
  - **su luz late con un ritmo de 16 pulsos sacado de su propio flujo de control**: bucles, condiciones, retornos, llamadas y asignaciones, en el orden del código. La ficha de cada función lo dibuja (`▄▃▇▇▅▇██…`).

  El estado se lee por el color: blanca que respira, en reforma; verde menta, optimizada; violeta, rechazada. Los **recuerdos** de la biblioteca son puntos pequeños en el hipocampo.
- **Hemisferio derecho: el código de Mundo Mental** (la propia mente). **Izquierdo: el código que trabaja** (el gimnasio o tu proyecto). Si no hay código de Mundo Mental a la vista, el proyecto ocupa los dos.
- **Cada conexión es una llamada real** entre funciones, una cinta fina de luz con lógica anatómica: dentro de un módulo, un arco corto pegado a la corteza; de un sistema a otro, por haces de sustancia blanca que se agrupan como fascículos; de un hemisferio al otro, por el cuerpo calloso.
- **Cada región es un subsistema**: prefrontal = modelo, frontal = Corazón, parietal = evaluador, occipital = escáner y visor, temporal = memoria, cerebelo = Autoridad, tronco = daemon, tálamo = Guardián. Los giros siguen su orientación real (frontales de delante atrás, precentral y postcentral paralelos al surco central, temporales paralelos a Silvio) y los surcos mayores marcan el límite de cada sistema.
- **Cada impulso es una llamada real.** Los procesos de Mundo Mental (`evolucionar`, `daemon` y el propio `visor`) registran con `sys.monitoring` cada llamada entre funciones del paquete y la vuelcan cada medio segundo a `<mente>/actividad.jsonl` (`mundo_mental/actividad.py`). El visor dibuja un impulso solo cuando hay llamadas medidas:
  - las conexiones muy usadas disparan más a menudo; las poco usadas esperan su turno y acaban saliendo (hasta 150 impulsos en vuelo, para no saturar);
  - cada impulso consume al menos una llamada que ocurrió de verdad;
  - una llamada que el análisis estático no veía (por ejemplo, `self.modelo.generar`) aparece como conexión nueva.

  El subproceso del evaluador no se instrumenta, para no falsear el benchmark. Si no hay nada corriendo, solo se ve la actividad del propio visor leyendo el pulso. Los sucesos del pulso añaden el nombre de cada paso: cuando el modelo empieza a escribir, se lee `Corazon._reformar` → `Corazon._proponer` → `construir_prompt` → `ModeloLocalGGUF.generar`. Con `MUNDO_MENTAL_ACTIVIDAD=0` se desactiva el registro.
- **El cerebro cambia con el código**: una función nueva nace (crece, se enciende y extiende sus dendritas) y sus conexiones crecen desde quien llama; una función modificada destella y avisa a quien la llama; una función borrada se apaga y sus conexiones se retiran. Al entrar, el cerebro se arma módulo a módulo. Al seleccionar una neurona, salen impulsos hacia las funciones que llama y llegan desde las que la llaman.

Los paneles muestran los ocho sistemas con su actividad, las constantes (funciones, conexiones, recuerdos, cirugías, alarmas), el registro de sucesos, el historial del entrenamiento y la ficha de la función en curso con el código que propone el modelo. Desde la página se puede buscar una función (tecla `/`), lanzar una ronda de entrenamiento, simular la reforma de una función pura (clic en su neurona; no escribe nada) y repetir los últimos sucesos. Teclado: flechas para girar, `+`/`-` para acercar, espacio para el giro automático, `Esc` para cerrar la ficha. El fondo es código real del proyecto y el sonido se sintetiza en el navegador.

Rendimiento: WebGL 1 sin bibliotecas; los impulsos viajan dentro de los sombreadores (0,5 ms de CPU por fotograma) y la forma del cerebro se calcula una vez al cargar. Medido en un i3-1115G4 con gráfica integrada Intel UHD y 8 GB de RAM: 60 fps en calidad alta a 1366×768 **con el modelo 3B entrenando a la vez**. Si el equipo no llega, la calidad baja sola (resolución y número de puntos) y vuelve a subir cuando puede; también se puede fijar a mano.

Seguridad: el servidor solo escucha en `127.0.0.1`, rechaza peticiones con otro `Host` y las acciones exigen un token que solo conoce la página. Lo único que puede lanzar es el propio Mundo Mental (simulación o entrenamiento sobre la copia del gimnasio).

## Cómo funciona

```
escanear (AST) ─► triage ─► prompt general ─► modelo ─► candidato
                                                          │
        ┌─────────────── subproceso aislado, límite de tiempo ───────────────┐
        │ módulo original + módulo con el candidato → misma batería de casos │
        │ ¿equivalente? → contraejemplo mínimo si no → benchmark alternado   │
        └─────────────────────────────────┬──────────────────────────────────┘
                                          ▼
                 criterio de adopción: ≥10 % más rápido y gana 5/7 rondas
                 (o menos complejo sin ser más lento) y ≥20 entradas válidas,
                 confirmado en una segunda medición independiente
                                          ▼
            transacción física: respaldo → escritura atómica → suite del proyecto
                                          ▼
                    confirmar (y recordarlo)  ·  o  revertir + alarma
```

La reforma **solo opera sobre funciones puras**: de nivel superior o `@staticmethod`, sin E/S, sin estado global, sin no determinismo y sin mutar argumentos. Las demás quedan fuera del alcance (decisión de diseño: más seguro y sin trabajo manual por clase).

| Módulo (`mundo_mental/`) | Función |
|---|---|
| `escaner_ast`, `triage_evolutivo` | Análisis estático (complejidad, anti-patrones, pureza, grafo de llamadas) y elección del siguiente objetivo |
| `actividad` | Registro de las llamadas reales entre funciones del paquete (`sys.monitoring`), para el visor |
| `corazon`, `prompt_reforma`, `imports_conocidos` | El cirujano: construye el prompt desde los datos del triage y con llamadas reales al original (casos límite incluidos); en cada reintento añade el código y el motivo de los intentos rechazados y una pista genérica del fallo; recuerda entre sesiones lo ya rechazado; si el modelo repite un rechazado, devuelve el original o falla con la misma entrada que un intento anterior, pide otra muestra sin gastar el intento; acota el prompt al contexto del modelo; completa los imports de la biblioteca estándar que el modelo olvida; decide qué se aplica |
| `modelos` | Interfaz única `ModeloCodigo` (HTTP, GGUF, guionado) y extracción del bloque de código |
| `evaluador`, `curiosidad` | Evaluación en subproceso, fuzzing por tipos y reducción de contraejemplos (delta debugging) |
| `adopcion` | Criterio estadístico de adopción |
| `autoridad`, `cirujano_ast` | Transacciones físicas con respaldo, rollback, recuperación tras un cierre abrupto; edición quirúrgica del AST |
| `observacion` | Guardián: congela zonas ante alarmas y ejecuta la suite del proyecto (unittest o pytest) |
| `biblioteca_v3`, `genoma_vivo`, `evidencia` | La memoria única (SQLite + búsqueda por similitud), el envejecimiento por generaciones y la evidencia sellada |
| `daemon`, `cli` | El bucle autónomo (`PARAR`, presupuesto por función, candado de instancia única) y el comando |
| `pulso`, `visor` | El diario de eventos en vivo y el cerebro 3D que lo muestra en el navegador |
| `tierra`, `banco_tareas`, `razonador` | Orquestador que resuelve un banco de tareas de programación (con o sin LLM) |
| `sistema_nervioso` | Transporte de impulsos por prioridad. Probado, pero **no está conectado** al ciclo evolutivo |

El estado de cada mente vive en `<proyecto>/.mente/` (ignorado por git): `memoria/` (biblioteca), `daemon/` (estado, bitácora, candado), `autoridad/` (respaldos y libro de transacciones), `observacion/` (alarmas y zonas congeladas).

## Tests

```bash
pytest                    # todo (~2 min: varios tests lanzan subprocesos reales)
pytest -m "not lento"     # ciclo rápido de desarrollo (~10 s)
python -m pyflakes mundo_mental tests   # también lo comprueba tests/test_estilo.py
```

También funciona `python -m unittest discover -s tests` para los tests escritos como `unittest.TestCase`. Los de integración (`tests/test_fase4_integracion.py`) ejecutan el comando real sobre un proyecto sembrado con un modelo guionado, sin LLM.

## Estructura

- `mundo_mental/`: el paquete.
- `tests/`: pruebas (unittest y pytest).
- `docs/`: diseño de la Fase 3.
- `entrenamiento/`: el gimnasio de funciones lentas y el script de rondas de entrenamiento.
- `ejemplos/`: scripts de demostración antiguos. Se ejecutan con `python ejemplos/<nombre>.py`; no son parte del producto.
- `legado/`: instaladores antiguos que sobrescriben código. **No los ejecutes**; lee [legado/LEEME.md](legado/LEEME.md).

## Límites conocidos

- **El aislamiento es de proceso, no de seguridad.** El código que escribe el modelo se ejecuta en un subproceso con límite de tiempo, pero puede leer y escribir archivos o usar la red. No lo apuntes a un proyecto con datos que no puedas perder y usa siempre git.
- **La batería de pruebas se genera sondeando la función original** (en el subproceso): se prueba con varias familias de tipos y se conservan las que acepta de verdad. Así se evita deducir tipos por el nombre del parámetro, pero una función con parámetros de tipos propios (objetos de la aplicación) no se puede sondear y necesita entradas de ejemplo (si no, `bateria_insuficiente`). Las entradas de tipos que el original no acepta se comparan con tolerancia. La red final es la suite del propio proyecto: si es débil, un cambio incorrecto en un caso no sondeado podría pasar.
- **Las anotaciones de tipo acotan el contrato.** Si el original declara `texto: str`, las entradas de otros tipos no se comparan (aunque el original las «acepte» por casualidad). Una anotación incorrecta en el original deja esas entradas sin comprobar; sin anotaciones, cuenta todo lo que el original acepta.
- **Los tests no se reforman nunca.** Los archivos de `tests/`, `test_*.py`, `*_test.py` y `conftest.py` se escanean (para el grafo de llamadas) pero nunca son objetivo: son la red que valida cada cambio.
- **La pureza es una heurística estática.** No ve efectos escondidos dentro de las funciones a las que llama la función evaluada.
- **Comparación de resultados:** compara por igualdad, por `repr` y por estructura de atributos; objetos con identidad propia (archivos, hilos, generadores) no son comparables.
- **El modelo manda.** Probado de extremo a extremo con modelos reales, en un proyecto desechable con 4 funciones lentas. **Qwen2.5-Coder 3B** (versión actual, con sugerencias que conservan el contrato e historia de intentos): 3 de 4 adoptables (`deduplicar` +78 %, `interseccion` +98 % en el segundo intento tras ver su error, `contar_repetidos` +82 %; todas confirmadas en dos mediciones) y `unir_con_comas` rechazada con contraejemplo mínimo (una rareza con cadenas vacías que el modelo no ve). Antes, con la sugerencia «convierte la colección a set» a secas, el 3B proponía tres veces el mismo código que perdía el orden. **Qwen2.5-Coder 7B** (prueba parcial, 2 de 4 funciones): los mismos resultados que el 3B (`deduplicar` +71 % al primer intento, `interseccion` +98 % al segundo), pero en un equipo con 8 GB de RAM pagina a disco y tarda 15–26 minutos por función frente a menos de un minuto del 3B. Con 8 GB de RAM usa el 3B; el 7B pide unos 16 GB. **Qwen2.5-Coder 0,5B**: 0 de 4, con 12 candidatos incorrectos, todos rechazados. Es una muestra pequeña: no es una medida de calidad del modelo.
- **Carpetas sincronizadas (OneDrive, Dropbox...).** No pongas el proyecto ni `.mente/` en una: la sincronización puede bloquear o corromper `.git`, los respaldos y la base SQLite mientras el daemon escribe. Si lo haces, la base SQLite usa el modo de diario `DELETE` (más lento, pero seguro con la sincronización), aunque el resto sigue expuesto.
- Cada reforma ejecuta la suite completa del proyecto; con suites largas, el tiempo límite es de 10 minutos.
