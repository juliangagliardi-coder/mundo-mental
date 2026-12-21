# Diseño · Fase 3: ciclo evolutivo general

Propuesta para aprobar antes de escribir código. Objetivo de la fase (de `PLAN_MEJORAS.md`): que un daemon complete un ciclo real sobre una función sembrada con un anti-patrón, **sin prompts escritos a mano**, y que revierta correctamente un candidato malo.

## Qué falla hoy en `Corazon.ejecutar_reforma_fisica`

1. Prompts fijos: uno para `publicar` y otro que siempre pide «O(N²) → O(N) con un set». Ignora `instruccion_refactor` y los anti-patrones del triage.
2. Ejecuta el código del LLM con `exec` en el proceso principal: un bucle infinito cuelga todo.
3. Aísla la función del módulo: si llama a otra función del módulo, usa un import o es un método, el oráculo falla (`error_oraculo`).
4. Adopta aunque el candidato sea más lento. El benchmark usa 5 entradas pequeñas (donde O(N) y O(N²) no se distinguen) y 50 repeticiones sin control de ruido.
5. El modelo de 0,5B no refactoriza sin que se le dicte el cambio exacto.

## Diseño propuesto

### 1. Capa de modelos (`mundo_mental/modelos.py`)
- Interfaz única `ModeloCodigo` con `generar(sistema, usuario, temperatura) -> str | None`.
- Dos adaptadores: `ModeloLocalGGUF` (lo que hoy hace `CerebroLocal`, con la ruta del modelo configurable) y `ModeloHTTP` (cualquier servidor compatible con OpenAI: `llama-server`, Ollama, LM Studio; reutiliza `RazonadorHTTP`).
- Una sola función `extraer_codigo(texto)` (hoy está repetida en `CerebroLocal` y en `TierraViva`).
- Configuración por variables de entorno (`MUNDO_MENTAL_MODELO`, `MUNDO_MENTAL_API_URL`) o `.mente/config.json`. Presupuesto de llamadas por ciclo.
- `CerebroLocal` y `RazonadorHTTP` se mantienen como envoltorios de compatibilidad.

### 2. Prompt general (`mundo_mental/prompt_reforma.py`)
Se construye a partir de datos, sin casos especiales:
- El código actual de la función y su firma (contrato: mismo nombre, mismos argumentos, mismo resultado y mismas excepciones).
- `instruccion_refactor` y los anti-patrones detectados por el escáner (tipo, línea, sugerencia).
- Hasta 2 ejemplos de optimizaciones adoptadas antes sobre código parecido (`Corazon.ejemplos_previos`, ya en BibliotecaV3).
- La retroalimentación del intento anterior, si lo hubo: contraejemplo mínimo con salida esperada y obtenida, error, timeout, o «es más lento: X ms frente a Y ms».

Se eliminan los dos prompts escritos a mano.

### 3. Evaluación aislada en un trabajador persistente (`mundo_mental/evaluador.py`)
- Un **subproceso por candidato** (`multiprocessing`, contexto `spawn`) que recibe toda la batería de una vez, en lugar de un proceso por caso (en Windows cada `spawn` cuesta ~0,3 s).
- El trabajador carga el **módulo completo** dos veces desde texto: el original y el modificado (`CirujanoAST.reemplazar_funcion_en_fuente`). Así oráculo y candidato tienen sus imports, constantes y funciones auxiliares, y se resuelve el punto 3.
- Dentro del trabajador corren: la comparación caso a caso (salida, o tipo de excepción si el oráculo lanza), la reducción del contraejemplo (`ReductorContraejemplos`) y el benchmark. Devuelve un informe serializable.
- El padre impone un límite de tiempo global y mata el proceso si se excede. Es aislamiento de proceso, **no un sandbox de seguridad**: el código generado sigue pudiendo leer y escribir archivos. Se documentará así y se corregirá el comentario falso de «espacio de nombres estéril» en `curiosidad.py`.
- `TierraViva._ejecutar_pruebas` pasa a usar el mismo trabajador.

### 4. Criterio de adopción (`mundo_mental/adopcion.py`)
Un candidato se escribe en disco solo si cumple todo:
1. **Equivalencia** en toda la batería (incluidos los casos de estrés).
2. **Mejora medible**: el benchmark usa los casos de estrés (entradas grandes), alterna original y candidato en 7 rondas, y exige que la mediana del candidato sea al menos un 10 % menor y que gane en al menos 5 de las 7 rondas. O bien, alternativa, reduce la complejidad (ciclomática o cognitiva) sin ser más de un 2 % más lento.
3. **La suite de tests del proyecto pasa** con el archivo modificado (como hoy, con rollback físico de `Autoridad`).

