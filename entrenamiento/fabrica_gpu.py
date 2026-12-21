"""Fábrica de datos en GPU (Kaggle): los mismos encargos y la misma verificación que `fabrica_datos.py`, pero con un
modelo de código abierto en la GPU gratuita de Kaggle (vLLM, Qwen2.5-Coder, licencia Apache 2.0) en vez de los
servicios gratuitos, que se agotan y dejan la fábrica a 80 pares por noche.

Todos los temas se piden a la vez (vLLM los genera en lote), luego las versiones ingenuas en tandas, y cada par se
verifica en un proceso aparte con `ralentizador.validar` (mismos resultados y excepciones, ≥ 1,5× más lenta). Lo que
falla se manda a reparar una vez. Solo se envía al modelo el encargo genérico: nada del proyecto ni del usuario.

    python entrenamiento/fabrica_gpu.py --horas 4 --vistos datos/fabrica_vistos.json --salida fabrica_gpu.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Dict, List

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent))
import fabrica_datos as fd  # noqa: E402
import ralentizador  # noqa: E402

MODELO = "Qwen/Qwen2.5-Coder-7B-Instruct-AWQ"
POR_ENCARGO = 15  # 40 funciones no caben en la salida del modelo local; se piden más encargos por tema
MUESTRAS_POR_TEMA = 2
TANDA_INGENUAS = 8


def verificar(nombre: str, rapido: str, lento: str):
    from mundo_mental.evaluador import ejecutar_en_subproceso
    estado, r = ejecutar_en_subproceso(ralentizador.validar, (rapido, lento, nombre), 60.0)
    return estado, r


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--horas", type=float, default=4)
    ap.add_argument("--vistos", type=Path, required=True, help="{nombre: tema} de los pares que ya existen")
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--modelo", default=MODELO)
    a = ap.parse_args(argv)
    from vllm import LLM, SamplingParams

    fin = time.time() + a.horas * 3600
    vistos: Dict[str, str] = json.loads(a.vistos.read_text(encoding="utf-8"))
    llm = LLM(model=a.modelo, quantization="awq", dtype="half", max_model_len=8192, gpu_memory_utilization=0.9)
    tok = llm.get_tokenizer()

    def chat(textos: List[str], temperatura: float) -> List[str]:
        ps = [tok.apply_chat_template([{"role": "user", "content": t}], tokenize=False, add_generation_prompt=True)
              for t in textos]
        salidas = llm.generate(ps, SamplingParams(temperature=temperatura, top_p=0.95, max_tokens=6000))
        return [s.outputs[0].text for s in salidas]

    def log(texto: str) -> None:
        print(f"[{time.strftime('%H:%M')}] {texto}", flush=True)

    ronda, total, vacias = 0, 0, 0
    with a.salida.open("a", encoding="utf-8") as f:
        while time.time() < fin - 1200:  # margen para la última ronda
            ronda += 1
            encargos, temas = [], []
            for tema in fd.TEMAS:
                del_tema = sorted(n for n, t in vistos.items() if t == tema)
                encargo = fd.ENCARGO_RAPIDAS.replace("Write 40", f"Write {POR_ENCARGO}").replace(
                    "the 40 functions", f"the {POR_ENCARGO} functions").format(tema=tema)
                if del_tema:
                    encargo += ("\n\nThese functions ALREADY exist, do NOT repeat them or write near-duplicates; "
                                "explore other problems of the theme: " + ", ".join(del_tema[-80:]))
                encargos += [encargo] * MUESTRAS_POR_TEMA
                temas += [tema] * MUESTRAS_POR_TEMA
            rapidas: Dict[str, str] = {}
            tema_de: Dict[str, str] = {}
            for tema, texto in zip(temas, chat(encargos, 0.8)):
                for n, c in fd.funciones_de_respuesta(texto).items():
                    if n not in vistos and n not in rapidas:
                        rapidas[n], tema_de[n] = c, tema
            nombres = list(rapidas)
            vacias = 0 if nombres else vacias + 1
            if vacias >= 3:  # el modelo ya no inventa funciones nuevas: no gastar GPU en vacío
                log("tres rondas sin funciones nuevas: paro")
                break
            lentas: Dict[str, str] = {}
            tandas = [nombres[k:k + TANDA_INGENUAS] for k in range(0, len(nombres), TANDA_INGENUAS)]
            for tanda, texto in zip(tandas, chat([fd.ENCARGO_INGENUAS + "\n\n\n".join(rapidas[n] for n in t)
                                                  for t in tandas], 0.2)):
                lentas.update({n: c for n, c in fd.funciones_de_respuesta(texto).items() if n in tanda})

            def comprobar(nombres_: List[str], lentas_: Dict[str, str]):
                pares = [(n, rapidas[n], lentas_[n]) for n in nombres_ if n in lentas_]
                with ThreadPoolExecutor(max_workers=4) as grupo:
                    return list(zip(pares, grupo.map(lambda p: verificar(*p), pares)))

            buenas, fallos = 0, {}

            def guardar(par, r) -> None:
                nonlocal buenas
                n, rapido, lento = par
                f.write(json.dumps({"nombre": n, "tema": tema_de[n], "rapido": rapido, "lento": lento,
                                    "jugada": ralentizador._jugada_por_diferencia(lento, rapido),
                                    "factor": r["factor"], "ejemplos": r["ejemplos"], "origen": "kaggle-gpu"},
                                   ensure_ascii=False) + "\n")
                f.flush()
                vistos[n] = tema_de[n]
                buenas += 1

            for par, (estado, r) in comprobar(nombres, lentas):
                if estado == "ok" and r.get("ok"):
                    guardar(par, r)
                elif estado == "ok" and r.get("motivo") == "distinto":
                    fallos[par[0]] = r
            reparadas = 0
            if fallos:
                partes = {n: f"{lentas[n]}\n# For input {r.get('entrada')} it must return {r.get('esperado')} "
                             f"(('ok', value) or ('exc', ExceptionName)) but returns {r.get('obtenido')}.\n"
                             "# Fast reference:\n" + "\n".join("# " + l for l in rapidas[n].splitlines())
                          for n, r in fallos.items()}
                lista = list(partes)
                tandas = [lista[k:k + TANDA_INGENUAS] for k in range(0, len(lista), TANDA_INGENUAS)]
                arregladas: Dict[str, str] = {}
                for tanda, texto in zip(tandas, chat([fd.ENCARGO_REPARAR + "\n\n\n".join(partes[n] for n in t)
                                                      for t in tandas], 0.2)):
                    arregladas.update({n: c for n, c in fd.funciones_de_respuesta(texto).items() if n in tanda})
                antes = buenas
                for par, (estado, r) in comprobar(list(arregladas), arregladas):
                    if estado == "ok" and r.get("ok"):
                        guardar(par, r)
                reparadas = buenas - antes
            total += buenas
            log(f"ronda {ronda}: {len(rapidas)} rápidas, {len(lentas)} ingenuas, {buenas - reparadas} pares "
                f"+ {reparadas} reparados de {len(fallos)}; total {total}")
    log(f"Fin: {total} pares nuevos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
