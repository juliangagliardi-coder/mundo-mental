"""Taller: un modelo pequeño (3B) dividido en papeles cortos, con un crítico cuya única finalidad es romper.

Idea (VISION.md): el modelo falla cuando se le pide todo a la vez. Aquí cada papel responde una pregunta pequeña y el
código hace el trabajo pesado y verificable:

    juez (código)      ejecuta el original y muestra ejemplos reales de entrada → salida, con los casos raros.
    estratega (modelo) una sola frase: cómo calcular lo mismo más rápido.
    crítico del plan   ataca la frase con entradas concretas. No se le cree: el código ejecuta el ORIGINAL en esas
                       entradas y las convierte en ejemplos trampa con la salida verdadera para el obrero.
    obrero (modelo)    escribe la función siguiendo el plan y respetando todos los ejemplos.
    crítico del código ataca el código con entradas concretas. Tampoco se le cree: cada ataque (y variaciones que el
                       código deriva de él) se ejecuta contra original y candidato. Si rompe de verdad, el obrero
                       recibe el contraejemplo real; si no, la crítica se descarta. La discusión se gana con evidencia.
    fiscal (código)    la batería de fuzzing completa y la medición de velocidad (EvaluadorAislado).

Nosotros controlamos el contexto, así que la finalidad del crítico se fija desde la raíz: su prompt de sistema no le
pide opinar, le pide ganar encontrando un fallo, y solo puntúa una entrada ejecutable.
"""
from __future__ import annotations

import ast
import copy
import difflib
import inspect
import os
import random
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from . import estres
from .cirujano_ast import CirujanoAST
from .evaluador import EvaluadorAislado, InformeEvaluacion, _cargar_modulo, _repr, _resolver, paquete_de
from .modelos import ModeloCodigo, extraer_codigo
from .recetas import RecetarioAprendido, recetas_aplicables
from .tipos import CasoPrueba

# ------------------------------------------------------------------ prompts (inglés: el 3B lo entiende mejor)

SISTEMA_ESTRATEGIAS = (
    "You are a senior Python performance engineer. Give THREE genuinely different ways to compute exactly the same "
    "outputs faster (different algorithm or data structure each: e.g. scan from the other end and stop early, use "
    "a set/dict, use a built-in, compare only what matters, slice instead of building). One short sentence each, "
    "numbered 1-3. No code."
)
GRAMATICA_PLANES = r'''
root  ::= "1. " frase "\n2. " frase "\n3. " frase "\n"
frase ::= [^\n]+
'''
# Escalón «pasito a pasito» (VISION.md, punto 12): un 3B que reescribe desde cero reinterpreta la lógica (convertía
# «no poner coma mientras el texto siga vacío» en «quitar todos los vacíos» y no salía de ahí ni con contraejemplos).
# Si conserva el flujo de control y solo cambia lo lento, la lógica sobrevive.

SISTEMA_CRITICO = (
    "You are a ruthless tester. Your ONLY goal is to find inputs where the NEW code returns something different from "
    "the ORIGINAL code (or crashes). You win only with concrete inputs; opinions score zero. Think about: empty inputs, "
    "a single element, empty strings or zeros inside, duplicates, separators or special characters inside strings, "
    "negative numbers, mixed lengths, very long inputs (write them short: 'ab' * 500, [0] * 100, 'x' + 'y' * 300). "
    "Reply ONLY with lines of the form\n"
    "INPUT: <python literal>\n"
    "one per line, at most {n} lines."
)

SISTEMA_CRITICO_PLAN = (
    "You are a ruthless tester. A colleague will rewrite a function following a PLAN. Your ONLY goal is to find inputs "
    "where code following that plan would return something different from the ORIGINAL. Think about the edge cases "
    "the plan ignores. Reply ONLY with lines of the form\nINPUT: <python literal>\none per line, at most {n} lines."
)

SISTEMA_OBRERO = (
    "You are an expert Python programmer. Rewrite the function to be faster while returning EXACTLY the same result "
    "for every input, including every example shown. Keep the same name and parameters. Keep the original's "
    "conditions and control flow; change only the slow operations. Do NOT add input validation or type checks. "
    "Reply with only the function in a ```python block."
)


# Idea 1 de VISION.md en su forma real: el crítico SOLO puede escribir líneas `INPUT: <literal de Python>`. Antes,
# a veces contestaba con un bloque de código o prosa y sus ataques se perdían; con la gramática, llama.cpp descarta
# cada token que la violaría, así que todo lo que escribe es ejecutable (y no gasta tokens en adornos).
GRAMATICA_ENTRADAS = r'''
root   ::= linea linea? linea? linea? linea? linea?
linea  ::= "INPUT: " expr "\n"
expr   ::= term ( " + " term )*
term   ::= valor ( " * " [0-9]+ )?
valor  ::= lista | tupla | cadena | numero | "True" | "False" | "None" | dicc
lista  ::= "[" ( expr ( ", " expr )* )? "]"
tupla  ::= "(" ( expr "," ( " " expr ( ", " expr )* )? )? ")"
dicc   ::= "{" ( cadena ": " expr ( ", " cadena ": " expr )* )? "}"
cadena ::= "'" ( [^'\\\n] | "\\" [nt'\\] )* "'" | "\"" ( [^"\\\n] | "\\" [nt"\\] )* "\""
numero ::= "-"? [0-9]+ ( "." [0-9]+ )?
'''


# Conjunto de críticos por defecto en el camino real (Corazón): (con entradas de ejemplo, con diff, temperatura).
# Cada encuadre caza mutantes distintos (gimnasio del crítico); se prueban en orden hasta que uno rompe.
ENSAMBLE_CRITICOS = ((True, False, 0.7), (True, True, 0.8), (False, False, 0.9))


def _acepta_gramatica(modelo: Any) -> bool:
    try:
        return "gramatica" in inspect.signature(modelo.generar).parameters
    except (TypeError, ValueError):
        return False


