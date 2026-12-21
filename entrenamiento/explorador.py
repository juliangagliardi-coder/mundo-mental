"""Explorador v0: ¿se puede predecir, mirando solo el código lento, qué jugada lo arregla?

Primer experimento de la colmena (ver IDEAS_COLMENA.md, fase 2), sin redes neuronales ni dependencias nuevas:
rasgos del AST (qué llamadas y estructuras hay, y cuáles están DENTRO de un bucle) + regresión logística
multinomial en numpy. Datos: los gimnasios sintéticos (`soluciones.jsonl`: código lento + jugada que lo resuelve).

Evaluación honesta: validación cruzada agrupada por función de ORIGEN (las variantes de una misma función nunca
están a la vez en entrenamiento y prueba). Se compara con la clase mayoritaria. Si no la supera con claridad, el
explorador no aporta y no se integra.

    python entrenamiento/explorador.py [carpetas de gimnasios sintéticos...]
"""
from __future__ import annotations

import ast
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

AQUI = Path(__file__).resolve().parent

LLAMADAS = ("set", "frozenset", "list", "dict", "tuple", "sorted", "sum", "max", "min", "len", "range", "enumerate",
            "zip", "Counter", "defaultdict", "deque", "any", "all", "map", "filter", "reversed", "next", "isinstance",
            ".count", ".index", ".append", ".add", ".join", ".get", ".pop", ".insert", ".remove", ".popleft",
            ".appendleft", ".items", ".keys", ".values", ".lower", ".upper", ".strip", ".split", ".find",
            ".startswith", ".endswith", ".sort", ".extend", ".update", ".setdefault", "bisect_left", "bisect_right",
            ".bisect_left", ".bisect_right", "heappush", "heappop", ".heappush", ".heappop", "reduce", ".reduce",
            "lru_cache", "cache")
NODOS = ("For", "While", "If", "ListComp", "SetComp", "DictComp", "GeneratorExp", "Lambda", "Break", "Continue",
         "Return", "Subscript", "Slice", "BinOp", "Compare", "BoolOp", "AugAssign", "Assign", "Set", "Dict", "List",
         "Tuple", "NamedExpr", "IfExp", "Try", "Call", "Attribute")


def _nombre_llamada(n: ast.Call) -> str:
    f = n.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return "." + f.attr
    return ""


def rasgos(codigo: str) -> np.ndarray:
    """Vector fijo: conteo de llamadas y nodos, por separado fuera y dentro de bucles, más profundidad y tamaño."""
    arbol = ast.parse(codigo)
    dentro: set = set()
    for n in ast.walk(arbol):
        if isinstance(n, (ast.For, ast.While, ast.comprehension)):
            for hijo in ast.walk(n):
                if hijo is not n:
                    dentro.add(id(hijo))
    fuera_ll, dentro_ll, fuera_no, dentro_no = Counter(), Counter(), Counter(), Counter()
    pertenencia_dentro = 0
    for n in ast.walk(arbol):
        en_bucle = id(n) in dentro
        tipo = type(n).__name__
        (dentro_no if en_bucle else fuera_no)[tipo] += 1
        if isinstance(n, ast.Call):
            (dentro_ll if en_bucle else fuera_ll)[_nombre_llamada(n)] += 1
        if isinstance(n, ast.Compare) and en_bucle and any(isinstance(o, (ast.In, ast.NotIn)) for o in n.ops):
            pertenencia_dentro += 1
    decoradores = Counter(ast.unparse(d).split("(")[0].split(".")[-1]
                          for n in ast.walk(arbol) if isinstance(n, ast.FunctionDef) for d in n.decorator_list)

    def prof(nodo, d=0):
        return max([d] + [prof(h, d + isinstance(h, (ast.For, ast.While, ast.comprehension)))
                          for h in ast.iter_child_nodes(nodo)])

    v = ([fuera_ll[c] for c in LLAMADAS] + [dentro_ll[c] for c in LLAMADAS]
         + [fuera_no[t] for t in NODOS] + [dentro_no[t] for t in NODOS]
         + [decoradores[c] for c in ("lru_cache", "cache")]
         + [pertenencia_dentro, prof(arbol), codigo.count("\n")]
         + _lo_que_ya_sabe(codigo))
    return np.log1p(np.array(v, dtype=float))


