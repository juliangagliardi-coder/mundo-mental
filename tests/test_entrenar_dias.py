"""Supervisor de días: estado en disco, latido y reanudación tras un apagado."""
import importlib.util
import sys
import threading
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "entrenamiento"))
_spec = importlib.util.spec_from_file_location("entrenar_dias", RAIZ / "entrenamiento" / "entrenar_dias.py")
dias = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dias)


def test_estado_ida_y_vuelta(tmp_path):
    dias.guardar_estado(tmp_path, {"fin": 123.0, "terminado": False})
    assert dias.leer_estado(tmp_path) == {"fin": 123.0, "terminado": False}
    assert not (tmp_path / "estado.json.tmp").exists()


def test_estado_roto_o_ausente_es_none(tmp_path):
    assert dias.leer_estado(tmp_path) is None
    (tmp_path / "estado.json").write_text("{cortado", encoding="utf-8")
    assert dias.leer_estado(tmp_path) is None


def test_el_latido_anota_la_hora_y_para(tmp_path):
    parar = threading.Event()
    hilo = threading.Thread(target=dias.latir, args=(tmp_path, parar, 0.01))
    hilo.start()
    time.sleep(0.05)
    parar.set()
    hilo.join(1)
    assert not hilo.is_alive()
    assert abs(dias.ultimo_latido(tmp_path) - time.time()) < 5


def _main_en(tmp_path, monkeypatch, *argv):
    monkeypatch.setattr(dias, "CARPETA", tmp_path)
    llamadas = []
    monkeypatch.setattr(dias, "supervisar", lambda estado, *a: llamadas.append(estado) or "tiempo")
    monkeypatch.setattr(dias, "mantener_despierto", lambda: None)
    return dias.main(list(argv)), llamadas


def test_reanudar_sin_entrenamiento_no_hace_nada(tmp_path, monkeypatch):
    codigo, llamadas = _main_en(tmp_path, monkeypatch, "--reanudar")
    assert codigo == 0 and llamadas == []


def test_reanudar_uno_terminado_o_vencido_no_hace_nada(tmp_path, monkeypatch):
    dias.guardar_estado(tmp_path, {"fin": time.time() + 9999, "terminado": True})
    assert _main_en(tmp_path, monkeypatch, "--reanudar")[1] == []
    dias.guardar_estado(tmp_path, {"fin": time.time() - 1, "terminado": False})
    assert _main_en(tmp_path, monkeypatch, "--reanudar")[1] == []


def test_reanudar_sigue_hasta_la_misma_hora_y_anota_el_corte(tmp_path, monkeypatch):
    fin = time.time() + 3600
    dias.guardar_estado(tmp_path, {"fin": fin, "terminado": False})
    (tmp_path / "latido.txt").write_text("1000 1970-01-01 00:16:40\n", encoding="utf-8")
    codigo, llamadas = _main_en(tmp_path, monkeypatch, "--reanudar")
    assert codigo == 0 and llamadas[0]["fin"] == fin
    assert dias.leer_estado(tmp_path)["terminado"] is True
    registro = "".join(p.read_text(encoding="utf-8") for p in tmp_path.glob("*.log"))
    assert "Reanudo tras un corte" in registro


def test_nuevo_guarda_la_hora_de_fin(tmp_path, monkeypatch):
    codigo, llamadas = _main_en(tmp_path, monkeypatch, "--dias", "0.5")
    assert codigo == 0
    assert abs(llamadas[0]["fin"] - (time.time() + 43200)) < 60
