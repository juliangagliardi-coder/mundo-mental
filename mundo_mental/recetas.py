"""Recetario: transformaciones de rendimiento que el CÓDIGO detecta en el AST, para que el modelo solo las aplique.

VISION.md, puntos 9 y 12: lo que puede decidir una regla no se le pregunta al modelo. Un 3B al que se le pide «hazlo
más rápido» inventa (y a menudo cambia la lógica); al que se le dice «este bucle concatena texto: junta las piezas en
una lista y únelas al final, así» acierta mucho más. Cada receta trae un ejemplo genérico de antes → después sobre
OTRO problema (no se le regala la solución, se le enseña el movimiento).
"""
from __future__ import annotations

import ast
from dataclasses import dataclass
from typing import Callable, List, Optional


@dataclass(frozen=True)
class Receta:
    nombre: str
    plan: str          # instrucción de una o dos frases para el obrero
    ejemplo: str       # antes → después, sobre un problema distinto
    detecta: Callable[[ast.FunctionDef], bool]

    def texto(self) -> str:
        return f"{self.plan}\nExample of this move on a DIFFERENT function:\n{self.ejemplo}"


def _bucles(fn: ast.AST) -> List[ast.AST]:
    return [n for n in ast.walk(fn) if isinstance(n, (ast.For, ast.While))]


def _concatena_en_bucle(fn: ast.FunctionDef) -> bool:
    """`x += algo` o `x = x + algo` dentro de un bucle, con x iniciada a "" (texto acumulado)."""
    textos = {t.id for n in ast.walk(fn) if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)
              and isinstance(n.value.value, str) for t in n.targets if isinstance(t, ast.Name)}
    for bucle in _bucles(fn):
        for n in ast.walk(bucle):
            if isinstance(n, ast.AugAssign) and isinstance(n.op, ast.Add) and isinstance(n.target, ast.Name) \
                    and n.target.id in textos:
                return True
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) \
                    and n.targets[0].id in textos and isinstance(n.value, ast.BinOp) and isinstance(n.value.op, ast.Add):
                return True
    return False


def _construye_prefijo(fn: ast.FunctionDef) -> bool:
    """Acumula caracteres de una secuencia indexada (`r = r + s[i]` o `r += c` con `c = s[i]`) y devuelve r."""
    return _concatena_en_bucle(fn) and any(isinstance(n, ast.Subscript) for b in _bucles(fn) for n in ast.walk(b)) \
        and any(isinstance(n, ast.Return) and isinstance(n.value, ast.Name) for n in ast.walk(fn))


def _in_sobre_lista_en_bucle(fn: ast.FunctionDef) -> bool:
    for bucle in _bucles(fn):
        for n in ast.walk(bucle):
            if isinstance(n, ast.Compare) and any(isinstance(op, (ast.In, ast.NotIn)) for op in n.ops) \
                    and isinstance(n.comparators[0], ast.Name):
                return True
    return False


def _bucles_anidados(fn: ast.FunctionDef) -> bool:
    return any(isinstance(m, (ast.For, ast.While)) and m is not b for b in _bucles(fn) for m in ast.walk(b))


def _indices_range_len(fn: ast.FunctionDef) -> bool:
    for n in ast.walk(fn):
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Call) and getattr(n.iter.func, "id", "") == "range" \
                and n.iter.args and isinstance(n.iter.args[-1], ast.Call) and getattr(n.iter.args[-1].func, "id", "") == "len":
            return True
    return False


def _bucle_de_busqueda(fn: ast.FunctionDef) -> bool:
    """Un `for` cuyo cuerpo es solo `if <comparación ==/!=>: <return o asignación>` (buscar o comparar uno a uno).

    Añadida DESPUÉS de la prueba ciega (en `ultimo_indice` el 3B encontró buscar desde el final, correcto, pero
    seguía siendo un bucle en Python y salía más lento): no cuenta como resultado ciego.
    """
    for n in ast.walk(fn):
        if not isinstance(n, ast.For) or len(n.body) != 1 or not isinstance(n.body[0], ast.If):
            continue
        si = n.body[0]
        if isinstance(si.test, ast.Compare) and any(isinstance(op, (ast.Eq, ast.NotEq)) for op in si.test.ops) \
                and all(isinstance(s, (ast.Return, ast.Assign, ast.Break)) for s in si.body):
            return True
    return False