Si no mejora, no se escribe: resultado `rechazado_sin_mejora`, que también se guarda en la biblioteca como intento. Umbral y rondas son configurables.

### 5. Métodos (pendiente de decisión del usuario, ver abajo)
- **Opción A (recomendada): solo funciones de nivel superior**, más métodos `@staticmethod` y métodos que no usan `self`. El triage filtra el resto (`incluir_metodos=False`, ya es el valor por defecto) y marca las funciones con efectos (I/O, `global`, mutación de argumentos) como no candidatas.
- **Opción B: también métodos con estado.** Requiere construir instancias de la clase con datos de prueba en el trabajador: no hay forma general de hacerlo, así que necesitaría «fábricas» declaradas a mano por clase. Mucho más trabajo y más frágil.

### 6. `Corazon` reorganizado
`ejecutar_reforma_fisica` se parte en pasos pequeños y probables por separado: `preparar` (código, batería), `proponer` (prompt + modelo), `evaluar` (trabajador), `decidir` (criterio), `aplicar` (transacción física + suite + biblioteca). La API pública actual se mantiene como envoltorio.

### 7. `DaemonEvolutivo` (`mundo_mental/daemon.py`)
Bucle: escanear → triage → elegir la mejor función no agotada → reforma → suite → confirmar o revertir → anotar → pausa.
- Se detiene si existe el archivo `.mente/PARAR` (y con Ctrl+C, de forma ordenada).
- Presupuesto de intentos por función (3 por defecto), persistido en `.mente/daemon/estado.json` y reiniciado si el código de la función cambia (por huella SHA-256). Lista de funciones ya intentadas y resultado de cada una.
- Candado de instancia única (`.mente/daemon/candado`) para que dos daemons no operen a la vez: evita también el caso de recuperación de transacciones entre instancias de `Autoridad`.
- Modo `--simular`: hace todo menos escribir en disco.
- Punto de entrada provisional `python -m mundo_mental.daemon`; el comando `mundo-mental daemon` llega en la Fase 4.

## Cómo se comprobará (terminado cuando)
Test de integración en un proyecto temporal con una función sembrada (`deduplicar` O(N²)) y su propia suite, usando un modelo falso (sin LLM):
- Candidato bueno → adoptado, escrito en disco y la suite pasa.
- Candidato con salida distinta → rechazado con contraejemplo mínimo, el archivo intacto.
- Candidato con bucle infinito → cortado por tiempo, el archivo intacto.
- Candidato equivalente pero más lento → `rechazado_sin_mejora`.
- Candidato que pasa la batería pero rompe la suite del proyecto → revertido por `Autoridad`.
- El daemon respeta `PARAR`, el presupuesto por función y el candado.

Además, una prueba manual documentada con un modelo real de 3B–7B.

## Orden de trabajo y modelo recomendado
| Paso | Contenido | Modelo |
|---|---|---|
| 3.1 | Capa de modelos y `extraer_codigo` | Sonnet 5.5 |
| 3.2 | Trabajador de evaluación aislado (+ Tierra) | Opus 5.5 |
| 3.3 | Criterio de adopción y benchmark | Opus 5.5 |
| 3.4 | Prompt general y `Corazon` reorganizado | Opus 5.5 |
| 3.5 | Filtro de funciones puras (opción A) | Sonnet 5.5 |
| 3.6 | `DaemonEvolutivo` | Sonnet 5.5 |
| 3.7 | Tests de integración y prueba con modelo real | Sonnet 5.5 |

Cada paso deja la suite en verde y va en su propio commit.

## Decisiones del usuario (2026-11-16)
1. **Diseño aprobado** tal como está.
2. **Alcance: opción A**, solo funciones puras (nivel superior y `@staticmethod`; las que tienen efectos quedan fuera).
3. **Modelo: Qwen2.5-Coder 3B** (≈2 GB) como modelo por defecto. El 0,5B queda solo para pruebas. La descarga la hace el usuario.
4. **OneDrive**: resuelto el 2026-11-16: el proyecto salió de OneDrive (decisión delegada por el usuario).
