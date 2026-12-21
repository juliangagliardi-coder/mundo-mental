import ast
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from entrenamiento import minar_mecanismos as minado


def _par(lento, rapido, commit="abc", mensaje="Speed up", repo="cpython"):
    return {"repo": repo, "archivo": "Lib/ejemplo.py", "nombre": "vieja", "commit": commit,
            "mensaje": mensaje, "lento": f"def vieja(xs):\n    return {lento}",
            "rapido": f"def vieja(xs):\n    return {rapido}"}


def _aplicar(plantilla, codigo):
    fn = ast.parse(codigo).body[0]
    return plantilla.regla.aplicar(fn), ast.unparse(fn)


class TestMinarMecanismos(TestCase):
    def test_expresa_el_cambio_minimo_y_conserva_el_hueco(self):
        dato = _par('str(sum(list(xs.values())))', 'str(sum(xs.values()))')
        plantillas = list(minado.extraer_plantillas([dato]))
        expresion, = [p for p in plantillas if p.tipo == "expresion" and "h0" in p.regla.antes]
        self.assertEqual((expresion.regla.antes, expresion.regla.despues), ("list(h0)", "h0"))
        self.assertEqual(_aplicar(expresion, "def otra(x): return max(list(x.keys()))"),
                         (True, "def otra(x):\n    return max(x.keys())"))
        self.assertTrue(any(p.tipo == "sentencias" for p in plantillas))

    def test_antiunifica_y_conserva_ambos_commits(self):
        a = _par("sum(list(xs[2:]), start=5)", "sum(xs[2:], start=5)", "abc")
        b = _par("sum(list(xs[3:]), start=5)", "sum(xs[3:], start=5)", "def", repo="networkx")
        plantillas = list(minado.extraer_plantillas([a, b]))
        general, = [p for p in plantillas if p.tipo == "sentencias" and "h0" in p.regla.antes]
        self.assertEqual({o.commit for o in general.origenes}, {"abc", "def"})
        self.assertEqual(_aplicar(general, "def otra(x): return sum(list(x[9:]), start=5)"),
                         (True, "def otra(x):\n    return sum(x[9:], start=5)"))

    def test_antiunifica_expresiones_con_contexto(self):
        a = _par("sum((xs[2:], []), start=5)", "sum((xs[2:], ()), start=5)", "abc")
        b = _par("sum((xs[3:], []), start=5)", "sum((xs[3:], ()), start=5)", "def")
        generalizadas = [p for p in minado.extraer_plantillas([a, b])
                         if p.tipo == "expresion" and len(p.origenes) == 2]
        self.assertTrue(generalizadas)
        self.assertTrue(any(_aplicar(p, "def otra(x): return sum((x[9:], []), start=5)")[0]
                            for p in generalizadas))

    def test_conserva_el_contexto_y_los_formatos(self):
        dato = _par('xs in (10, 20)', 'xs in {10, 20}')
        reglas = [p.regla for p in minado.extraer_plantillas([dato]) if p.tipo == "expresion"]
        self.assertTrue(reglas)
        self.assertTrue(all(" in " in regla.antes for regla in reglas))
        pares = _par('list(f"{xs}!")', 'tuple(f"{xs}?")')
        self.assertTrue(list(minado.extraer_plantillas([pares])))

    def test_filtra_mensaje_y_sitio_de_origen(self):
        dato = _par("list(xs)", "tuple(xs)")
        sin_rendimiento = dict(dato, mensaje="Fix formatting")
        self.assertEqual(list(minado.extraer_plantillas([sin_rendimiento])), [])
        plantillas = list(minado.extraer_plantillas([dato]))
        origen = Path("cpython/Lib/ejemplo.py")
        otra = Path("staging/otra.py")
        local = (origen, "ejemplo", "vieja", dato["lento"], dato["lento"])
        externa = (otra, "otra", "vieja", dato["lento"], dato["lento"])
        self.assertEqual(minado.medir_sitios(plantillas, [local]), ([], 0))
        registros, total = minado.medir_sitios(plantillas, [local, externa])
        self.assertEqual(total, 1)
        self.assertTrue(registros)
        self.assertTrue(all(d["sitios_stdlib"] == 1 for d in registros))

    def test_carga_catalogo_y_deduplica_codigo(self):
        from tempfile import TemporaryDirectory

        dato = _par("list(xs)", "tuple(xs)")
        plantillas = list(minado.extraer_plantillas([dato]))
        with TemporaryDirectory() as directorio:
            ruta = Path(directorio) / "minadas.jsonl"
            with patch.object(minado, "SALIDA", ruta):
                codigo = "def ajena(xs): return list(xs)"
                self.assertEqual(minado.candidatas("otra.py", "ajena", codigo), [])
                ruta.write_text("".join(json.dumps(p.registro(1)) + "\n" for p in plantillas), encoding="utf-8")
                (etiqueta, candidata), = minado.candidatas("otra.py", "ajena", codigo)
                self.assertTrue(etiqueta.startswith("minado:"))
                self.assertEqual(candidata, "def ajena(xs):\n    return tuple(xs)")
                self.assertEqual(minado.candidatas("cpython/Lib/ejemplo.py", "vieja", dato["lento"]), [])
                self.assertEqual(minado.candidatas("gimnasio_real/ejercicios.py", "vieja_cpy_abc",
                                                  "def vieja_cpy_abc(xs): return list(xs)"), [])



def test_cuenta_copias_defensivas_de_un_nombre():
    from entrenamiento import minar_mecanismos as MM
    assert MM._copias("def f(x):\n    x = list(x)\n    return sorted(x)") == 2
    assert MM._copias("def f(x):\n    x = x\n    return x") == 0
