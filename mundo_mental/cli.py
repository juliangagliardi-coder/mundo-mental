"""Comando único `mundo-mental` (también `python -m mundo_mental`).

    mundo-mental escanear     lista las funciones que el ciclo evolutivo podría mejorar (triage)
    mundo-mental evolucionar  reforma una función (la indicada o la mejor candidata)
    mundo-mental daemon       bucle autónomo: escanear → reformar → suite → confirmar o revertir
    mundo-mental estado       qué hay en la memoria, el daemon, el guardián y las transacciones
    mundo-mental tierra       el orquestador Tierra (resuelve el banco de tareas, con o sin modelo)

Códigos de salida: 0 correcto; 1 la operación no tuvo éxito (nada adoptado, función no encontrada...);
2 otro daemon ya opera sobre la mente; 130 interrumpido con Ctrl+C.
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from mundo_mental.daemon import (
    CandadoInstancia,
    CandadoOcupado,
    agregar_argumentos,
    comprobar_subdirectorio,
    construir_desde_args,
    ejecutar_desde_args,
)
from mundo_mental.triage_evolutivo import CandidatoOptimizacion, MotorTriageEvolutivo

RESULTADOS_EXITOSOS = {"adoptado_y_escrito_en_disco", "simulado_adoptable"}


def _version() -> str:
    try:
        from importlib.metadata import version

        return version("mundo-mental")
    except Exception:
        return "desconocida"


def _imprimir_json(datos: Any) -> None:
    print(json.dumps(datos, ensure_ascii=False, indent=2))


# ---------------------------------------------------------------------------------------------
# escanear
# ---------------------------------------------------------------------------------------------

def _candidato_a_dict(c: CandidatoOptimizacion) -> Dict[str, Any]:
    return {
        "funcion": c.funcion, "archivo": c.archivo, "puntuacion": c.puntuacion_triage,
        "motivo": c.motivo_prioridad, "instruccion": c.instruccion_refactor, "es_metodo": c.es_metodo,
        "es_async": c.es_async, "efectos": c.efectos, "anti_patrones": c.anti_patrones,
    }


def cmd_escanear(args: argparse.Namespace) -> int:
    comprobar_subdirectorio(Path(args.proyecto), args.subdirectorio)
    triage = MotorTriageEvolutivo(Path(args.proyecto), args.subdirectorio)
    candidatos = triage.compilar_candidatos(
        limite_candidatos=args.limite, incluir_metodos=args.metodos, solo_puras=not args.todo
    )
    funciones = [f for r in triage.escaner.reportes_modulos.values() for f in r.funciones.values()]
    resumen = {
        "funciones_analizadas": len(funciones),
        "operables": sum(1 for f in funciones if f.operable),
        "con_efectos": sum(1 for f in funciones if not f.es_pura),
    }
    if args.json:
        _imprimir_json({"resumen": resumen, "candidatos": [_candidato_a_dict(c) for c in candidatos]})
        return 0
    print(f"{resumen['funciones_analizadas']} funciones analizadas: {resumen['operables']} operables, "
          f"{resumen['con_efectos']} con efectos (fuera de alcance).")
    if not candidatos:
        print("No hay candidatos.")
        return 0
    for c in candidatos:
        print(f"{c.puntuacion_triage:7.1f}  {c.funcion}  ({c.archivo})  {c.motivo_prioridad}")
    return 0


# ---------------------------------------------------------------------------------------------
# evolucionar
# ---------------------------------------------------------------------------------------------

def cmd_evolucionar(args: argparse.Namespace) -> int:
    daemon = construir_desde_args(args)
    if args.funcion:
        todos = daemon.triage.compilar_candidatos(limite_candidatos=10**9, incluir_metodos=True, solo_puras=False)
        coinciden = [
            c for c in todos
            if (c.funcion == args.funcion or c.funcion.split(".")[-1] == args.funcion)
            and (not args.archivo or Path(c.archivo).as_posix().endswith(Path(args.archivo).as_posix()))
        ]
        exactos = [c for c in coinciden if c.funcion == args.funcion]
        coinciden = exactos or coinciden
        if not coinciden:
            print(f"No se encontró la función '{args.funcion}' en {daemon.raiz_proyecto}.", file=sys.stderr)
            return 1
        if len(coinciden) > 1:
            print("Nombre ambiguo; usa el nombre calificado o --archivo:", file=sys.stderr)
            for c in coinciden:
                print(f"  {c.funcion}  ({c.archivo})", file=sys.stderr)
            return 1
        candidato = coinciden[0]
        if Path(candidato.archivo).name in daemon.config.protegidos:
            print(f"'{candidato.funcion}' está en un archivo protegido ({Path(candidato.archivo).name}): usa "
                  "--incluir-nucleo si de verdad quieres reformarlo.", file=sys.stderr)
            return 1
        if not candidato.operable:
            motivo = "; ".join(candidato.efectos) or "método con estado (usa self)"
            print(f"'{candidato.funcion}' queda fuera del alcance (solo funciones puras): {motivo}.", file=sys.stderr)
            return 1
    else:
        candidatos = daemon.triage.compilar_candidatos(limite_candidatos=1)
        if not candidatos:
            print("No hay funciones operables que reformar.", file=sys.stderr)
            return 1
        candidato = candidatos[0]

    resultado = daemon.evolucionar_candidato(candidato)
    _imprimir_json({"funcion": candidato.funcion, "archivo": candidato.archivo, **{
        k: v for k, v in resultado.items() if k in ("resultado", "motivo", "intentos", "reforma", "codigo")
    }})
    return 0 if resultado["resultado"] in RESULTADOS_EXITOSOS else 1


# ---------------------------------------------------------------------------------------------
# estado
# ---------------------------------------------------------------------------------------------

def _leer_json(ruta: Path) -> Any:
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _lineas_jsonl(ruta: Path) -> List[Dict[str, Any]]:
    try:
        lineas = ruta.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    registros: List[Dict[str, Any]] = []
    for linea in lineas:
        try:
            dato = json.loads(linea)
        except ValueError:
            continue  # línea truncada por un cierre abrupto
        if isinstance(dato, dict):
            registros.append(dato)
    return registros


def _leer_memoria(base: Path) -> Dict[str, Any]:
    """Resumen de la biblioteca con una conexión de solo lectura: no crea tablas, no cambia el diario ni migra nada."""
    try:
        con = sqlite3.connect(f"{base.as_uri()}?mode=ro", uri=True, timeout=1)
    except sqlite3.Error as err:
        return {"existe": True, "error": f"{type(err).__name__}: {err}"}
    try:
        def contar(donde: str = "", parametros: tuple = ()) -> int:
            return int(con.execute(f"SELECT COUNT(*) FROM recuerdos{donde}", parametros).fetchone()[0])

        def meta(clave: str, defecto: int) -> int:
            fila = con.execute("SELECT valor FROM meta WHERE clave=?", (clave,)).fetchone()
            return int(fila[0]) if fila else defecto

        return {
            "existe": True,
            "recuerdos": contar(),
            "episodios": contar(" WHERE clase=?", ("episodica",)),
            "generacion": meta("generacion", 1),
            "revision": meta("revision", 0),
            "optimizaciones": contar(" WHERE categoria=?", ("optimizacion",)),
            "intentos_reforma": contar(" WHERE categoria=?", ("intento_reforma",)),
        }
    except (sqlite3.Error, ValueError) as err:  # base bloqueada, sin inicializar o que no es de la biblioteca
        return {"existe": True, "error": f"{type(err).__name__}: {err}"}
    finally:
        con.close()


def recopilar_estado(raiz_proyecto: str | Path, raiz_mente: Optional[str | Path] = None) -> Dict[str, Any]:
    """Resumen del estado de una mente. Solo lee: no modifica nada ni recupera transacciones.

    La base de la memoria se abre con `mode=ro`; al leer una base en modo WAL SQLite puede crear sus archivos auxiliares
    `-shm`/`-wal` (los crea cualquier lector), pero no toca el contenido ni el esquema.
    """
    proyecto = Path(raiz_proyecto).resolve()
    mente = Path(raiz_mente).resolve() if raiz_mente else proyecto / ".mente"
    estado: Dict[str, Any] = {"proyecto": str(proyecto), "mente": str(mente), "mente_existe": mente.is_dir()}

    base = mente / "memoria" / "biblioteca.sqlite3"
    estado["memoria"] = _leer_memoria(base) if base.is_file() else {"existe": False}

    dir_daemon = mente / "daemon"
    funciones = _leer_json(dir_daemon / "estado.json") or {}
    bitacora = _lineas_jsonl(dir_daemon / "bitacora.jsonl")
    estado["daemon"] = {
        "en_ejecucion": CandadoInstancia(dir_daemon / "candado").esta_ocupado(),
        "parar_pendiente": (mente / "PARAR").exists(),
        "funciones": {
            clave: {"intentos": r.get("intentos", 0), "ultimo": (r.get("resultados") or [{}])[-1].get("resultado")}
            for clave, r in funciones.items() if isinstance(r, dict)
        },
        "entradas_bitacora": len(bitacora),
        "ultimo_informe": bitacora[-1] if bitacora else None,
    }

    guardian = _leer_json(mente / "observacion" / "estado_guardian.json") or {}
    incidentes = guardian.get("incidentes", []) if isinstance(guardian, dict) else []
    estado["guardian"] = {
        "zonas_congeladas": sorted(guardian.get("zonas_congeladas", [])) if isinstance(guardian, dict) else [],
        "incidentes_abiertos": sum(1 for i in incidentes if i.get("estado") in ("congelada", "aislamiento_mantenido")),
    }

    ultimas: Dict[str, str] = {}
    for registro in _lineas_jsonl(mente / "autoridad" / "transacciones_fisicas.jsonl"):
        if "id_transaccion" in registro:
            ultimas[registro["id_transaccion"]] = registro.get("estado", "?")
    estado["transacciones"] = {
        "total": len(ultimas),
        "pendientes": sum(1 for e in ultimas.values() if e == "iniciada"),
        "revertidas": sum(1 for e in ultimas.values() if e == "revertida"),
    }

    adoptadas = _leer_json(mente / "trabajo" / "adoptadas.json")
    estado["tierra"] = {
        "tareas_adoptadas": len(adoptadas) if isinstance(adoptadas, dict) else 0,
        "ciclos": len(_lineas_jsonl(mente / "trabajo" / "ciclos.jsonl")),
    }
    return estado


def _texto_estado(e: Dict[str, Any]) -> str:
    m, d, g, t, ti = e["memoria"], e["daemon"], e["guardian"], e["transacciones"], e["tierra"]
    lineas = [f"Proyecto: {e['proyecto']}", f"Mente:    {e['mente']}" + ("" if e["mente_existe"] else "  (aún no existe)")]
    if m.get("error"):
        lineas.append(f"Memoria:  no se pudo leer ({m['error']})")
    elif m["existe"]:
        lineas.append(f"Memoria:  {m['recuerdos']} recuerdos (generación {m['generacion']}), "
                      f"{m['optimizaciones']} optimizaciones adoptadas, {m['intentos_reforma']} intentos fallidos anotados")
    else:
        lineas.append("Memoria:  vacía")
    lineas.append(f"Daemon:   {'EN EJECUCIÓN' if d['en_ejecucion'] else 'parado'}"
                  + ("; PARAR pendiente" if d["parar_pendiente"] else "")
                  + f"; {d['entradas_bitacora']} entradas en la bitácora")
    for clave, r in sorted(d["funciones"].items()):
        lineas.append(f"          {clave}: {r['intentos']} intentos, último: {r['ultimo']}")
    if d["ultimo_informe"]:
        u = d["ultimo_informe"]
        lineas.append(f"          último informe: {u.get('estado')} {u.get('funcion', '')} {u.get('resultado', u.get('motivo', ''))}".rstrip())
    zonas = ", ".join(g["zonas_congeladas"]) or "ninguna"
    lineas.append(f"Guardián: zonas congeladas: {zonas}; incidentes abiertos: {g['incidentes_abiertos']}")
    lineas.append(f"Cirugías: {t['total']} transacciones ({t['pendientes']} pendientes, {t['revertidas']} revertidas)")
    lineas.append(f"Tierra:   {ti['tareas_adoptadas']} tareas adoptadas en {ti['ciclos']} ciclos")
    return "\n".join(lineas)


def cmd_estado(args: argparse.Namespace) -> int:
    estado = recopilar_estado(args.proyecto, args.mente)
    if args.json:
        _imprimir_json(estado)
    else:
        print(_texto_estado(estado))
    return 0


# ---------------------------------------------------------------------------------------------
# tierra (antes `arrancar_tierra.py`)
# ---------------------------------------------------------------------------------------------

def cmd_tierra(args: argparse.Namespace) -> int:
    from mundo_mental.banco_tareas import TAREAS_BANCO
    from mundo_mental.razonador import crear_razonador
    from mundo_mental.tierra import crear_tierra

    # Como el resto de comandos, la mente es `<proyecto>/.mente` salvo que se indique `--raiz`.
    raiz = Path(args.raiz) if args.raiz else Path(args.proyecto) / ".mente"
    raiz.mkdir(parents=True, exist_ok=True)
    archivo_parar = raiz / "PARAR"
    archivo_parar.unlink(missing_ok=True)

    razonador = None
    if not args.sin_modelo:
        env = {
            "MUNDO_MENTAL_API_URL": os.environ.get("MUNDO_MENTAL_API_URL", "http://127.0.0.1:11434/v1"),
            "MUNDO_MENTAL_MODELO": os.environ.get("MUNDO_MENTAL_MODELO", "qwen2.5-coder:3b"),
            "MUNDO_MENTAL_API_KEY": os.environ.get("MUNDO_MENTAL_API_KEY", "local"),
        }
        # Peor caso por ciclo: 3 intentos por cada tarea del banco aún sin adoptar.
        razonador = crear_razonador(env, max_llamadas=args.latidos * 3 * len(TAREAS_BANCO))

    tierra = crear_tierra(raiz, razonador=razonador)
    print("=== TIERRA VIVA INICIADA ===")
    print(f"Raiz: {raiz.resolve()}")
    print(f"Modo: {'Con modelo LLM' if razonador else 'Determinista / Sin modelo'}")
    print(f"Latidos programados: {args.latidos}")
    print(f"(Para detener en cualquier momento: crea el archivo '{archivo_parar}' o presiona Ctrl+C)\n")

    latido = 0
    try:
        while latido < args.latidos:
            if archivo_parar.exists():
                print("\n[Detención] Detectado archivo PARAR. Cerrando ciclo de Tierra de forma ordenada...")
                break
            latido += 1
            print(f"-> Latido {latido}/{args.latidos}...", end=" ", flush=True)
            inicio = time.time()
            informe = tierra.ejecutar_ciclo(latido)
            print(f"Hecho ({time.time() - inicio:.2f}s) | Adoptadas totales: {informe['tareas_resueltas']} | "
                  f"Nuevas: {informe['nuevas_adoptadas']}")
            time.sleep(args.pausa)
    except KeyboardInterrupt:
        print("\n[Interrupción] Ctrl+C recibido. Guardando estado y saliendo.")
    finally:
        print("\n=== RESUMEN DE EJECUCIÓN ===")
        print(f"Tareas resueltas en libro: {len(tierra.adoptadas)}")
        print(f"Generación actual Genoma: {tierra.genoma.generacion_actual}")
        print("Ciclo finalizado limpiamente.")
    return 0


# ---------------------------------------------------------------------------------------------
# visor (el cerebro 3D en el navegador)
# ---------------------------------------------------------------------------------------------

def cmd_visor(args: argparse.Namespace) -> int:
    from mundo_mental.visor import servir

    return servir(args.proyecto, args.subdirectorio, args.mente, puerto=args.puerto, abrir=not args.no_abrir)


# ---------------------------------------------------------------------------------------------
# parser y punto de entrada
# ---------------------------------------------------------------------------------------------

def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mundo-mental", description="Mundo Mental: auto-optimización de código con un LLM local."
    )
    parser.add_argument("--version", action="version", version=f"mundo-mental {_version()}")
    parser.add_argument("-v", "--verbose", action="store_true", help="Muestra el registro detallado (logging)")
    sub = parser.add_subparsers(dest="comando", metavar="COMANDO")

    p = sub.add_parser("escanear", help="Lista las funciones candidatas a reformar")
    p.add_argument("--proyecto", default=".", help="Raíz del proyecto")
    p.add_argument("--subdirectorio", default="mundo_mental", help="Carpeta del código dentro del proyecto")
    p.add_argument("--limite", type=int, default=10, help="Cuántos candidatos mostrar")
    p.add_argument("--metodos", action="store_true", help="Incluye métodos con estado (Corazon no los reforma)")
    p.add_argument("--todo", action="store_true", help="Incluye funciones con efectos (fuera del alcance de la reforma)")
    p.add_argument("--json", action="store_true", help="Salida en JSON")
    p.set_defaults(ejecutar=cmd_escanear)

    p = sub.add_parser("evolucionar", help="Reforma una función (la indicada o la mejor candidata)")
    p.add_argument("funcion", nargs="?", help="Nombre de la función (`f` o `Clase.metodo_estatico`); sin él, la mejor candidata")
    p.add_argument("--archivo", default=None, help="Desambigua si el nombre existe en varios archivos")
    agregar_argumentos(p)
    p.set_defaults(ejecutar=cmd_evolucionar)

    p = sub.add_parser("daemon", help="Bucle autónomo de reforma (se detiene con .mente/PARAR o Ctrl+C)")
    agregar_argumentos(p)
    p.add_argument("--ciclos", type=int, default=None, help="Número máximo de ciclos (por defecto, sin límite)")
    p.add_argument("--pausa", type=float, default=5.0, help="Segundos entre ciclos")
    p.set_defaults(ejecutar=ejecutar_desde_args)

    p = sub.add_parser("estado", help="Muestra el estado de la memoria, el daemon, el guardián y las cirugías")
    p.add_argument("--proyecto", default=".", help="Raíz del proyecto")
    p.add_argument("--mente", default=None, help="Carpeta de estado (por defecto <proyecto>/.mente)")
    p.add_argument("--json", action="store_true", help="Salida en JSON")
    p.set_defaults(ejecutar=cmd_estado)

    p = sub.add_parser("tierra", help="Orquestador Tierra: resuelve el banco de tareas")
    p.add_argument("--proyecto", default=".", help="Raíz del proyecto (la mente es <proyecto>/.mente)")
    p.add_argument("--raiz", default=None, help="Directorio de persistencia de la mente (sustituye a <proyecto>/.mente)")
    p.add_argument("--latidos", type=int, default=10, help="Número total de latidos a ejecutar")
    p.add_argument("--pausa", type=float, default=1.0, help="Pausa en segundos entre latidos")
    p.add_argument("--sin-modelo", action="store_true", help="Usa el resolutor determinista, sin LLM")
    p.set_defaults(ejecutar=cmd_tierra)

    p = sub.add_parser("visor", help="Abre el cerebro 3D en el navegador: todo lo que pasa en la mente, en vivo")
    p.add_argument("--proyecto", default=".", help="Raíz del proyecto que se dibuja")
    p.add_argument("--subdirectorio", default="mundo_mental", help="Carpeta del código (si no existe, todo el proyecto)")
    p.add_argument("--mente", default=None, help="Carpeta de estado (por defecto <proyecto>/.mente)")
    p.add_argument("--puerto", type=int, default=8765, help="Puerto local (si está ocupado, prueba los siguientes)")
    p.add_argument("--no-abrir", action="store_true", help="No abre el navegador")
    p.set_defaults(ejecutar=cmd_visor)

    p = sub.add_parser("ram", help="Muestra o cambia el modo de RAM del entrenamiento (bajo, medio, alto, auto)")
    p.add_argument("modo", nargs="?", choices=("bajo", "medio", "alto", "auto"))
    p.add_argument("--mente", default="entrenamiento/.mente", help="Mente del entrenamiento")
    p.set_defaults(ejecutar=cmd_ram)
    return parser


def cmd_ram(args) -> int:
    from mundo_mental import memoria_ram
    mente = Path(args.mente)
    if args.modo:
        memoria_ram.guardar_modo(mente, args.modo)
        print(f"Modo de RAM: {args.modo}. El entrenamiento lo aplica desde su próxima pasada.")
        return 0
    modo = memoria_ram.leer_modo(mente)
    libre = memoria_ram.ram_libre_mb()
    print(f"Modo de RAM: {modo}" + (f" (ahora elegiría {memoria_ram.elegir(modo, libre)})" if modo == "auto" else "")
          + f"; {libre} MB libres.\n" + memoria_ram.describir())
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    if not args.comando:
        parser.print_help()
        return 2
    logging.basicConfig(
        level=logging.INFO if args.verbose or args.comando == "daemon" else logging.WARNING,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if args.comando in ("evolucionar", "daemon", "visor"):
        # Las llamadas reales entre funciones de este proceso, para que el visor las dibuje (ver `actividad`).
        from mundo_mental import actividad

        actividad.iniciar(Path(args.mente) if getattr(args, "mente", None) else Path(args.proyecto) / ".mente")
    try:
        return int(args.ejecutar(args))
    except CandadoOcupado as err:
        print(err, file=sys.stderr)
        return 2
    except ValueError as err:  # configuración inválida (carpeta de código inexistente, proveedor desconocido...)
        if args.verbose:
            raise
        print(f"Error: {err}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrumpido.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