def _pares_con_orden(fn: ast.FunctionDef) -> bool:
    """Doble bucle sobre pares i < j (el interior empieza en i + 1) que compara por ORDEN (<, >, <=, >=) dos elementos
    indexados: contar inversiones, menores a la derecha... Añadida el 2026-11-19, después de la prueba ciega."""
    for exterior in ast.walk(fn):
        if not isinstance(exterior, ast.For) or not isinstance(exterior.target, ast.Name):
            continue
        i = exterior.target.id
        for interior in ast.walk(exterior):
            if interior is exterior or not isinstance(interior, ast.For):
                continue
            it = interior.iter
            if not (isinstance(it, ast.Call) and getattr(it.func, "id", "") == "range" and it.args
                    and isinstance(it.args[0], ast.BinOp) and isinstance(it.args[0].left, ast.Name)
                    and it.args[0].left.id == i):
                continue
            for n in ast.walk(interior):
                if isinstance(n, ast.Compare) and len(n.ops) == 1 \
                        and isinstance(n.ops[0], (ast.Lt, ast.Gt, ast.LtE, ast.GtE)) \
                        and isinstance(n.left, ast.Subscript) and isinstance(n.comparators[0], ast.Subscript):
                    return True
    return False


def _rebanada_en_bucle(fn: ast.FunctionDef) -> bool:
    """Dentro de un bucle se copia un trozo de una lista o cadena con `x[a:b]` (cada copia cuesta O(n)), sin ser el
    `[::-1]` de comparar palíndromos. Añadida el 2026-12-14 por `pico`, atascado desde noviembre."""
    for bucle in _bucles(fn):
        for n in ast.walk(bucle):
            if (n is not bucle and isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice)
                    and isinstance(n.value, ast.Name) and n.slice.step is None
                    and (n.slice.lower is not None or n.slice.upper is not None)):
                return True
    return False


def _palindromos_por_fuerza_bruta(fn: ast.FunctionDef) -> bool:
    """Bucles anidados que cortan `t[i:j]` y lo comparan con su reverso `[::-1]`: O(n^3)."""
    if not _bucles_anidados(fn):
        return False
    return any(isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice) and n.slice.lower is None
               and n.slice.upper is None and isinstance(n.slice.step, ast.UnaryOp)
               for n in ast.walk(fn))


