"""`registrar_refutadas` anota solo los pares divergentes que aún no estaban, sin tocar los datos originales."""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "entrenamiento"))


def test_registra_las_divergentes_nuevas_una_sola_vez(tmp_path, monkeypatch):
    import entrenamiento.adopciones as adopciones
    import entrenamiento.revalidar_adopciones as rev

    ruta = tmp_path / "refutadas.json"
    ruta.write_text(json.dumps([{"funcion": "vieja", "expresion": "x", "huella": "h0"}]), encoding="utf-8")
    monkeypatch.setattr(adopciones, "REFUTADAS", ruta)
    monkeypatch.setattr(rev, "REFUTADAS", ruta)
    salida = tmp_path / "salida.jsonl"
    filas = [{"huella": "h0", "funcion": "vieja", "estado": "divergente", "contraejemplo": "(1,)"},
             {"huella": "h1", "funcion": "nueva", "estado": "divergente", "contraejemplo": "('a',)"},
             {"huella": "h2", "funcion": "buena", "estado": "equivalente", "contraejemplo": None}]
    salida.write_text("\n".join(json.dumps(f) for f in filas), encoding="utf-8")
    nuevas = rev.registrar_refutadas(salida, tmp_path / "no_importa")
    assert [n["huella"] for n in nuevas] == ["h1"]
    assert [r["huella"] for r in json.loads(ruta.read_text(encoding="utf-8"))] == ["h0", "h1"]
    assert rev.registrar_refutadas(salida, tmp_path / "no_importa") == []
