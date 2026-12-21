"""Modelo propio de Mundo Mental, v1 (Kaggle, GPU T4): el explorador de Corazón.

Lee la función, el CAMBIO concreto que propone una jugada y la definición de la jugada; predice si gana (equivalente
y ≥ 1,5× más rápida). Transformer de bytes propio (~5 M parámetros) escrito capa a capa para poder ejecutarlo en
numpy en el PC (sin torch).

Qué hace este script, en orden:
1. Preentrena (opcional) con cientos de miles de funciones Python de la propia máquina de Kaggle (biblioteca
   estándar y paquetes instalados), adivinando bytes tapados.
2. Validación cruzada de 5 particiones agrupadas por FAMILIA de función, con y sin preentreno; la época se elige en
   una validación aparte (nunca mirando la prueba). Cada jugada nacida queda fuera del entrenamiento en una
   partición, para medir también jugadas nunca vistas.
3. Entrena la versión final (la mejor variante) con 3 semillas y exporta los pesos a `cerebro_v1_s{N}.npz`.
Escribe `metricas.json` con todo.
"""
import ast
import builtins
import glob
import hashlib
import json
import random
import re
import textwrap
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

DISP = "cuda" if torch.cuda.is_available() else "cpu"
_ruta_cfg = glob.glob("/kaggle/input/**/pares.json", recursive=True)
_CFG_MODELO = (json.load(open(_ruta_cfg[0], encoding="utf-8")).get("config", {}).get("modelo", {})
               if _ruta_cfg else {})
# tamaño de la red y de cada tramo de la entrada (un «alumno» pequeño es más rápido en el PC)
L_CODIGO, L_CAMBIO, L_DEF = (_CFG_MODELO.get("l_codigo", 640), _CFG_MODELO.get("l_cambio", 512),
                             _CFG_MODELO.get("l_def", 256))
D_MODELO, CAPAS, CABEZAS = _CFG_MODELO.get("d", 256), _CFG_MODELO.get("capas", 6), _CFG_MODELO.get("cabezas", 8)
PAD, INI, SEP, MASK, VOCAB = 0, 1, 2, 259, 260
SALIDA = "/kaggle/working"
T0 = time.time()
ruta = glob.glob("/kaggle/input/**/pares.json", recursive=True)[0]
DATOS = json.load(open(ruta, encoding="utf-8"))
DEFS, PARES = DATOS["definiciones"], DATOS["pares"]
ORDEN = {n: i for i, n in enumerate(DATOS["orden"])}
CONFIG = DATOS.get("config", {})
PRE_MIN = CONFIG.get("preentreno_min", 35)
EPOCAS = CONFIG.get("epocas", 30)
PARTICIONES = CONFIG.get("particiones", 5)  # cuántas de las 5 se ejecutan (1 para una prueba rápida)
SEMILLAS = CONFIG.get("semillas", 3)
print(len(PARES), "pares;", DISP, flush=True)


def log(*a):
    print(f"[{(time.time() - T0) / 60:5.1f} min]", *a, flush=True)


def cubeta(texto, n):
    return int(hashlib.md5(texto.encode("utf-8")).hexdigest(), 16) % n


# ---------------------------------------------------------------- texto → bytes
def bytes_de(texto, largo):
    return [x + 3 for x in texto.encode("utf-8")[:largo]]


def entrada(codigo, cambio, definicion):
    return ([INI] + bytes_de(codigo, L_CODIGO) + [SEP] + bytes_de(cambio, L_CAMBIO) + [SEP]
            + bytes_de(definicion, L_DEF))


NOMBRES = ["x", "y", "z", "a", "b", "c", "n", "m", "k", "i", "j", "t", "s", "v", "w", "datos", "lista", "res", "acc",
           "total", "valor", "item", "elem", "cuenta", "vistos", "salida", "texto", "num", "pos", "idx", "tmp", "arr",
           "nums", "palabras", "cadena", "mapa", "pila", "cola", "fila", "col", "ini", "fin", "paso", "seq", "p", "q"]
RESERVADOS = set(dir(builtins)) | {"self", "cls", "True", "False", "None"}