@dataclass
class Ataque:
    """Una entrada propuesta por el crítico y lo que pasó al ejecutarla de verdad."""

    origen: str          # "plan" | "codigo" | "variacion" | "fiscal"
    entrada: str         # repr de los argumentos
    rompio: bool = False
    detalle: str = ""


@dataclass
class ResultadoTaller:
    exito: bool
    codigo: Optional[str] = None
    plan: Optional[str] = None
    receta: Optional[str] = None   # la receta que dio el plan (None si lo dio el estratega)
    escalon: Optional[Tuple[str, float]] = None  # mejor versión correcta aunque lenta (código, mejora)
    informe: Optional[InformeEvaluacion] = None
    llamadas_modelo: int = 0
    segundos: float = 0.0
    ataques: List[Ataque] = field(default_factory=list)
    pasos: List[Dict[str, Any]] = field(default_factory=list)

    @property
    def ataques_certeros(self) -> int:
        return sum(a.rompio for a in self.ataques)

    def resumen(self) -> Dict[str, Any]:
        mejora = _mejora(self.informe) if self.informe else None
        return {
            "exito": self.exito, "plan": self.plan, "receta": self.receta, "codigo": self.codigo, "mejora": mejora,
            "llamadas_modelo": self.llamadas_modelo, "segundos": round(self.segundos, 1),
            "ataques": len(self.ataques), "ataques_certeros": self.ataques_certeros,
            "ataques_por_origen": {o: [sum(a.origen == o for a in self.ataques),
                                       sum(a.origen == o and a.rompio for a in self.ataques)]
                                   for o in ("plan", "codigo", "variacion", "fiscal")},
            "pasos": self.pasos,
        }


# ------------------------------------------------------------------ utilidades puras (con tests)

TAMANO_MAXIMO = 200_000  # caracteres (o elementos) de una entrada expandida


def literal_ampliado(texto: str) -> Any:
    """Como ast.literal_eval, más `+` y `* entero`: el minilenguaje del crítico (VISION.md, idea 3).

    Con 120 tokens el 3B no puede escribir un texto de 2000 caracteres, pero sí `'x = 1\\n' * 900`. Solo se admiten
    literales y esas dos operaciones, con un tope de tamaño: no se ejecuta nada más.
    """
    def ev(nodo: ast.AST) -> Any:
        if isinstance(nodo, ast.BinOp) and isinstance(nodo.op, (ast.Add, ast.Mult)):
            a, b = ev(nodo.left), ev(nodo.right)
            if isinstance(nodo.op, ast.Mult):
                veces, base = (b, a) if isinstance(b, int) and not isinstance(b, bool) else (a, b)
                if not isinstance(veces, int) or isinstance(veces, bool) or not isinstance(base, (str, list, tuple)):
                    raise ValueError("solo secuencia * entero")
                if veces < 0 or veces > TAMANO_MAXIMO or len(base) * veces > TAMANO_MAXIMO:
                    raise ValueError("entrada demasiado grande")
                return base * veces
            if type(a) is not type(b) or not isinstance(a, (str, list, tuple, int, float)):
                raise ValueError("suma de tipos distintos")
            if isinstance(a, (str, list, tuple)) and len(a) + len(b) > TAMANO_MAXIMO:
                raise ValueError("entrada demasiado grande")
            return a + b
        if isinstance(nodo, ast.List):
            return [ev(e) for e in nodo.elts]
        if isinstance(nodo, ast.Tuple):
            return tuple(ev(e) for e in nodo.elts)
        if isinstance(nodo, ast.Dict):
            return {ev(k): ev(v) for k, v in zip(nodo.keys, nodo.values)}
        return ast.literal_eval(nodo)

    return ev(ast.parse(texto.strip(), mode="eval").body)


def parsear_entradas(texto: Optional[str], n_parametros: int, maximo: int = 6) -> List[Tuple[Any, ...]]:
    """Extrae las líneas `INPUT: <literal>` como tuplas de argumentos. Tolera prosa, viñetas y bloques de código.

    Con un solo parámetro, el literal ES el argumento (una lista no se desempaqueta). Con varios, debe ser una tupla
    (o lista) de esa longitud; también se acepta `f(a, b)` o `a, b`.
    """
    entradas: List[Tuple[Any, ...]] = []
    vistos = set()
    for linea in (texto or "").splitlines():
        linea = linea.strip().strip("`").lstrip("-*0123456789. ").strip()
        if linea.upper().startswith("INPUT"):
            linea = linea.split(":", 1)[1].strip() if ":" in linea else linea[5:].strip()
        elif not linea or linea[0] not in "[({'\"-0123456789" and not linea.startswith(("True", "False", "None")):
            continue
        if "(" in linea and linea.endswith(")") and linea.split("(", 1)[0].isidentifier():
            linea = linea.split("(", 1)[1][:-1]  # f(a, b) → a, b
            if n_parametros == 1:
                linea = linea.strip()
        try:
            valor = literal_ampliado(linea)
        except (ValueError, SyntaxError, MemoryError, RecursionError, TypeError, OverflowError):
            continue
        if n_parametros == 1:
            args = (valor,)
        elif isinstance(valor, (tuple, list)) and len(valor) == n_parametros:
            args = tuple(valor)
        else:
            continue
        clave = _repr(args)
        if clave in vistos:
            continue
        vistos.add(clave)
        entradas.append(args)
        if len(entradas) >= maximo:
            break
    return entradas


