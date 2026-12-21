"""Cirujano determinista: reglas AST que reescriben patrones lentos sin llamar al modelo (y siguen siendo equivalentes)."""
import random
import unittest

from mundo_mental.reglas import candidatos

random.seed(7)
LISTAS = [[random.choice([0, 1, 2, -1, "", "a", "b"]) for _ in range(random.randint(0, 12))] for _ in range(300)]
TEXTOS = ["".join(random.choice("ab ,Aé") for _ in range(random.randint(0, 14))) for _ in range(300)]


def comprobar(test, codigo, regla_esperada, entradas):
    ns = {}
    exec(codigo, ns)
    original = ns[next(k for k in ns if not k.startswith("__"))]
    cands = dict(candidatos(codigo))
    test.assertIn(regla_esperada, cands, list(cands))
    for nombre, nuevo in cands.items():
        if nombre.startswith(("aprendida_", "general_")):
            continue  # las reglas que escribió el sistema (aprendidas y generales) no prometen exactitud: las juzga el evaluador
        ns2 = {}
        exec(nuevo, ns2)
        f = ns2[original.__name__]
        for args in entradas:
            test.assertEqual(f(*[list(a) if isinstance(a, list) else a for a in args]), original(*args), (nombre, args))


class TestReglas(unittest.TestCase):
    def test_set_espejo(self):
        codigo = ("def f(xs: list) -> list:\n    out = []\n    for x in xs:\n        if x not in out:\n"
                  "            out.append(x)\n    return out\n")
        comprobar(self, codigo, "set_espejo", [(x,) for x in LISTAS])

    def test_append_e_indice_negativo(self):
        codigo = ("def f(xs: list) -> list:\n    r = []\n    for x in xs:\n        if len(r) == 0 or r[len(r) - 1] != x:\n"
                  "            r = r + [x]\n    return r\n")
        comprobar(self, codigo, "append_en_vez_de_mas+indice_negativo", [(x,) for x in LISTAS])

    def test_texto_en_lista_al_final_y_al_principio(self):
        comprobar(self, "def f(t: str) -> str:\n    r = ''\n    for c in t:\n        r += c.upper()\n    return r\n",
                  "texto_en_lista", [(t,) for t in TEXTOS])
        comprobar(self, "def f(t: str) -> str:\n    r = ''\n    for c in t:\n        r = c + r\n    return r\n",
                  "texto_en_lista", [(t,) for t in TEXTOS])

    def test_texto_que_se_lee_dentro_del_bucle_no_se_toca(self):
        codigo = "def f(xs: list) -> str:\n    t = ''\n    for x in xs:\n        if t:\n            t += ','\n        t += x\n    return t\n"
        self.assertNotIn("texto_en_lista", dict(candidatos(codigo)))

    def test_counter_para_count(self):
        codigo = ("def f(xs: list) -> dict:\n    r = {}\n    for x in xs:\n        if x not in r:\n"
                  "            r[x] = xs.count(x)\n    return r\n")
        comprobar(self, codigo, "counter_para_count", [(x,) for x in LISTAS])

    def test_bandera_de_busqueda(self):
        codigo = ("def f(a: list, b: list) -> list:\n    r = []\n    for x in a:\n        hay = False\n"
                  "        for y in b:\n            if x == y:\n                hay = True\n        if not hay:\n"
                  "            r.append(x)\n    return r\n")
        comprobar(self, codigo, "bandera_de_busqueda", [(x, y) for x, y in zip(LISTAS, reversed(LISTAS))])

    def test_conteo_interior(self):
        codigo = ("def f(xs: list):\n    mejor, n = None, 0\n    for x in xs:\n        c = 0\n        for y in xs:\n"
                  "            if y == x:\n                c += 1\n        if c > n:\n            mejor, n = x, c\n"
                  "    return mejor\n")
        comprobar(self, codigo, "conteo_interior", [(x,) for x in LISTAS])

    def test_respaldo_ante_elementos_que_no_caben_en_un_set(self):
        codigo = ("def f(xs: list) -> list:\n    out = []\n    for x in xs:\n        if x not in out:\n"
                  "            out.append(x)\n    return out\n")
        ns = {}
        exec(dict(candidatos(codigo))["set_espejo+respaldo"], ns)
        self.assertEqual(ns["f"]([[1], [1], [2]]), [[1], [2]])  # listas dentro: el set falla, responde el original

    def test_pertenencia_invariante(self):
        comprobar(self, "def f(nums: list) -> int:\n    k = 0\n    while k in nums:\n        k += 1\n    return k\n",
                  "pertenencia_invariante", [(list(range(n % 9)) + x,) for n, x in enumerate(LISTAS)])
        comprobar(self, "def f(a: list, b: list) -> list:\n    return [y for y in a if y not in b]\n",
                  "pertenencia_invariante", list(zip(LISTAS, LISTAS[1:])))
        codigo = "def f(a: list, b: list) -> list:\n    return [y for y in a if y in b]\n"
        ns = {}
        exec(dict(candidatos(codigo))["pertenencia_invariante+respaldo"], ns)
        self.assertEqual(ns["f"]([[1], [2]], [[2]]), [[2]])  # listas dentro: responde el original

    def test_pertenencia_sobre_texto_o_coleccion_que_cambia_no_se_toca(self):
        # En un str, `in` busca subcadenas; y si la lista crece dentro del bucle, un set calculado antes no vale.
        self.assertNotIn("pertenencia_invariante", dict(candidatos(
            "def f(t: str, c: list) -> int:\n    return sum(1 for x in c if x in t)\n")))
        self.assertNotIn("pertenencia_invariante", dict(candidatos(
            "def f(a: list, b: list) -> list:\n    for y in a:\n        if y not in b:\n            b.append(y)\n"
            "    return b\n")))

    def test_quitar_todas(self):
        for metodo in ("remove(x)", "pop(c.index(x))"):
            codigo = f"def f(xs: list, x) -> list:\n    c = list(xs)\n    while x in c:\n        c.{metodo}\n    return c\n"
            comprobar(self, codigo, "quitar_todas", [(xs, random.choice([0, 1, "a", 5])) for xs in LISTAS])
        nan = float("nan")
        ns = {}
        exec(dict(candidatos("def f(xs: list, x) -> list:\n    c = list(xs)\n    while x in c:\n        c.remove(x)\n"
                             "    return c\n"))["quitar_todas"], ns)
        self.assertEqual(ns["f"]([nan, 1, nan], nan), [1])  # misma identidad: `in` y `remove` la encuentran

    def test_ultimo_que_cumple(self):
        codigo = ("def f(lista: list, x) -> int:\n    e = -1\n    for i in range(len(lista)):\n"
                  "        if lista[i] == x:\n            e = i\n    return e\n")
        comprobar(self, codigo, "ultimo_que_cumple", [(xs, random.choice([0, 1, "a", 5])) for xs in LISTAS])
        # Si el cuerpo acumula (lee v) o llama a algo, no es «quedarse con el último»: no se toca.
        self.assertNotIn("ultimo_que_cumple", dict(candidatos(
            "def f(l: list) -> int:\n    s = 0\n    for i in range(len(l)):\n        if l[i]:\n            s = s + i\n"
            "    return s\n")))
        self.assertNotIn("ultimo_que_cumple", dict(candidatos(
            "def f(l: list) -> int:\n    s = 0\n    for i in range(len(l)):\n        if g(l[i]):\n            s = i\n"
            "    return s\n")))

    def test_calculo_invariante(self):
        codigo = ("def f(nums: list) -> int:\n    total = 0\n    for x in nums:\n        if x == max(nums):\n"
                  "            total += 1\n    return total\n")
        comprobar(self, codigo, "calculo_invariante", [(x,) for x in LISTAS if all(isinstance(v, int) for v in x)])
        # Perezoso: con la lista vacía el bucle no corre y max([]) no se llama (no lanza, como el original).
        ns = {}
        exec(dict(candidatos(codigo))["calculo_invariante"], ns)
        self.assertEqual(ns["f"]([]), 0)
        # Lo que depende de la variable del bucle o de algo que cambia, no se toca.
        self.assertNotIn("calculo_invariante", dict(candidatos(
            "def f(nums: list) -> list:\n    r = []\n    for x in nums:\n        r.append(max(r + [x]))\n    return r\n")))
        self.assertNotIn("calculo_invariante", dict(candidatos(
            "def f(nums: list) -> int:\n    t = 0\n    for x in nums:\n        t += len(nums)\n        nums.append(1)\n"
            "        break\n    return t\n")))

    def test_calculo_invariante_con_counter_con_alias_y_metodos_de_texto(self):
        codigo = ("def f(lista: list) -> list:\n    from collections import Counter as _C\n    r = []\n"
                  "    for x in lista:\n        r.append(_C(lista)[x])\n    return r\n")
        comprobar(self, codigo, "calculo_invariante", [(x,) for x in LISTAS])
        texto = ("def f(texto: str) -> int:\n    n = 0\n    for c in texto:\n        n += texto.lower().count(c)\n"
                 "    return n\n")
        comprobar(self, texto, "calculo_invariante", [(t,) for t in TEXTOS])
        # Con argumentos (`strip("x")`) o sobre algo que cambia, no.
        self.assertNotIn("calculo_invariante", dict(candidatos(
            "def f(t: str) -> int:\n    n = 0\n    for c in t:\n        n += t.strip(c).count(c)\n    return n\n")))

    def test_prefijo_corriente(self):
        acumulados = ("def f(lista):\n    r = []\n    for i in range(len(lista)):\n        total = 0\n"
                      "        for j in range(i + 1):\n            total += lista[j]\n        r.append(total)\n    return r\n")
        enteras = [(x,) for x in LISTAS if all(isinstance(v, int) for v in x)]
        comprobar(self, acumulados, "prefijo_corriente", enteras)
        maximos = ("def f(nums):\n    r = []\n    for i in range(len(nums)):\n        r.append(max(nums[: i + 1]))\n"
                   "    return r\n")
        comprobar(self, maximos, "prefijo_corriente", enteras + [(["b", "a", "c"],)])
        # Con un `continue` antes, no todas las vueltas pasan por el acumulador: no se toca.
        self.assertNotIn("prefijo_corriente", dict(candidatos(
            "def f(nums):\n    r = []\n    for i in range(len(nums)):\n        if nums[i] < 0:\n            continue\n"
            "        r.append(min(nums[:i + 1]))\n    return r\n")))
        # sum() de flotantes compensa el redondeo (3.12+): una suma corriente no sería idéntica.
        self.assertNotIn("prefijo_corriente", dict(candidatos(
            "def f(nums):\n    r = []\n    for i in range(len(nums)):\n        r.append(sum(nums[:i + 1]))\n    return r\n")))

    def test_nada_que_hacer_o_codigo_invalido(self):
        self.assertEqual(candidatos("def f(xs):\n    return sorted(xs)\n"), [])
        self.assertEqual(candidatos("def f(:"), [])


if __name__ == "__main__":
    unittest.main()


def test_rebanadas_a_indices():
    import ast as _ast
    import random as _random
    from mundo_mental.reglas import rebanadas_a_indices
    casos = {
        "pico": "def pico(nums):\n    for i in range(len(nums)):\n        izq = nums[:i]\n        der = nums[i + 1:]\n"
                "        a = len(izq) == 0 or izq[len(izq) - 1] < nums[i]\n        b = not der or der[0] < nums[i]\n"
                "        if a and b:\n            return i\n    return -1\n",
        "h": "def h(xs):\n    t = 0\n    for i in range(len(xs)):\n        d = xs[i + 1:]\n        t += len(d) * xs[i]\n"
             "        if len(d) > 1:\n            t -= d[1] - d[-2]\n    return t\n",
    }
    for nombre, fuente in casos.items():
        arbol = _ast.parse(fuente)
        assert rebanadas_a_indices(arbol.body[0]), nombre
        nuevo = _ast.unparse(arbol)
        assert "[:i]" not in nuevo and "[i + 1:]" not in nuevo
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(nuevo, g2)
        rng = _random.Random(3)
        for _ in range(2000):
            xs = [rng.randint(-3, 3) for _ in range(rng.randint(0, 7))]
            assert g1[nombre](xs) == g2[nombre](xs), (nombre, xs)
    # La copia se necesita si se itera o se usa después del bucle: no se toca.
    for fuente in ("def f(xs):\n    for i in range(len(xs)):\n        a = xs[:i]\n        print(sum(a))\n",
                   "def f(xs):\n    a = []\n    for i in range(len(xs)):\n        a = xs[:i]\n    return len(a)\n"):
        assert not rebanadas_a_indices(_ast.parse(fuente).body[0])