def _lo_que_ya_sabe(codigo: str) -> List[float]:
    """Qué reglas de Mundo Mental se pueden aplicar y qué recetas detectan su patrón (1/0): la colmena parte de lo
    que el sistema ya sabe reconocer, no de cero."""
    from mundo_mental.recetas import RECETAS, recetas_aplicables
    from mundo_mental.reglas import REGLAS, candidatos
    try:
        aplicadas = {r for nombre, _ in candidatos(codigo) for r in nombre.split("+")}
    except Exception:  # noqa: BLE001 - una regla que no sabe con este código no tumba el explorador
        aplicadas = set()
    recetas = {r.nombre for r in recetas_aplicables(codigo)}
    return [float(r in aplicadas) for r in REGLAS] + [float(r.nombre in recetas) for r in RECETAS]


def cargar(carpetas: Sequence[Path]) -> Tuple[List[str], List[str], List[str]]:
    """(códigos lentos, jugada principal, función de origen) de los gimnasios sintéticos."""
    codigos, etiquetas, origenes = [], [], []
    for carpeta in carpetas:
        fuente = (carpeta / "ejercicios.py").read_text(encoding="utf-8")
        por_nombre = {n.name: ast.get_source_segment(fuente, n) for n in ast.parse(fuente).body
                      if isinstance(n, ast.FunctionDef)}
        for linea in (carpeta / "soluciones.jsonl").read_text(encoding="utf-8").splitlines():
            s = json.loads(linea)
            if s["nombre"] in por_nombre and len(s["jugadas"]) == 1:
                codigos.append(por_nombre[s["nombre"]])
                etiquetas.append(s["jugadas"][0])
                origenes.append(f"{carpeta.name}/{s['origen']}")
    return codigos, etiquetas, origenes


class Logistica:
    """Regresión logística multinomial con L2, descenso por gradiente completo (los datos son pocos)."""

    def __init__(self, l2: float = 1e-2, pasos: int = 600, tasa: float = 0.5):
        self.l2, self.pasos, self.tasa = l2, pasos, tasa

    def ajustar(self, X: np.ndarray, y: np.ndarray, clases: int) -> "Logistica":
        self.media, self.escala = X.mean(0), X.std(0) + 1e-6
        Xn = np.hstack([(X - self.media) / self.escala, np.ones((len(X), 1))])
        self.W = np.zeros((Xn.shape[1], clases))
        Y = np.eye(clases)[y]
        for _ in range(self.pasos):
            P = self._softmax(Xn @ self.W)
            self.W -= self.tasa * (Xn.T @ (P - Y) / len(X) + self.l2 * self.W)
        return self

    def probabilidades(self, X: np.ndarray) -> np.ndarray:
        Xn = np.hstack([(X - self.media) / self.escala, np.ones((len(X), 1))])
        return self._softmax(Xn @ self.W)

    @staticmethod
    def _softmax(Z: np.ndarray) -> np.ndarray:
        Z = Z - Z.max(1, keepdims=True)
        E = np.exp(Z)
        return E / E.sum(1, keepdims=True)


def validar(codigos: List[str], etiquetas: List[str], origenes: List[str], pliegues: int = 5,
            extra: Tuple[List[str], List[str]] = ([], [])) -> Dict[str, float]:
    """`extra`: (códigos, etiquetas) que van SIEMPRE al entrenamiento y nunca a la prueba (p. ej. datos fabricados
    cuando se evalúa sobre código real)."""
    extra_c, extra_e = [c for c, e in zip(*extra) if e in set(etiquetas)], [e for e in extra[1] if e in set(etiquetas)]
    clases = sorted(set(etiquetas))
    y = np.array([clases.index(e) for e in etiquetas])
    X = np.vstack([rasgos(c) for c in codigos])
    Xe = np.vstack([rasgos(c) for c in extra_c]) if extra_c else np.zeros((0, X.shape[1]))
    ye = np.array([clases.index(e) for e in extra_e], dtype=int)
    grupos = sorted(set(origenes))
    rng = np.random.default_rng(0)
    rng.shuffle(grupos)
    pliego_de = {g: i % pliegues for i, g in enumerate(grupos)}
    acierto1 = acierto3 = mayoria = 0
    for k in range(pliegues):
        prueba = np.array([pliego_de[o] == k for o in origenes])
        if not prueba.any() or prueba.all():
            continue
        modelo = Logistica().ajustar(np.vstack([X[~prueba], Xe]), np.concatenate([y[~prueba], ye]), len(clases))
        P = modelo.probabilidades(X[prueba])
        orden = np.argsort(-P, 1)
        acierto1 += int((orden[:, 0] == y[prueba]).sum())
        acierto3 += int(sum(y[prueba][i] in orden[i, :3] for i in range(prueba.sum())))
        mas_comun = Counter(y[~prueba]).most_common(1)[0][0]
        mayoria += int((y[prueba] == mas_comun).sum())
    n = len(y)
    return {"ejemplos": n, "clases": len(clases), "top1": acierto1 / n, "top3": acierto3 / n,
            "mayoritaria": mayoria / n, "azar_top1": 1 / len(clases)}