RECETAS: List[Receta] = [
    Receta(
        "expandir_desde_el_centro",
        "Checking every substring t[i:j] against its reverse is O(n^3). Instead, take each of the 2n-1 centres (each "
        "character, and each gap between two characters) and expand outwards while the characters on both sides are "
        "equal: every successful step is exactly one more palindrome around that centre. O(n^2) with no copies.",
        "BEFORE (length of the LONGEST palindromic substring):\n    best = 0\n    for i in range(len(t)):\n"
        "        for j in range(i + 1, len(t) + 1):\n            s = t[i:j]\n            if s == s[::-1]:\n"
        "                best = max(best, j - i)\n    return best\n"
        "AFTER:\n    best = 0\n    for centro in range(2 * len(t) - 1):\n        izq, der = centro // 2, (centro + 1) // 2\n"
        "        while izq >= 0 and der < len(t) and t[izq] == t[der]:\n            best = max(best, der - izq + 1)\n"
        "            izq -= 1\n            der += 1\n    return best",
        _palindromos_por_fuerza_bruta,
    ),
    Receta(
        "ordenados_con_bisect",
        "The double loop compares every pair i < j by ORDER: O(n^2). Walk the list once (from the right if you count "
        "things to the right) keeping a SORTED list of the elements seen; bisect.bisect_left / bisect_right tell how "
        "many seen elements are smaller / not greater in O(log n), and bisect.insort adds the current one. Keep the "
        "exact comparison (< vs <=) of the original.",
        "BEFORE (count, for each position, the LARGER elements to its LEFT):\n    out = []\n"
        "    for i in range(len(xs)):\n        c = 0\n        for j in range(i):\n            if xs[j] > xs[i]:\n"
        "                c += 1\n        out.append(c)\n    return out\n"
        "AFTER:\n    import bisect\n    seen = []\n    out = []\n    for x in xs:\n"
        "        out.append(len(seen) - bisect.bisect_right(seen, x))\n        bisect.insort(seen, x)\n    return out",
        _pares_con_orden,
    ),
    Receta(
        "unir_al_final",
        "The loop builds a string with +=, which is slow. Collect the pieces in a list and join them ONCE at the end. "
        "If a condition depends on the accumulated text (e.g. `if text:`), keep that exact meaning with a variable "
        "that tracks it (e.g. a boolean set when a non-empty piece is added).",
        "BEFORE:\n    out = ''\n    for w in words:\n        if out:\n            out += ' '\n        out += w.upper()\n"
        "    return out\nAFTER:\n    pieces = []\n    started = False\n    for w in words:\n        s = w.upper()\n"
        "        if started:\n            pieces.append(' ')\n        pieces.append(s)\n        started = started or s != ''\n"
        "    return ''.join(pieces)",
        _concatena_en_bucle,
    ),
    Receta(
        "cortar_en_vez_de_acumular",
        "Do not build the result character by character. Find the index where the loop would stop and return a "
        "slice of the first sequence (s[:i]); compare positions with zip(*seqs) or a single min-length loop.",
        "BEFORE:\n    res = ''\n    for i in range(len(a)):\n        if i >= len(b) or a[i] != b[i]:\n            return res\n"
        "        res = res + a[i]\n    return res\nAFTER:\n    for i, (x, y) in enumerate(zip(a, b)):\n"
        "        if x != y:\n            return a[:i]\n    return a[:min(len(a), len(b))]",
        _construye_prefijo,
    ),
    Receta(
        "conjunto_para_pertenencia",
        "Membership tests (`in`) on a list inside a loop are slow. Build a set ONCE before the loop and test against "
        "it, keeping the original order of the output.",
        "BEFORE:\n    out = []\n    for x in xs:\n        if x not in out:\n            out.append(x)\n"
        "AFTER:\n    seen = set()\n    out = []\n    for x in xs:\n        if x not in seen:\n            seen.add(x)\n"
        "            out.append(x)",
        _in_sobre_lista_en_bucle,
    ),
    Receta(
        "un_solo_recorrido",
        "There is a loop inside a loop. Replace the inner loop with a built-in (all/any/min/max/sum), a set or a "
        "collections.Counter computed once, so the data is walked once.",
        "BEFORE:\n    for x in xs:\n        ok = True\n        for y in xs:\n            if y > x:\n                ok = False\n"
        "        if ok:\n            return x\nAFTER:\n    return max(xs) if xs else None",
        _bucles_anidados,
    ),
    Receta(
        "empujar_a_c",
        "This loop searches or compares element by element in Python, which is slow. Replace it with a method that "
        "runs in C: list.index, str.find/rfind, str.count, `in`, any/all, min/max, sorted, str.join. Reproduce the "
        "'not found' case EXACTLY like the original (try/except ValueError, or a check before).",
        "BEFORE:\n    for i in range(len(xs)):\n        if xs[i] == v:\n            return i\n    return -1\n"
        "AFTER:\n    try:\n        return xs.index(v)\n    except ValueError:\n        return -1",
        _bucle_de_busqueda,
    ),
    Receta(
        "indices_en_vez_de_rebanadas",
        "A slice like xs[:i] or xs[i + 1:] inside the loop COPIES the list on every iteration: O(n^2). Do not build the "
        "slices: their length is known (i, len(xs) - i - 1) and their elements next to position i are xs[i - 1] and "
        "xs[i + 1]. Rewrite the conditions with indexes, keeping exactly the same edge cases (first and last "
        "position, empty input).",
        "BEFORE (first position whose element is SMALLER than both neighbours):\n    for i in range(len(xs)):\n"
        "        antes = xs[:i]\n        despues = xs[i + 1:]\n"
        "        if (not antes or antes[-1] > xs[i]) and (not despues or despues[0] > xs[i]):\n            return i\n"
        "    return -1\n"
        "AFTER:\n    n = len(xs)\n    for i in range(n):\n"
        "        if (i == 0 or xs[i - 1] > xs[i]) and (i == n - 1 or xs[i + 1] > xs[i]):\n            return i\n"
        "    return -1",
        _rebanada_en_bucle,
    ),
    Receta(
        "iterar_directo",
        "Avoid `for i in range(len(...))` with indexing: iterate over the items directly, or use zip/enumerate.",
        "BEFORE:\n    total = 0\n    for i in range(len(xs)):\n        total += xs[i] * ws[i]\nAFTER:\n"
        "    total = sum(x * w for x, w in zip(xs, ws))",
        _indices_range_len,
    ),
]


