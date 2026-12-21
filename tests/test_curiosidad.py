

def test_bateria_da_codigo_python_a_parametros_que_son_codigo(tmp_path):
    import ast as _ast
    from mundo_mental.curiosidad import Curiosidad
    oraculo = ("def constantes(fuente: str, nombre: str) -> str:\n"
               "    arbol = __import__('ast').parse(fuente)\n    return nombre\n")
    bat = Curiosidad(tmp_path).generar_bateria_adversaria("constantes", [], 200, oraculo)
    validos = 0
    for caso in bat:
        try:
            arbol = _ast.parse(caso.entrada[0])
        except (SyntaxError, TypeError, ValueError):
            continue
        defs = {n.name for n in _ast.walk(arbol) if isinstance(n, (_ast.FunctionDef, _ast.AsyncFunctionDef))}
        validos += bool(defs) and caso.entrada[1].rsplit(".", 1)[-1] in defs
    assert validos >= 30
