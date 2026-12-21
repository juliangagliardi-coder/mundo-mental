"""Pruebas reales de BibliotecaV3: ida y vuelta, búsqueda por similitud, refuerzo y generaciones."""
import sqlite3
import tempfile
import unittest
from pathlib import Path

import numpy as np

from mundo_mental.biblioteca_v3 import (
    AlmacenSQLite,
    BibliotecaCerrada,
    BibliotecaV3,
    ClaseMemoria,
    Configuracion,
    EmbeddingsHibridos,
    ErrorIntegridad,
    IndiceLSH,
    NivelDetalle,
    _normalizar,
)

DEDUP = "def quitar_duplicados(lista):\n    vistos = set()\n    return [x for x in lista if not (x in vistos or vistos.add(x))]"
DESCARGA = "def descargar(url):\n    import urllib.request\n    return urllib.request.urlopen(url).read()"
COLA = "class Cola:\n    def __init__(self):\n        self.items = []\n    def push(self, x):\n        self.items.append(x)"


class BaseBiblioteca(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ruta = Path(self.tmp.name) / "bib.sqlite3"
        self.bib = BibliotecaV3(self.ruta)

    def tearDown(self):
        self.bib.cerrar()
        self.tmp.cleanup()


class TestIdaYVuelta(BaseBiblioteca):
    def test_registrar_y_obtener_conserva_todos_los_campos(self):
        rec_id = self.bib.registrar_episodio(DEDUP, categoria="codigo", metadata={"origen": "test"})

        rec = self.bib.obtener(rec_id)

        self.assertEqual(rec.contenido, DEDUP)
        self.assertEqual(rec.clase, ClaseMemoria.EPISODICA)
        self.assertEqual(rec.categoria, "codigo")
        self.assertEqual(rec.metadata, {"origen": "test"})
        self.assertEqual(rec.nivel, NivelDetalle.DETALLADO)
        self.assertEqual(rec.relevancia, 1.0)
        self.assertFalse(rec.inmortal)
        self.assertEqual(rec.usos, 1)
        self.assertEqual(len(rec.huella), 64)

    def test_obtener_de_un_id_inexistente_devuelve_none(self):
        self.assertIsNone(self.bib.obtener("no-existe"))

    def test_los_datos_persisten_entre_instancias(self):
        rec_id = self.bib.registrar_episodio(DEDUP)
        self.bib.cerrar()
        with BibliotecaV3(self.ruta) as otra:
            self.assertEqual(otra.obtener(rec_id).contenido, DEDUP)

    def test_registrar_con_identificador_es_idempotente_salvo_reemplazar(self):
        self.bib.registrar("primero", identificador="x")
        self.bib.registrar("segundo", identificador="x")
        self.assertEqual(self.bib.obtener("x").contenido, "primero")
        self.bib.registrar("tercero", identificador="x", reemplazar=True)
        self.assertEqual(self.bib.obtener("x").contenido, "tercero")

    def test_entradas_invalidas_se_rechazan(self):
        with self.assertRaises(ValueError):
            self.bib.registrar_episodio("   ")
        with self.assertRaises(ValueError):
            self.bib.registrar_episodio(DEDUP, relevancia=float("nan"))
        with self.assertRaises(ValueError):
            self.bib.registrar(None)  # sin contenido exige huella

    def test_biblioteca_cerrada_lanza_error(self):
        self.bib.cerrar()
        with self.assertRaises(BibliotecaCerrada):
            self.bib.obtener("x")
        with self.assertRaises(BibliotecaCerrada):
            self.bib.buscar("def f(): pass")

    def test_estado_cuenta_recuerdos_y_episodios(self):
        self.bib.registrar_episodio(DEDUP)
        self.bib.registrar(COLA, clase=ClaseMemoria.PROCEDIMENTAL)
        estado = self.bib.estado()
        self.assertEqual((estado["recuerdos"], estado["episodios"], estado["generacion"]), (2, 1, 1))


class TestBusqueda(BaseBiblioteca):
    def setUp(self):
        super().setUp()
        self.id_dedup = self.bib.registrar_episodio(DEDUP, categoria="codigo")
        self.id_descarga = self.bib.registrar_episodio(DESCARGA, categoria="codigo")
        self.id_cola = self.bib.registrar(COLA, clase=ClaseMemoria.PROCEDIMENTAL, categoria="estructura")

    def test_busqueda_por_similitud_devuelve_primero_el_mas_parecido(self):
        consulta = "def eliminar_repetidos(items):\n    vistos = set()\n    return [i for i in items if i not in vistos]"

        resultados = self.bib.buscar(consulta, k=3)

        self.assertEqual(resultados[0].recuerdo.identificador, self.id_dedup)
        self.assertGreater(resultados[0].similitud, resultados[1].similitud)
        self.assertAlmostEqual(resultados[0].distancia, 1.0 - resultados[0].similitud, places=6)

    def test_busqueda_de_una_funcion_de_red_encuentra_la_descarga(self):
        resultados = self.bib.buscar("def traer(url):\n    return urllib.request.urlopen(url).read()", k=1)
        self.assertEqual(resultados[0].recuerdo.identificador, self.id_descarga)

    def test_filtra_por_clase_y_categoria(self):
        consulta = "def push(self, x): self.items.append(x)"
        solo_procedural = self.bib.buscar(consulta, k=5, clase=ClaseMemoria.PROCEDIMENTAL)
        self.assertEqual([r.recuerdo.identificador for r in solo_procedural], [self.id_cola])
        solo_codigo = self.bib.buscar(consulta, k=5, categoria="codigo")
        self.assertEqual({r.recuerdo.identificador for r in solo_codigo}, {self.id_dedup, self.id_descarga})

    def test_el_indice_se_reconstruye_cuando_cambia_la_revision(self):
        self.bib.buscar(DEDUP, k=1)  # construye el índice con 3 recuerdos
        nuevo = self.bib.registrar_episodio("def sumar(a, b):\n    return a + b", categoria="codigo")

        resultados = self.bib.buscar("def sumar(a, b):\n    return a + b", k=1)

        self.assertEqual(resultados[0].recuerdo.identificador, nuevo)

    def test_otra_instancia_ve_las_escrituras_de_la_primera(self):
        self.bib.buscar(DEDUP, k=1)
        with BibliotecaV3(self.ruta) as otra:
            nuevo = otra.registrar_episodio("def multiplicar(a, b):\n    return a * b")
        resultados = self.bib.buscar("def multiplicar(a, b):\n    return a * b", k=1)
        self.assertEqual(resultados[0].recuerdo.identificador, nuevo)

    def test_busqueda_en_biblioteca_vacia_devuelve_lista_vacia(self):
        with tempfile.TemporaryDirectory() as tmp, BibliotecaV3(Path(tmp) / "vacia.sqlite3") as vacia:
            self.assertEqual(vacia.buscar("def f(): pass"), [])

    def test_busqueda_aproximada_coincide_con_la_exacta_en_el_primero(self):
        consulta = "def quitar_repetidos(xs):\n    vistos = set()\n    return [x for x in xs if x not in vistos]"
        aproximada = self.bib.buscar(consulta, k=3)
        exacta = self.bib.buscar(consulta, k=3, exacta=True)
        self.assertEqual(aproximada[0].recuerdo.identificador, exacta[0].recuerdo.identificador)

    def test_los_recuerdos_olvidados_no_se_buscan(self):
        for _ in range(self.bib.EDAD_OLVIDO):
            self.bib.cerrar_generacion()
        self.assertIsNone(self.bib.obtener(self.id_dedup).contenido)
        self.assertEqual(self.bib.buscar(DEDUP, k=3), [])


class TestRefuerzoYGeneraciones(BaseBiblioteca):
    def test_reforzar_sube_relevancia_usos_y_vuelve_inmortal_al_llegar_a_tres(self):
        rec_id = self.bib.registrar_episodio("contenido a reforzar")
        rec = self.bib.reforzar(rec_id, 1.0)
        self.assertEqual((rec.relevancia, rec.usos, rec.inmortal), (2.0, 2, False))
        rec = self.bib.reforzar(rec_id, 1.0)
        self.assertEqual((rec.relevancia, rec.usos, rec.inmortal), (3.0, 3, True))

    def test_reforzar_un_id_inexistente_lanza_keyerror(self):
        with self.assertRaises(KeyError):
            self.bib.reforzar("no-existe")

    def test_cerrar_generacion_decae_resume_y_olvida(self):
        largo = "x" * 200
        rec_id = self.bib.registrar_episodio(largo)
        inmortal = self.bib.registrar_episodio(largo, relevancia=3.0)

        self.bib.cerrar_generacion()
        self.assertEqual(self.bib.obtener(rec_id).relevancia, 0.9)
        self.assertEqual(self.bib.obtener(rec_id).contenido, largo)
        for _ in range(2):
            self.bib.cerrar_generacion()  # edad 3: se resume
        resumido = self.bib.obtener(rec_id)
        self.assertEqual(len(resumido.contenido), 60)
        self.assertTrue(resumido.contenido.endswith("..."))
        self.assertEqual(resumido.nivel, NivelDetalle.RESUMIDO)
        for _ in range(5):
            self.bib.cerrar_generacion()  # edad 8: solo queda la huella
        olvidado = self.bib.obtener(rec_id)
        self.assertIsNone(olvidado.contenido)
        self.assertEqual(olvidado.nivel, NivelDetalle.HUELLA)
        self.assertEqual(olvidado.huella, self.bib.obtener(rec_id).huella)
        # el inmortal no cambia
        self.assertEqual(self.bib.obtener(inmortal).contenido, largo)
        self.assertEqual(self.bib.obtener(inmortal).relevancia, 3.0)
        self.assertEqual(self.bib.generacion, 9)

    def test_reforzar_a_tiempo_salva_un_recuerdo_del_olvido(self):
        rec_id = self.bib.registrar_episodio("importante " * 20)
        for _ in range(4):
            self.bib.cerrar_generacion()
        self.bib.reforzar(rec_id, 2.5)  # relevancia > 3: inmortal
        for _ in range(10):
            self.bib.cerrar_generacion()
        self.assertIsNotNone(self.bib.obtener(rec_id).contenido)

    def test_contar_ciclo_cierra_la_generacion_al_completar_los_ciclos(self):
        cerro = [self.bib.contar_ciclo(3) for _ in range(3)]
        self.assertEqual(cerro, [False, False, True])
        self.assertEqual(self.bib.generacion, 2)
        self.assertEqual(self.bib.ciclos_en_generacion, 0)


class TestRevisionEIndice(BaseBiblioteca):
    def revision(self):
        return self.bib.estado()["revision"]

    def test_reforzar_y_registros_repetidos_no_invalidan_el_indice(self):
        rec_id = self.bib.registrar_episodio(DEDUP, identificador="x")
        self.bib.buscar(DEDUP, k=1)
        antes = self.revision()

        self.bib.reforzar(rec_id, 1.0)
        self.bib.registrar_episodio(DEDUP, identificador="x")  # idempotente: ignorado
        self.bib.contar_ciclo(10)

        self.assertEqual(self.revision(), antes)
        indice = self.bib._indice
        self.bib.buscar(DEDUP, k=1)
        self.assertIs(self.bib._indice, indice)  # no se reconstruyó

    def test_la_busqueda_devuelve_la_relevancia_actual_aunque_no_se_reconstruya_el_indice(self):
        rec_id = self.bib.registrar_episodio(DEDUP)
        self.bib.buscar(DEDUP, k=1)
        self.bib.reforzar(rec_id, 1.0)
        self.assertEqual(self.bib.buscar(DEDUP, k=1)[0].recuerdo.relevancia, 2.0)

    def test_el_olvido_y_el_resumen_si_invalidan_el_indice_pero_el_decaimiento_solo_no(self):
        self.bib.registrar_episodio("corto")
        revision = self.revision()
        self.bib.cerrar_generacion()  # decae la relevancia, el contenido no cambia
        self.assertEqual(self.revision(), revision)
        for _ in range(self.bib.EDAD_OLVIDO):
            self.bib.cerrar_generacion()  # al final se olvida el contenido
        self.assertGreater(self.revision(), revision)


class TestDiarioSQLite(unittest.TestCase):
    def modo(self, ruta):
        con = sqlite3.connect(str(ruta))
        try:
            return con.execute("PRAGMA journal_mode").fetchone()[0].lower()
        finally:
            con.close()

    def test_usa_wal_por_defecto_y_diario_clasico_bajo_onedrive(self):
        with tempfile.TemporaryDirectory() as tmp:
            normal = Path(tmp) / "normal" / "b.sqlite3"
            onedrive = Path(tmp) / "OneDrive" / "Proyectos" / "b.sqlite3"
            BibliotecaV3(normal).cerrar()
            BibliotecaV3(onedrive).cerrar()
            self.assertEqual(self.modo(normal), "wal")
            self.assertEqual(self.modo(onedrive), "delete")

    def test_el_modo_de_diario_se_puede_forzar_y_se_valida(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "b.sqlite3"
            AlmacenSQLite(ruta, modo_diario="delete").configurar_diario()
            self.assertEqual(self.modo(ruta), "delete")
            with self.assertRaises(ValueError):
                AlmacenSQLite(ruta, modo_diario="malo; DROP TABLE x").configurar_diario()


class TestImportacionBibliotecaAntigua(unittest.TestCase):
    def crear_antigua(self, raiz):
        con = sqlite3.connect(str(Path(raiz) / "biblioteca.sqlite3"))
        con.execute("CREATE TABLE episodios (id TEXT PRIMARY KEY, categoria TEXT, concepto TEXT, contenido TEXT, momento TEXT, huella TEXT)")
        con.execute("INSERT INTO episodios VALUES ('rec_a', 'laboratorio_validado', 'exp', '{\"x\": 1}', '2026-01-01', ?)", ("b" * 64,))
        con.execute("INSERT INTO episodios VALUES ('rec_b', 'otro', 'c', 'texto libre', '2026-01-02', 'no-es-hex')")
        con.execute("INSERT INTO episodios VALUES ('rec_c', 'otro', 'c', '   ', '2026-01-03', NULL)")
        con.commit()
        con.close()

    def test_en_raiz_importa_los_episodios_antiguos_una_sola_vez(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.crear_antigua(tmp)

            with BibliotecaV3.en_raiz(tmp) as bib:
                self.assertEqual(bib.estado()["recuerdos"], 2)  # rec_c (vacío) se omite
                a = bib.obtener("rec_a")
                self.assertTrue(a.inmortal)
                self.assertEqual(a.huella, "b" * 64)
                self.assertEqual(a.metadata["origen"], "biblioteca_antigua")
                self.assertEqual(len(bib.obtener("rec_b").huella), 64)  # huella no válida: se recalcula
                self.assertEqual(bib.importar_biblioteca_antigua(tmp), 0)

            with BibliotecaV3.en_raiz(tmp) as bib:
                self.assertEqual(bib.estado()["recuerdos"], 2)
            self.assertTrue((Path(tmp) / "biblioteca.sqlite3").is_file())  # el original no se toca

    def test_sin_biblioteca_antigua_o_con_un_archivo_que_no_lo_es_no_importa_nada(self):
        with tempfile.TemporaryDirectory() as tmp:
            with BibliotecaV3.en_raiz(tmp) as bib:
                self.assertEqual(bib.importar_biblioteca_antigua(tmp), 0)
            (Path(tmp) / "biblioteca.sqlite3").write_bytes(b"esto no es sqlite" * 100)
            with BibliotecaV3.en_raiz(tmp) as bib:
                self.assertEqual(bib.estado()["recuerdos"], 0)


class TestIndiceLSHReal(unittest.TestCase):
    """Con cientos de vectores `_candidatos` filtra de verdad (con pocos, cae a la búsqueda exhaustiva)."""

    @classmethod
    def setUpClass(cls):
        rng = np.random.default_rng(7)
        cls.config = Configuracion()
        matriz = rng.standard_normal((300, cls.config.dimension))
        cls.matriz = (matriz / np.linalg.norm(matriz, axis=1, keepdims=True)).astype(np.float32)
        cls.ids = [f"v{i}" for i in range(300)]
        cls.rng = rng

    def consulta_cercana(self, fila):
        ruido = self.rng.standard_normal(self.config.dimension) * 0.01
        return self.matriz[fila] + ruido

    def test_lsh_encuentra_al_vecino_exacto_sin_recorrer_todo(self):
        indice = IndiceLSH(self.matriz, self.ids, self.config)
        for fila in (0, 17, 123, 299):
            q = self.consulta_cercana(fila)
            candidatos = indice._candidatos(_normalizar(q, self.config.dimension), 1)
            self.assertLess(len(candidatos), 300)  # el índice realmente filtra
            self.assertIn(fila, candidatos)
            self.assertEqual(indice.buscar(q, k=1)[0].identificador, f"v{fila}")
            self.assertEqual(indice.buscar(q, k=1, exacta=True)[0].identificador, f"v{fila}")

    def test_max_candidatos_se_respeta_y_conserva_a_los_que_mas_colisionan(self):
        config = Configuracion(max_candidatos=5, bits=2, tablas=8)  # pocas cubetas: muchísimas colisiones
        indice = IndiceLSH(self.matriz, self.ids, config)
        q = self.consulta_cercana(42)

        candidatos = indice._candidatos(_normalizar(q, config.dimension), 1)

        self.assertLessEqual(len(candidatos), 5)
        self.assertIn(42, candidatos)  # colisiona en todas las tablas: sobrevive al recorte
        self.assertEqual(indice.buscar(q, k=1)[0].identificador, "v42")


class TestComponentes(unittest.TestCase):
    def test_embeddings_son_deterministas_y_normalizados(self):
        enc = EmbeddingsHibridos().ajustar([DEDUP, DESCARGA, COLA])
        a, b = enc.transformar(DEDUP), enc.transformar(DEDUP)
        np.testing.assert_array_equal(a, b)
        self.assertAlmostEqual(float(np.linalg.norm(a)), 1.0, places=5)

    def test_estado_de_embeddings_invalido_lanza_error_de_integridad(self):
        with self.assertRaises(ErrorIntegridad):
            EmbeddingsHibridos.deserializar('{"configuracion": {}}')
        enc = EmbeddingsHibridos().ajustar([DEDUP, DESCARGA])
        copia = EmbeddingsHibridos.deserializar(enc.serializar())
        self.assertEqual(copia.documentos, 2)

    def test_indice_lsh_encuentra_el_vector_exacto_y_deduplica(self):
        config = Configuracion()
        enc = EmbeddingsHibridos(config).ajustar([DEDUP, DESCARGA, COLA])
        vectores = np.vstack([enc.transformar(c) for c in (DEDUP, DESCARGA, COLA, DEDUP)])
        indice = IndiceLSH(vectores, ["a", "b", "c", "a_copia"], config)

        resultados = indice.buscar(enc.transformar(DEDUP), k=4)

        self.assertIn(resultados[0].identificador, ("a", "a_copia"))
        self.assertAlmostEqual(resultados[0].similitud, 1.0, places=4)
        self.assertEqual(sum(1 for r in resultados if r.identificador in ("a", "a_copia")), 1)  # copia deduplicada


if __name__ == "__main__":
    unittest.main()
