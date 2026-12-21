"""Entrenamiento de Mundo Mental: rondas de optimización sobre el gimnasio, con memoria que se acumula.

Cada ronda copia `entrenamiento/gimnasio/` a una carpeta de trabajo (las funciones vuelven a ser lentas) y ejecuta
el comando real `mundo-mental evolucionar` sobre cada ejercicio, con el modelo configurado (por defecto el
Qwen2.5-Coder 3B de `modelos/`). Todo pasa por el camino de verdad: evaluador aislado, criterio de adopción con dos
mediciones, escritura en la copia y suite de tests del gimnasio.

La mente (`entrenamiento/.mente` por defecto) NO se borra entre rondas: las reformas adoptadas quedan en su biblioteca
y se ofrecen como ejemplos en los prompts siguientes. Así, ronda tras ronda, se ve si la memoria ayuda al modelo.
El historial queda en `<mente>/historial_entrenamiento.jsonl`.

Uso (puede tardar horas: no gasta nada mientras corre, solo CPU):
    python entrenamiento/entrenar.py                       # 3 rondas, todos los ejercicios
    python entrenamiento/entrenar.py --rondas 10
    python entrenamiento/entrenar.py --rondas 0              # sin fin: se detiene creando entrenamiento/.mente/PARAR
    python entrenamiento/entrenar.py --funciones deduplicar,acumulados --rondas 1
    python entrenamiento/entrenar.py --resumen             # solo muestra el historial acumulado
    python entrenamiento/entrenar.py --horas 8             # intensivo: todos los gimnasios, lo no dominado primero

Modo intensivo (`--horas`): usa los cuatro gimnasios (básico, difícil, amplio y ciego) y, en cada pasada, ordena los
ejercicios por lo que más falta aprender: primero los nunca intentados, luego los que menos se logran; los que ya
domina (adoptados en sus dos últimos intentos) no se repiten, y los atascados (seis fallos seguidos) van al final.
Cada ejercicio tiene un tope de 20 minutos para que uno difícil no se coma la noche. Se para al cumplir las horas
(o con PARAR / Detener).
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # el paquete, aunque no esté instalado
from mundo_mental import memoria_ram  # noqa: E402
from mundo_mental.daemon import CandadoInstancia, CandadoOcupado  # noqa: E402

_SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)  # Windows: sin consola fugaz (el entrenamiento corre con pythonw)

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
GIMNASIO = AQUI / "gimnasio"
GIMNASIOS = (AQUI / "gimnasio", AQUI / "gimnasio_dificil", AQUI / "gimnasio_amplio", AQUI / "gimnasio_ciego",
             AQUI / "gimnasio_sintetico", AQUI / "gimnasio_humano")
# intensivo; sintético: ralentizador.py, humano: fabrica_datos.py. `gimnasio_real` (ancla: mejoras de expertos, gimnasio_real.py)
# NO se entrena: es el examen (ancla.py). En el bucle de entrenamiento no adoptaba nada (0 de 55 intentos el 21-dic) y
# entrenar con él contaminaría la prueba.
if (AQUI / "gimnasio_vivo" / "ejercicios.py").is_file():
    # Gimnasio vivo (gimnasio_vivo.py): ejercicios nuevos en el borde. Su conjunto CIEGO (gimnasio_vivo_ciego) NO entra
    # aquí jamás: solo se mide, para saber con honestidad si el sistema mejora.
    GIMNASIOS += (AQUI / "gimnasio_vivo",)
MENTE_POR_DEFECTO = AQUI / ".mente"
TRABAJO_POR_DEFECTO = AQUI / ".trabajo"
HISTORIAL = "historial_entrenamiento.jsonl"
CANDADO = "entrenamiento.candado"  # un solo entrenamiento por mente: dos a la vez se borrarían la copia de trabajo
ADOPTADOS = ("adoptado_y_escrito_en_disco", "simulado_adoptable")
# Funciones que no se pueden ni probar (sin batería válida, o su original no se puede ejecutar con entradas generadas,
# p. ej. reciben nodos AST): no hay nada que aprender en ellas y el plan las deja fuera.
NO_APLICA = ("bateria_insuficiente", "error_oraculo")
# «Gimnasio» virtual: las funciones puras del propio Mundo Mental, en modo simulación (verifica y mide, nunca escribe).
# Los gimnasios se dominan en horas; el proyecto da trabajo real para días, y cada propuesta adoptable queda en el
# historial (con su código) para revisarla y aplicarla con la suite completa.
PROYECTO = AQUI / "proyecto"


def _tiene_bucle(archivo: Path, funcion: str) -> bool:
    try:
        arbol = ast.parse(Path(archivo).read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return True
    corto = funcion.rsplit(".", 1)[-1]
    for n in ast.walk(arbol):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == corto:
            return any(isinstance(x, (ast.For, ast.While, ast.comprehension)) for x in ast.walk(n))
    return True


def ejercicios_del_proyecto() -> List[tuple]:
    """(nombre calificado, archivo relativo a mundo_mental/) de cada función pura operable, sin el núcleo protegido."""
    from mundo_mental.daemon import NUCLEO_PROTEGIDO
    from mundo_mental.triage_evolutivo import MotorTriageEvolutivo

    candidatos = MotorTriageEvolutivo(REPO / "mundo_mental").compilar_candidatos(
        limite_candidatos=10**9, incluir_metodos=True, solo_puras=True)
    vistos, salida = set(), []
    for c in candidatos:
        if not _tiene_bucle(REPO / "mundo_mental" / c.archivo, c.funcion):
            continue  # sin bucles no hay nada algorítmico que ganar: el taller gastaba 6-10 min en balde (dic 2026)
        if c.operable and Path(c.archivo).name not in NUCLEO_PROTEGIDO and c.funcion not in vistos:
            vistos.add(c.funcion)
            salida.append((c.funcion, Path(c.archivo).as_posix()))
    return salida


def mantener_despierto(activo: bool = True) -> None:
    """Pide a Windows que no suspenda el equipo mientras este proceso entrena (no cambia ninguna configuración: la
    petición desaparece al terminar el proceso). En otros sistemas no hace nada."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if activo else 0))
    except Exception:  # noqa: BLE001
        pass


