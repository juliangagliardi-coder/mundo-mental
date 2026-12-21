"""Regresiones de la revisión de código de la Fase 4 (un grupo de tests por hallazgo)."""
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from datos_sembrado import BUENO, SEMBRADO, TESTS_DEL_PROYECTO
from mundo_mental import cli
from mundo_mental.biblioteca_v3 import BibliotecaV3
from mundo_mental.cirujano_ast import CirujanoAST
from mundo_mental.daemon import CandadoInstancia, DaemonEvolutivo
from mundo_mental.escaner_ast import EscanerASTIndustrial
from mundo_mental.modelos import RUTA_GGUF_POR_DEFECTO, ModeloHTTP, ModeloLocalGGUF, crear_modelo
from mundo_mental.triage_evolutivo import MotorTriageEvolutivo

LENTA = "def lenta(lista):\n    r = []\n    for x in lista:\n        if x not in r:\n            r.append(x)\n    return r\n"


# ---- 1. el escaneo no se sale del código del proyecto -------------------------------------------------

def test_el_escaner_ignora_entornos_virtuales_y_dependencias(tmp_path):
    (tmp_path / "propio.py").write_text(LENTA, encoding="utf-8")
    for ruta in (".venv/Lib/site-packages/terceros.py", "node_modules/x/y.py", "build/lib/generado.py",
                 "paquete.egg-info/script.py", "venv/modulo.py"):
        destino = tmp_path / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(LENTA, encoding="utf-8")

    reportes = EscanerASTIndustrial(tmp_path).escanear_directorio(".")

    assert list(reportes) == ["propio.py"]


def test_una_carpeta_ignorada_por_encima_de_la_raiz_no_cuenta(tmp_path):
    # Antes se miraban las partes de la ruta absoluta: un proyecto dentro de `build/` o `env/` no se escaneaba nunca.
    raiz = tmp_path / "build" / "env" / "proyecto"
    raiz.mkdir(parents=True)
    (raiz / "propio.py").write_text(LENTA, encoding="utf-8")

    assert list(EscanerASTIndustrial(raiz).escanear_directorio(".")) == ["propio.py"]


def test_sin_la_carpeta_de_codigo_los_comandos_fallan_en_vez_de_ampliar_el_alcance(tmp_path, capsys):
    (tmp_path / "propio.py").write_text(LENTA, encoding="utf-8")

    for comando in (["escanear"], ["evolucionar", "--simular"], ["daemon", "--ciclos", "1", "--simular"]):
        assert cli.main([*comando, "--proyecto", str(tmp_path)]) == 1
        assert "No existe la carpeta de código 'mundo_mental'" in capsys.readouterr().err
    with pytest.raises(ValueError):
        DaemonEvolutivo(tmp_path)
    assert not (tmp_path / ".mente").exists()  # falló antes de crear nada
    assert cli.main(["escanear", "--proyecto", str(tmp_path), "--subdirectorio", "."]) == 0


# ---- 2. `estado` solo lee ----------------------------------------------------------------------------