def recetas_aplicables(funcion: str) -> List[Receta]:
    """Las recetas cuyo patrón aparece en la función, de la más específica a la más general."""
    try:
        fn = next(n for n in ast.walk(ast.parse(funcion)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
    except (SyntaxError, StopIteration):
        return []
    aplicables = [r for r in RECETAS if r.detecta(fn)]
    # La receta específica de prefijos ya cubre la de concatenar: no ofrecer las dos a la vez.
    if any(r.nombre == "cortar_en_vez_de_acumular" for r in aplicables):
        aplicables = [r for r in aplicables if r.nombre != "unir_al_final"]
    return aplicables


class RecetarioAprendido:
    """Los aciertos reales del taller, por receta: el sistema aprende de su propia experiencia (VISION.md, 7 y 8).

    Cada vez que una receta lleva a una reforma adoptada, se guarda el antes → después. Cuando la misma receta se
    aplica a OTRA función, el obrero recibe ese ejemplo verdadero del proyecto además del genérico. Nunca el de la
    misma función: sería regalarle la respuesta a una función que ya se resolvió.
    """

    MAX_LINEAS = 25

    def __init__(self, ruta):
        from pathlib import Path
        self.ruta = Path(ruta)

    def anotar(self, receta: str, funcion: str, antes: str, despues: str, mejora: Optional[float]) -> None:
        import json
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        fila = {"receta": receta, "funcion": funcion, "antes": antes, "despues": despues, "mejora": mejora}
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")

    def _filas(self) -> List[dict]:
        import json
        if not self.ruta.is_file():
            return []
        filas = []
        for linea in self.ruta.read_text(encoding="utf-8").splitlines():
            try:
                filas.append(json.loads(linea))
            except ValueError:
                continue
        return filas

    def ejemplo_para(self, receta: str, excluir_funcion: str) -> Optional[str]:
        """El mejor acierto (más mejora) de esa receta en otra función, corto, como texto BEFORE/AFTER."""
        simple = excluir_funcion.split(".")[-1]
        candidatas = [f for f in self._filas() if f.get("receta") == receta
                      and str(f.get("funcion", "")).split(".")[-1] != simple
                      and max(len(f["antes"].splitlines()), len(f["despues"].splitlines())) <= self.MAX_LINEAS]
        if not candidatas:
            return None
        mejor = max(candidatas, key=lambda f: f.get("mejora") or 0)
        return (f"A REAL example of this move that worked in this project ({mejor.get('mejora', 0):+.0%} faster):\n"
                f"BEFORE:\n{mejor['antes'].rstrip()}\nAFTER:\n{mejor['despues'].rstrip()}")