def mutaciones_de_estructura(texto: str) -> List[str]:
    """Variaciones de un texto con formato (líneas, `clave: valor`, bloques, viñetas), las que rompen parsers reales.

    El fuzzing aleatorio nunca forma estas estructuras y las variaciones triviales (vaciar, invertir) no las tocan:
    en `parsear_entradas` el crítico proponía líneas `INPUT: ...` correctas, pero el fallo estaba en las líneas SIN
    ese prefijo. Quitar el prefijo de cada línea es exactamente el movimiento que faltaba.
    """
    lineas = texto.splitlines()
    if not lineas:
        return []
    def unir(ls: List[str]) -> str:
        return "\n".join(ls) + ("\n" if texto.endswith("\n") else "")
    salida = [
        unir([l.split(":", 1)[1].strip() if ":" in l else l for l in lineas]),   # sin «clave:»
        unir([l.split(" ", 1)[1] if " " in l.strip() else l for l in lineas]),   # sin la primera palabra
        "```python\n" + texto.rstrip("\n") + "\n```",                            # dentro de un bloque
        "```\n" + texto.rstrip("\n") + "\n```",
        unir(["- " + l for l in lineas]),                                        # viñetas
        unir([f"{i}. {l}" for i, l in enumerate(lineas, 1)]),
        unir([l.lower() for l in lineas]),
        lineas[0], lineas[-1],                                                   # una sola línea
        unir(lineas[::-1]),                                                      # orden inverso
        unir(lineas + lineas[:1]),                                               # una línea repetida
        texto.replace("\n", "\r\n"),
        unir(["  " + l for l in lineas]),                                        # sangrado
    ]
    return [s for s in dict.fromkeys(salida) if s != texto]


def variaciones(args: Tuple[Any, ...], cuantas: int = 6, semilla: int = 0) -> List[Tuple[Any, ...]]:
    """El crítico del código amplificado: a partir de un ataque, variaciones deterministas que suelen romper código
    (vaciar, duplicar, insertar vacíos al principio y al final, invertir, recortar). Así una intuición del modelo
    («cadenas vacías») se convierte en varias entradas ejecutables."""
    rng = random.Random(semilla)
    salida: List[Tuple[Any, ...]] = []
    for i, valor in enumerate(args):
        candidatos: List[Any] = []
        if isinstance(valor, list):
            vacio = "" if any(isinstance(x, str) for x in valor) else 0
            candidatos += [[], valor[:1], valor + valor, [vacio] + valor, valor + [vacio], valor[::-1],
                           [vacio, vacio] + valor, valor[1:]]
        elif isinstance(valor, str):
            candidatos += ["", valor[:1], valor + valor, " " + valor, valor[::-1], valor.upper()]
            candidatos += mutaciones_de_estructura(valor)
        elif isinstance(valor, int) and not isinstance(valor, bool):
            candidatos += [0, -valor, valor + 1, valor - 1]
        for c in candidatos:
            nuevo = list(args)
            nuevo[i] = copy.deepcopy(c)
            if nuevo != list(args):
                salida.append(tuple(nuevo))
    rng.shuffle(salida)
    unicos, vistos = [], set()
    for a in salida:
        k = _repr(a)
        if k not in vistos:
            vistos.add(k)
            unicos.append(a)
    return unicos[:cuantas]