def test_normalizar_formas_humanas_es_equivalente_y_destraba_conteo():
    import ast as _ast
    import random as _random
    from mundo_mental.reglas import candidatos, normalizar
    fuente = ("def f(lista: list[int]) -> int:\n    vistos = []\n    for i in range(len(lista)):\n"
              "        if lista[i] not in vistos:\n            vistos.append(lista[i])\n    mejor = 0\n"
              "    for v in vistos:\n        n = 0\n        for i in range(len(lista)):\n"
              "            if lista[i] == v:\n                n = n + 1\n        if n > mejor:\n            mejor = n\n"
              "    return mejor\n")
    arbol = _ast.parse(fuente)
    assert normalizar(arbol.body[0])
    nuevo = _ast.unparse(arbol)
    assert "range(len(lista))" not in nuevo and "n += 1" in nuevo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(nuevo, g2)
    rng = _random.Random(5)
    for _ in range(1000):
        xs = [rng.randint(-3, 3) for _ in range(rng.randint(0, 9))]
        assert g1["f"](xs) == g2["f"](xs)
    assert "conteo_interior" in candidatos(fuente)[0][0]
    # i se lee fuera del bucle, o la lista se modifica dentro: no se toca.
    for f in ("def f(xs: list):\n    for i in range(len(xs)):\n        print(xs[i])\n    return i\n",
              "def f(xs: list):\n    for i in range(len(xs)):\n        xs.append(xs[i])\n",
              "def f(d: dict):\n    for i in range(len(d)):\n        print(d[i])\n"):
        a = _ast.parse(f)
        normalizar(a.body[0])
        assert "range(len(" in _ast.unparse(a), f


def test_burbuja_a_sort():
    import ast as _ast
    import random as _random
    from mundo_mental.reglas import burbuja_a_sort
    casos = {
        "a": ("def a(lista):\n    c = list(lista)\n    n = len(c)\n    for i in range(n):\n"
              "        for j in range(n - 1 - i):\n            if c[j] > c[j + 1]:\n"
              "                c[j], c[j + 1] = c[j + 1], c[j]\n    return c\n", "c.sort()"),
        "b": ("def b(p):\n    o = list(p)\n    cambiado = True\n    while cambiado:\n        cambiado = False\n"
              "        for j in range(len(o) - 1):\n            if len(o[j]) < len(o[j + 1]):\n"
              "                t = o[j]\n                o[j] = o[j + 1]\n                o[j + 1] = t\n"
              "                cambiado = True\n    return o\n", "reverse=True"),
    }
    rng = _random.Random(7)
    for nombre, (fuente, esperado) in casos.items():
        arbol = _ast.parse(fuente)
        assert burbuja_a_sort(arbol.body[0]), nombre
        nuevo = _ast.unparse(arbol)
        assert esperado in nuevo
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(nuevo, g2)
        for _ in range(1000):
            xs = ["x" * rng.randint(0, 3) + rng.choice("ab") for _ in range(rng.randint(0, 8))] if nombre == "b" \
                else [rng.randint(-5, 5) for _ in range(rng.randint(0, 8))]
            assert g1[nombre](xs) == g2[nombre](xs)
    # Una pasada sola no ordena del todo: no se toca.
    una = ("def f(c):\n    for j in range(len(c) - 1):\n        if c[j] > c[j + 1]:\n"
           "            c[j], c[j + 1] = c[j + 1], c[j]\n    return c\n")
    assert not burbuja_a_sort(_ast.parse(una).body[0])


def test_separar_a_mano_y_conteo_a_count_encadenadas():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(texto: str, palabra: str) -> int:\n    palabras = []\n    actual = ''\n"
              "    for i in range(len(texto)):\n        if texto[i].isspace():\n            if actual != '':\n"
              "                palabras.append(actual)\n                actual = ''\n        else:\n"
              "            actual = actual + texto[i]\n    if actual != '':\n        palabras.append(actual)\n"
              "    total = 0\n    for j in range(len(palabras)):\n        if palabras[j] == palabra:\n"
              "            total = total + 1\n    return total\n")
    nombre, codigo = candidatos(fuente)[0]
    assert nombre == "separar_a_mano+conteo_a_count"
    assert "texto.split()" in codigo and "palabras.count(palabra)" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(11)
    for _ in range(2000):
        t = "".join(rng.choice("ab \t\n\u3000x") for _ in range(rng.randint(0, 12)))
        p = rng.choice(["a", "ab", "x", ""])
        assert g1["f"](t, p) == g2["f"](t, p)
    # En una cadena `count` contaría subcadenas: ninguna regla escrita a mano lo aplica (las que escribió el sistema
    # pueden proponerlo; las juzga el evaluador).
    cadena = ("def g(t: str, x: str) -> int:\n    n = 0\n    for c in t:\n        if c == x:\n"
              "            n += 1\n    return n\n")
    assert not any("count" in c for n, c in candidatos(cadena) if "aprendida_" not in n and "general_" not in n)


def test_suma_de_prefijo_en_bucle_y_largo_a_mano():
    import random as _random
    from mundo_mental.reglas import candidatos
    casos = {
        "p": ("def p(v: list[float]) -> list:\n    r = []\n    for i in range(len(v)):\n        s = 0\n"
              "        for j in range(i):\n            s += v[j]\n        r.append(s)\n    return r\n",
              "suma_de_prefijo_en_bucle"),
        "q": ("def q(ps: list[str], t: int) -> str:\n    for i in range(len(ps)):\n        n = 0\n"
              "        for c in ps[i]:\n            n = n + 1\n        if n == t:\n            return ps[i]\n"
              "    return ''\n", "largo_a_mano"),
    }
    rng = _random.Random(13)
    for nombre, (fuente, regla) in casos.items():
        n, codigo = candidatos(fuente)[0]
        assert regla in n, (nombre, n)
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for _ in range(1500):
            if nombre == "p":
                a = ([rng.choice([0.1, 0.2, 1e16, -1e16, 3]) for _ in range(rng.randint(0, 7))],)
            else:
                a = (["x" * rng.randint(0, 3) for _ in range(rng.randint(0, 6))], rng.randint(0, 3))
            assert g1[nombre](*a) == g2[nombre](*a)
    # Con `continue` antes, o dentro de un `if`, el acumulado se pone al día con lo saltado: sigue siendo exacto.
    salta = ("def f(v: list) -> list:\n    r = []\n    for i in range(len(v)):\n        if v[i] < 0:\n"
             "            continue\n        if i % 2:\n            s = 0\n            for j in range(i + 1):\n"
             "                s += v[j]\n            r.append(s)\n    return r\n")
    codigo = dict(candidatos(salta))["suma_de_prefijo_en_bucle"]
    g1, g2 = {}, {}
    exec(salta, g1)
    exec(codigo, g2)
    for _ in range(1500):
        v = [rng.choice([0.1, 0.2, 1e16, -1e16, 3, -1]) for _ in range(rng.randint(0, 8))]
        assert g1["f"](v) == g2["f"](v)
    # Con un inicio que puede ser negativo, range(i) estaría vacío: no se toca.
    negativo = salta.replace("range(len(v))", "range(-2, len(v))")
    assert "suma_de_prefijo_en_bucle" not in dict(candidatos(negativo))


def test_ordenacion_por_intercambio_a_sort():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def t(v: list[int], k: int) -> list[int]:\n    c = list(v)\n    for i in range(len(c)):\n"
              "        for j in range(i + 1, len(c)):\n            if c[j] > c[i]:\n"
              "                c[i], c[j] = (c[j], c[i])\n    return c[:k]\n")
    n, codigo = next((n, x) for n, x in candidatos(fuente) if "burbuja_a_sort" in n)
    assert "c.sort(reverse=True)" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(17)
    for _ in range(1500):
        a = ([rng.randint(-4, 4) for _ in range(rng.randint(0, 8))], rng.randint(0, 5))
        assert g1["t"](*a) == g2["t"](*a)


def test_unicos_de_texto():
    from mundo_mental.reglas import candidatos
    fuente = ("def q(texto: str) -> str:\n    r = ''\n    for i in range(len(texto)):\n"
              "        if texto[i] not in r:\n            r = r + texto[i]\n    return r\n")
    n, codigo = candidatos(fuente)[0]
    assert "dict.fromkeys(texto)" in codigo
    g = {}
    exec(codigo, g)
    assert g["q"]("abracadabra é") == "abrcd é"
    # Sin anotación str (podría ser una lista de palabras): no se toca.
    assert not any("fromkeys" in c for n, c in candidatos(fuente.replace("texto: str", "texto"))
                   if "aprendida_" not in n and "general_" not in n)  # las del sistema las juzga el evaluador


def test_busqueda_lineal_y_conteo_con_count_en_dict():
    from mundo_mental.reglas import candidatos
    a = ("def s(a: str, b: str) -> bool:\n    resto = b\n    for c in a:\n        pos = -1\n"
         "        for k in range(len(resto)):\n            if resto[k] == c:\n                pos = k\n"
         "                break\n        if pos == -1:\n            return False\n        resto = resto[pos + 1:]\n"
         "    return True\n")
    n, codigo = candidatos(a)[0]
    assert "busqueda_lineal" in n and "resto.index(c) if c in resto else -1" in codigo
    b = ("def f(lista):\n    r = {}\n    for x in lista:\n        if x not in r:\n"
         "            r[x] = lista.count(x)\n    return r\n")
    n, codigo = candidatos(b)[0]
    g = {}
    exec(codigo, g)
    assert "conteo_con_count_en_dict" in n and list(g["f"]([3, 1, 3, 2, 1, 3]).items()) == [(3, 3), (1, 2), (2, 1)]


def test_extremo_de_prefijo_en_bucle():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def u(vals: list[int]) -> list:\n    r = []\n    mx = -100\n    for i in range(len(vals)):\n"
              "        if vals[i] % 3 == 0:\n            continue\n        for j in range(i + 1):\n"
              "            if vals[j] > mx:\n                mx = vals[j]\n        r.append(mx)\n    return r\n")
    n, codigo = candidatos(fuente)[0]
    assert "extremo_de_prefijo_en_bucle" in n and "range(_hasta_mx, i + 1)" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(19)
    for _ in range(2000):
        xs = [rng.randint(-5, 5) for _ in range(rng.randint(0, 9))]
        assert g1["u"](xs) == g2["u"](xs)
    # Con <= no (un igual de otro tipo cambiaría el resultado).
    assert not any("extremo" in n for n, _ in candidatos(fuente.replace("vals[j] > mx", "vals[j] >= mx")))


def test_pares_con_diccionario():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuentes = {
        "a": ("def a(lista: list[int]) -> int:\n    total = 0\n    for i in range(len(lista)):\n"
              "        for j in range(len(lista)):\n            if i < j and lista[i] + lista[j] == 0:\n"
              "                total += 1\n    return total\n"),
        "d": ("def d(lista: list[int]) -> bool:\n    for i in range(len(lista)):\n        for j in range(len(lista)):\n"
              "            if i != j and lista[i] == lista[j]:\n                return True\n    return False\n"),
        "e": ("def e(lista: list[str]) -> int:\n    t = 0\n    n = len(lista)\n    for i in range(n):\n"
              "        for j in range(n):\n            if i != j and lista[i] == lista[j]:\n                t += 1\n"
              "    return t\n"),
    }
    rng = _random.Random(3)
    for f, fuente in fuentes.items():
        codigo = dict(candidatos(fuente))["pares_con_diccionario"]
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for _ in range(1500):
            xs = [rng.randint(-3, 3) for _ in range(rng.randint(0, 8))]
            if f == "e":
                xs = [str(x) for x in xs]
            assert g1[f](xs) == g2[f](xs)
    # Con floats no (nan y la suma inexacta).
    flotante = fuentes["a"].replace("list[int]", "list[float]")
    assert "pares_con_diccionario" not in dict(candidatos(flotante))