def etiqueta_real(par: Dict) -> str:
    """Jugada aproximada de un par minado (antes/después reales) según lo que introduce el después."""
    nuevo = set(par["nuevo"])
    if nuevo & {"Counter", "_Counter", "import:Counter"}:
        return "counter_para_count"
    if nuevo & {"bisect_left", "bisect_right", ".bisect_left", ".bisect_right", "import:bisect"}:
        return "busqueda_binaria"
    if ".join" in nuevo:
        return "join_para_concatenar"
    if nuevo & {"set", ".add", "frozenset"}:
        return "conjunto_para_pertenencia"
    if nuevo & {".get", "dict", "defaultdict", "import:defaultdict"}:
        return "diccionario_por_clave"
    if nuevo & {".split", ".count", ".find", ".startswith", ".endswith", ".fromkeys", ".replace", ".strip"}:
        return "metodo_nativo"
    if par.get("bucles_menos", 0) > 0:
        return "un_solo_recorrido"
    return ""


def transferencia(codigos: List[str], etiquetas: List[str], pares: Path) -> Dict[str, float]:
    """Entrena con TODO lo sintético y predice los 'antes' REALES minados: ¿lo aprendido sirve fuera del laboratorio?"""
    clases = sorted(set(etiquetas))
    modelo = Logistica().ajustar(np.vstack([rasgos(c) for c in codigos]),
                                 np.array([clases.index(e) for e in etiquetas]), len(clases))
    reales = []
    for linea in pares.read_text(encoding="utf-8").splitlines():
        p = json.loads(linea)
        e = etiqueta_real(p)
        if e in clases:
            try:
                reales.append((rasgos(p["antes"]), clases.index(e)))
            except SyntaxError:
                continue
    if not reales:
        return {"ejemplos": 0}
    P = modelo.probabilidades(np.vstack([x for x, _ in reales]))
    y = np.array([e for _, e in reales])
    orden = np.argsort(-P, 1)
    mas_comun = Counter(clases.index(e) for e in etiquetas).most_common(1)[0][0]
    return {"ejemplos": len(reales), "top1": float((orden[:, 0] == y).mean()),
            "top3": float(np.mean([y[i] in orden[i, :3] for i in range(len(y))])),
            "mayoritaria": float((y == mas_comun).mean())}


def reales_etiquetados(pares: Path) -> Tuple[List[str], List[str], List[str]]:
    codigos, etiquetas, origenes = [], [], []
    for linea in pares.read_text(encoding="utf-8").splitlines():
        p = json.loads(linea)
        e = etiqueta_real(p)
        if e:
            try:
                ast.parse(p["antes"])
            except SyntaxError:
                continue
            codigos.append(p["antes"])
            etiquetas.append(e)
            origenes.append(f"real/{p['funcion']}")
    return codigos, etiquetas, origenes


# Cómo se le cuenta cada jugada al estratega del taller (sus prompts van en inglés).
PISTAS = {
    "un_solo_recorrido": "do it in a single pass, keeping running state instead of re-scanning the data",
    "counter_para_count": "count in one pass with a dict or collections.Counter instead of repeated .count()",
    "conjunto_para_pertenencia": "use a set for membership tests instead of searching a list",
    "join_para_concatenar": "collect the pieces in a list and ''.join() them once instead of repeated string +",
    "diccionario_por_clave": "index the items by key in a dict instead of searching for them",
    "metodo_nativo": "replace the manual loop with a built-in function or str/list method",
    "busqueda_binaria": "the data is sorted: use binary search (bisect)",
    "sacar_invariante": "move the computations that do not change out of the loop",
}


