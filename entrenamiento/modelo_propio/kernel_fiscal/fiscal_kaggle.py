"""Entrena el Transformer de bytes del fiscal y exporta sus pesos para NumPy."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

DISP = "cuda" if torch.cuda.is_available() else "cpu"
PAD, INI, SEP, VOCAB = 0, 1, 2, 259
D, CAPAS, CABEZAS, LOTE = 256, 6, 8, 16
UMBRALES = (0.1, 0.25, 0.5, 0.75, 0.9)


class Bloque(nn.Module):
    def __init__(self):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(D), nn.LayerNorm(D)
        self.qkv, self.proj = nn.Linear(D, 3 * D), nn.Linear(D, D)
        self.ff1, self.ff2 = nn.Linear(D, 4 * D), nn.Linear(4 * D, D)
        self.drop = nn.Dropout(0.1)

    def forward(self, x, mascara):
        b, largo, d = x.shape
        q, k, v = self.qkv(self.ln1(x)).reshape(b, largo, 3, CABEZAS, d // CABEZAS).permute(2, 0, 3, 1, 4)
        a = F.scaled_dot_product_attention(q, k, v, attn_mask=mascara)
        x = x + self.drop(self.proj(a.transpose(1, 2).reshape(b, largo, d)))
        return x + self.drop(self.ff2(F.gelu(self.ff1(self.ln2(x)), approximate="tanh")))


class Fiscal(nn.Module):
    def __init__(self, largo, categorias):
        super().__init__()
        self.emb, self.pos, self.seg = nn.Embedding(VOCAB, D), nn.Embedding(largo, D), nn.Embedding(2, D)
        self.bloques = nn.ModuleList(Bloque() for _ in range(CAPAS))
        self.ln = nn.LayerNorm(D)
        self.divergencia = nn.Linear(D, 1)
        self.categorias = nn.Linear(D, categorias)

    def forward(self, x):
        valido = x != PAD
        seg = torch.cumsum((x == SEP).long(), 1)
        h = self.emb(x) + self.pos(torch.arange(x.shape[1], device=x.device)) + self.seg(seg)
        for bloque in self.bloques:
            h = bloque(h, valido[:, None, None, :])
        m = valido.unsqueeze(-1).float()
        h = (self.ln(h) * m).sum(1) / m.sum(1)
        return torch.cat((self.divergencia(h), self.categorias(h)), dim=1)


def tensor(xs, indices):
    secuencias = [xs[i] for i in indices]
    x = np.full((len(secuencias), max(map(len, secuencias))), PAD, dtype=np.int64)
    for i, secuencia in enumerate(secuencias):
        x[i, :len(secuencia)] = secuencia
    return torch.as_tensor(x, device=DISP)


def ajustar(xs, ys, conocidas, indices, largo, epocas, semilla):
    torch.manual_seed(semilla)
    rng = random.Random(semilla)
    modelo = Fiscal(largo, ys.shape[1] - 1).to(DISP)
    opt = torch.optim.AdamW(modelo.parameters(), lr=3e-4, weight_decay=0.05)
    escala = torch.amp.GradScaler(enabled=DISP == "cuda")
    indices = list(indices)
    for epoca in range(epocas):
        rng.shuffle(indices)
        for inicio in range(0, len(indices), LOTE):
            ids = indices[inicio:inicio + LOTE]
            opt.zero_grad()
            with torch.autocast(DISP, enabled=DISP == "cuda"):
                logits = modelo(tensor(xs, ids))
                divergencia = F.binary_cross_entropy_with_logits(logits[:, 0], ys[ids, 0])
                categorias = F.binary_cross_entropy_with_logits(logits[:, 1:], ys[ids, 1:], reduction="none")
                mascara = conocidas[ids]
                perdida = divergencia + (categorias.mean(1) * mascara).sum() / mascara.sum().clamp(min=1)
            escala.scale(perdida).backward()
            escala.unscale_(opt)
            nn.utils.clip_grad_norm_(modelo.parameters(), 1.0)
            escala.step(opt)
            escala.update()
        print(f"Época {epoca + 1}/{epocas}, pérdida del último lote: {perdida.item():.4f}", flush=True)
    return modelo


@torch.no_grad()
def puntuar(modelo, xs, indices):
    modelo.eval()
    lotes = []
    for inicio in range(0, len(indices), LOTE):
        with torch.autocast(DISP, enabled=DISP == "cuda"):
            logits = modelo(tensor(xs, indices[inicio:inicio + LOTE]))
        lotes.append(torch.sigmoid(logits.float()).cpu().numpy())
    return np.concatenate(lotes)


def auc(y, p):
    """Área ROC con empates agrupados. Se omite si falta alguna clase."""
    positivos = int(y.sum())
    negativos = len(y) - positivos
    if not positivos or not negativos:
        return None
    orden = np.argsort(-p)
    ordenadas = p[orden]
    cortes = np.r_[np.flatnonzero(ordenadas[1:] != ordenadas[:-1]), len(y) - 1]
    vp = np.r_[0, np.cumsum(y[orden])[cortes]] / positivos
    fp = np.r_[0, cortes + 1 - np.cumsum(y[orden])[cortes]] / negativos
    return float(np.sum(np.diff(fp) * (vp[1:] + vp[:-1]) / 2))


def clasificacion(y, p, umbral):
    pred = p >= umbral
    vp = int(np.sum(y & pred))
    predichos, reales = int(pred.sum()), int(y.sum())
    return {
        "precision": vp / predichos if predichos else 0.0,
        "recall": vp / reales if reales else 0.0,
        "f1": 2 * vp / (predichos + reales) if predichos + reales else 0.0,
        "soporte": reales,
    }


def medir(y, p, conocidas, categorias):
    y = y.astype(bool)
    return {
        "pares": len(y),
        "pares_con_categorias_conocidas": int(conocidas.sum()),
        "auc": auc(y[:, 0], p[:, 0]),
        "umbrales": {str(u): clasificacion(y[:, 0], p[:, 0], u) for u in UMBRALES},
        "categorias_umbral": 0.5,
        "por_categoria": {
            c: clasificacion(y[conocidas, j], p[conocidas, j], 0.5)
            for j, c in enumerate(categorias, 1)
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datos", type=Path)
    parser.add_argument("--salida", type=Path, default=Path("/kaggle/working"))
    args = parser.parse_args()
    ruta = args.datos
    if ruta is None:
        rutas = list(Path("/kaggle/input").rglob("pares_fiscal.json"))
        if len(rutas) != 1:
            parser.error("Se esperaba un solo pares_fiscal.json en /kaggle/input")
        ruta = rutas[0]
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    pares, categorias = datos["pares"], datos["categorias"]
    originales, cambios = datos["largos"]
    largo = originales + cambios + 2
    xs = [[INI, *(b + 3 for b in p["original"].encode("utf-8")[:originales]),
           SEP, *(b + 3 for b in p["diff"].encode("utf-8")[:cambios])] for p in pares]
    y = np.array([[p["divergente"], *p["categorias"]] for p in pares], dtype=np.float32)
    conocidas = np.array([p["categorias_conocidas"] for p in pares], dtype=bool)
    ys = torch.as_tensor(y, device=DISP)
    mascara = torch.as_tensor(conocidas, device=DISP)
    pliegues = np.array([p["pliegue"] for p in pares])
    for pliegue in range(datos["pliegues"]):
        grupos = {p["funcion"] for p in pares if p["pliegue"] == pliegue}
        if not grupos or any(p["funcion"] in grupos and p["pliegue"] != pliegue for p in pares):
            raise ValueError(f"Pliegue vacío o con funciones compartidas: {pliegue}")
    if set(pliegues.tolist()) != set(range(datos["pliegues"])) or datos["pliegues"] < 2:
        raise ValueError("Particiones de validación inválidas")

    oof = np.empty_like(y)
    metricas_pliegues = []
    epocas, semilla = datos["epocas"], datos["semilla"]
    for pliegue in range(datos["pliegues"]):
        entreno = np.flatnonzero(pliegues != pliegue)
        prueba = np.flatnonzero(pliegues == pliegue)
        print(f"Pliegue {pliegue}: {len(entreno)} de entrenamiento, {len(prueba)} de prueba", flush=True)
        modelo = ajustar(xs, ys, mascara, entreno, largo, epocas, semilla + pliegue)
        oof[prueba] = puntuar(modelo, xs, prueba)
        metricas_pliegues.append({"pliegue": pliegue, **medir(y[prueba], oof[prueba], conocidas[prueba], categorias)})
        del modelo

    print(f"Entrenamiento final con {len(pares)} pares en {DISP}", flush=True)
    modelo = ajustar(xs, ys, mascara, range(len(pares)), largo, epocas, semilla)
    pesos = {k: v.detach().cpu().numpy() for k, v in modelo.state_dict().items()}
    metricas = {
        "parametros": sum(p.numel() for p in modelo.parameters()),
        "validacion": "agrupada por funcion, predicciones fuera del pliegue",
        "epocas": epocas,
        "semilla": semilla,
        **medir(y, oof, conocidas, categorias),
        "pliegues": metricas_pliegues,
    }
    args.salida.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.salida / "fiscal.npz", **pesos,
                        _config=np.array([originales, cambios, 0, CABEZAS]), _categorias=np.array(categorias))
    (args.salida / "metrics.json").write_text(json.dumps(metricas, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