def test_kadane():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(nums: list[int]) -> float:\n    mejor = 0.0\n    n = len(nums)\n    for i in range(n):\n"
              "        suma = 0\n        for j in range(i, n):\n            suma += nums[j]\n"
              "            mejor = max(suma, mejor)\n    return mejor\n")
    codigo = dict(candidatos(fuente))["kadane"]
    assert "for j" not in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(8)
    for _ in range(3000):
        xs = [rng.randint(-6, 6) for _ in range(rng.randint(0, 9))]
        assert g1["f"](xs) == g2["f"](xs) and type(g1["f"](xs)) is type(g2["f"](xs))
    assert "kadane" not in dict(candidatos(fuente.replace("list[int]", "list[float]")))


def test_rebanadas_de_prefijo_se_normalizan():
    import ast as _ast
    from mundo_mental.reglas import normalizar
    fuente = ("def f(nums: list[int]) -> list[int]:\n    r = []\n    for i in range(len(nums)):\n        s = 0\n"
              "        for j in range(len(nums[:i + 1])):\n            s += nums[:i + 1][j]\n        r.append(s)\n"
              "    return r\n")
    fn = _ast.parse(fuente).body[0]
    assert normalizar(fn)
    texto = _ast.unparse(fn)
    assert "for j in range(i + 1)" in texto and "nums[j]" in texto and "nums[:" not in texto
    # Si la lista cambia dentro del bucle interior, no.
    cambia = fuente.replace("            s += nums[:i + 1][j]\n", "            s += nums[:i + 1][j]\n            nums.pop()\n")
    fn = _ast.parse(cambia).body[0]
    normalizar(fn)
    assert "nums[:i + 1][j]" in _ast.unparse(fn)


def test_tramo_con_suma_y_pertenencia_en_prefijo():
    import random as _random
    from mundo_mental.reglas import candidatos
    casos = {
        "b": ("def b(nums: list[int]) -> bool:\n    for i in range(len(nums)):\n"
              "        for j in range(i, len(nums)):\n            if sum(nums[i:j + 1]) == 0:\n"
              "                return True\n    return False\n", "tramo_con_suma"),
        "c": ("def c(nums: list[int]) -> int:\n    t = 0\n    for i in range(len(nums)):\n        s = 0\n"
              "        for j in range(i, len(nums)):\n            s = s + nums[j]\n            if 3 == s:\n"
              "                t += 1\n    return t\n", "tramo_con_suma"),
        "d": ("def d(xs: list[int]) -> list:\n    r = []\n    for i in range(len(xs)):\n        if xs[i] < 0:\n"
              "            continue\n        if xs[i] not in xs[:i]:\n            r.append(xs[i])\n    return r\n",
              "pertenencia_en_prefijo"),
    }
    rng = _random.Random(21)
    for f, (fuente, regla) in casos.items():
        codigo = dict(candidatos(fuente))[regla]
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for _ in range(2000):
            xs = [rng.randint(-4, 4) for _ in range(rng.randint(0, 9))]
            assert g1[f](xs) == g2[f](xs), (f, xs)
    flotante = casos["d"][0].replace("list[int]", "list[float]")
    assert "pertenencia_en_prefijo" not in dict(candidatos(flotante))


def test_bucle_a_comprension():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(xs: list[int]) -> list[int]:\n    r = []\n    for x in xs:\n        if x % 2:\n"
              "            r.append(x * x)\n    return r\n")
    codigo = dict(candidatos(fuente))["bucle_a_comprension"]
    assert "r = [x * x for x in xs if x % 2]" in codigo
    rango = "def g(n: int) -> list:\n    r = []\n    for i in range(n):\n        r.append(i)\n    return r\n"
    assert "r = list(range(n))" in dict(candidatos(rango))["bucle_a_comprension"]
    # Si x se usa después del bucle, o hay try, no.
    despues = rango.replace("    return r\n", "    return r, i\n")
    assert "bucle_a_comprension" not in dict(candidatos(despues))
    con_try = ("def h(n: int) -> list:\n    r = []\n    try:\n        for i in range(n):\n            r.append(i)\n"
               "    except ValueError:\n        pass\n    return r\n")
    assert "bucle_a_comprension" not in dict(candidatos(con_try))


def test_inversiones():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    \"\"\"Doc.\"\"\"\n    total = 0\n    n = len(v)\n    for i in range(n):\n"
              "        for j in range(i + 1, n):\n            if v[j] > v[i]:\n                total += 1\n"
              "    return total\n")
    codigo = dict(candidatos(fuente))["inversiones"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    assert g2["f"].__doc__ == "Doc."
    rng = _random.Random(4)
    for _ in range(2000):
        xs = [rng.randint(-5, 5) for _ in range(rng.randint(0, 12))]
        assert g1["f"](xs) == g2["f"](xs)


def test_reglas_del_codigo_real_de_diciembre():
    import random as _random
    from mundo_mental.reglas import candidatos
    casos = {
        "e": ("def e(nums: list[int]) -> int:\n    for i in range(len(nums)):\n"
              "        if sum(nums[:i]) == sum(nums[i + 1:]):\n            return i\n    return -1\n",
              "suma_de_rebanadas", lambda r: [r.randint(-4, 4) for _ in range(r.randint(0, 9))]),
        "u": ("def u(texto: str) -> int:\n    for i in range(len(texto)):\n        veces = 0\n        for c in texto:\n"
              "            if c == texto[i]:\n                veces += 1\n        if veces == 1:\n            return i\n"
              "    return -1\n", "conteo_a_count", lambda r: "".join(r.choice("abc") for _ in range(r.randint(0, 8)))),
        "v": ("def v(t: str) -> str:\n    r = ''\n    for c in t:\n        r = c + r\n    return r\n",
              "invertir_a_mano", lambda r: "".join(r.choice("ab c") for _ in range(r.randint(0, 8)))),
    }
    rng = _random.Random(6)
    for f, (fuente, regla, generar) in casos.items():
        codigo = dict(candidatos(fuente))[regla]
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for _ in range(1500):
            x = generar(rng)
            assert g1[f](x) == g2[f](x), (f, x)
    # Con una cadena y algo que puede tener varios caracteres, count contaría subcadenas: no.
    varios = casos["u"][0].replace("c == texto[i]", "c == texto[i:i + 2]")
    assert "conteo_a_count" not in dict(candidatos(varios))


def test_counter_para_count_con_textos_solo_si_se_cuenta_un_caracter():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(a: str, b: str) -> bool:\n    for c in a:\n        if a.count(c) != b.count(c):\n"
              "            return False\n    return True\n")
    codigo = dict(candidatos(fuente))["counter_para_count"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for x, y in (("aab", "aba"), ("ab", "abb"), ("", "x"), ("abc", "cba")):
        assert g1["f"](x, y) == g2["f"](x, y)
    subcadena = "def g(t: str, s: str) -> int:\n    r = 0\n    for i in range(3):\n        r += t.count(s)\n    return r\n"
    assert "counter_para_count" not in dict(candidatos(subcadena))
    otra = fuente.replace("    return True\n", "    for c in [b]:\n        pass\n    return True\n")
    assert "counter_para_count" not in dict(candidatos(otra))


def test_unicos_con_fromkeys():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(xs):\n    r = []\n    for x in xs:\n        if x not in r:\n            r.append(x)\n"
              "    return r\n")
    candidatas = dict(candidatos(fuente))
    assert "list(dict.fromkeys(xs))" in candidatas["unicos_con_fromkeys"]
    g1, g2, g3 = {}, {}, {}
    exec(fuente, g1)
    exec(candidatas["unicos_con_fromkeys"], g2)
    exec(candidatas["unicos_con_fromkeys+respaldo"], g3)
    nan = float("nan")
    rng = _random.Random(2)
    for _ in range(2000):
        xs = [rng.choice([1, 1.0, True, 0, False, "a", nan, (1,), 2.5]) for _ in range(rng.randint(0, 9))]
        assert repr(g1["f"](xs)) == repr(g2["f"](xs))
    assert g3["f"]([[1], [1], [2]]) == [[1], [2]]  # no hashables: el respaldo


def test_counter_para_count_no_precalcula_una_lista_que_cambia_en_cada_vuelta():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(palabras: list[str]) -> dict:\n    r = {}\n    for p in palabras:\n"
              "        letras = [c for c in p if c.isalpha()]\n        n = 0\n        for c in letras:\n"
              "            if letras.count(c) > 1:\n                n += 1\n        r[p] = n\n    return r\n")
    for nombre, codigo in candidatos(fuente):
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for xs in (["aab", "xyz", "a1a"], [], ["zz", "zz"]):
            assert g1["f"](xs) == g2["f"](xs), nombre


def test_racha_desde_cada_inicio():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(xs: list[str]) -> list:\n    r = []\n    for i in range(len(xs)):\n        c = 0\n"
              "        for j in range(i, len(xs)):\n            if xs[i] == xs[j]:\n                c += 1\n"
              "            else:\n                break\n        r.append(c)\n    return r\n")
    codigo = dict(candidatos(fuente))["racha_desde_cada_inicio"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(12)
    for _ in range(2000):
        xs = [rng.choice("ab") for _ in range(rng.randint(0, 10))]
        assert g1["f"](xs) == g2["f"](xs)
    assert "racha_desde_cada_inicio" not in dict(candidatos(fuente.replace("list[str]", "list[float]")))


def test_normalizar_recorrido_al_reves_con_indices():
    import ast as _ast
    from mundo_mental.reglas import normalizar
    fuente = ("def u(vals: list[int], d: int) -> int:\n    for i in range(len(vals) - 1, -1, -1):\n"
              "        if vals[i] % 10 == d:\n            return vals[i]\n    return -1\n")
    fn = _ast.parse(fuente).body[0]
    assert normalizar(fn)
    nuevo = _ast.unparse(fn)
    assert "reversed(vals)" in nuevo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(nuevo, g2)
    for xs, d in (([], 1), ([11, 21, 3], 1), ([5, 15], 5), ([2], 9)):
        assert g1["u"](xs, d) == g2["u"](xs, d)
    # Si i se usa para otra cosa que L[i], no.
    otra = fuente.replace("return vals[i]", "return i")
    fn = _ast.parse(otra).body[0]
    normalizar(fn)
    assert "reversed" not in _ast.unparse(fn)


def test_comprension_y_fromkeys_con_asignacion_anotada():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(xs: list[str]) -> list[str]:\n    copia: list[str] = []\n    for i in range(len(xs)):\n"
              "        copia.append(xs[i])\n    return copia\n")
    assert "copia: list[str] = list(xs)" in dict(candidatos(fuente))["bucle_a_comprension"]
    unicos = ("def g(xs: list[str]) -> list[str]:\n    r: list[str] = []\n    for x in xs:\n        if x not in r:\n"
              "            r.append(x)\n    return r\n")
    assert "r: list[str] = list(dict.fromkeys(xs))" in dict(candidatos(unicos))["unicos_con_fromkeys"]


def test_normalizar_range_desde_cero():
    import ast as _ast
    from mundo_mental.reglas import normalizar
    fn = _ast.parse("def f(n: int) -> list:\n    return [i for i in range(0, n)] + list(range(0, n, 2))\n").body[0]
    assert normalizar(fn)
    texto = _ast.unparse(fn)
    assert "range(n)" in texto and "range(0, n, 2)" in texto


def test_seleccion_a_sort_y_fromkeys_con_expresion():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def u(a: list[int], b: list[int]) -> list[int]:\n    todos = []\n    for x in a + b:\n"
              "        if x not in todos:\n            todos.append(x)\n    for i in range(len(todos)):\n"
              "        menor = i\n        for j in range(i + 1, len(todos)):\n            if todos[menor] > todos[j]:\n"
              "                menor = j\n        todos[i], todos[menor] = todos[menor], todos[i]\n    return todos\n")
    n, codigo = candidatos(fuente)[0]
    assert "seleccion_a_sort" in n and "unicos_con_fromkeys" in n and "todos.sort()" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(14)
    for _ in range(1500):
        a = [rng.randint(-5, 5) for _ in range(rng.randint(0, 7))]
        b = [rng.randint(-5, 5) for _ in range(rng.randint(0, 7))]
        assert g1["u"](a, b) == g2["u"](a, b)
    # Una comprensión posterior que reutiliza el nombre no impide la regla (tiene su propio ámbito).
    largos = ("def g(ps: list[str]) -> list:\n    r = []\n    for p in ps:\n        if len(p) not in r:\n"
              "            r.append(len(p))\n    return [r, [p for p in ps]]\n")
    assert "dict.fromkeys((len(p) for p in ps))" in dict(candidatos(largos))["unicos_con_fromkeys"]
    # Sin tipo de elementos conocido, la selección no se toca (no es estable).
    sin_tipo = fuente.replace("a: list[int], b: list[int]", "a: list, b: list")
    assert not any("seleccion_a_sort" in n for n, _ in candidatos(sin_tipo))