def _mitad(nombre: str) -> int:
    return int(hashlib.md5(nombre.encode("utf-8")).hexdigest(), 16) % 2


class Sugeridor:
    """Pista de jugada para el estratega del taller, con validación cruzada en dos mitades.

    Los ejercicios de los gimnasios se reparten en dos mitades por nombre; el modelo que sugiere para un ejercicio se
    entrenó con el código real y la OTRA mitad (si no, se sabría la respuesta de memoria y el A/B mentiría).
    """

    def __init__(self, umbral: float = 0.35):
        self.umbral, self.pistas = umbral, PISTAS
        pares = AQUI / "datos" / "pares.jsonl"
        reales = reales_etiquetados(pares) if pares.is_file() else ([], [], [])
        carpetas = sorted(p for p in AQUI.glob("gimnasio_*") if (p / "soluciones.jsonl").is_file())
        gc, ge, _ = cargar(carpetas)
        nombres = [_nombre(c) for c in gc]
        self.clases = sorted(set(reales[1]) | set(ge))
        Xr = [rasgos(c) for c in reales[0]]
        Xg = [rasgos(c) for c in gc]
        self.modelos = []
        for k in (0, 1):
            X = Xr + [x for x, n in zip(Xg, nombres) if _mitad(n) != k]
            y = list(reales[1]) + [e for e, n in zip(ge, nombres) if _mitad(n) != k]
            self.modelos.append(Logistica().ajustar(np.vstack(X), np.array([self.clases.index(e) for e in y]),
                                                    len(self.clases)))

    def sugerir(self, nombre: str, codigo: str) -> Optional[str]:
        """La jugada más probable si pasa del umbral y hay forma de contarla; si no, None."""
        try:
            p = self.modelos[_mitad(nombre)].probabilidades(rasgos(codigo)[None, :])[0]
        except SyntaxError:
            return None
        k = int(p.argmax())
        return self.clases[k] if p[k] >= self.umbral and self.clases[k] in PISTAS else None


def _nombre(codigo: str) -> str:
    return next(n.name for n in ast.parse(codigo).body if isinstance(n, ast.FunctionDef))


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    pares = AQUI / "datos" / "pares.jsonl"
    reales = reales_etiquetados(pares) if pares.is_file() else ([], [], [])
    conjuntos = {"sintético": sorted(p for p in AQUI.glob("gimnasio_sintetico*") if p.is_dir()),
                 "humano": sorted(p for p in AQUI.glob("gimnasio_humano*") if p.is_dir())}
    if argv:
        conjuntos = {"elegido": [Path(a) for a in argv]}
    for nombre, carpetas in conjuntos.items():
        if not carpetas:
            continue
        codigos, etiquetas, origenes = cargar(carpetas)
        print(f"[{nombre}] {len(codigos)} ejercicios de {len(set(origenes))} funciones; jugadas: "
              f"{dict(Counter(etiquetas).most_common())}")
        r = validar(codigos, etiquetas, origenes)
        print(f"  dentro del conjunto (agrupado por origen): top-1 {r['top1']:.0%}, top-3 {r['top3']:.0%} | "
              f"mayoritaria {r['mayoritaria']:.0%} | azar {r['azar_top1']:.0%}")
        if reales[0]:
            t = transferencia(codigos, etiquetas, pares)
            if t["ejemplos"]:
                print(f"  entrenado aquí, probado en código REAL ({t['ejemplos']}): top-1 {t['top1']:.0%}, "
                      f"top-3 {t['top3']:.0%} | mayoritaria {t['mayoritaria']:.0%}")
            r = validar(*reales, extra=(codigos, etiquetas))
            print(f"  reales + este conjunto en entrenamiento, probado en reales no vistos: top-1 {r['top1']:.0%}, "
                  f"top-3 {r['top3']:.0%}")
    if len(set(reales[2])) >= 5:
        r = validar(*reales)
        print(f"[solo reales] {r['ejemplos']} pares, {len(set(reales[2]))} funciones: top-1 {r['top1']:.0%}, "
              f"top-3 {r['top3']:.0%} | mayoritaria {r['mayoritaria']:.0%} | azar {r['azar_top1']:.0%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