def elegir_ejemplos(fn: Callable[..., Any], entradas: Sequence[Tuple[Any, ...]], cuantos: int = 6,
                    largo_max: int = 60) -> List[Tuple[str, str]]:
    """El juez: llamadas reales al original, cortas y variadas, priorizando vacíos, repetidos y casos de un elemento."""
    def puntos(args: Tuple[Any, ...]) -> int:
        p = 0
        for v in args:
            if isinstance(v, (list, tuple, str)):
                if len(v) <= 1:
                    p += 2
                if isinstance(v, (list, tuple)) and any(x in ("", 0) or (hasattr(x, "__len__") and not len(x)) for x in v):
                    p += 3
                try:
                    if len(set(map(_repr, v))) < len(v):
                        p += 1
                except TypeError:
                    pass
        return p

    filas: List[Tuple[int, str, str]] = []
    vistos = set()
    for args in entradas:
        texto = _repr(args)
        if len(texto) > largo_max or texto in vistos:
            continue
        vistos.add(texto)
        try:
            salida = _repr(fn(*copy.deepcopy(args)))
        except Exception as err:  # noqa: BLE001
            salida = f"raises {type(err).__name__}"
        if len(salida) <= largo_max:
            filas.append((puntos(args), texto, salida))
    filas.sort(key=lambda f: (-f[0], len(f[1])))
    elegidos = filas[: cuantos // 2]
    resto = [f for f in filas if f not in elegidos]
    paso = max(1, len(resto) // max(1, cuantos - len(elegidos)))
    elegidos += resto[::paso][: cuantos - len(elegidos)]
    return [(t, s) for _, t, s in elegidos]


def pares_minimos(fn: Callable[..., Any], contraejemplo: Tuple[Any, ...], cuantos: int = 3,
                  largo_max: int = 60) -> List[Tuple[str, str]]:
    """El juez ante un fallo: el contraejemplo y vecinos suyos con la salida REAL del original, lado a lado.

    Un 3B no deduce la regla de un solo contraejemplo (repetía `if p` aunque se le dijera que fallaba); con pares
    que solo difieren en un detalle (['a', ''] → 'a,' junto a ['', 'a'] → 'a') la regla se ve.
    """
    filas: List[Tuple[str, str]] = []
    for args in [contraejemplo] + variaciones(contraejemplo, 12, semilla=7):
        texto = _repr(args)
        try:
            salida = _repr(fn(*copy.deepcopy(args)))
        except Exception as err:  # noqa: BLE001
            salida = f"raises {type(err).__name__}"
        if len(texto) <= largo_max and len(salida) <= largo_max:
            filas.append((texto, salida))
        if len(filas) > cuantos:
            break
    return filas


def lineas_cambiadas(original: str, nuevo: str, maximo: int = 12) -> Optional[str]:
    """Las líneas distintas entre dos versiones (normalizadas con ast.unparse), como `- vieja` / `+ nueva`.

    None si no se pueden comparar o si cambian más de `maximo` líneas (una reescritura completa: ahí el diff no ayuda).
    """
    try:
        a = ast.unparse(ast.parse(original)).splitlines()
        b = ast.unparse(ast.parse(nuevo)).splitlines()
    except SyntaxError:
        return None
    cambios = [linea for linea in difflib.ndiff(a, b) if linea[:1] in "+-" and linea[1:2] == " "]
    if not cambios or len(cambios) > maximo:
        return None
    return "\n".join(cambios)


def _huella(codigo: Optional[str]) -> Optional[str]:
    """Identidad de un código sin docstrings, comentarios ni espacios (dos versiones «iguales» dan la misma huella)."""
    if not codigo:
        return None
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return " ".join(codigo.split())
    for nodo in ast.walk(arbol):
        cuerpo = getattr(nodo, "body", None)
        if isinstance(cuerpo, list) and cuerpo and isinstance(cuerpo[0], ast.Expr)                 and isinstance(getattr(cuerpo[0], "value", None), ast.Constant) and isinstance(cuerpo[0].value.value, str):
            nodo.body = cuerpo[1:] or [ast.Pass()]
    return ast.dump(arbol)


def _mejora(informe: InformeEvaluacion) -> Optional[float]:
    """1 - mediana(candidato)/mediana(original): 0.3 = un 30 % más rápido; negativo = más lento."""
    if not informe.tiempos_original or not informe.tiempos_candidato:
        return None
    o = sorted(informe.tiempos_original)[len(informe.tiempos_original) // 2]
    c = sorted(informe.tiempos_candidato)[len(informe.tiempos_candidato) // 2]
    return round(1 - c / o, 3) if o > 0 else None


def linea_input(args: Tuple[Any, ...], n_parametros: int) -> str:
    """Una entrada como la escribiría el crítico: el argumento solo (un parámetro) o la tupla (varios)."""
    return "INPUT: " + (_repr(args[0]) if n_parametros == 1 and len(args) == 1 else _repr(tuple(args)))


def _llamada(nombre: str, args_repr: str, n_parametros: int) -> str:
    interior = args_repr[1:-1].rstrip(",") if args_repr.startswith("(") else args_repr
    return f"{nombre}({interior})"


# ------------------------------------------------------------------ el taller

class Taller:
    """Orquesta los papeles sobre UNA función de un módulo. `entradas`: semillas/batería de argumentos (tuplas)."""

    def __init__(self, modelo: ModeloCodigo, evaluador: Optional[EvaluadorAislado] = None,
                 intentos: int = 4, ataques_por_llamada: int = 4, criticar_plan: bool = True,
                 criticar_codigo: bool = True, mejora_minima: float = 0.10, reintentos_repetido: int = 2, usar_gramatica: bool = True, amplificar: bool = True,
                 usar_recetas: bool = True, mostrar_diff: bool = False,
                 muestras_formato: int = 2, variaciones_por_ataque: int = 10,
                 aprendido: Optional[RecetarioAprendido] = None, usar_reglas: bool = True,
                 max_candidatos_reglas: int = 4,
                 al_romper: Optional[Callable[[Tuple[Any, ...]], None]] = None, pasos_escalada: int = 0,
                 ensamble: Optional[Sequence[Tuple[bool, bool, float]]] = None,
                 informar: Callable[[str], None] = lambda _: None):
        self.modelo = modelo
        self.evaluador = evaluador or EvaluadorAislado(tiempo_limite_s=60, rondas=5, presupuesto_benchmark_s=4,
                                                          reintento_por_tiempo=3)
        self.rapido = EvaluadorAislado(tiempo_limite_s=20, rondas=1, presupuesto_benchmark_s=0.2, minimo_casos_validos=1)
        self.intentos = intentos
        self.ataques_por_llamada = ataques_por_llamada
        self.criticar_plan = criticar_plan
        self.criticar_codigo = criticar_codigo
        self.mejora_minima = mejora_minima
        self.reintentos_repetido = reintentos_repetido
        self.usar_gramatica = usar_gramatica
        self.amplificar = amplificar
        self.usar_recetas = usar_recetas
        self.mostrar_diff = mostrar_diff
        self.muestras_formato = muestras_formato
        self.variaciones_por_ataque = variaciones_por_ataque
        self.aprendido = aprendido
        self.usar_reglas = usar_reglas
        self._lento = ""  # dónde es lento el original (ver `_ejecutar`), para los prompts
        # Pista del explorador (entrenamiento/explorador.py) para el estratega; la pone el entrenamiento en un A/B.
        self.pista = os.environ.get("MUNDO_MENTAL_PISTA", "").strip()
        self._mejor_regla: Optional[Tuple[str, float]] = None  # (código, mejora) de la mejor regla insuficiente
        self.max_candidatos_reglas = max_candidatos_reglas
        self.al_romper = al_romper  # recibe cada contraejemplo real (p. ej. para guardarlo en la batería futura)
        self.pasos_escalada = pasos_escalada  # ediciones pequeñas tras el éxito o desde el escalón (0 = no)
        self.ensamble = list(ensamble) if ensamble else None  # (con formato, con diff, temperatura) por crítico
        self.ruta_modulo: Optional[str] = None
        self.informar = informar

    # -- modelo
    def _pedir(self, res: ResultadoTaller, papel: str, sistema: str, usuario: str, temperatura: float,
               max_tokens: int, gramatica: Optional[str] = None) -> str:
        anterior = getattr(self.modelo, "max_tokens", None)
        if anterior is not None:
            self.modelo.max_tokens = max_tokens
        inicio = time.monotonic()
        try:
            if gramatica and self.usar_gramatica and _acepta_gramatica(self.modelo):
                texto = self.modelo.generar(sistema, usuario, temperatura, gramatica=gramatica) or ""
            else:
                texto = self.modelo.generar(sistema, usuario, temperatura) or ""
        finally:
            if anterior is not None:
                self.modelo.max_tokens = anterior
        res.llamadas_modelo += 1
        # La cola del prompt (lo que cambia entre intentos: fallos, trampas, escalón) para poder estudiar qué vio.
        res.pasos.append({"papel": papel, "segundos": round(time.monotonic() - inicio, 1), "respuesta": texto[:600],
                          "prompt_final": usuario[-700:]})
        self.informar(f"  [{papel}] {texto.strip().splitlines()[0][:110] if texto.strip() else '(vacío)'}")
        return texto

    # -- ejecución verificable
    def _comparar(self, fuente: str, candidato_modulo: str, nombre: str, entradas: Sequence[Tuple[Any, ...]],
                  evaluador: EvaluadorAislado) -> InformeEvaluacion:
        casos = [CasoPrueba(entrada=tuple(a)) for a in entradas]
        # `ruta_modulo`: para funciones reales del proyecto (imports relativos del paquete).
        return evaluador.evaluar(fuente, candidato_modulo, nombre, casos, ruta_modulo=self.ruta_modulo)

    def ejecutar(self, fuente_modulo: str, nombre: str, entradas: Sequence[Tuple[Any, ...]]) -> ResultadoTaller:
        res = self._ejecutar(fuente_modulo, nombre, entradas)
        if self.pasos_escalada > 0:
            self._pulir(res, fuente_modulo, nombre, [tuple(a) for a in entradas])
        return res

    def _pulir(self, res: ResultadoTaller, fuente_modulo: str, nombre: str, entradas: List[Tuple[Any, ...]]) -> None:
        """Escalada con ediciones pequeñas (mundo_mental/escalada.py) desde el éxito o desde el escalón verificado."""
        from .escalada import GRAMATICA_EDICIONES, con_docstring, escalar

        if res.exito and res.codigo:
            partida, mejora = res.codigo, (res.resumen()["mejora"] or 0.0)
        elif res.escalon:
            partida, mejora = res.escalon
        else:
            return

        def pedir(sistema: str, usuario: str) -> str:
            return self._pedir(res, "editor", sistema, usuario, 0.5, 140, gramatica=GRAMATICA_EDICIONES)

        def evaluar(codigo: str) -> Tuple[bool, Optional[float], str]:
            try:
                modulo = CirujanoAST.reemplazar_funcion_en_fuente(fuente_modulo, nombre, codigo)
            except Exception as err:  # noqa: BLE001
                return False, None, f"{type(err).__name__}: {err}"
            rapido = self._comparar(fuente_modulo, modulo, nombre, entradas, self.rapido)
            if rapido.estado != "equivalente":
                return False, None, self._describir_fallo(rapido, nombre, 1)
            informe = self._comparar(fuente_modulo, modulo, nombre, entradas, self.evaluador)
            return informe.estado == "equivalente", _mejora(informe), informe.estado

        escalada = escalar(partida, mejora, pedir, evaluar, pasos=self.pasos_escalada)
        res.pasos.append({"papel": "escalada", "pasos": escalada.pasos, "mejora_final": escalada.mejora})
        if not escalada.mejorado:
            return
        # Confirmación independiente del resultado final de la escalada (un peldaño pudo ser ruido).
        modulo = CirujanoAST.reemplazar_funcion_en_fuente(fuente_modulo, nombre, escalada.codigo)
        otra = self._comparar(fuente_modulo, modulo, nombre, entradas, self.evaluador)
        segunda = _mejora(otra) if otra.estado == "equivalente" else None
        if segunda is not None and segunda >= self.mejora_minima and segunda > mejora:
            res.exito, res.codigo, res.informe = True, con_docstring(escalada.codigo, de=partida), otra
            res.plan = (res.plan or "") + " + escalada"
            self.informar(f"  [escalada] {mejora:+.0%} → {segunda:+.0%}")

    def _ejecutar(self, fuente_modulo: str, nombre: str, entradas: Sequence[Tuple[Any, ...]]) -> ResultadoTaller:
        inicio = time.monotonic()
        res = ResultadoTaller(exito=False)
        self._mejor_regla = None
        # El original es código del proyecto (confiable): se carga en este proceso como módulo de verdad, con su
        # paquete para los imports relativos y resolviendo `Clase.metodo_estatico`.
        modulo = _cargar_modulo(fuente_modulo, self.ruta_modulo, paquete_de(self.ruta_modulo), "taller_original")
        original = _resolver(modulo, nombre)
        funcion = CirujanoAST.extraer_codigo_funcion(fuente_modulo, nombre)
        n_param = len(ast.parse(funcion).body[0].args.args)
        entradas = [tuple(a) for a in entradas]

        # 0) Cirujano determinista: si una regla conocida ya lo resuelve (verificado y medido), ni se llama al modelo.
        if self.usar_reglas:
            ganador = self._probar_reglas(res, fuente_modulo, nombre, funcion, entradas)
            if ganador is not None:
                res.segundos = time.monotonic() - inicio
                return res

        ejemplos = elegir_ejemplos(original, entradas)
        # Dónde es lento el original (estrés dirigido, sin modelo): el obrero y el estratega saben qué tienen que
        # acelerar en vez de adivinarlo (con entradas al azar, el camino lento ni siquiera se veía).
        self._lento = estres.explicar(estres.donde_es_lento(original, entradas, fuente_modulo, nombre), ingles=True)
        lecciones: List[Tuple[str, str]] = []  # trampas del crítico del plan y pares mínimos de cada fallo
        fallos: List[str] = []

        def tabla() -> str:
            vistos, filas = set(), []
            for t, s in ejemplos + lecciones[-10:]:
                if t not in vistos:
                    vistos.add(t)
                    filas.append(f"{_llamada(nombre, t, n_param)} == {s}")
            return "\n".join(filas)

        def aprender(informe: InformeEvaluacion) -> None:
            fallos.append(self._describir_fallo(informe, nombre, n_param))
            if informe.contraejemplo is not None:
                lecciones.extend(pares_minimos(original, tuple(informe.contraejemplo)))
                if self.al_romper is not None:  # crítico con memoria: la próxima batería lo incluirá
                    self.al_romper(tuple(informe.contraejemplo))

        # El plan lo pone el recetario si el código reconoce un patrón lento (sin gastar una llamada al modelo);
        # el estratega solo cuando no hay receta o se agotaron.
        recetas = recetas_aplicables(funcion) if self.usar_recetas else []
        res.pasos.append({"papel": "recetario", "recetas": [r.nombre for r in recetas]})
        if self._lento:
            res.pasos.append({"papel": "estres_dirigido", "lento": self._lento})

        def plan_de_receta() -> str:
            """La siguiente receta como plan, con un acierto real del proyecto si lo hay (de otra función)."""
            receta = recetas.pop(0)
            res.receta = receta.nombre
            texto = receta.texto()
            real = self.aprendido.ejemplo_para(receta.nombre, nombre) if self.aprendido else None
            if real:
                res.pasos.append({"papel": "recetario", "ejemplo_aprendido": receta.nombre})
                texto += "\n" + real
            return texto

        planes_estratega: List[str] = []

        def siguiente_plan(fallos_previos: Sequence[str] = ()) -> str:
            """Primero las recetas (sin llamar al modelo); luego los tres enfoques del estratega, uno a uno."""
            if recetas:
                return plan_de_receta()
            res.receta = None
            if not planes_estratega:
                planes_estratega.extend(self._estrategias(res, funcion, tabla(), fallos_previos))
            return planes_estratega.pop(0)

        plan = siguiente_plan()
        if self.criticar_plan:
            lecciones.extend(self._atacar_plan(res, funcion, plan, original, nombre, n_param))

        codigo_previo: Optional[str] = None
        # Huellas AST de cada código ya evaluado; la del original cuenta como juzgada: devolverlo tal cual no es una
        # mejora (pasó: «éxito» con el código original y un +13 % que era ruido de medición).
        juzgados: set = {_huella(funcion)}
        # Escalón verificado: la mejor versión CORRECTA aunque no bastante rápida. Los intentos siguientes parten de
        # ella en vez de volver al original (en prefijo_comun el 3B llegó a una correcta y luego la rompía al
        # empezar de cero).
        escalon: Optional[Tuple[str, float]] = None  # (código, mejora medida)
        if self._mejor_regla is not None:
            # Una regla dio una versión CORRECTA y algo más rápida, sin llegar al mínimo: el modelo parte de ella
            # (ya verificada) en vez del original.
            escalon = self._mejor_regla
            juzgados.add(_huella(escalon[0]))
            res.pasos.append({"papel": "escalon", "mejora": escalon[1], "origen": "regla"})
            res.escalon = escalon
        for intento in range(1, self.intentos + 1):
            if intento > 1 and intento % 2 == 1 and fallos and escalon is None:
                # Cada dos fracasos sin ninguna versión correcta: el plan quizá sea el problema → el siguiente.
                plan = siguiente_plan(fallos[-2:])
            temperatura = 0.2 + 0.15 * (intento - 1)
            codigo = self._obrero(res, funcion, plan, tabla(), fallos, codigo_previo, temperatura,
                                  escalon=escalon[0] if escalon else None)
            # Antirrepetición: el 3B devolvía el MISMO código tres veces seguidas. Un código ya juzgado no gasta un
            # intento: se vuelve a pedir enseguida, más caliente, diciéndole que esa versión exacta ya falló.
            for _ in range(self.reintentos_repetido):
                huella = _huella(codigo)
                if huella is None or huella not in juzgados:
                    break
                codigo = self._obrero(res, funcion, plan, tabla(), fallos + [
                    "You returned EXACTLY a version that already failed. Write a genuinely different one."],
                    codigo, min(1.0, temperatura + 0.35), escalon=escalon[0] if escalon else None)
            if not codigo:
                fallos.append("Your reply did not contain a valid Python function.")
                continue
            if _huella(codigo) in juzgados:
                continue
            juzgados.add(_huella(codigo))
            codigo_previo = codigo
            try:
                modulo_candidato = CirujanoAST.reemplazar_funcion_en_fuente(fuente_modulo, nombre, codigo)
            except Exception as err:  # noqa: BLE001
                fallos.append(f"Your code is not valid: {type(err).__name__}: {err}")
                continue

            # 1) Fiscal barato (sin modelo): toda la batería, casi sin medir. Si rompe, el crítico no hace falta.
            rapido = self._comparar(fuente_modulo, modulo_candidato, nombre, entradas, self.rapido)
            if rapido.estado != "equivalente":
                res.ataques.append(Ataque("fiscal", rapido.contraejemplo_repr or "", True, rapido.estado))
                aprender(rapido)
                continue
            # 2) El crítico: solo trabaja sobre código que ya pasó el fuzzing; lo que encuentre es mérito suyo.
            if self.criticar_codigo:
                rotura = self._atacar_codigo(res, funcion, codigo, fuente_modulo, modulo_candidato, nombre, n_param,
                                             muestras=entradas)
                if rotura is not None:
                    aprender(rotura)
                    continue
            # 3) Medición: equivalente no basta, tiene que ser más rápido.
            informe = self._comparar(fuente_modulo, modulo_candidato, nombre, entradas, self.evaluador)
            res.informe = informe
            if informe.estado != "equivalente":
                aprender(informe)
                continue
            mejora = _mejora(informe)
            if mejora is not None and mejora >= self.mejora_minima:
                # Segunda medición independiente: con la CPU compartida, una sola puede ser ruido.
                confirmacion = self._comparar(fuente_modulo, modulo_candidato, nombre, entradas, self.evaluador)
                segunda = _mejora(confirmacion) if confirmacion.estado == "equivalente" else None
                if segunda is not None and segunda >= self.mejora_minima:
                    res.exito, res.codigo, res.plan = True, codigo, plan
                    res.informe = confirmacion if segunda < mejora else informe
                    if self.aprendido and res.receta:
                        self.aprendido.anotar(res.receta, nombre, funcion, codigo, min(mejora, segunda))
                    break
                mejora = min(mejora, segunda) if segunda is not None else None
            lento = f"{-mejora:.0%} slower" if mejora is not None and mejora < 0 else "not faster"
            fallos.append(f"Your code is correct but {lento} than the original. Make it faster: fewer Python-level "
                          "loops, use built-ins, no extra checks.")
            if mejora is not None and (escalon is None or mejora > escalon[1]):
                escalon = (codigo, mejora)
                res.pasos.append({"papel": "escalon", "mejora": mejora})
                res.escalon = escalon
        res.plan = res.plan or plan
        res.segundos = time.monotonic() - inicio
        return res

    def _probar_reglas(self, res: ResultadoTaller, fuente_modulo: str, nombre: str, funcion: str,
                       entradas: Sequence[Tuple[Any, ...]]) -> Optional[str]:
        """Cada candidato del cirujano determinista pasa el mismo filtro que uno del modelo: fiscal y doble medición.

        Devuelve el nombre de la regla ganadora (y deja `res` con éxito) o None.
        """
        from .cerebro_propio import ordenar
        from .reglas import candidatos

        probados = []
        self._mejor_regla = None
        # El explorador (modelo propio) decide qué candidatos se prueban primero; sin pesos, el orden fijo.
        fijos = candidatos(funcion)
        # Si se van a probar todos, ordenar no ahorra nada y el explorador cuesta segundos: solo decide cuando sobra.
        ordenados = ordenar(funcion, fijos) if len(fijos) > self.max_candidatos_reglas else fijos
        if [r for r, _ in ordenados] != [r for r, _ in fijos]:
            self.informar(f"  [explorador] {', '.join(r for r, _ in ordenados[:self.max_candidatos_reglas])}"
                          f" (orden fijo: {', '.join(r for r, _ in fijos[:self.max_candidatos_reglas])})")
        for regla, codigo in ordenados[:self.max_candidatos_reglas]:
            try:
                modulo = CirujanoAST.reemplazar_funcion_en_fuente(fuente_modulo, nombre, codigo)
            except Exception:  # noqa: BLE001
                continue
            rapido = self._comparar(fuente_modulo, modulo, nombre, entradas, self.rapido)
            if rapido.estado != "equivalente":
                probados.append((regla, rapido.estado))
                continue
            informe = self._comparar(fuente_modulo, modulo, nombre, entradas, self.evaluador)
            mejora = _mejora(informe) if informe.estado == "equivalente" else None
            if mejora is not None and mejora >= self.mejora_minima:
                otra = self._comparar(fuente_modulo, modulo, nombre, entradas, self.evaluador)
                segunda = _mejora(otra) if otra.estado == "equivalente" else None
                if segunda is not None and segunda >= self.mejora_minima:
                    res.exito, res.codigo, res.receta = True, codigo, f"regla:{regla}"
                    res.plan = f"Cirujano determinista: {regla} (sin modelo)"
                    res.informe = otra if segunda < mejora else informe
                    res.pasos.append({"papel": "reglas", "ganadora": regla, "probadas": probados})
                    self.informar(f"  [reglas] {regla}: {min(mejora, segunda):+.0%} sin llamar al modelo")
                    return regla
                mejora = min(mejora, segunda) if segunda is not None else None
            if mejora is not None and mejora > 0 and (self._mejor_regla is None or mejora > self._mejor_regla[1]):
                self._mejor_regla = (codigo, mejora)  # correcta y algo más rápida: buen escalón para el modelo
            probados.append((regla, f"mejora {mejora}"))
        if probados:
            res.pasos.append({"papel": "reglas", "ganadora": None, "probadas": probados})
            self.informar(f"  [reglas] {len(probados)} candidatos sin éxito; pasa al modelo")
        return None

    # -- papeles
    def _estrategias(self, res: ResultadoTaller, funcion: str, ejemplos: str, fallos: Sequence[str] = ()) -> List[str]:
        """Tres enfoques DISTINTOS en una sola llamada (bajo gramática): más exploración por el mismo coste.

        En la prueba ciega el taller fallaba por falta de idea algorítmica (buscar desde el final, comparar solo los
        extremos…), no por corrección: con un solo plan, si era malo se perdían todos los intentos.
        """
        usuario = f"Function:\n```python\n{funcion}\n```\nReal behaviour:\n{ejemplos}\n"
        if self._lento:
            usuario += self._lento + "\n"
        if self.pista:
            usuario += f"Hint from a classifier (usually right, not always): {self.pista}.\n"
            res.pasos.append({"papel": "explorador", "pista": self.pista})
        if fallos:
            usuario += "Previous attempts failed:\n" + "\n".join(fallos) + "\nPropose NEW approaches.\n"
        usuario += "Three different approaches:"
        texto = self._pedir(res, "estratega", SISTEMA_ESTRATEGIAS, usuario, 0.6, 150, gramatica=GRAMATICA_PLANES)
        planes = [linea.split(".", 1)[1].strip() for linea in texto.splitlines()
                  if linea[:1].isdigit() and "." in linea[:3] and len(linea.split(".", 1)[1].strip()) > 8]
        if not planes:
            planes = [" ".join(texto.split())[:300] or "Use built-in functions instead of manual loops."]
        return [p[:300] for p in planes]

    def _atacar_plan(self, res: ResultadoTaller, funcion: str, plan: str, original: Callable[..., Any],
                     nombre: str, n_param: int) -> List[Tuple[str, str]]:
        usuario = (f"ORIGINAL:\n```python\n{funcion}\n```\nPLAN: {plan}\n"
                   f"Give inputs (the argument{'s as a tuple' if n_param > 1 else ''}) that break the plan.")
        texto = self._pedir(res, "critico_plan", SISTEMA_CRITICO_PLAN.format(n=self.ataques_por_llamada), usuario, 0.7, 120,
                           gramatica=GRAMATICA_ENTRADAS)
        trampas = []
        for args in parsear_entradas(texto, n_param, self.ataques_por_llamada):
            try:
                salida = _repr(original(*copy.deepcopy(args)))
            except Exception as err:  # noqa: BLE001
                salida = f"raises {type(err).__name__}"
            texto_args = _repr(args)
            if len(texto_args) <= 80 and len(salida) <= 80:
                trampas.append((texto_args, salida))
            res.ataques.append(Ataque("plan", texto_args, rompio=False, detalle=f"original → {salida}"))
        return trampas

    def _atacar_codigo(self, res: ResultadoTaller, funcion: str, codigo: str, fuente: str, modulo_candidato: str,
                       nombre: str, n_param: int,
                       muestras: Sequence[Tuple[Any, ...]] = ()) -> Optional[InformeEvaluacion]:
        """El crítico, o el conjunto de críticos si `self.ensamble` está definido.

        Medido en el gimnasio: cada encuadre (con o sin diff, con o sin entradas de ejemplo) caza mutantes DISTINTOS
        y el 3B varía mucho entre llamadas; ninguna variante sola pasó de 4/16 pero su unión llegó a 8/16. Por eso
        el conjunto prueba encuadres distintos hasta que uno rompe. Solo trabaja sobre código que ya pasó el fuzzing.
        """
        configuraciones = self.ensamble or [(True, self.mostrar_diff, 0.7)]
        for k, (con_formato, con_diff, temperatura) in enumerate(configuraciones):
            rotura = self._un_critico(res, funcion, codigo, fuente, modulo_candidato, nombre, n_param,
                                      muestras if con_formato else (), con_diff, temperatura, semilla=k)
            if rotura is not None:
                return rotura
        return None

    def _un_critico(self, res: ResultadoTaller, funcion: str, codigo: str, fuente: str, modulo_candidato: str,
                    nombre: str, n_param: int, muestras: Sequence[Tuple[Any, ...]], con_diff: bool,
                    temperatura: float, semilla: int = 0) -> Optional[InformeEvaluacion]:
        usuario = (f"ORIGINAL:\n```python\n{funcion}\n```\nNEW:\n```python\n{codigo}\n```\n"
                   f"Find inputs (the argument{'s as a tuple' if n_param > 1 else ''}) where NEW differs from ORIGINAL.")
        formato = [linea_input(a, n_param) for a in muestras if len(linea_input(a, n_param)) <= 160][:self.muestras_formato]
        if formato:
            # Con varios parámetros el 3B inventaba la forma (`(1, 2, 3)` para (texto, n, maximo)): se le enseñan
            # entradas reales bien formadas para que ataque VARIÁNDOLAS.
            usuario += "\nValid inputs look like this (vary them to attack):\n" + "\n".join(formato)
        cambios = lineas_cambiadas(funcion, codigo) if con_diff else None
        if cambios:
            # El código hace la parte difícil (encontrar QUÉ cambió); el crítico solo tiene que construir una entrada
            # que pase por esas líneas y haga que se comporten distinto.
            usuario += (f"\nThe ONLY lines that changed (- original, + new):\n{cambios}\n"
                        "Build inputs that reach these lines and make them behave differently.")
        texto = self._pedir(res, "critico", SISTEMA_CRITICO.format(n=self.ataques_por_llamada), usuario, temperatura,
                            120, gramatica=GRAMATICA_ENTRADAS)
        propuestas = parsear_entradas(texto, n_param, self.ataques_por_llamada)
        derivadas = [v for i, a in enumerate(propuestas)
                     for v in variaciones(a, self.variaciones_por_ataque, semilla=i + 100 * semilla)] \
            if self.amplificar else []
        # Por tandas, para atribuir cada fallo: primero las entradas del crítico, luego las variaciones que el código
        # deriva de ellas. (El sondeo del evaluador ya pasó en el fiscal barato, así que no contamina la cuenta.)
        for origen, tanda in (("codigo", propuestas), ("variacion", derivadas)):
            if not tanda:
                continue
            informe = self._comparar(fuente, modulo_candidato, nombre, tanda, self.rapido)
            for args in tanda:
                res.ataques.append(Ataque(origen, _repr(args)))
            if informe.estado in ("divergente", "error_candidato", "timeout", "crash"):
                res.ataques[-1].rompio = True  # la tanda rompió (el contraejemplo reducido va en el detalle)
                res.ataques[-1].detalle = informe.contraejemplo_repr or informe.estado
                return informe
        return None

    def _obrero(self, res: ResultadoTaller, funcion: str, plan: str, ejemplos: str, fallos: Sequence[str],
                previo: Optional[str], temperatura: float, escalon: Optional[str] = None) -> Optional[str]:
        usuario = f"Original:\n```python\n{funcion}\n```\nPlan: {plan}\nIt must satisfy ALL of these:\n{ejemplos}\n"
        if self._lento:
            usuario += self._lento + "\n"
        if escalon:
            usuario += (f"\nThis version is VERIFIED CORRECT (same results as the original) but not fast enough:\n"
                        f"```python\n{escalon}\n```\nStart from THIS version and make it faster without changing what "
                        "it returns. Change one thing at a time.\n")
            if previo and previo.strip() != escalon.strip() and fallos:
                usuario += f"\nYour last attempt FAILED: {fallos[-1]}\n"
        elif fallos:
            previo = previo or "(no valid code)"
            usuario += (f"\nYour previous version:\n```python\n{previo}\n```\nIt FAILED: {fallos[-1]}\n"
                        "Do not repeat that idea: start again from the ORIGINAL code and change only its slow part.\n")
        texto = self._pedir(res, "obrero", SISTEMA_OBRERO, usuario, temperatura, 400)
        return extraer_codigo(texto)

    @staticmethod
    def _describir_fallo(informe: InformeEvaluacion, nombre: str, n_param: int) -> str:
        if informe.contraejemplo_repr:
            llamada = _llamada(nombre, informe.contraejemplo_repr, n_param)
            obtenido = informe.salida_obtenida or informe.error or "?"
            return f"{llamada} must return {informe.salida_esperada} but yours returned {obtenido}."
        return f"{informe.estado}: {(informe.error or '')[:200]}"