def test_largo_de_rango_y_suma_de_prefijo_con_expresion():
    from mundo_mental.reglas import candidatos
    largos = ("def f(ps: list[str]) -> int:\n    t = 0\n    for i in range(len(ps)):\n        n = 0\n"
              "        for j in range(len(ps[i])):\n            n = n + 1\n        t = t + n\n    return t\n")
    assert "len(" in dict(candidatos(largos))["largo_a_mano"]
    pasos = "def h(a: int, b: int) -> int:\n    n = 0\n    for _ in range(a, b, 2):\n        n += 1\n    return n\n"
    g1, g2 = {}, {}
    exec(pasos, g1)
    exec(dict(candidatos(pasos))["largo_a_mano"], g2)
    assert all(g1["h"](a, b) == g2["h"](a, b) for a in range(-4, 5) for b in range(-4, 5))
    ords = ("def p(s: str) -> list[int]:\n    r = []\n    for i in range(len(s)):\n        t = 0\n"
            "        for j in range(i + 1):\n            t += ord(s[j])\n        r.append(t)\n    return r\n")
    codigo = dict(candidatos(ords))["suma_de_prefijo_en_bucle"]
    g1, g2 = {}, {}
    exec(ords, g1)
    exec(codigo, g2)
    for s in ("", "a", "abz", "zzza"):
        assert g1["p"](s) == g2["p"](s)
    # Un factor que cambia en cada vuelta impide acumular.
    cambia = ("def g(v: list[int]) -> list:\n    r = []\n    k = 1\n    for i in range(len(v)):\n        s = 0\n"
              "        for j in range(i + 1):\n            s += v[j] * k\n        k += 1\n        r.append(s)\n    return r\n")
    assert "suma_de_prefijo_en_bucle" not in dict(candidatos(cambia))


def test_palindromo_a_mano():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(ps: list[str]) -> int:\n    t = 0\n    for p in ps:\n        ok = True\n"
              "        for i in range(len(p) // 2):\n            if p[i] != p[len(p) - 1 - i]:\n"
              "                ok = False\n                break\n        if ok:\n            t += 1\n    return t\n")
    codigo = dict(candidatos(fuente))["palindromo_a_mano"]
    assert "p == p[::-1]" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for ps in ([], [""], ["a", "ab", "aba", "abba", "abca"], ["zz", "xyz"]):
        assert g1["f"](ps) == g2["f"](ps)
    # Con una lista sin tipo conocido (podría tener nan o elementos raros) no se toca.
    assert "palindromo_a_mano" not in dict(candidatos(fuente.replace("ps: list[str]", "ps: list")))


def test_pliegue_de_prefijo():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    mejor = 0\n    for i in range(len(v)):\n        a = 0\n"
              "        for j in range(i):\n            if v[j] == 1:\n                a = a + 1\n            else:\n"
              "                a = 0\n        if v[i] == 1:\n            a = a + 1\n            if a > mejor:\n"
              "                mejor = a\n    return mejor\n")
    codigo = dict(candidatos(fuente))["pliegue_de_prefijo"]
    assert "_hasta_j" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(15)
    for _ in range(2000):
        v = [rng.randint(0, 1) for _ in range(rng.randint(0, 10))]
        assert g1["f"](v) == g2["f"](v)
    # Si el pliegue lee algo que cambia en el bucle exterior (aquí, `umbral`), no se puede llevar al día.
    cambia = fuente.replace("    mejor = 0\n", "    mejor = 0\n    umbral = 1\n").replace(
        "if v[j] == 1:", "if v[j] == umbral:").replace("    return mejor", "    return mejor").replace(
        "        if v[i] == 1:\n", "        umbral = v[i]\n        if v[i] == 1:\n")
    assert "pliegue_de_prefijo" not in dict(candidatos(cambia))
    # Si depende de i (compara con v[i]), tampoco.
    con_i = fuente.replace("if v[j] == 1:", "if v[j] == v[i]:")
    assert "pliegue_de_prefijo" not in dict(candidatos(con_i))


def test_racha_que_acaba_en_i():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> list:\n    r = []\n    for i in range(len(v)):\n        c = 0\n"
              "        for j in range(i):\n            if v[i] == v[j]:\n                c += 1\n            else:\n"
              "                c = 0\n        r.append(c)\n    return r\n")
    rng = _random.Random(16)
    for variante in (fuente, fuente.replace("range(i)", "range(i + 1)")):
        codigo = dict(candidatos(variante))["racha_que_acaba_en_i"]
        g1, g2 = {}, {}
        exec(variante, g1)
        exec(codigo, g2)
        for _ in range(1500):
            v = [rng.randint(0, 2) for _ in range(rng.randint(0, 10))]
            assert g1["f"](v) == g2["f"](v)
    # Con floats (nan no es igual a sí mismo) no se toca.
    assert "racha_que_acaba_en_i" not in dict(candidatos(fuente.replace("list[int]", "list[float]")))


def test_indices_a_elementos_con_indice_como_clave():
    import ast as _ast
    from mundo_mental.reglas import normalizar
    fuente = ("def f(ps: list[str]) -> dict:\n    r = {}\n    for i in range(len(ps)):\n        r[ps[i]] = 1\n"
              "    return r\n")
    fn = _ast.parse(fuente).body[0]
    normalizar(fn)
    assert "for _ps_i in ps" in _ast.unparse(fn)
    # Escribir en la propia lista sí lo impide.
    fn = _ast.parse(fuente.replace("r[ps[i]] = 1", "ps[i] = ps[i]")).body[0]
    normalizar(fn)
    assert "range(len(ps))" in _ast.unparse(fn)


def test_suma_a_mano_y_extremo_por_dominancia():
    from mundo_mental.reglas import candidatos
    suma = ("def s(v: list[int], k: int) -> list:\n    r = []\n    for i in range(len(v) - k + 1):\n        t = 0\n"
            "        for x in v[i:i + k]:\n            t += x\n        r.append(t)\n    return r\n")
    assert "t = sum(v[i:i + k])" in dict(candidatos(suma))["suma_a_mano"]
    # Floats no: sum() compensa el redondeo desde Python 3.12.
    assert "suma_a_mano" not in dict(candidatos(suma.replace("list[int]", "list[float]")))
    dom = ("def m(v: list[int]):\n    for x in v:\n        ok = True\n        for y in v:\n            if y > x:\n"
           "                ok = False\n        if ok:\n            return x\n    return None\n")
    codigo = dict(candidatos(dom))["extremo_por_dominancia"]
    g1, g2 = {}, {}
    exec(dom, g1)
    exec(codigo, g2)
    for v in ([], [3], [1, 3, 3, 2], [-1, -5]):
        assert g1["m"](v) == g2["m"](v)
    assert "min(v)" in dict(candidatos(dom.replace("y > x", "y < x")))["extremo_por_dominancia"]


def test_pliegue_con_inicio_variable_y_sin_sacar_len():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    m = 0\n    for i in range(len(v)):\n        for j in range(i, len(v)):\n"
              "            s = 0\n            for k in range(i, j + 1):\n                s = s + v[k]\n"
              "            if s > m:\n                m = s\n    return m\n")
    n, codigo = candidatos(fuente)[0]
    assert n == "pliegue_de_prefijo" and "_hasta_k = i" in codigo and ":=" not in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(17)
    for _ in range(1500):
        v = [rng.randint(-5, 5) for _ in range(rng.randint(0, 9))]
        assert g1["f"](v) == g2["f"](v)


def test_suma_de_los_demas():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> list:\n    r = []\n    for i in range(len(v)):\n        s = 0\n"
              "        for j in range(len(v)):\n            if i != j:\n                s += v[j]\n        r.append(s)\n"
              "    return r\n")
    codigo = dict(candidatos(fuente))["suma_de_los_demas"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for v in ([], [4], [1, 2, 3], [-3, 0, 7, 7]):
        assert g1["f"](v) == g2["f"](v)
    assert "suma_de_los_demas" not in dict(candidatos(fuente.replace("list[int]", "list[float]")))


def test_normalizar_bandera_de_busqueda_en_lista_que_crece():
    import ast as _ast
    from mundo_mental.reglas import candidatos, normalizar
    fuente = ("def f(v: list[int]) -> list[int]:\n    r = []\n    for i in range(len(v)):\n        ya = False\n"
              "        for x in r:\n            if x == v[i]:\n                ya = True\n                break\n"
              "        if not ya:\n            r.append(v[i])\n    return r\n")
    fn = _ast.parse(fuente).body[0]
    normalizar(fn)
    assert "if _v_i not in r:" in _ast.unparse(fn)
    n, codigo = candidatos(fuente)[0]
    assert "dict.fromkeys(v)" in codigo
    # Con floats no (nan in [nan] es True, nan == nan es False).
    fn = _ast.parse(fuente.replace("list[int]", "list[float]")).body[0]
    normalizar(fn)
    assert "not in r" not in _ast.unparse(fn)


def test_candidatos_ofrece_combinacion_sin_reglas_dudosas():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(xs: list[str]) -> dict:\n    r = []\n    for x in xs:\n        if x not in r:\n"
              "            r.append(x)\n    d = {}\n    for x in r:\n        c = 0\n        for y in xs:\n"
              "            if y == x:\n                c += 1\n        d[x] = c\n    t = []\n    for x in r:\n"
              "        t.append(d[x])\n    return t\n")
    nombres = [n for n, _ in candidatos(fuente)]
    assert "bucle_a_comprension" in nombres[0]
    assert "+" in nombres[1] and "bucle_a_comprension" not in nombres[1]


def test_conteo_por_clave():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(ps: list[str]) -> dict:\n    r = {}\n    for p in ps:\n        m = len(p) // 2\n"
              "        if m not in r:\n            c = 0\n            for q in ps:\n                if len(q) // 2 == m:\n"
              "                    c += 1\n            r[m] = c\n    return r\n")
    codigo = dict(candidatos(fuente))["conteo_por_clave"]
    assert "_Counter((len(q) // 2 for q in ps))" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(18)
    for _ in range(1500):
        ps = ["x" * rng.randint(0, 6) for _ in range(rng.randint(0, 8))]
        assert g1["f"](ps) == g2["f"](ps)
    # Un método de texto sobre una lista sin tipo no vale (no se sabe qué devuelve); con list[str] sí (es un str).
    sin_tipo = fuente.replace("len(q) // 2 ==", "q.lower() ==").replace("ps: list[str]", "ps: list")
    assert "conteo_por_clave" not in dict(candidatos(sin_tipo))
    assert "conteo_por_clave" in dict(candidatos(fuente.replace("len(q) // 2 ==", "q.lower() ==")))
    # Ni dividir entre cero por adelantado.
    assert "conteo_por_clave" not in dict(candidatos(fuente.replace("len(q) // 2 ==", "len(q) // 0 ==")))


def test_contar_con_predicado_y_textos_anidados():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(ps: list[str]) -> list:\n    r = []\n    for i in range(len(ps)):\n        d = 0\n"
              "        for j in range(len(ps[i])):\n            if ps[i][j].isdigit():\n                d += 1\n"
              "        r.append(d)\n    return r\n")
    assert "sum(map(str.isdigit, _ps_i))" in dict(candidatos(fuente))["contar_con_predicado"]
    vocales = ("def v(t: str) -> int:\n    n = 0\n    for c in t:\n        if c in 'aeia':\n            n += 1\n"
               "    return n\n")
    codigo = dict(candidatos(vocales))["contar_con_predicado"]
    assert "sum(map(t.count, 'aei'))" in codigo
    g1, g2 = {}, {}
    exec(vocales, g1)
    exec(codigo, g2)
    for t in ("", "aaa", "xyz", "eia ai"):
        assert g1["v"](t) == g2["v"](t)
    # Sin saber que es texto, no (con una lista, `in` y count no son lo mismo).
    assert "contar_con_predicado" not in dict(candidatos(vocales.replace("t: str", "t: list")))


