from mundo_mental import memoria_ram


def test_elegir_auto_segun_ram_libre():
    assert memoria_ram.elegir("auto", 8000) == "alto"
    assert memoria_ram.elegir("auto", 1300) == "medio"
    assert memoria_ram.elegir("auto", 1000) == "bajo"
    assert memoria_ram.elegir("medio", 100) == "medio"  # el modo pedido manda


def test_aplicar_siempre_sin_modelo(tmp_path, monkeypatch):
    monkeypatch.setattr(memoria_ram, "ram_libre_mb", lambda: 100)
    for modo in ("bajo", "alto", "auto"):
        efectivo, env, ajustes = memoria_ram.aplicar(modo, tmp_path, {"PATH": "x"})
        assert env["MUNDO_MENTAL_PROVEEDOR"] == "guionado" and ajustes["trabajadores"] >= 1
    assert memoria_ram.aplicar("auto", tmp_path, {})[0] == "bajo"


def test_guardar_y_leer_modo(tmp_path):
    assert memoria_ram.leer_modo(tmp_path) == "auto"
    memoria_ram.guardar_modo(tmp_path, "alto")
    assert memoria_ram.leer_modo(tmp_path) == "alto"
