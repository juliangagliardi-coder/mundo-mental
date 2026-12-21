"""Fase 4: comando único `mundo-mental` e integración del ciclo completo con un cerebro falso (sin LLM).

Escritos al estilo pytest (funciones y fixtures). Se ejecutan con `pytest`; el comando se lanza en subprocesos reales
(`python -m mundo_mental ...`) con el proveedor `guionado`, que responde con textos fijos en vez de llamar a un modelo.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from mundo_mental import cli
from mundo_mental.modelos import ModeloGuionado, crear_modelo
from mundo_mental.observacion import Guardian

from datos_sembrado import BUENO, MALO, ROMPE_SUITE, SEMBRADO, TESTS_DEL_PROYECTO

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent


@pytest.fixture
def proyecto(tmp_path):
    (tmp_path / "sembrado.py").write_text(SEMBRADO, encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_sembrado.py").write_text(TESTS_DEL_PROYECTO, encoding="utf-8")
    return tmp_path


@pytest.fixture
def mundo(proyecto, tmp_path_factory):
    """Devuelve `correr(respuestas, *args)`: ejecuta `python -m mundo_mental` con un modelo guionado."""
    carpeta = tmp_path_factory.mktemp("respuestas")

    def correr(respuestas, *args):
        archivo = carpeta / "respuestas.json"
        archivo.write_text(json.dumps(respuestas), encoding="utf-8")
        entorno = dict(os.environ, MUNDO_MENTAL_PROVEEDOR="guionado", MUNDO_MENTAL_RESPUESTAS=str(archivo),
                       PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
        return subprocess.run(
            [sys.executable, "-m", "mundo_mental", *args], cwd=proyecto, env=entorno, capture_output=True,
            text=True, encoding="utf-8", timeout=240,
        )

    return correr


def json_de(proceso):
    return json.loads(proceso.stdout)


def codigo_sembrado(proyecto):
    return (proyecto / "sembrado.py").read_text(encoding="utf-8")


def args_proyecto(proyecto):
    return ["--proyecto", str(proyecto), "--subdirectorio", "."]


# ---- ciclo completo por la línea de comandos -----------------------------------------------------

def test_flujo_completo_escanear_simular_evolucionar_y_estado(proyecto, mundo):
    base = args_proyecto(proyecto)

    # 1. escanear: `deduplicar` es candidata; `leer` tiene E/S y queda fuera del alcance.
    escaneo = json_de(mundo([], "escanear", *base, "--json"))
    nombres = [c["funcion"] for c in escaneo["candidatos"]]
    assert nombres == ["deduplicar"]
    # 4 = `deduplicar`, `leer` y los 2 métodos de test (métodos con self: no operables).
    assert escaneo["resumen"] == {"funciones_analizadas": 4, "operables": 1, "con_efectos": 1}
    assert any(a["tipo"] == "LINEAR_SEARCH_IN_LOOP" for a in escaneo["candidatos"][0]["anti_patrones"])

    # 2. estado inicial: mente vacía y `estado` no crea nada.
    inicial = json_de(mundo([], "estado", *base[:2], "--json"))
    assert inicial["memoria"] == {"existe": False}
    assert not (proyecto / ".mente").exists()

    # 3. simular: encuentra un candidato adoptable pero no escribe.
    simulado = mundo([BUENO], "evolucionar", "deduplicar", *base, "--simular")
    assert simulado.returncode == 0, simulado.stderr
    assert json_de(simulado)["resultado"] == "simulado_adoptable"
    assert codigo_sembrado(proyecto) == SEMBRADO

    # 4. evolucionar de verdad: adopta, escribe y la suite del proyecto pasa.
    real = mundo([MALO, BUENO], "evolucionar", "deduplicar", *base)
    assert real.returncode == 0, real.stderr
    resultado = json_de(real)
    assert resultado["resultado"] == "adoptado_y_escrito_en_disco"
    assert [i["estado"] for i in resultado["intentos"]] == ["divergente", "equivalente"]
    assert "vistos = set()" in codigo_sembrado(proyecto)

    # 5. estado final: la memoria recuerda la optimización y hay una cirugía confirmada.
    final = json_de(mundo([], "estado", *base[:2], "--json"))
    assert final["memoria"]["optimizaciones"] == 1
    assert final["transacciones"] == {"total": 1, "pendientes": 0, "revertidas": 0}
    assert final["daemon"]["en_ejecucion"] is False
    assert final["daemon"]["entradas_bitacora"] == 2  # la simulación y la reforma real


def test_evolucionar_rechaza_lo_que_esta_fuera_del_alcance_o_no_existe(proyecto, mundo):
    base = args_proyecto(proyecto)
    fuera = mundo([BUENO], "evolucionar", "leer", *base)
    assert fuera.returncode == 1
    assert "fuera del alcance" in fuera.stderr
    ausente = mundo([BUENO], "evolucionar", "no_existe", *base)
    assert ausente.returncode == 1
    assert "No se encontró" in ausente.stderr
    assert codigo_sembrado(proyecto) == SEMBRADO


def test_evolucionar_sin_nombre_toma_la_mejor_candidata(proyecto, mundo):
    proceso = mundo([BUENO], "evolucionar", *args_proyecto(proyecto), "--simular")
    assert proceso.returncode == 0, proceso.stderr
    assert json_de(proceso)["funcion"] == "deduplicar"


def test_el_daemon_revierte_un_candidato_que_rompe_la_suite_y_estado_lo_refleja(proyecto, mundo):
    proceso = mundo([ROMPE_SUITE], "daemon", *args_proyecto(proyecto), "--ciclos", "1", "--pausa", "0", "--intentos", "1")

    assert proceso.returncode == 0, proceso.stderr
    informe = json.loads(proceso.stdout.strip().splitlines()[-1])
    assert informe["resultado"] == "revertido_por_regresion_global"
    assert codigo_sembrado(proyecto) == SEMBRADO  # el archivo vuelve a su estado original

    estado = json_de(mundo([], "estado", *args_proyecto(proyecto)[:2], "--json"))
    assert estado["daemon"]["funciones"]["sembrado.py::deduplicar"] == {"intentos": 1, "ultimo": "revertido_por_regresion_global"}
    assert estado["transacciones"]["revertidas"] == 1
    assert estado["guardian"]["incidentes_abiertos"] == 0  # el rollback emite una alarma, pero nadie despertó al guardián


def test_el_daemon_adopta_un_candidato_bueno_y_agota_su_presupuesto(proyecto, mundo):
    proceso = mundo([BUENO], "daemon", *args_proyecto(proyecto), "--ciclos", "3", "--pausa", "0", "--intentos", "1")

    assert proceso.returncode == 0, proceso.stderr
    estados = [json.loads(linea)["estado"] for linea in proceso.stdout.strip().splitlines()]
    # Tras adoptar, el código nuevo queda marcado como ya optimizado: no se vuelve a gastar el modelo en él.
    assert estados == ["reforma", "sin_candidatos"]
    assert "vistos = set()" in codigo_sembrado(proyecto)
    estado = json_de(mundo([], "estado", *args_proyecto(proyecto)[:2], "--json"))
    assert estado["daemon"]["funciones"]["sembrado.py::deduplicar"]["ultimo"] == "adoptado_y_escrito_en_disco"


def test_el_archivo_parar_detiene_el_daemon_por_la_cli(proyecto, mundo):
    (proyecto / ".mente").mkdir()
    (proyecto / ".mente" / "PARAR").write_text("", encoding="utf-8")

    proceso = mundo([BUENO], "daemon", *args_proyecto(proyecto), "--pausa", "0")

    assert proceso.returncode == 0
    assert json.loads(proceso.stdout.strip())["estado"] == "detenido"
    assert not (proyecto / ".mente" / "PARAR").exists()
    assert codigo_sembrado(proyecto) == SEMBRADO


# ---- CLI en proceso -------------------------------------------------------------------------------

def test_sin_comando_muestra_la_ayuda_y_sale_con_2(capsys):
    assert cli.main([]) == 2
    salida = capsys.readouterr().out
    for comando in ("escanear", "evolucionar", "daemon", "estado", "tierra"):
        assert comando in salida


def test_version_y_comando_desconocido(capsys):
    with pytest.raises(SystemExit) as salida:
        cli.main(["--version"])
    assert salida.value.code == 0
    assert "mundo-mental" in capsys.readouterr().out
    with pytest.raises(SystemExit) as desconocido:
        cli.main(["inexistente"])
    assert desconocido.value.code == 2


def test_estado_en_texto_sobre_una_mente_vacia(proyecto, capsys):
    assert cli.main(["estado", "--proyecto", str(proyecto)]) == 0
    texto = capsys.readouterr().out
    assert "Memoria:  vacía" in texto
    assert "Daemon:   parado" in texto
    assert not (proyecto / ".mente").exists()


def test_el_comando_esta_declarado_en_pyproject():
    tomllib = pytest.importorskip("tomllib")
    datos = tomllib.loads((RAIZ_PROYECTO / "pyproject.toml").read_text(encoding="utf-8"))
    assert datos["project"]["scripts"] == {"mundo-mental": "mundo_mental.cli:main"}
    assert "pytest" in datos["project"]["optional-dependencies"]["dev"][0]


# ---- proveedor guionado y ejecutor de la suite -----------------------------------------------------

def test_proveedor_guionado_lee_respuestas_de_un_archivo(tmp_path):
    archivo = tmp_path / "r.json"
    archivo.write_text(json.dumps(["uno", "dos"]), encoding="utf-8")
    modelo = crear_modelo(entorno={"MUNDO_MENTAL_PROVEEDOR": "guionado", "MUNDO_MENTAL_RESPUESTAS": str(archivo)})
    assert isinstance(modelo, ModeloGuionado)
    assert [modelo.generar("s", "u"), modelo.generar("s", "u")] == ["uno", "dos"]
    with pytest.raises(ValueError):
        crear_modelo(entorno={"MUNDO_MENTAL_PROVEEDOR": "guionado"})


def test_guardian_elige_pytest_cuando_el_proyecto_lo_configura(tmp_path):
    (tmp_path / "tests").mkdir()
    # Un test al estilo pytest que `unittest discover` no ve (no hay ningún TestCase).
    (tmp_path / "tests" / "test_estilo_pytest.py").write_text("def test_falla():\n    assert 1 == 2\n", encoding="utf-8")
    guardian = Guardian(tmp_path / ".mente")

    ok_unittest, salida_unittest = guardian.ejecutar_suite_de_pruebas(tmp_path / "tests", raiz_proyecto=tmp_path, ejecutor="unittest")
    ok_auto_sin_config, _ = guardian.ejecutar_suite_de_pruebas(tmp_path / "tests", raiz_proyecto=tmp_path)
    # Sin configuración de pytest se usa unittest, que no ve ningún test (y falla cerrado, no «pasa en vacío»).
    assert not ok_unittest and not ok_auto_sin_config
    assert "NO TESTS RAN" in salida_unittest

    (tmp_path / "conftest.py").write_text("", encoding="utf-8")  # el proyecto adopta pytest
    ok_auto, salida = guardian.ejecutar_suite_de_pruebas(tmp_path / "tests", raiz_proyecto=tmp_path)
    assert not ok_auto
    assert "assert 1 == 2" in salida
    ok_forzado, _ = guardian.ejecutar_suite_de_pruebas(tmp_path / "tests", raiz_proyecto=tmp_path, ejecutor="pytest")
    assert not ok_forzado
    assert guardian.ejecutar_suite_de_pruebas(tmp_path / "tests", ejecutor="otro")[0] is False