def test_normalizar_while_alias_e_invertir_con_reversed():
    import ast as _ast
    from mundo_mental.reglas import candidatos, normalizar

    def norm(fuente):
        fn = _ast.parse(fuente).body[0]
        normalizar(fn)
        return _ast.unparse(fn)

    subir = ("def f(v: list[int]) -> int:\n    t = 0\n    i = 0\n    while i < len(v):\n        t += v[i]\n"
             "        i += 1\n    return t\n")
    assert "while" not in norm(subir)
    # Con `continue` (saltaría el paso), con i usado después o con un límite que puede ser float, no.
    assert "while" in norm(subir.replace("        t += v[i]\n", "        if v[i] < 0:\n            continue\n"
                                                                "        t += v[i]\n"))
    assert "while" in norm(subir.replace("    return t\n", "    return t + i\n"))
    assert "while" in norm(subir.replace("v: list[int]) -> int:", "v: list[int], n: float) -> int:").replace(
        "len(v)", "n"))
    bajar = ("def r(p: str) -> str:\n    s = ''\n    j = len(p) - 1\n    while j >= 0:\n        s = s + p[j]\n"
             "        j = j - 1\n    return s\n")
    codigo = dict(candidatos(bajar))["invertir_a_mano"]
    assert "s = p[::-1]" in codigo
    alias = ("def g(t: str) -> list:\n    r = []\n    for i in range(len(t)):\n        c = t[i]\n        r.append(c)\n"
             "    return r\n")
    assert "for c in t:" in norm(alias)


def test_normalizar_filtro_de_indice_y_cola():
    import ast as _ast
    import random as _random
    from mundo_mental.reglas import candidatos, normalizar
    filtro = ("def f(v: list[int]) -> list:\n    r = []\n    for i in range(len(v)):\n        s = 0\n"
              "        for j in range(len(v)):\n            if j < i + 1:\n                s += v[j]\n        r.append(s)\n"
              "    return r\n")
    fn = _ast.parse(filtro).body[0]
    normalizar(fn)
    assert "range(i + 1)" in _ast.unparse(fn)
    cola = ("def g(v: list[int]) -> list:\n    r = []\n    for i in range(len(v)):\n        s = 0\n"
            "        for j in range(i, len(v)):\n            s += v[j]\n        r.append(s)\n    return r\n")
    n, codigo = candidatos(cola)[0]
    assert "suma_de_rebanadas" in n
    g1, g2 = {}, {}
    exec(cola, g1)
    exec(codigo, g2)
    rng = _random.Random(19)
    for _ in range(1500):
        v = [rng.randint(-5, 5) for _ in range(rng.randint(0, 9))]
        assert g1["g"](v) == g2["g"](v)
    # Con un inicio que puede ser negativo, L[A:] no es lo mismo: no se toca.
    neg = cola.replace("def g(v: list[int])", "def g(v: list[int], a: int)").replace("range(i, len(v))",
                                                                                   "range(a, len(v))")
    fn = _ast.parse(neg).body[0]
    normalizar(fn)
    assert "range(a, len(v))" in _ast.unparse(fn)


def test_candidato_solo_normalizado():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> list:\n    r = []\n    for i in range(len(v)):\n        s = 0\n"
              "        for j in range(len(v)):\n            if j == i:\n                s += v[j]\n        r.append(s)\n"
              "    return r\n")
    codigo = dict(candidatos(fuente))["normalizar"]
    assert "for j in" not in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for v in ([], [3], [1, -2, 5]):
        assert g1["f"](v) == g2["f"](v)


def test_bandera_de_dominancia():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    k = -1\n    for i in range(len(v)):\n        ok = True\n"
              "        for j in range(len(v)):\n            if v[j] > v[i]:\n                ok = False\n"
              "                break\n        if ok:\n            k = i\n    return k\n")
    codigo = dict(candidatos(fuente))["bandera_de_dominancia"]
    assert "_v_max" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(22)
    for _ in range(1500):
        v = [rng.randint(-3, 3) for _ in range(rng.randint(0, 8))]
        assert g1["f"](v) == g2["f"](v)
    # Comparando con algo que no sale de la lista, no (podría no haber orden total con sus elementos).
    otra = fuente.replace("def f(v: list[int])", "def f(v: list[int], t: float)").replace("v[j] > v[i]", "v[j] > t")
    assert "bandera_de_dominancia" not in dict(candidatos(otra))


def test_ultima_posicion_con_dict():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> list:\n    r = []\n    for x in v:\n        u = -1\n"
              "        for j in range(len(v)):\n            if v[j] == x:\n                u = j\n        r.append(u)\n"
              "    return r\n")
    codigo = dict(candidatos(fuente))["ultima_posicion_con_dict"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(23)
    for _ in range(1500):
        v = [rng.randint(0, 3) for _ in range(rng.randint(0, 8))]
        assert g1["f"](v) == g2["f"](v)
    # Desde i pero buscando algo que no es v[i]: la última aparición podría estar antes de i. No.
    desde_i = ("def g(v: list[int], t: list[int]) -> list:\n    r = []\n    for i in range(len(v)):\n        u = -1\n"
               "        for j in range(i, len(v)):\n            if v[j] == t[0]:\n                u = j\n"
               "        r.append(u)\n    return r\n")
    assert "ultima_posicion_con_dict" not in dict(candidatos(desde_i))


def test_comparar_tramo_exacto_tambien_fuera_de_rango():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(a: str, b: str, i: int) -> bool:\n    ok = True\n    for j in range(len(b)):\n"
              "        if a[i + j] != b[j]:\n            ok = False\n            break\n    return ok\n")
    codigo = dict(candidatos(fuente))["comparar_tramo"]
    assert "a.startswith(b, i)" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for a in ("", "ab", "abab"):
        for b in ("", "a", "ba", "abc"):
            for i in range(-3, 5):
                try:
                    r1 = ("ok", g1["f"](a, b, i))
                except IndexError:
                    r1 = ("exc", "IndexError")
                try:
                    r2 = ("ok", g2["f"](a, b, i))
                except IndexError:
                    r2 = ("exc", "IndexError")
                assert r1 == r2, (a, b, i)


def test_bandera_de_caracter_en_texto_acumulado():
    import ast as _ast
    from mundo_mental.reglas import normalizar
    fuente = ("def f(t: str) -> bool:\n    abc = 'abc'\n    m = ''\n    for c in t:\n        m = m + c.lower()\n"
              "    for i in range(len(abc)):\n        ok = False\n        for j in range(len(m)):\n"
              "            if m[j] == abc[i]:\n                ok = True\n                break\n        if not ok:\n"
              "            return False\n    return True\n")
    fn = _ast.parse(fuente).body[0]
    normalizar(fn)
    assert "not in m" in _ast.unparse(fn)
    # Buscando algo que puede tener varios caracteres, `in` buscaría subcadenas: no.
    varios = fuente.replace("def f(t: str)", "def f(t: str, w: list)").replace("m[j] == abc[i]", "m[j] == w[i]")
    fn = _ast.parse(varios).body[0]
    normalizar(fn)
    assert "ok = w[i] in m" not in _ast.unparse(fn) and "not in m" not in _ast.unparse(fn)


def test_bandera_en_prefijo_de_texto():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(s: str) -> list:\n    r = []\n    for i in range(len(s)):\n        visto = False\n"
              "        for j in range(i):\n            if s[j] == s[i]:\n                visto = True\n                break\n"
              "        if visto:\n            r.append(i)\n    return r\n")
    codigo = dict(candidatos(fuente))["pertenencia_en_prefijo"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for s in ("", "a", "abca", "aaab", "xyzzy"):
        assert g1["f"](s) == g2["f"](s)


def test_tramo_multiplo_de_k():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int], k: int) -> int:\n    t = 0\n    for i in range(len(v)):\n        s = 0\n"
              "        for j in range(i, len(v)):\n            s += v[j]\n            if s % k == 0:\n                t += 1\n"
              "    return t\n")
    codigo = dict(candidatos(fuente))["tramo_con_suma"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(24)
    for _ in range(2000):
        v, k = [rng.randint(-6, 6) for _ in range(rng.randint(0, 8))], rng.randint(-4, 4)
        try:
            r1 = ("ok", g1["f"](v, k))
        except ZeroDivisionError:
            r1 = ("exc",)
        try:
            r2 = ("ok", g2["f"](v, k))
        except ZeroDivisionError:
            r2 = ("exc",)
        assert r1 == r2, (v, k)


def test_tramo_mas_largo_con_suma():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int], k: int) -> int:\n    m = 0\n    for i in range(len(v)):\n        s = 0\n"
              "        for j in range(i, len(v)):\n            s += v[j]\n            if s == k:\n"
              "                m = max(m, j - i + 1)\n    return m\n")
    codigo = dict(candidatos(fuente))["tramo_con_suma"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(25)
    for _ in range(3000):
        v, k = [rng.randint(-4, 4) for _ in range(rng.randint(0, 9))], rng.randint(-4, 4)
        assert g1["f"](v, k) == g2["f"](v, k), (v, k)


def test_texto_por_tramos_rotacion_y_tramo():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(s: str, i: int, a: int, b: int) -> tuple:\n    r = ''\n    for j in range(len(s)):\n"
              "        r = r + s[(i + j) % len(s)]\n    t = ''\n    for j in range(a, b):\n        t += s[j]\n"
              "    return r, t\n")
    codigo = dict(candidatos(fuente))["texto_por_tramos"]
    assert "for j" not in codigo.split("else:")[0]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for s in ("", "a", "abc", "abcd"):
        for i in range(-5, 6):
            for a in range(-2, 5):
                for b in range(-2, 6):
                    try:
                        r1 = ("ok", g1["f"](s, i, a, b))
                    except IndexError:
                        r1 = ("exc",)
                    try:
                        r2 = ("ok", g2["f"](s, i, a, b))
                    except IndexError:
                        r2 = ("exc",)
                    assert r1 == r2, (s, i, a, b)


def test_copiar_texto_y_palindromo_con_return():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(a: str, b: str) -> bool:\n    combo = ''\n    for c in a:\n        combo += c\n"
              "    for c in b:\n        combo = combo + c\n    for i in range(len(combo) // 2):\n"
              "        if combo[i] != combo[len(combo) - 1 - i]:\n            return False\n    return True\n")
    codigo = next(c for n, c in candidatos(fuente) if n.startswith("copiar_texto_a_mano+palindromo_a_mano")
                  and not n.endswith("respaldo"))
    assert "for" not in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for a in ("", "a", "ab", "aba"):
        for b in ("", "a", "ba", "xy"):
            assert g1["f"](a, b) == g2["f"](a, b)
    # combo puede no ser texto (lista): no se toca.
    lista = fuente.replace("combo = ''", "combo = []")
    assert "copiar_texto_a_mano" not in dict(candidatos(lista))


def test_suma_de_tramo_por_indices_exacta_fuera_de_rango():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int], i: int, a: int, b: int) -> tuple:\n    s = 0\n    for j in range(a, b):\n"
              "        s += v[i - 1 + j]\n    t = 0\n    for j in range(b):\n        t = t + v[j]\n    return s, t\n")
    codigo = dict(candidatos(fuente))["suma_de_tramo_por_indices"]
    assert "sum(v[" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for v in ([], [1], [1, 2, 3], [4, 5, 6, 7]):
        for i in range(-3, 5):
            for a in range(-3, 5):
                for b in range(-3, 6):
                    try:
                        r1 = g1["f"](v, i, a, b)
                    except IndexError:
                        r1 = "IndexError"
                    try:
                        r2 = g2["f"](v, i, a, b)
                    except IndexError:
                        r2 = "IndexError"
                    assert r1 == r2, (v, i, a, b)
    # Con floats no: `sum` compensa el redondeo.
    assert "suma_de_tramo_por_indices" not in dict(candidatos(fuente.replace("list[int]", "list[float]")))


