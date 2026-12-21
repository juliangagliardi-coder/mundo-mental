"""Plantillas v0: aprender reescrituras (trozo lento -> trozo rápido) de pares verificados y aplicarlas a OTRAS funciones.

Del par se toma la parte que cambia (sentencias distintas entre el cuerpo lento y el rápido, quitando prefijo y sufijo
iguales). Los nombres se normalizan (v0, v1...) con un mismo mapa para los dos lados. Aplicar: buscar en otra
función un tramo de sentencias con la misma forma bajo un renombrado biyectivo y sustituirlo por el lado rápido.
La corrección la decide la verificación, no la plantilla.
"""
import ast
import builtins
import copy
import sys
from typing import Dict, List, Optional, Tuple

RESERVADOS = set(dir(builtins))


class _Nombres(ast.NodeTransformer):
    """Renombra variables (no builtins ni atributos) según `mapa`; las nuevas reciben el siguiente v<k>."""

    def __init__(self, mapa: Dict[str, str], crear: bool = True, prefijo: str = "v"):
        self.mapa, self.crear, self.prefijo = mapa, crear, prefijo

    def _n(self, nombre):
        if nombre in RESERVADOS:
            return nombre
        if nombre not in self.mapa:
            if not self.crear:
                return None
            self.mapa[nombre] = f"{self.prefijo}{len(self.mapa)}"
        return self.mapa[nombre]

    def visit_Name(self, n):
        nuevo = self._n(n.id)
        if nuevo is not None:
            n.id = nuevo
        return n

    def visit_arg(self, n):
        nuevo = self._n(n.arg)
        if nuevo is not None:
            n.arg = nuevo
        return n


def _sin_docstring(body):
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        return body[1:]
    return body


def aprender(lento: str, rapido: str) -> Optional[Tuple[List[ast.stmt], List[ast.stmt]]]:
    try:
        fl, fr = ast.parse(lento).body[0], ast.parse(rapido).body[0]
    except Exception:
        return None
    if not (isinstance(fl, ast.FunctionDef) and isinstance(fr, ast.FunctionDef)):
        return None
    bl, br = _sin_docstring(fl.body), _sin_docstring(fr.body)
    d = lambda s: ast.dump(s)  # noqa: E731
    i = 0
    while i < min(len(bl), len(br)) and d(bl[i]) == d(br[i]):
        i += 1
    j = 0
    while j < min(len(bl), len(br)) - i and d(bl[-1 - j]) == d(br[-1 - j]):
        j += 1
    lm, rm = bl[i:len(bl) - j], br[i:len(br) - j]
    if not lm or not rm or any(isinstance(n, (ast.Import, ast.ImportFrom)) for s in rm for n in ast.walk(s)):
        return None  # sin trozo lento, o el rápido importa algo (v0: no se mueven imports)
    mapa: Dict[str, str] = {}
    lm = [_Nombres(mapa).visit(copy.deepcopy(s)) for s in lm]
    rm = [_Nombres(mapa).visit(copy.deepcopy(s)) for s in rm]
    # Un trozo diminuto (una sola asignación trivial) casaría con cualquier cosa: v0 exige algo de estructura.
    if sum(1 for s in lm for _ in ast.walk(s)) < 12:
        return None
    return lm, rm


def _forma(stmts, mapa):
    m = dict(mapa)
    return [ast.dump(_Nombres(m).visit(copy.deepcopy(s))) for s in stmts], m