def hash_de(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()


def _archivos_propios(mente):
    """Archivos de la mente salvo los auxiliares `-shm`/`-wal`, que SQLite crea al LEER cualquier base en modo WAL."""
    return sorted(str(p.relative_to(mente)) for p in mente.rglob("*") if not p.name.endswith(("-shm", "-wal")))


def test_estado_no_modifica_la_base_ni_crea_archivos(tmp_path):
    mente = tmp_path / ".mente"
    with BibliotecaV3.en_raiz(mente) as biblioteca:
        biblioteca.registrar_episodio("def f(): pass", categoria="optimizacion")
    base = mente / "memoria" / "biblioteca.sqlite3"
    antes = (hash_de(base), _archivos_propios(mente))

    estado = cli.recopilar_estado(tmp_path)

    assert estado["memoria"]["recuerdos"] == 1 and estado["memoria"]["optimizaciones"] == 1
    assert "error" not in estado["memoria"]
    assert (hash_de(base), _archivos_propios(mente)) == antes


def test_estado_funciona_mientras_otro_proceso_escribe_en_la_base(tmp_path):
    mente = tmp_path / ".mente"
    BibliotecaV3.en_raiz(mente).cerrar()
    base = mente / "memoria" / "biblioteca.sqlite3"
    escritor = sqlite3.connect(str(base), isolation_level=None)
    try:
        escritor.execute("BEGIN IMMEDIATE")  # toma el bloqueo de escritura y no lo suelta
        escritor.execute("INSERT INTO meta (clave, valor) VALUES ('x', '1')")

        memoria = cli.recopilar_estado(tmp_path)["memoria"]
    finally:
        escritor.rollback()
        escritor.close()

    assert memoria["existe"] is True and "error" not in memoria  # antes: 5 s esperando y `database is locked`


def test_estado_con_una_base_ajena_o_dañada_informa_sin_romper(tmp_path):
    (tmp_path / ".mente" / "memoria").mkdir(parents=True)
    (tmp_path / ".mente" / "memoria" / "biblioteca.sqlite3").write_bytes(b"esto no es sqlite" * 50)

    memoria = cli.recopilar_estado(tmp_path)["memoria"]

    assert memoria["existe"] is True and memoria["error"]
    assert "no se pudo leer" in cli._texto_estado(cli.recopilar_estado(tmp_path))


def test_el_candado_se_consulta_sin_crear_ni_escribir_nada(tmp_path):
    candado = CandadoInstancia(tmp_path / "daemon" / "candado")
    assert candado.esta_ocupado() is False
    assert not (tmp_path / "daemon").exists()  # consultar no crea la carpeta ni el archivo

    candado.adquirir()
    try:
        assert CandadoInstancia(tmp_path / "daemon" / "candado").esta_ocupado() is True
    finally:
        candado.liberar()
    assert CandadoInstancia(tmp_path / "daemon" / "candado").esta_ocupado() is False


# ---- 3. el modelo GGUF se busca respecto al proyecto, no al directorio actual ------------------------------

def test_la_ruta_del_gguf_se_resuelve_contra_el_proyecto(tmp_path, monkeypatch):
    proyecto = tmp_path / "proyecto"
    (proyecto / "modelos").mkdir(parents=True)
    (proyecto / RUTA_GGUF_POR_DEFECTO).write_bytes(b"gguf falso")
    otro = tmp_path / "otra_carpeta"
    otro.mkdir()
    monkeypatch.chdir(otro)  # se lanza el comando desde cualquier otro sitio
    from mundo_mental import modelos
    monkeypatch.setattr(modelos, "RAIZ_REPOSITORIO", tmp_path / "repo_sin_modelos")  # aislar el GGUF real del repo

    modelo = crear_modelo(entorno={}, raiz_proyecto=proyecto)

    assert isinstance(modelo, ModeloLocalGGUF)
    assert modelo.ruta == proyecto / RUTA_GGUF_POR_DEFECTO
    # Sin el archivo, cae en http (y lo registra).
    (proyecto / RUTA_GGUF_POR_DEFECTO).unlink()
    assert isinstance(crear_modelo(entorno={}, raiz_proyecto=proyecto), ModeloHTTP)


def test_una_ruta_gguf_relativa_explicita_tambien_se_busca_en_el_proyecto(tmp_path, monkeypatch):
    (tmp_path / "pesos").mkdir()
    (tmp_path / "pesos" / "m.gguf").write_bytes(b"x")
    monkeypatch.chdir(tmp_path.parent)

    modelo = crear_modelo(entorno={"MUNDO_MENTAL_GGUF": "pesos/m.gguf"}, raiz_proyecto=tmp_path)

    assert isinstance(modelo, ModeloLocalGGUF) and modelo.ruta == tmp_path / "pesos" / "m.gguf"


# ---- 4. los finales de línea CRLF se conservan -----------------------------------------------------------

def test_detectar_y_escribir_con_crlf(tmp_path):
    crlf, lf = tmp_path / "crlf.py", tmp_path / "lf.py"
    crlf.write_bytes(b"a = 1\r\nb = 2\r\n")
    lf.write_bytes(b"a = 1\nb = 2\n")
    assert CirujanoAST.detectar_fin_de_linea(crlf) == "\r\n"
    assert CirujanoAST.detectar_fin_de_linea(lf) == "\n"
    assert CirujanoAST.detectar_fin_de_linea(tmp_path / "no_existe.py") == "\n"

    CirujanoAST.escribir_archivo_atomico(crlf, "a = 1\nb = 3\n", fin_de_linea="\r\n")
    CirujanoAST.escribir_archivo_atomico(lf, "a = 1\nb = 3\n")

    assert crlf.read_bytes() == b"a = 1\r\nb = 3\r\n"
    assert lf.read_bytes() == b"a = 1\nb = 3\n"
    with pytest.raises(ValueError):
        CirujanoAST.escribir_archivo_atomico(lf, "x", fin_de_linea="\r")


@pytest.mark.lento
def test_reformar_un_archivo_crlf_no_cambia_los_finales_de_linea_del_resto(tmp_path):
    (tmp_path / "sembrado.py").write_bytes(SEMBRADO.replace("\n", "\r\n").encode("utf-8"))
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_sembrado.py").write_text(TESTS_DEL_PROYECTO, encoding="utf-8")
    respuestas = tmp_path / "respuestas.json"
    respuestas.write_text(json.dumps([BUENO]), encoding="utf-8")
    entorno = dict(os.environ, MUNDO_MENTAL_PROVEEDOR="guionado", MUNDO_MENTAL_RESPUESTAS=str(respuestas),
                   PYTHONUTF8="1", PYTHONIOENCODING="utf-8")

    proceso = subprocess.run(
        [sys.executable, "-m", "mundo_mental", "evolucionar", "deduplicar", "--proyecto", str(tmp_path),
         "--subdirectorio", "."],
        cwd=tmp_path, env=entorno, capture_output=True, text=True, encoding="utf-8", timeout=240,
    )

    assert proceso.returncode == 0, proceso.stderr
    datos = (tmp_path / "sembrado.py").read_bytes()
    assert b"vistos = set()" in datos
    assert datos.count(b"\r\n") == datos.count(b"\n") > 10  # todas las líneas siguen en CRLF, ninguna en LF suelta


# ---- 5. una sola definición de «operable» ----------------------------------------------------------------

def test_el_candidato_lleva_el_flag_operable_del_escaner(tmp_path):
    (tmp_path / "mod.py").write_text(
        LENTA + "\n\ndef con_io(ruta):\n    return open(ruta).read()\n\n\nclass C:\n"
        "    @staticmethod\n    def estatica(a):\n        return sorted(a)\n\n    def con_self(self):\n        return self\n",
        encoding="utf-8",
    )

    todos = MotorTriageEvolutivo(tmp_path, ".").compilar_candidatos(limite_candidatos=20, incluir_metodos=True, solo_puras=False)

    assert {c.funcion: c.operable for c in todos} == {"lenta": True, "con_io": False, "C.estatica": True, "C.con_self": False}


# ---- 7. `tierra` cuelga de --proyecto como los demás comandos ------------------------------------------------

def test_tierra_usa_la_mente_del_proyecto_y_no_la_del_directorio_actual(tmp_path, monkeypatch):
    proyecto, otro = tmp_path / "proyecto", tmp_path / "otro"
    proyecto.mkdir()
    otro.mkdir()
    monkeypatch.chdir(otro)

    codigo = cli.main(["tierra", "--proyecto", str(proyecto), "--latidos", "1", "--pausa", "0", "--sin-modelo"])

    assert codigo == 0
    assert (proyecto / ".mente" / "trabajo" / "ciclos.jsonl").is_file()
    assert not (otro / ".mente").exists()
    # `--raiz` sigue mandando si se indica.
    assert cli.main(["tierra", "--raiz", str(tmp_path / "mente_propia"), "--latidos", "1", "--pausa", "0", "--sin-modelo"]) == 0
    assert (tmp_path / "mente_propia" / "trabajo" / "ciclos.jsonl").is_file()


# ---- el núcleo de seguridad está protegido por defecto -----------------------------------------------------

def test_evolucionar_rechaza_un_archivo_protegido_salvo_que_se_pida(tmp_path, capsys):
    (tmp_path / "evaluador.py").write_text(LENTA, encoding="utf-8")

    codigo = cli.main(["evolucionar", "lenta", "--proyecto", str(tmp_path), "--subdirectorio", ".", "--simular"])

    assert codigo == 1
    assert "archivo protegido (evaluador.py)" in capsys.readouterr().err
    # --proteger añade archivos propios a la lista.
    (tmp_path / "mio.py").write_text(LENTA.replace("lenta", "otra"), encoding="utf-8")
    codigo = cli.main(["evolucionar", "otra", "--proyecto", str(tmp_path), "--subdirectorio", ".", "--simular", "--proteger", "mio.py"])
    assert codigo == 1
    assert "archivo protegido (mio.py)" in capsys.readouterr().err
