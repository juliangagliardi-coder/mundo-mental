"""Revalida pares históricos del comportamiento sin escribir en su registro original."""
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from entrenamiento.medir_busqueda import funciones
from entrenamiento.adopciones import REFUTADAS, huella_par, refutadas
from mundo_mental.evaluador import EvaluadorAislado


def registrar_refutadas(salida: Path, registro: Path) -> list:
    """Anota en `adopciones_refutadas.json` los pares que el juez de hoy da por divergentes (con su contraejemplo) y aún
    no estaban. Deja los datos originales intactos: `registro_vigente` y `nacer` los tratan como rechazados."""
    conocidas = {r["huella"] for r in refutadas()}
    adoptadas = {}
    comportamiento = AQUI / "datos" / "comportamiento.jsonl"
    if comportamiento.is_file():
        for fila in map(json.loads, comportamiento.read_text(encoding="utf-8").splitlines()):
            if fila["adoptable"]:
                adoptadas.setdefault(fila["funcion"], fila["expresion"])
    nuevas = []
    for fila in map(json.loads, salida.read_text(encoding="utf-8").splitlines()):
        if fila["estado"] == "divergente" and fila["huella"] not in conocidas:
            nuevas.append({"funcion": fila["funcion"], "expresion": adoptadas.get(fila["funcion"]),
                           "huella": fila["huella"], "contraejemplo": fila.get("contraejemplo"),
                           "motivo": "Revalidación con el juez de v1.0: el atacante encontró una entrada con resultado distinto."})
            conocidas.add(fila["huella"])
    if nuevas:
        REFUTADAS.write_text(json.dumps(refutadas() + [n for n in nuevas], ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    return nuevas


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registro", type=Path, default=AQUI / "datos" / "identidades_pares_comportamiento.jsonl")
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--registrar", action="store_true", help="anota las divergentes en adopciones_refutadas.json")
    args = parser.parse_args(argv)
    inventario = funciones()
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    hechos = set()
    if args.salida.exists():
        hechos = {r["huella"] for r in map(json.loads, args.salida.read_text(encoding="utf-8").splitlines())}
    evaluador = EvaluadorAislado(tiempo_limite_s=60)
    for par in map(json.loads, args.registro.read_text(encoding="utf-8").splitlines()):
        nombre, lento, rapido = par["nombre"], par["lento"], par["rapido"]
        huella = huella_par(nombre, lento, rapido)
        if huella in hechos:
            continue
        fila = {"huella": huella, "funcion": nombre, "estado": "fuente_cambiada"}
        if nombre in inventario:
            archivo, fuente, nodo = inventario[nombre]
            original = ast.get_source_segment(fuente, nodo)
            try:
                coincide = ast.dump(ast.parse(lento).body[0]) == ast.dump(nodo)
            except (SyntaxError, IndexError):
                coincide = False
            if coincide:
                informe = evaluador.evaluar(fuente, fuente.replace(original, rapido, 1), nombre, [],
                                             ruta_modulo=archivo, solo_validar=True)
                fila.update(estado=informe.estado, casos_atacados=informe.casos_atacados,
                            contraejemplo=informe.contraejemplo_repr, error=informe.error)
        with args.salida.open("a", encoding="utf-8") as f:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")
        hechos.add(huella)
        print(nombre, fila["estado"], fila.get("error") or "", flush=True)
    if args.registrar:
        nuevas = registrar_refutadas(args.salida, args.registro)
        print(f"Refutadas nuevas anotadas: {len(nuevas)} {[n['funcion'] for n in nuevas]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