def aplicar(plantilla, fuente: str) -> List[str]:
    """Versiones de `fuente` con cada tramo que casa sustituido (una por tramo)."""
    lm, rm = plantilla
    objetivo = [ast.dump(s) for s in lm]
    salida = []
    arbol = ast.parse(fuente)
    fn = arbol.body[0]
    cuerpos = [c for n in ast.walk(fn) for c in (getattr(n, "body", None), getattr(n, "orelse", None))
               if isinstance(c, list) and c and isinstance(c[0], ast.stmt)]
    for ci, cuerpo in enumerate(cuerpos):
        for k in range(len(cuerpo) - len(lm) + 1):
            tramo = cuerpo[k:k + len(lm)]
            forma, mapa = _forma(tramo, {})
            if forma != objetivo:
                continue
            inverso = {v: k_ for k_, v in mapa.items()}  # v<k> -> nombre real
            usados = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)} | {a.arg for a in ast.walk(fn)
                                                                                  if isinstance(a, ast.arg)}

            class Real(ast.NodeTransformer):
                def visit_Name(self, n):
                    if n.id in inverso:
                        n.id = inverso[n.id]
                    elif n.id not in RESERVADOS and n.id.startswith("v"):
                        nuevo = f"_pl_{n.id}"
                        while nuevo in usados:
                            nuevo += "_"
                        inverso[n.id] = nuevo
                        n.id = nuevo
                    return n

            nuevo_arbol = copy.deepcopy(arbol)
            ncuerpos = [c for n in ast.walk(nuevo_arbol.body[0]) for c in (getattr(n, "body", None),
                                                                            getattr(n, "orelse", None))
                        if isinstance(c, list) and c and isinstance(c[0], ast.stmt)]
            ncuerpos[ci][k:k + len(lm)] = [Real().visit(copy.deepcopy(s)) for s in rm]
            ast.fix_missing_locations(nuevo_arbol)
            try:
                salida.append(ast.unparse(nuevo_arbol))
            except Exception:
                pass
    return salida

# --- Experimento: deja-uno-fuera sobre los pares de la fábrica ---------------------------------------------------
# python entrenamiento/plantillas.py   (2026-12-15: 543 pares, 321 plantillas; casan en 79 funciones y 57 se
# verifican, pero las 79 ya tenían candidato de las reglas escritas a mano: v0 redescubre, no amplía.)
import collections  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ralentizador  # noqa: E402
from mundo_mental.evaluador import ejecutar_en_subproceso  # noqa: E402
from mundo_mental.reglas import candidatos  # noqa: E402

PARES = Path(__file__).resolve().parent / "datos" / "fabrica" / "pares.jsonl"


def main():
    pares = [json.loads(l) for l in PARES.read_text(encoding="utf-8").splitlines() if l.strip()]
    plantillas_de = {}
    for p in pares:
        t = aprender(p["lento"], p["rapido"])
        if t:
            clave = tuple(ast.dump(s) for s in t[0]) + ("->",) + tuple(ast.dump(s) for s in t[1])
            plantillas_de.setdefault(clave, (t, set()))[1].add(p["nombre"])
    print(f"{len(pares)} pares, {len(plantillas_de)} plantillas distintas", flush=True)
    resumen = collections.Counter()
    for p in pares:
        propuestas = []
        for t, origenes in plantillas_de.values():
            if origenes == {p["nombre"]}:
                continue  # solo la aprendió de sí mismo: no vale
            for c in aplicar(t, p["lento"]):
                if c not in propuestas:
                    propuestas.append(c)
        if not propuestas:
            continue
        resumen["con_plantilla"] += 1
        sin_regla = not candidatos(p["lento"])
        resumen["con_plantilla_y_sin_regla"] += sin_regla
        bien = False
        for c in propuestas[:3]:
            e, r = ejecutar_en_subproceso(ralentizador.validar, (c, p["lento"], p["nombre"]), 60.0)
            ok = e == "ok" and r.get("ok")
            print(("OK " if ok else "-- ") + p["nombre"], (r or {}).get("motivo", e) if not ok else r.get("factor"),
                  "(sin regla)" if sin_regla else "", flush=True)
            if ok:
                bien = True
                break
        resumen["verificadas"] += bien
        resumen["verificadas_sin_regla"] += bien and sin_regla
    print(dict(resumen))


if __name__ == "__main__":
    main()