def test_extremo_de_sufijo():
    import random as _random
    from mundo_mental.reglas import candidatos
    rng = _random.Random(26)
    for termino, f in (("v[j] - v[i]", "max"), ("v[i] - v[j]", "max"), ("v[j] + k", "min"), ("k - v[j]", "min")):
        fuente = (f"def g(v: list[int], k: int) -> int:\n    m = 0\n    for i in range(len(v)):\n"
                  f"        for j in range(i + 1, len(v)):\n            m = {f}(m, {termino})\n    return m\n")
        codigo = dict(candidatos(fuente))["extremo_de_sufijo"]
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for _ in range(1500):
            v, k = [rng.randint(-6, 6) for _ in range(rng.randint(0, 9))], rng.randint(-5, 5)
            assert g1["g"](v, k) == g2["g"](v, k), (termino, v, k)
    # Con floats no (el término podría no ser exacto).
    flotante = fuente.replace("list[int]", "list[float]")
    assert "extremo_de_sufijo" not in dict(candidatos(flotante))


def test_busqueda_en_tramo_exacta():
    from mundo_mental.reglas import candidatos
    fuente = ("def g(v: list[int], a: int, t: int):\n    for k in range(a, len(v)):\n"
              "        if 2 + v[k] == t + v[0]:\n            return t\n    return None\n")
    codigo = dict(candidatos(fuente))["busqueda_en_tramo"]
    assert "in v[a:]" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for v in ([], [1], [1, 2, 3], [0, 5, -1, 3]):
        for a in range(-5, 6):
            for t in range(-4, 6):
                try:
                    r1 = g1["g"](v, a, t)
                except IndexError:
                    r1 = "IndexError"
                try:
                    r2 = g2["g"](v, a, t)
                except IndexError:
                    r2 = "IndexError"
                assert r1 == r2, (v, a, t)
    assert "busqueda_en_tramo" not in dict(candidatos(fuente.replace("list[int]", "list[float]")))


def test_suma_de_tramo_creciente():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    m = 0\n    for i in range(len(v)):\n        for j in range(i, len(v)):\n"
              "            s = sum(v[i:j + 1])\n            if s > m:\n                m = s\n    return m\n")
    codigo = dict(candidatos(fuente))["suma_de_tramo_creciente"]
    assert "sum(" not in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(27)
    for _ in range(2000):
        v = [rng.randint(-6, 6) for _ in range(rng.randint(0, 9))]
        assert g1["f"](v) == g2["f"](v), v
    # Con un inicio que puede ser negativo (parámetro), no.
    negativo = fuente.replace("def f(v: list[int])", "def f(v: list[int], a: int)").replace(
        "for i in range(len(v)):\n        for j in range(i,", "for i in [0]:\n        for j in range(a,").replace(
        "v[i:j + 1]", "v[a:j + 1]")
    assert "suma_de_tramo_creciente" not in dict(candidatos(negativo))


def test_conteo_ponderado():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(texto: str) -> int:\n    total = 0\n    for d in '0123456789':\n        for c in texto:\n"
              "            if c == d:\n                total += int(d)\n    return total\n")
    codigo = dict(candidatos(fuente))["conteo_ponderado"]
    assert "texto.count(d)" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for t in ("", "1", "a9 9", "123123x"):
        assert g1["f"](t) == g2["f"](t)
    # total float: no (n * E no redondea igual que sumar E n veces).
    assert "conteo_ponderado" not in dict(candidatos(fuente.replace("total = 0", "total = 0.1")))
    # x de varios caracteres: no (count contaría subcadenas).
    varios = fuente.replace("def f(texto: str)", "def f(texto: str, w: list)").replace("'0123456789'", "w")
    assert "conteo_ponderado" not in dict(candidatos(varios))


def test_indice_en_lista_creciente():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(palabras: list[str]) -> list:\n    claves = []\n    grupos = []\n    for p in palabras:\n"
              "        clave = ''.join(sorted(p))\n        e = -1\n        for k in range(len(claves)):\n"
              "            if claves[k] == clave:\n                e = k\n                break\n        if e == -1:\n"
              "            claves.append(clave)\n            grupos.append([p])\n        else:\n"
              "            grupos[e].append(p)\n    return grupos\n")
    codigo = dict(candidatos(fuente))["indice_en_lista_creciente"]
    assert "setdefault" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(28)
    for _ in range(1500):
        v = ["".join(rng.choice("abc") for _ in range(rng.randint(0, 3))) for _ in range(rng.randint(0, 8))]
        assert g1["f"](v) == g2["f"](v), v
    # Si la lista se modifica de otra forma (insert), no.
    otra = fuente.replace("claves.append(clave)", "claves.insert(0, clave)")
    assert "indice_en_lista_creciente" not in dict(candidatos(otra))


def test_suma_a_mano_con_map():
    from mundo_mental.reglas import candidatos
    fuente = "def f(s: str) -> int:\n    t = 0\n    for c in s:\n        t = t + int(c)\n    return t\n"
    codigo = dict(candidatos(fuente))["suma_a_mano"]
    assert "sum(map(int, s))" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for s in ("", "7", "123", "9x"):
        try:
            r1 = g1["f"](s)
        except ValueError:
            r1 = "ValueError"
        try:
            r2 = g2["f"](s)
        except ValueError:
            r2 = "ValueError"
        assert r1 == r2


def test_conteo_en_sufijo_y_prefijo():
    import random as _random
    from mundo_mental.reglas import candidatos
    rng = _random.Random(29)
    for rango, cmp in (("range(i + 1, len(v))", "v[j] < v[i]"), ("range(i + 1, len(v))", "v[i] >= v[j]"),
                       ("range(i)", "v[j] <= v[i]"), ("range(i)", "v[j] > v[i]")):
        fuente = (f"def g(v: list[int]) -> list[int]:\n    r = []\n    for i in range(len(v)):\n        c = 0\n"
                  f"        for j in {rango}:\n            if {cmp}:\n                c += 1\n        r.append(c)\n"
                  f"    return r\n")
        codigo = dict(candidatos(fuente))["conteo_en_sufijo"]
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for _ in range(800):
            v = [rng.randint(-4, 4) for _ in range(rng.randint(0, 9))]
            assert g1["g"](v) == g2["g"](v), (rango, cmp, v)
    assert "conteo_en_sufijo" not in dict(candidatos(fuente.replace("list[int]", "list[float]")))


def test_indice_en_texto():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(t: str, h: str) -> list:\n    r = []\n    for c in t:\n        e = -1\n"
              "        for i in range(len(h)):\n            if h[i] == c:\n                e = i\n        r.append(e)\n"
              "    return r\n")
    codigo = dict(candidatos(fuente))["indice_en_texto"]
    assert "h.rfind(c)" in codigo
    primera = fuente.replace("e = i\n", "e = i\n                break\n")
    assert "h.find(c)" in dict(candidatos(primera))["indice_en_texto"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for t in ("", "a", "abcz"):
        for h in ("", "a", "abca", "cab"):
            assert g1["f"](t, h) == g2["f"](t, h)
    # Buscando algo que puede tener varios caracteres: no (find buscaría subcadenas).
    varios = fuente.replace("def f(t: str, h: str)", "def f(t: list, h: str)")
    assert "indice_en_texto" not in dict(candidatos(varios))


def test_conjunto_espejo_en_texto():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(t: str) -> int:\n    m = 0\n    for i in range(len(t)):\n        vistos = ''\n"
              "        for j in range(i, len(t)):\n            if t[j] in vistos:\n                break\n"
              "            vistos = vistos + t[j]\n        m = max(m, len(vistos))\n    return m\n")
    codigo = dict(candidatos(fuente))["conjunto_espejo"]
    assert "_vistos_conj = set()" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(30)
    for _ in range(1500):
        t = "".join(rng.choice("abc") for _ in range(rng.randint(0, 9)))
        assert g1["f"](t) == g2["f"](t), t
    # Si se pregunta por algo que puede tener varios caracteres, no (subcadenas).
    varios = fuente.replace("def f(t: str)", "def f(t: str, w: list)").replace("if t[j] in vistos", "if w[0] in vistos")
    assert "conjunto_espejo" not in dict(candidatos(varios))
    # Si K se pasa a otra función (podría cambiarla), no.
    pasa = fuente.replace("m = max(m, len(vistos))", "m = max(m, len(vistos))\n        print(vistos)")
    assert "conjunto_espejo" not in dict(candidatos(pasa))


def test_insercion_ordenada():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> list[int]:\n    r = []\n    for x in v:\n        c = x * x\n        p = 0\n"
              "        while p < len(r) and r[p] <= c:\n            p += 1\n        r.insert(p, c)\n    return r\n")
    codigo = dict(candidatos(fuente))["insercion_ordenada"]
    assert "insort_right(r, c)" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(31)
    for _ in range(1500):
        v = [rng.randint(-5, 5) for _ in range(rng.randint(0, 9))]
        assert g1["f"](v) == g2["f"](v), v
    # Con floats no (nan rompe el orden total); si p se usa después, tampoco.
    assert "insercion_ordenada" not in dict(candidatos(fuente.replace("list[int]", "list[float]")))
    assert "insercion_ordenada" not in dict(candidatos(fuente.replace("    return r\n", "    return r, p\n")))


def test_conteo_en_sufijo_acumulado_y_normalizar_cosmetico():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    t = 0\n    for i in range(len(v)):\n"
              "        for j in range(i + 1, len(v)):\n            if v[i] <= v[j]:\n                t = t + 1\n"
              "    return t\n")
    cs = dict(candidatos(fuente))
    codigo = cs["conteo_en_sufijo"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(32)
    for _ in range(1500):
        v = [rng.randint(-4, 4) for _ in range(rng.randint(0, 9))]
        assert g1["f"](v) == g2["f"](v), v
    # t float: no (sumar cuentas no redondearía igual).
    assert "conteo_en_sufijo" not in dict(candidatos(fuente.replace("t = 0\n", "t = 0.5\n")))
    # Solo `t = t + 1` → `t += 1`: no es un candidato.
    trivial = "def g(v: list) -> int:\n    t = 0\n    for x in v:\n        t = t + 1\n        print(x)\n    return t\n"
    assert "normalizar" not in dict(candidatos(trivial))


def test_listas_locales_tipadas_por_rebanada_y_append():
    import ast as _ast
    from mundo_mental.reglas import _listas_locales_tipadas
    fuente = ("def f(p: list[str], v: list[int], n: int):\n    t = p\n    t = p[:n]\n    c = []\n    for w in t:\n"
              "        c.append(w)\n    m = []\n    for j in range(n):\n        m.append(v[j % 3])\n    x = []\n"
              "    x.append(n)\n    return c, m, x\n")
    tipos = _listas_locales_tipadas(_ast.parse(fuente).body[0], {"int", "str"})
    assert tipos.get("c") == "str" and tipos.get("m") == "int"
    assert "x" not in tipos  # n es un int, pero no un elemento de una lista tipada: no se sabe
    mezcla = fuente.replace("t = p[:n]", "t = v[:n]")
    assert "t" not in _listas_locales_tipadas(_ast.parse(mezcla).body[0], {"int", "str"})


def test_conteo_por_clave_de_texto_y_con_parametros():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuentes = [
        ("def f(p: list[str]) -> dict:\n    r = {}\n    for x in p:\n        c = x[0] if x else ''\n        n = 0\n"
         "        for q in p:\n            iq = q[0] if q else ''\n            if iq == c:\n                n += 1\n"
         "        r[c] = n\n    return r\n", lambda rng: (["".join(rng.choice("ab") for _ in range(rng.randint(0, 3)))
                                                        for _ in range(rng.randint(0, 6))],)),
        ("def f(p: list[str], k: int) -> dict:\n    r = {}\n    for x in p:\n        c = len(x) % k\n        n = 0\n"
         "        for q in p:\n            if len(q) % k == c:\n                n += 1\n        r[c] = n\n    return r\n",
         lambda rng: (["a" * rng.randint(0, 4) for _ in range(rng.randint(0, 6))], rng.randint(-2, 3))),
    ]
    rng = _random.Random(33)
    for fuente, gen in fuentes:
        codigo = dict(candidatos(fuente))["conteo_por_clave"]
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for _ in range(1000):
            a = gen(rng)
            try:
                r1 = g1["f"](*a)
            except ZeroDivisionError:
                r1 = "ZeroDivisionError"
            try:
                r2 = g2["f"](*a)
            except ZeroDivisionError:
                r2 = "ZeroDivisionError"
            assert r1 == r2, a
    # Clave float: no (nan rompería el Counter).
    flotante = fuentes[1][0].replace("p: list[str]", "p: list[float]").replace("len(x)", "x").replace("len(q)", "q")
    assert "conteo_por_clave" not in dict(candidatos(flotante))


def test_racha_desde_cada_inicio_con_predicado():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(t: str) -> int:\n    m = 0\n    for i in range(len(t)):\n        a = 0\n"
              "        for j in range(i, len(t)):\n            if t[j] == ' ':\n                a = a + 1\n"
              "            else:\n                break\n        if a > m:\n            m = a\n    return m\n")
    codigo = dict(candidatos(fuente))["racha_desde_cada_inicio"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(41)
    for _ in range(1500):
        t = "".join(rng.choice("a  b") for _ in range(rng.randint(0, 12)))
        assert g1["f"](t) == g2["f"](t)
    # Un predicado que puede lanzar según el valor (índice dentro del elemento) no se adelanta.
    lista = fuente.replace("t: str", "t: list[str]").replace("t[j] == ' '", "t[j][0] == 'a'")
    assert "racha_desde_cada_inicio" not in dict(candidatos(lista))


def test_suma_de_tramo_con_inicios_juntos():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    for i in range(len(v)):\n        a = 0\n        b = 0\n"
              "        for k in range(i):\n            a += v[k]\n        for k in range(i + 1, len(v)):\n"
              "            b += v[k]\n        if a == b:\n            return i\n    return -1\n")
    codigo = dict(candidatos(fuente))["suma_de_tramo_por_indices"]
    assert "a = sum(v[0:i])" in codigo and "b = sum(v[i + 1:len(v)])" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for v in ([], [1], [1, 7, 3, 6, 5, 6], [2, -2, 0], [0, 0, 0]):
        assert g1["f"](v) == g2["f"](v)