def listar_ejercicios(gimnasio: Path = GIMNASIO) -> List[str]:
    """Nombres de las funciones de nivel superior de `ejercicios.py`, en orden."""
    arbol = ast.parse((gimnasio / "ejercicios.py").read_text(encoding="utf-8"))
    return [n.name for n in arbol.body if isinstance(n, ast.FunctionDef)]


def preparar_copia(trabajo: Path, gimnasio: Path = GIMNASIO) -> Path:
    """Copia limpia del gimnasio (sin cachés ni mente) en `trabajo`."""
    if trabajo.exists():
        shutil.rmtree(trabajo)
    shutil.copytree(gimnasio, trabajo, ignore=shutil.ignore_patterns("__pycache__", ".mente", ".pytest_cache"))
    return trabajo


def congelar_codigo(destino: Path, mente: Path, entorno: Optional[Mapping[str, str]] = None) -> Dict[str, str]:
    """Copia el paquete `mundo_mental` a `destino` y devuelve el entorno para ejecutar esa copia.

    Una ronda dura media hora y cada ejercicio es un proceso nuevo que importa el paquete: si alguien edita el código
    mientras tanto, los ejercicios siguientes corren con el código a medio editar (pasó: 9 «error» en la ronda 9).
    Con la copia, toda la ronda usa el mismo código; los cambios entran en la ronda siguiente.
    """
    if destino.exists():
        shutil.rmtree(destino)
    shutil.copytree(REPO / "mundo_mental", destino / "mundo_mental",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    env = dict(os.environ if entorno is None else entorno)
    env["PYTHONPATH"] = os.pathsep.join([str(destino)] + [p for p in [env.get("PYTHONPATH")] if p])
    env.setdefault("MUNDO_MENTAL_CEREBRO", str(REPO / "modelos" / "cerebro"))  # el explorador, por ruta absoluta
    # Sin 3B (decisión de Julián, 15-dic): toda copia congelada corre sin modelo de lenguaje. Antes esto se aplicaba
    # aparte y el código recongelado a mitad de pasada volvía a cargar el 3B (16-dic).
    return env if "MUNDO_MENTAL_PROVEEDOR" in env else memoria_ram.sin_modelo(mente, env)  # un proveedor explícito manda (pruebas)


def version_codigo() -> Optional[str]:
    """Commit actual del repositorio (None sin git). En el modo intensivo, un commit nuevo entra al siguiente
    ejercicio: con pasadas de varias horas, esperar a la pasada siguiente dejaba fuera toda mejora de la noche. Solo
    los commits cuentan (no lo que se está editando): lo que se confirma ya pasó sus pruebas."""
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, timeout=20, creationflags=_SIN_VENTANA)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() or None if r.returncode == 0 else None