def renombrar(codigo, cambio, rng):
    """Aumento: renombra variables y la función (mismo mapa en el código y en el cambio)."""
    try:
        arbol = ast.parse(codigo)
    except SyntaxError:
        return codigo, cambio
    nombres = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Name):
            nombres.add(n.id)
        elif isinstance(n, ast.arg):
            nombres.add(n.arg)
        elif isinstance(n, ast.FunctionDef):
            nombres.add(n.name)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            for a in n.names:
                RESERVADOS.add((a.asname or a.name).split(".")[0])
    nombres = [x for x in nombres if x not in RESERVADOS and not x.startswith("__")]
    pool = [x for x in NOMBRES if x not in nombres]
    rng.shuffle(pool)
    mapa = {}
    for x in nombres:
        mapa[x] = pool.pop() if pool and rng.random() < .7 else f"{x[:1]}{rng.randint(0, 99)}"
    if not mapa:
        return codigo, cambio
    patron = re.compile(r"\b(" + "|".join(map(re.escape, sorted(mapa, key=len, reverse=True))) + r")\b")
    return patron.sub(lambda m: mapa[m[1]], codigo), patron.sub(lambda m: mapa[m[1]], cambio)


# ---------------------------------------------------------------- modelo
class Bloque(nn.Module):
    def __init__(self, d, cabezas):
        super().__init__()
        self.h = cabezas
        self.ln1, self.ln2 = nn.LayerNorm(d), nn.LayerNorm(d)
        self.qkv, self.proj = nn.Linear(d, 3 * d), nn.Linear(d, d)
        self.ff1, self.ff2 = nn.Linear(d, 4 * d), nn.Linear(4 * d, d)
        self.drop = nn.Dropout(0.1)

    def forward(self, x, mascara):
        B, L, D = x.shape
        q, k, v = self.qkv(self.ln1(x)).view(B, L, 3, self.h, D // self.h).permute(2, 0, 3, 1, 4)
        a = F.scaled_dot_product_attention(q, k, v, attn_mask=mascara)
        x = x + self.drop(self.proj(a.transpose(1, 2).reshape(B, L, D)))
        return x + self.drop(self.ff2(F.gelu(self.ff1(self.ln2(x)), approximate="tanh")))


class Cerebro(nn.Module):
    def __init__(self, d=D_MODELO, capas=CAPAS, cabezas=CABEZAS, largo=L_CODIGO + L_CAMBIO + L_DEF + 3):
        super().__init__()
        self.emb, self.pos, self.seg = nn.Embedding(VOCAB, d), nn.Embedding(largo, d), nn.Embedding(3, d)
        self.bloques = nn.ModuleList(Bloque(d, cabezas) for _ in range(capas))
        self.ln = nn.LayerNorm(d)
        self.cabeza = nn.Linear(d, 1)       # ¿gana?
        self.bytes = nn.Linear(d, VOCAB)    # solo para el preentreno

    def cuerpo(self, x):
        seg = torch.cumsum((x == SEP).long(), 1).clamp(max=2)
        h = self.emb(x) + self.pos(torch.arange(x.shape[1], device=x.device)) + self.seg(seg)
        mascara = (x != PAD)[:, None, None, :]
        for b in self.bloques:
            h = b(h, mascara)
        return self.ln(h)

    def forward(self, x):
        h = self.cuerpo(x)
        m = (x != PAD).unsqueeze(-1).float()
        return self.cabeza((h * m).sum(1) / m.sum(1)).squeeze(-1)


def tensor(secuencias):
    n = max(map(len, secuencias))
    x = torch.zeros(len(secuencias), n, dtype=torch.long)
    for i, s in enumerate(secuencias):
        x[i, :len(s)] = torch.tensor(s)
    return x.to(DISP)


# ---------------------------------------------------------------- 1. preentreno
def corpus_python(maximo=CONFIG.get("corpus", 200_000)):
    vistos, salida = set(), []
    rutas = glob.glob("/usr/lib/python3*/**/*.py", recursive=True) + \
        glob.glob("/usr/local/lib/python3*/**/*.py", recursive=True) + \
        glob.glob("/opt/conda/lib/python3*/**/*.py", recursive=True)
    random.Random(0).shuffle(rutas)
    for r in rutas:
        try:
            fuente = open(r, encoding="utf-8").read()
            arbol = ast.parse(fuente)
        except Exception:  # noqa: BLE001
            continue
        for n in ast.walk(arbol):
            if isinstance(n, ast.FunctionDef):
                s = ast.get_source_segment(fuente, n)
                if s and 120 <= len(s) <= 1500:
                    s = textwrap.dedent(s)
                    h = hash(s)
                    if h not in vistos:
                        vistos.add(h)
                        salida.append(s)
        if len(salida) >= maximo:
            break
    return salida


def preentrenar(minutos):
    corpus = corpus_python()
    log(f"preentreno: {len(corpus)} funciones Python")
    modelo = Cerebro().to(DISP)
    opt = torch.optim.AdamW(modelo.parameters(), lr=5e-4, weight_decay=0.05)
    escala = torch.amp.GradScaler(enabled=DISP == "cuda")
    rng, fin, paso = random.Random(1), time.time() + minutos * 60, 0
    while time.time() < fin:
        muestra = [entrada(*renombrar(rng.choice(corpus), "", rng)[:1], "", "")[:L_CODIGO + 1] for _ in range(64)]
        x = tensor(muestra)
        objetivo = x.clone()
        tapar = (torch.rand(x.shape, device=DISP) < 0.15) & (x > SEP)
        # tramos: cada byte tapado tapa también los 2 siguientes (más difícil que bytes sueltos)
        tapar = tapar | torch.roll(tapar, 1, 1) | torch.roll(tapar, 2, 1)
        tapar &= x > SEP
        x = torch.where(tapar, torch.full_like(x, MASK), x)
        lr = 5e-4 * min(1, paso / 500)
        for g in opt.param_groups:
            g["lr"] = lr
        with torch.autocast(DISP, enabled=DISP == "cuda"):
            logits = modelo.bytes(modelo.cuerpo(x)).float()
        perdida = F.cross_entropy(logits[tapar], objetivo[tapar])
        opt.zero_grad()
        escala.scale(perdida).backward()
        escala.unscale_(opt)
        nn.utils.clip_grad_norm_(modelo.parameters(), 1.0)
        escala.step(opt)
        escala.update()
        if paso % 500 == 0:
            log(f"preentreno paso {paso}: pérdida {perdida.item():.3f}")
        paso += 1
    log(f"preentreno: {paso} pasos")
    return {k: v.detach().clone() for k, v in modelo.state_dict().items()}


# ---------------------------------------------------------------- 2. ajuste y medida
def ejemplos(ps, rng=None):
    salida = []
    for p in ps:
        codigo, cambio = (renombrar(p["codigo"], p["cambio"], rng) if rng and rng.random() < .8
                          else (p["codigo"], p["cambio"]))
        salida.append(entrada(codigo, cambio, DEFS[p["jugada"]]))
    return salida


@torch.no_grad()
def puntuar(modelo, ps):
    modelo.eval()
    xs, salida = ejemplos(ps), []
    for k in range(0, len(xs), 64):
        with torch.autocast(DISP, enabled=DISP == "cuda"):
            salida += torch.sigmoid(modelo(tensor(xs[k:k + 64])).float()).tolist()
    modelo.train()
    return salida


def ajustar(entreno, valida, inicio=None, semilla=0, max_epocas=EPOCAS, paciencia=6):
    torch.manual_seed(semilla)
    rng = random.Random(semilla)
    modelo = Cerebro().to(DISP)
    if inicio is not None:
        modelo.load_state_dict(inicio)
    pos = sum(p["ok"] for p in entreno)
    peso_pos = torch.tensor((len(entreno) - pos) / max(pos, 1), device=DISP)
    opt = torch.optim.AdamW(modelo.parameters(), lr=2e-4 if inicio else 3e-4, weight_decay=0.05)
    escala = torch.amp.GradScaler(enabled=DISP == "cuda")
    mejor, estado, sin_mejora, ep = None, None, 0, 0
    yv = torch.tensor([float(p["ok"]) for p in valida])
    for ep in range(max_epocas):
        orden = entreno[:]
        rng.shuffle(orden)
        for k in range(0, len(orden), 32):
            trozo = orden[k:k + 32]
            x, y = tensor(ejemplos(trozo, rng)), torch.tensor([float(p["ok"]) for p in trozo], device=DISP)
            with torch.autocast(DISP, enabled=DISP == "cuda"):
                perdida = F.binary_cross_entropy_with_logits(modelo(x).float(), y, pos_weight=peso_pos)
            opt.zero_grad()
            escala.scale(perdida).backward()
            escala.unscale_(opt)
            nn.utils.clip_grad_norm_(modelo.parameters(), 1.0)
            escala.step(opt)
            escala.update()
        pv = torch.tensor(puntuar(modelo, valida)).clamp(1e-4, 1 - 1e-4)
        perdida_v = F.binary_cross_entropy(pv, yv).item()
        if mejor is None or perdida_v < mejor:
            mejor, sin_mejora = perdida_v, 0
            estado = {k: v.detach().clone() for k, v in modelo.state_dict().items()}
            mejor_ep = ep
        else:
            sin_mejora += 1
            if sin_mejora >= paciencia:
                break
    modelo.load_state_dict(estado)
    return modelo, mejor_ep


def medir(puntos):
    """puntos: [(probabilidad, par)]. Métricas por función (como decide el explorador)."""
    por_funcion = {}
    for s, p in puntos:
        por_funcion.setdefault(p["funcion"], []).append((s, p))
    con = [v for v in por_funcion.values() if any(p["ok"] for _, p in v)]
    sin = [v for v in por_funcion.values() if not any(p["ok"] for _, p in v)]
    n = max(len(con), 1)

    def primeras(v, clave, k):
        return sorted(v, key=clave)[:k]

    modelo_1 = sum(primeras(v, lambda t: -t[0], 1)[0][1]["ok"] for v in con) / n
    fijo_1 = sum(primeras(v, lambda t: ORDEN.get(t[1]["jugada"], 9999), 1)[0][1]["ok"] for v in con) / n
    azar_1 = sum(sum(p["ok"] for _, p in v) / len(v) for v in con) / n
    modelo_4 = sum(any(p["ok"] for _, p in primeras(v, lambda t: -t[0], 4)) for v in con) / n
    fijo_4 = sum(any(p["ok"] for _, p in primeras(v, lambda t: ORDEN.get(t[1]["jugada"], 9999), 4))
                 for v in con) / n
    # intentos hasta la primera ganadora (lo que cuesta tiempo a Corazón)
    intentos = [next(i for i, (_, p) in enumerate(primeras(v, lambda t: -t[0], 99)) if p["ok"]) + 1 for v in con]
    intentos_fijo = [next(i for i, (_, p) in enumerate(primeras(v, lambda t: ORDEN.get(t[1]["jugada"], 9999), 99))
                          if p["ok"]) + 1 for v in con]
    vals = [(max(s for s, _ in a), max(s for s, _ in b)) for a in con for b in sin]
    auc_valor = sum((x > y) + .5 * (x == y) for x, y in vals) / max(len(vals), 1)
    todos = [(s, p["ok"]) for s, p in puntos]
    tp = sum(1 for s, ok in todos if s > .5 and ok)
    precision = tp / max(sum(1 for s, _ in todos if s > .5), 1)
    recall = tp / max(sum(1 for _, ok in todos if ok), 1)
    seguros = [(s, ok) for s, ok in todos if s > .9]
    return {"funciones": len(por_funcion), "con_ganadora": len(con),
            "top1": round(modelo_1, 3), "top1_fijo": round(fijo_1, 3), "top1_azar": round(azar_1, 3),
            "top4": round(modelo_4, 3), "top4_fijo": round(fijo_4, 3),
            "intentos_medios": round(sum(intentos) / n, 2), "intentos_medios_fijo": round(sum(intentos_fijo) / n, 2),
            "auc_valor": round(auc_valor, 3), "precision": round(precision, 3), "recall": round(recall, 3),
            "precision_si_>0.9": round(sum(ok for _, ok in seguros) / max(len(seguros), 1), 3),
            "n_>0.9": len(seguros)}


def validacion_cruzada(inicio, nombre):
    puntos, puntos_nuevas, epocas = [], [], []
    nacidas = sorted(n for n in DEFS if n.startswith("aprendida_"))
    for f in range(PARTICIONES):
        # se mide solo en funciones REALES (gimnasios); se entrena con todo (reales, sintéticas y mutantes)
        prueba = [p for p in PARES if cubeta(p["familia"], 5) == f and p.get("fuente", "gimnasio") == "gimnasio"]
        resto = [p for p in PARES if cubeta(p["familia"], 5) != f]
        fuera = {n for n in nacidas if cubeta(n, 5) == f}  # jugadas nacidas que esta partición no ve nunca
        resto = [p for p in resto if p["jugada"] not in fuera]
        valida = [p for p in resto if cubeta(p["familia"] + "v", 8) == 0 and p.get("fuente", "gimnasio") == "gimnasio"]
        entreno = [p for p in resto if cubeta(p["familia"] + "v", 8) != 0]
        modelo, ep = ajustar(entreno, valida, inicio, semilla=f)
        epocas.append(ep)
        pr = puntuar(modelo, prueba)
        puntos += list(zip(pr, prueba))
        puntos_nuevas += [(s, p) for s, p in zip(pr, prueba) if p["jugada"] in fuera]
        log(f"{nombre} partición {f}: época {ep}, {medir(list(zip(pr, prueba)))}")
    nuevas = {"pares": len(puntos_nuevas), "ganan": sum(p["ok"] for _, p in puntos_nuevas),
              "acierto": round(sum((s > .5) == p["ok"] for s, p in puntos_nuevas) / max(len(puntos_nuevas), 1), 3)}
    return {"todas": medir(puntos), "jugadas_nunca_vistas": nuevas, "epocas": epocas}


# ---------------------------------------------------------------- 3. exportar a numpy
@torch.no_grad()
def exportar(modelo, ruta):
    """Pesos en float32 + 4 ejemplos con su logit en torch (el PC comprueba que su versión numpy da lo mismo)."""
    modelo = modelo.float().eval()
    xs = ejemplos(PARES[:4])
    ref = [modelo(tensor([x])).item() for x in xs]
    pesos = {k: v.detach().float().cpu().numpy() for k, v in modelo.state_dict().items() if not k.startswith("bytes.")}
    largo = max(map(len, xs))
    pesos["_prueba_x"] = np.array([x + [PAD] * (largo - len(x)) for x in xs], dtype=np.int32)
    pesos["_prueba_logit"] = np.array(ref, dtype=np.float32)
    pesos["_config"] = np.array([L_CODIGO, L_CAMBIO, L_DEF, CABEZAS], dtype=np.int32)
    np.savez_compressed(ruta, **pesos)


metricas = {"pares": len(PARES), "ganan": sum(p["ok"] for p in PARES)}
inicio = preentrenar(PRE_MIN) if PRE_MIN > 0 else None
metricas["sin_preentreno"] = validacion_cruzada(None, "sin preentreno")
log("SIN PREENTRENO", metricas["sin_preentreno"])
if inicio is not None:
    metricas["con_preentreno"] = validacion_cruzada(inicio, "con preentreno")
    log("CON PREENTRENO", metricas["con_preentreno"])
    usa_pre = metricas["con_preentreno"]["todas"]["top1"] >= metricas["sin_preentreno"]["todas"]["top1"]
else:
    usa_pre = False
metricas["final_usa_preentreno"] = usa_pre
if inicio is not None:
    torch.save(inicio, f"{SALIDA}/preentreno.pt")
valida = [p for p in PARES if cubeta(p["familia"] + "v", 8) == 0 and p.get("fuente", "gimnasio") == "gimnasio"]
entreno = [p for p in PARES if cubeta(p["familia"] + "v", 8) != 0]
for s in range(SEMILLAS):
    modelo, ep = ajustar(entreno, valida, inicio if usa_pre else None, semilla=100 + s)
    exportar(modelo, f"{SALIDA}/cerebro_v1_s{s}.npz")
    log(f"final semilla {s}: época {ep}")
json.dump(metricas, open(f"{SALIDA}/metricas.json", "w"), indent=1, ensure_ascii=False)
log("FIN", json.dumps({k: v for k, v in metricas.items()}, ensure_ascii=False))