def test_racha_desde_cada_inicio_con_indice_y_divisor():
    from mundo_mental.reglas import candidatos
    base = ("def f(v: list[int], d: int) -> int:\n    m = 0\n    for i in range(len(v)):\n        a = 0\n"
            "        for j in range(i, len(v)):\n            if COND:\n                a = a + 1\n"
            "            else:\n                break\n        if a > m:\n            m = a\n    return m\n")
    for cond in ("v[j] == j", "v[j] % d == 0"):
        fuente = base.replace("COND", cond)
        codigo = dict(candidatos(fuente))["racha_desde_cada_inicio"]
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for v in ([], [0, 1, 2, 5, 4], [3, 6, 1, 9, 12, 15], [0]):
            for d in (0, 1, 3):
                try:
                    r1 = g1["f"](v, d)
                except ZeroDivisionError:
                    r1 = "Z"
                try:
                    r2 = g2["f"](v, d)
                except ZeroDivisionError:
                    r2 = "Z"
                assert r1 == r2, (cond, v, d)
    # Con algo antes en la vuelta (que podría salir antes), dividir entre d no se adelanta.
    antes = base.replace("COND", "v[j] % d == 0").replace("        a = 0\n", "        if v[i] < 0:\n            return 0\n        a = 0\n")
    assert "racha_desde_cada_inicio" not in dict(candidatos(antes))


def test_racha_desde_cada_inicio_comparando_con_el_anterior():
    import random as _random
    from mundo_mental.reglas import candidatos
    base = ("def f(v: TIPO) -> int:\n    m = 0\n    for i in range(len(v)):\n        a = 1\n"
            "        for j in range(i + 1, len(v)):\n            if COND:\n                a = a + 1\n"
            "            else:\n                break\n        if a > m:\n            m = a\n    return m\n")
    rng = _random.Random(7)
    for tipo, cond, gen in (("str", "v[j] >= v[j - 1]", lambda: "".join(rng.choice("abc") for _ in range(rng.randint(0, 9)))),
                            ("list[int]", "v[j] - v[j - 1] == 1", lambda: [rng.randint(0, 4) for _ in range(rng.randint(0, 9))])):
        fuente = base.replace("TIPO", tipo).replace("COND", cond)
        codigo = dict(candidatos(fuente))["racha_desde_cada_inicio"]
        assert "a = 1 + _v_racha[i + 1]" in codigo
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(codigo, g2)
        for _ in range(1000):
            v = gen()
            assert g1["f"](v) == g2["f"](v), v


def test_pliegue_de_prefijo_con_inicio_no_constante():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    t = 0\n    for i in range(len(v)):\n        mx = v[0]\n        mn = v[0]\n"
              "        for j in range(i + 1):\n            if v[j] > mx:\n                mx = v[j]\n"
              "            if v[j] < mn:\n                mn = v[j]\n        t += mx - mn\n    return t\n")
    codigo = dict(candidatos(fuente))["pliegue_de_prefijo"]
    assert "is None" in codigo
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(5)
    for _ in range(1500):
        v = [rng.randint(-5, 5) for _ in range(rng.randint(0, 9))]
        assert g1["f"](v) == g2["f"](v)
    # Un inicio que el bucle exterior cambia no se puede llevar al día.
    cambia = fuente.replace("        t += mx - mn\n", "        t += mx - mn\n        v[0] = t\n")
    assert "pliegue_de_prefijo" not in dict(candidatos(cambia))


def test_siguiente_con_pila():
    import random as _random
    from mundo_mental.reglas import candidatos
    base = ("def f(v: TIPO) -> list:\n    r = []\n    for i in range(len(v)):\n        d = 0\n"
            "        for j in range(i + 1, len(v)):\n            if COND:\n                d = j - i\n"
            "                break\n        r.append(d)\n    return r\n")
    rng = _random.Random(12)
    for tipo, gen in (("list[int]", lambda: [rng.randint(-3, 4) for _ in range(rng.randint(0, 10))]),
                      ("list[str]", lambda: [rng.choice("abc") for _ in range(rng.randint(0, 10))])):
        for cond in ("v[j] < v[i]", "v[j] <= v[i]", "v[i] < v[j]", "v[j] >= v[i]"):
            fuente = base.replace("TIPO", tipo).replace("COND", cond)
            codigo = dict(candidatos(fuente))["siguiente_con_pila"]
            g1, g2 = {}, {}
            exec(fuente, g1)
            exec(codigo, g2)
            for _ in range(500):
                v = gen()
                assert g1["f"](v) == g2["f"](v), (cond, v)
    # Sin tipo (floats con nan: no hay orden total) no se toca; tampoco si j se usa después del bucle.
    assert "siguiente_con_pila" not in dict(candidatos(base.replace("TIPO", "list").replace("COND", "v[j] < v[i]")))
    fuera = base.replace("TIPO", "list[int]").replace("COND", "v[j] < v[i]").replace("r.append(d)", "r.append(j)")
    assert "siguiente_con_pila" not in dict(candidatos(fuera))


def test_fuera_de_con_redefinicion_posterior():
    import ast as _ast
    from mundo_mental.reglas import _fuera_de
    fn = _ast.parse("def f(v):\n    for i in range(3):\n        for j in range(i):\n            pass\n"
                    "    j = 5\n    return j\n").body[0]
    interior = fn.body[0].body[0]
    assert not _fuera_de(fn, interior, {"j"})
    # Leer el valor viejo al redefinir, o usarlo antes de redefinir, sí cuenta.
    for medio in ("    j = j + 1\n", "    print(j)\n    j = 5\n"):
        fn = _ast.parse("def f(v):\n    for i in range(3):\n        for j in range(i):\n            pass\n"
                        + medio + "    return j\n").body[0]
        assert _fuera_de(fn, fn.body[0].body[0], {"j"})


def test_pares_con_diccionario_con_ifs_anidados():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int], t: int) -> bool:\n    for i in range(len(v)):\n        for j in range(len(v)):\n"
              "            if i != j:\n                if v[i] + v[j] == t:\n                    return True\n    return False\n")
    codigo = dict(candidatos(fuente))["pares_con_diccionario"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    for v in ([], [3], [3, 3], [1, 2, 3], [5, -1, 2]):
        for t in (0, 4, 6):
            assert g1["f"](v, t) == g2["f"](v, t), (v, t)


def test_burbuja_con_clave_y_un_solo_elemento():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[str]) -> list[str]:\n    for i in range(len(v)):\n        for j in range(len(v) - 1 - i):\n"
              "            if int(v[j]) > int(v[j + 1]):\n                v[j], v[j + 1] = v[j + 1], v[j]\n    return v\n")
    g = {}
    exec(dict(candidatos(fuente))["burbuja_a_sort"], g)
    assert g["f"](["abc"]) == ["abc"]  # la burbuja no compara nada; sort evaluaría int("abc")
    assert g["f"](["3", "1", "2"]) == ["1", "2", "3"]
    # Clave a través de otra lista fija (asignada una vez): se ordenan los índices.
    otra = ("def f(t: str) -> list:\n    p = t.split()\n    o = list(range(len(p)))\n    for i in range(len(o)):\n"
            "        for j in range(len(o) - 1 - i):\n            if len(p[o[j]]) < len(p[o[j + 1]]):\n"
            "                o[j], o[j + 1] = o[j + 1], o[j]\n    return o\n")
    g1, g2 = {}, {}
    exec(otra, g1)
    exec(dict(candidatos(otra))["burbuja_a_sort"], g2)
    for t in ("", "a", "bb a ccc dd e", "x yy x yy"):
        assert g1["f"](t) == g2["f"](t)


def test_producto_maximo_ordenando():
    import itertools as _it
    from mundo_mental.reglas import candidatos
    fuentes = [
        ("def f(v: list[int]):\n    m = None\n    for i in range(len(v)):\n        for j in range(i + 1, len(v)):\n"
         "            p = v[i] * v[j]\n            if m is None or p > m:\n                m = p\n    return m\n"),
        ("def f(v: list[int]) -> int:\n    m = -10 ** 30\n    n = len(v)\n    for i in range(n):\n"
         "        for j in range(i + 1, n):\n            for k in range(j + 1, n):\n"
         "                m = max(m, v[i] * v[j] * v[k])\n    return m\n"),
    ]
    for fuente in fuentes:
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(dict(candidatos(fuente))["producto_maximo_ordenando"], g2)
        for largo in range(5):
            for v in _it.product((-3, -1, 0, 2, 5), repeat=largo):
                assert g1["f"](list(v)) == g2["f"](list(v)), v
    # Si la temporal se usa después (vale el último producto, no el mayor), no se toca.
    fuera = fuentes[0].replace("    return m\n", "    return m, p\n")
    assert "producto_maximo_ordenando" not in dict(candidatos(fuera))


def test_listas_anotadas_y_autorreferencia():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> list[int]:\n    u: list[int] = []\n    for i in range(len(v)):\n        x = v[i]\n"
              "        e = False\n        for j in range(len(u)):\n            if u[j] == x:\n                e = True\n"
              "                break\n        if not e:\n            u.append(x)\n    u = sorted(u)\n    i = 0\n"
              "    r = []\n    while i < len(u):\n        r.append(u[i] * 2)\n        i += 1\n    return r\n")
    cs = candidatos(fuente)
    assert cs
    rng = _random.Random(3)
    g1 = {}
    exec(fuente, g1)
    for nombre, codigo in cs:
        g2 = {}
        exec(codigo, g2)
        for _ in range(300):
            v = [rng.randint(-3, 5) for _ in range(rng.randint(0, 8))]
            assert g1["f"](v) == g2["f"](v), (nombre, v)


def test_lis_con_bisect():
    import itertools as _it
    from mundo_mental.reglas import candidatos
    base = ("def f(v: TIPO) -> list:\n    d = [1] * len(v)\n    for i in range(len(v)):\n        for j in range(i):\n"
            "            if COND:\n                if d[j] + 1 > d[i]:\n                    d[i] = d[j] + 1\n    return d\n")
    for tipo, cond, valores in (("list[int]", "v[j] < v[i]", (0, 1, 2)), ("list[int]", "v[j] >= v[i]", (0, 1, 2)),
                                ("list[str]", "v[j] <= v[i]", ("a", "b", "c"))):
        fuente = base.replace("TIPO", tipo).replace("COND", cond)
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(dict(candidatos(fuente))["lis_con_bisect"], g2)
        for largo in range(7):
            for v in _it.product(valores, repeat=largo):
                assert g1["f"](list(v)) == g2["f"](list(v)), (cond, v)
    # Con D iniciada a otra cosa que unos, o con `>` sobre textos (no se puede negar), no se toca.
    assert "lis_con_bisect" not in dict(candidatos(base.replace("[1] *", "[2] *").replace("TIPO", "list[int]")
                                                   .replace("COND", "v[j] < v[i]")))
    assert "lis_con_bisect" not in dict(candidatos(base.replace("TIPO", "list[str]").replace("COND", "v[j] > v[i]")))


