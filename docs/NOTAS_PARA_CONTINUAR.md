# Notas para continuar

Resumen de lo aprendido sobre este repo y del trabajo en curso, para retomarlo sin repetir explicaciones.

## Como esta armado

- **Tierra** (`mundo_mental/tierra_viva.py`) late en bucle. Tras N latidos tranquilos ejecuta un ciclo de trabajo (conceptos, tareas, presupuesto). Se detiene al crear el archivo `PARAR` en la raiz de la mente.
- **Banco de tareas** (`mundo_mental/banco_tareas.py`): cada `Tarea` tiene id, enunciado, funcion, pruebas visibles y ocultas, y una referencia. Grupos: base, extra, dificiles y lote2.
- **Visor** (`visor_mundo_mental.py` + `visor_pagina.py`): lee `.mente` en SOLO LECTURA, genera `visor.html` o lo sirve en 127.0.0.1. `construir_datos()` junta todo; `derivar()` calcula adoptadas, pendientes, atasco, serie y evidencia por componente.
- **Componentes que el visor reconoce:** Biblioteca, Corazon, Calles, Curiosidad, Evidencia, Observacion, Autoridad, Viabilidad, Tierra, Libro y Modelo local. Hoy solo Tierra deja huella clara en `ciclos.jsonl`.
- **Modelo local:** Qwen2.5-3B.

## Reglas de diseno acordadas

1. El visor no ejecuta nada ni escribe en la mente. Solo lee.
2. El usuario habla con Tierra por el buzon (archivos en `.mente/buzon/`), y Tierra decide si hace caso.
3. Las tareas del usuario entran al mismo banco y pasan por las mismas pruebas visibles y ocultas.
4. Todo cambio nuevo es opcional: sin los parametros nuevos, el comportamiento actual no cambia.

## Estado del trabajo

| Pieza | Estado |
|---|---|
| Tareas del usuario (`mundo_mental/tareas_usuario.py`) | PR #32, sin fusionar, tests sin correr |
| Buzon para conversar (`mundo_mental/buzon.py` + `tierra_viva.py`) | PR #33, sin fusionar, tests sin correr |
| Datos legibles (`visor_claro.py`) | Esta rama; falta conectarlo a la pagina |

## Pendientes

- Conectar un `respondedor` con el modelo desde `razonador.py` para que Tierra conteste con palabras (hoy contesta con un texto fijo).
- Pestanas del visor: Conversar, Ensenar y Experimentos. Requiere editar `visor_pagina.py` (la pagina HTML) y un servidor que acepte enviar mensajes al buzon.
- Reemplazar la grafica inicial por una con ejes con nombre ("Tareas aprendidas" vs "Ciclo"), usando `serie_legible()` y `titular()` de `visor_claro.py`.
- Convertir reglas en prosa (por ejemplo ajedrez) en pruebas `assert`: un modelo las propone y el usuario las revisa antes de que Tierra intente aprender.
- Que Curiosidad y el resto registren actividad propia para poder graficarla.

## Limites conocidos

- Un modelo de 3B puede programar un validador de reglas simple. Dibujar su propio tablero requiere antes aprender a generar interfaces: se plantea como una segunda tarea encadenada.
- Los tests de los PR pendientes no se han ejecutado todavia.