def ejecutar_ejercicio(
    funcion: str,
    trabajo: Path,
    mente: Path,
    entorno: Optional[Mapping[str, str]] = None,
    simular: bool = False,
    tiempo_limite_s: float = 3 * 3600,
    codigo: Optional[Path] = None,
    taller: bool = False,
    hibrido: bool = False,
    clasico: bool = False,
    subdirectorio: str = ".",
    archivo: Optional[str] = None,
) -> Dict[str, Any]:
    """Lanza `python -m mundo_mental evolucionar` sobre un ejercicio y devuelve su resultado (más `segundos`).

    `codigo`: carpeta con una copia congelada del paquete (ver `congelar_codigo`); se ejecuta desde ahí para que el
    directorio actual no anteponga el paquete vivo del repositorio.
    """
    orden = [sys.executable, "-m", "mundo_mental", "evolucionar", funcion, "--proyecto", str(trabajo),
             "--subdirectorio", subdirectorio, "--mente", str(mente), "--intentos", "1"]
    if archivo:
        orden += ["--archivo", archivo]
    if simular:
        orden.append("--simular")
    if taller:
        orden.append("--taller")
    if clasico:
        orden.append("--clasico")
    env = dict(os.environ if entorno is None else entorno)
    env.setdefault("PYTHONIOENCODING", "utf-8")
    inicio = time.monotonic()
    try:
        proceso = subprocess.run(orden, cwd=codigo or REPO, env=env, capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", timeout=tiempo_limite_s, creationflags=_SIN_VENTANA)
        salida, error = proceso.stdout, proceso.stderr
    except subprocess.TimeoutExpired:
        return {"funcion": funcion, "resultado": "tiempo_agotado", "segundos": round(time.monotonic() - inicio, 1)}
    segundos = round(time.monotonic() - inicio, 1)
    try:
        datos = json.loads(salida[salida.index("{"):])
    except ValueError:
        ultima = (error.strip().splitlines() or ["sin salida"])[-1]
        return {"funcion": funcion, "resultado": "error", "motivo": ultima[:500], "segundos": segundos}
    reforma = datos.get("reforma") or {}
    motivo = datos.get("motivo") or reforma.get("motivo_adopcion") or ""
    return {
        "funcion": funcion,
        "resultado": datos.get("resultado"),
        "motivo": motivo[:500],
        # Intentos distintos: un remuestreo por «mismo fallo» añade una entrada con el mismo número de intento.
        "intentos": len({i.get("intento") for i in datos.get("intentos") or []}),
        "mejora": _mejora(reforma.get("aceleracion_pct") or motivo) if datos.get("resultado") in ADOPTADOS else None,
        "codigo": datos.get("codigo") or reforma.get("codigo_adoptado"),
        "segundos": segundos,
    }


def _mejora(texto: str) -> Optional[float]:
    """«+78.10%» o «Más rápido: +78.1% de mediana» → 0.781."""
    m = re.search(r"([+-]\d+(?:\.\d+)?)%", texto or "")
    return float(m.group(1)) / 100 if m else None


def entrenar(
    rondas: int,
    funciones: Iterable[str],
    mente: Path,
    trabajo: Path,
    entorno: Optional[Mapping[str, str]] = None,
    simular: bool = False,
    gimnasio: Path = GIMNASIO,
    informar=print,
    taller: bool = False,
    hibrido: bool = False,
    clasico: bool = False,
) -> List[Dict[str, Any]]:
    """Ejecuta las rondas y añade cada resultado al historial de la mente. Devuelve los resultados de esta sesión.

    `rondas=0`: sin fin, hasta que aparezca `<mente>/PARAR` (se comprueba antes de cada ejercicio y se consume).
    """
    funciones = list(funciones)
    mente.mkdir(parents=True, exist_ok=True)
    historial = mente / HISTORIAL
    parar = mente / "PARAR"
    resultados: List[Dict[str, Any]] = []
    with CandadoInstancia(mente / CANDADO):  # lanza CandadoOcupado si ya hay otro entrenamiento en esta mente
        _rondas(rondas, funciones, mente, trabajo, entorno, simular, gimnasio, informar, historial, parar, resultados,
                taller, hibrido, clasico)
    return resultados


def _rondas(rondas, funciones, mente, trabajo, entorno, simular, gimnasio, informar, historial, parar, resultados,
            taller=False, hibrido=False, clasico=False) -> None:
    previas = max((r.get("ronda", 0) for r in leer_historial(mente)), default=0)
    n = previas
    while rondas <= 0 or n < previas + rondas:
        n += 1
        preparar_copia(trabajo, gimnasio)
        codigo = trabajo.with_name(trabajo.name + ".codigo")
        entorno_ronda = congelar_codigo(codigo, mente, entorno)
        informar(f"--- Ronda {n} ({len(funciones)} ejercicios) ---")
        for funcion in funciones:
            if parar.exists():
                parar.unlink(missing_ok=True)
                informar("Archivo PARAR: entrenamiento detenido.")
                return
            r = ejecutar_ejercicio(funcion, trabajo, mente, entorno_ronda, simular, codigo=codigo, taller=taller,
                                   hibrido=hibrido, clasico=clasico)
            r.update(ronda=n, fecha=datetime.now().isoformat(timespec="seconds"),
                     modo="taller" if taller else "clasico" if clasico else "hibrido")
            resultados.append(r)
            with historial.open("a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            marca = "OK " if r["resultado"] in ADOPTADOS else "-- "
            extra = f" {r['mejora']:+.0%}" if isinstance(r.get("mejora"), (int, float)) else ""
            informar(f"{marca}{funcion:<22} {r['resultado']}{extra}  ({r.get('intentos', 0)} intentos, {r['segundos']:.0f} s)")


def saber_actual() -> Optional[str]:
    """Huella del conocimiento: el árbol de `mundo_mental/` en el commit actual (None sin git). Cambia cuando nace
    una neurona o se escribe una regla; no cambia con commits de documentación o de datos."""
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD:mundo_mental"], cwd=REPO, capture_output=True, text=True,
                           timeout=20, creationflags=_SIN_VENTANA)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() or None if r.returncode == 0 else None


def cambios_exigidos(fallos_seguidos: int) -> int:
    """Conocimientos nuevos que hacen falta para reintentar tras `fallos_seguidos` fallos: 1, 1, 2, 4, 8, 16..."""
    return min(16, 2 ** max(0, fallos_seguidos - 2))


def aburridas(historial: Sequence[Mapping[str, Any]], saber: Optional[str]) -> set:
    """Funciones cuyo último intento falló y desde entonces el conocimiento no ha cambiado lo suficiente.

    Sin modelo de lenguaje, el resultado es determinista: reintentar con las mismas reglas no puede dar nada nuevo.
    Medido el 2026-12-16: 180 reintentos tras un fallo sin ningún cambio en `mundo_mental/` → 3 adopciones (ruido de
    medida). Con cada fallo seguido se exigen más cambios (1, 1, 2, 4...): la mayoría de neuronas nuevas no tocan a
    una función concreta. Los registros sin huella (anteriores a esta regla) no aburren a nadie.
    """
    if not saber:
        return set()
    ultimo: Dict[str, int] = {}
    fallos: Dict[str, int] = defaultdict(int)
    for i, r in enumerate(historial):
        f = str(r.get("funcion"))
        ultimo[f] = i
        if r.get("resultado") in ADOPTADOS:
            fallos[f] = 0
        elif r.get("resultado") != "tiempo_agotado":
            fallos[f] += 1
    # Huellas vistas desde cada posición hasta el final: se recorren hacia atrás una sola vez.
    posteriores: List[set] = [set() for _ in range(len(historial) + 1)]
    for i in range(len(historial) - 1, -1, -1):
        posteriores[i] = posteriores[i + 1] | ({historial[i]["saber"]} if historial[i].get("saber") else set())
    salida = set()
    for f, i in ultimo.items():
        r = historial[i]
        if r.get("resultado") in ADOPTADOS or r.get("resultado") == "tiempo_agotado" or not r.get("saber"):
            continue
        nuevos = (posteriores[i + 1] | {saber}) - {r["saber"]}
        if len(nuevos) < cambios_exigidos(fallos[f]):
            salida.add(f)
    return salida


def plan_intensivo(historial: Iterable[Mapping[str, Any]], ejercicios: Iterable[tuple],
                   dominado_tras: int = 2, atascado_tras: int = 6, saber: Optional[str] = None) -> List[tuple]:
    """Orden de una pasada intensiva: `ejercicios` son pares (gimnasio, función).

    Fuera lo dominado (adoptado en sus `dominado_tras` últimos intentos). Delante, lo nunca intentado; después, de
    menor a mayor tasa de éxito; al final, lo atascado (`atascado_tras` fallos seguidos): se reintenta, porque la
    memoria crece, pero sin que bloquee lo demás.
    """
    historial = list(historial)
    aburrida = aburridas(historial, saber)
    por_funcion: Dict[str, List[bool]] = defaultdict(list)
    ultimo: Dict[str, Any] = {}
    for r in historial:
        por_funcion[str(r.get("funcion"))].append(r.get("resultado") in ADOPTADOS)
        ultimo[str(r.get("funcion"))] = r.get("resultado")
    pendientes = []
    for gimnasio, funcion in ejercicios:
        if ultimo.get(funcion) in NO_APLICA or funcion in aburrida:
            continue
        h = por_funcion.get(funcion, [])
        if len(h) >= dominado_tras and all(h[-dominado_tras:]):
            continue
        atascado = len(h) >= atascado_tras and not any(h[-atascado_tras:])
        tasa = sum(h) / len(h) if h else -1.0
        pendientes.append((atascado, tasa, len(h), gimnasio, funcion))
    pendientes.sort(key=lambda x: (x[0], x[1], x[2]))
    return [(g, f) for _, _, _, g, f in pendientes]


NACER_CADA = 1  # cada cuántas pasadas se buscan neuronas nuevas


def nacer(informar, tiempo_s: float, maximo: int = 5, trabajadores: int = 1) -> None:
    """Crecimiento autónomo: entre pasadas, el sistema prueba sus propias ideas en otras funciones y las que funcionan
    nacen como reglas nuevas (`nacer.py`, que las guarda en git con autor «Mundo Mental»). La pasada siguiente congela
    el código y ya las usa. Un fallo aquí nunca detiene el entrenamiento."""
    if tiempo_s < 300:
        return
    try:
        r = subprocess.run([sys.executable, "-u", str(AQUI / "nacer.py"), "--maximo", str(maximo), "--commit",
                            "--trabajadores", str(trabajadores),
                            "--segundos", str(int(tiempo_s))], cwd=REPO, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=tiempo_s + 300, creationflags=_SIN_VENTANA)
        for linea in r.stdout.splitlines():
            if linea.startswith(("NACE", "-->", "commit:")):
                informar(linea)
    except subprocess.TimeoutExpired:
        informar("Nacimientos: se acabó el tiempo de esta pasada (sigue en la próxima).")
    except Exception as err:  # noqa: BLE001
        informar(f"Nacimientos: {type(err).__name__}: {err}")


def generalizar(informar, tiempo_s: float, mente: Path) -> None:
    """Crecimiento por abstracción: funde parejas de mejoras verificadas en reglas con huecos (`generalizar.py`) y hace
    nacer las que aceleran funciones que ninguna de sus madres cubría. Lo ya evaluado no se repite, así que tras la
    primera vez solo cuesta lo nuevo. Un fallo aquí nunca detiene el entrenamiento."""
    if tiempo_s < 300:
        return
    try:
        r = subprocess.run([sys.executable, "-u", str(AQUI / "generalizar.py"), "--verificadas", "--nacer", "--commit",
                            "--mente", str(mente)], cwd=REPO, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=tiempo_s, creationflags=_SIN_VENTANA)
        for linea in r.stdout.splitlines():
            if linea.startswith(("NACE", "-->", "GANA")):
                informar(f"Generalizar: {linea}")
        # El árbol genealógico (genealogia.html) se rehace con lo que haya nacido: es barato y siempre está al día.
        subprocess.run([sys.executable, str(AQUI / "genealogia.py")], cwd=REPO, capture_output=True, timeout=120,
                       creationflags=_SIN_VENTANA)
    except subprocess.TimeoutExpired:
        informar("Generalizar: se acabó el tiempo de esta pasada (sigue en la próxima).")
    except Exception as err:  # noqa: BLE001
        informar(f"Generalizar: {type(err).__name__}: {err}")


def vivo(informar, tiempo_s: float) -> None:
    """Gimnasio vivo (`gimnasio_vivo.py`): fabrica ejercicios nuevos y mide la curva sobre el conjunto ciego. Un fallo
    aquí nunca detiene el entrenamiento; los ejercicios nuevos entran en la siguiente pasada."""
    if tiempo_s < 600:
        return
    try:
        for orden in (["fabricar", "--max", "40"], ["medir", "--solo-ciego", "--max-ejercicios", "40"]):
            r = subprocess.run([sys.executable, "-u", str(AQUI / "gimnasio_vivo.py"), *orden], cwd=REPO,
                               capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=max(60.0, tiempo_s / 2), creationflags=_SIN_VENTANA)
            if r.stdout.strip():
                informar(f"Gimnasio vivo ({orden[0]}): {r.stdout.strip().splitlines()[-1][:300]}")
    except subprocess.TimeoutExpired:
        informar("Gimnasio vivo: se acabó el tiempo de esta pasada.")
    except Exception as err:  # noqa: BLE001
        informar(f"Gimnasio vivo: {type(err).__name__}: {err}")


def comportamiento(informar, tiempo_s: float) -> None:
    """Búsqueda por comportamiento (`comportamiento.py`): funciones nuevas de los gimnasios que hacen lo mismo que una
    expresión enumerada; las adoptadas pasan a ser pares para nacer. Solo mira funciones no vistas."""
    if tiempo_s < 300:
        return
    try:
        r = subprocess.run([sys.executable, "-u", str(AQUI / "comportamiento.py")], cwd=REPO, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=tiempo_s, creationflags=_SIN_VENTANA)
        for linea in r.stdout.splitlines():
            if linea.startswith(("ADOPTA", "-->")):
                informar(f"Comportamiento: {linea}")
    except subprocess.TimeoutExpired:
        informar("Comportamiento: se acabó el tiempo de esta pasada.")
    except Exception as err:  # noqa: BLE001
        informar(f"Comportamiento: {type(err).__name__}: {err}")


def entrenar_intensivo(
    horas: float,
    mente: Path,
    trabajo: Path,
    entorno: Optional[Mapping[str, str]] = None,
    simular: bool = False,
    informar=print,
    taller: bool = False,
    hibrido: bool = False,
    clasico: bool = False,
    gimnasios: Iterable[Path] = GIMNASIOS,
    limite_ejercicio_s: float = 20 * 60,
    con_proyecto: bool = False,
) -> List[Dict[str, Any]]:
    """Entrena durante `horas` con el plan intensivo (ver `plan_intensivo`). Devuelve los resultados de la sesión."""
    mente.mkdir(parents=True, exist_ok=True)
    ejercicios, vistos = [], set()
    for g in gimnasios:
        if not (g / "ejercicios.py").is_file():
            continue
        for f in listar_ejercicios(g):
            if f not in vistos:  # el historial se indexa por nombre: el primero que lo define manda
                vistos.add(f)
                ejercicios.append((g, f))
    archivos: Dict[str, str] = {}
    if con_proyecto:
        for f, archivo in ejercicios_del_proyecto():
            if f not in vistos:
                vistos.add(f)
                archivos[f] = archivo
                ejercicios.append((PROYECTO, f))
    resultados: List[Dict[str, Any]] = []
    mantener_despierto()
    with CandadoInstancia(mente / CANDADO):
        _intensivo(horas, ejercicios, mente, trabajo, entorno, simular, informar, resultados, taller, hibrido, clasico,
                   limite_ejercicio_s, archivos)
    return resultados


def _intensivo(horas, ejercicios, mente, trabajo, entorno, simular, informar, resultados, taller, hibrido, clasico,
               limite_ejercicio_s, archivos=None) -> None:
    archivos = archivos or {}
    historial, parar = mente / HISTORIAL, mente / "PARAR"
    fin = time.monotonic() + horas * 3600
    n = max((r.get("ronda", 0) for r in leer_historial(mente)), default=0)
    while time.monotonic() < fin - 60:
        saber = saber_actual()
        plan = plan_intensivo(leer_historial(mente), ejercicios, saber=saber)
        if not plan:
            if not plan_intensivo(leer_historial(mente), ejercicios):
                informar("Todo dominado: no queda nada por aprender en los gimnasios.")
                return
            # Lo que queda está aburrido: hasta que nazca conocimiento nuevo, reintentarlo no puede dar nada.
            if parar.exists():
                parar.unlink(missing_ok=True)
                informar("Archivo PARAR: entrenamiento detenido.")
                return
            informar("Todo lo pendiente está aburrido (mismo conocimiento que en su último fallo): busco neuronas nuevas.")
            if not simular:
                nacer(informar, min(fin - time.monotonic() - 120, 30 * 60), 5, 1)
                generalizar(informar, min(fin - time.monotonic() - 120, 30 * 60), mente)
                comportamiento(informar, min(fin - time.monotonic() - 120, 20 * 60))
                vivo(informar, min(fin - time.monotonic() - 120, 30 * 60))
            espera = time.monotonic() + max(0.0, min(600.0, fin - time.monotonic() - 60))
            while saber_actual() == saber and time.monotonic() < espera and not parar.exists():
                time.sleep(15)  # despierta en cuanto haya conocimiento nuevo o se pida parar
            continue
        n += 1
        modo = memoria_ram.leer_modo(mente)
        efectivo, _, ajustes = memoria_ram.aplicar(modo, mente, entorno or {})
        if not simular and n % NACER_CADA == 0:
            nacer(informar, min(fin - time.monotonic() - 120, ajustes["nacer_minutos"] * 60), ajustes["nacer_maximo"],
                  ajustes["trabajadores"])
            generalizar(informar, min(fin - time.monotonic() - 120, 30 * 60), mente)
            vivo(informar, min(fin - time.monotonic() - 120, 30 * 60))
        copias = {g: preparar_copia(trabajo / g.name, g) for g in {g for g, _ in plan} if g != PROYECTO}
        if any(g == PROYECTO for g, _ in plan):
            # Copia del paquete bajo una carpeta `mundo_mental` (los imports relativos dependen del nombre).
            preparar_copia(trabajo / "proyecto" / "mundo_mental", REPO / "mundo_mental")
            copias[PROYECTO] = trabajo / "proyecto"
        codigo = trabajo.with_name(trabajo.name + ".codigo")
        entorno_ronda = congelar_codigo(codigo, mente, entorno)
        efectivo, entorno_ronda, ajustes = memoria_ram.aplicar(modo, mente, entorno_ronda)
        informar(f"Sin modelo de lenguaje. Modo de RAM: {modo}" + (f" -> {efectivo}" if modo == "auto" else "")
                 + f" ({ajustes['trabajadores']} a la vez; {memoria_ram.ram_libre_mb()} MB libres)")
        version = version_codigo()
        informar(f"--- Pasada intensiva {n}: {len(plan)} ejercicios por dominar, "
                 f"quedan {(fin - time.monotonic()) / 60:.0f} min ---")
        for gimnasio, funcion in plan:
            restante = fin - time.monotonic()
            if restante <= 60:
                informar("Tiempo cumplido.")
                return
            if parar.exists():
                parar.unlink(missing_ok=True)
                informar("Archivo PARAR: entrenamiento detenido.")
                return
            nueva = version_codigo()
            saber_ejercicio = saber_actual()
            if nueva and nueva != version:
                entorno_ronda = congelar_codigo(codigo, mente, entorno)
                version = nueva
                informar(f"Código nuevo (commit {nueva[:8]}): se usa desde este ejercicio.")
            del_proyecto = gimnasio == PROYECTO
            # El taller hace ~7 llamadas al 3B (50-110 s cada una en el i3): con 10 min ninguna terminaba (2026-12-15).
            tope = min(limite_ejercicio_s, 25 * 60) if del_proyecto else limite_ejercicio_s
            grupo, jugada, entorno_ej = (_pista_ab(gimnasio, funcion, n, entorno_ronda) if not del_proyecto
                                         else (None, None, entorno_ronda))
            r = ejecutar_ejercicio(funcion, copias[gimnasio], mente, entorno_ej, simular or del_proyecto,
                                   tiempo_limite_s=min(tope, restante), codigo=codigo, taller=taller,
                                   hibrido=hibrido, clasico=clasico,
                                   subdirectorio="mundo_mental" if del_proyecto else ".",
                                   archivo=archivos.get(funcion) if del_proyecto else None)
            if del_proyecto and r["resultado"] in ADOPTADOS and r.get("codigo") and archivos.get(funcion):
                ok, detalle = verificar_con_tests(funcion, archivos[funcion], r["codigo"])
                if not ok:
                    r.update(resultado="rechazado_por_tests", motivo=detalle[:500], mejora=None)
            r.update(ronda=n, gimnasio=gimnasio.name, fecha=datetime.now().isoformat(timespec="seconds"),
                     modo="taller" if taller else "clasico" if clasico else "hibrido", saber=saber_ejercicio)
            if grupo:
                r.update(ab_grupo=grupo, ab_jugada=jugada)  # "sin": control; "con": la jugada se dijo al estratega
            resultados.append(r)
            with historial.open("a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            marca = "OK " if r["resultado"] in ADOPTADOS else "-- "
            extra = f" {r['mejora']:+.0%}" if isinstance(r.get("mejora"), (int, float)) else ""
            informar(f"{marca}{funcion:<22} {r['resultado']}{extra}  ({r.get('intentos', 0)} intentos, {r['segundos']:.0f} s)")


_SUGERIDOR: List[Any] = []  # [Sugeridor] o [None]; lo crea `preparar_sugeridor` al arrancar el entrenamiento real


def preparar_sugeridor() -> None:
    """Entrena el explorador para el A/B de la pista (~80 s). Sin él, el entrenamiento sigue igual."""
    if str(Path(__file__).resolve().parent) not in sys.path:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        from explorador import Sugeridor
        _SUGERIDOR[:] = [Sugeridor()]
    except Exception:  # noqa: BLE001
        _SUGERIDOR[:] = [None]


def _pista_ab(gimnasio: Path, funcion: str, ronda: int, entorno: Mapping[str, str]) -> tuple:
    """A/B de la pista del explorador: (grupo, jugada, entorno). Solo entran los ejercicios para los que el explorador
    tiene sugerencia (si no, grupo None); la mitad (por nombre y ronda) es control ("sin") y la otra ("con") recibe la
    jugada en MUNDO_MENTAL_PISTA. Así los dos grupos son comparables."""
    if not _SUGERIDOR or _SUGERIDOR[0] is None:
        return None, None, entorno
    fuente = next((f for f in (_fuente_de_funcion(a.read_text(encoding="utf-8"), funcion)
                               for a in sorted(gimnasio.glob("*.py"))) if f), None)
    jugada = _SUGERIDOR[0].sugerir(funcion, fuente) if fuente else None
    if not jugada:
        return None, None, entorno
    if int(hashlib.md5(f"{funcion}:{ronda}".encode("utf-8")).hexdigest(), 16) % 2 == 0:
        return "sin", jugada, entorno
    return "con", jugada, {**entorno, "MUNDO_MENTAL_PISTA": _SUGERIDOR[0].pistas[jugada]}


def _fuente_de_funcion(texto: str, funcion: str) -> Optional[str]:
    """El código de `funcion` ("f" o "Clase.metodo") dentro del módulo `texto`, o None."""
    try:
        nodos = ast.parse(texto).body
    except SyntaxError:
        return None
    *clases, corto = funcion.split(".")
    for c in clases:
        nodos = next((n.body for n in nodos if isinstance(n, ast.ClassDef) and n.name == c), [])
    nodo = next((n for n in nodos if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == corto), None)
    return ast.get_source_segment(texto, nodo) if nodo else None


def verificar_con_tests(funcion: str, archivo: str, codigo: str, tiempo_limite_s: float = 900) -> tuple:
    """Aplica `codigo` a una copia del repositorio y pasa los tests que nombran la función o su módulo.

    Una propuesta del proyecto solo es "simulado_adoptable" si además pasa esos tests: en noviembre las 6 que lo eran
    resultaron regresiones que la equivalencia no vio (VISION.md). Devuelve (ok, detalle).
    """
    import tempfile
    from mundo_mental.cirujano_ast import CirujanoAST, ErrorCirugiaAST

    modulo = Path(archivo).stem
    corto = funcion.rsplit(".", 1)[-1]
    tests = sorted(t.name for t in (REPO / "tests").glob("test_*.py") if t.name != "test_entrenamiento.py"  # se llamaría a sí misma
                   if re.search(rf"\b({re.escape(corto)}|{re.escape(modulo)})\b", t.read_text(encoding="utf-8", errors="replace")))
    if not tests:
        return True, "sin tests que la nombren"
    with tempfile.TemporaryDirectory(prefix="mm_tests_") as tmp:
        copia = Path(tmp)
        ignorar = shutil.ignore_patterns(".git", ".mente*", "modelos", "datos", "largo", "proyecto", "__pycache__",
                                         "*.gguf", ".trabajo*")
        for parte in ("mundo_mental", "tests", "entrenamiento"):
            shutil.copytree(REPO / parte, copia / parte, ignore=ignorar)
        for f in REPO.glob("*.toml"):
            shutil.copy2(f, copia / f.name)
        destino = copia / "mundo_mental" / archivo
        try:
            texto = destino.read_text(encoding="utf-8")
            destino.write_text(CirujanoAST.reemplazar_funcion_en_fuente(texto, corto, codigo), encoding="utf-8")
        except (ErrorCirugiaAST, OSError) as err:
            return False, f"no se pudo aplicar: {err}"
        # Contrato automático: cada llamada real de los tests ejecuta también el original y compara (sombra_pytest.py).
        sombra = []
        original = _fuente_de_funcion(texto, funcion)
        if original:
            shutil.copy2(REPO / "entrenamiento" / "sombra_pytest.py", copia / "_mm_sombra.py")
            (copia / "_mm_sombra.json").write_text(json.dumps({
                "modulo": "mundo_mental." + Path(archivo).with_suffix("").as_posix().replace("/", "."),
                "funcion": funcion, "original": original}), encoding="utf-8")
            sombra = ["-p", "_mm_sombra"]
        orden = [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *sombra,
                 *[f"tests/{t}" for t in tests]]
        try:
            p = subprocess.run(orden, cwd=copia, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=tiempo_limite_s, creationflags=_SIN_VENTANA)
            if p.returncode != 0 and "SOMBRA" not in p.stdout:
                # Hay tests de tiempos que fallan si la CPU está ocupada (el entrenamiento la comparte): otra vez.
                p = subprocess.run(orden, cwd=copia, capture_output=True, text=True, encoding="utf-8",
                                   errors="replace", timeout=tiempo_limite_s, creationflags=_SIN_VENTANA)
        except subprocess.TimeoutExpired:
            return False, "los tests tardaron demasiado"
        if p.returncode == 0:
            return True, f"{len(tests)} archivos de tests pasan"
        fallo = [l for l in p.stdout.splitlines() if l.startswith(("SOMBRA", "FAILED", "ERROR", "E "))][:3]
        return False, "tests fallan: " + " | ".join(fallo or p.stdout.strip().splitlines()[-1:])


def leer_historial(mente: Path) -> List[Dict[str, Any]]:
    ruta = mente / HISTORIAL
    if not ruta.is_file():
        return []
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        try:
            filas.append(json.loads(linea))
        except ValueError:
            continue  # una línea cortada por un cierre abrupto no invalida el resto
    return filas


def resumen(filas: List[Dict[str, Any]]) -> str:
    """Tabla de adopción por ronda y por ejercicio."""
    if not filas:
        return "Todavía no hay rondas de entrenamiento."
    por_ronda: Dict[int, List[Dict[str, Any]]] = defaultdict(list)
    por_funcion: Dict[str, List[str]] = defaultdict(list)
    for r in filas:
        por_ronda[r.get("ronda", 0)].append(r)
        por_funcion[r["funcion"]].append(_marca(r))
    lineas = ["Ronda  adoptadas  más rápidas  intentos medios  minutos  modo"]
    for n in sorted(por_ronda):
        grupo = por_ronda[n]
        ok = sum(r.get("resultado") in ADOPTADOS for r in grupo)
        rapidas = sum(_marca(r) == "#" for r in grupo)
        intentos = sum(r.get("intentos", 0) for r in grupo) / len(grupo)
        minutos = sum(r.get("segundos", 0) for r in grupo) / 60
        modo = max({r.get("modo", "clasico") for r in grupo}, key=lambda m: sum(r.get("modo", "clasico") == m for r in grupo))
        lineas.append(f"{n:>5}  {ok:>3}/{len(grupo):<5}  {rapidas:>11}  {intentos:>15.1f}  {minutos:>7.1f}  {modo}")
    lineas += ["", "Ejercicio               adoptado en   (# más rápido, s solo más simple, . no)"]
    for funcion, marcas in sorted(por_funcion.items()):
        adoptadas = sum(m != "." for m in marcas)
        lineas.append(f"{funcion:<22}  {adoptadas}/{len(marcas)} rondas  " + "".join(marcas))
    return "\n".join(lineas)


def _marca(fila: Mapping[str, Any]) -> str:
    """`#` adoptada por velocidad, `s` adoptada solo por ser más simple sin perder rendimiento, `.` no adoptada."""
    if fila.get("resultado") not in ADOPTADOS:
        return "."
    return "s" if str(fila.get("motivo") or "").startswith("Menos complejo") else "#"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Rondas de entrenamiento de Mundo Mental sobre el gimnasio.")
    parser.add_argument("--rondas", type=int, default=3, help="0 = sin fin, hasta crear <mente>/PARAR o Ctrl+C")
    parser.add_argument("--funciones", help="Lista separada por comas (por defecto, todos los ejercicios)")
    parser.add_argument("--mente", type=Path, default=MENTE_POR_DEFECTO, help="Memoria que se acumula entre rondas")
    parser.add_argument("--trabajo", type=Path, default=TRABAJO_POR_DEFECTO, help="Carpeta donde se copia el gimnasio")
    parser.add_argument("--simular", action="store_true", help="No escribe en la copia (la suite no se ejecuta)")
    parser.add_argument("--resumen", action="store_true", help="Solo muestra el historial acumulado")
    parser.add_argument("--taller", action="store_true", help="Reforma con el taller (papeles, recetas, crítico)")
    parser.add_argument("--hibrido", action="store_true", help="Clásico primero y, si no lo logra, el taller (por defecto)")
    parser.add_argument("--clasico", action="store_true", help="Solo el camino clásico (para comparar)")
    parser.add_argument("--gimnasio", type=Path, default=GIMNASIO, help="Carpeta con ejercicios.py y tests/")
    parser.add_argument("--con-proyecto", action="store_true",
                        help="En el modo intensivo, añade las funciones puras de Mundo Mental (en simulación)")
    parser.add_argument("--ram", choices=memoria_ram.MODOS, default=None,
                        help="Modo de RAM (se guarda en la mente; sin indicarlo, el guardado o 'auto')")
    parser.add_argument("--horas", type=float, default=0,
                        help="Modo intensivo durante estas horas: los tres gimnasios, lo no dominado primero")
    args = parser.parse_args(argv)

    if args.resumen:
        print(resumen(leer_historial(args.mente)))
        return 0
    if args.ram:
        memoria_ram.guardar_modo(args.mente.resolve(), args.ram)
    if args.horas > 0:
        if not args.simular:
            preparar_sugeridor()
        try:
            entrenar_intensivo(args.horas, args.mente.resolve(), args.trabajo.resolve(), simular=args.simular,
                               taller=args.taller, hibrido=args.hibrido, clasico=args.clasico,
                               con_proyecto=args.con_proyecto)
        except CandadoOcupado:
            print(f"Ya hay un entrenamiento en marcha sobre {args.mente.resolve()}: espera a que termine o detenlo.", file=sys.stderr)
            return 2
        except KeyboardInterrupt:
            print()
            print("Interrumpido con Ctrl+C.")
        print()
        print(resumen(leer_historial(args.mente.resolve())))
        return 0
    disponibles = listar_ejercicios(args.gimnasio)
    funciones = [f.strip() for f in args.funciones.split(",")] if args.funciones else disponibles
    desconocidas = sorted(set(funciones) - set(disponibles))
    if desconocidas:
        print(f"Ejercicios desconocidos: {', '.join(desconocidas)}. Disponibles: {', '.join(disponibles)}", file=sys.stderr)
        return 1
    try:
        entrenar(args.rondas, funciones, args.mente.resolve(), args.trabajo.resolve(), simular=args.simular,
                 taller=args.taller, hibrido=args.hibrido, clasico=args.clasico,
                 gimnasio=args.gimnasio.resolve())
    except CandadoOcupado:
        print(f"Ya hay un entrenamiento en marcha sobre {args.mente.resolve()}: espera a que termine o detenlo.", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print()
        print("Interrumpido con Ctrl+C.")
    print()
    print(resumen(leer_historial(args.mente.resolve())))
    return 0


if __name__ == "__main__":
    # La consola de Windows (cp1252) no admite todo Unicode: mejor un «?» que perder la pasada entera.
    sys.stdout.reconfigure(errors="replace")
    sys.stderr.reconfigure(errors="replace")
    sys.exit(main())