def test_bandera_a_in_sobre_claves_enteras_de_dict():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(ps: list[str]) -> dict:\n    r = {}\n    for p in ps:\n        e = False\n        for c in r:\n"
              "            if c == len(p):\n                e = True\n        if not e:\n            r[len(p)] = p\n    return r\n")
    codigo = dict(candidatos(fuente))["normalizar"]
    assert "len(p) not in r" in codigo
    # Con claves que no se sabe si son int (la propia palabra), no.
    otra = fuente.replace("r[len(p)] = p", "r[p] = p")
    assert "len(p) not in r" not in dict(candidatos(otra)).get("normalizar", "")


def test_racha_con_temporales_y_palindromos():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(p: list[str]) -> int:\n    m = 0\n    for i in range(len(p)):\n        a = 0\n"
              "        for j in range(i, len(p)):\n            w = p[j]\n            ok = w == w[::-1]\n"
              "            if ok:\n                a += 1\n            else:\n                break\n"
              "        if a > m:\n            m = a\n    return m\n")
    codigo = dict(candidatos(fuente))["racha_desde_cada_inicio"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(9)
    for _ in range(1000):
        p = ["".join(rng.choice("ab") for _ in range(rng.randint(0, 3))) for _ in range(rng.randint(0, 7))]
        assert g1["f"](p) == g2["f"](p), p
    # Un índice que puede lanzar (w[0] con w vacía) no se adelanta.
    lanza = fuente.replace("ok = w == w[::-1]", "ok = w[0] == 'a'")
    assert "racha_desde_cada_inicio" not in dict(candidatos(lanza))


def test_subcadena_a_in():
    import itertools as _it
    from mundo_mental.reglas import candidatos
    fuentes = [
        ("def f(s: str, t: str) -> bool:\n    e = False\n    for i in range(len(s) - len(t) + 1):\n"
         "        if s[i:i + len(t)] == t:\n            e = True\n            break\n    return e\n"),
        ("def f(s: str, t: str) -> int:\n    for i in range(len(s) - len(t) + 1):\n        if t == s[i:i + len(t)]:\n"
         "            return 1\n    return 0\n"),
    ]
    textos = ["".join(x) for n in range(4) for x in _it.product("ab", repeat=n)]
    for fuente in fuentes:
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(dict(candidatos(fuente))["subcadena_a_in"], g2)
        for s in textos:
            for t in textos:
                assert g1["f"](s, t) == g2["f"](s, t), (s, t)
    # Sin tipos (una lista en vez de texto: `in` buscaría un elemento), no.
    assert "subcadena_a_in" not in dict(candidatos(fuentes[0].replace("s: str", "s")))


def test_es_largo_de_con_tuplas():
    import ast as _ast
    from mundo_mental.reglas import _es_largo_de
    fn = _ast.parse("def f(a: str, b: str):\n    na, nb = (len(a), len(b))\n    return na\n").body[0]
    assert _es_largo_de(fn, _ast.Name("na"), "a") and _es_largo_de(fn, _ast.Name("nb"), "b")
    assert not _es_largo_de(fn, _ast.Name("na"), "b")
    otra = _ast.parse("def f(a: str):\n    n = len(a)\n    n = 3\n    return n\n").body[0]
    assert not _es_largo_de(otra, _ast.Name("n"), "a")


def test_dominancia_en_tramo():
    import itertools as _it
    from mundo_mental.reglas import candidatos
    base = ("def f(v: list[int]) -> list:\n    r = []\n    for i in range(len(v)):\n        e = INI\n        for j in RANGO:\n"
            "            if COND:\n                e = FIN\n                break\n        r.append(e)\n    return r\n")
    for ini, fin in (("True", "False"), ("False", "True")):
        for rango in ("range(i + 1, len(v))", "range(i)"):
            for cond in ("v[j] > v[i]", "v[j] >= v[i]", "v[i] > v[j]", "v[j] <= v[i]"):
                fuente = base.replace("INI", ini).replace("FIN", fin).replace("RANGO", rango).replace("COND", cond)
                g1, g2 = {}, {}
                exec(fuente, g1)
                exec(dict(candidatos(fuente))["dominancia_en_tramo"], g2)
                for largo in range(6):
                    for v in _it.product(range(3), repeat=largo):
                        assert g1["f"](list(v)) == g2["f"](list(v)), (ini, rango, cond, v)


def test_suma_de_rebanada_con_tabla():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int], k: int) -> int:\n    m = None\n    for i in range(len(v) - k + 1):\n"
              "        s = sum(v[i:i + k])\n        if m is None or s > m:\n            m = s\n    return m\n")
    codigo = dict(candidatos(fuente))["suma_de_rebanada_con_tabla"]
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(codigo, g2)
    rng = _random.Random(4)
    for _ in range(2000):
        v, k = [rng.randint(-3, 3) for _ in range(rng.randint(0, 8))], rng.randint(-3, 10)
        assert g1["f"](v, k) == g2["f"](v, k), (v, k)
    # Con float no (el redondeo cambiaría); fuera de un bucle tampoco (no se gana nada).
    assert "suma_de_rebanada_con_tabla" not in dict(candidatos(fuente.replace("list[int]", "list[float]")))
    assert "suma_de_rebanada_con_tabla" not in dict(candidatos(
        "def f(v: list[int], k: int) -> int:\n    return sum(v[:k])\n"))


def test_conteo_en_rebanada_con_tabla():
    import random as _random
    from mundo_mental.reglas import candidatos
    casos = [
        ("def f(s: str, k: int) -> int:\n    m = 0\n    for i in range(len(s) - k + 1):\n        c = 0\n"
         "        for ch in s[i:i + k]:\n            if ch in 'aeiou':\n                c += 1\n        m = max(m, c)\n"
         "    return m\n", lambda r: ("".join(r.choice("abeiz") for _ in range(r.randint(0, 9))), r.randint(-2, 6))),
        ("def f(v: list[int], q: int) -> list:\n    r = []\n    for i in range(len(v)):\n        c = 0\n"
         "        for x in v[i:i + q]:\n            if x % 2 == 0 and x > 0:\n                c += 1\n"
         "        r.append(c)\n    return r\n", lambda r: ([r.randint(-3, 5) for _ in range(r.randint(0, 8))],
                                                      r.randint(-3, 5))),
    ]
    rng = _random.Random(8)
    for fuente, gen in casos:
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(dict(candidatos(fuente))["conteo_en_rebanada_con_tabla"], g2)
        for _ in range(1500):
            a = gen(rng)
            assert g1["f"](*a) == g2["f"](*a), a
    # Una condición que puede lanzar (dividir entre un valor del bucle, comparar int con str) no se adelanta.
    for malo in ("x % q == 0", "x < 'a'"):
        assert "conteo_en_rebanada_con_tabla" not in dict(candidatos(casos[1][0].replace("x % 2 == 0 and x > 0", malo)))


def test_extremo_de_rebanada_con_tabla():
    import random as _random
    from mundo_mental.reglas import candidatos
    rng = _random.Random(21)
    for tipo, gen in (("list[int]", lambda: rng.randint(-4, 4)), ("list[str]", lambda: rng.choice("abcd"))):
        for f in ("max", "min"):
            fuente = (f"def f(v: {tipo}, k: int) -> list:\n    r = []\n    for i in range(len(v) - k + 1):\n"
                      f"        r.append({f}(v[i:i + k]))\n    return r\n")
            g1, g2 = {}, {}
            exec(fuente, g1)
            exec(dict(candidatos(fuente))["extremo_de_rebanada_con_tabla"], g2)
            for _ in range(1500):
                a = ([gen() for _ in range(rng.randint(0, 12))], rng.randint(-3, 13))
                try:
                    r1 = g1["f"](*a)
                except ValueError:
                    r1 = "ValueError"
                try:
                    r2 = g2["f"](*a)
                except ValueError:
                    r2 = "ValueError"
                assert r1 == r2, (f, a)
    assert "extremo_de_rebanada_con_tabla" not in dict(candidatos(
        "def f(v: list[float], k: int) -> list:\n    r = []\n    for i in range(len(v)):\n"
        "        r.append(max(v[i:i + k]))\n    return r\n"))


def test_conteo_de_subcadena():
    import itertools as _it
    from mundo_mental.reglas import candidatos
    base = ("def f(s: str, t: str) -> int:\n    n = 0\n    for i in RANGO:\n        if s[i:i + len(t)] == t:\n"
            "            n += 1\n    return n\n")
    textos = ["".join(x) for k in range(5) for x in _it.product("ab", repeat=k)]
    for rango in ("range(len(s))", "range(len(s) - len(t) + 1)"):
        fuente = base.replace("RANGO", rango)
        g1, g2 = {}, {}
        exec(fuente, g1)
        exec(dict(candidatos(fuente))["conteo_de_subcadena"], g2)
        for s in textos:
            for t in textos[:15]:
                assert g1["f"](s, t) == g2["f"](s, t), (rango, s, t)


def test_racha_sin_repetidos():
    import itertools as _it
    from mundo_mental.reglas import candidatos
    fuente = ("def f(v: list[int]) -> int:\n    m = 0\n    for i in range(len(v)):\n        vistos = set()\n"
              "        a = 0\n        for j in range(i, len(v)):\n            if v[j] in vistos:\n                break\n"
              "            vistos.add(v[j])\n            a += 1\n        if a > m:\n            m = a\n    return m\n")
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(dict(candidatos(fuente))["racha_sin_repetidos"], g2)
    for k in range(7):
        for v in _it.product(range(3), repeat=k):
            assert g1["f"](list(v)) == g2["f"](list(v)), v
    # Si el conjunto se usa después (devuelve lo visto), no.
    assert "racha_sin_repetidos" not in dict(candidatos(fuente.replace("    return m\n", "    return m, vistos\n")))


def test_separador_a_mano():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def g(v: list[int]) -> str:\n    r = ''\n    for x in v:\n        t = str(x) if x > 0 else ''\n"
              "        if not r:\n            r = t\n        else:\n            r = r + ', ' + t\n    return r\n")
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(dict(candidatos(fuente))["separador_a_mano"], g2)
    rng = _random.Random(3)
    for _ in range(3000):
        v = [rng.randint(-2, 3) for _ in range(rng.randint(0, 7))]
        assert g1["g"](v) == g2["g"](v), v
    # Si el trozo puede no ser texto (R = x con un int), no.
    assert "separador_a_mano" not in dict(candidatos(fuente.replace("str(x) if x > 0 else ''", "x")))


def test_texto_en_lista_con_varios_sumandos():
    from mundo_mental.reglas import candidatos
    fuente = ("def f(texto: str) -> str:\n    r = ''\n    for c in texto:\n        r = r + c + '-' + c\n"
              "    return r\n")
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(dict(candidatos(fuente))["texto_en_lista"], g2)
    for t in ("", "a", "ab", "aba"):
        assert g1["f"](t) == g2["f"](t)


def test_distancia_minima_con_bisect():
    import random as _random
    from mundo_mental.reglas import candidatos
    fuente = ("def g(a: list[int], b: list[int]) -> int:\n    m = 10 ** 9\n    for x in a:\n        for y in b:\n"
              "            d = abs(x - y)\n            if d < m:\n                m = d\n    return m\n")
    g1, g2 = {}, {}
    exec(fuente, g1)
    exec(dict(candidatos(fuente))["distancia_minima_con_bisect"], g2)
    rng = _random.Random(5)
    for _ in range(3000):
        a = [rng.randint(-6, 6) for _ in range(rng.randint(0, 6))]
        b = [rng.randint(-6, 6) for _ in range(rng.randint(0, 6))]
        assert g1["g"](a, b) == g2["g"](a, b), (a, b)
    # Con la diferencia usada después del bucle (la última), no.
    assert "distancia_minima_con_bisect" not in dict(candidatos(fuente.replace("    return m\n", "    return m, d\n")))
