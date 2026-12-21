"""Contrato del gimnasio sintético: resultados de la versión rápida original."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ejercicios as e  # noqa: E402


class TestSintetico(unittest.TestCase):
    def test_contar_palabras_h(self):
        self.assertEqual(e.contar_palabras_h(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 1)
        self.assertEqual(e.contar_palabras_h(*('\x00',)), 1)
        self.assertEqual(e.contar_palabras_h(*('_flbk4gf',)), 1)
        self.assertEqual(e.contar_palabras_h(*('swrb97wg1tqk3p39d5o5jhe',)), 1)
        self.assertEqual(e.contar_palabras_h(*("'",)), 1)
        self.assertEqual(e.contar_palabras_h(*('lrw60_dh7ri49h7q_hcnf',)), 1)

    def test_contar_subcadenas(self):
        self.assertEqual(e.contar_subcadenas(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), 0)
        self.assertEqual(e.contar_subcadenas(*(' ', 'gf_')), 0)
        self.assertEqual(e.contar_subcadenas(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), 0)
        self.assertEqual(e.contar_subcadenas(*(' ', 'i54')), 0)
        self.assertEqual(e.contar_subcadenas(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), 0)
        self.assertEqual(e.contar_subcadenas(*('a', 'aba')), 0)

    def test_contar_ocurrencias_palabra(self):
        self.assertEqual(e.contar_ocurrencias_palabra(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), 0)
        self.assertEqual(e.contar_ocurrencias_palabra(*(' ', 'gf_')), 0)
        self.assertEqual(e.contar_ocurrencias_palabra(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), 0)
        self.assertEqual(e.contar_ocurrencias_palabra(*(' ', 'i54')), 0)
        self.assertEqual(e.contar_ocurrencias_palabra(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), 0)
        self.assertEqual(e.contar_ocurrencias_palabra(*('a', 'aba')), 0)

    def test_frecuencia_caracteres(self):
        self.assertEqual(e.frecuencia_caracteres(*([-147],)), {-147: 1})
        self.assertEqual(e.frecuencia_caracteres(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), {'b': 2, '0': 2, 'd': 2, 'n': 1, 'a': 2, '-': 1, 'y': 3, 's': 1, 'r': 1, '1': 1, '6': 2, 't': 2, '7': 2, 'j': 1, 'z': 3, '8': 1, 'c': 4, '5': 1, 'l': 1, 'k': 1, 'h': 1, '9': 1, 'm': 1, 'g': 1})
        self.assertEqual(e.frecuencia_caracteres(*('\x00',)), {'\x00': 1})
        self.assertEqual(e.frecuencia_caracteres(*('_flbk4gf',)), {'_': 1, 'f': 2, 'l': 1, 'b': 1, 'k': 1, '4': 1, 'g': 1})
        self.assertEqual(e.frecuencia_caracteres(*([1000000],)), {1000000: 1})
        self.assertEqual(e.frecuencia_caracteres(*('swrb97wg1tqk3p39d5o5jhe',)), {'s': 1, 'w': 2, 'r': 1, 'b': 1, '9': 2, '7': 1, 'g': 1, '1': 1, 't': 1, 'q': 1, 'k': 1, '3': 2, 'p': 1, 'd': 1, '5': 2, 'o': 1, 'j': 1, 'h': 1, 'e': 1})

    def test_frecuencia_palabras(self):
        self.assertEqual(e.frecuencia_palabras(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), {'b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc': 1})
        self.assertEqual(e.frecuencia_palabras(*('\x00',)), {'\x00': 1})
        self.assertEqual(e.frecuencia_palabras(*('_flbk4gf',)), {'_flbk4gf': 1})
        self.assertEqual(e.frecuencia_palabras(*('swrb97wg1tqk3p39d5o5jhe',)), {'swrb97wg1tqk3p39d5o5jhe': 1})
        self.assertEqual(e.frecuencia_palabras(*("'",)), {"'": 1})
        self.assertEqual(e.frecuencia_palabras(*('lrw60_dh7ri49h7q_hcnf',)), {'lrw60_dh7ri49h7q_hcnf': 1})

    def test_caracter_mas_frecuente(self):
        self.assertEqual(e.caracter_mas_frecuente(*([-147],)), -147)
        self.assertEqual(e.caracter_mas_frecuente(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'c')
        self.assertEqual(e.caracter_mas_frecuente(*('\x00',)), '\x00')
        self.assertEqual(e.caracter_mas_frecuente(*('_flbk4gf',)), 'f')
        self.assertEqual(e.caracter_mas_frecuente(*([1000000],)), 1000000)
        self.assertEqual(e.caracter_mas_frecuente(*('swrb97wg1tqk3p39d5o5jhe',)), '3')

    def test_caracter_menos_frecuente(self):
        self.assertEqual(e.caracter_menos_frecuente(*([-147],)), -147)
        self.assertEqual(e.caracter_menos_frecuente(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), '-')
        self.assertEqual(e.caracter_menos_frecuente(*('\x00',)), '\x00')
        self.assertEqual(e.caracter_menos_frecuente(*('_flbk4gf',)), '4')
        self.assertEqual(e.caracter_menos_frecuente(*([1000000],)), 1000000)
        self.assertEqual(e.caracter_menos_frecuente(*('swrb97wg1tqk3p39d5o5jhe',)), '1')

    def test_palabra_mas_frecuente(self):
        self.assertEqual(e.palabra_mas_frecuente(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc')
        self.assertEqual(e.palabra_mas_frecuente(*('\x00',)), '\x00')
        self.assertEqual(e.palabra_mas_frecuente(*('_flbk4gf',)), '_flbk4gf')
        self.assertEqual(e.palabra_mas_frecuente(*('swrb97wg1tqk3p39d5o5jhe',)), 'swrb97wg1tqk3p39d5o5jhe')
        self.assertEqual(e.palabra_mas_frecuente(*("'",)), "'")
        self.assertEqual(e.palabra_mas_frecuente(*('lrw60_dh7ri49h7q_hcnf',)), 'lrw60_dh7ri49h7q_hcnf')

    def test_agrupar_anagramas_h(self):
        self.assertEqual(e.agrupar_anagramas_h(*([''],)), [['']])
        self.assertEqual(e.agrupar_anagramas_h(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), [['b8e8dgtu94d9ukk'], [' '], ['\r\n'], ['aba'], ['!@#$%^&*()_+{}[]|:;<>?,./~`'], ['fkbnnj169rnowz_7c44n'], ['0rd8'], ['\t'], ['"'], ['5ui9bhy9tm2k4u4ml1pb4_tetb'], ['d_8nmy8h'], ['cevqxqjhgst6fkwf-5'], ['rnc926gynm'], ['-1'], ['wcet594znw'], ['0'], ['jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3']])
        self.assertEqual(e.agrupar_anagramas_h(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), [['!@#$%^&*()_+{}[]|:;<>?,./~`'], ['\t'], ['\\'], ['so5lbu0plpsn7qk0lixnp38m-pt'], ['7wvzp6epjhccwf09azh3v9ak773sp'], ['0'], ['xy5bbrsz01k5p2s-iazrw209s'], ['ozqiyecdbno3gft'], ['5jnczyzht-em'], ['-1'], ['3amnkj_en41ojx5']])
        self.assertEqual(e.agrupar_anagramas_h(*(['oyc1dfqib0laro9pq2'],)), [['oyc1dfqib0laro9pq2']])
        self.assertEqual(e.agrupar_anagramas_h(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), [['dukhokyfjj8qfh__hv_2pur3j8kt5-lf'], ['kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i'], [' '], ['k4cm7q26gh0ejs7b-8tf4wdxek'], ['\r\n']])
        self.assertEqual(e.agrupar_anagramas_h(*(['x15frtuw9zab', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2', 'aba', '你好世界', 'ffocn5sikrwinicmsps_s_4tb_hiu0'],)), [['x15frtuw9zab'], ['m1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n'], ['pw00lif4yzrywqs3a3gb2ifyfser3jfeh'], ['2'], ['aba'], ['你好世界'], ['ffocn5sikrwinicmsps_s_4tb_hiu0']])

    def test_es_rotacion(self):
        self.assertEqual(e.es_rotacion(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), False)
        self.assertEqual(e.es_rotacion(*(' ', 'gf_')), False)
        self.assertEqual(e.es_rotacion(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), False)
        self.assertEqual(e.es_rotacion(*(' ', 'i54')), False)
        self.assertEqual(e.es_rotacion(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), False)
        self.assertEqual(e.es_rotacion(*('a', 'aba')), False)

    def test_es_pangrama(self):
        self.assertEqual(e.es_pangrama(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), False)
        self.assertEqual(e.es_pangrama(*('\x00',)), False)
        self.assertEqual(e.es_pangrama(*('_flbk4gf',)), False)
        self.assertEqual(e.es_pangrama(*('swrb97wg1tqk3p39d5o5jhe',)), False)
        self.assertEqual(e.es_pangrama(*("'",)), False)
        self.assertEqual(e.es_pangrama(*('lrw60_dh7ri49h7q_hcnf',)), False)

    def test_primer_caracter_no_repetido(self):
        self.assertEqual(e.primer_caracter_no_repetido(*([-147],)), -147)
        self.assertEqual(e.primer_caracter_no_repetido(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'n')
        self.assertEqual(e.primer_caracter_no_repetido(*('\x00',)), '\x00')
        self.assertEqual(e.primer_caracter_no_repetido(*('_flbk4gf',)), '_')
        self.assertEqual(e.primer_caracter_no_repetido(*([1000000],)), 1000000)
        self.assertEqual(e.primer_caracter_no_repetido(*('swrb97wg1tqk3p39d5o5jhe',)), 's')

    def test_longitud_ultima_palabra(self):
        self.assertEqual(e.longitud_ultima_palabra(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 38)
        self.assertEqual(e.longitud_ultima_palabra(*('\x00',)), 1)
        self.assertEqual(e.longitud_ultima_palabra(*('_flbk4gf',)), 8)
        self.assertEqual(e.longitud_ultima_palabra(*('swrb97wg1tqk3p39d5o5jhe',)), 23)
        self.assertEqual(e.longitud_ultima_palabra(*("'",)), 1)
        self.assertEqual(e.longitud_ultima_palabra(*('lrw60_dh7ri49h7q_hcnf',)), 21)

    def test_palabras_con_prefijo(self):
        self.assertEqual(e.palabras_con_prefijo(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), [])
        self.assertEqual(e.palabras_con_prefijo(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), [])
        self.assertEqual(e.palabras_con_prefijo(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), [])
        self.assertEqual(e.palabras_con_prefijo(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), [])
        self.assertEqual(e.palabras_con_prefijo(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), [])
        self.assertEqual(e.palabras_con_prefijo(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), [])

    def test_palabras_unicas_h(self):
        self.assertEqual(e.palabras_unicas_h(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), ['b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc'])
        self.assertEqual(e.palabras_unicas_h(*('\x00',)), ['\x00'])
        self.assertEqual(e.palabras_unicas_h(*('_flbk4gf',)), ['_flbk4gf'])
        self.assertEqual(e.palabras_unicas_h(*('swrb97wg1tqk3p39d5o5jhe',)), ['swrb97wg1tqk3p39d5o5jhe'])
        self.assertEqual(e.palabras_unicas_h(*("'",)), ["'"])
        self.assertEqual(e.palabras_unicas_h(*('lrw60_dh7ri49h7q_hcnf',)), ['lrw60_dh7ri49h7q_hcnf'])

    def test_quitar_duplicados(self):
        self.assertEqual(e.quitar_duplicados(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'b0dna-ysr16t7jz8c5lkh9mg')
        self.assertEqual(e.quitar_duplicados(*('\x00',)), '\x00')
        self.assertEqual(e.quitar_duplicados(*('_flbk4gf',)), '_flbk4g')
        self.assertEqual(e.quitar_duplicados(*('swrb97wg1tqk3p39d5o5jhe',)), 'swrb97g1tqk3pd5ojhe')
        self.assertEqual(e.quitar_duplicados(*("'",)), "'")
        self.assertEqual(e.quitar_duplicados(*('lrw60_dh7ri49h7q_hcnf',)), 'lrw60_dh7i49qcnf')

    def test_eliminar_caracteres(self):
        self.assertEqual(e.eliminar_caracteres(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), 'b0dna-aysrd16t7jz8cztb5cl6kyh7zcm0ygc')
        self.assertEqual(e.eliminar_caracteres(*(' ', 'gf_')), ' ')
        self.assertEqual(e.eliminar_caracteres(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), 'v')
        self.assertEqual(e.eliminar_caracteres(*(' ', 'i54')), ' ')
        self.assertEqual(e.eliminar_caracteres(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), '0')
        self.assertEqual(e.eliminar_caracteres(*('a', 'aba')), '')

    def test_diferencia_letras(self):
        self.assertEqual(e.diferencia_letras(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), 'abcdghjklmnrstyz')
        self.assertEqual(e.diferencia_letras(*(' ', 'gf_')), '')
        self.assertEqual(e.diferencia_letras(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), 'v')
        self.assertEqual(e.diferencia_letras(*(' ', 'i54')), '')
        self.assertEqual(e.diferencia_letras(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), '')
        self.assertEqual(e.diferencia_letras(*('a', 'aba')), '')

    def test_normalizar_espacios(self):
        self.assertEqual(e.normalizar_espacios(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc')
        self.assertEqual(e.normalizar_espacios(*('\x00',)), '\x00')
        self.assertEqual(e.normalizar_espacios(*('_flbk4gf',)), '_flbk4gf')
        self.assertEqual(e.normalizar_espacios(*('swrb97wg1tqk3p39d5o5jhe',)), 'swrb97wg1tqk3p39d5o5jhe')
        self.assertEqual(e.normalizar_espacios(*("'",)), "'")
        self.assertEqual(e.normalizar_espacios(*('lrw60_dh7ri49h7q_hcnf',)), 'lrw60_dh7ri49h7q_hcnf')

    def test_siglas(self):
        self.assertEqual(e.siglas(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'B')
        self.assertEqual(e.siglas(*('\x00',)), '\x00')
        self.assertEqual(e.siglas(*('_flbk4gf',)), '_')
        self.assertEqual(e.siglas(*('swrb97wg1tqk3p39d5o5jhe',)), 'S')
        self.assertEqual(e.siglas(*("'",)), "'")
        self.assertEqual(e.siglas(*('lrw60_dh7ri49h7q_hcnf',)), 'L')

    def test_invertir_orden_palabras(self):
        self.assertEqual(e.invertir_orden_palabras(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc')
        self.assertEqual(e.invertir_orden_palabras(*('\x00',)), '\x00')
        self.assertEqual(e.invertir_orden_palabras(*('_flbk4gf',)), '_flbk4gf')
        self.assertEqual(e.invertir_orden_palabras(*('swrb97wg1tqk3p39d5o5jhe',)), 'swrb97wg1tqk3p39d5o5jhe')
        self.assertEqual(e.invertir_orden_palabras(*("'",)), "'")
        self.assertEqual(e.invertir_orden_palabras(*('lrw60_dh7ri49h7q_hcnf',)), 'lrw60_dh7ri49h7q_hcnf')

    def test_capitalizar_palabras(self):
        self.assertEqual(e.capitalizar_palabras(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'B0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc')
        self.assertEqual(e.capitalizar_palabras(*('\x00',)), '\x00')
        self.assertEqual(e.capitalizar_palabras(*('_flbk4gf',)), '_flbk4gf')
        self.assertEqual(e.capitalizar_palabras(*('swrb97wg1tqk3p39d5o5jhe',)), 'Swrb97wg1tqk3p39d5o5jhe')
        self.assertEqual(e.capitalizar_palabras(*("'",)), "'")
        self.assertEqual(e.capitalizar_palabras(*('lrw60_dh7ri49h7q_hcnf',)), 'Lrw60_dh7ri49h7q_hcnf')

    def test_prefijo_valores(self):
        self.assertEqual(e.prefijo_valores(*([-147],)), [-147])
        self.assertEqual(e.prefijo_valores(*([-79037],)), [-79037])
        self.assertEqual(e.prefijo_valores(*([49383],)), [49383])
        self.assertEqual(e.prefijo_valores(*([85629],)), [85629])
        self.assertEqual(e.prefijo_valores(*([59],)), [59])
        self.assertEqual(e.prefijo_valores(*([57],)), [57])

    def test_sublista_maxima(self):
        self.assertEqual(e.sublista_maxima(*([-147],)), 0)
        self.assertEqual(e.sublista_maxima(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4293985537)
        self.assertEqual(e.sublista_maxima(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036856101341)
        self.assertEqual(e.sublista_maxima(*([-79037],)), 0)
        self.assertEqual(e.sublista_maxima(*([49383],)), 49383)
        self.assertEqual(e.sublista_maxima(*([85629],)), 85629)

    def test_diferencias_pares(self):
        self.assertEqual(e.diferencias_pares(*([-147],)), 0)
        self.assertEqual(e.diferencias_pares(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 172)
        self.assertEqual(e.diferencias_pares(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 157)
        self.assertEqual(e.diferencias_pares(*([-79037],)), 0)
        self.assertEqual(e.diferencias_pares(*([49383],)), 0)
        self.assertEqual(e.diferencias_pares(*([85629],)), 0)

    def test_union_ord(self):
        self.assertEqual(e.union_ord(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-23208, -30910, -1, 38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 85157, -132, -2, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67])
        self.assertEqual(e.union_ord(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-116, -60989, 127, -73828, 0, 79, -128, 149, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692])
        self.assertEqual(e.union_ord(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, -2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 1000000, -134, -27, -65, -1000000, 47, -14547, 9223372036854775807, -2, -1])
        self.assertEqual(e.union_ord(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840, 85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])
        self.assertEqual(e.union_ord(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [-2, 100, 6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 25567, -91277, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 46, 57, -2147483648, 144])
        self.assertEqual(e.union_ord(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-2147483648, -11386, -127, 23934, 17638, -131, 0, 73, 91159, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834])

    def test_rangos_consecutivos(self):
        self.assertEqual(e.rangos_consecutivos(*([-147],)), ['-147'])
        self.assertEqual(e.rangos_consecutivos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), ['-9223372036854775808', '-2147483648', '-1000000', '-38614', '-36554', '-32768', '-6518', '-135', '-128', '-125--124', '-83', '-78', '-20', '-2', '24', '40', '44', '62', '57253', '2147483647'])
        self.assertEqual(e.rangos_consecutivos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), ['-9223372036854775808', '-32918', '-128', '-101', '-83', '-64', '-60', '-54', '-28', '-2', '14', '39-40', '57', '59', '88', '95', '120', '150', '42490', '52060', '86516', '86684', '90561', '1000000', '9223372036854775807'])
        self.assertEqual(e.rangos_consecutivos(*([-79037],)), ['-79037'])
        self.assertEqual(e.rangos_consecutivos(*([49383],)), ['49383'])
        self.assertEqual(e.rangos_consecutivos(*([85629],)), ['85629'])

    def test_mayor_sublistado(self):
        self.assertEqual(e.mayor_sublistado(*([-147],)), 0)
        self.assertEqual(e.mayor_sublistado(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4293985537)
        self.assertEqual(e.mayor_sublistado(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036856101341)
        self.assertEqual(e.mayor_sublistado(*([-79037],)), 0)
        self.assertEqual(e.mayor_sublistado(*([49383],)), 49383)
        self.assertEqual(e.mayor_sublistado(*([85629],)), 85629)

    def test_prefijo_sumas(self):
        self.assertEqual(e.prefijo_sumas(*([-147],)), [0, -147])
        self.assertEqual(e.prefijo_sumas(*([-79037],)), [0, -79037])
        self.assertEqual(e.prefijo_sumas(*([49383],)), [0, 49383])
        self.assertEqual(e.prefijo_sumas(*([85629],)), [0, 85629])
        self.assertEqual(e.prefijo_sumas(*([59],)), [0, 59])
        self.assertEqual(e.prefijo_sumas(*([57],)), [0, 57])

    def test_contar_duplicados(self):
        self.assertEqual(e.contar_duplicados(*([-147],)), 0)
        self.assertEqual(e.contar_duplicados(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.contar_duplicados(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.contar_duplicados(*([-79037],)), 0)
        self.assertEqual(e.contar_duplicados(*([49383],)), 0)
        self.assertEqual(e.contar_duplicados(*([85629],)), 0)

    def test_valor_mas_común(self):
        self.assertEqual(e.valor_mas_común(*([-147],)), -147)
        self.assertEqual(e.valor_mas_común(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.valor_mas_común(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.valor_mas_común(*([-79037],)), -79037)
        self.assertEqual(e.valor_mas_común(*([49383],)), 49383)
        self.assertEqual(e.valor_mas_común(*([85629],)), 85629)

    def test_valores_duplicados(self):
        self.assertEqual(e.valores_duplicados(*([-147],)), [])
        self.assertEqual(e.valores_duplicados(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2, -2147483648, 2147483647])
        self.assertEqual(e.valores_duplicados(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [9223372036854775807])
        self.assertEqual(e.valores_duplicados(*([-79037],)), [])
        self.assertEqual(e.valores_duplicados(*([49383],)), [])
        self.assertEqual(e.valores_duplicados(*([85629],)), [])

    def test_k_unicos_mayores(self):
        self.assertEqual(e.k_unicos_mayores(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 28)), [1000000, 54012, 39628, 145, 42, 16, 5, 1, -2, -7, -128, -27454, -55168, -61131, -81716, -89538, -2147483648])
        self.assertEqual(e.k_unicos_mayores(*([32767, 69, 25721, -2147483648, -6, 27, -32768, 48904, 92, 89, -97, -9223372036854775808, -79, 54145, 127, -24070, -2147483648, 138, -22987, 110, -26853, 9223372036854775807, 23, 14, -107, 54463, -89, -32590, -136, -128, 74745, 127, 72, -81913, -20004, 32767, -42434, 1, -141], 19)), [9223372036854775807, 74745, 54463, 54145, 48904, 32767, 25721, 138, 127, 110, 92, 89, 72, 69, 27, 23, 14, 1, -6])
        self.assertEqual(e.k_unicos_mayores(*([63218, -76, -26, 109, 81232, -14410, -32768, 78, 1, 99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], -9223372036854775808)), [])
        self.assertEqual(e.k_unicos_mayores(*([24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647, 2, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120], 52060)), [9223372036854775807, 2147483647, 1000000, 90561, 86684, 57253, 42490, 150, 120, 95, 62, 59, 40, 39, 24, 14, 2, -2, -20, -28, -60, -64, -78, -83, -125, -128, -135, -6518, -36554, -38614, -1000000, -2147483648, -9223372036854775808])
        self.assertEqual(e.k_unicos_mayores(*([-9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76, -10186, 62033, -150, 27, 68068, -32768, -1000000, 75, -9223372036854775808, -128, 19, 69996, -23, 51042, 47750, 90, -140, 2147483647, 32767, -25, -43, -128, -128, -1, 38, 96014, -83415, -134, -2147483648, 26, -10, -95365], 7888)), [2147483647, 96014, 69996, 68068, 62033, 51042, 47750, 47164, 32767, 90, 76, 75, 38, 27, 26, 19, 1, -1, -10, -23, -25, -43, -76, -128, -134, -140, -150, -10186, -32768, -47287, -83415, -95365, -1000000, -2147483648, -9223372036854775808])
        self.assertEqual(e.k_unicos_mayores(*([2147483647, -119, -36196, -61, -128, 9, -146, 71571, -2147483648, -56, 71053, 9223372036854775807, -141, 72, -4, -79037, 92432, 21, 85629, 59, 37448, 1, 114], 2147483647)), [9223372036854775807, 2147483647, 92432, 85629, 71571, 71053, 37448, 114, 72, 59, 21, 9, 1, -4, -56, -61, -119, -128, -141, -146, -36196, -79037, -2147483648])

    def test_valor_mas_frecuente_top(self):
        self.assertEqual(e.valor_mas_frecuente_top(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 28)), 0)
        self.assertEqual(e.valor_mas_frecuente_top(*([32767, 69, 25721, -2147483648, -6, 27, -32768, 48904, 92, 89, -97, -9223372036854775808, -79, 54145, 127, -24070, -2147483648, 138, -22987, 110, -26853, 9223372036854775807, 23, 14, -107, 54463, -89, -32590, -136, -128, 74745, 127, 72, -81913, -20004, 32767, -42434, 1, -141], 19)), -79)
        self.assertEqual(e.valor_mas_frecuente_top(*([63218, -76, -26, 109, 81232, -14410, -32768, 78, 1, 99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], -9223372036854775808)), 0)
        self.assertEqual(e.valor_mas_frecuente_top(*([24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647, 2, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120], 52060)), 0)
        self.assertEqual(e.valor_mas_frecuente_top(*([-9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76, -10186, 62033, -150, 27, 68068, -32768, -1000000, 75, -9223372036854775808, -128, 19, 69996, -23, 51042, 47750, 90, -140, 2147483647, 32767, -25, -43, -128, -128, -1, 38, 96014, -83415, -134, -2147483648, 26, -10, -95365], 7888)), 0)
        self.assertEqual(e.valor_mas_frecuente_top(*([2147483647, -119, -36196, -61, -128, 9, -146, 71571, -2147483648, -56, 71053, 9223372036854775807, -141, 72, -4, -79037, 92432, 21, 85629, 59, 37448, 1, 114], 2147483647)), 0)

    def test_k_valores_con_frecuencia_top(self):
        self.assertEqual(e.k_valores_con_frecuencia_top(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 28)), [-2, -2147483648, -89538, -81716, -61131, -55168, -27454, -128, -7, 1, 5, 16, 42, 145, 39628, 54012, 1000000])
        self.assertEqual(e.k_valores_con_frecuencia_top(*([32767, 69, 25721, -2147483648, -6, 27, -32768, 48904, 92, 89, -97, -9223372036854775808, -79, 54145, 127, -24070, -2147483648, 138, -22987, 110, -26853, 9223372036854775807, 23, 14, -107, 54463, -89, -32590, -136, -128, 74745, 127, 72, -81913, -20004, 32767, -42434, 1, -141], 19)), [-2147483648, 127, 32767, -9223372036854775808, -81913, -42434, -32768, -32590, -26853, -24070, -22987, -20004, -141, -136, -128, -107, -97, -89, -79])
        self.assertEqual(e.k_valores_con_frecuencia_top(*([63218, -76, -26, 109, 81232, -14410, -32768, 78, 1, 99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], -9223372036854775808)), [])
        self.assertEqual(e.k_valores_con_frecuencia_top(*([24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647, 2, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120], 52060)), [-2147483648, -2, 40, 2147483647, -9223372036854775808, -1000000, -38614, -36554, -6518, -135, -128, -125, -83, -78, -64, -60, -28, -20, 2, 14, 24, 39, 59, 62, 95, 120, 150, 42490, 57253, 86684, 90561, 1000000, 9223372036854775807])
        self.assertEqual(e.k_valores_con_frecuencia_top(*([-9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76, -10186, 62033, -150, 27, 68068, -32768, -1000000, 75, -9223372036854775808, -128, 19, 69996, -23, 51042, 47750, 90, -140, 2147483647, 32767, -25, -43, -128, -128, -1, 38, 96014, -83415, -134, -2147483648, 26, -10, -95365], 7888)), [-128, -9223372036854775808, -1, -2147483648, -1000000, -95365, -83415, -47287, -32768, -10186, -150, -140, -134, -76, -43, -25, -23, -10, 1, 19, 26, 27, 38, 75, 76, 90, 32767, 47164, 47750, 51042, 62033, 68068, 69996, 96014, 2147483647])
        self.assertEqual(e.k_valores_con_frecuencia_top(*([2147483647, -119, -36196, -61, -128, 9, -146, 71571, -2147483648, -56, 71053, 9223372036854775807, -141, 72, -4, -79037, 92432, 21, 85629, 59, 37448, 1, 114], 2147483647)), [-2147483648, -79037, -36196, -146, -141, -128, -119, -61, -56, -4, 1, 9, 21, 59, 72, 114, 37448, 71053, 71571, 85629, 92432, 2147483647, 9223372036854775807])

    def test_k_mayores_distintos(self):
        self.assertEqual(e.k_mayores_distintos(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 28)), [-2147483648, -89538, -81716, -61131, -55168, -27454, -128, -7, -2, 1, 5, 16, 42, 145, 39628, 54012, 1000000])
        self.assertEqual(e.k_mayores_distintos(*([32767, 69, 25721, -2147483648, -6, 27, -32768, 48904, 92, 89, -97, -9223372036854775808, -79, 54145, 127, -24070, -2147483648, 138, -22987, 110, -26853, 9223372036854775807, 23, 14, -107, 54463, -89, -32590, -136, -128, 74745, 127, 72, -81913, -20004, 32767, -42434, 1, -141], 19)), [-6, 1, 14, 23, 27, 69, 72, 89, 92, 110, 127, 138, 25721, 32767, 48904, 54145, 54463, 74745, 9223372036854775807])
        self.assertEqual(e.k_mayores_distintos(*([63218, -76, -26, 109, 81232, -14410, -32768, 78, 1, 99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], -9223372036854775808)), [])
        self.assertEqual(e.k_mayores_distintos(*([24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647, 2, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120], 52060)), [-9223372036854775808, -2147483648, -1000000, -38614, -36554, -6518, -135, -128, -125, -83, -78, -64, -60, -28, -20, -2, 2, 14, 24, 39, 40, 59, 62, 95, 120, 150, 42490, 57253, 86684, 90561, 1000000, 2147483647, 9223372036854775807])
        self.assertEqual(e.k_mayores_distintos(*([-9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76, -10186, 62033, -150, 27, 68068, -32768, -1000000, 75, -9223372036854775808, -128, 19, 69996, -23, 51042, 47750, 90, -140, 2147483647, 32767, -25, -43, -128, -128, -1, 38, 96014, -83415, -134, -2147483648, 26, -10, -95365], 7888)), [-9223372036854775808, -2147483648, -1000000, -95365, -83415, -47287, -32768, -10186, -150, -140, -134, -128, -76, -43, -25, -23, -10, -1, 1, 19, 26, 27, 38, 75, 76, 90, 32767, 47164, 47750, 51042, 62033, 68068, 69996, 96014, 2147483647])
        self.assertEqual(e.k_mayores_distintos(*([2147483647, -119, -36196, -61, -128, 9, -146, 71571, -2147483648, -56, 71053, 9223372036854775807, -141, 72, -4, -79037, 92432, 21, 85629, 59, 37448, 1, 114], 2147483647)), [-2147483648, -79037, -36196, -146, -141, -128, -119, -61, -56, -4, 1, 9, 21, 59, 72, 114, 37448, 71053, 71571, 85629, 92432, 2147483647, 9223372036854775807])

    def test_k_mayores_distintas_len(self):
        self.assertEqual(e.k_mayores_distintas_len(*(['sokqqo_mj9evw_6yygpab4vdxi', 'p8bjwn0a98zd625gy26k92m', '\r\n', '"', 's29i71', 'a', 'c', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'x', 'jg7vjja06a', '4h1mzfa0uynhl9ux9grvpjazuks15bd9t', 'lerx909-07z5bh64_e3_un7', 'wtlddwa', '   ', 'erzbo-', 'aexe1vffhjaxwto6jnf66ggeugw', '\r\n'], 20271)), ['4h1mzfa0uynhl9ux9grvpjazuks15bd9t', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aexe1vffhjaxwto6jnf66ggeugw', 'sokqqo_mj9evw_6yygpab4vdxi', 'lerx909-07z5bh64_e3_un7', 'p8bjwn0a98zd625gy26k92m', 'jg7vjja06a', 'wtlddwa', 'erzbo-', 's29i71', '你好世界', '   ', '\r\n', '\r\n', '"', 'a', 'c', 'x'])
        self.assertEqual(e.k_mayores_distintas_len(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'], -11)), [])
        self.assertEqual(e.k_mayores_distintas_len(*(['sivog1full51fe9ed', '\\', 'vixej3pvnwob0qp9tep3895', 'rqja4ai3u-c8kz8', 'b4_tetbwex8-zz9l5ncevqx', 'qbwasnrcd6cs-rnc', '6gynmls'], -1)), [])
        self.assertEqual(e.k_mayores_distintas_len(*(['vode_kl1xo7t39mcwfpd5fvntkh2-gs9sjkpzcd', '\n', 'áéíóúñÁÉÍÓÚÑüÜ', 'qd6w_aigz_ujmrntoawpe9v', 'jfjt08_hcexmd94tbebp4d', '14z6n5q5qwvqe891bx', '111', '-1'], -71)), [])
        self.assertEqual(e.k_mayores_distintas_len(*([], 88)), [])
        self.assertEqual(e.k_mayores_distintas_len(*(['pk2ecingghfjf9qyowywgftdx0q_v', 'io2', 'tar', 'b10hqbvopa1xl1iquue-y3i3', 'wpxj7ymqr__', 'áéíóúñÁÉÍÓÚÑüÜ', '\n', 'zi4qdkr7vcsckau7w5327kt6', '\\', 'flkmyx3ddqv'], 38)), ['pk2ecingghfjf9qyowywgftdx0q_v', 'b10hqbvopa1xl1iquue-y3i3', 'zi4qdkr7vcsckau7w5327kt6', 'áéíóúñÁÉÍÓÚÑüÜ', 'flkmyx3ddqv', 'wpxj7ymqr__', 'io2', 'tar', '\n', '\\'])

    def test_k_mayor_freq_palabras(self):
        self.assertEqual(e.k_mayor_freq_palabras(*(['sokqqo_mj9evw_6yygpab4vdxi', 'p8bjwn0a98zd625gy26k92m', '\r\n', '"', 's29i71', 'a', 'c', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'x', 'jg7vjja06a', '4h1mzfa0uynhl9ux9grvpjazuks15bd9t', 'lerx909-07z5bh64_e3_un7', 'wtlddwa', '   ', 'erzbo-', 'aexe1vffhjaxwto6jnf66ggeugw', '\r\n'], 20271)), ['\r\n', '   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '"', '4h1mzfa0uynhl9ux9grvpjazuks15bd9t', 'a', 'aexe1vffhjaxwto6jnf66ggeugw', 'c', 'erzbo-', 'jg7vjja06a', 'lerx909-07z5bh64_e3_un7', 'p8bjwn0a98zd625gy26k92m', 's29i71', 'sokqqo_mj9evw_6yygpab4vdxi', 'wtlddwa', 'x', '你好世界'])
        self.assertEqual(e.k_mayor_freq_palabras(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'], -11)), [])
        self.assertEqual(e.k_mayor_freq_palabras(*(['sivog1full51fe9ed', '\\', 'vixej3pvnwob0qp9tep3895', 'rqja4ai3u-c8kz8', 'b4_tetbwex8-zz9l5ncevqx', 'qbwasnrcd6cs-rnc', '6gynmls'], -1)), [])
        self.assertEqual(e.k_mayor_freq_palabras(*(['vode_kl1xo7t39mcwfpd5fvntkh2-gs9sjkpzcd', '\n', 'áéíóúñÁÉÍÓÚÑüÜ', 'qd6w_aigz_ujmrntoawpe9v', 'jfjt08_hcexmd94tbebp4d', '14z6n5q5qwvqe891bx', '111', '-1'], -71)), [])
        self.assertEqual(e.k_mayor_freq_palabras(*([], 88)), [])
        self.assertEqual(e.k_mayor_freq_palabras(*(['pk2ecingghfjf9qyowywgftdx0q_v', 'io2', 'tar', 'b10hqbvopa1xl1iquue-y3i3', 'wpxj7ymqr__', 'áéíóúñÁÉÍÓÚÑüÜ', '\n', 'zi4qdkr7vcsckau7w5327kt6', '\\', 'flkmyx3ddqv'], 38)), ['\n', '\\', 'b10hqbvopa1xl1iquue-y3i3', 'flkmyx3ddqv', 'io2', 'pk2ecingghfjf9qyowywgftdx0q_v', 'tar', 'wpxj7ymqr__', 'zi4qdkr7vcsckau7w5327kt6', 'áéíóúñÁÉÍÓÚÑüÜ'])

    def test_k_menor_freq_palabras(self):
        self.assertEqual(e.k_menor_freq_palabras(*(['sokqqo_mj9evw_6yygpab4vdxi', 'p8bjwn0a98zd625gy26k92m', '\r\n', '"', 's29i71', 'a', 'c', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'x', 'jg7vjja06a', '4h1mzfa0uynhl9ux9grvpjazuks15bd9t', 'lerx909-07z5bh64_e3_un7', 'wtlddwa', '   ', 'erzbo-', 'aexe1vffhjaxwto6jnf66ggeugw', '\r\n'], 20271)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '"', '4h1mzfa0uynhl9ux9grvpjazuks15bd9t', 'a', 'aexe1vffhjaxwto6jnf66ggeugw', 'c', 'erzbo-', 'jg7vjja06a', 'lerx909-07z5bh64_e3_un7', 'p8bjwn0a98zd625gy26k92m', 's29i71', 'sokqqo_mj9evw_6yygpab4vdxi', 'wtlddwa', 'x', '你好世界', '\r\n'])
        self.assertEqual(e.k_menor_freq_palabras(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'], -11)), [])
        self.assertEqual(e.k_menor_freq_palabras(*(['sivog1full51fe9ed', '\\', 'vixej3pvnwob0qp9tep3895', 'rqja4ai3u-c8kz8', 'b4_tetbwex8-zz9l5ncevqx', 'qbwasnrcd6cs-rnc', '6gynmls'], -1)), [])
        self.assertEqual(e.k_menor_freq_palabras(*(['vode_kl1xo7t39mcwfpd5fvntkh2-gs9sjkpzcd', '\n', 'áéíóúñÁÉÍÓÚÑüÜ', 'qd6w_aigz_ujmrntoawpe9v', 'jfjt08_hcexmd94tbebp4d', '14z6n5q5qwvqe891bx', '111', '-1'], -71)), [])
        self.assertEqual(e.k_menor_freq_palabras(*([], 88)), [])
        self.assertEqual(e.k_menor_freq_palabras(*(['pk2ecingghfjf9qyowywgftdx0q_v', 'io2', 'tar', 'b10hqbvopa1xl1iquue-y3i3', 'wpxj7ymqr__', 'áéíóúñÁÉÍÓÚÑüÜ', '\n', 'zi4qdkr7vcsckau7w5327kt6', '\\', 'flkmyx3ddqv'], 38)), ['\n', '\\', 'b10hqbvopa1xl1iquue-y3i3', 'flkmyx3ddqv', 'io2', 'pk2ecingghfjf9qyowywgftdx0q_v', 'tar', 'wpxj7ymqr__', 'zi4qdkr7vcsckau7w5327kt6', 'áéíóúñÁÉÍÓÚÑüÜ'])

    def test_k_menor_diferencia(self):
        self.assertEqual(e.k_menor_diferencia(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 28)), -2146704945)
        self.assertEqual(e.k_menor_diferencia(*([32767, 69, 25721, -2147483648, -6, 27, -32768, 48904, 92, 89, -97, -9223372036854775808, -79, 54145, 127, -24070, -2147483648, 138, -22987, 110, -26853, 9223372036854775807, 23, 14, -107, 54463, -89, -32590, -136, -128, 74745, 127, 72, -81913, -20004, 32767, -42434, 1, -141], 19)), 247)
        self.assertEqual(e.k_menor_diferencia(*([63218, -76, -26, 109, 81232, -14410, -32768, 78, 1, 99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], -9223372036854775808)), 0)
        self.assertEqual(e.k_menor_diferencia(*([24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647, 2, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120], 52060)), 195219)
        self.assertEqual(e.k_menor_diferencia(*([-9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76, -10186, 62033, -150, 27, 68068, -32768, -1000000, 75, -9223372036854775808, -128, 19, 69996, -23, 51042, 47750, 90, -140, 2147483647, 32767, -25, -43, -128, -128, -1, 38, 96014, -83415, -134, -2147483648, 26, -10, -95365], 7888)), -18446744073710346567)
        self.assertEqual(e.k_menor_diferencia(*([2147483647, -119, -36196, -61, -128, 9, -146, 71571, -2147483648, -56, 71053, 9223372036854775807, -141, 72, -4, -79037, 92432, 21, 85629, 59, 37448, 1, 114], 2147483647)), 9223372036855018327)

    def test_ultimo_maximo(self):
        self.assertEqual(e.ultimo_maximo(*([-147],)), 0)
        self.assertEqual(e.ultimo_maximo(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 24)
        self.assertEqual(e.ultimo_maximo(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 21)
        self.assertEqual(e.ultimo_maximo(*([-79037],)), 0)
        self.assertEqual(e.ultimo_maximo(*([49383],)), 0)
        self.assertEqual(e.ultimo_maximo(*([85629],)), 0)

    def test_ultima_ocurrencia_de_sub(self):
        self.assertEqual(e.ultima_ocurrencia_de_sub(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), -1)
        self.assertEqual(e.ultima_ocurrencia_de_sub(*(' ', 'gf_')), -1)
        self.assertEqual(e.ultima_ocurrencia_de_sub(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), -1)
        self.assertEqual(e.ultima_ocurrencia_de_sub(*(' ', 'i54')), -1)
        self.assertEqual(e.ultima_ocurrencia_de_sub(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), -1)
        self.assertEqual(e.ultima_ocurrencia_de_sub(*('a', 'aba')), -1)

    def test_primera_palabra_que_reparte_pares(self):
        self.assertEqual(e.primera_palabra_que_reparte_pares(*([''],)), '')
        self.assertEqual(e.primera_palabra_que_reparte_pares(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 'aa')
        self.assertEqual(e.primera_palabra_que_reparte_pares(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), '')
        self.assertEqual(e.primera_palabra_que_reparte_pares(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), '')
        self.assertEqual(e.primera_palabra_que_reparte_pares(*(['oyc1dfqib0laro9pq2'],)), '')
        self.assertEqual(e.primera_palabra_que_reparte_pares(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), '')

    def test_primera_palabra_que_suma_toda(self):
        self.assertEqual(e.primera_palabra_que_suma_toda(*(['sokqqo_mj9evw_6yygpab4vdxi', 'p8bjwn0a98zd625gy26k92m', '\r\n', '"', 's29i71', 'a', 'c', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'x', 'jg7vjja06a', '4h1mzfa0uynhl9ux9grvpjazuks15bd9t', 'lerx909-07z5bh64_e3_un7', 'wtlddwa', '   ', 'erzbo-', 'aexe1vffhjaxwto6jnf66ggeugw', '\r\n'], 20271)), '')
        self.assertEqual(e.primera_palabra_que_suma_toda(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'], -11)), '')
        self.assertEqual(e.primera_palabra_que_suma_toda(*(['sivog1full51fe9ed', '\\', 'vixej3pvnwob0qp9tep3895', 'rqja4ai3u-c8kz8', 'b4_tetbwex8-zz9l5ncevqx', 'qbwasnrcd6cs-rnc', '6gynmls'], -1)), '')
        self.assertEqual(e.primera_palabra_que_suma_toda(*(['vode_kl1xo7t39mcwfpd5fvntkh2-gs9sjkpzcd', '\n', 'áéíóúñÁÉÍÓÚÑüÜ', 'qd6w_aigz_ujmrntoawpe9v', 'jfjt08_hcexmd94tbebp4d', '14z6n5q5qwvqe891bx', '111', '-1'], -71)), '')
        self.assertEqual(e.primera_palabra_que_suma_toda(*([], 88)), '')
        self.assertEqual(e.primera_palabra_que_suma_toda(*(['pk2ecingghfjf9qyowywgftdx0q_v', 'io2', 'tar', 'b10hqbvopa1xl1iquue-y3i3', 'wpxj7ymqr__', 'áéíóúñÁÉÍÓÚÑüÜ', '\n', 'zi4qdkr7vcsckau7w5327kt6', '\\', 'flkmyx3ddqv'], 38)), '')

    def test_ultimo_valor_con_sufijo(self):
        self.assertEqual(e.ultimo_valor_con_sufijo(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 28)), -1)
        self.assertEqual(e.ultimo_valor_con_sufijo(*([32767, 69, 25721, -2147483648, -6, 27, -32768, 48904, 92, 89, -97, -9223372036854775808, -79, 54145, 127, -24070, -2147483648, 138, -22987, 110, -26853, 9223372036854775807, 23, 14, -107, 54463, -89, -32590, -136, -128, 74745, 127, 72, -81913, -20004, 32767, -42434, 1, -141], 19)), -1)
        self.assertEqual(e.ultimo_valor_con_sufijo(*([63218, -76, -26, 109, 81232, -14410, -32768, 78, 1, 99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], -9223372036854775808)), -1)
        self.assertEqual(e.ultimo_valor_con_sufijo(*([24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647, 2, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120], 52060)), -1)
        self.assertEqual(e.ultimo_valor_con_sufijo(*([-9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76, -10186, 62033, -150, 27, 68068, -32768, -1000000, 75, -9223372036854775808, -128, 19, 69996, -23, 51042, 47750, 90, -140, 2147483647, 32767, -25, -43, -128, -128, -1, 38, 96014, -83415, -134, -2147483648, 26, -10, -95365], 7888)), -1)
        self.assertEqual(e.ultimo_valor_con_sufijo(*([2147483647, -119, -36196, -61, -128, 9, -146, 71571, -2147483648, -56, 71053, 9223372036854775807, -141, 72, -4, -79037, 92432, 21, 85629, 59, 37448, 1, 114], 2147483647)), -1)

    def test_primer_nivel_con_suma_igual_a_valor(self):
        self.assertEqual(e.primer_nivel_con_suma_igual_a_valor(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 28)), -1)
        self.assertEqual(e.primer_nivel_con_suma_igual_a_valor(*([32767, 69, 25721, -2147483648, -6, 27, -32768, 48904, 92, 89, -97, -9223372036854775808, -79, 54145, 127, -24070, -2147483648, 138, -22987, 110, -26853, 9223372036854775807, 23, 14, -107, 54463, -89, -32590, -136, -128, 74745, 127, 72, -81913, -20004, 32767, -42434, 1, -141], 19)), -1)
        self.assertEqual(e.primer_nivel_con_suma_igual_a_valor(*([63218, -76, -26, 109, 81232, -14410, -32768, 78, 1, 99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], -9223372036854775808)), -1)
        self.assertEqual(e.primer_nivel_con_suma_igual_a_valor(*([24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647, 2, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120], 52060)), -1)
        self.assertEqual(e.primer_nivel_con_suma_igual_a_valor(*([-9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76, -10186, 62033, -150, 27, 68068, -32768, -1000000, 75, -9223372036854775808, -128, 19, 69996, -23, 51042, 47750, 90, -140, 2147483647, 32767, -25, -43, -128, -128, -1, 38, 96014, -83415, -134, -2147483648, 26, -10, -95365], 7888)), -1)
        self.assertEqual(e.primer_nivel_con_suma_igual_a_valor(*([2147483647, -119, -36196, -61, -128, 9, -146, 71571, -2147483648, -56, 71053, 9223372036854775807, -141, 72, -4, -79037, 92432, 21, 85629, 59, 37448, 1, 114], 2147483647)), 0)

    def test_ultimo_nivel_suma_igual_a_valor(self):
        self.assertEqual(e.ultimo_nivel_suma_igual_a_valor(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 28)), -1)
        self.assertEqual(e.ultimo_nivel_suma_igual_a_valor(*([32767, 69, 25721, -2147483648, -6, 27, -32768, 48904, 92, 89, -97, -9223372036854775808, -79, 54145, 127, -24070, -2147483648, 138, -22987, 110, -26853, 9223372036854775807, 23, 14, -107, 54463, -89, -32590, -136, -128, 74745, 127, 72, -81913, -20004, 32767, -42434, 1, -141], 19)), -1)
        self.assertEqual(e.ultimo_nivel_suma_igual_a_valor(*([63218, -76, -26, 109, 81232, -14410, -32768, 78, 1, 99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], -9223372036854775808)), -1)
        self.assertEqual(e.ultimo_nivel_suma_igual_a_valor(*([24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647, 2, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120], 52060)), -1)
        self.assertEqual(e.ultimo_nivel_suma_igual_a_valor(*([-9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76, -10186, 62033, -150, 27, 68068, -32768, -1000000, 75, -9223372036854775808, -128, 19, 69996, -23, 51042, 47750, 90, -140, 2147483647, 32767, -25, -43, -128, -128, -1, 38, 96014, -83415, -134, -2147483648, 26, -10, -95365], 7888)), -1)
        self.assertEqual(e.ultimo_nivel_suma_igual_a_valor(*([2147483647, -119, -36196, -61, -128, 9, -146, 71571, -2147483648, -56, 71053, 9223372036854775807, -141, 72, -4, -79037, 92432, 21, 85629, 59, 37448, 1, 114], 2147483647)), 0)

    def test_ultimo_valor_con_mismo_valor_que_los_antes(self):
        self.assertEqual(e.ultimo_valor_con_mismo_valor_que_los_antes(*([-147],)), -1)
        self.assertEqual(e.ultimo_valor_con_mismo_valor_que_los_antes(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2147483647)
        self.assertEqual(e.ultimo_valor_con_mismo_valor_que_los_antes(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.ultimo_valor_con_mismo_valor_que_los_antes(*([-79037],)), -1)
        self.assertEqual(e.ultimo_valor_con_mismo_valor_que_los_antes(*([49383],)), -1)
        self.assertEqual(e.ultimo_valor_con_mismo_valor_que_los_antes(*([85629],)), -1)

    def test_primera_palabra_mayor_en_longitud_por_prefijo(self):
        self.assertEqual(e.primera_palabra_mayor_en_longitud_por_prefijo(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), '')
        self.assertEqual(e.primera_palabra_mayor_en_longitud_por_prefijo(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '')
        self.assertEqual(e.primera_palabra_mayor_en_longitud_por_prefijo(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), '')
        self.assertEqual(e.primera_palabra_mayor_en_longitud_por_prefijo(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), '')
        self.assertEqual(e.primera_palabra_mayor_en_longitud_por_prefijo(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '')
        self.assertEqual(e.primera_palabra_mayor_en_longitud_por_prefijo(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), '')

    def test_primer_valor_con_suma_mayor_al_siguiente(self):
        self.assertEqual(e.primer_valor_con_suma_mayor_al_siguiente(*([-147],)), -1)
        self.assertEqual(e.primer_valor_con_suma_mayor_al_siguiente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -32768)
        self.assertEqual(e.primer_valor_con_suma_mayor_al_siguiente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.primer_valor_con_suma_mayor_al_siguiente(*([-79037],)), -1)
        self.assertEqual(e.primer_valor_con_suma_mayor_al_siguiente(*([49383],)), 49383)
        self.assertEqual(e.primer_valor_con_suma_mayor_al_siguiente(*([85629],)), 85629)

    def test_primer_valor_mayor_que_suma_al_resto(self):
        self.assertEqual(e.primer_valor_mayor_que_suma_al_resto(*([-147],)), -1)
        self.assertEqual(e.primer_valor_mayor_que_suma_al_resto(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -32768)
        self.assertEqual(e.primer_valor_mayor_que_suma_al_resto(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.primer_valor_mayor_que_suma_al_resto(*([-79037],)), -1)
        self.assertEqual(e.primer_valor_mayor_que_suma_al_resto(*([49383],)), 49383)
        self.assertEqual(e.primer_valor_mayor_que_suma_al_resto(*([85629],)), 85629)

    def test_primer_valor_igual_a_suma_los_antes(self):
        self.assertEqual(e.primer_valor_igual_a_suma_los_antes(*([-147],)), -1)
        self.assertEqual(e.primer_valor_igual_a_suma_los_antes(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1)
        self.assertEqual(e.primer_valor_igual_a_suma_los_antes(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -1)
        self.assertEqual(e.primer_valor_igual_a_suma_los_antes(*([-79037],)), -1)
        self.assertEqual(e.primer_valor_igual_a_suma_los_antes(*([49383],)), -1)
        self.assertEqual(e.primer_valor_igual_a_suma_los_antes(*([85629],)), -1)

    def test_primer_valor_mayor_en_longitud_de_digito(self):
        self.assertEqual(e.primer_valor_mayor_en_longitud_de_digito(*([-147],)), -147)
        self.assertEqual(e.primer_valor_mayor_en_longitud_de_digito(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.primer_valor_mayor_en_longitud_de_digito(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.primer_valor_mayor_en_longitud_de_digito(*([-79037],)), -79037)
        self.assertEqual(e.primer_valor_mayor_en_longitud_de_digito(*([49383],)), 49383)
        self.assertEqual(e.primer_valor_mayor_en_longitud_de_digito(*([85629],)), 85629)

    def test_ultimo_valor_mayor_que_el_mayor_antes(self):
        self.assertEqual(e.ultimo_valor_mayor_que_el_mayor_antes(*([-147],)), -1)
        self.assertEqual(e.ultimo_valor_mayor_que_el_mayor_antes(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2147483647)
        self.assertEqual(e.ultimo_valor_mayor_que_el_mayor_antes(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.ultimo_valor_mayor_que_el_mayor_antes(*([-79037],)), -1)
        self.assertEqual(e.ultimo_valor_mayor_que_el_mayor_antes(*([49383],)), -1)
        self.assertEqual(e.ultimo_valor_mayor_que_el_mayor_antes(*([85629],)), -1)

    def test_par_suma(self):
        self.assertEqual(e.par_suma(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), False)
        self.assertEqual(e.par_suma(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), False)
        self.assertEqual(e.par_suma(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), True)
        self.assertEqual(e.par_suma(*([58, -105, -30, -89828, 1, 2], 46)), False)
        self.assertEqual(e.par_suma(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), False)
        self.assertEqual(e.par_suma(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), False)

    def test_triple_suma_cero(self):
        self.assertEqual(e.triple_suma_cero(*([-147],)), False)
        self.assertEqual(e.triple_suma_cero(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.triple_suma_cero(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), True)
        self.assertEqual(e.triple_suma_cero(*([-79037],)), False)
        self.assertEqual(e.triple_suma_cero(*([49383],)), False)
        self.assertEqual(e.triple_suma_cero(*([85629],)), False)

    def test_mas_frecuente_h(self):
        self.assertEqual(e.mas_frecuente_h(*([-147],)), -147)
        self.assertEqual(e.mas_frecuente_h(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.mas_frecuente_h(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.mas_frecuente_h(*([-79037],)), -79037)
        self.assertEqual(e.mas_frecuente_h(*([49383],)), 49383)
        self.assertEqual(e.mas_frecuente_h(*([85629],)), 85629)

    def test_conteo(self):
        self.assertEqual(e.conteo(*([-147],)), {'-147': 1})
        self.assertEqual(e.conteo(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), {'-9223372036854775808': 2, '-2147483648': 2, '-1000000': 1, '-38614': 1, '-36554': 1, '-32768': 1, '-6518': 1, '-135': 1, '-128': 1, '-125': 1, '-124': 1, '-83': 1, '-78': 1, '-20': 1, '-2': 2, '24': 1, '40': 1, '44': 1, '62': 1, '57253': 1, '2147483647': 2})
        self.assertEqual(e.conteo(*([-79037],)), {'-79037': 1})
        self.assertEqual(e.conteo(*([49383],)), {'49383': 1})
        self.assertEqual(e.conteo(*([85629],)), {'85629': 1})
        self.assertEqual(e.conteo(*([59],)), {'59': 1})

    def test_frecuencia_mayor_50(self):
        self.assertEqual(e.frecuencia_mayor_50(*([-147],)), -147)
        self.assertEqual(e.frecuencia_mayor_50(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1)
        self.assertEqual(e.frecuencia_mayor_50(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -1)
        self.assertEqual(e.frecuencia_mayor_50(*([-79037],)), -79037)
        self.assertEqual(e.frecuencia_mayor_50(*([49383],)), 49383)
        self.assertEqual(e.frecuencia_mayor_50(*([85629],)), 85629)

    def test_topk_mayores(self):
        self.assertEqual(e.topk_mayores(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.topk_mayores(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.topk_mayores(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [46165, 127, 70, 30, 0, -1, -2, -86, -102, -106, -141, -95591])
        self.assertEqual(e.topk_mayores(*([58, -105, -30, -89828, 1, 2], 46)), [58, 2, 1, -30, -105, -89828])
        self.assertEqual(e.topk_mayores(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [73607, 81, 59, 22, -36, -48, -109, -134, -1000000, -1000000, -1000000, -2147483648])
        self.assertEqual(e.topk_mayores(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_topk_menores(self):
        self.assertEqual(e.topk_menores(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.topk_menores(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.topk_menores(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.topk_menores(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.topk_menores(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-2147483648, -1000000, -1000000, -1000000, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.topk_menores(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_inversions(self):
        self.assertEqual(e.inversions(*([-147],)), 0)
        self.assertEqual(e.inversions(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 128)
        self.assertEqual(e.inversions(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 194)
        self.assertEqual(e.inversions(*([-79037],)), 0)
        self.assertEqual(e.inversions(*([49383],)), 0)
        self.assertEqual(e.inversions(*([85629],)), 0)

    def test_pares_suman_a(self):
        self.assertEqual(e.pares_suman_a(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.pares_suman_a(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.pares_suman_a(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 1)
        self.assertEqual(e.pares_suman_a(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.pares_suman_a(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 0)
        self.assertEqual(e.pares_suman_a(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_quitar_elemento(self):
        self.assertEqual(e.quitar_elemento(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [-75, -89538, 16, 1000000, -7, 5, 145])
        self.assertEqual(e.quitar_elemento(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76])
        self.assertEqual(e.quitar_elemento(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, 0, 46165, 70, -141, -106, 30, -102, -1, -86, -2])
        self.assertEqual(e.quitar_elemento(*([58, -105, -30, -89828, 1, 2], 46)), [58, -105, -30, -89828, 1, 2])
        self.assertEqual(e.quitar_elemento(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81])
        self.assertEqual(e.quitar_elemento(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127])

    def test_primer_par_distinto(self):
        self.assertEqual(e.primer_par_distinto(*([-147],)), None)
        self.assertEqual(e.primer_par_distinto(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), None)
        self.assertEqual(e.primer_par_distinto(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), None)
        self.assertEqual(e.primer_par_distinto(*([-79037],)), None)
        self.assertEqual(e.primer_par_distinto(*([49383],)), None)
        self.assertEqual(e.primer_par_distinto(*([85629],)), None)

    def test_ultimo_valor_menor_que_suma_siguientes(self):
        self.assertEqual(e.ultimo_valor_menor_que_suma_siguientes(*([-147],)), -1)
        self.assertEqual(e.ultimo_valor_menor_que_suma_siguientes(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.ultimo_valor_menor_que_suma_siguientes(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -54)
        self.assertEqual(e.ultimo_valor_menor_que_suma_siguientes(*([-79037],)), -1)
        self.assertEqual(e.ultimo_valor_menor_que_suma_siguientes(*([49383],)), -1)
        self.assertEqual(e.ultimo_valor_menor_que_suma_siguientes(*([85629],)), -1)

    def test_modos_numericos(self):
        self.assertEqual(e.modos_numericos(*([-147],)), [-147, -147])
        self.assertEqual(e.modos_numericos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2147483648, -2, 2147483647])
        self.assertEqual(e.modos_numericos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [9223372036854775807])
        self.assertEqual(e.modos_numericos(*([-79037],)), [-79037, -79037])
        self.assertEqual(e.modos_numericos(*([49383],)), [49383, 49383])
        self.assertEqual(e.modos_numericos(*([85629],)), [85629, 85629])

    def test_valor_mas_frecuente(self):
        self.assertEqual(e.valor_mas_frecuente(*([-147],)), -147)
        self.assertEqual(e.valor_mas_frecuente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.valor_mas_frecuente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.valor_mas_frecuente(*([-79037],)), -79037)
        self.assertEqual(e.valor_mas_frecuente(*([49383],)), 49383)
        self.assertEqual(e.valor_mas_frecuente(*([85629],)), 85629)

    def test_es_unimodal(self):
        self.assertEqual(e.es_unimodal(*([-147],)), True)
        self.assertEqual(e.es_unimodal(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), True)
        self.assertEqual(e.es_unimodal(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), True)
        self.assertEqual(e.es_unimodal(*([-79037],)), True)
        self.assertEqual(e.es_unimodal(*([49383],)), True)
        self.assertEqual(e.es_unimodal(*([85629],)), True)

    def test_contar_distintos(self):
        self.assertEqual(e.contar_distintos(*([-147],)), 1)
        self.assertEqual(e.contar_distintos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 21)
        self.assertEqual(e.contar_distintos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 26)
        self.assertEqual(e.contar_distintos(*([-79037],)), 1)
        self.assertEqual(e.contar_distintos(*([49383],)), 1)
        self.assertEqual(e.contar_distintos(*([85629],)), 1)

    def test_frecuencia_maxima(self):
        self.assertEqual(e.frecuencia_maxima(*([-147],)), 1)
        self.assertEqual(e.frecuencia_maxima(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.frecuencia_maxima(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.frecuencia_maxima(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_maxima(*([49383],)), 1)
        self.assertEqual(e.frecuencia_maxima(*([85629],)), 1)

    def test_valor_no_repetido(self):
        self.assertEqual(e.valor_no_repetido(*([-147],)), -147)
        self.assertEqual(e.valor_no_repetido(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1000000)
        self.assertEqual(e.valor_no_repetido(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854775808)
        self.assertEqual(e.valor_no_repetido(*([-79037],)), -79037)
        self.assertEqual(e.valor_no_repetido(*([49383],)), 49383)
        self.assertEqual(e.valor_no_repetido(*([85629],)), 85629)

    def test_rango_modos(self):
        self.assertEqual(e.rango_modos(*([-147],)), 0)
        self.assertEqual(e.rango_modos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 9223372039002259455)
        self.assertEqual(e.rango_modos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.rango_modos(*([-79037],)), 0)
        self.assertEqual(e.rango_modos(*([49383],)), 0)
        self.assertEqual(e.rango_modos(*([85629],)), 0)

    def test_es_palindrome_frecuencias(self):
        self.assertEqual(e.es_palindrome_frecuencias(*([-147],)), True)
        self.assertEqual(e.es_palindrome_frecuencias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.es_palindrome_frecuencias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), False)
        self.assertEqual(e.es_palindrome_frecuencias(*([-79037],)), True)
        self.assertEqual(e.es_palindrome_frecuencias(*([49383],)), True)
        self.assertEqual(e.es_palindrome_frecuencias(*([85629],)), True)

    def test_segundo_mas_frecuente(self):
        self.assertEqual(e.segundo_mas_frecuente(*([-147],)), -1)
        self.assertEqual(e.segundo_mas_frecuente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1000000)
        self.assertEqual(e.segundo_mas_frecuente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854775808)
        self.assertEqual(e.segundo_mas_frecuente(*([-79037],)), -1)
        self.assertEqual(e.segundo_mas_frecuente(*([49383],)), -1)
        self.assertEqual(e.segundo_mas_frecuente(*([85629],)), -1)

    def test_media_modos(self):
        self.assertEqual(e.media_modos(*([-147],)), -147)
        self.assertEqual(e.media_modos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -2305843009213693953)
        self.assertEqual(e.media_modos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.media_modos(*([-79037],)), -79037)
        self.assertEqual(e.media_modos(*([49383],)), 49383)
        self.assertEqual(e.media_modos(*([85629],)), 85629)

    def test_moda_media(self):
        self.assertEqual(e.moda_media(*([-147],)), -147)
        self.assertEqual(e.moda_media(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1073741825)
        self.assertEqual(e.moda_media(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.moda_media(*([-79037],)), -79037)
        self.assertEqual(e.moda_media(*([49383],)), 49383)
        self.assertEqual(e.moda_media(*([85629],)), 85629)

    def test_cuenta_empates(self):
        self.assertEqual(e.cuenta_empates(*([-147],)), 1)
        self.assertEqual(e.cuenta_empates(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.cuenta_empates(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.cuenta_empates(*([-79037],)), 1)
        self.assertEqual(e.cuenta_empates(*([49383],)), 1)
        self.assertEqual(e.cuenta_empates(*([85629],)), 1)

    def test_es_bimodal(self):
        self.assertEqual(e.es_bimodal(*([-147],)), False)
        self.assertEqual(e.es_bimodal(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.es_bimodal(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), False)
        self.assertEqual(e.es_bimodal(*([-79037],)), False)
        self.assertEqual(e.es_bimodal(*([49383],)), False)
        self.assertEqual(e.es_bimodal(*([85629],)), False)

    def test_es_uniforme_frecuencias(self):
        self.assertEqual(e.es_uniforme_frecuencias(*([-147],)), True)
        self.assertEqual(e.es_uniforme_frecuencias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.es_uniforme_frecuencias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), False)
        self.assertEqual(e.es_uniforme_frecuencias(*([-79037],)), True)
        self.assertEqual(e.es_uniforme_frecuencias(*([49383],)), True)
        self.assertEqual(e.es_uniforme_frecuencias(*([85629],)), True)

    def test_maximo_unico(self):
        self.assertEqual(e.maximo_unico(*([-147],)), -147)
        self.assertEqual(e.maximo_unico(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 57253)
        self.assertEqual(e.maximo_unico(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1000000)
        self.assertEqual(e.maximo_unico(*([-79037],)), -79037)
        self.assertEqual(e.maximo_unico(*([49383],)), 49383)
        self.assertEqual(e.maximo_unico(*([85629],)), 85629)

    def test_minimo_repetido(self):
        self.assertEqual(e.minimo_repetido(*([-147],)), -1)
        self.assertEqual(e.minimo_repetido(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.minimo_repetido(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.minimo_repetido(*([-79037],)), -1)
        self.assertEqual(e.minimo_repetido(*([49383],)), -1)
        self.assertEqual(e.minimo_repetido(*([85629],)), -1)

    def test_es_palabra_moda(self):
        self.assertEqual(e.es_palabra_moda(*([-147],)), True)
        self.assertEqual(e.es_palabra_moda(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), True)
        self.assertEqual(e.es_palabra_moda(*('\x00',)), True)
        self.assertEqual(e.es_palabra_moda(*('_flbk4gf',)), True)
        self.assertEqual(e.es_palabra_moda(*([1000000],)), True)
        self.assertEqual(e.es_palabra_moda(*('swrb97wg1tqk3p39d5o5jhe',)), False)

    def test_es_anagrama_frecuencial(self):
        self.assertEqual(e.es_anagrama_frecuencial(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), False)
        self.assertEqual(e.es_anagrama_frecuencial(*(' ', 'gf_')), False)
        self.assertEqual(e.es_anagrama_frecuencial(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), False)
        self.assertEqual(e.es_anagrama_frecuencial(*(' ', 'i54')), False)
        self.assertEqual(e.es_anagrama_frecuencial(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), False)
        self.assertEqual(e.es_anagrama_frecuencial(*('a', 'aba')), False)

    def test_frecuencia_pico(self):
        self.assertEqual(e.frecuencia_pico(*([-147],)), 1)
        self.assertEqual(e.frecuencia_pico(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.frecuencia_pico(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.frecuencia_pico(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_pico(*([49383],)), 1)
        self.assertEqual(e.frecuencia_pico(*([85629],)), 1)

    def test_indice_primera_moda(self):
        self.assertEqual(e.indice_primera_moda(*([-147],)), 0)
        self.assertEqual(e.indice_primera_moda(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 3)
        self.assertEqual(e.indice_primera_moda(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 10)
        self.assertEqual(e.indice_primera_moda(*([-79037],)), 0)
        self.assertEqual(e.indice_primera_moda(*([49383],)), 0)
        self.assertEqual(e.indice_primera_moda(*([85629],)), 0)

    def test_es_distribucion_decreciente(self):
        self.assertEqual(e.es_distribucion_decreciente(*([-147],)), True)
        self.assertEqual(e.es_distribucion_decreciente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.es_distribucion_decreciente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), False)
        self.assertEqual(e.es_distribucion_decreciente(*([-79037],)), True)
        self.assertEqual(e.es_distribucion_decreciente(*([49383],)), True)
        self.assertEqual(e.es_distribucion_decreciente(*([85629],)), True)

    def test_es_distribucion_creciente(self):
        self.assertEqual(e.es_distribucion_creciente(*([-147],)), True)
        self.assertEqual(e.es_distribucion_creciente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.es_distribucion_creciente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), False)
        self.assertEqual(e.es_distribucion_creciente(*([-79037],)), True)
        self.assertEqual(e.es_distribucion_creciente(*([49383],)), True)
        self.assertEqual(e.es_distribucion_creciente(*([85629],)), True)

    def test_modo_por_aparicion(self):
        self.assertEqual(e.modo_por_aparicion(*([-147],)), -147)
        self.assertEqual(e.modo_por_aparicion(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2147483647)
        self.assertEqual(e.modo_por_aparicion(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.modo_por_aparicion(*([-79037],)), -79037)
        self.assertEqual(e.modo_por_aparicion(*([49383],)), 49383)
        self.assertEqual(e.modo_por_aparicion(*([85629],)), 85629)

    def test_es_pico_frecuencias(self):
        self.assertEqual(e.es_pico_frecuencias(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), False)
        self.assertEqual(e.es_pico_frecuencias(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), False)
        self.assertEqual(e.es_pico_frecuencias(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), True)
        self.assertEqual(e.es_pico_frecuencias(*([58, -105, -30, -89828, 1, 2], 46)), False)
        self.assertEqual(e.es_pico_frecuencias(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), False)
        self.assertEqual(e.es_pico_frecuencias(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), False)

    def test_frecuencia_ordenada(self):
        self.assertEqual(e.frecuencia_ordenada(*([-147],)), [1])
        self.assertEqual(e.frecuencia_ordenada(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 2])
        self.assertEqual(e.frecuencia_ordenada(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2])
        self.assertEqual(e.frecuencia_ordenada(*([-79037],)), [1])
        self.assertEqual(e.frecuencia_ordenada(*([49383],)), [1])
        self.assertEqual(e.frecuencia_ordenada(*([85629],)), [1])

    def test_diferencia_maxima_frecuencia(self):
        self.assertEqual(e.diferencia_maxima_frecuencia(*([-147],)), 0)
        self.assertEqual(e.diferencia_maxima_frecuencia(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.diferencia_maxima_frecuencia(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.diferencia_maxima_frecuencia(*([-79037],)), 0)
        self.assertEqual(e.diferencia_maxima_frecuencia(*([49383],)), 0)
        self.assertEqual(e.diferencia_maxima_frecuencia(*([85629],)), 0)

    def test_es_moda_unica(self):
        self.assertEqual(e.es_moda_unica(*([-147],)), True)
        self.assertEqual(e.es_moda_unica(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.es_moda_unica(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), True)
        self.assertEqual(e.es_moda_unica(*([-79037],)), True)
        self.assertEqual(e.es_moda_unica(*([49383],)), True)
        self.assertEqual(e.es_moda_unica(*([85629],)), True)

    def test_frecuencia_media(self):
        self.assertEqual(e.frecuencia_media(*([-147],)), 1)
        self.assertEqual(e.frecuencia_media(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.frecuencia_media(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.frecuencia_media(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_media(*([49383],)), 1)
        self.assertEqual(e.frecuencia_media(*([85629],)), 1)

    def test_es_bimodal_simetrico(self):
        self.assertEqual(e.es_bimodal_simetrico(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), False)
        self.assertEqual(e.es_bimodal_simetrico(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), False)
        self.assertEqual(e.es_bimodal_simetrico(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), False)
        self.assertEqual(e.es_bimodal_simetrico(*([58, -105, -30, -89828, 1, 2], 46)), False)
        self.assertEqual(e.es_bimodal_simetrico(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), False)
        self.assertEqual(e.es_bimodal_simetrico(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), False)

    def test_modos_ordenados(self):
        self.assertEqual(e.modos_ordenados(*([-147],)), [-147])
        self.assertEqual(e.modos_ordenados(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2147483648, -2, 2147483647])
        self.assertEqual(e.modos_ordenados(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [9223372036854775807])
        self.assertEqual(e.modos_ordenados(*([-79037],)), [-79037])
        self.assertEqual(e.modos_ordenados(*([49383],)), [49383])
        self.assertEqual(e.modos_ordenados(*([85629],)), [85629])

    def test_es_monotonico_frecuencias(self):
        self.assertEqual(e.es_monotonico_frecuencias(*([-147],)), True)
        self.assertEqual(e.es_monotonico_frecuencias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.es_monotonico_frecuencias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), True)
        self.assertEqual(e.es_monotonico_frecuencias(*([-79037],)), True)
        self.assertEqual(e.es_monotonico_frecuencias(*([49383],)), True)
        self.assertEqual(e.es_monotonico_frecuencias(*([85629],)), True)

    def test_moda_mayor(self):
        self.assertEqual(e.moda_mayor(*([-147],)), -147)
        self.assertEqual(e.moda_mayor(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2147483647)
        self.assertEqual(e.moda_mayor(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.moda_mayor(*([-79037],)), -79037)
        self.assertEqual(e.moda_mayor(*([49383],)), 49383)
        self.assertEqual(e.moda_mayor(*([85629],)), 85629)

    def test_moda_menor(self):
        self.assertEqual(e.moda_menor(*([-147],)), -147)
        self.assertEqual(e.moda_menor(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.moda_menor(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.moda_menor(*([-79037],)), -79037)
        self.assertEqual(e.moda_menor(*([49383],)), 49383)
        self.assertEqual(e.moda_menor(*([85629],)), 85629)

    def test_letra_moda(self):
        self.assertEqual(e.letra_moda(*([-147],)), -147)
        self.assertEqual(e.letra_moda(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'c')
        self.assertEqual(e.letra_moda(*('\x00',)), '\x00')
        self.assertEqual(e.letra_moda(*('_flbk4gf',)), 'f')
        self.assertEqual(e.letra_moda(*([1000000],)), 1000000)
        self.assertEqual(e.letra_moda(*('swrb97wg1tqk3p39d5o5jhe',)), '3')

    def test_top_k_mas_frecuentes_palabras(self):
        self.assertEqual(e.top_k_mas_frecuentes_palabras(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), [])
        self.assertEqual(e.top_k_mas_frecuentes_palabras(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aa', 'gavxld8fmm4_g-nx6', 'xzt6b5xc4bb7r_z7g2gh18rp'])
        self.assertEqual(e.top_k_mas_frecuentes_palabras(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), ['845vqjivq9w44nk_0y6s0fobd3-72v', '\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0'])
        self.assertEqual(e.top_k_mas_frecuentes_palabras(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), ['px0kq_zhaud4k8n-zg4y8hqip', 'qjfbihpl62tfoxzukelfpvv', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'áéíóúñÁÉÍÓÚÑüÜ'])
        self.assertEqual(e.top_k_mas_frecuentes_palabras(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), [' ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', '58p', 'azzu', 'gsuh', 'lm95g8o-j', '你好世界'])
        self.assertEqual(e.top_k_mas_frecuentes_palabras(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), [])

    def test_moda_palabras(self):
        self.assertEqual(e.moda_palabras(*([-147],)), -147)
        self.assertEqual(e.moda_palabras(*([-68445],)), -68445)
        self.assertEqual(e.moda_palabras(*([2],)), 2)
        self.assertEqual(e.moda_palabras(*([-128],)), -128)
        self.assertEqual(e.moda_palabras(*([2147483647],)), 2147483647)
        self.assertEqual(e.moda_palabras(*([''],)), '')

    def test_moda_enteros(self):
        self.assertEqual(e.moda_enteros(*([-147],)), -147)
        self.assertEqual(e.moda_enteros(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.moda_enteros(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.moda_enteros(*([-79037],)), -79037)
        self.assertEqual(e.moda_enteros(*([49383],)), 49383)
        self.assertEqual(e.moda_enteros(*([85629],)), 85629)

    def test_top_k_menos_frecuentes_palabras(self):
        self.assertEqual(e.top_k_menos_frecuentes_palabras(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), [])
        self.assertEqual(e.top_k_menos_frecuentes_palabras(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aa', 'gavxld8fmm4_g-nx6', 'xzt6b5xc4bb7r_z7g2gh18rp'])
        self.assertEqual(e.top_k_menos_frecuentes_palabras(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), ['845vqjivq9w44nk_0y6s0fobd3-72v', '\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0'])
        self.assertEqual(e.top_k_menos_frecuentes_palabras(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), ['px0kq_zhaud4k8n-zg4y8hqip', 'qjfbihpl62tfoxzukelfpvv', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'áéíóúñÁÉÍÓÚÑüÜ'])
        self.assertEqual(e.top_k_menos_frecuentes_palabras(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), [' ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', '58p', 'azzu', 'gsuh', 'lm95g8o-j', '你好世界'])
        self.assertEqual(e.top_k_menos_frecuentes_palabras(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), [])

    def test_palabra_mas_rara(self):
        self.assertEqual(e.palabra_mas_rara(*([-147],)), -147)
        self.assertEqual(e.palabra_mas_rara(*([-68445],)), -68445)
        self.assertEqual(e.palabra_mas_rara(*([2],)), 2)
        self.assertEqual(e.palabra_mas_rara(*([-128],)), -128)
        self.assertEqual(e.palabra_mas_rara(*([2147483647],)), 2147483647)
        self.assertEqual(e.palabra_mas_rara(*([''],)), '')

    def test_top_k_enteros_por_frecuencia(self):
        self.assertEqual(e.top_k_enteros_por_frecuencia(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.top_k_enteros_por_frecuencia(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.top_k_enteros_por_frecuencia(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.top_k_enteros_por_frecuencia(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.top_k_enteros_por_frecuencia(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-1000000, -2147483648, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.top_k_enteros_por_frecuencia(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_mas_frecuente_que_umbral(self):
        self.assertEqual(e.mas_frecuente_que_umbral(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [-89538, -75, -7, 5, 16, 145, 1000000])
        self.assertEqual(e.mas_frecuente_que_umbral(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [-9223372036854775808, -83464, -58679, -47287, -32768, -7241, -128, -89, -76, -60, -45, -29, -1, 1, 2, 4, 76, 77, 81, 112, 127, 12973, 23732, 27258, 31351, 47164, 57571, 78853, 88272, 1000000, 2147483647])
        self.assertEqual(e.mas_frecuente_que_umbral(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [])
        self.assertEqual(e.mas_frecuente_que_umbral(*([58, -105, -30, -89828, 1, 2], 46)), [])
        self.assertEqual(e.mas_frecuente_que_umbral(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [])
        self.assertEqual(e.mas_frecuente_que_umbral(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [-56886, -5963, -52, -22, -1, 2, 50, 53, 127, 19794])

    def test_frecuencia_rank(self):
        self.assertEqual(e.frecuencia_rank(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 0)
        self.assertEqual(e.frecuencia_rank(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), 0)
        self.assertEqual(e.frecuencia_rank(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), 0)
        self.assertEqual(e.frecuencia_rank(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), 0)
        self.assertEqual(e.frecuencia_rank(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), 0)
        self.assertEqual(e.frecuencia_rank(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), 0)

    def test_top_k_invertido(self):
        self.assertEqual(e.top_k_invertido(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), [])
        self.assertEqual(e.top_k_invertido(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aa', 'gavxld8fmm4_g-nx6', 'xzt6b5xc4bb7r_z7g2gh18rp'])
        self.assertEqual(e.top_k_invertido(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), ['845vqjivq9w44nk_0y6s0fobd3-72v', '\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0'])
        self.assertEqual(e.top_k_invertido(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), ['px0kq_zhaud4k8n-zg4y8hqip', 'qjfbihpl62tfoxzukelfpvv', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'áéíóúñÁÉÍÓÚÑüÜ'])
        self.assertEqual(e.top_k_invertido(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), [' ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', '58p', 'azzu', 'gsuh', 'lm95g8o-j', '你好世界'])
        self.assertEqual(e.top_k_invertido(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), [])

    def test_top_k_enteros_menos(self):
        self.assertEqual(e.top_k_enteros_menos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.top_k_enteros_menos(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.top_k_enteros_menos(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.top_k_enteros_menos(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.top_k_enteros_menos(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-2147483648, -134, -109, -48, -36, 22, 59, 81, 73607, -1000000])
        self.assertEqual(e.top_k_enteros_menos(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_top_k_mas_pesado(self):
        self.assertEqual(e.top_k_mas_pesado(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.top_k_mas_pesado(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.top_k_mas_pesado(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.top_k_mas_pesado(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.top_k_mas_pesado(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-1000000, -2147483648, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.top_k_mas_pesado(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_top_k_mediante(self):
        self.assertEqual(e.top_k_mediante(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.top_k_mediante(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.top_k_mediante(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.top_k_mediante(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.top_k_mediante(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-1000000, -2147483648, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.top_k_mediante(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_top_k_mas_repetidos(self):
        self.assertEqual(e.top_k_mas_repetidos(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), [])
        self.assertEqual(e.top_k_mas_repetidos(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aa', 'gavxld8fmm4_g-nx6', 'xzt6b5xc4bb7r_z7g2gh18rp'])
        self.assertEqual(e.top_k_mas_repetidos(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), ['845vqjivq9w44nk_0y6s0fobd3-72v', '\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0'])
        self.assertEqual(e.top_k_mas_repetidos(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), ['px0kq_zhaud4k8n-zg4y8hqip', 'qjfbihpl62tfoxzukelfpvv', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'áéíóúñÁÉÍÓÚÑüÜ'])
        self.assertEqual(e.top_k_mas_repetidos(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), [' ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', '58p', 'azzu', 'gsuh', 'lm95g8o-j', '你好世界'])
        self.assertEqual(e.top_k_mas_repetidos(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), [])

    def test_top_k_menos_repetidos(self):
        self.assertEqual(e.top_k_menos_repetidos(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), [])
        self.assertEqual(e.top_k_menos_repetidos(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aa', 'gavxld8fmm4_g-nx6', 'xzt6b5xc4bb7r_z7g2gh18rp'])
        self.assertEqual(e.top_k_menos_repetidos(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), ['845vqjivq9w44nk_0y6s0fobd3-72v', '\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0'])
        self.assertEqual(e.top_k_menos_repetidos(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), ['px0kq_zhaud4k8n-zg4y8hqip', 'qjfbihpl62tfoxzukelfpvv', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'áéíóúñÁÉÍÓÚÑüÜ'])
        self.assertEqual(e.top_k_menos_repetidos(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), [' ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', '58p', 'azzu', 'gsuh', 'lm95g8o-j', '你好世界'])
        self.assertEqual(e.top_k_menos_repetidos(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), [])

    def test_top_k_por_orden(self):
        self.assertEqual(e.top_k_por_orden(*(['aba', 'p09zwmueh4k360416ck_gs6ygb-yoycy6ml', '\t'], -78, False)), [])
        self.assertEqual(e.top_k_por_orden(*([], 117, False)), [])
        self.assertEqual(e.top_k_por_orden(*(['aa', '66ggeugwbhj4m728m_ml8f68x79xoyuh1qex', '89rx__83ual6fdlf7bczha7tg', '\x00', ' ', '\t', '-jp7st7gcmjscyhk8bhxq__', 'cmksshisl49bp', 'uabx8r_tvaj3rt7c5bx4dq68c5826gnwphtbhdo4', 'xw-rjp2ag85e0g13ql0ef727e3_0__5sp', '\x00', 'áéíóúñÁÉÍÓÚÑüÜ'], -32768, False)), [])
        self.assertEqual(e.top_k_por_orden(*(['dff2-5htk0ylf7dxiyrpfvpra', '4d08wtc8r', '-', ' ', '_9ng0u87nwkewcneut43yfnnn6hf_bbog3y7', '\n', 'wia_5c61r_k9kkai8_-3xt0l44wl-7dob17pj81'], -32768, True)), [])
        self.assertEqual(e.top_k_por_orden(*(['aa', 'aba', 'aj9oc4kxgh', '1234567890', '36k', '85q_wp1zaoszij-riuuxa0ecjmn0dhwgj6', "'", 'h8343_fldtegcr6e9', 'bd0uuse-etv4gj_u12m4kydcl12xe2y-rbzbidj'], -31, False)), [])
        self.assertEqual(e.top_k_por_orden(*(['7wb5ys-ljl_a5sl1hm407i9dh81-tnx_', 'gftygrkmjadw'], -86, False)), [])

    def test_top_k_por_orden_mutable(self):
        self.assertEqual(e.top_k_por_orden_mutable(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), [])
        self.assertEqual(e.top_k_por_orden_mutable(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aa', 'gavxld8fmm4_g-nx6', 'xzt6b5xc4bb7r_z7g2gh18rp'])
        self.assertEqual(e.top_k_por_orden_mutable(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), ['845vqjivq9w44nk_0y6s0fobd3-72v', '\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0'])
        self.assertEqual(e.top_k_por_orden_mutable(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), ['px0kq_zhaud4k8n-zg4y8hqip', 'qjfbihpl62tfoxzukelfpvv', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'áéíóúñÁÉÍÓÚÑüÜ'])
        self.assertEqual(e.top_k_por_orden_mutable(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), [' ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', '58p', 'azzu', 'gsuh', 'lm95g8o-j', '你好世界'])
        self.assertEqual(e.top_k_por_orden_mutable(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), [])

    def test_top_k_menor_ventana(self):
        self.assertEqual(e.top_k_menor_ventana(*(['\r\n', 'y0bq', '6x44uiu4yzelsh-ungbx-3enyg4mufm', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'rw-m', '7p', 'v83uwrawe2878kyy0a', '\x00', 'tpf', 'bpq3_2qvf'], 1, -87360)), [])
        self.assertEqual(e.top_k_menor_ventana(*([], False, 2147483647)), [])
        self.assertEqual(e.top_k_menor_ventana(*(['\\', 'fzuz-bm1js3gim7ak5586zid0', 'l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a', '70b8e8dgtu94d9ukki', 'aba', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"'], 5391, -37)), [])
        self.assertEqual(e.top_k_menor_ventana(*(['qd8jsmw88x82z54', 'y90m', 'v2c5fsensr12zau32keg8enn9k-ez', 'áéíóúñÁÉÍÓÚÑüÜ', 'n1dv_tzq23cp3zw5e4d_1lq1vjye4j5szu9pq', 'hjr9p6wyq-4w0b41he4', 'aa'], -84928, -62)), [])
        self.assertEqual(e.top_k_menor_ventana(*(['-cr_gj8qlyy', '\t', '2vjskddb-3', 'zysfhsl', '8n54a', 'g5i4krt-m'], 2147483647, -89128)), [])
        self.assertEqual(e.top_k_menor_ventana(*(['\x00', 'áéíóúñÁÉÍÓÚÑüÜ', '\r\n', '🚀⚡🧠', 'r1', '-v3e4jvt-tnj8ur9lepytan-1h7n_a3xlg0s4gw4'], -124, -67)), [])

    def test_top_k_mayor_ventana(self):
        self.assertEqual(e.top_k_mayor_ventana(*(['\r\n', 'y0bq', '6x44uiu4yzelsh-ungbx-3enyg4mufm', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'rw-m', '7p', 'v83uwrawe2878kyy0a', '\x00', 'tpf', 'bpq3_2qvf'], 1, -87360)), [])
        self.assertEqual(e.top_k_mayor_ventana(*([], False, 2147483647)), [])
        self.assertEqual(e.top_k_mayor_ventana(*(['\\', 'fzuz-bm1js3gim7ak5586zid0', 'l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a', '70b8e8dgtu94d9ukki', 'aba', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"'], 5391, -37)), [])
        self.assertEqual(e.top_k_mayor_ventana(*(['qd8jsmw88x82z54', 'y90m', 'v2c5fsensr12zau32keg8enn9k-ez', 'áéíóúñÁÉÍÓÚÑüÜ', 'n1dv_tzq23cp3zw5e4d_1lq1vjye4j5szu9pq', 'hjr9p6wyq-4w0b41he4', 'aa'], -84928, -62)), [])
        self.assertEqual(e.top_k_mayor_ventana(*(['-cr_gj8qlyy', '\t', '2vjskddb-3', 'zysfhsl', '8n54a', 'g5i4krt-m'], 2147483647, -89128)), [])
        self.assertEqual(e.top_k_mayor_ventana(*(['\x00', 'áéíóúñÁÉÍÓÚÑüÜ', '\r\n', '🚀⚡🧠', 'r1', '-v3e4jvt-tnj8ur9lepytan-1h7n_a3xlg0s4gw4'], -124, -67)), [])

    def test_agrupar_por_mitad(self):
        self.assertEqual(e.agrupar_por_mitad(*([''],)), {0: 1})
        self.assertEqual(e.agrupar_por_mitad(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {1: 5, 0: 3, 15: 1, 17: 1, 7: 1, 19: 1, 13: 1, 8: 1, 16: 1})
        self.assertEqual(e.agrupar_por_mitad(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {7: 1, 0: 4, 1: 3, 13: 2, 10: 1, 2: 1, 4: 1, 9: 1, 5: 2, 19: 1})
        self.assertEqual(e.agrupar_por_mitad(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {13: 2, 0: 3, 14: 1, 12: 1, 7: 2, 6: 1, 1: 1})
        self.assertEqual(e.agrupar_por_mitad(*(['oyc1dfqib0laro9pq2'],)), {9: 1})
        self.assertEqual(e.agrupar_por_mitad(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {16: 1, 19: 1, 0: 1, 13: 1, 1: 1})

    def test_agrupar_por_prefijo_unico(self):
        self.assertEqual(e.agrupar_por_prefijo_unico(*([''],)), {'': 1})
        self.assertEqual(e.agrupar_por_prefijo_unico(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {'aa': 1, 'aba': 2, '\x00': 1, 'zq3': 1, '1w3': 1, 'e5i': 1, '3d4': 1, 'yr6': 1, '0': 1, '9fz': 1, '"': 1, 'id': 1, '8l5': 1, '3a': 1})
        self.assertEqual(e.agrupar_por_prefijo_unico(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {'b8e': 1, ' ': 1, '\r\n': 1, 'aba': 1, '!@#': 1, 'fkb': 1, '0rd': 1, '\t': 1, '"': 1, '5ui': 1, 'd_8': 1, 'cev': 1, 'rnc': 1, '-1': 1, 'wce': 1, '0': 1, 'jxz': 1})
        self.assertEqual(e.agrupar_por_prefijo_unico(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {'!@#': 1, '\t': 1, '\\': 1, 'so5': 1, '7wv': 1, '0': 1, 'xy5': 1, 'ozq': 1, '5jn': 1, '-1': 1, '3am': 1})
        self.assertEqual(e.agrupar_por_prefijo_unico(*(['oyc1dfqib0laro9pq2'],)), {'oyc': 1})
        self.assertEqual(e.agrupar_por_prefijo_unico(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'duk': 1, 'kb8': 1, ' ': 1, 'k4c': 1, '\r\n': 1})

    def test_agrupar_por_numero_de_digitos(self):
        self.assertEqual(e.agrupar_por_numero_de_digitos(*([''],)), {0: 1})
        self.assertEqual(e.agrupar_por_numero_de_digitos(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {0: 6, 14: 2, 8: 2, 6: 1, 1: 2, 4: 1, 11: 1})
        self.assertEqual(e.agrupar_por_numero_de_digitos(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {5: 2, 0: 6, 6: 1, 2: 3, 8: 1, 3: 2, 1: 2})
        self.assertEqual(e.agrupar_por_numero_de_digitos(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {0: 3, 6: 1, 9: 1, 1: 4, 8: 1, 4: 1})
        self.assertEqual(e.agrupar_por_numero_de_digitos(*(['oyc1dfqib0laro9pq2'],)), {4: 1})
        self.assertEqual(e.agrupar_por_numero_de_digitos(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {5: 1, 10: 1, 0: 2, 8: 1})

    def test_agrupar_por_mayor_cociente(self):
        self.assertEqual(e.agrupar_por_mayor_cociente(*([-147],)), {-147: 1})
        self.assertEqual(e.agrupar_por_mayor_cociente(*([-68445],)), {-68445: 1})
        self.assertEqual(e.agrupar_por_mayor_cociente(*([2],)), {2: 1})
        self.assertEqual(e.agrupar_por_mayor_cociente(*([-128],)), {-128: 1})
        self.assertEqual(e.agrupar_por_mayor_cociente(*([2147483647],)), {2147483647: 1})
        self.assertEqual(e.agrupar_por_mayor_cociente(*([''],)), {'': 1})

    def test_agrupar_por_palabras_unicas(self):
        self.assertEqual(e.agrupar_por_palabras_unicas(*([-147],)), {'unicas': [-147], 'duplicadas': []})
        self.assertEqual(e.agrupar_por_palabras_unicas(*([-68445],)), {'unicas': [-68445], 'duplicadas': []})
        self.assertEqual(e.agrupar_por_palabras_unicas(*([2],)), {'unicas': [2], 'duplicadas': []})
        self.assertEqual(e.agrupar_por_palabras_unicas(*([-128],)), {'unicas': [-128], 'duplicadas': []})
        self.assertEqual(e.agrupar_por_palabras_unicas(*([2147483647],)), {'unicas': [2147483647], 'duplicadas': []})
        self.assertEqual(e.agrupar_por_palabras_unicas(*([''],)), {'unicas': [''], 'duplicadas': []})

    def test_agrupar_por_numero_de_repetidas(self):
        self.assertEqual(e.agrupar_por_numero_de_repetidas(*([-147],)), {1: [-147]})
        self.assertEqual(e.agrupar_por_numero_de_repetidas(*([-68445],)), {1: [-68445]})
        self.assertEqual(e.agrupar_por_numero_de_repetidas(*([2],)), {1: [2]})
        self.assertEqual(e.agrupar_por_numero_de_repetidas(*([-128],)), {1: [-128]})
        self.assertEqual(e.agrupar_por_numero_de_repetidas(*([2147483647],)), {1: [2147483647]})
        self.assertEqual(e.agrupar_por_numero_de_repetidas(*([''],)), {1: ['']})

    def test_agrupar_por_menor_aparicion(self):
        self.assertEqual(e.agrupar_por_menor_aparicion(*([-147],)), {-147: 1})
        self.assertEqual(e.agrupar_por_menor_aparicion(*([-68445],)), {-68445: 1})
        self.assertEqual(e.agrupar_por_menor_aparicion(*([2],)), {2: 1})
        self.assertEqual(e.agrupar_por_menor_aparicion(*([-128],)), {-128: 1})
        self.assertEqual(e.agrupar_por_menor_aparicion(*([2147483647],)), {2147483647: 1})
        self.assertEqual(e.agrupar_por_menor_aparicion(*([''],)), {'': 1})

    def test_agrupar_por_letra_mas_frecuente(self):
        self.assertEqual(e.agrupar_por_letra_mas_frecuente(*([''],)), {})
        self.assertEqual(e.agrupar_por_letra_mas_frecuente(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {'a': 11, 'b': 7, 'z': 9, 'q': 5, 'h': 4, 'v': 6, 'o': 6, 'l': 5, 'd': 6, 'g': 4, 'x': 5, 'w': 6, 'j': 6, 't': 2, 'm': 7, 'f': 8, 'c': 3, 'n': 7, 'p': 3, 'k': 1, 'r': 4, 'e': 1, 'i': 5, 'y': 7, 'u': 2, 's': 1})
        self.assertEqual(e.agrupar_por_letra_mas_frecuente(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {'b': 7, 'e': 5, 'd': 5, 'g': 4, 't': 7, 'u': 4, 'k': 10, 'a': 2, 'f': 3, 'n': 9, 'j': 3, 'r': 3, 'o': 2, 'w': 6, 'z': 3, 'c': 6, 'i': 2, 'h': 5, 'y': 4, 'm': 5, 'l': 2, 'p': 3, 'v': 3, 'q': 4, 'x': 3, 's': 2})
        self.assertEqual(e.agrupar_por_letra_mas_frecuente(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {'s': 6, 'o': 4, 'l': 3, 'b': 4, 'u': 1, 'p': 8, 'n': 6, 'q': 2, 'k': 4, 'i': 3, 'x': 3, 'm': 3, 't': 3, 'w': 3, 'v': 2, 'z': 7, 'e': 4, 'j': 4, 'h': 3, 'c': 4, 'f': 2, 'a': 4, 'y': 3, 'r': 2, 'd': 1, 'g': 1})
        self.assertEqual(e.agrupar_por_letra_mas_frecuente(*(['oyc1dfqib0laro9pq2'],)), {'o': 2, 'y': 1, 'c': 1, 'd': 1, 'f': 1, 'q': 2, 'i': 1, 'b': 1, 'l': 1, 'a': 1, 'r': 1, 'p': 1})
        self.assertEqual(e.agrupar_por_letra_mas_frecuente(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'d': 3, 'u': 2, 'k': 6, 'h': 5, 'o': 1, 'y': 2, 'f': 5, 'j': 5, 'q': 5, 'v': 2, 'p': 1, 'r': 3, 't': 3, 'l': 1, 'b': 4, 'a': 2, 'x': 2, 'm': 2, 'e': 3, 'c': 2, 's': 2, 'i': 2, 'z': 1, 'g': 1, 'w': 1})

    def test_agrupar_por_orden_de_aparicion(self):
        self.assertEqual(e.agrupar_por_orden_de_aparicion(*([-147],)), {-147: 0})
        self.assertEqual(e.agrupar_por_orden_de_aparicion(*([-68445],)), {-68445: 0})
        self.assertEqual(e.agrupar_por_orden_de_aparicion(*([2],)), {2: 0})
        self.assertEqual(e.agrupar_por_orden_de_aparicion(*([-128],)), {-128: 0})
        self.assertEqual(e.agrupar_por_orden_de_aparicion(*([2147483647],)), {2147483647: 0})
        self.assertEqual(e.agrupar_por_orden_de_aparicion(*([''],)), {'': 0})

    def test_agrupar_por_ultima_aparicion(self):
        self.assertEqual(e.agrupar_por_ultima_aparicion(*([-147],)), {-147: 0})
        self.assertEqual(e.agrupar_por_ultima_aparicion(*([-68445],)), {-68445: 0})
        self.assertEqual(e.agrupar_por_ultima_aparicion(*([2],)), {2: 0})
        self.assertEqual(e.agrupar_por_ultima_aparicion(*([-128],)), {-128: 0})
        self.assertEqual(e.agrupar_por_ultima_aparicion(*([2147483647],)), {2147483647: 0})
        self.assertEqual(e.agrupar_por_ultima_aparicion(*([''],)), {'': 0})

    def test_agrupar_por_palabras_que_contienen(self):
        self.assertEqual(e.agrupar_por_palabras_que_contienen(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), {'1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k': 1, '1fp3k6rs': 1, 'ldteon4525rf7sup1dc': 1})
        self.assertEqual(e.agrupar_por_palabras_que_contienen(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), {})
        self.assertEqual(e.agrupar_por_palabras_que_contienen(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), {})
        self.assertEqual(e.agrupar_por_palabras_que_contienen(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), {})
        self.assertEqual(e.agrupar_por_palabras_que_contienen(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), {})
        self.assertEqual(e.agrupar_por_palabras_que_contienen(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), {})

    def test_agrupar_por_palabras_sobre_ordenado(self):
        self.assertEqual(e.agrupar_por_palabras_sobre_ordenado(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), {'aba': 4})
        self.assertEqual(e.agrupar_por_palabras_sobre_ordenado(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), {})
        self.assertEqual(e.agrupar_por_palabras_sobre_ordenado(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), {})
        self.assertEqual(e.agrupar_por_palabras_sobre_ordenado(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), {})
        self.assertEqual(e.agrupar_por_palabras_sobre_ordenado(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), {})
        self.assertEqual(e.agrupar_por_palabras_sobre_ordenado(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), {})

    def test_agrupar_por_letras_repetidas(self):
        self.assertEqual(e.agrupar_por_letras_repetidas(*([''],)), {})
        self.assertEqual(e.agrupar_por_letras_repetidas(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {'aa': 1, 'aba': 1, 'zq32h1666v-3-o1o6l056ad_g4hx4_': 2, '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor': 9, '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05': 4, 'yr6_m7n6zqn6-yzjr_9ziw417v': 4, '9fzuz-bm1js3gim7a': 2, '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1': 5})
        self.assertEqual(e.agrupar_por_letras_repetidas(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {'b8e8dgtu94d9ukk': 3, 'aba': 1, 'fkbnnj169rnowz_7c44n': 1, '5ui9bhy9tm2k4u4ml1pb4_tetb': 4, 'cevqxqjhgst6fkwf-5': 2, 'rnc926gynm': 1, 'wcet594znw': 1, 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3': 8})
        self.assertEqual(e.agrupar_por_letras_repetidas(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {'so5lbu0plpsn7qk0lixnp38m-pt': 4, '7wvzp6epjhccwf09azh3v9ak773sp': 7, 'xy5bbrsz01k5p2s-iazrw209s': 4, 'ozqiyecdbno3gft': 1, '5jnczyzht-em': 1, '3amnkj_en41ojx5': 2})
        self.assertEqual(e.agrupar_por_letras_repetidas(*(['oyc1dfqib0laro9pq2'],)), {'oyc1dfqib0laro9pq2': 2})
        self.assertEqual(e.agrupar_por_letras_repetidas(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'dukhokyfjj8qfh__hv_2pur3j8kt5-lf': 5, 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i': 5, 'k4cm7q26gh0ejs7b-8tf4wdxek': 2})

    def test_agrupar_por_palabras_alfabeticas(self):
        self.assertEqual(e.agrupar_por_palabras_alfabeticas(*([''],)), {True: 0, False: 1})
        self.assertEqual(e.agrupar_por_palabras_alfabeticas(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {True: 4, False: 11})
        self.assertEqual(e.agrupar_por_palabras_alfabeticas(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {True: 1, False: 16})
        self.assertEqual(e.agrupar_por_palabras_alfabeticas(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {True: 0, False: 11})
        self.assertEqual(e.agrupar_por_palabras_alfabeticas(*(['oyc1dfqib0laro9pq2'],)), {True: 0, False: 1})
        self.assertEqual(e.agrupar_por_palabras_alfabeticas(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {True: 0, False: 5})

    def test_agrupar_por_palabras_con_repetida(self):
        self.assertEqual(e.agrupar_por_palabras_con_repetida(*([''],)), {True: 0, False: 1})
        self.assertEqual(e.agrupar_por_palabras_con_repetida(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {True: 10, False: 5})
        self.assertEqual(e.agrupar_por_palabras_con_repetida(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {True: 9, False: 8})
        self.assertEqual(e.agrupar_por_palabras_con_repetida(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {True: 6, False: 5})
        self.assertEqual(e.agrupar_por_palabras_con_repetida(*(['oyc1dfqib0laro9pq2'],)), {True: 1, False: 0})
        self.assertEqual(e.agrupar_por_palabras_con_repetida(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {True: 3, False: 2})

    def test_unir_con_separador(self):
        self.assertEqual(e.unir_con_separador(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 'ar69-_t__wo_7rr你好世界r-1r86xmvhiihza8fi0k9r20i97-c7_ji-3r1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-kr1fp3k6rsr6g1pj8blgl2c57t66tqzf18raarldteon4525rf7sup1dc')
        self.assertEqual(e.unir_con_separador(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '\nmtlude20tdr-mwkh3j40qx97rccgy13pz0vncul89uuk_470_jrdvmtlude20tdr-mw1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_mtlude20tdr-mwaamtlude20tdr-mwia9tj632euzy-rjccklp53mtlude20tdr-mwn2izdu9bunueqmu-37qvhkcamtlude20tdr-mwzltbc219mtlude20tdr-mwxevu4i5laumtlude20tdr-mw4cym6ek6u8w-8bn')
        self.assertEqual(e.unir_con_separador(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), 'áéíóúñÁÉÍÓÚÑüÜec861g82hejr2bis5vmdc1bn\n')
        self.assertEqual(e.unir_con_separador(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`aba!@#$%^&*()_+{}[]|:;<>?,./~`b!@#$%^&*()_+{}[]|:;<>?,./~`5qjfbihpl62tfoxzukelfpvve9z!@#$%^&*()_+{}[]|:;<>?,./~`g1cxb!@#$%^&*()_+{}[]|:;<>?,./~`\\!@#$%^&*()_+{}[]|:;<>?,./~`6')
        self.assertEqual(e.unir_con_separador(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`xitk0obbvsz_n!@#$%^&*()_+{}[]|:;<>?,./~`   !@#$%^&*()_+{}[]|:;<>?,./~`0!@#$%^&*()_+{}[]|:;<>?,./~`6idg8wyk6')
        self.assertEqual(e.unir_con_separador(*(['nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul', 'b-y3', 'acy04p9o3sg8cde3ww6jdbcr3m6', '', '\\', '-1', 'xgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv', '12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnq', '72vxnyyfl', 'tfyrqd61i', '0', 'aa', '11c-qz_msqh3ro60dbcyrh', 'qov2yyuu092089m'], 'khhlhk')), 'nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdulkhhlhkb-y3khhlhkacy04p9o3sg8cde3ww6jdbcr3m6khhlhkkhhlhk\\khhlhk-1khhlhkxgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkvkhhlhk12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnqkhhlhk72vxnyyflkhhlhktfyrqd61ikhhlhk0khhlhkaakhhlhk11c-qz_msqh3ro60dbcyrhkhhlhkqov2yyuu092089m')

    def test_unir_al_reves(self):
        self.assertEqual(e.unir_al_reves(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 'ldteon4525rf7sup1dcraar6g1pj8blgl2c57t66tqzf18r1fp3k6rsr1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-kr20i97-c7_ji-3r86xmvhiihza8fi0k9r-1r你好世界rr69-_t__wo_7ra')
        self.assertEqual(e.unir_al_reves(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '4cym6ek6u8w-8bnmtlude20tdr-mwxevu4i5laumtlude20tdr-mwzltbc219mtlude20tdr-mwn2izdu9bunueqmu-37qvhkcamtlude20tdr-mwia9tj632euzy-rjccklp53mtlude20tdr-mwaamtlude20tdr-mw1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_mtlude20tdr-mwkh3j40qx97rccgy13pz0vncul89uuk_470_jrdvmtlude20tdr-mw\n')
        self.assertEqual(e.unir_al_reves(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), '\nec861g82hejr2bis5vmdc1bnáéíóúñÁÉÍÓÚÑüÜ')
        self.assertEqual(e.unir_al_reves(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '6!@#$%^&*()_+{}[]|:;<>?,./~`\\!@#$%^&*()_+{}[]|:;<>?,./~`g1cxb!@#$%^&*()_+{}[]|:;<>?,./~`5qjfbihpl62tfoxzukelfpvve9z!@#$%^&*()_+{}[]|:;<>?,./~`b!@#$%^&*()_+{}[]|:;<>?,./~`aba!@#$%^&*()_+{}[]|:;<>?,./~`\n')
        self.assertEqual(e.unir_al_reves(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '6idg8wyk6!@#$%^&*()_+{}[]|:;<>?,./~`0!@#$%^&*()_+{}[]|:;<>?,./~`   !@#$%^&*()_+{}[]|:;<>?,./~`xitk0obbvsz_n!@#$%^&*()_+{}[]|:;<>?,./~`\n')
        self.assertEqual(e.unir_al_reves(*(['nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul', 'b-y3', 'acy04p9o3sg8cde3ww6jdbcr3m6', '', '\\', '-1', 'xgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv', '12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnq', '72vxnyyfl', 'tfyrqd61i', '0', 'aa', '11c-qz_msqh3ro60dbcyrh', 'qov2yyuu092089m'], 'khhlhk')), 'qov2yyuu092089mkhhlhk11c-qz_msqh3ro60dbcyrhkhhlhkaakhhlhk0khhlhktfyrqd61ikhhlhk72vxnyyflkhhlhk12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnqkhhlhkxgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkvkhhlhk-1khhlhk\\khhlhkkhhlhkacy04p9o3sg8cde3ww6jdbcr3m6khhlhkb-y3khhlhknyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul')

    def test_alternar_dos_listas(self):
        self.assertEqual(e.alternar_dos_listas(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), '",\\,aba,v3cu8t05bu7w,dyr3vrl34w_5m3dy,,2wc-s0gue44lm0mhlquasznpy66s,3bv83uwrawe2878kyy0abiltpf-,🚀⚡🧠,aba,1234567890,jpv27fijy12bv4pk-kljyat5dzq9,\n,9wg,   ,fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3')
        self.assertEqual(e.alternar_dos_listas(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), '\n,66wia_5c61,-5htk0ylf7dxiyrpfvpr,k9kkai8_-3xt0l4, ,af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_,\t,aa,wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q,xf4,🚀⚡🧠,áéíóúñÁÉÍÓÚÑüÜ')
        self.assertEqual(e.alternar_dos_listas(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), 'c2hpnoh_5f560r-9sxwiw8nz6qgzdyy,   ,bc24wfvi-7-6i1l0f,7sklcp1n1f51ge9fyz6u,0,   ,vz2qqz_p5go1u79,b,m1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n,pw00lif4yzrywqs3a3gb2ifyfser3jfeh,2')
        self.assertEqual(e.alternar_dos_listas(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), "0,x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m,lfe4_rou,vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo,\t,aa,2v7vq84agaw,_12j8_8iga,l3t2f_g-8pnmfjf9mcles,🚀⚡🧠,aba,'")
        self.assertEqual(e.alternar_dos_listas(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), 'v-,kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r,\r\n,m7_,,5i_n560wnvf0w5g2crghbz,rlhccrg7zlo-txsidkx2p6z, ,wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918,fnwkkur8-xx_u0ne1ir4,w32lbh7j4va55m210t')
        self.assertEqual(e.alternar_dos_listas(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), 'eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur,cnkvsm0ef467espspmfrimtx8bwl89x951j-v,n86nvei,jb3seylu_tl5y4rop69-4ljoshfgftpy,p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_,8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw,\r\n,3223eq9r26q1ze56rmcgl0wdssi2ea2lex')

    def test_pegado_solo_vivos(self):
        self.assertEqual(e.pegado_solo_vivos(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 'ar69-_t__wo_7r你好世界r-1r86xmvhiihza8fi0k9r20i97-c7_ji-3r1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-kr1fp3k6rsr6g1pj8blgl2c57t66tqzf18raarldteon4525rf7sup1dc')
        self.assertEqual(e.pegado_solo_vivos(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdvmtlude20tdr-mw1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_mtlude20tdr-mwaamtlude20tdr-mwia9tj632euzy-rjccklp53mtlude20tdr-mwn2izdu9bunueqmu-37qvhkcamtlude20tdr-mwzltbc219mtlude20tdr-mwxevu4i5laumtlude20tdr-mw4cym6ek6u8w-8bn')
        self.assertEqual(e.pegado_solo_vivos(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), 'áéíóúñÁÉÍÓÚÑüÜ')
        self.assertEqual(e.pegado_solo_vivos(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), 'aba!@#$%^&*()_+{}[]|:;<>?,./~`b!@#$%^&*()_+{}[]|:;<>?,./~`5qjfbihpl62tfoxzukelfpvve9z!@#$%^&*()_+{}[]|:;<>?,./~`g1cxb!@#$%^&*()_+{}[]|:;<>?,./~`\\!@#$%^&*()_+{}[]|:;<>?,./~`6')
        self.assertEqual(e.pegado_solo_vivos(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), 'xitk0obbvsz_n!@#$%^&*()_+{}[]|:;<>?,./~`0!@#$%^&*()_+{}[]|:;<>?,./~`6idg8wyk6')
        self.assertEqual(e.pegado_solo_vivos(*(['nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul', 'b-y3', 'acy04p9o3sg8cde3ww6jdbcr3m6', '', '\\', '-1', 'xgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv', '12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnq', '72vxnyyfl', 'tfyrqd61i', '0', 'aa', '11c-qz_msqh3ro60dbcyrh', 'qov2yyuu092089m'], 'khhlhk')), 'nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdulkhhlhkb-y3khhlhkacy04p9o3sg8cde3ww6jdbcr3m6khhlhk\\khhlhk-1khhlhkxgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkvkhhlhk12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnqkhhlhk72vxnyyflkhhlhktfyrqd61ikhhlhk0khhlhkaakhhlhk11c-qz_msqh3ro60dbcyrhkhhlhkqov2yyuu092089m')

    def test_unir_unicas(self):
        self.assertEqual(e.unir_unicas(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 'ar69-_t__wo_7rr你好世界r-1r86xmvhiihza8fi0k9r20i97-c7_ji-3r1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-kr1fp3k6rsr6g1pj8blgl2c57t66tqzf18raarldteon4525rf7sup1dc')
        self.assertEqual(e.unir_unicas(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '\nmtlude20tdr-mwkh3j40qx97rccgy13pz0vncul89uuk_470_jrdvmtlude20tdr-mw1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_mtlude20tdr-mwaamtlude20tdr-mwia9tj632euzy-rjccklp53mtlude20tdr-mwn2izdu9bunueqmu-37qvhkcamtlude20tdr-mwzltbc219mtlude20tdr-mwxevu4i5laumtlude20tdr-mw4cym6ek6u8w-8bn')
        self.assertEqual(e.unir_unicas(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), 'áéíóúñÁÉÍÓÚÑüÜec861g82hejr2bis5vmdc1bn\n')
        self.assertEqual(e.unir_unicas(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`aba!@#$%^&*()_+{}[]|:;<>?,./~`b!@#$%^&*()_+{}[]|:;<>?,./~`5qjfbihpl62tfoxzukelfpvve9z!@#$%^&*()_+{}[]|:;<>?,./~`g1cxb!@#$%^&*()_+{}[]|:;<>?,./~`\\!@#$%^&*()_+{}[]|:;<>?,./~`6')
        self.assertEqual(e.unir_unicas(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`xitk0obbvsz_n!@#$%^&*()_+{}[]|:;<>?,./~`   !@#$%^&*()_+{}[]|:;<>?,./~`0!@#$%^&*()_+{}[]|:;<>?,./~`6idg8wyk6')
        self.assertEqual(e.unir_unicas(*(['nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul', 'b-y3', 'acy04p9o3sg8cde3ww6jdbcr3m6', '', '\\', '-1', 'xgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv', '12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnq', '72vxnyyfl', 'tfyrqd61i', '0', 'aa', '11c-qz_msqh3ro60dbcyrh', 'qov2yyuu092089m'], 'khhlhk')), 'nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdulkhhlhkb-y3khhlhkacy04p9o3sg8cde3ww6jdbcr3m6khhlhkkhhlhk\\khhlhk-1khhlhkxgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkvkhhlhk12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnqkhhlhk72vxnyyflkhhlhktfyrqd61ikhhlhk0khhlhkaakhhlhk11c-qz_msqh3ro60dbcyrhkhhlhkqov2yyuu092089m')

    def test_contar_ymostrar(self):
        self.assertEqual(e.contar_ymostrar(*([-147],)), '-147: 1')
        self.assertEqual(e.contar_ymostrar(*([-68445],)), '-68445: 1')
        self.assertEqual(e.contar_ymostrar(*([2],)), '2: 1')
        self.assertEqual(e.contar_ymostrar(*([-128],)), '-128: 1')
        self.assertEqual(e.contar_ymostrar(*([2147483647],)), '2147483647: 1')
        self.assertEqual(e.contar_ymostrar(*([''],)), ': 1')

    def test_mostrar_frecuencias_ordenado(self):
        self.assertEqual(e.mostrar_frecuencias_ordenado(*([-147],)), '-147: 1')
        self.assertEqual(e.mostrar_frecuencias_ordenado(*([-68445],)), '-68445: 1')
        self.assertEqual(e.mostrar_frecuencias_ordenado(*([2],)), '2: 1')
        self.assertEqual(e.mostrar_frecuencias_ordenado(*([-128],)), '-128: 1')
        self.assertEqual(e.mostrar_frecuencias_ordenado(*([2147483647],)), '2147483647: 1')
        self.assertEqual(e.mostrar_frecuencias_ordenado(*([''],)), ': 1')

    def test_menos_frecuente(self):
        self.assertEqual(e.menos_frecuente(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 'ar69-_t__wo_7rr你好世界r-1r86xmvhiihza8fi0k9r20i97-c7_ji-3r1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-kr1fp3k6rsr6g1pj8blgl2c57t66tqzf18raarldteon4525rf7sup1dc')
        self.assertEqual(e.menos_frecuente(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '\nmtlude20tdr-mwkh3j40qx97rccgy13pz0vncul89uuk_470_jrdvmtlude20tdr-mw1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_mtlude20tdr-mwaamtlude20tdr-mwia9tj632euzy-rjccklp53mtlude20tdr-mwn2izdu9bunueqmu-37qvhkcamtlude20tdr-mwzltbc219mtlude20tdr-mwxevu4i5laumtlude20tdr-mw4cym6ek6u8w-8bn')
        self.assertEqual(e.menos_frecuente(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), 'áéíóúñÁÉÍÓÚÑüÜec861g82hejr2bis5vmdc1bn\n')
        self.assertEqual(e.menos_frecuente(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`aba!@#$%^&*()_+{}[]|:;<>?,./~`b!@#$%^&*()_+{}[]|:;<>?,./~`5qjfbihpl62tfoxzukelfpvve9z!@#$%^&*()_+{}[]|:;<>?,./~`g1cxb!@#$%^&*()_+{}[]|:;<>?,./~`\\!@#$%^&*()_+{}[]|:;<>?,./~`6')
        self.assertEqual(e.menos_frecuente(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`xitk0obbvsz_n!@#$%^&*()_+{}[]|:;<>?,./~`   !@#$%^&*()_+{}[]|:;<>?,./~`0!@#$%^&*()_+{}[]|:;<>?,./~`6idg8wyk6')
        self.assertEqual(e.menos_frecuente(*(['nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul', 'b-y3', 'acy04p9o3sg8cde3ww6jdbcr3m6', '', '\\', '-1', 'xgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv', '12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnq', '72vxnyyfl', 'tfyrqd61i', '0', 'aa', '11c-qz_msqh3ro60dbcyrh', 'qov2yyuu092089m'], 'khhlhk')), 'nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdulkhhlhkb-y3khhlhkacy04p9o3sg8cde3ww6jdbcr3m6khhlhkkhhlhk\\khhlhk-1khhlhkxgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkvkhhlhk12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnqkhhlhk72vxnyyflkhhlhktfyrqd61ikhhlhk0khhlhkaakhhlhk11c-qz_msqh3ro60dbcyrhkhhlhkqov2yyuu092089m')

    def test_pegar_en_parejas(self):
        self.assertEqual(e.pegar_en_parejas(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 'a-69-_t__wo_7r-你好世界r-1-86xmvhiihza8fi0k9r20i97-c7_ji-3-1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-kr1fp3k6rs-6g1pj8blgl2c57t66tqzf18raa-ldteon4525rf7sup1dc')
        self.assertEqual(e.pegar_en_parejas(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '\n-kh3j40qx97rccgy13pz0vncul89uuk_470_jrdvmtlude20tdr-mw1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_-aamtlude20tdr-mwia9tj632euzy-rjccklp53-n2izdu9bunueqmu-37qvhkcamtlude20tdr-mwzltbc219-xevu4i5laumtlude20tdr-mw4cym6ek6u8w-8bn')
        self.assertEqual(e.pegar_en_parejas(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), 'áéíóúñÁÉÍÓÚÑüÜ-\n')
        self.assertEqual(e.pegar_en_parejas(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n-aba!@#$%^&*()_+{}[]|:;<>?,./~`b-5qjfbihpl62tfoxzukelfpvve9z!@#$%^&*()_+{}[]|:;<>?,./~`g1cxb-\\!@#$%^&*()_+{}[]|:;<>?,./~`6')
        self.assertEqual(e.pegar_en_parejas(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n-xitk0obbvsz_n!@#$%^&*()_+{}[]|:;<>?,./~`   -0!@#$%^&*()_+{}[]|:;<>?,./~`6idg8wyk6')
        self.assertEqual(e.pegar_en_parejas(*(['nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul', 'b-y3', 'acy04p9o3sg8cde3ww6jdbcr3m6', '', '\\', '-1', 'xgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv', '12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnq', '72vxnyyfl', 'tfyrqd61i', '0', 'aa', '11c-qz_msqh3ro60dbcyrh', 'qov2yyuu092089m'], 'khhlhk')), 'nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul-b-y3khhlhkacy04p9o3sg8cde3ww6jdbcr3m6-khhlhk\\--1khhlhkxgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv-12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnqkhhlhk72vxnyyfl-tfyrqd61ikhhlhk0-aakhhlhk11c-qz_msqh3ro60dbcyrh-qov2yyuu092089m')

    def test_cadena_de_prefijos(self):
        self.assertEqual(e.cadena_de_prefijos(*(' ', 'gf_')), ' ')
        self.assertEqual(e.cadena_de_prefijos(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), 'vs3r57q34lehqeu5s5yyn04f8kf514qv3s3r57q34lehqeu5s5yyn04f8kf514qv3s')
        self.assertEqual(e.cadena_de_prefijos(*(' ', 'i54')), ' ')
        self.assertEqual(e.cadena_de_prefijos(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), '0')
        self.assertEqual(e.cadena_de_prefijos(*('a', 'aba')), 'a')
        self.assertEqual(e.cadena_de_prefijos(*('"', '你好世界')), '"')

    def test_cadena_de_sufijos(self):
        self.assertEqual(e.cadena_de_sufijos(*(' ', 'gf_')), ' ')
        self.assertEqual(e.cadena_de_sufijos(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), 'v3ss3r57q34lehqeu5s5yyn04f8kf514q3ss3r57q34lehqeu5s5yyn04f8kf514qs')
        self.assertEqual(e.cadena_de_sufijos(*(' ', 'i54')), ' ')
        self.assertEqual(e.cadena_de_sufijos(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), '0')
        self.assertEqual(e.cadena_de_sufijos(*('a', 'aba')), 'a')
        self.assertEqual(e.cadena_de_sufijos(*('"', '你好世界')), '"')

    def test_unir_ventana_medias(self):
        self.assertEqual(e.unir_ventana_medias(*([-147],)), '')
        self.assertEqual(e.unir_ventana_medias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), '-32724; -80; -9223372036854775932; -9223372036854775810; 22; -2147483624; -2147520202; -36689; -6653; -6456; -2147483586; -9223372039002259456; -9223372034707292161; 2147483569; -161; -103; -145; 57128; 57293; -88; -38742; -1038614; -1000002; 2147483645')
        self.assertEqual(e.unir_ventana_medias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), '53; 1000014; 1086684; 86624; -124; 42426; 42462; -30; 90559; 9223372036854866368; 9223372036854775866; 209; 245; 135; 160; 52180; -9223372036854723748; -9223372036854775909; -184; -33001; 9223372036854742889; 9223372036854775679; 86388; 86573; 3; 34')
        self.assertEqual(e.unir_ventana_medias(*([-79037],)), '')
        self.assertEqual(e.unir_ventana_medias(*([49383],)), '')
        self.assertEqual(e.unir_ventana_medias(*([85629],)), '')

    def test_prefixo_acumulado(self):
        self.assertEqual(e.prefixo_acumulado(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 'aa')), '-81716aa-136884aa-2147620532aa-2147620531aa-2147681662aa-2147771200aa-2147771184aa-2146771184aa-2146771191aa-2146771186aa-2146771041aa-2146731413aa-2146731415aa-2146731543aa-2146758997aa-2146758955aa-2146758957aa-2146704945')
        self.assertEqual(e.prefixo_acumulado(*([99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], '   ')), '99989   107047   165393   165403   -9223372036854610405   -9223372036854643173   -9223372036854643129   -9223372036854643253')
        self.assertEqual(e.prefixo_acumulado(*([115, 100, 0, 1000000, -32768, -89, 109, -32], "'")), "115'215'215'1000215'967447'967358'967467'967435")
        self.assertEqual(e.prefixo_acumulado(*([-93, 104, -6, -128, -90974, 111, -1000000, 30400, 9223372036854775807, -14889, -35031, 120], 'pe840cv')), '-93pe840cv11pe840cv5pe840cv-123pe840cv-91097pe840cv-90986pe840cv-1090986pe840cv-1060586pe840cv9223372036853715221pe840cv9223372036853700332pe840cv9223372036853665301pe840cv9223372036853665421')
        self.assertEqual(e.prefixo_acumulado(*([0, -1, -128, 28717, 127, 32767, 32767, -32768, -8, 32767, -142, -32768, -30522, -19872, -30, 42, -2], 'wtf')), '0wtf-1wtf-129wtf28588wtf28715wtf61482wtf94249wtf61481wtf61473wtf94240wtf94098wtf61330wtf30808wtf10936wtf10906wtf10948wtf10946')
        self.assertEqual(e.prefixo_acumulado(*([-4296, -95, 10665, -40, 0, -1, -5885, -127], '🚀⚡🧠')), '-4296🚀⚡🧠-4391🚀⚡🧠6274🚀⚡🧠6234🚀⚡🧠6234🚀⚡🧠6233🚀⚡🧠348🚀⚡🧠221')

    def test_invertir_cada_palabra_h(self):
        self.assertEqual(e.invertir_cada_palabra_h(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 'ar7_ow__t_-96rr界世好你r1-r9k0if8azhiihvmx68r3-ij_7c-79i02rk-ux4dbr2-1xepq5y8h3bgvd893m4i49_ms1rsr6k3pf1r81fzqt66t75c2lglb8jp1g6raarcd1pus7fr5254noetdl')
        self.assertEqual(e.invertir_cada_palabra_h(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '\nmtlude20tdr-mwvdrj_074_kuu98lucnv0zp31ygccr79xq04j3hkmtlude20tdr-mw_a1uz5wx8-zl9ncfy8b8gxd8r_4ctjkox4kihq1mtlude20tdr-mwaamtlude20tdr-mw35plkccjr-yzue236jt9aimtlude20tdr-mwackhvq73-umqeunub9udzi2nmtlude20tdr-mw912cbtlzmtlude20tdr-mwual5i4uvexmtlude20tdr-mwnb8-w8u6ke6myc4')
        self.assertEqual(e.invertir_cada_palabra_h(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), 'ÜüÑÚÓÍÉÁñúóíéáec861g82hejr2bis5vmdc1bn\n')
        self.assertEqual(e.invertir_cada_palabra_h(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`aba!@#$%^&*()_+{}[]|:;<>?,./~`b!@#$%^&*()_+{}[]|:;<>?,./~`z9evvpflekuzxoft26lphibfjq5!@#$%^&*()_+{}[]|:;<>?,./~`bxc1g!@#$%^&*()_+{}[]|:;<>?,./~`\\!@#$%^&*()_+{}[]|:;<>?,./~`6')
        self.assertEqual(e.invertir_cada_palabra_h(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`n_zsvbbo0ktix!@#$%^&*()_+{}[]|:;<>?,./~`   !@#$%^&*()_+{}[]|:;<>?,./~`0!@#$%^&*()_+{}[]|:;<>?,./~`6kyw8gdi6')
        self.assertEqual(e.invertir_cada_palabra_h(*(['nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul', 'b-y3', 'acy04p9o3sg8cde3ww6jdbcr3m6', '', '\\', '-1', 'xgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv', '12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnq', '72vxnyyfl', 'tfyrqd61i', '0', 'aa', '11c-qz_msqh3ro60dbcyrh', 'qov2yyuu092089m'], 'khhlhk')), 'ludr1zbgz2zyl0_ladncpfkvcpj5i1nqyynkhhlhk3y-bkhhlhk6m3rcbdj6ww3edc8gs3o9p40ycakhhlhkkhhlhk\\khhlhk1-khhlhkvkb41zw5jllvydkuhj006faa0-ove_ptzqljwgxkhhlhkqngp8pt59fsuw4_kp1pzr_r_jdzezgv9e21khhlhklfyynxv27khhlhki16dqryftkhhlhk0khhlhkaakhhlhkhrycbd06or3hqsm_zq-c11khhlhkm980290uuyy2voq')

    def test_palabras_mayor_a_separador(self):
        self.assertEqual(e.palabras_mayor_a_separador(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], 35, 'a')), '')
        self.assertEqual(e.palabras_mayor_a_separador(*([' ', '1234567890'], 102, 'áéíóúñÁÉÍÓÚÑüÜ')), '')
        self.assertEqual(e.palabras_mayor_a_separador(*(['"', 'mny116b614j', 'symkrh8lk36ww0ddplzizfj9whb1y', '6nlsjmgxjtijqb12set4nm4xdyriwg9t0xre-j'], -68, '3wjf6im-evbd9jh212fxad')), '"3wjf6im-evbd9jh212fxadmny116b614j3wjf6im-evbd9jh212fxadsymkrh8lk36ww0ddplzizfj9whb1y3wjf6im-evbd9jh212fxad6nlsjmgxjtijqb12set4nm4xdyriwg9t0xre-j')
        self.assertEqual(e.palabras_mayor_a_separador(*(['2vjskddb-3', 'zysfhsl', '8n54a', 'g5i4krt-m', "'", 'y447bwx'], False, 'yk7t29vh')), "2vjskddb-3yk7t29vhzysfhslyk7t29vh8n54ayk7t29vhg5i4krt-myk7t29vh'yk7t29vhy447bwx")
        self.assertEqual(e.palabras_mayor_a_separador(*(['áéíóúñÁÉÍÓÚÑüÜ', 'qbk1-', 'tmn25v02hk684shb8ocwbrhij98_fo7hnl_uwnz', 'k-ri99bonak51a7ueu4vlbni32wmw1qifjy0-xb', '\t', '0', 'n1hl28w4as', 'f5texaprl8fcm_3fb1g'], 86162, "'")), '')
        self.assertEqual(e.palabras_mayor_a_separador(*(['0lys55w_vc41tg_jlw2h36lxo6', '"', 'vdw', 'aa', '"', ' ', 'fc9i2om_dvsqzpoxh3y9quq1kr-0b7pit2', '🚀⚡🧠', 'xd20dxk0lp_xd030hbv7m', 'áéíóúñÁÉÍÓÚÑüÜ', 'z0ylp2wr0d07za7'], 9223372036854775807, 'myf4r3fu-gilmladgu8s1y')), '')

    def test_unir_numericos(self):
        self.assertEqual(e.unir_numericos(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 'aa')), '-81716aa-55168aa-2147483648aa1aa-61131aa-89538aa16aa1000000aa-7aa5aa145aa39628aa-2aa-128aa-27454aa42aa-2aa54012')
        self.assertEqual(e.unir_numericos(*([99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], '   ')), '99989   7058   58346   10   -9223372036854775808   -32768   44   -124')
        self.assertEqual(e.unir_numericos(*([115, 100, 0, 1000000, -32768, -89, 109, -32], "'")), "115'100'0'1000000'-32768'-89'109'-32")
        self.assertEqual(e.unir_numericos(*([-93, 104, -6, -128, -90974, 111, -1000000, 30400, 9223372036854775807, -14889, -35031, 120], 'pe840cv')), '-93pe840cv104pe840cv-6pe840cv-128pe840cv-90974pe840cv111pe840cv-1000000pe840cv30400pe840cv9223372036854775807pe840cv-14889pe840cv-35031pe840cv120')
        self.assertEqual(e.unir_numericos(*([-56, -50243, 2, 81303, 99554, -32768, 0, 1, 80, -64, 42920, 29325, 127, 32767, -13253, 2, -2, 96, -5, 2147483647, -109, 53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], '你好世界')), '-56你好世界-50243你好世界2你好世界81303你好世界99554你好世界-32768你好世界0你好世界1你好世界80你好世界-64你好世界42920你好世界29325你好世界127你好世界32767你好世界-13253你好世界2你好世界-2你好世界96你好世界-5你好世界2147483647你好世界-109你好世界53你好世界-52你好世界-5963你好世界-56886你好世界-1你好世界-22你好世界19794你好世界2你好世界50你好世界127')
        self.assertEqual(e.unir_numericos(*([81, -10, 1, -1000000, -2485, -33702, -2492, 93435, 9223372036854775807, -2, 33, -54, 46018, 9223372036854775807, 22, -89255, 147, 66815, 21341, -1000000, -9223372036854775808, 1, 54651, -2147483648, 127, -53, -32768], '你好世界')), '81你好世界-10你好世界1你好世界-1000000你好世界-2485你好世界-33702你好世界-2492你好世界93435你好世界9223372036854775807你好世界-2你好世界33你好世界-54你好世界46018你好世界9223372036854775807你好世界22你好世界-89255你好世界147你好世界66815你好世界21341你好世界-1000000你好世界-9223372036854775808你好世界1你好世界54651你好世界-2147483648你好世界127你好世界-53你好世界-32768')

    def test_media_de_ventanas(self):
        self.assertEqual(e.media_de_ventanas(*([-147],)), '')
        self.assertEqual(e.media_de_ventanas(*([-79037],)), '')
        self.assertEqual(e.media_de_ventanas(*([49383],)), '')
        self.assertEqual(e.media_de_ventanas(*([85629],)), '')
        self.assertEqual(e.media_de_ventanas(*([59],)), '')
        self.assertEqual(e.media_de_ventanas(*([57],)), '')

    def test_separar_positivos_negativos(self):
        self.assertEqual(e.separar_positivos_negativos(*([-147],)), 'positivos::negativos:-147')
        self.assertEqual(e.separar_positivos_negativos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 'positivos:44,24,62,2147483647,57253,40,2147483647:negativos:-32768,-124,-9223372036854775808,-2,-2147483648,-36554,-135,-6518,-2147483648,-9223372036854775808,-78,-83,-20,-125,-128,-38614,-1000000,-2')
        self.assertEqual(e.separar_positivos_negativos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 'positivos:39,14,1000000,86684,42490,90561,9223372036854775807,59,150,95,40,120,52060,9223372036854775807,86516,57,88:negativos:-60,-64,-28,-2,-9223372036854775808,-101,-83,-32918,-128,-54')
        self.assertEqual(e.separar_positivos_negativos(*([-79037],)), 'positivos::negativos:-79037')
        self.assertEqual(e.separar_positivos_negativos(*([49383],)), 'positivos:49383:negativos:')
        self.assertEqual(e.separar_positivos_negativos(*([85629],)), 'positivos:85629:negativos:')

    def test_unir_por_longitud_ordenado(self):
        self.assertEqual(e.unir_por_longitud_ordenado(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 'rar-1raar你好世界r1fp3k6rsr69-_t__wo_7r20i97-c7_ji-3r86xmvhiihza8fi0k9rldteon4525rf7sup1dcr6g1pj8blgl2c57t66tqzf18r1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k')
        self.assertEqual(e.unir_por_longitud_ordenado(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '\nmtlude20tdr-mwaamtlude20tdr-mwzltbc219mtlude20tdr-mwxevu4i5laumtlude20tdr-mw4cym6ek6u8w-8bnmtlude20tdr-mwia9tj632euzy-rjccklp53mtlude20tdr-mwn2izdu9bunueqmu-37qvhkcamtlude20tdr-mwkh3j40qx97rccgy13pz0vncul89uuk_470_jrdvmtlude20tdr-mw1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_')
        self.assertEqual(e.unir_por_longitud_ordenado(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), '\nec861g82hejr2bis5vmdc1bnáéíóúñÁÉÍÓÚÑüÜ')
        self.assertEqual(e.unir_por_longitud_ordenado(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`b!@#$%^&*()_+{}[]|:;<>?,./~`\\!@#$%^&*()_+{}[]|:;<>?,./~`6!@#$%^&*()_+{}[]|:;<>?,./~`aba!@#$%^&*()_+{}[]|:;<>?,./~`g1cxb!@#$%^&*()_+{}[]|:;<>?,./~`5qjfbihpl62tfoxzukelfpvve9z')
        self.assertEqual(e.unir_por_longitud_ordenado(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n!@#$%^&*()_+{}[]|:;<>?,./~`0!@#$%^&*()_+{}[]|:;<>?,./~`   !@#$%^&*()_+{}[]|:;<>?,./~`6idg8wyk6!@#$%^&*()_+{}[]|:;<>?,./~`xitk0obbvsz_n')
        self.assertEqual(e.unir_por_longitud_ordenado(*(['nyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdul', 'b-y3', 'acy04p9o3sg8cde3ww6jdbcr3m6', '', '\\', '-1', 'xgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv', '12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnq', '72vxnyyfl', 'tfyrqd61i', '0', 'aa', '11c-qz_msqh3ro60dbcyrh', 'qov2yyuu092089m'], 'khhlhk')), 'khhlhk\\khhlhk0khhlhk-1khhlhkaakhhlhkb-y3khhlhk72vxnyyflkhhlhktfyrqd61ikhhlhkqov2yyuu092089mkhhlhk11c-qz_msqh3ro60dbcyrhkhhlhkacy04p9o3sg8cde3ww6jdbcr3m6khhlhknyyqn1i5jpcvkfpcndal_0lyz2zgbz1rdulkhhlhk12e9vgzezdj_r_rzp1pk_4wusf95tp8pgnqkhhlhkxgwjlqztp_evo-0aaf600jhukdyvllj5wz14bkv')

    def test_separar_mayusculas_minusc(self):
        self.assertEqual(e.separar_mayusculas_minusc(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), ';b,d,n,a,a,y,s,r,d,t,j,z,c,z,t,b,c,l,k,y,h,z,c,m,y,g,c')
        self.assertEqual(e.separar_mayusculas_minusc(*('\x00',)), ';')
        self.assertEqual(e.separar_mayusculas_minusc(*('_flbk4gf',)), ';f,l,b,k,g,f')
        self.assertEqual(e.separar_mayusculas_minusc(*('swrb97wg1tqk3p39d5o5jhe',)), ';s,w,r,b,w,g,t,q,k,p,d,o,j,h,e')
        self.assertEqual(e.separar_mayusculas_minusc(*("'",)), ';')
        self.assertEqual(e.separar_mayusculas_minusc(*('lrw60_dh7ri49h7q_hcnf',)), ';l,r,w,d,h,r,i,h,q,h,c,n,f')

    def test_intercalar_enteros_y_palabras(self):
        self.assertEqual(e.intercalar_enteros_y_palabras(*([99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], ['5qms2j'], '6n')), '99989:5qms2j6n70586n583466n106n-92233720368547758086n-327686n446n-124')
        self.assertEqual(e.intercalar_enteros_y_palabras(*([-86480, -90672, -2, -1, 127], [' ', 'mq1663z-f6ktt_e4qju1y-rb09emv', '5r1uyyz6_-taobrtab', '0g-ybsuek44ar0cic3asyph1', 'a', 'f1stlp'], 'áéíóúñÁÉÍÓÚÑüÜ')), '-86480: áéíóúñÁÉÍÓÚÑüÜ-90672:mq1663z-f6ktt_e4qju1y-rb09emváéíóúñÁÉÍÓÚÑüÜ-2:5r1uyyz6_-taobrtabáéíóúñÁÉÍÓÚÑüÜ-1:0g-ybsuek44ar0cic3asyph1áéíóúñÁÉÍÓÚÑüÜ127:aáéíóúñÁÉÍÓÚÑüÜf1stlp')
        self.assertEqual(e.intercalar_enteros_y_palabras(*([28719, 1684, -9223372036854775808, 9223372036854775807, 66, 0, 2147483647, 122, -72841, 52, -11071, 12, -1, 91, -150, 2, -87, 112, 106, -32768, 125, 0, -9223372036854775808, -52163, 73, -103, 90091], [' '], '1ka4')), '28719: 1ka416841ka4-92233720368547758081ka492233720368547758071ka4661ka401ka421474836471ka41221ka4-728411ka4521ka4-110711ka4121ka4-11ka4911ka4-1501ka421ka4-871ka41121ka41061ka4-327681ka41251ka401ka4-92233720368547758081ka4-521631ka4731ka4-1031ka490091')
        self.assertEqual(e.intercalar_enteros_y_palabras(*([-130, -2147483648, -150, -70, -2147483648, 113, 1, 577, 66], ['kih64oht55bt', 'yw4oiaeice993y', 'zgs30ou2f8cws', 'gfvozdiipy', '\r\n'], '\r\n')), '-130:kih64oht55bt\r\n-2147483648:yw4oiaeice993y\r\n-150:zgs30ou2f8cws\r\n-70:gfvozdiipy\r\n-2147483648:\r\n\r\n113\r\n1\r\n577\r\n66')
        self.assertEqual(e.intercalar_enteros_y_palabras(*([2147483647, -67706, -44170, -103, 70, 9223372036854775807, 28, 27643, 137, -10, 1000000, 118, 12, -64, 127, -63718], ['tx6uh6c', 'u9jpsytmvkp8hs65'], '')), '2147483647:tx6uh6c-67706:u9jpsytmvkp8hs65-44170-1037092233720368547758072827643137-10100000011812-64127-63718')
        self.assertEqual(e.intercalar_enteros_y_palabras(*([-95289], ["'", '-1', '\t', '5aagem12saebdzqzx4qi7s37opjfhm5nr', 'z4kf9bhxa77yz5o46wuxt774od'], 'j4nxsj8kshqr3hr7oav_2j0')), "-95289:'j4nxsj8kshqr3hr7oav_2j0-1j4nxsj8kshqr3hr7oav_2j0\tj4nxsj8kshqr3hr7oav_2j05aagem12saebdzqzx4qi7s37opjfhm5nrj4nxsj8kshqr3hr7oav_2j0z4kf9bhxa77yz5o46wuxt774od")

    def test_cadena_de_productos(self):
        self.assertEqual(e.cadena_de_productos(*([99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], '   ')), '99989   705722362   41176076933252   411760769332520   -3797822765735374497719626403676160   124447056387616751541276717995660410880   5475670481055137067816175591809058078720   -678983139650836996409205773384323201761280')
        self.assertEqual(e.cadena_de_productos(*([115, 100, 0, 1000000, -32768, -89, 109, -32], "'")), "115'11500'0'0'0'0'0'0")
        self.assertEqual(e.cadena_de_productos(*([-56, -50243, 2, 81303, 99554, -32768, 0, 1, 80, -64, 42920, 29325, 127, 32767, -13253, 2, -2, 96, -5, 2147483647, -109, 53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], '你好世界')), '-56你好世界2813608你好世界5627216你好世界457509542448你好世界45546904988868192你好世界-1492480982675232915456你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0你好世界0')
        self.assertEqual(e.cadena_de_productos(*([0, -1, -128, 28717, 127, 32767, 32767, -32768, -8, 32767, -142, -32768, -30522, -19872, -30, 42, -2], 'wtf')), '0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0wtf0')
        self.assertEqual(e.cadena_de_productos(*([-4296, -95, 10665, -40, 0, -1, -5885, -127], '🚀⚡🧠')), '-4296🚀⚡🧠408120🚀⚡🧠4352599800🚀⚡🧠-174103992000🚀⚡🧠0🚀⚡🧠0🚀⚡🧠0🚀⚡🧠0')
        self.assertEqual(e.cadena_de_productos(*([33, 81, 8, 13080, -87293], 'aba')), '33aba2673aba21384aba279702720aba-24416089536960')

    def test_unir_por_duplicados_eliminados_vecinos(self):
        self.assertEqual(e.unir_por_duplicados_eliminados_vecinos(*([-81716, -55168, -2147483648, 1, -61131, -89538, 16, 1000000, -7, 5, 145, 39628, -2, -128, -27454, 42, -2, 54012], 'aa')), '-81716aa-55168aa-2147483648aa1aa-61131aa-89538aa16aa1000000aa-7aa5aa145aa39628aa-2aa-128aa-27454aa42aa-2aa54012')
        self.assertEqual(e.unir_por_duplicados_eliminados_vecinos(*([99989, 7058, 58346, 10, -9223372036854775808, -32768, 44, -124], '   ')), '99989   7058   58346   10   -9223372036854775808   -32768   44   -124')
        self.assertEqual(e.unir_por_duplicados_eliminados_vecinos(*([115, 100, 0, 1000000, -32768, -89, 109, -32], "'")), "115'100'0'1000000'-32768'-89'109'-32")
        self.assertEqual(e.unir_por_duplicados_eliminados_vecinos(*([-93, 104, -6, -128, -90974, 111, -1000000, 30400, 9223372036854775807, -14889, -35031, 120], 'pe840cv')), '-93pe840cv104pe840cv-6pe840cv-128pe840cv-90974pe840cv111pe840cv-1000000pe840cv30400pe840cv9223372036854775807pe840cv-14889pe840cv-35031pe840cv120')
        self.assertEqual(e.unir_por_duplicados_eliminados_vecinos(*([-56, -50243, 2, 81303, 99554, -32768, 0, 1, 80, -64, 42920, 29325, 127, 32767, -13253, 2, -2, 96, -5, 2147483647, -109, 53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], '你好世界')), '-56你好世界-50243你好世界2你好世界81303你好世界99554你好世界-32768你好世界0你好世界1你好世界80你好世界-64你好世界42920你好世界29325你好世界127你好世界32767你好世界-13253你好世界2你好世界-2你好世界96你好世界-5你好世界2147483647你好世界-109你好世界53你好世界-52你好世界-5963你好世界-56886你好世界-1你好世界-22你好世界19794你好世界2你好世界50你好世界127')
        self.assertEqual(e.unir_por_duplicados_eliminados_vecinos(*([81, -10, 1, -1000000, -2485, -33702, -2492, 93435, 9223372036854775807, -2, 33, -54, 46018, 9223372036854775807, 22, -89255, 147, 66815, 21341, -1000000, -9223372036854775808, 1, 54651, -2147483648, 127, -53, -32768], '你好世界')), '81你好世界-10你好世界1你好世界-1000000你好世界-2485你好世界-33702你好世界-2492你好世界93435你好世界9223372036854775807你好世界-2你好世界33你好世界-54你好世界46018你好世界9223372036854775807你好世界22你好世界-89255你好世界147你好世界66815你好世界21341你好世界-1000000你好世界-9223372036854775808你好世界1你好世界54651你好世界-2147483648你好世界127你好世界-53你好世界-32768')

    def test_contar_por_longitud(self):
        self.assertEqual(e.contar_por_longitud(*([''],)), '0:1')
        self.assertEqual(e.contar_por_longitud(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), '1:3; 2:3; 3:2; 15:1; 17:1; 26:1; 30:1; 33:1; 35:1; 38:1')
        self.assertEqual(e.contar_por_longitud(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), '1:4; 2:2; 3:1; 4:1; 8:1; 10:2; 15:1; 18:1; 20:1; 26:1; 27:1; 38:1')
        self.assertEqual(e.contar_por_longitud(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), '1:3; 2:1; 12:1; 15:2; 25:1; 27:2; 29:1')
        self.assertEqual(e.contar_por_longitud(*(['oyc1dfqib0laro9pq2'],)), '18:1')
        self.assertEqual(e.contar_por_longitud(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), '1:1; 2:1; 26:1; 32:1; 38:1')

    def test_agrupar_por_inicial(self):
        self.assertEqual(e.agrupar_por_inicial(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), '\n:\n; 1:1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_; 4:4cym6ek6u8w-8bn; a:aa; i:ia9tj632euzy-rjccklp53; k:kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv; n:n2izdu9bunueqmu-37qvhkca; x:xevu4i5lau; z:zltbc219')
        self.assertEqual(e.agrupar_por_inicial(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), '\n:\n; á:áéíóúñÁÉÍÓÚÑüÜ')
        self.assertEqual(e.agrupar_por_inicial(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), ' :   ; ":"; 0:0; 1:1vb80_g_i33ca4; 2:2igvweuc9s926dckk_ebu0fck2hm2a1cs-4oguqqvr_ok; 6:6_7el93vbupfctvudlwfoqiwafvqg669d_oq4; 7:71; \\:\\; _:_9vb9gaq; i:ib5owl; y:yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1c9s926dckk_ebu0fckycu7cqu9evglu4a3kl0ofq6k6lvf; á:áéíóúñÁÉÍÓÚÑüÜ; 🚀:🚀⚡🧠c9s926dckk_ebu0fck🚀⚡🧠')
        self.assertEqual(e.agrupar_por_inicial(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n:\n; 5:5qjfbihpl62tfoxzukelfpvve9z; 6:6; \\:\\; a:aba; b:b; g:g1cxb')
        self.assertEqual(e.agrupar_por_inicial(*(['\n', 'xitk0obbvsz_n', '   ', '0', '6idg8wyk6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), '\n:\n;  :   ; 0:0; 6:6idg8wyk6; x:xitk0obbvsz_n')
        self.assertEqual(e.agrupar_por_inicial(*(['你好世界', '93b2f8va1ob2b', '1234567890', '\t', '_op-', 'iyuhg', 'sw8gb-6n', '1234567890', 'fk29cdi87_e7ngu5l_', 'dz6w7ufqqlxsz0-w-0k', '\\', '"', '06cf1nnnoew_0q-q5_uz6vro09sbuke', '92undjvbpm_w5swoxs5ni06wsksdvb', "'"], 'ibj1z8p07u9u_tfuuj4iu-cm-z9')), '\t:\t; ":"; \':\'; 0:06cf1nnnoew_0q-q5_uz6vro09sbuke; 1:1234567890ibj1z8p07u9u_tfuuj4iu-cm-z91234567890; 9:93b2f8va1ob2bibj1z8p07u9u_tfuuj4iu-cm-z992undjvbpm_w5swoxs5ni06wsksdvb; \\:\\; _:_op-; d:dz6w7ufqqlxsz0-w-0k; f:fk29cdi87_e7ngu5l_; i:iyuhg; s:sw8gb-6n; 你:你好世界')

    def test_rangos_numericos(self):
        self.assertEqual(e.rangos_numericos(*([-147],)), '')
        self.assertEqual(e.rangos_numericos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), '-9223372036854775808--2147483648--1000000--38614--36554--32768--6518--135--128--125--124--83--78--20--2-24-40-44-62-57253-2147483647')
        self.assertEqual(e.rangos_numericos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), '-9223372036854775808--32918--128--101--83--64--60--54--28--2-14-39-40-57-59-88-95-120-150-42490-52060-86516-86684-90561-1000000-9223372036854775807')
        self.assertEqual(e.rangos_numericos(*([-79037],)), '')
        self.assertEqual(e.rangos_numericos(*([49383],)), '')
        self.assertEqual(e.rangos_numericos(*([85629],)), '')

    def test_dos_punteras(self):
        self.assertEqual(e.dos_punteras(*([-147],)), '-294')
        self.assertEqual(e.dos_punteras(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), '2147450879; 42; -1000124; -9223372036854814422; -130; 64; -2147426395; -36679; -155; -6601; -16; -1; -18446744073709551616')
        self.assertEqual(e.dos_punteras(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), '127; -40; 1000057; 173200; -188; 9223372036854775743; 9572; -111; -103; -9223372036854685247; 9223372036854827867; 179; 190; 190')
        self.assertEqual(e.dos_punteras(*([-79037],)), '-158074')
        self.assertEqual(e.dos_punteras(*([49383],)), '98766')
        self.assertEqual(e.dos_punteras(*([85629],)), '171258')

    def test_es_palindromo_entero(self):
        self.assertEqual(e.es_palindromo_entero(*(-90845,)), False)
        self.assertEqual(e.es_palindromo_entero(*(True,)), True)
        self.assertEqual(e.es_palindromo_entero(*(-74,)), False)
        self.assertEqual(e.es_palindromo_entero(*(31880,)), False)
        self.assertEqual(e.es_palindromo_entero(*(-32768,)), False)
        self.assertEqual(e.es_palindromo_entero(*(-32768,)), False)

    def test_es_capicua_binario(self):
        self.assertEqual(e.es_capicua_binario(*(-90845,)), True)
        self.assertEqual(e.es_capicua_binario(*(True,)), True)
        self.assertEqual(e.es_capicua_binario(*(-74,)), True)
        self.assertEqual(e.es_capicua_binario(*(31880,)), False)
        self.assertEqual(e.es_capicua_binario(*(-32768,)), True)
        self.assertEqual(e.es_capicua_binario(*(-32768,)), True)

    def test_es_multiplo_de_9(self):
        self.assertEqual(e.es_multiplo_de_9(*(-90845,)), False)
        self.assertEqual(e.es_multiplo_de_9(*(True,)), False)
        self.assertEqual(e.es_multiplo_de_9(*(-74,)), False)
        self.assertEqual(e.es_multiplo_de_9(*(31880,)), False)
        self.assertEqual(e.es_multiplo_de_9(*(-32768,)), False)
        self.assertEqual(e.es_multiplo_de_9(*(-32768,)), False)

    def test_dígitos_unicos(self):
        self.assertEqual(e.dígitos_unicos(*([-147],)), {1, 4, 7})
        self.assertEqual(e.dígitos_unicos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), {0, 1, 2, 3, 4, 5, 6, 7, 8, 9})
        self.assertEqual(e.dígitos_unicos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), {0, 1, 2, 3, 4, 5, 6, 7, 8, 9})
        self.assertEqual(e.dígitos_unicos(*([-79037],)), {0, 9, 3, 7})
        self.assertEqual(e.dígitos_unicos(*([49383],)), {8, 9, 3, 4})
        self.assertEqual(e.dígitos_unicos(*([85629],)), {2, 5, 6, 8, 9})

    def test_suma_prefijo_digitos(self):
        self.assertEqual(e.suma_prefijo_digitos(*([-147],)), [12])
        self.assertEqual(e.suma_prefijo_digitos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [26, 34, 41, 130, 132, 138, 185, 208, 217, 237, 245, 292, 381, 427, 442, 453, 455, 463, 485, 489, 500, 522, 523, 525, 571])
        self.assertEqual(e.suma_prefijo_digitos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [12, 17, 18, 50, 56, 66, 85, 95, 97, 118, 206, 220, 226, 240, 244, 247, 260, 349, 351, 362, 385, 473, 484, 510, 522, 531, 547])
        self.assertEqual(e.suma_prefijo_digitos(*([-79037],)), [26])
        self.assertEqual(e.suma_prefijo_digitos(*([49383],)), [27])
        self.assertEqual(e.suma_prefijo_digitos(*([85629],)), [30])

    def test_inverso_decimal_hex(self):
        self.assertEqual(e.inverso_decimal_hex(*(-90845,)), 905825)
        self.assertEqual(e.inverso_decimal_hex(*(True,)), 1)
        self.assertEqual(e.inverso_decimal_hex(*(-74,)), 164)
        self.assertEqual(e.inverso_decimal_hex(*(31880,)), 35015)
        self.assertEqual(e.inverso_decimal_hex(*(-32768,)), 8)
        self.assertEqual(e.inverso_decimal_hex(*(-32768,)), 8)

    def test_invertir_digitos(self):
        self.assertEqual(e.invertir_digitos(*(-90845,)), 54809)
        self.assertEqual(e.invertir_digitos(*(True,)), 1)
        self.assertEqual(e.invertir_digitos(*(-74,)), 47)
        self.assertEqual(e.invertir_digitos(*(31880,)), 8813)
        self.assertEqual(e.invertir_digitos(*(-32768,)), 86723)
        self.assertEqual(e.invertir_digitos(*(-32768,)), 86723)

    def test_numero_de_digitos_invertidos(self):
        self.assertEqual(e.numero_de_digitos_invertidos(*(-90845,)), 54809)
        self.assertEqual(e.numero_de_digitos_invertidos(*(True,)), 1)
        self.assertEqual(e.numero_de_digitos_invertidos(*(-74,)), 47)
        self.assertEqual(e.numero_de_digitos_invertidos(*(31880,)), 8813)
        self.assertEqual(e.numero_de_digitos_invertidos(*(-32768,)), 86723)
        self.assertEqual(e.numero_de_digitos_invertidos(*(-32768,)), 86723)

    def test_duplicados_en_lista(self):
        self.assertEqual(e.duplicados_en_lista(*([-147],)), {})
        self.assertEqual(e.duplicados_en_lista(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), {'-9223372036854775808': 2, '-2': 2, '-2147483648': 2, '2147483647': 2})
        self.assertEqual(e.duplicados_en_lista(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), {'9223372036854775807': 2})
        self.assertEqual(e.duplicados_en_lista(*([-79037],)), {})
        self.assertEqual(e.duplicados_en_lista(*([49383],)), {})
        self.assertEqual(e.duplicados_en_lista(*([85629],)), {})

    def test_palabras_mas_largas_n(self):
        self.assertEqual(e.palabras_mas_largas_n(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), {})
        self.assertEqual(e.palabras_mas_largas_n(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), {'!@#$%^&*()_+{}[]|:;<>?,./~`': 1, 'xzt6b5xc4bb7r_z7g2gh18rp': 1, 'gavxld8fmm4_g-nx6': 1, '   ': 1, 'aa': 1})
        self.assertEqual(e.palabras_mas_largas_n(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), {'845vqjivq9w44nk_0y6s0fobd3-72v': 1, 'wlopc-1yt6m9e4vltlqk': 1, 'xtel2gsau00v89_0': 1, '\\': 1})
        self.assertEqual(e.palabras_mas_largas_n(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), {'u2p4gqv_ez4t4d1qld-ujbfbpha0': 1, 'px0kq_zhaud4k8n-zg4y8hqip': 1, 'qjfbihpl62tfoxzukelfpvv': 1, 'áéíóúñÁÉÍÓÚÑüÜ': 1})
        self.assertEqual(e.palabras_mas_largas_n(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), {'!@#$%^&*()_+{}[]|:;<>?,./~`': 1, 'lm95g8o-j': 1, 'azzu': 1, 'gsuh': 1, '你好世界': 1, '58p': 1, '-1': 1, ' ': 1})
        self.assertEqual(e.palabras_mas_largas_n(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), {})

    def test_contar_subarrays_suma_cero(self):
        self.assertEqual(e.contar_subarrays_suma_cero(*([-147],)), 0)
        self.assertEqual(e.contar_subarrays_suma_cero(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.contar_subarrays_suma_cero(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.contar_subarrays_suma_cero(*([-79037],)), 0)
        self.assertEqual(e.contar_subarrays_suma_cero(*([49383],)), 0)
        self.assertEqual(e.contar_subarrays_suma_cero(*([85629],)), 0)

    def test_subarray_suma_objetivo(self):
        self.assertEqual(e.subarray_suma_objetivo(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), False)
        self.assertEqual(e.subarray_suma_objetivo(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), False)
        self.assertEqual(e.subarray_suma_objetivo(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), True)
        self.assertEqual(e.subarray_suma_objetivo(*([58, -105, -30, -89828, 1, 2], 46)), False)
        self.assertEqual(e.subarray_suma_objetivo(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), False)
        self.assertEqual(e.subarray_suma_objetivo(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), False)

    def test_max_prod_3_entero(self):
        self.assertEqual(e.max_prod_3_entero(*([-147],)), 0)
        self.assertEqual(e.max_prod_3_entero(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 182687704581292273045225988223691725599049515008)
        self.assertEqual(e.max_prod_3_entero(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 85070591730234615847396907784232501249000000)
        self.assertEqual(e.max_prod_3_entero(*([-79037],)), 0)
        self.assertEqual(e.max_prod_3_entero(*([49383],)), 0)
        self.assertEqual(e.max_prod_3_entero(*([85629],)), 0)

    def test_mayor_subarray_positivo(self):
        self.assertEqual(e.mayor_subarray_positivo(*([-147],)), 0)
        self.assertEqual(e.mayor_subarray_positivo(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4293985537)
        self.assertEqual(e.mayor_subarray_positivo(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036856101341)
        self.assertEqual(e.mayor_subarray_positivo(*([-79037],)), 0)
        self.assertEqual(e.mayor_subarray_positivo(*([49383],)), 49383)
        self.assertEqual(e.mayor_subarray_positivo(*([85629],)), 85629)

    def test_max_subarray_suma(self):
        self.assertEqual(e.max_subarray_suma(*([-147],)), -147)
        self.assertEqual(e.max_subarray_suma(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4293985537)
        self.assertEqual(e.max_subarray_suma(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036856101341)
        self.assertEqual(e.max_subarray_suma(*([-79037],)), -79037)
        self.assertEqual(e.max_subarray_suma(*([49383],)), 49383)
        self.assertEqual(e.max_subarray_suma(*([85629],)), 85629)

    def test_minimo_subarray_suma(self):
        self.assertEqual(e.minimo_subarray_suma(*([-147],)), -147)
        self.assertEqual(e.minimo_subarray_suma(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -18446744078004594883)
        self.assertEqual(e.minimo_subarray_suma(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854808910)
        self.assertEqual(e.minimo_subarray_suma(*([-79037],)), -79037)
        self.assertEqual(e.minimo_subarray_suma(*([49383],)), 49383)
        self.assertEqual(e.minimo_subarray_suma(*([85629],)), 85629)

    def test_longitud_max_subarray_suma_k(self):
        self.assertEqual(e.longitud_max_subarray_suma_k(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.longitud_max_subarray_suma_k(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.longitud_max_subarray_suma_k(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 1)
        self.assertEqual(e.longitud_max_subarray_suma_k(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.longitud_max_subarray_suma_k(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 0)
        self.assertEqual(e.longitud_max_subarray_suma_k(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_subarray_suma_div3(self):
        self.assertEqual(e.subarray_suma_div3(*([-147],)), 1)
        self.assertEqual(e.subarray_suma_div3(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 104)
        self.assertEqual(e.subarray_suma_div3(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 143)
        self.assertEqual(e.subarray_suma_div3(*([-79037],)), 0)
        self.assertEqual(e.subarray_suma_div3(*([49383],)), 1)
        self.assertEqual(e.subarray_suma_div3(*([85629],)), 1)

    def test_alternar_signo_max(self):
        self.assertEqual(e.alternar_signo_max(*([-147],)), 0)
        self.assertEqual(e.alternar_signo_max(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4293985537)
        self.assertEqual(e.alternar_signo_max(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036856101341)
        self.assertEqual(e.alternar_signo_max(*([-79037],)), 0)
        self.assertEqual(e.alternar_signo_max(*([49383],)), 49383)
        self.assertEqual(e.alternar_signo_max(*([85629],)), 85629)

    def test_prefijo_menor_que_sufijo(self):
        self.assertEqual(e.prefijo_menor_que_sufijo(*([-147],)), 1)
        self.assertEqual(e.prefijo_menor_que_sufijo(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 7)
        self.assertEqual(e.prefijo_menor_que_sufijo(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.prefijo_menor_que_sufijo(*([-79037],)), 1)
        self.assertEqual(e.prefijo_menor_que_sufijo(*([49383],)), 1)
        self.assertEqual(e.prefijo_menor_que_sufijo(*([85629],)), 1)

    def test_subarray_div_k(self):
        self.assertEqual(e.subarray_div_k(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), False)
        self.assertEqual(e.subarray_div_k(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), True)
        self.assertEqual(e.subarray_div_k(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), True)
        self.assertEqual(e.subarray_div_k(*([58, -105, -30, -89828, 1, 2], 46)), False)
        self.assertEqual(e.subarray_div_k(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), True)
        self.assertEqual(e.subarray_div_k(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), False)

    def test_maximo_diferencia_ordena(self):
        self.assertEqual(e.maximo_diferencia_ordena(*([-147],)), 0)
        self.assertEqual(e.maximo_diferencia_ordena(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 9223372039002259455)
        self.assertEqual(e.maximo_diferencia_ordena(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 18446744073709551615)
        self.assertEqual(e.maximo_diferencia_ordena(*([-79037],)), 0)
        self.assertEqual(e.maximo_diferencia_ordena(*([49383],)), 0)
        self.assertEqual(e.maximo_diferencia_ordena(*([85629],)), 0)

    def test_max_subarray_suma_neg(self):
        self.assertEqual(e.max_subarray_suma_neg(*([-147],)), -147)
        self.assertEqual(e.max_subarray_suma_neg(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4293985537)
        self.assertEqual(e.max_subarray_suma_neg(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036856101341)
        self.assertEqual(e.max_subarray_suma_neg(*([-79037],)), -79037)
        self.assertEqual(e.max_subarray_suma_neg(*([49383],)), 49383)
        self.assertEqual(e.max_subarray_suma_neg(*([85629],)), 85629)

    def test_mejor_diferencia_adiacente(self):
        self.assertEqual(e.mejor_diferencia_adiacente(*([-147],)), 0)
        self.assertEqual(e.mejor_diferencia_adiacente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 9223372039002259455)
        self.assertEqual(e.mejor_diferencia_adiacente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854808725)
        self.assertEqual(e.mejor_diferencia_adiacente(*([-79037],)), 0)
        self.assertEqual(e.mejor_diferencia_adiacente(*([49383],)), 0)
        self.assertEqual(e.mejor_diferencia_adiacente(*([85629],)), 0)

    def test_media_de_medias(self):
        self.assertEqual(e.media_de_medias(*([-147],)), -147.0)
        self.assertEqual(e.media_de_medias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -8.007340751114216e+17)
        self.assertEqual(e.media_de_medias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 3.5559959000152646e+17)
        self.assertEqual(e.media_de_medias(*([-79037],)), -79037.0)
        self.assertEqual(e.media_de_medias(*([49383],)), 49383.0)
        self.assertEqual(e.media_de_medias(*([85629],)), 85629.0)

    def test_prefijo_mismo_sufijo(self):
        self.assertEqual(e.prefijo_mismo_sufijo(*([-147],)), 0)
        self.assertEqual(e.prefijo_mismo_sufijo(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.prefijo_mismo_sufijo(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.prefijo_mismo_sufijo(*([-79037],)), 0)
        self.assertEqual(e.prefijo_mismo_sufijo(*([49383],)), 0)
        self.assertEqual(e.prefijo_mismo_sufijo(*([85629],)), 0)

    def test_mejor_ventana_unicos(self):
        self.assertEqual(e.mejor_ventana_unicos(*([-147],)), 1)
        self.assertEqual(e.mejor_ventana_unicos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 17)
        self.assertEqual(e.mejor_ventana_unicos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 21)
        self.assertEqual(e.mejor_ventana_unicos(*([-79037],)), 1)
        self.assertEqual(e.mejor_ventana_unicos(*([49383],)), 1)
        self.assertEqual(e.mejor_ventana_unicos(*([85629],)), 1)

    def test_ultimas_ocurrencias(self):
        self.assertEqual(e.ultimas_ocurrencias(*([-147],)), [0])
        self.assertEqual(e.ultimas_ocurrencias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [0, 1, 2, 5, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24])
        self.assertEqual(e.ultimas_ocurrencias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26])
        self.assertEqual(e.ultimas_ocurrencias(*([-79037],)), [0])
        self.assertEqual(e.ultimas_ocurrencias(*([49383],)), [0])
        self.assertEqual(e.ultimas_ocurrencias(*([85629],)), [0])

    def test_pares_iguales_h(self):
        self.assertEqual(e.pares_iguales_h(*([-147],)), 0)
        self.assertEqual(e.pares_iguales_h(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.pares_iguales_h(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.pares_iguales_h(*([-79037],)), 0)
        self.assertEqual(e.pares_iguales_h(*([49383],)), 0)
        self.assertEqual(e.pares_iguales_h(*([85629],)), 0)

    def test_mas_repetidas(self):
        self.assertEqual(e.mas_repetidas(*([-147],)), [-147])
        self.assertEqual(e.mas_repetidas(*([-68445],)), [-68445])
        self.assertEqual(e.mas_repetidas(*([2],)), [2])
        self.assertEqual(e.mas_repetidas(*([-128],)), [-128])
        self.assertEqual(e.mas_repetidas(*([2147483647],)), [2147483647])
        self.assertEqual(e.mas_repetidas(*([''],)), [''])

    def test_sin_repetir_ordenado(self):
        self.assertEqual(e.sin_repetir_ordenado(*([-147],)), [-147])
        self.assertEqual(e.sin_repetir_ordenado(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2147483648, -1000000, -38614, -36554, -32768, -6518, -135, -128, -125, -124, -83, -78, -20, -2, 24, 40, 44, 62, 57253, 2147483647])
        self.assertEqual(e.sin_repetir_ordenado(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [-9223372036854775808, -32918, -128, -101, -83, -64, -60, -54, -28, -2, 14, 39, 40, 57, 59, 88, 95, 120, 150, 42490, 52060, 86516, 86684, 90561, 1000000, 9223372036854775807])
        self.assertEqual(e.sin_repetir_ordenado(*([-79037],)), [-79037])
        self.assertEqual(e.sin_repetir_ordenado(*([49383],)), [49383])
        self.assertEqual(e.sin_repetir_ordenado(*([85629],)), [85629])

    def test_cuantos_repetidos(self):
        self.assertEqual(e.cuantos_repetidos(*([-147],)), 0)
        self.assertEqual(e.cuantos_repetidos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.cuantos_repetidos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.cuantos_repetidos(*([-79037],)), 0)
        self.assertEqual(e.cuantos_repetidos(*([49383],)), 0)
        self.assertEqual(e.cuantos_repetidos(*([85629],)), 0)

    def test_frecuencia_de_posiciones(self):
        self.assertEqual(e.frecuencia_de_posiciones(*([-147],)), [1])
        self.assertEqual(e.frecuencia_de_posiciones(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [1, 1, 1, 2, 2, 1, 2, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1])
        self.assertEqual(e.frecuencia_de_posiciones(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
        self.assertEqual(e.frecuencia_de_posiciones(*([-79037],)), [1])
        self.assertEqual(e.frecuencia_de_posiciones(*([49383],)), [1])
        self.assertEqual(e.frecuencia_de_posiciones(*([85629],)), [1])

    def test_repetidas_mayor_de_dos(self):
        self.assertEqual(e.repetidas_mayor_de_dos(*([-147],)), [])
        self.assertEqual(e.repetidas_mayor_de_dos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [])
        self.assertEqual(e.repetidas_mayor_de_dos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [])
        self.assertEqual(e.repetidas_mayor_de_dos(*([-79037],)), [])
        self.assertEqual(e.repetidas_mayor_de_dos(*([49383],)), [])
        self.assertEqual(e.repetidas_mayor_de_dos(*([85629],)), [])

    def test_indice_mas_repetido(self):
        self.assertEqual(e.indice_mas_repetido(*([-147],)), 0)
        self.assertEqual(e.indice_mas_repetido(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 3)
        self.assertEqual(e.indice_mas_repetido(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 10)
        self.assertEqual(e.indice_mas_repetido(*([-79037],)), 0)
        self.assertEqual(e.indice_mas_repetido(*([49383],)), 0)
        self.assertEqual(e.indice_mas_repetido(*([85629],)), 0)

    def test_sin_duplicados_primeros(self):
        self.assertEqual(e.sin_duplicados_primeros(*([-147],)), [-147])
        self.assertEqual(e.sin_duplicados_primeros(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000])
        self.assertEqual(e.sin_duplicados_primeros(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, -128, 86516, 57, -54, 88])
        self.assertEqual(e.sin_duplicados_primeros(*([-79037],)), [-79037])
        self.assertEqual(e.sin_duplicados_primeros(*([49383],)), [49383])
        self.assertEqual(e.sin_duplicados_primeros(*([85629],)), [85629])

    def test_cuantos_unicos(self):
        self.assertEqual(e.cuantos_unicos(*([-147],)), 1)
        self.assertEqual(e.cuantos_unicos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 17)
        self.assertEqual(e.cuantos_unicos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 25)
        self.assertEqual(e.cuantos_unicos(*([-79037],)), 1)
        self.assertEqual(e.cuantos_unicos(*([49383],)), 1)
        self.assertEqual(e.cuantos_unicos(*([85629],)), 1)

    def test_solo_unicos(self):
        self.assertEqual(e.solo_unicos(*([-147],)), [-147])
        self.assertEqual(e.solo_unicos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-32768, 44, -124, 24, -36554, -135, -6518, 62, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000])
        self.assertEqual(e.solo_unicos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, -128, 86516, 57, -54, 88])
        self.assertEqual(e.solo_unicos(*([-79037],)), [-79037])
        self.assertEqual(e.solo_unicos(*([49383],)), [49383])
        self.assertEqual(e.solo_unicos(*([85629],)), [85629])

    def test_repetido_justo_dos(self):
        self.assertEqual(e.repetido_justo_dos(*([-147],)), [])
        self.assertEqual(e.repetido_justo_dos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2, -2147483648, 2147483647])
        self.assertEqual(e.repetido_justo_dos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [9223372036854775807])
        self.assertEqual(e.repetido_justo_dos(*([-79037],)), [])
        self.assertEqual(e.repetido_justo_dos(*([49383],)), [])
        self.assertEqual(e.repetido_justo_dos(*([85629],)), [])

    def test_conteo_repetidos_cada_posicion(self):
        self.assertEqual(e.conteo_repetidos_cada_posicion(*([-147],)), [1])
        self.assertEqual(e.conteo_repetidos_cada_posicion(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [1, 1, 1, 2, 2, 1, 2, 1, 1, 1, 1, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2])
        self.assertEqual(e.conteo_repetidos_cada_posicion(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1])
        self.assertEqual(e.conteo_repetidos_cada_posicion(*([-79037],)), [1])
        self.assertEqual(e.conteo_repetidos_cada_posicion(*([49383],)), [1])
        self.assertEqual(e.conteo_repetidos_cada_posicion(*([85629],)), [1])

    def test_caracteres_repetidos_indices(self):
        self.assertEqual(e.caracteres_repetidos_indices(*([-147],)), [])
        self.assertEqual(e.caracteres_repetidos_indices(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), [6, 10, 19, 20, 21, 23, 25, 27, 29, 30, 32, 34, 35, 37])
        self.assertEqual(e.caracteres_repetidos_indices(*('\x00',)), [])
        self.assertEqual(e.caracteres_repetidos_indices(*('_flbk4gf',)), [7])
        self.assertEqual(e.caracteres_repetidos_indices(*([1000000],)), [])
        self.assertEqual(e.caracteres_repetidos_indices(*('swrb97wg1tqk3p39d5o5jhe',)), [6, 14, 15, 19])

    def test_valores_repetidos(self):
        self.assertEqual(e.valores_repetidos(*([-147],)), [])
        self.assertEqual(e.valores_repetidos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2, -2147483648, -2147483648, -9223372036854775808, 2147483647, -2, 2147483647])
        self.assertEqual(e.valores_repetidos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [9223372036854775807, 9223372036854775807])
        self.assertEqual(e.valores_repetidos(*([-79037],)), [])
        self.assertEqual(e.valores_repetidos(*([49383],)), [])
        self.assertEqual(e.valores_repetidos(*([85629],)), [])

    def test_contar_ocurrencias(self):
        self.assertEqual(e.contar_ocurrencias(*([-147],)), {-147: 1})
        self.assertEqual(e.contar_ocurrencias(*([-68445],)), {-68445: 1})
        self.assertEqual(e.contar_ocurrencias(*([2],)), {2: 1})
        self.assertEqual(e.contar_ocurrencias(*([-128],)), {-128: 1})
        self.assertEqual(e.contar_ocurrencias(*([2147483647],)), {2147483647: 1})
        self.assertEqual(e.contar_ocurrencias(*([''],)), {'': 1})

    def test_bloques_de_repetidos(self):
        self.assertEqual(e.bloques_de_repetidos(*([-147],)), [1])
        self.assertEqual(e.bloques_de_repetidos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1])
        self.assertEqual(e.bloques_de_repetidos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])
        self.assertEqual(e.bloques_de_repetidos(*([-79037],)), [1])
        self.assertEqual(e.bloques_de_repetidos(*([49383],)), [1])
        self.assertEqual(e.bloques_de_repetidos(*([85629],)), [1])

    def test_ordenar_por_digitos_pares_desc_y_valor(self):
        self.assertEqual(e.ordenar_por_digitos_pares_desc_y_valor(*([-147],)), [-147])
        self.assertEqual(e.ordenar_por_digitos_pares_desc_y_valor(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -9223372036854775808, -2147483648, -2147483648, -1000000, 2147483647, 2147483647, -38614, -32768, -36554, -6518, -128, -124, -20, 24, 40, 44, 62, -125, -83, -78, -2, -2, 57253, -135])
        self.assertEqual(e.ordenar_por_digitos_pares_desc_y_valor(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [-9223372036854775808, 9223372036854775807, 9223372036854775807, 1000000, 86684, 42490, 52060, 86516, -32918, -128, -64, -60, -28, 40, 88, 120, 90561, -101, -83, -54, -2, 14, 150, 39, 57, 59, 95])
        self.assertEqual(e.ordenar_por_digitos_pares_desc_y_valor(*([-79037],)), [-79037])
        self.assertEqual(e.ordenar_por_digitos_pares_desc_y_valor(*([49383],)), [49383])
        self.assertEqual(e.ordenar_por_digitos_pares_desc_y_valor(*([85629],)), [85629])

    def test_ordenar_por_digito_mayor_y_texto(self):
        self.assertEqual(e.ordenar_por_digito_mayor_y_texto(*([-147],)), [-147])
        self.assertEqual(e.ordenar_por_digito_mayor_y_texto(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-1000000, -2147483648, -2147483648, -9223372036854775808, -9223372036854775808, 2147483647, 2147483647, -36554, 44, 57253, -124, -125, -128, -135, -2, -2, -20, -32768, -38614, -6518, -78, -83, 24, 40, 62])
        self.assertEqual(e.ordenar_por_digito_mayor_y_texto(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [1000000, 9223372036854775807, 9223372036854775807, -9223372036854775808, -101, 42490, 52060, 86516, 86684, 88, -128, -2, -28, -32918, -54, -60, -64, -83, 120, 14, 150, 39, 40, 57, 59, 90561, 95])
        self.assertEqual(e.ordenar_por_digito_mayor_y_texto(*([-79037],)), [-79037])
        self.assertEqual(e.ordenar_por_digito_mayor_y_texto(*([49383],)), [49383])
        self.assertEqual(e.ordenar_por_digito_mayor_y_texto(*([85629],)), [85629])

    def test_k_mas_peq_uenos(self):
        self.assertEqual(e.k_mas_peq_uenos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_mas_peq_uenos(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_mas_peq_uenos(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.k_mas_peq_uenos(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.k_mas_peq_uenos(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-2147483648, -1000000, -1000000, -1000000, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.k_mas_peq_uenos(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_mayor_con_pila(self):
        self.assertEqual(e.k_mayor_con_pila(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_mayor_con_pila(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_mayor_con_pila(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [46165, 127, 70, 30, 0, -1, -2, -86, -102, -106, -141, -95591])
        self.assertEqual(e.k_mayor_con_pila(*([58, -105, -30, -89828, 1, 2], 46)), [58, 2, 1, -30, -105, -89828])
        self.assertEqual(e.k_mayor_con_pila(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [73607, 81, 59, 22, -36, -48, -109, -134, -1000000, -1000000, -1000000, -2147483648])
        self.assertEqual(e.k_mayor_con_pila(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_menor_distintos(self):
        self.assertEqual(e.k_menor_distintos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_menor_distintos(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_menor_distintos(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.k_menor_distintos(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.k_menor_distintos(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-2147483648, -1000000, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.k_menor_distintos(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_mayor_distintos(self):
        self.assertEqual(e.k_mayor_distintos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_mayor_distintos(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_mayor_distintos(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [46165, 127, 70, 30, 0, -1, -2, -86, -102, -106, -141, -95591])
        self.assertEqual(e.k_mayor_distintos(*([58, -105, -30, -89828, 1, 2], 46)), [58, 2, 1, -30, -105, -89828])
        self.assertEqual(e.k_mayor_distintos(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [73607, 81, 59, 22, -36, -48, -109, -134, -1000000, -2147483648])
        self.assertEqual(e.k_mayor_distintos(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_suma_k_menores(self):
        self.assertEqual(e.suma_k_menores(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.suma_k_menores(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.suma_k_menores(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -49637)
        self.assertEqual(e.suma_k_menores(*([58, -105, -30, -89828, 1, 2], 46)), -89902)
        self.assertEqual(e.suma_k_menores(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -2150410206)
        self.assertEqual(e.suma_k_menores(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_producto_k_mayores(self):
        self.assertEqual(e.producto_k_mayores(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 1)
        self.assertEqual(e.producto_k_mayores(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 1)
        self.assertEqual(e.producto_k_mayores(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 0)
        self.assertEqual(e.producto_k_mayores(*([58, -105, -30, -89828, 1, 2], 46)), -32823151200)
        self.assertEqual(e.producto_k_mayores(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 419453409546532492960333824000000000000000000)
        self.assertEqual(e.producto_k_mayores(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 1)

    def test_k_mas_peq_unico(self):
        self.assertEqual(e.k_mas_peq_unico(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.k_mas_peq_unico(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.k_mas_peq_unico(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.k_mas_peq_unico(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.k_mas_peq_unico(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.k_mas_peq_unico(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_k_mas_grande_unico(self):
        self.assertEqual(e.k_mas_grande_unico(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.k_mas_grande_unico(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.k_mas_grande_unico(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.k_mas_grande_unico(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.k_mas_grande_unico(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.k_mas_grande_unico(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_rango_k_menores(self):
        self.assertEqual(e.rango_k_menores(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), (0, 0))
        self.assertEqual(e.rango_k_menores(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), (0, 0))
        self.assertEqual(e.rango_k_menores(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), (-95591, 46165))
        self.assertEqual(e.rango_k_menores(*([58, -105, -30, -89828, 1, 2], 46)), (-89828, 58))
        self.assertEqual(e.rango_k_menores(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), (-2147483648, 73607))
        self.assertEqual(e.rango_k_menores(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), (0, 0))

    def test_rango_k_mayores(self):
        self.assertEqual(e.rango_k_mayores(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), (0, 0))
        self.assertEqual(e.rango_k_mayores(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), (0, 0))
        self.assertEqual(e.rango_k_mayores(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), (-95591, 46165))
        self.assertEqual(e.rango_k_mayores(*([58, -105, -30, -89828, 1, 2], 46)), (-89828, 58))
        self.assertEqual(e.rango_k_mayores(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), (-2147483648, 73607))
        self.assertEqual(e.rango_k_mayores(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), (0, 0))

    def test_mediana_de_k_menores(self):
        self.assertEqual(e.mediana_de_k_menores(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.mediana_de_k_menores(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.mediana_de_k_menores(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.mediana_de_k_menores(*([58, -105, -30, -89828, 1, 2], 46)), 1)
        self.assertEqual(e.mediana_de_k_menores(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -48)
        self.assertEqual(e.mediana_de_k_menores(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_k_menores_no_ordenado(self):
        self.assertEqual(e.k_menores_no_ordenado(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_menores_no_ordenado(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_menores_no_ordenado(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.k_menores_no_ordenado(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.k_menores_no_ordenado(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-2147483648, -1000000, -1000000, -1000000, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.k_menores_no_ordenado(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_mayores_no_ordenado(self):
        self.assertEqual(e.k_mayores_no_ordenado(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_mayores_no_ordenado(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_mayores_no_ordenado(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [46165, 127, 70, 30, 0, -1, -2, -86, -102, -106, -141, -95591])
        self.assertEqual(e.k_mayores_no_ordenado(*([58, -105, -30, -89828, 1, 2], 46)), [58, 2, 1, -30, -105, -89828])
        self.assertEqual(e.k_mayores_no_ordenado(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [73607, 81, 59, 22, -36, -48, -109, -134, -1000000, -1000000, -1000000, -2147483648])
        self.assertEqual(e.k_mayores_no_ordenado(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_mas_peq_sin_dup(self):
        self.assertEqual(e.k_mas_peq_sin_dup(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_mas_peq_sin_dup(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_mas_peq_sin_dup(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.k_mas_peq_sin_dup(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.k_mas_peq_sin_dup(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-2147483648, -1000000, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.k_mas_peq_sin_dup(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_mas_grande_sin_dup(self):
        self.assertEqual(e.k_mas_grande_sin_dup(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_mas_grande_sin_dup(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_mas_grande_sin_dup(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [46165, 127, 70, 30, 0, -1, -2, -86, -102, -106, -141, -95591])
        self.assertEqual(e.k_mas_grande_sin_dup(*([58, -105, -30, -89828, 1, 2], 46)), [58, 2, 1, -30, -105, -89828])
        self.assertEqual(e.k_mas_grande_sin_dup(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [73607, 81, 59, 22, -36, -48, -109, -134, -1000000, -2147483648])
        self.assertEqual(e.k_mas_grande_sin_dup(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_menores_con_umbral(self):
        self.assertEqual(e.k_menores_con_umbral(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_menores_con_umbral(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_menores_con_umbral(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.k_menores_con_umbral(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.k_menores_con_umbral(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-2147483648, -1000000, -1000000, -1000000, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.k_menores_con_umbral(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_mayores_con_umbral(self):
        self.assertEqual(e.k_mayores_con_umbral(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.k_mayores_con_umbral(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.k_mayores_con_umbral(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [46165, 127, 70, 30, 0, -1, -2, -86, -102, -106, -141, -95591])
        self.assertEqual(e.k_mayores_con_umbral(*([58, -105, -30, -89828, 1, 2], 46)), [58, 2, 1, -30, -105, -89828])
        self.assertEqual(e.k_mayores_con_umbral(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [73607, 81, 59, 22, -36, -48, -109, -134, -1000000, -1000000, -1000000, -2147483648])
        self.assertEqual(e.k_mayores_con_umbral(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_k_mas_peq_por_fila(self):
        self.assertEqual(e.k_mas_peq_por_fila(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 2)), ['-', '0'])
        self.assertEqual(e.k_mas_peq_por_fila(*('_flbk4gf', 1000000)), ['4', '_', 'b', 'f', 'f', 'g', 'k', 'l'])
        self.assertEqual(e.k_mas_peq_por_fila(*('swrb97wg1tqk3p39d5o5jhe', 52152)), ['1', '3', '3', '5', '5', '7', '9', '9', 'b', 'd', 'e', 'g', 'h', 'j', 'k', 'o', 'p', 'q', 'r', 's', 't', 'w', 'w'])
        self.assertEqual(e.k_mas_peq_por_fila(*("'", 1000000)), ["'"])
        self.assertEqual(e.k_mas_peq_por_fila(*('lrw60_dh7ri49h7q_hcnf', 23846)), ['0', '4', '6', '7', '7', '9', '_', '_', 'c', 'd', 'f', 'h', 'h', 'h', 'i', 'l', 'n', 'q', 'r', 'r', 'w'])
        self.assertEqual(e.k_mas_peq_por_fila(*('你好世界', -32768)), [])

    def test_k_mayores_por_fila(self):
        self.assertEqual(e.k_mayores_por_fila(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 2)), ['z', 'z'])
        self.assertEqual(e.k_mayores_por_fila(*('_flbk4gf', 1000000)), ['l', 'k', 'g', 'f', 'f', 'b', '_', '4'])
        self.assertEqual(e.k_mayores_por_fila(*('swrb97wg1tqk3p39d5o5jhe', 52152)), ['w', 'w', 't', 's', 'r', 'q', 'p', 'o', 'k', 'j', 'h', 'g', 'e', 'd', 'b', '9', '9', '7', '5', '5', '3', '3', '1'])
        self.assertEqual(e.k_mayores_por_fila(*("'", 1000000)), ["'"])
        self.assertEqual(e.k_mayores_por_fila(*('lrw60_dh7ri49h7q_hcnf', 23846)), ['w', 'r', 'r', 'q', 'n', 'l', 'i', 'h', 'h', 'h', 'f', 'd', 'c', '_', '_', '9', '7', '7', '6', '4', '0'])
        self.assertEqual(e.k_mayores_por_fila(*('你好世界', -32768)), [])

    def test_k_mayores_cadena_digitos(self):
        self.assertEqual(e.k_mayores_cadena_digitos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 2)), [9, 8])
        self.assertEqual(e.k_mayores_cadena_digitos(*('_flbk4gf', 1000000)), [4])
        self.assertEqual(e.k_mayores_cadena_digitos(*('swrb97wg1tqk3p39d5o5jhe', 52152)), [9, 9, 7, 5, 5, 3, 3, 1])
        self.assertEqual(e.k_mayores_cadena_digitos(*("'", 1000000)), [])
        self.assertEqual(e.k_mayores_cadena_digitos(*('lrw60_dh7ri49h7q_hcnf', 23846)), [9, 7, 7, 6, 4, 0])
        self.assertEqual(e.k_mayores_cadena_digitos(*('你好世界', -32768)), [])

    def test_rotaciones_distintas_de_punto(self):
        self.assertEqual(e.rotaciones_distintas_de_punto(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 38)
        self.assertEqual(e.rotaciones_distintas_de_punto(*('\x00',)), 1)
        self.assertEqual(e.rotaciones_distintas_de_punto(*('_flbk4gf',)), 8)
        self.assertEqual(e.rotaciones_distintas_de_punto(*('swrb97wg1tqk3p39d5o5jhe',)), 23)
        self.assertEqual(e.rotaciones_distintas_de_punto(*("'",)), 1)
        self.assertEqual(e.rotaciones_distintas_de_punto(*('lrw60_dh7ri49h7q_hcnf',)), 21)

    def test_es_rotacion_circular_de(self):
        self.assertEqual(e.es_rotacion_circular_de(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), False)
        self.assertEqual(e.es_rotacion_circular_de(*(' ', 'gf_')), False)
        self.assertEqual(e.es_rotacion_circular_de(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), False)
        self.assertEqual(e.es_rotacion_circular_de(*(' ', 'i54')), False)
        self.assertEqual(e.es_rotacion_circular_de(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), False)
        self.assertEqual(e.es_rotacion_circular_de(*('a', 'aba')), False)

    def test_rotaciones_comunes_de_dos(self):
        self.assertEqual(e.rotaciones_comunes_de_dos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), 0)
        self.assertEqual(e.rotaciones_comunes_de_dos(*(' ', 'gf_')), 0)
        self.assertEqual(e.rotaciones_comunes_de_dos(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), 0)
        self.assertEqual(e.rotaciones_comunes_de_dos(*(' ', 'i54')), 0)
        self.assertEqual(e.rotaciones_comunes_de_dos(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), 0)
        self.assertEqual(e.rotaciones_comunes_de_dos(*('a', 'aba')), 0)

    def test_desplazar_cadena_aleatoria_no(self):
        self.assertEqual(e.desplazar_cadena_aleatoria_no(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 2)), 'gcb0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0y')
        self.assertEqual(e.desplazar_cadena_aleatoria_no(*('_flbk4gf', 1000000)), '_flbk4gf')
        self.assertEqual(e.desplazar_cadena_aleatoria_no(*('swrb97wg1tqk3p39d5o5jhe', 52152)), '3p39d5o5jheswrb97wg1tqk')
        self.assertEqual(e.desplazar_cadena_aleatoria_no(*("'", 1000000)), "'")
        self.assertEqual(e.desplazar_cadena_aleatoria_no(*('lrw60_dh7ri49h7q_hcnf', 23846)), 'i49h7q_hcnflrw60_dh7r')
        self.assertEqual(e.desplazar_cadena_aleatoria_no(*('你好世界', -32768)), '你好世界')

    def test_desplazamiento_para_mayor_menor(self):
        self.assertEqual(e.desplazamiento_para_mayor_menor(*([-147],)), 0)
        self.assertEqual(e.desplazamiento_para_mayor_menor(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 13)
        self.assertEqual(e.desplazamiento_para_mayor_menor(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 10)
        self.assertEqual(e.desplazamiento_para_mayor_menor(*([-79037],)), 0)
        self.assertEqual(e.desplazamiento_para_mayor_menor(*([49383],)), 0)
        self.assertEqual(e.desplazamiento_para_mayor_menor(*([85629],)), 0)

    def test_circulo_de_medias(self):
        self.assertEqual(e.circulo_de_medias(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.circulo_de_medias(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.circulo_de_medias(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-4137, -4137, -4137, -4137, -4137, -4137, -4137, -4137, -4137, -4137, -4137, -4137])
        self.assertEqual(e.circulo_de_medias(*([58, -105, -30, -89828, 1, 2], 46)), [-14984, -14984, -14984, -14984, -14984, -14984])
        self.assertEqual(e.circulo_de_medias(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-179200851, -179200851, -179200851, -179200851, -179200851, -179200851, -179200851, -179200851, -179200851, -179200851, -179200851, -179200851])
        self.assertEqual(e.circulo_de_medias(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_desplazamiento_texto_mediante_marco(self):
        self.assertEqual(e.desplazamiento_texto_mediante_marco(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), -1)
        self.assertEqual(e.desplazamiento_texto_mediante_marco(*(' ', 'gf_')), -1)
        self.assertEqual(e.desplazamiento_texto_mediante_marco(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), -1)
        self.assertEqual(e.desplazamiento_texto_mediante_marco(*(' ', 'i54')), -1)
        self.assertEqual(e.desplazamiento_texto_mediante_marco(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), -1)
        self.assertEqual(e.desplazamiento_texto_mediante_marco(*('a', 'aba')), -1)

    def test_rotaciones_de_orden_mayor_a_menor(self):
        self.assertEqual(e.rotaciones_de_orden_mayor_a_menor(*([-147],)), 1)
        self.assertEqual(e.rotaciones_de_orden_mayor_a_menor(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.rotaciones_de_orden_mayor_a_menor(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.rotaciones_de_orden_mayor_a_menor(*([-79037],)), 1)
        self.assertEqual(e.rotaciones_de_orden_mayor_a_menor(*([49383],)), 1)
        self.assertEqual(e.rotaciones_de_orden_mayor_a_menor(*([85629],)), 1)

    def test_rotacion_de_mayor_a_menor(self):
        self.assertEqual(e.rotacion_de_mayor_a_menor(*([-147],)), [-147])
        self.assertEqual(e.rotacion_de_mayor_a_menor(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), '-aysrd16t7jz8cztb5cl6kyh7z9cm0ygcb0dna')
        self.assertEqual(e.rotacion_de_mayor_a_menor(*('\x00',)), '\x00')
        self.assertEqual(e.rotacion_de_mayor_a_menor(*('_flbk4gf',)), '4gf_flbk')
        self.assertEqual(e.rotacion_de_mayor_a_menor(*([1000000],)), [1000000])
        self.assertEqual(e.rotacion_de_mayor_a_menor(*('swrb97wg1tqk3p39d5o5jhe',)), '1tqk3p39d5o5jheswrb97wg')

    def test_desplazamiento_a_menor_lexico(self):
        self.assertEqual(e.desplazamiento_a_menor_lexico(*([-147],)), 0)
        self.assertEqual(e.desplazamiento_a_menor_lexico(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 5)
        self.assertEqual(e.desplazamiento_a_menor_lexico(*('\x00',)), 0)
        self.assertEqual(e.desplazamiento_a_menor_lexico(*('_flbk4gf',)), 5)
        self.assertEqual(e.desplazamiento_a_menor_lexico(*([1000000],)), 0)
        self.assertEqual(e.desplazamiento_a_menor_lexico(*('swrb97wg1tqk3p39d5o5jhe',)), 8)

    def test_rotacion_minima_orden_circulo(self):
        self.assertEqual(e.rotacion_minima_orden_circulo(*([-147],)), [-147])
        self.assertEqual(e.rotacion_minima_orden_circulo(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), '-aysrd16t7jz8cztb5cl6kyh7z9cm0ygcb0dna')
        self.assertEqual(e.rotacion_minima_orden_circulo(*('\x00',)), '\x00')
        self.assertEqual(e.rotacion_minima_orden_circulo(*('_flbk4gf',)), '4gf_flbk')
        self.assertEqual(e.rotacion_minima_orden_circulo(*([1000000],)), [1000000])
        self.assertEqual(e.rotacion_minima_orden_circulo(*('swrb97wg1tqk3p39d5o5jhe',)), '1tqk3p39d5o5jheswrb97wg')

    def test_indice_rotacion_menor_circular(self):
        self.assertEqual(e.indice_rotacion_menor_circular(*([-147],)), 0)
        self.assertEqual(e.indice_rotacion_menor_circular(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 5)
        self.assertEqual(e.indice_rotacion_menor_circular(*('\x00',)), 0)
        self.assertEqual(e.indice_rotacion_menor_circular(*('_flbk4gf',)), 5)
        self.assertEqual(e.indice_rotacion_menor_circular(*([1000000],)), 0)
        self.assertEqual(e.indice_rotacion_menor_circular(*('swrb97wg1tqk3p39d5o5jhe',)), 8)

    def test_rotar_y_sumar_prefijo(self):
        self.assertEqual(e.rotar_y_sumar_prefijo(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.rotar_y_sumar_prefijo(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.rotar_y_sumar_prefijo(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.rotar_y_sumar_prefijo(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 4293614851)
        self.assertEqual(e.rotar_y_sumar_prefijo(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.rotar_y_sumar_prefijo(*([-82883, 32767, 4], True, -43)), 0)

    def test_rotar_texto_a_mayor_caracter(self):
        self.assertEqual(e.rotar_texto_a_mayor_caracter(*([-147],)), [-147])
        self.assertEqual(e.rotar_texto_a_mayor_caracter(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'z8cztb5cl6kyh7z9cm0ygcb0dna-aysrd16t7j')
        self.assertEqual(e.rotar_texto_a_mayor_caracter(*('\x00',)), '\x00')
        self.assertEqual(e.rotar_texto_a_mayor_caracter(*('_flbk4gf',)), 'lbk4gf_f')
        self.assertEqual(e.rotar_texto_a_mayor_caracter(*([1000000],)), [1000000])
        self.assertEqual(e.rotar_texto_a_mayor_caracter(*('swrb97wg1tqk3p39d5o5jhe',)), 'wrb97wg1tqk3p39d5o5jhes')

    def test_longitud_palabra_mas_larga(self):
        self.assertEqual(e.longitud_palabra_mas_larga(*([''],)), 0)
        self.assertEqual(e.longitud_palabra_mas_larga(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 38)
        self.assertEqual(e.longitud_palabra_mas_larga(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 38)
        self.assertEqual(e.longitud_palabra_mas_larga(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 29)
        self.assertEqual(e.longitud_palabra_mas_larga(*(['oyc1dfqib0laro9pq2'],)), 18)
        self.assertEqual(e.longitud_palabra_mas_larga(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 38)

    def test_conteo_por_longitud(self):
        self.assertEqual(e.conteo_por_longitud(*([''],)), {'len0:': 1})
        self.assertEqual(e.conteo_por_longitud(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {'len27:!@#$%^&*()_+{}[]|:;<>?,./~`': 1, 'len1:\t': 1, 'len1:\\': 1, 'len27:so5lbu0plpsn7qk0lixnp38m-pt': 1, 'len29:7wvzp6epjhccwf09azh3v9ak773sp': 1, 'len1:0': 1, 'len25:xy5bbrsz01k5p2s-iazrw209s': 1, 'len15:ozqiyecdbno3gft': 1, 'len12:5jnczyzht-em': 1, 'len2:-1': 1, 'len15:3amnkj_en41ojx5': 1})
        self.assertEqual(e.conteo_por_longitud(*(['oyc1dfqib0laro9pq2'],)), {'len18:oyc1dfqib0laro9pq2': 1})
        self.assertEqual(e.conteo_por_longitud(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'len32:dukhokyfjj8qfh__hv_2pur3j8kt5-lf': 1, 'len38:kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i': 1, 'len1: ': 1, 'len26:k4cm7q26gh0ejs7b-8tf4wdxek': 1, 'len2:\r\n': 1})
        self.assertEqual(e.conteo_por_longitud(*(['x15frtuw9zab', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2', 'aba', '你好世界', 'ffocn5sikrwinicmsps_s_4tb_hiu0'],)), {'len12:x15frtuw9zab': 1, 'len40:m1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n': 1, 'len33:pw00lif4yzrywqs3a3gb2ifyfser3jfeh': 1, 'len1:2': 1, 'len3:aba': 1, 'len4:你好世界': 1, 'len30:ffocn5sikrwinicmsps_s_4tb_hiu0': 1})
        self.assertEqual(e.conteo_por_longitud(*(['-1', '\x00', '🚀⚡🧠', '🚀⚡🧠', '0', 'igr9-9s6w0vbraftq3hmg5_q0z1q89e2ovaqjme', '1234567890', 'bvtl9646-zgvoshv6v6x74hfv9_ukpa5j_y9yrm7'],)), {'len2:-1': 1, 'len1:\x00': 1, 'len3:🚀⚡🧠': 2, 'len1:0': 1, 'len39:igr9-9s6w0vbraftq3hmg5_q0z1q89e2ovaqjme': 1, 'len10:1234567890': 1, 'len40:bvtl9646-zgvoshv6v6x74hfv9_ukpa5j_y9yrm7': 1})

    def test_palabras_mas_cortas(self):
        self.assertEqual(e.palabras_mas_cortas(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), [])
        self.assertEqual(e.palabras_mas_cortas(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aa', 'gavxld8fmm4_g-nx6', 'xzt6b5xc4bb7r_z7g2gh18rp'])
        self.assertEqual(e.palabras_mas_cortas(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), ['845vqjivq9w44nk_0y6s0fobd3-72v', '\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0'])
        self.assertEqual(e.palabras_mas_cortas(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), ['px0kq_zhaud4k8n-zg4y8hqip', 'qjfbihpl62tfoxzukelfpvv', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'áéíóúñÁÉÍÓÚÑüÜ'])
        self.assertEqual(e.palabras_mas_cortas(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), [' ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', '58p', 'azzu', 'gsuh', 'lm95g8o-j', '你好世界'])
        self.assertEqual(e.palabras_mas_cortas(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), [])

    def test_suma_longitudes(self):
        self.assertEqual(e.suma_longitudes(*([''],)), 0)
        self.assertEqual(e.suma_longitudes(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 209)
        self.assertEqual(e.suma_longitudes(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 187)
        self.assertEqual(e.suma_longitudes(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 155)
        self.assertEqual(e.suma_longitudes(*(['oyc1dfqib0laro9pq2'],)), 18)
        self.assertEqual(e.suma_longitudes(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 99)

    def test_longitud_mediana(self):
        self.assertEqual(e.longitud_mediana(*([''],)), 0)
        self.assertEqual(e.longitud_mediana(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 13)
        self.assertEqual(e.longitud_mediana(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 11)
        self.assertEqual(e.longitud_mediana(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 14)
        self.assertEqual(e.longitud_mediana(*(['oyc1dfqib0laro9pq2'],)), 18)
        self.assertEqual(e.longitud_mediana(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 19)

    def test_palabras_palindromicas(self):
        self.assertEqual(e.palabras_palindromicas(*([''],)), [''])
        self.assertEqual(e.palabras_palindromicas(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), ['\x00', '"', '0', 'aa', 'aba'])
        self.assertEqual(e.palabras_palindromicas(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), ['\t', ' ', '"', '0', 'aba'])
        self.assertEqual(e.palabras_palindromicas(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), ['\t', '0', '\\'])
        self.assertEqual(e.palabras_palindromicas(*(['oyc1dfqib0laro9pq2'],)), [])
        self.assertEqual(e.palabras_palindromicas(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), [' '])

    def test_contiene_palabra(self):
        self.assertEqual(e.contiene_palabra(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), False)
        self.assertEqual(e.contiene_palabra(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), False)
        self.assertEqual(e.contiene_palabra(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), False)
        self.assertEqual(e.contiene_palabra(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), False)
        self.assertEqual(e.contiene_palabra(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), False)
        self.assertEqual(e.contiene_palabra(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), False)

    def test_conteo_caracteres_distintos(self):
        self.assertEqual(e.conteo_caracteres_distintos(*([-147],)), 1)
        self.assertEqual(e.conteo_caracteres_distintos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 24)
        self.assertEqual(e.conteo_caracteres_distintos(*('\x00',)), 1)
        self.assertEqual(e.conteo_caracteres_distintos(*('_flbk4gf',)), 7)
        self.assertEqual(e.conteo_caracteres_distintos(*([1000000],)), 1)
        self.assertEqual(e.conteo_caracteres_distintos(*('swrb97wg1tqk3p39d5o5jhe',)), 19)

    def test_palabra_con_mas_caracteres_distintos(self):
        self.assertEqual(e.palabra_con_mas_caracteres_distintos(*([''],)), '')
        self.assertEqual(e.palabra_con_mas_caracteres_distintos(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05')
        self.assertEqual(e.palabra_con_mas_caracteres_distintos(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), '!@#$%^&*()_+{}[]|:;<>?,./~`')
        self.assertEqual(e.palabra_con_mas_caracteres_distintos(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), '!@#$%^&*()_+{}[]|:;<>?,./~`')
        self.assertEqual(e.palabra_con_mas_caracteres_distintos(*(['oyc1dfqib0laro9pq2'],)), 'oyc1dfqib0laro9pq2')
        self.assertEqual(e.palabra_con_mas_caracteres_distintos(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i')

    def test_longitud_media_exacta(self):
        self.assertEqual(e.longitud_media_exacta(*([''],)), 0.0)
        self.assertEqual(e.longitud_media_exacta(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 13.933333333333334)
        self.assertEqual(e.longitud_media_exacta(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 11.0)
        self.assertEqual(e.longitud_media_exacta(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 14.090909090909092)
        self.assertEqual(e.longitud_media_exacta(*(['oyc1dfqib0laro9pq2'],)), 18.0)
        self.assertEqual(e.longitud_media_exacta(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 19.8)

    def test_palabras_de_longitud_impar(self):
        self.assertEqual(e.palabras_de_longitud_impar(*([''],)), 0)
        self.assertEqual(e.palabras_de_longitud_impar(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 9)
        self.assertEqual(e.palabras_de_longitud_impar(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 7)
        self.assertEqual(e.palabras_de_longitud_impar(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 9)
        self.assertEqual(e.palabras_de_longitud_impar(*(['oyc1dfqib0laro9pq2'],)), 0)
        self.assertEqual(e.palabras_de_longitud_impar(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 1)

    def test_rango_longitudes(self):
        self.assertEqual(e.rango_longitudes(*([''],)), 0)
        self.assertEqual(e.rango_longitudes(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 37)
        self.assertEqual(e.rango_longitudes(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 37)
        self.assertEqual(e.rango_longitudes(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 28)
        self.assertEqual(e.rango_longitudes(*(['oyc1dfqib0laro9pq2'],)), 0)
        self.assertEqual(e.rango_longitudes(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 37)

    def test_longitud_de_toda_la_frase(self):
        self.assertEqual(e.longitud_de_toda_la_frase(*([''],)), 0)
        self.assertEqual(e.longitud_de_toda_la_frase(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 223)
        self.assertEqual(e.longitud_de_toda_la_frase(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 203)
        self.assertEqual(e.longitud_de_toda_la_frase(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 165)
        self.assertEqual(e.longitud_de_toda_la_frase(*(['oyc1dfqib0laro9pq2'],)), 18)
        self.assertEqual(e.longitud_de_toda_la_frase(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 103)

    def test_cantidad_palabras_sin_repeticion(self):
        self.assertEqual(e.cantidad_palabras_sin_repeticion(*([-147],)), 1)
        self.assertEqual(e.cantidad_palabras_sin_repeticion(*([-68445],)), 1)
        self.assertEqual(e.cantidad_palabras_sin_repeticion(*([2],)), 1)
        self.assertEqual(e.cantidad_palabras_sin_repeticion(*([-128],)), 1)
        self.assertEqual(e.cantidad_palabras_sin_repeticion(*([2147483647],)), 1)
        self.assertEqual(e.cantidad_palabras_sin_repeticion(*([''],)), 1)

    def test_palabra_mas_cercana_en_longitud(self):
        self.assertEqual(e.palabra_mas_cercana_en_longitud(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), '🚀⚡🧠')
        self.assertEqual(e.palabra_mas_cercana_en_longitud(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), '!@#$%^&*()_+{}[]|:;<>?,./~`')
        self.assertEqual(e.palabra_mas_cercana_en_longitud(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), '845vqjivq9w44nk_0y6s0fobd3-72v')
        self.assertEqual(e.palabra_mas_cercana_en_longitud(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), 'u2p4gqv_ez4t4d1qld-ujbfbpha0')
        self.assertEqual(e.palabra_mas_cercana_en_longitud(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), '!@#$%^&*()_+{}[]|:;<>?,./~`')
        self.assertEqual(e.palabra_mas_cercana_en_longitud(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), ' ')

    def test_suma_longitudes_hasta_index(self):
        self.assertEqual(e.suma_longitudes_hasta_index(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), 0)
        self.assertEqual(e.suma_longitudes_hasta_index(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), 73)
        self.assertEqual(e.suma_longitudes_hasta_index(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), 67)
        self.assertEqual(e.suma_longitudes_hasta_index(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), 90)
        self.assertEqual(e.suma_longitudes_hasta_index(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), 54)
        self.assertEqual(e.suma_longitudes_hasta_index(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), 0)

    def test_cuenta_de_duplicados(self):
        self.assertEqual(e.cuenta_de_duplicados(*([-147],)), 0)
        self.assertEqual(e.cuenta_de_duplicados(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.cuenta_de_duplicados(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.cuenta_de_duplicados(*([-79037],)), 0)
        self.assertEqual(e.cuenta_de_duplicados(*([49383],)), 0)
        self.assertEqual(e.cuenta_de_duplicados(*([85629],)), 0)

    def test_longitud_de_sublista_creciente(self):
        self.assertEqual(e.longitud_de_sublista_creciente(*([-147],)), 1)
        self.assertEqual(e.longitud_de_sublista_creciente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 8)
        self.assertEqual(e.longitud_de_sublista_creciente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 8)
        self.assertEqual(e.longitud_de_sublista_creciente(*([-79037],)), 1)
        self.assertEqual(e.longitud_de_sublista_creciente(*([49383],)), 1)
        self.assertEqual(e.longitud_de_sublista_creciente(*([85629],)), 1)

    def test_primeras_palabras_duplicadas(self):
        self.assertEqual(e.primeras_palabras_duplicadas(*([-147],)), [])
        self.assertEqual(e.primeras_palabras_duplicadas(*([-68445],)), [])
        self.assertEqual(e.primeras_palabras_duplicadas(*([2],)), [])
        self.assertEqual(e.primeras_palabras_duplicadas(*([-128],)), [])
        self.assertEqual(e.primeras_palabras_duplicadas(*([2147483647],)), [])
        self.assertEqual(e.primeras_palabras_duplicadas(*([''],)), [])

    def test_es_palindromo_ignora_caso(self):
        self.assertEqual(e.es_palindromo_ignora_caso(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), False)
        self.assertEqual(e.es_palindromo_ignora_caso(*('\x00',)), True)
        self.assertEqual(e.es_palindromo_ignora_caso(*('_flbk4gf',)), False)
        self.assertEqual(e.es_palindromo_ignora_caso(*('swrb97wg1tqk3p39d5o5jhe',)), False)
        self.assertEqual(e.es_palindromo_ignora_caso(*("'",)), True)
        self.assertEqual(e.es_palindromo_ignora_caso(*('lrw60_dh7ri49h7q_hcnf',)), False)

    def test_longitud_palindromo_mas_largo(self):
        self.assertEqual(e.longitud_palindromo_mas_largo(*([''],)), 0)
        self.assertEqual(e.longitud_palindromo_mas_largo(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 3)
        self.assertEqual(e.longitud_palindromo_mas_largo(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 3)
        self.assertEqual(e.longitud_palindromo_mas_largo(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 1)
        self.assertEqual(e.longitud_palindromo_mas_largo(*(['oyc1dfqib0laro9pq2'],)), 0)
        self.assertEqual(e.longitud_palindromo_mas_largo(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 1)

    def test_ultimo_palindromo_en_lista(self):
        self.assertEqual(e.ultimo_palindromo_en_lista(*([''],)), '')
        self.assertEqual(e.ultimo_palindromo_en_lista(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), '"')
        self.assertEqual(e.ultimo_palindromo_en_lista(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), '0')
        self.assertEqual(e.ultimo_palindromo_en_lista(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), '0')
        self.assertEqual(e.ultimo_palindromo_en_lista(*(['oyc1dfqib0laro9pq2'],)), '')
        self.assertEqual(e.ultimo_palindromo_en_lista(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), ' ')

    def test_hay_palindromos_simetricos(self):
        self.assertEqual(e.hay_palindromos_simetricos(*([-147],)), False)
        self.assertEqual(e.hay_palindromos_simetricos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), True)
        self.assertEqual(e.hay_palindromos_simetricos(*('\x00',)), False)
        self.assertEqual(e.hay_palindromos_simetricos(*('_flbk4gf',)), False)
        self.assertEqual(e.hay_palindromos_simetricos(*([1000000],)), False)
        self.assertEqual(e.hay_palindromos_simetricos(*('swrb97wg1tqk3p39d5o5jhe',)), True)

    def test_maximo_palindromo_central(self):
        self.assertEqual(e.maximo_palindromo_central(*([-147],)), 0)
        self.assertEqual(e.maximo_palindromo_central(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 0)
        self.assertEqual(e.maximo_palindromo_central(*('\x00',)), 0)
        self.assertEqual(e.maximo_palindromo_central(*('_flbk4gf',)), 0)
        self.assertEqual(e.maximo_palindromo_central(*([1000000],)), 0)
        self.assertEqual(e.maximo_palindromo_central(*('swrb97wg1tqk3p39d5o5jhe',)), 0)

    def test_suma_digitos_de_palindromo(self):
        self.assertEqual(e.suma_digitos_de_palindromo(*(-90845,)), 0)
        self.assertEqual(e.suma_digitos_de_palindromo(*(True,)), 0)
        self.assertEqual(e.suma_digitos_de_palindromo(*(-74,)), 0)
        self.assertEqual(e.suma_digitos_de_palindromo(*(31880,)), 0)
        self.assertEqual(e.suma_digitos_de_palindromo(*(-32768,)), 0)
        self.assertEqual(e.suma_digitos_de_palindromo(*(-32768,)), 0)

    def test_palindromos_unicos(self):
        self.assertEqual(e.palindromos_unicos(*([''],)), [''])
        self.assertEqual(e.palindromos_unicos(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), ['aa', 'aba', '\x00', '0', '"'])
        self.assertEqual(e.palindromos_unicos(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), [' ', 'aba', '\t', '"', '0'])
        self.assertEqual(e.palindromos_unicos(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), ['\t', '\\', '0'])
        self.assertEqual(e.palindromos_unicos(*(['oyc1dfqib0laro9pq2'],)), [])
        self.assertEqual(e.palindromos_unicos(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), [' '])

    def test_cantidad_palindromos_por_len(self):
        self.assertEqual(e.cantidad_palindromos_por_len(*([''],)), {'0': 1})
        self.assertEqual(e.cantidad_palindromos_por_len(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {'2': 1, '3': 2, '1': 3})
        self.assertEqual(e.cantidad_palindromos_por_len(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {'1': 4, '3': 1})
        self.assertEqual(e.cantidad_palindromos_por_len(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {'1': 3})
        self.assertEqual(e.cantidad_palindromos_por_len(*(['oyc1dfqib0laro9pq2'],)), {})
        self.assertEqual(e.cantidad_palindromos_por_len(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'1': 1})

    def test_mayor_palindromo_por_valor(self):
        self.assertEqual(e.mayor_palindromo_por_valor(*([''],)), '')
        self.assertEqual(e.mayor_palindromo_por_valor(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 'aba')
        self.assertEqual(e.mayor_palindromo_por_valor(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 'aba')
        self.assertEqual(e.mayor_palindromo_por_valor(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), '\t')
        self.assertEqual(e.mayor_palindromo_por_valor(*(['oyc1dfqib0laro9pq2'],)), '')
        self.assertEqual(e.mayor_palindromo_por_valor(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), ' ')

    def test_posiciones_no_simetricas(self):
        self.assertEqual(e.posiciones_no_simetricas(*([-147],)), [])
        self.assertEqual(e.posiciones_no_simetricas(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18])
        self.assertEqual(e.posiciones_no_simetricas(*('\x00',)), [])
        self.assertEqual(e.posiciones_no_simetricas(*('_flbk4gf',)), [0, 1, 2, 3])
        self.assertEqual(e.posiciones_no_simetricas(*([1000000],)), [])
        self.assertEqual(e.posiciones_no_simetricas(*('swrb97wg1tqk3p39d5o5jhe',)), [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])

    def test_minimo_cambio_a_palindromo(self):
        self.assertEqual(e.minimo_cambio_a_palindromo(*([-147],)), 0)
        self.assertEqual(e.minimo_cambio_a_palindromo(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 18)
        self.assertEqual(e.minimo_cambio_a_palindromo(*('\x00',)), 0)
        self.assertEqual(e.minimo_cambio_a_palindromo(*('_flbk4gf',)), 4)
        self.assertEqual(e.minimo_cambio_a_palindromo(*([1000000],)), 0)
        self.assertEqual(e.minimo_cambio_a_palindromo(*('swrb97wg1tqk3p39d5o5jhe',)), 11)

    def test_frecuencia_palindromica_letra(self):
        self.assertEqual(e.frecuencia_palindromica_letra(*([-147],)), 1)
        self.assertEqual(e.frecuencia_palindromica_letra(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 4)
        self.assertEqual(e.frecuencia_palindromica_letra(*('\x00',)), 1)
        self.assertEqual(e.frecuencia_palindromica_letra(*('_flbk4gf',)), 2)
        self.assertEqual(e.frecuencia_palindromica_letra(*([1000000],)), 1)
        self.assertEqual(e.frecuencia_palindromica_letra(*('swrb97wg1tqk3p39d5o5jhe',)), 2)

    def test_es_palindromo_anagrama(self):
        self.assertEqual(e.es_palindromo_anagrama(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), False)
        self.assertEqual(e.es_palindromo_anagrama(*(' ', 'gf_')), False)
        self.assertEqual(e.es_palindromo_anagrama(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), False)
        self.assertEqual(e.es_palindromo_anagrama(*(' ', 'i54')), False)
        self.assertEqual(e.es_palindromo_anagrama(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), False)
        self.assertEqual(e.es_palindromo_anagrama(*('a', 'aba')), True)

    def test_primera_simetria_rupta(self):
        self.assertEqual(e.primera_simetria_rupta(*([-147],)), -1)
        self.assertEqual(e.primera_simetria_rupta(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 0)
        self.assertEqual(e.primera_simetria_rupta(*('\x00',)), -1)
        self.assertEqual(e.primera_simetria_rupta(*('_flbk4gf',)), 0)
        self.assertEqual(e.primera_simetria_rupta(*([1000000],)), -1)
        self.assertEqual(e.primera_simetria_rupta(*('swrb97wg1tqk3p39d5o5jhe',)), 0)

    def test_indice_palindroma_aleatoria(self):
        self.assertEqual(e.indice_palindroma_aleatoria(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), -1)
        self.assertEqual(e.indice_palindroma_aleatoria(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), 1)
        self.assertEqual(e.indice_palindroma_aleatoria(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), 0)
        self.assertEqual(e.indice_palindroma_aleatoria(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), -1)
        self.assertEqual(e.indice_palindroma_aleatoria(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), 6)
        self.assertEqual(e.indice_palindroma_aleatoria(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), 2)

    def test_contiguos_palindromos(self):
        self.assertEqual(e.contiguos_palindromos(*([-147],)), 0)
        self.assertEqual(e.contiguos_palindromos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 1)
        self.assertEqual(e.contiguos_palindromos(*('\x00',)), 0)
        self.assertEqual(e.contiguos_palindromos(*('_flbk4gf',)), 0)
        self.assertEqual(e.contiguos_palindromos(*([1000000],)), 0)
        self.assertEqual(e.contiguos_palindromos(*('swrb97wg1tqk3p39d5o5jhe',)), 2)

    def test_espejo_conjunta(self):
        self.assertEqual(e.espejo_conjunta(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), False)
        self.assertEqual(e.espejo_conjunta(*(' ', 'gf_')), False)
        self.assertEqual(e.espejo_conjunta(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), False)
        self.assertEqual(e.espejo_conjunta(*(' ', 'i54')), False)
        self.assertEqual(e.espejo_conjunta(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), False)
        self.assertEqual(e.espejo_conjunta(*('a', 'aba')), False)

    def test_longitud_orden_palindroma(self):
        self.assertEqual(e.longitud_orden_palindroma(*([''],)), 0)
        self.assertEqual(e.longitud_orden_palindroma(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 3)
        self.assertEqual(e.longitud_orden_palindroma(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 3)
        self.assertEqual(e.longitud_orden_palindroma(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 1)
        self.assertEqual(e.longitud_orden_palindroma(*(['oyc1dfqib0laro9pq2'],)), 0)
        self.assertEqual(e.longitud_orden_palindroma(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 1)

    def test_par_simetrico_maximo(self):
        self.assertEqual(e.par_simetrico_maximo(*([''],)), 0)
        self.assertEqual(e.par_simetrico_maximo(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 6)
        self.assertEqual(e.par_simetrico_maximo(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 6)
        self.assertEqual(e.par_simetrico_maximo(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 2)
        self.assertEqual(e.par_simetrico_maximo(*(['oyc1dfqib0laro9pq2'],)), 0)
        self.assertEqual(e.par_simetrico_maximo(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 2)

    def test_es_simetrica_multilingue(self):
        self.assertEqual(e.es_simetrica_multilingue(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), False)
        self.assertEqual(e.es_simetrica_multilingue(*('\x00',)), True)
        self.assertEqual(e.es_simetrica_multilingue(*('_flbk4gf',)), False)
        self.assertEqual(e.es_simetrica_multilingue(*('swrb97wg1tqk3p39d5o5jhe',)), False)
        self.assertEqual(e.es_simetrica_multilingue(*("'",)), True)
        self.assertEqual(e.es_simetrica_multilingue(*('lrw60_dh7ri49h7q_hcnf',)), False)

    def test_recuento_simetrias(self):
        self.assertEqual(e.recuento_simetrias(*([''],)), 1)
        self.assertEqual(e.recuento_simetrias(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 6)
        self.assertEqual(e.recuento_simetrias(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 5)
        self.assertEqual(e.recuento_simetrias(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 3)
        self.assertEqual(e.recuento_simetrias(*(['oyc1dfqib0laro9pq2'],)), 0)
        self.assertEqual(e.recuento_simetrias(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 1)

    def test_mas_frecuente_texto(self):
        self.assertEqual(e.mas_frecuente_texto(*([-147],)), -147)
        self.assertEqual(e.mas_frecuente_texto(*([-68445],)), -68445)
        self.assertEqual(e.mas_frecuente_texto(*([2],)), 2)
        self.assertEqual(e.mas_frecuente_texto(*([-128],)), -128)
        self.assertEqual(e.mas_frecuente_texto(*([2147483647],)), 2147483647)
        self.assertEqual(e.mas_frecuente_texto(*([''],)), '')

    def test_frecuencia_unico(self):
        self.assertEqual(e.frecuencia_unico(*([-147],)), 1)
        self.assertEqual(e.frecuencia_unico(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 17)
        self.assertEqual(e.frecuencia_unico(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 25)
        self.assertEqual(e.frecuencia_unico(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_unico(*([49383],)), 1)
        self.assertEqual(e.frecuencia_unico(*([85629],)), 1)

    def test_frecuencia_unicos_textos(self):
        self.assertEqual(e.frecuencia_unicos_textos(*([-147],)), 1)
        self.assertEqual(e.frecuencia_unicos_textos(*([-68445],)), 1)
        self.assertEqual(e.frecuencia_unicos_textos(*([2],)), 1)
        self.assertEqual(e.frecuencia_unicos_textos(*([-128],)), 1)
        self.assertEqual(e.frecuencia_unicos_textos(*([2147483647],)), 1)
        self.assertEqual(e.frecuencia_unicos_textos(*([''],)), 1)

    def test_es_uniforme_textos(self):
        self.assertEqual(e.es_uniforme_textos(*([-147],)), True)
        self.assertEqual(e.es_uniforme_textos(*([-68445],)), True)
        self.assertEqual(e.es_uniforme_textos(*([2],)), True)
        self.assertEqual(e.es_uniforme_textos(*([-128],)), True)
        self.assertEqual(e.es_uniforme_textos(*([2147483647],)), True)
        self.assertEqual(e.es_uniforme_textos(*([''],)), True)

    def test_empate_moda(self):
        self.assertEqual(e.empate_moda(*([-147],)), False)
        self.assertEqual(e.empate_moda(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), True)
        self.assertEqual(e.empate_moda(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), False)
        self.assertEqual(e.empate_moda(*([-79037],)), False)
        self.assertEqual(e.empate_moda(*([49383],)), False)
        self.assertEqual(e.empate_moda(*([85629],)), False)

    def test_empate_moda_textos(self):
        self.assertEqual(e.empate_moda_textos(*([-147],)), False)
        self.assertEqual(e.empate_moda_textos(*([-68445],)), False)
        self.assertEqual(e.empate_moda_textos(*([2],)), False)
        self.assertEqual(e.empate_moda_textos(*([-128],)), False)
        self.assertEqual(e.empate_moda_textos(*([2147483647],)), False)
        self.assertEqual(e.empate_moda_textos(*([''],)), False)

    def test_modas_lista(self):
        self.assertEqual(e.modas_lista(*([-147],)), [-147])
        self.assertEqual(e.modas_lista(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2147483648, -2, 2147483647])
        self.assertEqual(e.modas_lista(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [9223372036854775807])
        self.assertEqual(e.modas_lista(*([-79037],)), [-79037])
        self.assertEqual(e.modas_lista(*([49383],)), [49383])
        self.assertEqual(e.modas_lista(*([85629],)), [85629])

    def test_modas_textos(self):
        self.assertEqual(e.modas_textos(*([-147],)), [-147])
        self.assertEqual(e.modas_textos(*([-68445],)), [-68445])
        self.assertEqual(e.modas_textos(*([2],)), [2])
        self.assertEqual(e.modas_textos(*([-128],)), [-128])
        self.assertEqual(e.modas_textos(*([2147483647],)), [2147483647])
        self.assertEqual(e.modas_textos(*([''],)), [''])

    def test_par_de_unicos(self):
        self.assertEqual(e.par_de_unicos(*([-147],)), 0)
        self.assertEqual(e.par_de_unicos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 136)
        self.assertEqual(e.par_de_unicos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 300)
        self.assertEqual(e.par_de_unicos(*([-79037],)), 0)
        self.assertEqual(e.par_de_unicos(*([49383],)), 0)
        self.assertEqual(e.par_de_unicos(*([85629],)), 0)

    def test_pares_unicos_textos(self):
        self.assertEqual(e.pares_unicos_textos(*([-147],)), 0)
        self.assertEqual(e.pares_unicos_textos(*([-68445],)), 0)
        self.assertEqual(e.pares_unicos_textos(*([2],)), 0)
        self.assertEqual(e.pares_unicos_textos(*([-128],)), 0)
        self.assertEqual(e.pares_unicos_textos(*([2147483647],)), 0)
        self.assertEqual(e.pares_unicos_textos(*([''],)), 0)

    def test_valor_solo(self):
        self.assertEqual(e.valor_solo(*([-147],)), -147)
        self.assertEqual(e.valor_solo(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.valor_solo(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.valor_solo(*([-79037],)), -79037)
        self.assertEqual(e.valor_solo(*([49383],)), 49383)
        self.assertEqual(e.valor_solo(*([85629],)), 85629)

    def test_valor_solo_texto(self):
        self.assertEqual(e.valor_solo_texto(*([-147],)), -147)
        self.assertEqual(e.valor_solo_texto(*([-68445],)), -68445)
        self.assertEqual(e.valor_solo_texto(*([2],)), 2)
        self.assertEqual(e.valor_solo_texto(*([-128],)), -128)
        self.assertEqual(e.valor_solo_texto(*([2147483647],)), 2147483647)
        self.assertEqual(e.valor_solo_texto(*([''],)), '')

    def test_doble_de_moda(self):
        self.assertEqual(e.doble_de_moda(*([-147],)), 2)
        self.assertEqual(e.doble_de_moda(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.doble_de_moda(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 4)
        self.assertEqual(e.doble_de_moda(*([-79037],)), 2)
        self.assertEqual(e.doble_de_moda(*([49383],)), 2)
        self.assertEqual(e.doble_de_moda(*([85629],)), 2)

    def test_mitad_de_moda(self):
        self.assertEqual(e.mitad_de_moda(*([-147],)), 0)
        self.assertEqual(e.mitad_de_moda(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.mitad_de_moda(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.mitad_de_moda(*([-79037],)), 0)
        self.assertEqual(e.mitad_de_moda(*([49383],)), 0)
        self.assertEqual(e.mitad_de_moda(*([85629],)), 0)

    def test_diferencia_de_modas(self):
        self.assertEqual(e.diferencia_de_modas(*([-147],)), 0)
        self.assertEqual(e.diferencia_de_modas(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.diferencia_de_modas(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.diferencia_de_modas(*([-79037],)), 0)
        self.assertEqual(e.diferencia_de_modas(*([49383],)), 0)
        self.assertEqual(e.diferencia_de_modas(*([85629],)), 0)

    def test_proporcion_moda(self):
        self.assertEqual(e.proporcion_moda(*([-147],)), 100)
        self.assertEqual(e.proporcion_moda(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 8)
        self.assertEqual(e.proporcion_moda(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 7)
        self.assertEqual(e.proporcion_moda(*([-79037],)), 100)
        self.assertEqual(e.proporcion_moda(*([49383],)), 100)
        self.assertEqual(e.proporcion_moda(*([85629],)), 100)

    def test_proporcion_dominante(self):
        self.assertEqual(e.proporcion_dominante(*([-147],)), 100)
        self.assertEqual(e.proporcion_dominante(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 8)
        self.assertEqual(e.proporcion_dominante(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 7)
        self.assertEqual(e.proporcion_dominante(*([-79037],)), 100)
        self.assertEqual(e.proporcion_dominante(*([49383],)), 100)
        self.assertEqual(e.proporcion_dominante(*([85629],)), 100)

    def test_rango_de_frecuencias(self):
        self.assertEqual(e.rango_de_frecuencias(*([-147],)), 0)
        self.assertEqual(e.rango_de_frecuencias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.rango_de_frecuencias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.rango_de_frecuencias(*([-79037],)), 0)
        self.assertEqual(e.rango_de_frecuencias(*([49383],)), 0)
        self.assertEqual(e.rango_de_frecuencias(*([85629],)), 0)

    def test_valor_menos_frecuente(self):
        self.assertEqual(e.valor_menos_frecuente(*([-147],)), -147)
        self.assertEqual(e.valor_menos_frecuente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1000000)
        self.assertEqual(e.valor_menos_frecuente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854775808)
        self.assertEqual(e.valor_menos_frecuente(*([-79037],)), -79037)
        self.assertEqual(e.valor_menos_frecuente(*([49383],)), 49383)
        self.assertEqual(e.valor_menos_frecuente(*([85629],)), 85629)

    def test_valor_menos_frecuente_texto(self):
        self.assertEqual(e.valor_menos_frecuente_texto(*([-147],)), -147)
        self.assertEqual(e.valor_menos_frecuente_texto(*([-68445],)), -68445)
        self.assertEqual(e.valor_menos_frecuente_texto(*([2],)), 2)
        self.assertEqual(e.valor_menos_frecuente_texto(*([-128],)), -128)
        self.assertEqual(e.valor_menos_frecuente_texto(*([2147483647],)), 2147483647)
        self.assertEqual(e.valor_menos_frecuente_texto(*([''],)), '')

    def test_conteo_distintos(self):
        self.assertEqual(e.conteo_distintos(*([-147],)), 1)
        self.assertEqual(e.conteo_distintos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 21)
        self.assertEqual(e.conteo_distintos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 26)
        self.assertEqual(e.conteo_distintos(*([-79037],)), 1)
        self.assertEqual(e.conteo_distintos(*([49383],)), 1)
        self.assertEqual(e.conteo_distintos(*([85629],)), 1)

    def test_es_todos_distintos(self):
        self.assertEqual(e.es_todos_distintos(*([-147],)), True)
        self.assertEqual(e.es_todos_distintos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.es_todos_distintos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), False)
        self.assertEqual(e.es_todos_distintos(*([-79037],)), True)
        self.assertEqual(e.es_todos_distintos(*([49383],)), True)
        self.assertEqual(e.es_todos_distintos(*([85629],)), True)

    def test_es_todos_distintos_textos(self):
        self.assertEqual(e.es_todos_distintos_textos(*([-147],)), True)
        self.assertEqual(e.es_todos_distintos_textos(*([-68445],)), True)
        self.assertEqual(e.es_todos_distintos_textos(*([2],)), True)
        self.assertEqual(e.es_todos_distintos_textos(*([-128],)), True)
        self.assertEqual(e.es_todos_distintos_textos(*([2147483647],)), True)
        self.assertEqual(e.es_todos_distintos_textos(*([''],)), True)

    def test_total_repetidos(self):
        self.assertEqual(e.total_repetidos(*([-147],)), 0)
        self.assertEqual(e.total_repetidos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 8)
        self.assertEqual(e.total_repetidos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.total_repetidos(*([-79037],)), 0)
        self.assertEqual(e.total_repetidos(*([49383],)), 0)
        self.assertEqual(e.total_repetidos(*([85629],)), 0)

    def test_total_repetidos_textos(self):
        self.assertEqual(e.total_repetidos_textos(*([-147],)), 0)
        self.assertEqual(e.total_repetidos_textos(*([-68445],)), 0)
        self.assertEqual(e.total_repetidos_textos(*([2],)), 0)
        self.assertEqual(e.total_repetidos_textos(*([-128],)), 0)
        self.assertEqual(e.total_repetidos_textos(*([2147483647],)), 0)
        self.assertEqual(e.total_repetidos_textos(*([''],)), 0)

    def test_top_modas(self):
        self.assertEqual(e.top_modas(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.top_modas(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.top_modas(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, -141, -106, -102, -86, -2, -1, 0, 30, 70, 127, 46165])
        self.assertEqual(e.top_modas(*([58, -105, -30, -89828, 1, 2], 46)), [-89828, -105, -30, 1, 2, 58])
        self.assertEqual(e.top_modas(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-1000000, -2147483648, -134, -109, -48, -36, 22, 59, 81, 73607])
        self.assertEqual(e.top_modas(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_top_modas_textos(self):
        self.assertEqual(e.top_modas_textos(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), [])
        self.assertEqual(e.top_modas_textos(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), ['   ', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'aa', 'gavxld8fmm4_g-nx6', 'xzt6b5xc4bb7r_z7g2gh18rp'])
        self.assertEqual(e.top_modas_textos(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), ['845vqjivq9w44nk_0y6s0fobd3-72v', '\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0'])
        self.assertEqual(e.top_modas_textos(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), ['px0kq_zhaud4k8n-zg4y8hqip', 'qjfbihpl62tfoxzukelfpvv', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'áéíóúñÁÉÍÓÚÑüÜ'])
        self.assertEqual(e.top_modas_textos(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), [' ', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', '58p', 'azzu', 'gsuh', 'lm95g8o-j', '你好世界'])
        self.assertEqual(e.top_modas_textos(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), [])

    def test_hay_empate_exacto(self):
        self.assertEqual(e.hay_empate_exacto(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), False)
        self.assertEqual(e.hay_empate_exacto(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), False)
        self.assertEqual(e.hay_empate_exacto(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), False)
        self.assertEqual(e.hay_empate_exacto(*([58, -105, -30, -89828, 1, 2], 46)), False)
        self.assertEqual(e.hay_empate_exacto(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), False)
        self.assertEqual(e.hay_empate_exacto(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), False)

    def test_hay_empate_exacto_textos(self):
        self.assertEqual(e.hay_empate_exacto_textos(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), False)
        self.assertEqual(e.hay_empate_exacto_textos(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), False)
        self.assertEqual(e.hay_empate_exacto_textos(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), False)
        self.assertEqual(e.hay_empate_exacto_textos(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), False)
        self.assertEqual(e.hay_empate_exacto_textos(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), False)
        self.assertEqual(e.hay_empate_exacto_textos(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), False)

    def test_unir_conservando_orden(self):
        self.assertEqual(e.unir_conservando_orden(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67, -23208, -30910, 85157, -132])
        self.assertEqual(e.unir_conservando_orden(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -71773, 9223372036854775807, -10, 20692, -116, -60989, 31696, -2596, 109, -43])
        self.assertEqual(e.unir_conservando_orden(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, -110, 32767, -78029, 127, -2071, 64, -80849, 9223372036854775807, -2, -1, 121, 149, 511, -50, 43404, -58573, -95, 1000000, -134, -27, -65, -1000000, 47, -14547])
        self.assertEqual(e.unir_conservando_orden(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840, 85669, 9223372036854775807, -128, 47, 59, -4, -2147483648, 49870, 50173, 67698, -90, -101, 13, 41865, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])
        self.assertEqual(e.unir_conservando_orden(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144, -2, 100, 25567, -91277, 46])
        self.assertEqual(e.unir_conservando_orden(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834, -2147483648, -127, 91159])

    def test_unir_ordenada_sin_repetir(self):
        self.assertEqual(e.unir_ordenada_sin_repetir(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2147483648, -1000000, -34976, -32768, -30910, -23208, -132, -104, -98, -2, -1, 2, 16, 67, 14666, 21844, 38386, 68296, 85157, 1000000, 2147483647])
        self.assertEqual(e.unir_ordenada_sin_repetir(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-9223372036854775808, -2147483648, -73828, -71773, -60989, -45503, -32768, -2596, -150, -128, -126, -116, -82, -43, -10, 0, 79, 85, 109, 110, 127, 149, 20692, 31696, 59794, 67297, 1000000, 9223372036854775807])
        self.assertEqual(e.unir_ordenada_sin_repetir(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-9223372036854775808, -1000000, -80849, -78029, -72940, -58573, -49712, -32768, -21466, -14547, -2071, -134, -110, -95, -65, -50, -27, -2, -1, 0, 1, 11, 38, 47, 64, 107, 121, 127, 149, 511, 5963, 32767, 43404, 94366, 1000000, 9223372036854775807])
        self.assertEqual(e.unir_ordenada_sin_repetir(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [-2147483648, -36964, -131, -128, -101, -100, -90, -15, -14, -8, -4, 1, 2, 13, 47, 59, 87, 121, 41865, 49870, 50173, 50840, 67698, 69598, 85669, 92462, 1000000, 2147483647, 9223372036854775807])
        self.assertEqual(e.unir_ordenada_sin_repetir(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [-2147483648, -1000000, -91277, -32768, -136, -128, -119, -73, -46, -45, -2, 0, 1, 10, 13, 31, 43, 46, 57, 59, 63, 64, 100, 102, 112, 144, 150, 6917, 11697, 25567, 74793, 2147483647, 9223372036854775807])
        self.assertEqual(e.unir_ordenada_sin_repetir(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-2147483648, -24834, -11386, -131, -127, -114, -93, 0, 13, 34, 40, 73, 128, 147, 17638, 23934, 91159, 1000000])

    def test_interseccion_preservando_orden(self):
        self.assertEqual(e.interseccion_preservando_orden(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-1, -2])
        self.assertEqual(e.interseccion_preservando_orden(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [0, -9223372036854775808])
        self.assertEqual(e.interseccion_preservando_orden(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768, 127, -2])
        self.assertEqual(e.interseccion_preservando_orden(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.interseccion_preservando_orden(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [9223372036854775807])
        self.assertEqual(e.interseccion_preservando_orden(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_diferencia_izquierda(self):
        self.assertEqual(e.diferencia_izquierda(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, 1000000, -32768, -34976, -98, 16, 67])
        self.assertEqual(e.diferencia_izquierda(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -2147483648, -32768, 67297, 85, -126, -71773, 9223372036854775807, -10, 20692])
        self.assertEqual(e.diferencia_izquierda(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, 1, -21466, 0, -110, 32767, -78029, -2071, 64, -80849, 9223372036854775807, -1])
        self.assertEqual(e.diferencia_izquierda(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840])
        self.assertEqual(e.diferencia_izquierda(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -46, -45, 2147483647, 57, -2147483648, 144])
        self.assertEqual(e.diferencia_izquierda(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834])

    def test_diferencia_simetrica_ordenada(self):
        self.assertEqual(e.diferencia_simetrica_ordenada(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2147483648, -1000000, -34976, -32768, -30910, -23208, -132, -104, -98, 2, 16, 67, 14666, 21844, 38386, 68296, 85157, 1000000, 2147483647])
        self.assertEqual(e.diferencia_simetrica_ordenada(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-2147483648, -73828, -71773, -60989, -45503, -32768, -2596, -150, -128, -126, -116, -82, -43, -10, 79, 85, 109, 110, 127, 149, 20692, 31696, 59794, 67297, 1000000, 9223372036854775807])
        self.assertEqual(e.diferencia_simetrica_ordenada(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-9223372036854775808, -1000000, -80849, -78029, -72940, -58573, -49712, -21466, -14547, -2071, -134, -110, -95, -65, -50, -27, -1, 0, 1, 11, 38, 47, 64, 107, 121, 149, 511, 5963, 32767, 43404, 94366, 1000000, 9223372036854775807])
        self.assertEqual(e.diferencia_simetrica_ordenada(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [-2147483648, -36964, -131, -128, -101, -100, -90, -15, -14, -8, -4, 1, 2, 13, 47, 59, 87, 121, 41865, 49870, 50173, 50840, 67698, 69598, 85669, 92462, 1000000, 2147483647, 9223372036854775807])
        self.assertEqual(e.diferencia_simetrica_ordenada(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [-2147483648, -1000000, -91277, -32768, -136, -128, -119, -73, -46, -45, -2, 0, 1, 10, 13, 31, 43, 46, 57, 59, 63, 64, 100, 102, 112, 144, 150, 6917, 11697, 25567, 74793, 2147483647])
        self.assertEqual(e.diferencia_simetrica_ordenada(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-2147483648, -24834, -11386, -131, -127, -114, -93, 0, 13, 34, 40, 73, 128, 147, 17638, 23934, 91159, 1000000])

    def test_contar_comunes(self):
        self.assertEqual(e.contar_comunes(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), 2)
        self.assertEqual(e.contar_comunes(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), 2)
        self.assertEqual(e.contar_comunes(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), 3)
        self.assertEqual(e.contar_comunes(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 0)
        self.assertEqual(e.contar_comunes(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 1)
        self.assertEqual(e.contar_comunes(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 0)

    def test_contar_distintos_en_union(self):
        self.assertEqual(e.contar_distintos_en_union(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), 21)
        self.assertEqual(e.contar_distintos_en_union(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), 28)
        self.assertEqual(e.contar_distintos_en_union(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), 36)
        self.assertEqual(e.contar_distintos_en_union(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 29)
        self.assertEqual(e.contar_distintos_en_union(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 33)
        self.assertEqual(e.contar_distintos_en_union(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 18)

    def test_mediana_de_union_ordenada(self):
        self.assertEqual(e.mediana_de_union_ordenada(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), -1)
        self.assertEqual(e.mediana_de_union_ordenada(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), -82)
        self.assertEqual(e.mediana_de_union_ordenada(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), -1)
        self.assertEqual(e.mediana_de_union_ordenada(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 47)
        self.assertEqual(e.mediana_de_union_ordenada(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 31)
        self.assertEqual(e.mediana_de_union_ordenada(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 13)

    def test_elementos_comunes_una_vez(self):
        self.assertEqual(e.elementos_comunes_una_vez(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2, -1])
        self.assertEqual(e.elementos_comunes_una_vez(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [0])
        self.assertEqual(e.elementos_comunes_una_vez(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768, -2, 127])
        self.assertEqual(e.elementos_comunes_una_vez(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.elementos_comunes_una_vez(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [9223372036854775807])
        self.assertEqual(e.elementos_comunes_una_vez(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_duplicados_presentes_en_ambas(self):
        self.assertEqual(e.duplicados_presentes_en_ambas(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [])
        self.assertEqual(e.duplicados_presentes_en_ambas(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [])
        self.assertEqual(e.duplicados_presentes_en_ambas(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [])
        self.assertEqual(e.duplicados_presentes_en_ambas(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.duplicados_presentes_en_ambas(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [])
        self.assertEqual(e.duplicados_presentes_en_ambas(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_elementos_unicos_de_union(self):
        self.assertEqual(e.elementos_unicos_de_union(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2147483648, -1000000, -34976, -32768, -30910, -23208, -132, -104, -98, 2, 16, 67, 14666, 21844, 38386, 68296, 85157, 1000000, 2147483647])
        self.assertEqual(e.elementos_unicos_de_union(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-73828, -71773, -60989, -45503, -32768, -2596, -150, -128, -126, -116, -82, -43, -10, 79, 85, 109, 110, 127, 149, 20692, 31696, 59794, 67297, 1000000, 9223372036854775807])
        self.assertEqual(e.elementos_unicos_de_union(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-9223372036854775808, -1000000, -80849, -78029, -72940, -58573, -49712, -21466, -14547, -2071, -134, -110, -95, -65, -50, -27, -1, 0, 11, 38, 47, 64, 107, 121, 149, 511, 5963, 32767, 43404, 94366, 1000000, 9223372036854775807])
        self.assertEqual(e.elementos_unicos_de_union(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [-36964, -131, -101, -100, -90, -15, -14, -8, -4, 1, 2, 13, 47, 59, 87, 121, 41865, 49870, 50173, 50840, 67698, 69598, 85669, 92462, 1000000, 2147483647])
        self.assertEqual(e.elementos_unicos_de_union(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [-2147483648, -1000000, -91277, -32768, -136, -119, -73, -46, -45, -2, 1, 10, 13, 31, 43, 46, 57, 59, 63, 64, 100, 102, 112, 144, 150, 6917, 11697, 25567, 74793, 2147483647])
        self.assertEqual(e.elementos_unicos_de_union(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-2147483648, -24834, -11386, -131, -127, -114, -93, 0, 13, 34, 40, 73, 128, 147, 17638, 23934, 91159, 1000000])

    def test_caracteres_comunes_unicos(self):
        self.assertEqual(e.caracteres_comunes_unicos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), '9')
        self.assertEqual(e.caracteres_comunes_unicos(*(' ', 'gf_')), '')
        self.assertEqual(e.caracteres_comunes_unicos(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), '3s')
        self.assertEqual(e.caracteres_comunes_unicos(*(' ', 'i54')), '')
        self.assertEqual(e.caracteres_comunes_unicos(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), '')
        self.assertEqual(e.caracteres_comunes_unicos(*('a', 'aba')), 'a')

    def test_caracteres_union_unicos(self):
        self.assertEqual(e.caracteres_union_unicos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), '-01356789_abcdfghjklmnrstvyz')
        self.assertEqual(e.caracteres_union_unicos(*(' ', 'gf_')), ' _fg')
        self.assertEqual(e.caracteres_union_unicos(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), '0134578efhklnqrsuvy')
        self.assertEqual(e.caracteres_union_unicos(*(' ', 'i54')), ' 45i')
        self.assertEqual(e.caracteres_union_unicos(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), '014789_bcdfghnqruz')
        self.assertEqual(e.caracteres_union_unicos(*('a', 'aba')), 'ab')

    def test_caracteres_solo_en_primero(self):
        self.assertEqual(e.caracteres_solo_en_primero(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), '-015678abcdghjklmnrstyz')
        self.assertEqual(e.caracteres_solo_en_primero(*(' ', 'gf_')), ' ')
        self.assertEqual(e.caracteres_solo_en_primero(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), 'v')
        self.assertEqual(e.caracteres_solo_en_primero(*(' ', 'i54')), ' ')
        self.assertEqual(e.caracteres_solo_en_primero(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), '0')
        self.assertEqual(e.caracteres_solo_en_primero(*('a', 'aba')), '')

    def test_interseccion_ordenada_bisect(self):
        self.assertEqual(e.interseccion_ordenada_bisect(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2, -1])
        self.assertEqual(e.interseccion_ordenada_bisect(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-9223372036854775808, 0])
        self.assertEqual(e.interseccion_ordenada_bisect(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768, -2, 127])
        self.assertEqual(e.interseccion_ordenada_bisect(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.interseccion_ordenada_bisect(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [9223372036854775807])
        self.assertEqual(e.interseccion_ordenada_bisect(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_interseccion_multiset(self):
        self.assertEqual(e.interseccion_multiset(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2, -1])
        self.assertEqual(e.interseccion_multiset(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-9223372036854775808, 0])
        self.assertEqual(e.interseccion_multiset(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768, -2, 127])
        self.assertEqual(e.interseccion_multiset(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.interseccion_multiset(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [9223372036854775807])
        self.assertEqual(e.interseccion_multiset(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_prefix_sum(self):
        self.assertEqual(e.prefix_sum(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum(*([59],)), [59])
        self.assertEqual(e.prefix_sum(*([57],)), [57])

    def test_prefix_sum_list(self):
        self.assertEqual(e.prefix_sum_list(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_list(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_list(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_list(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum_list(*([59],)), [59])
        self.assertEqual(e.prefix_sum_list(*([57],)), [57])

    def test_prefix_sum_string(self):
        self.assertEqual(e.prefix_sum_string(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), [98, 146, 246, 356, 453, 498, 595, 716, 831, 945, 1045, 1094, 1148, 1264, 1319, 1425, 1547, 1603, 1702, 1824, 1940, 2038, 2091, 2190, 2298, 2352, 2459, 2580, 2684, 2739, 2861, 2918, 3017, 3126, 3174, 3295, 3398, 3497])
        self.assertEqual(e.prefix_sum_string(*('\x00',)), [0])
        self.assertEqual(e.prefix_sum_string(*('_flbk4gf',)), [95, 197, 305, 403, 510, 562, 665, 767])
        self.assertEqual(e.prefix_sum_string(*('swrb97wg1tqk3p39d5o5jhe',)), [115, 234, 348, 446, 503, 558, 677, 780, 829, 945, 1058, 1165, 1216, 1328, 1379, 1436, 1536, 1589, 1700, 1753, 1859, 1963, 2064])
        self.assertEqual(e.prefix_sum_string(*("'",)), [39])
        self.assertEqual(e.prefix_sum_string(*('lrw60_dh7ri49h7q_hcnf',)), [108, 222, 341, 395, 443, 538, 638, 742, 797, 911, 1016, 1068, 1125, 1229, 1284, 1397, 1492, 1596, 1695, 1805, 1907])

    def test_prefix_sum_negative(self):
        self.assertEqual(e.prefix_sum_negative(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_negative(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_negative(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_negative(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum_negative(*([59],)), [59])
        self.assertEqual(e.prefix_sum_negative(*([57],)), [57])

    def test_prefix_sum_empty(self):
        self.assertEqual(e.prefix_sum_empty(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_empty(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_empty(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_empty(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum_empty(*([59],)), [59])
        self.assertEqual(e.prefix_sum_empty(*([57],)), [57])

    def test_prefix_sum_single(self):
        self.assertEqual(e.prefix_sum_single(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_single(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647])
        self.assertEqual(e.prefix_sum_single(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88])
        self.assertEqual(e.prefix_sum_single(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_single(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_single(*([85629],)), [85629])

    def test_prefix_sum_duplicates(self):
        self.assertEqual(e.prefix_sum_duplicates(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_duplicates(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_duplicates(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_duplicates(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum_duplicates(*([59],)), [59])
        self.assertEqual(e.prefix_sum_duplicates(*([57],)), [57])

    def test_prefix_sum_sorted(self):
        self.assertEqual(e.prefix_sum_sorted(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_sorted(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_sorted(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_sorted(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum_sorted(*([59],)), [59])
        self.assertEqual(e.prefix_sum_sorted(*([57],)), [57])

    def test_prefix_sum_reverse(self):
        self.assertEqual(e.prefix_sum_reverse(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_reverse(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_reverse(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_reverse(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum_reverse(*([59],)), [59])
        self.assertEqual(e.prefix_sum_reverse(*([57],)), [57])

    def test_prefix_sum_mod(self):
        self.assertEqual(e.prefix_sum_mod(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [-75, -13958, -13942, -73112, -73119, -73114, -72969])
        self.assertEqual(e.prefix_sum_mod(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [40, 40, 104, 47, 33, 54, 54, 84, 109, 108, 22, 20])
        self.assertEqual(e.prefix_sum_mod(*([58, -105, -30, -89828, 1, 2], 46)), [12, 45, 15, 25, 26, 28])
        self.assertEqual(e.prefix_sum_mod(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [75, 75, 41, 16, 33, 94, 17, 39, 5, 64, 28, 0])
        self.assertEqual(e.prefix_sum_mod(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [-70, -122, -58, -118, -119, -18, -27, -25, -98, -94])
        self.assertEqual(e.prefix_sum_mod(*([-1, 2147483647, -9223372036854775808, -10704, 37, 32767, -100, 11338, 94, 9223372036854775807, -79, 137, -45903, 82196, -30, -138, 127, 1000000, -1, -41, -78760, 127, 2775, -19, -2147483648, -6337, -83, 2, 39663, 59746, -128, 22430, 31], 4081)), [4080, 231, 1840, 3379, 3416, 3535, 3435, 2530, 2624, 1014, 935, 1072, 60, 636, 606, 468, 595, 750, 749, 708, 3568, 3695, 2389, 2370, 2137, 3962, 3879, 3881, 2734, 1265, 1137, 3162, 3193])

    def test_prefix_sum_cumulative(self):
        self.assertEqual(e.prefix_sum_cumulative(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_cumulative(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_cumulative(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_cumulative(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum_cumulative(*([59],)), [59])
        self.assertEqual(e.prefix_sum_cumulative(*([57],)), [57])

    def test_prefix_sum_prefix(self):
        self.assertEqual(e.prefix_sum_prefix(*([-147],)), [-147])
        self.assertEqual(e.prefix_sum_prefix(*([-79037],)), [-79037])
        self.assertEqual(e.prefix_sum_prefix(*([49383],)), [49383])
        self.assertEqual(e.prefix_sum_prefix(*([85629],)), [85629])
        self.assertEqual(e.prefix_sum_prefix(*([59],)), [59])
        self.assertEqual(e.prefix_sum_prefix(*([57],)), [57])

    def test_range_sum_prefix(self):
        self.assertEqual(e.range_sum_prefix(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.range_sum_prefix(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.range_sum_prefix(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.range_sum_prefix(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 173938339387)
        self.assertEqual(e.range_sum_prefix(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.range_sum_prefix(*([-82883, 32767, 4], True, -43)), 0)

    def test_prefix_sum_prefix_sum(self):
        self.assertEqual(e.prefix_sum_prefix_sum(*([-147],)), -147)
        self.assertEqual(e.prefix_sum_prefix_sum(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -322818021332871167393)
        self.assertEqual(e.prefix_sum_prefix_sum(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 119903836479142379036)
        self.assertEqual(e.prefix_sum_prefix_sum(*([-79037],)), -79037)
        self.assertEqual(e.prefix_sum_prefix_sum(*([49383],)), 49383)
        self.assertEqual(e.prefix_sum_prefix_sum(*([85629],)), 85629)

    def test_range_sum_prefix_sum(self):
        self.assertEqual(e.range_sum_prefix_sum(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.range_sum_prefix_sum(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.range_sum_prefix_sum(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.range_sum_prefix_sum(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 173938339387)
        self.assertEqual(e.range_sum_prefix_sum(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.range_sum_prefix_sum(*([-82883, 32767, 4], True, -43)), 0)

    def test_prefix_sum_prefix_range(self):
        self.assertEqual(e.prefix_sum_prefix_range(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.prefix_sum_prefix_range(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.prefix_sum_prefix_range(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.prefix_sum_prefix_range(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 173938339447)
        self.assertEqual(e.prefix_sum_prefix_range(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.prefix_sum_prefix_range(*([-82883, 32767, 4], True, -43)), 0)

    def test_range_sum_prefix_range(self):
        self.assertEqual(e.range_sum_prefix_range(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.range_sum_prefix_range(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.range_sum_prefix_range(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.range_sum_prefix_range(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 173938339447)
        self.assertEqual(e.range_sum_prefix_range(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.range_sum_prefix_range(*([-82883, 32767, 4], True, -43)), 0)

    def test_prefix_sum_suffix_range(self):
        self.assertEqual(e.prefix_sum_suffix_range(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.prefix_sum_suffix_range(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.prefix_sum_suffix_range(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.prefix_sum_suffix_range(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 19274328848)
        self.assertEqual(e.prefix_sum_suffix_range(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.prefix_sum_suffix_range(*([-82883, 32767, 4], True, -43)), 0)

    def test_prefix_sum_prefix_suffix(self):
        self.assertEqual(e.prefix_sum_prefix_suffix(*([-147],)), -294)
        self.assertEqual(e.prefix_sum_prefix_suffix(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -479615345916475842996)
        self.assertEqual(e.prefix_sum_prefix_suffix(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 258254417031970837548)
        self.assertEqual(e.prefix_sum_prefix_suffix(*([-79037],)), -158074)
        self.assertEqual(e.prefix_sum_prefix_suffix(*([49383],)), 98766)
        self.assertEqual(e.prefix_sum_prefix_suffix(*([85629],)), 171258)

    def test_range_sum_prefix_suffix(self):
        self.assertEqual(e.range_sum_prefix_suffix(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.range_sum_prefix_suffix(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.range_sum_prefix_suffix(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.range_sum_prefix_suffix(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 193212668235)
        self.assertEqual(e.range_sum_prefix_suffix(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.range_sum_prefix_suffix(*([-82883, 32767, 4], True, -43)), 0)

    def test_ventana_inicial(self):
        self.assertEqual(e.ventana_inicial(*(-90845, -9223372036854775808)), [])
        self.assertEqual(e.ventana_inicial(*(True, 87)), [0])
        self.assertEqual(e.ventana_inicial(*(0, -34510)), [])
        self.assertEqual(e.ventana_inicial(*(-105, 1000000)), [])
        self.assertEqual(e.ventana_inicial(*(31, -48)), [])
        self.assertEqual(e.ventana_inicial(*(-32768, 9223372036854775807)), [])

    def test_racha_mas_larga_de_ones(self):
        self.assertEqual(e.racha_mas_larga_de_ones(*([-147],)), 0)
        self.assertEqual(e.racha_mas_larga_de_ones(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.racha_mas_larga_de_ones(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.racha_mas_larga_de_ones(*([-79037],)), 0)
        self.assertEqual(e.racha_mas_larga_de_ones(*([49383],)), 0)
        self.assertEqual(e.racha_mas_larga_de_ones(*([85629],)), 0)

    def test_dias_consecutivos_mas_largos(self):
        self.assertEqual(e.dias_consecutivos_mas_largos(*([-147],)), 0)
        self.assertEqual(e.dias_consecutivos_mas_largos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.dias_consecutivos_mas_largos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.dias_consecutivos_mas_largos(*([-79037],)), 0)
        self.assertEqual(e.dias_consecutivos_mas_largos(*([49383],)), 0)
        self.assertEqual(e.dias_consecutivos_mas_largos(*([85629],)), 0)

    def test_longitud_de_la_mayor_tanda_de_repetidos(self):
        self.assertEqual(e.longitud_de_la_mayor_tanda_de_repetidos(*([-147],)), 1)
        self.assertEqual(e.longitud_de_la_mayor_tanda_de_repetidos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 1)
        self.assertEqual(e.longitud_de_la_mayor_tanda_de_repetidos(*('\x00',)), 1)
        self.assertEqual(e.longitud_de_la_mayor_tanda_de_repetidos(*('_flbk4gf',)), 1)
        self.assertEqual(e.longitud_de_la_mayor_tanda_de_repetidos(*([1000000],)), 1)
        self.assertEqual(e.longitud_de_la_mayor_tanda_de_repetidos(*('swrb97wg1tqk3p39d5o5jhe',)), 1)

    def test_indice_del_inicio_de_la_mayor_racha_igual(self):
        self.assertEqual(e.indice_del_inicio_de_la_mayor_racha_igual(*([-147],)), 0)
        self.assertEqual(e.indice_del_inicio_de_la_mayor_racha_igual(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 0)
        self.assertEqual(e.indice_del_inicio_de_la_mayor_racha_igual(*('\x00',)), 0)
        self.assertEqual(e.indice_del_inicio_de_la_mayor_racha_igual(*('_flbk4gf',)), 0)
        self.assertEqual(e.indice_del_inicio_de_la_mayor_racha_igual(*([1000000],)), 0)
        self.assertEqual(e.indice_del_inicio_de_la_mayor_racha_igual(*('swrb97wg1tqk3p39d5o5jhe',)), 0)

    def test_racha_consecutiva_en_dias(self):
        self.assertEqual(e.racha_consecutiva_en_dias(*([-147],)), 0)
        self.assertEqual(e.racha_consecutiva_en_dias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.racha_consecutiva_en_dias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.racha_consecutiva_en_dias(*([-79037],)), 0)
        self.assertEqual(e.racha_consecutiva_en_dias(*([49383],)), 0)
        self.assertEqual(e.racha_consecutiva_en_dias(*([85629],)), 0)

    def test_racha_de_iguales_entre_lista(self):
        self.assertEqual(e.racha_de_iguales_entre_lista(*([-147],)), 1)
        self.assertEqual(e.racha_de_iguales_entre_lista(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.racha_de_iguales_entre_lista(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.racha_de_iguales_entre_lista(*([-79037],)), 1)
        self.assertEqual(e.racha_de_iguales_entre_lista(*([49383],)), 1)
        self.assertEqual(e.racha_de_iguales_entre_lista(*([85629],)), 1)

    def test_mayor_racha_de_unicos_iguales(self):
        self.assertEqual(e.mayor_racha_de_unicos_iguales(*([-147],)), 1)
        self.assertEqual(e.mayor_racha_de_unicos_iguales(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 17)
        self.assertEqual(e.mayor_racha_de_unicos_iguales(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 21)
        self.assertEqual(e.mayor_racha_de_unicos_iguales(*([-79037],)), 1)
        self.assertEqual(e.mayor_racha_de_unicos_iguales(*([49383],)), 1)
        self.assertEqual(e.mayor_racha_de_unicos_iguales(*([85629],)), 1)

    def test_mayor_racha_de_unicos_en_palabras(self):
        self.assertEqual(e.mayor_racha_de_unicos_en_palabras(*([-147],)), 1)
        self.assertEqual(e.mayor_racha_de_unicos_en_palabras(*([-68445],)), 1)
        self.assertEqual(e.mayor_racha_de_unicos_en_palabras(*([2],)), 1)
        self.assertEqual(e.mayor_racha_de_unicos_en_palabras(*([-128],)), 1)
        self.assertEqual(e.mayor_racha_de_unicos_en_palabras(*([2147483647],)), 1)
        self.assertEqual(e.mayor_racha_de_unicos_en_palabras(*([''],)), 1)

    def test_sublista_de_unicos_mas_larga(self):
        self.assertEqual(e.sublista_de_unicos_mas_larga(*([-147],)), [-147])
        self.assertEqual(e.sublista_de_unicos_mas_larga(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2])
        self.assertEqual(e.sublista_de_unicos_mas_larga(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918])
        self.assertEqual(e.sublista_de_unicos_mas_larga(*([-79037],)), [-79037])
        self.assertEqual(e.sublista_de_unicos_mas_larga(*([49383],)), [49383])
        self.assertEqual(e.sublista_de_unicos_mas_larga(*([85629],)), [85629])

    def test_sublista_de_unicos_mas_larga_palabras(self):
        self.assertEqual(e.sublista_de_unicos_mas_larga_palabras(*([-147],)), [-147])
        self.assertEqual(e.sublista_de_unicos_mas_larga_palabras(*([-68445],)), [-68445])
        self.assertEqual(e.sublista_de_unicos_mas_larga_palabras(*([2],)), [2])
        self.assertEqual(e.sublista_de_unicos_mas_larga_palabras(*([-128],)), [-128])
        self.assertEqual(e.sublista_de_unicos_mas_larga_palabras(*([2147483647],)), [2147483647])
        self.assertEqual(e.sublista_de_unicos_mas_larga_palabras(*([''],)), [''])

    def test_racha_de_palabras_iguales_mayor(self):
        self.assertEqual(e.racha_de_palabras_iguales_mayor(*([-147],)), 1)
        self.assertEqual(e.racha_de_palabras_iguales_mayor(*([-68445],)), 1)
        self.assertEqual(e.racha_de_palabras_iguales_mayor(*([2],)), 1)
        self.assertEqual(e.racha_de_palabras_iguales_mayor(*([-128],)), 1)
        self.assertEqual(e.racha_de_palabras_iguales_mayor(*([2147483647],)), 1)
        self.assertEqual(e.racha_de_palabras_iguales_mayor(*([''],)), 1)

    def test_mayor_tanda_de_palabras_iguales(self):
        self.assertEqual(e.mayor_tanda_de_palabras_iguales(*([-147],)), 1)
        self.assertEqual(e.mayor_tanda_de_palabras_iguales(*([-68445],)), 1)
        self.assertEqual(e.mayor_tanda_de_palabras_iguales(*([2],)), 1)
        self.assertEqual(e.mayor_tanda_de_palabras_iguales(*([-128],)), 1)
        self.assertEqual(e.mayor_tanda_de_palabras_iguales(*([2147483647],)), 1)
        self.assertEqual(e.mayor_tanda_de_palabras_iguales(*([''],)), 1)

    def test_racha_de_palabras_con_igual_longitud(self):
        self.assertEqual(e.racha_de_palabras_con_igual_longitud(*([-147],)), 1)
        self.assertEqual(e.racha_de_palabras_con_igual_longitud(*([-68445],)), 1)
        self.assertEqual(e.racha_de_palabras_con_igual_longitud(*([2],)), 1)
        self.assertEqual(e.racha_de_palabras_con_igual_longitud(*([-128],)), 1)
        self.assertEqual(e.racha_de_palabras_con_igual_longitud(*([2147483647],)), 1)
        self.assertEqual(e.racha_de_palabras_con_igual_longitud(*([''],)), 1)

    def test_racha_de_palabras_aisladas(self):
        self.assertEqual(e.racha_de_palabras_aisladas(*([-147],)), 1)
        self.assertEqual(e.racha_de_palabras_aisladas(*([-68445],)), 1)
        self.assertEqual(e.racha_de_palabras_aisladas(*([2],)), 1)
        self.assertEqual(e.racha_de_palabras_aisladas(*([-128],)), 1)
        self.assertEqual(e.racha_de_palabras_aisladas(*([2147483647],)), 1)
        self.assertEqual(e.racha_de_palabras_aisladas(*([''],)), 1)

    def test_racha_de_valores_crecientes(self):
        self.assertEqual(e.racha_de_valores_crecientes(*([-147],)), 1)
        self.assertEqual(e.racha_de_valores_crecientes(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 3)
        self.assertEqual(e.racha_de_valores_crecientes(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 4)
        self.assertEqual(e.racha_de_valores_crecientes(*([-79037],)), 1)
        self.assertEqual(e.racha_de_valores_crecientes(*([49383],)), 1)
        self.assertEqual(e.racha_de_valores_crecientes(*([85629],)), 1)

    def test_racha_de_valores_decrecientes(self):
        self.assertEqual(e.racha_de_valores_decrecientes(*([-147],)), 1)
        self.assertEqual(e.racha_de_valores_decrecientes(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 5)
        self.assertEqual(e.racha_de_valores_decrecientes(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 4)
        self.assertEqual(e.racha_de_valores_decrecientes(*([-79037],)), 1)
        self.assertEqual(e.racha_de_valores_decrecientes(*([49383],)), 1)
        self.assertEqual(e.racha_de_valores_decrecientes(*([85629],)), 1)

    def test_mayor_racha_creciente_con_saltos(self):
        self.assertEqual(e.mayor_racha_creciente_con_saltos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.mayor_racha_creciente_con_saltos(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.mayor_racha_creciente_con_saltos(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 2)
        self.assertEqual(e.mayor_racha_creciente_con_saltos(*([58, -105, -30, -89828, 1, 2], 46)), 2)
        self.assertEqual(e.mayor_racha_creciente_con_saltos(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 1)
        self.assertEqual(e.mayor_racha_creciente_con_saltos(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_pares_suma_si_existen(self):
        self.assertEqual(e.pares_suma_si_existen(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), False)
        self.assertEqual(e.pares_suma_si_existen(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), False)
        self.assertEqual(e.pares_suma_si_existen(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), True)
        self.assertEqual(e.pares_suma_si_existen(*([58, -105, -30, -89828, 1, 2], 46)), False)
        self.assertEqual(e.pares_suma_si_existen(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), False)
        self.assertEqual(e.pares_suma_si_existen(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), False)

    def test_frecuencias_consecutivas(self):
        self.assertEqual(e.frecuencias_consecutivas(*([-147],)), 0)
        self.assertEqual(e.frecuencias_consecutivas(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.frecuencias_consecutivas(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.frecuencias_consecutivas(*([-79037],)), 0)
        self.assertEqual(e.frecuencias_consecutivas(*([49383],)), 0)
        self.assertEqual(e.frecuencias_consecutivas(*([85629],)), 0)

    def test_indices_frecuencia_cero(self):
        self.assertEqual(e.indices_frecuencia_cero(*([-147],)), [])
        self.assertEqual(e.indices_frecuencia_cero(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [6, 3, 4, 13])
        self.assertEqual(e.indices_frecuencia_cero(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [10])
        self.assertEqual(e.indices_frecuencia_cero(*([-79037],)), [])
        self.assertEqual(e.indices_frecuencia_cero(*([49383],)), [])
        self.assertEqual(e.indices_frecuencia_cero(*([85629],)), [])

    def test_frecuencias_mas_altas(self):
        self.assertEqual(e.frecuencias_mas_altas(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), [])
        self.assertEqual(e.frecuencias_mas_altas(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), [])
        self.assertEqual(e.frecuencias_mas_altas(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), [-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2])
        self.assertEqual(e.frecuencias_mas_altas(*([58, -105, -30, -89828, 1, 2], 46)), [58, -105, -30, -89828, 1, 2])
        self.assertEqual(e.frecuencias_mas_altas(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), [-1000000, -109, -134, -2147483648, -48, 73607, 22, 59, -36, 81])
        self.assertEqual(e.frecuencias_mas_altas(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), [])

    def test_agrupar_por_inicial_de_palabra(self):
        self.assertEqual(e.agrupar_por_inicial_de_palabra(*([''],)), {'': 1})
        self.assertEqual(e.agrupar_por_inicial_de_palabra(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {'a': 3, '\x00': 1, 'z': 1, '1': 1, 'e': 1, '3': 2, 'y': 1, '0': 1, '9': 1, '"': 1, 'i': 1, '8': 1})
        self.assertEqual(e.agrupar_por_inicial_de_palabra(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {'b': 1, ' ': 1, '\r': 1, 'a': 1, '!': 1, 'f': 1, '0': 2, '\t': 1, '"': 1, '5': 1, 'd': 1, 'c': 1, 'r': 1, '-': 1, 'w': 1, 'j': 1})
        self.assertEqual(e.agrupar_por_inicial_de_palabra(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {'!': 1, '\t': 1, '\\': 1, 's': 1, '7': 1, '0': 1, 'x': 1, 'o': 1, '5': 1, '-': 1, '3': 1})
        self.assertEqual(e.agrupar_por_inicial_de_palabra(*(['oyc1dfqib0laro9pq2'],)), {'o': 1})
        self.assertEqual(e.agrupar_por_inicial_de_palabra(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'d': 1, 'k': 2, ' ': 1, '\r': 1})

    def test_agrupar_por_final_de_palabra(self):
        self.assertEqual(e.agrupar_por_final_de_palabra(*([''],)), {'': 1})
        self.assertEqual(e.agrupar_por_final_de_palabra(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {'a': 5, '\x00': 1, '_': 1, 'r': 1, 'o': 1, '5': 1, 'v': 1, '0': 1, '"': 1, 'd': 1, '1': 1})
        self.assertEqual(e.agrupar_por_final_de_palabra(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {'k': 1, ' ': 1, '\n': 1, 'a': 1, '`': 1, 'n': 1, '8': 1, '\t': 1, '"': 1, 'b': 1, 'h': 1, '5': 1, 'm': 1, '1': 1, 'w': 1, '0': 1, '3': 1})
        self.assertEqual(e.agrupar_por_final_de_palabra(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {'`': 1, '\t': 1, '\\': 1, 't': 2, 'p': 1, '0': 1, 's': 1, 'm': 1, '1': 1, '5': 1})
        self.assertEqual(e.agrupar_por_final_de_palabra(*(['oyc1dfqib0laro9pq2'],)), {'2': 1})
        self.assertEqual(e.agrupar_por_final_de_palabra(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'f': 1, 'i': 1, ' ': 1, 'k': 1, '\n': 1})

    def test_agrupar_por_longitud_exacta(self):
        self.assertEqual(e.agrupar_por_longitud_exacta(*([''],)), {0: 1})
        self.assertEqual(e.agrupar_por_longitud_exacta(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {2: 3, 3: 2, 1: 3, 30: 1, 35: 1, 15: 1, 38: 1, 26: 1, 17: 1, 33: 1})
        self.assertEqual(e.agrupar_por_longitud_exacta(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {15: 1, 1: 4, 2: 2, 3: 1, 27: 1, 20: 1, 4: 1, 26: 1, 8: 1, 18: 1, 10: 2, 38: 1})
        self.assertEqual(e.agrupar_por_longitud_exacta(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {27: 2, 1: 3, 29: 1, 25: 1, 15: 2, 12: 1, 2: 1})
        self.assertEqual(e.agrupar_por_longitud_exacta(*(['oyc1dfqib0laro9pq2'],)), {18: 1})
        self.assertEqual(e.agrupar_por_longitud_exacta(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {32: 1, 38: 1, 1: 1, 26: 1, 2: 1})

    def test_agrupar_por_resto_de_longitud(self):
        self.assertEqual(e.agrupar_por_resto_de_longitud(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), {})
        self.assertEqual(e.agrupar_por_resto_de_longitud(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), {24: 1, 3: 1, 17: 1, 2: 1, 27: 1})
        self.assertEqual(e.agrupar_por_resto_de_longitud(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), {1: 1, 20: 1, 16: 1, 30: 1})
        self.assertEqual(e.agrupar_por_resto_de_longitud(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), {25: 1, 28: 1, 23: 1, 14: 1})
        self.assertEqual(e.agrupar_por_resto_de_longitud(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), {3: 1, 4: 3, 27: 1, 2: 1, 9: 1, 1: 1})
        self.assertEqual(e.agrupar_por_resto_de_longitud(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), {})

    def test_agrupar_por_palindromos(self):
        self.assertEqual(e.agrupar_por_palindromos(*([''],)), {True: 1})
        self.assertEqual(e.agrupar_por_palindromos(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {True: 6, False: 9})
        self.assertEqual(e.agrupar_por_palindromos(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {False: 12, True: 5})
        self.assertEqual(e.agrupar_por_palindromos(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {False: 8, True: 3})
        self.assertEqual(e.agrupar_por_palindromos(*(['oyc1dfqib0laro9pq2'],)), {False: 1})
        self.assertEqual(e.agrupar_por_palindromos(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {False: 4, True: 1})

    def test_agrupar_por_numero_de_vocales(self):
        self.assertEqual(e.agrupar_por_numero_de_vocales(*([''],)), {0: 1})
        self.assertEqual(e.agrupar_por_numero_de_vocales(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {2: 4, 0: 3, 3: 3, 4: 1, 1: 4})
        self.assertEqual(e.agrupar_por_numero_de_vocales(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {3: 2, 0: 10, 2: 1, 1: 3, 4: 1})
        self.assertEqual(e.agrupar_por_numero_de_vocales(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {0: 5, 3: 3, 2: 1, 4: 1, 1: 1})
        self.assertEqual(e.agrupar_por_numero_de_vocales(*(['oyc1dfqib0laro9pq2'],)), {4: 1})
        self.assertEqual(e.agrupar_por_numero_de_vocales(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {3: 1, 5: 1, 0: 2, 2: 1})

    def test_agrupar_por_numero_de_consonantes(self):
        self.assertEqual(e.agrupar_por_numero_de_consonantes(*([''],)), {0: 1})
        self.assertEqual(e.agrupar_por_numero_de_consonantes(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {0: 5, 1: 3, 9: 2, 23: 1, 6: 1, 22: 1, 14: 1, 20: 1})
        self.assertEqual(e.agrupar_por_numero_de_consonantes(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {7: 2, 0: 7, 1: 1, 12: 1, 2: 1, 13: 1, 5: 1, 14: 1, 6: 1, 30: 1})
        self.assertEqual(e.agrupar_por_numero_de_consonantes(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {0: 5, 17: 2, 14: 1, 10: 1, 9: 1, 7: 1})
        self.assertEqual(e.agrupar_por_numero_de_consonantes(*(['oyc1dfqib0laro9pq2'],)), {10: 1})
        self.assertEqual(e.agrupar_por_numero_de_consonantes(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {20: 1, 21: 1, 0: 2, 15: 1})

    def test_agrupar_por_contiene_caracter(self):
        self.assertEqual(e.agrupar_por_contiene_caracter(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), {False: 9, True: 3})
        self.assertEqual(e.agrupar_por_contiene_caracter(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), {False: 9})
        self.assertEqual(e.agrupar_por_contiene_caracter(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), {False: 2})
        self.assertEqual(e.agrupar_por_contiene_caracter(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), {False: 16})
        self.assertEqual(e.agrupar_por_contiene_caracter(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), {False: 7})
        self.assertEqual(e.agrupar_por_contiene_caracter(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), {False: 19})

    def test_agrupar_por_numero_del_caracter(self):
        self.assertEqual(e.agrupar_por_numero_del_caracter(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), {0: 9, 1: 3})
        self.assertEqual(e.agrupar_por_numero_del_caracter(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), {0: 9})
        self.assertEqual(e.agrupar_por_numero_del_caracter(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), {0: 2})
        self.assertEqual(e.agrupar_por_numero_del_caracter(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), {0: 16})
        self.assertEqual(e.agrupar_por_numero_del_caracter(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), {0: 7})
        self.assertEqual(e.agrupar_por_numero_del_caracter(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), {0: 19})

    def test_agrupar_por_prefijo_dado(self):
        self.assertEqual(e.agrupar_por_prefijo_dado(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), {False: 12})
        self.assertEqual(e.agrupar_por_prefijo_dado(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), {False: 9})
        self.assertEqual(e.agrupar_por_prefijo_dado(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), {False: 2})
        self.assertEqual(e.agrupar_por_prefijo_dado(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), {False: 16})
        self.assertEqual(e.agrupar_por_prefijo_dado(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), {False: 7})
        self.assertEqual(e.agrupar_por_prefijo_dado(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), {False: 19})

    def test_agrupar_por_sufijo_dado(self):
        self.assertEqual(e.agrupar_por_sufijo_dado(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), {False: 12})
        self.assertEqual(e.agrupar_por_sufijo_dado(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), {False: 9})
        self.assertEqual(e.agrupar_por_sufijo_dado(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), {False: 2})
        self.assertEqual(e.agrupar_por_sufijo_dado(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), {False: 16})
        self.assertEqual(e.agrupar_por_sufijo_dado(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), {False: 7})
        self.assertEqual(e.agrupar_por_sufijo_dado(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), {False: 19})

    def test_agrupar_por_sufijo_de_longitud(self):
        self.assertEqual(e.agrupar_por_sufijo_de_longitud(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), {'': 3})
        self.assertEqual(e.agrupar_por_sufijo_de_longitud(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), {'xzt6b5xc4bb7r_z7g2gh18rp': 1, '   ': 1, 'gavxld8fmm4_g-nx6': 1, 'aa': 1, '!@#$%^&*()_+{}[]|:;<>?,./~`': 1})
        self.assertEqual(e.agrupar_por_sufijo_de_longitud(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), {'\\': 1, 'wlopc-1yt6m9e4vltlqk': 1, 'xtel2gsau00v89_0': 1, '845vqjivq9w44nk_0y6s0fobd3-72v': 1})
        self.assertEqual(e.agrupar_por_sufijo_de_longitud(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), {'px0kq_zhaud4k8n-zg4y8hqip': 1, 'u2p4gqv_ez4t4d1qld-ujbfbpha0': 1, 'qjfbihpl62tfoxzukelfpvv': 1, 'áéíóúñÁÉÍÓÚÑüÜ': 1})
        self.assertEqual(e.agrupar_por_sufijo_de_longitud(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), {'58p': 1, '你好世界': 1, '!@#$%^&*()_+{}[]|:;<>?,./~`': 1, '-1': 1, 'lm95g8o-j': 1, 'gsuh': 1, ' ': 1, 'azzu': 1})
        self.assertEqual(e.agrupar_por_sufijo_de_longitud(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), {'': 8})

    def test_agrupar_por_caracteres_distintos(self):
        self.assertEqual(e.agrupar_por_caracteres_distintos(*([''],)), {0: 1})
        self.assertEqual(e.agrupar_por_caracteres_distintos(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {1: 4, 2: 4, 19: 1, 24: 1, 12: 1, 26: 1, 17: 1, 15: 1, 21: 1})
        self.assertEqual(e.agrupar_por_caracteres_distintos(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {10: 1, 1: 4, 2: 3, 27: 1, 16: 2, 4: 1, 17: 1, 7: 1, 9: 2, 26: 1})
        self.assertEqual(e.agrupar_por_caracteres_distintos(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {27: 1, 1: 3, 19: 1, 17: 2, 14: 1, 11: 1, 2: 1, 13: 1})
        self.assertEqual(e.agrupar_por_caracteres_distintos(*(['oyc1dfqib0laro9pq2'],)), {16: 1})
        self.assertEqual(e.agrupar_por_caracteres_distintos(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {20: 1, 28: 1, 1: 1, 22: 1, 2: 1})

    def test_agrupar_por_longitud_mas_frecuente(self):
        self.assertEqual(e.agrupar_por_longitud_mas_frecuente(*([''],)), {0: ['']})
        self.assertEqual(e.agrupar_por_longitud_mas_frecuente(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {1: ['\x00', '0', '"']})
        self.assertEqual(e.agrupar_por_longitud_mas_frecuente(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {1: [' ', '\t', '"', '0']})
        self.assertEqual(e.agrupar_por_longitud_mas_frecuente(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {1: ['\t', '\\', '0']})
        self.assertEqual(e.agrupar_por_longitud_mas_frecuente(*(['oyc1dfqib0laro9pq2'],)), {18: ['oyc1dfqib0laro9pq2']})
        self.assertEqual(e.agrupar_por_longitud_mas_frecuente(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {1: [' ']})

    def test_agrupar_por_primera_por_longitud(self):
        self.assertEqual(e.agrupar_por_primera_por_longitud(*([''],)), {0: ''})
        self.assertEqual(e.agrupar_por_primera_por_longitud(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {2: 'aa', 3: 'aba', 1: '\x00', 30: 'zq32h1666v-3-o1o6l056ad_g4hx4_', 35: '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 15: 'e5i06mb6wpy5l6o', 38: '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 26: 'yr6_m7n6zqn6-yzjr_9ziw417v', 17: '9fzuz-bm1js3gim7a', 33: '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1'})
        self.assertEqual(e.agrupar_por_primera_por_longitud(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {15: 'b8e8dgtu94d9ukk', 1: ' ', 2: '\r\n', 3: 'aba', 27: '!@#$%^&*()_+{}[]|:;<>?,./~`', 20: 'fkbnnj169rnowz_7c44n', 4: '0rd8', 26: '5ui9bhy9tm2k4u4ml1pb4_tetb', 8: 'd_8nmy8h', 18: 'cevqxqjhgst6fkwf-5', 10: 'rnc926gynm', 38: 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'})
        self.assertEqual(e.agrupar_por_primera_por_longitud(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {27: '!@#$%^&*()_+{}[]|:;<>?,./~`', 1: '\t', 29: '7wvzp6epjhccwf09azh3v9ak773sp', 25: 'xy5bbrsz01k5p2s-iazrw209s', 15: 'ozqiyecdbno3gft', 12: '5jnczyzht-em', 2: '-1'})
        self.assertEqual(e.agrupar_por_primera_por_longitud(*(['oyc1dfqib0laro9pq2'],)), {18: 'oyc1dfqib0laro9pq2'})
        self.assertEqual(e.agrupar_por_primera_por_longitud(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {32: 'dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 38: 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', 1: ' ', 26: 'k4cm7q26gh0ejs7b-8tf4wdxek', 2: '\r\n'})

    def test_agrupar_por_caracter_en_posicion(self):
        self.assertEqual(e.agrupar_por_caracter_en_posicion(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), {'': ['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-']})
        self.assertEqual(e.agrupar_por_caracter_en_posicion(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), {'': ['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`']})
        self.assertEqual(e.agrupar_por_caracter_en_posicion(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), {'': ['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v']})
        self.assertEqual(e.agrupar_por_caracter_en_posicion(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), {'': ['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ']})
        self.assertEqual(e.agrupar_por_caracter_en_posicion(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), {'': ['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu']})
        self.assertEqual(e.agrupar_por_caracter_en_posicion(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), {'': [' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1']})

    def test_agrupar_por_vocales_distintas(self):
        self.assertEqual(e.agrupar_por_vocales_distintas(*([''],)), {0: ['']})
        self.assertEqual(e.agrupar_por_vocales_distintas(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {1: ['aa', 'aba', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', 'aba', 'id', '3a'], 0: ['\x00', '0', '"'], 2: ['zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1'], 3: ['e5i06mb6wpy5l6o', '9fzuz-bm1js3gim7a']})
        self.assertEqual(e.agrupar_por_vocales_distintas(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {2: ['b8e8dgtu94d9ukk'], 0: [' ', '\r\n', '!@#$%^&*()_+{}[]|:;<>?,./~`', '0rd8', '\t', '"', 'd_8nmy8h', 'rnc926gynm', '-1', '0'], 1: ['aba', 'fkbnnj169rnowz_7c44n', 'cevqxqjhgst6fkwf-5', 'wcet594znw'], 3: ['5ui9bhy9tm2k4u4ml1pb4_tetb', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3']})
        self.assertEqual(e.agrupar_por_vocales_distintas(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {0: ['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', '0', '-1'], 3: ['so5lbu0plpsn7qk0lixnp38m-pt', 'ozqiyecdbno3gft', '3amnkj_en41ojx5'], 2: ['7wvzp6epjhccwf09azh3v9ak773sp', 'xy5bbrsz01k5p2s-iazrw209s'], 1: ['5jnczyzht-em']})
        self.assertEqual(e.agrupar_por_vocales_distintas(*(['oyc1dfqib0laro9pq2'],)), {3: ['oyc1dfqib0laro9pq2']})
        self.assertEqual(e.agrupar_por_vocales_distintas(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {2: ['dukhokyfjj8qfh__hv_2pur3j8kt5-lf'], 3: ['kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i'], 0: [' ', '\r\n'], 1: ['k4cm7q26gh0ejs7b-8tf4wdxek']})

    def test_agrupar_por_suma_de_codigos(self):
        self.assertEqual(e.agrupar_por_suma_de_codigos(*([''],)), {0: ['']})
        self.assertEqual(e.agrupar_por_suma_de_codigos(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {1815: ['!@#$%^&*()_+{}[]|:;<>?,./~`'], 9: ['\t'], 92: ['\\'], 2574: ['so5lbu0plpsn7qk0lixnp38m-pt'], 2668: ['7wvzp6epjhccwf09azh3v9ak773sp'], 48: ['0'], 2247: ['xy5bbrsz01k5p2s-iazrw209s'], 1563: ['ozqiyecdbno3gft'], 1208: ['5jnczyzht-em'], 94: ['-1'], 1377: ['3amnkj_en41ojx5']})
        self.assertEqual(e.agrupar_por_suma_de_codigos(*(['oyc1dfqib0laro9pq2'],)), {1708: ['oyc1dfqib0laro9pq2']})
        self.assertEqual(e.agrupar_por_suma_de_codigos(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {3100: ['dukhokyfjj8qfh__hv_2pur3j8kt5-lf'], 3463: ['kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i'], 32: [' '], 2287: ['k4cm7q26gh0ejs7b-8tf4wdxek'], 23: ['\r\n']})
        self.assertEqual(e.agrupar_por_suma_de_codigos(*(['x15frtuw9zab', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2', 'aba', '你好世界', 'ffocn5sikrwinicmsps_s_4tb_hiu0'],)), {1164: ['x15frtuw9zab'], 3772: ['m1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n'], 3193: ['pw00lif4yzrywqs3a3gb2ifyfser3jfeh'], 50: ['2'], 292: ['aba'], 93247: ['你好世界'], 3047: ['ffocn5sikrwinicmsps_s_4tb_hiu0']})
        self.assertEqual(e.agrupar_por_suma_de_codigos(*(['-1', '\x00', '🚀⚡🧠', '🚀⚡🧠', '0', 'igr9-9s6w0vbraftq3hmg5_q0z1q89e2ovaqjme', '1234567890', 'bvtl9646-zgvoshv6v6x74hfv9_ukpa5j_y9yrm7'],)), {94: ['-1'], 0: ['\x00'], 268033: ['🚀⚡🧠', '🚀⚡🧠'], 48: ['0'], 3554: ['igr9-9s6w0vbraftq3hmg5_q0z1q89e2ovaqjme'], 525: ['1234567890'], 3686: ['bvtl9646-zgvoshv6v6x74hfv9_ukpa5j_y9yrm7']})

    def test_agrupar_por_espacios(self):
        self.assertEqual(e.agrupar_por_espacios(*([''],)), {0: 1})
        self.assertEqual(e.agrupar_por_espacios(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {0: 15})
        self.assertEqual(e.agrupar_por_espacios(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {0: 16, 1: 1})
        self.assertEqual(e.agrupar_por_espacios(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {0: 11})
        self.assertEqual(e.agrupar_por_espacios(*(['oyc1dfqib0laro9pq2'],)), {0: 1})
        self.assertEqual(e.agrupar_por_espacios(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {0: 4, 1: 1})

    def test_agrupar_por_longitud_par(self):
        self.assertEqual(e.agrupar_por_longitud_par(*([''],)), {True: 1})
        self.assertEqual(e.agrupar_por_longitud_par(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {True: 6, False: 9})
        self.assertEqual(e.agrupar_por_longitud_par(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {False: 7, True: 10})
        self.assertEqual(e.agrupar_por_longitud_par(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {False: 9, True: 2})
        self.assertEqual(e.agrupar_por_longitud_par(*(['oyc1dfqib0laro9pq2'],)), {True: 1})
        self.assertEqual(e.agrupar_por_longitud_par(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {True: 4, False: 1})

    def test_agrupar_por_longitud_sobre_umbral(self):
        self.assertEqual(e.agrupar_por_longitud_sobre_umbral(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), {True: 3})
        self.assertEqual(e.agrupar_por_longitud_sobre_umbral(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), {False: 5})
        self.assertEqual(e.agrupar_por_longitud_sobre_umbral(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), {False: 4})
        self.assertEqual(e.agrupar_por_longitud_sobre_umbral(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), {False: 4})
        self.assertEqual(e.agrupar_por_longitud_sobre_umbral(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), {False: 8})
        self.assertEqual(e.agrupar_por_longitud_sobre_umbral(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), {True: 8})

    def test_agrupar_por_longitud_hasta_umbral(self):
        self.assertEqual(e.agrupar_por_longitud_hasta_umbral(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), {False: 3})
        self.assertEqual(e.agrupar_por_longitud_hasta_umbral(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), {True: 5})
        self.assertEqual(e.agrupar_por_longitud_hasta_umbral(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), {True: 4})
        self.assertEqual(e.agrupar_por_longitud_hasta_umbral(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), {True: 4})
        self.assertEqual(e.agrupar_por_longitud_hasta_umbral(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), {True: 8})
        self.assertEqual(e.agrupar_por_longitud_hasta_umbral(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), {False: 8})

    def test_agrupar_por_solo_vocales(self):
        self.assertEqual(e.agrupar_por_solo_vocales(*([''],)), {False: 1})
        self.assertEqual(e.agrupar_por_solo_vocales(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {True: 1, False: 14})
        self.assertEqual(e.agrupar_por_solo_vocales(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {False: 17})
        self.assertEqual(e.agrupar_por_solo_vocales(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {False: 11})
        self.assertEqual(e.agrupar_por_solo_vocales(*(['oyc1dfqib0laro9pq2'],)), {False: 1})
        self.assertEqual(e.agrupar_por_solo_vocales(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {False: 5})

    def test_agrupar_por_inicial_mas_frecuente(self):
        self.assertEqual(e.agrupar_por_inicial_mas_frecuente(*([''],)), {'': ['']})
        self.assertEqual(e.agrupar_por_inicial_mas_frecuente(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {'a': ['aa', 'aba', 'aba']})
        self.assertEqual(e.agrupar_por_inicial_mas_frecuente(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {'0': ['0rd8', '0']})
        self.assertEqual(e.agrupar_por_inicial_mas_frecuente(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {'\t': ['\t']})
        self.assertEqual(e.agrupar_por_inicial_mas_frecuente(*(['oyc1dfqib0laro9pq2'],)), {'o': ['oyc1dfqib0laro9pq2']})
        self.assertEqual(e.agrupar_por_inicial_mas_frecuente(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'k': ['kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', 'k4cm7q26gh0ejs7b-8tf4wdxek']})

    def test_interseccion_sin_comunes_ordenada(self):
        self.assertEqual(e.interseccion_sin_comunes_ordenada(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2147483648, -1000000, -34976, -32768, -104, -98, 2, 16, 67, 14666, 21844, 38386, 68296, 1000000, 2147483647])
        self.assertEqual(e.interseccion_sin_comunes_ordenada(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-2147483648, -73828, -71773, -45503, -32768, -150, -128, -126, -82, -10, 79, 85, 110, 127, 149, 20692, 59794, 67297, 1000000, 9223372036854775807])
        self.assertEqual(e.interseccion_sin_comunes_ordenada(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-9223372036854775808, -80849, -78029, -72940, -49712, -21466, -2071, -110, -1, 0, 1, 11, 38, 64, 107, 5963, 32767, 94366, 9223372036854775807])
        self.assertEqual(e.interseccion_sin_comunes_ordenada(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840])
        self.assertEqual(e.interseccion_sin_comunes_ordenada(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [-2147483648, -1000000, -32768, -136, -128, -119, -73, -46, -45, 0, 1, 10, 13, 31, 43, 57, 59, 63, 64, 102, 112, 144, 150, 6917, 11697, 74793, 2147483647])
        self.assertEqual(e.interseccion_sin_comunes_ordenada(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-24834, -11386, -131, -114, -93, 0, 13, 34, 40, 73, 128, 147, 17638, 23934, 1000000])

    def test_union_de_conjuntos_tamano(self):
        self.assertEqual(e.union_de_conjuntos_tamano(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), 15)
        self.assertEqual(e.union_de_conjuntos_tamano(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), 12)
        self.assertEqual(e.union_de_conjuntos_tamano(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), 10)
        self.assertEqual(e.union_de_conjuntos_tamano(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), 12)
        self.assertEqual(e.union_de_conjuntos_tamano(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), 11)
        self.assertEqual(e.union_de_conjuntos_tamano(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), 8)

    def test_diferencia_de_multisets(self):
        self.assertEqual(e.diferencia_de_multisets(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), ['\n', '   ', '"', '1234567890', '2wc-s0gue44lm0mhlquasznpy66s', 'dyr3vrl34w_5m3dy', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3', '🚀⚡🧠'])
        self.assertEqual(e.diferencia_de_multisets(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), ['\t', '\n', ' ', '-5htk0ylf7dxiyrpfvpr', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', 'áéíóúñÁÉÍÓÚÑüÜ', '🚀⚡🧠'])
        self.assertEqual(e.diferencia_de_multisets(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), ['0', 'bc24wfvi-7-6i1l0f', 'c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'vz2qqz_p5go1u79'])
        self.assertEqual(e.diferencia_de_multisets(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), ['\t', "'", '0', '2v7vq84agaw', '_12j8_8iga', 'aa', 'aba', 'l3t2f_g-8pnmfjf9mcles', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', '🚀⚡🧠'])
        self.assertEqual(e.diferencia_de_multisets(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), ['', '\r\n', ' ', '5i_n560wnvf0w5g2crghbz', 'fnwkkur8-xx_u0ne1ir4', 'rlhccrg7zlo-txsidkx2p6z', 'v-', 'w32lbh7j4va55m210t', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918'])
        self.assertEqual(e.diferencia_de_multisets(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), [])

    def test_indices_de_valores_presentes_en_ambas(self):
        self.assertEqual(e.indices_de_valores_presentes_en_ambas(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [9, 14])
        self.assertEqual(e.indices_de_valores_presentes_en_ambas(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [2, 12])
        self.assertEqual(e.indices_de_valores_presentes_en_ambas(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [8, 16, 22])
        self.assertEqual(e.indices_de_valores_presentes_en_ambas(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.indices_de_valores_presentes_en_ambas(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [26])
        self.assertEqual(e.indices_de_valores_presentes_en_ambas(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_valor_comun_mas_frecuente(self):
        self.assertEqual(e.valor_comun_mas_frecuente(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), -2)
        self.assertEqual(e.valor_comun_mas_frecuente(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), -9223372036854775808)
        self.assertEqual(e.valor_comun_mas_frecuente(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), -32768)
        self.assertEqual(e.valor_comun_mas_frecuente(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 0)
        self.assertEqual(e.valor_comun_mas_frecuente(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 9223372036854775807)
        self.assertEqual(e.valor_comun_mas_frecuente(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 0)

    def test_valor_comun_mas_pequeno(self):
        self.assertEqual(e.valor_comun_mas_pequeno(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), -2)
        self.assertEqual(e.valor_comun_mas_pequeno(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), -9223372036854775808)
        self.assertEqual(e.valor_comun_mas_pequeno(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), -32768)
        self.assertEqual(e.valor_comun_mas_pequeno(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), -1)
        self.assertEqual(e.valor_comun_mas_pequeno(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 9223372036854775807)
        self.assertEqual(e.valor_comun_mas_pequeno(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), -1)

    def test_valor_comun_mas_grande(self):
        self.assertEqual(e.valor_comun_mas_grande(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), -1)
        self.assertEqual(e.valor_comun_mas_grande(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), 0)
        self.assertEqual(e.valor_comun_mas_grande(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), 127)
        self.assertEqual(e.valor_comun_mas_grande(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), -1)
        self.assertEqual(e.valor_comun_mas_grande(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 9223372036854775807)
        self.assertEqual(e.valor_comun_mas_grande(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), -1)

    def test_media_de_valores_comunes(self):
        self.assertEqual(e.media_de_valores_comunes(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), -1.5)
        self.assertEqual(e.media_de_valores_comunes(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), -4.611686018427388e+18)
        self.assertEqual(e.media_de_valores_comunes(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), -10881.0)
        self.assertEqual(e.media_de_valores_comunes(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 0.0)
        self.assertEqual(e.media_de_valores_comunes(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 9.223372036854776e+18)
        self.assertEqual(e.media_de_valores_comunes(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 0.0)

    def test_algun_comun_mayor_que(self):
        self.assertEqual(e.algun_comun_mayor_que(*([-82883, 32767, 4], [-67275], -43)), False)
        self.assertEqual(e.algun_comun_mayor_que(*([32767, -70, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870], [8, 24204, 71855, -32768, 141, -1000000, -128, 38, 24, 2, 1000000], 37280)), False)
        self.assertEqual(e.algun_comun_mayor_que(*([127, 1, 2154, -9406, -128, 2, 83, 76, 142, -48524, -32768, 45001, -106, -2213, 2248, 74210, -2147483648, 103, -94620, -129], [2, 2147483647, 146, 71046, 88713, -32768, 64679, 76, -1, 25935, -2147483648, 56, -65149, -32768, 114, 81204, 1000000, 74, 127, 36509, -52, -16206, -32768], 16722)), False)
        self.assertEqual(e.algun_comun_mayor_que(*([65629, -42856, -118, 2, 0, 62, 66, 91], [62476, 1, -130, -59, -96], True)), False)
        self.assertEqual(e.algun_comun_mayor_que(*([116, -128, 101], [2, -2147483648, -18031, -68355, -74, -150, 22, 127, 110, -130, 1000000, 0, 22, 61957, -128, -7989, -32768, 59552, -48, 24, 2147483647, 1000000, 54, 2147483647, 131, 1000000, 2147483647, 98463, 9223372036854775807, 37510, 71468, -6, 74, 137, -2], 39328)), False)
        self.assertEqual(e.algun_comun_mayor_que(*([27626, -32768, -44, -47535, -2147483648, 41, -2, -30231, -81, -78418, 36611], [78, 98838, 127, 89, -17, -32768, -32768, 137, -18404, 119, -6, -1, -98066, -2, -58, -73, -70153, 127, 6, 99887, -97, 85489, -9223372036854775808, 2, 32767], 16353)), False)

    def test_tamano_de_interseccion_unica(self):
        self.assertEqual(e.tamano_de_interseccion_unica(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), 1)
        self.assertEqual(e.tamano_de_interseccion_unica(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), 0)
        self.assertEqual(e.tamano_de_interseccion_unica(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), 0)
        self.assertEqual(e.tamano_de_interseccion_unica(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), 0)
        self.assertEqual(e.tamano_de_interseccion_unica(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), 0)
        self.assertEqual(e.tamano_de_interseccion_unica(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), 0)

    def test_longitud_de_union_sin_repetir(self):
        self.assertEqual(e.longitud_de_union_sin_repetir(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), 21)
        self.assertEqual(e.longitud_de_union_sin_repetir(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), 28)
        self.assertEqual(e.longitud_de_union_sin_repetir(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), 36)
        self.assertEqual(e.longitud_de_union_sin_repetir(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 29)
        self.assertEqual(e.longitud_de_union_sin_repetir(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 33)
        self.assertEqual(e.longitud_de_union_sin_repetir(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 18)

    def test_hay_mas_comunes_que_solo_en_primera(self):
        self.assertEqual(e.hay_mas_comunes_que_solo_en_primera(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), False)
        self.assertEqual(e.hay_mas_comunes_que_solo_en_primera(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), False)
        self.assertEqual(e.hay_mas_comunes_que_solo_en_primera(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), False)
        self.assertEqual(e.hay_mas_comunes_que_solo_en_primera(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), False)
        self.assertEqual(e.hay_mas_comunes_que_solo_en_primera(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), False)
        self.assertEqual(e.hay_mas_comunes_que_solo_en_primera(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), False)

    def test_proporcion_comunes_sobre_primera(self):
        self.assertEqual(e.proporcion_comunes_sobre_primera(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), 0.1111111111111111)
        self.assertEqual(e.proporcion_comunes_sobre_primera(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), 0.0)
        self.assertEqual(e.proporcion_comunes_sobre_primera(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), 0.0)
        self.assertEqual(e.proporcion_comunes_sobre_primera(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), 0.0)
        self.assertEqual(e.proporcion_comunes_sobre_primera(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), 0.0)
        self.assertEqual(e.proporcion_comunes_sobre_primera(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), 0.0)

    def test_interseccion_conservando_repetidos_de_primera(self):
        self.assertEqual(e.interseccion_conservando_repetidos_de_primera(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-1, -2])
        self.assertEqual(e.interseccion_conservando_repetidos_de_primera(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [0, -9223372036854775808])
        self.assertEqual(e.interseccion_conservando_repetidos_de_primera(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768, 127, -2])
        self.assertEqual(e.interseccion_conservando_repetidos_de_primera(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.interseccion_conservando_repetidos_de_primera(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [9223372036854775807])
        self.assertEqual(e.interseccion_conservando_repetidos_de_primera(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_fusionar_sin_repetir_dentro_de_cada_una(self):
        self.assertEqual(e.fusionar_sin_repetir_dentro_de_cada_una(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), ['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3', '\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])
        self.assertEqual(e.fusionar_sin_repetir_dentro_de_cada_una(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), ['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ', '66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])
        self.assertEqual(e.fusionar_sin_repetir_dentro_de_cada_una(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), ['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79', '   ', '7sklcp1n1f51ge9fyz6u', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])
        self.assertEqual(e.fusionar_sin_repetir_dentro_de_cada_una(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), ['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"])
        self.assertEqual(e.fusionar_sin_repetir_dentro_de_cada_una(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), ['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t', 'kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])
        self.assertEqual(e.fusionar_sin_repetir_dentro_de_cada_una(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])

    def test_reparto_de_comunes_por_valor(self):
        self.assertEqual(e.reparto_de_comunes_por_valor(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), {'comunes': 2, 'solo_a': 15, 'solo_b': 4})
        self.assertEqual(e.reparto_de_comunes_por_valor(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), {'comunes': 2, 'solo_a': 20, 'solo_b': 6})
        self.assertEqual(e.reparto_de_comunes_por_valor(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), {'comunes': 3, 'solo_a': 19, 'solo_b': 14})
        self.assertEqual(e.reparto_de_comunes_por_valor(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), {'comunes': 0, 'solo_a': 1, 'solo_b': 28})
        self.assertEqual(e.reparto_de_comunes_por_valor(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), {'comunes': 1, 'solo_a': 27, 'solo_b': 5})
        self.assertEqual(e.reparto_de_comunes_por_valor(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), {'comunes': 0, 'solo_a': 15, 'solo_b': 3})

    def test_repeticiones_minimas_en_comunes(self):
        self.assertEqual(e.repeticiones_minimas_en_comunes(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), {-1: 1, -2: 1})
        self.assertEqual(e.repeticiones_minimas_en_comunes(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), {0: 1, -9223372036854775808: 1})
        self.assertEqual(e.repeticiones_minimas_en_comunes(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), {-32768: 1, -2: 1, 127: 1})
        self.assertEqual(e.repeticiones_minimas_en_comunes(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), {})
        self.assertEqual(e.repeticiones_minimas_en_comunes(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), {9223372036854775807: 1})
        self.assertEqual(e.repeticiones_minimas_en_comunes(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), {})

    def test_exceso_de_repeticiones_en_primera(self):
        self.assertEqual(e.exceso_de_repeticiones_en_primera(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), {})
        self.assertEqual(e.exceso_de_repeticiones_en_primera(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), {})
        self.assertEqual(e.exceso_de_repeticiones_en_primera(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), {})
        self.assertEqual(e.exceso_de_repeticiones_en_primera(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), {})
        self.assertEqual(e.exceso_de_repeticiones_en_primera(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), {})
        self.assertEqual(e.exceso_de_repeticiones_en_primera(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), {})

    def test_comunes_ordenados_por_frecuencia(self):
        self.assertEqual(e.comunes_ordenados_por_frecuencia(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2, -1])
        self.assertEqual(e.comunes_ordenados_por_frecuencia(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-9223372036854775808, 0])
        self.assertEqual(e.comunes_ordenados_por_frecuencia(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768, -2, 127])
        self.assertEqual(e.comunes_ordenados_por_frecuencia(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.comunes_ordenados_por_frecuencia(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [9223372036854775807])
        self.assertEqual(e.comunes_ordenados_por_frecuencia(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_comunes_que_aparecen_igual_veces(self):
        self.assertEqual(e.comunes_que_aparecen_igual_veces(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2, -1])
        self.assertEqual(e.comunes_que_aparecen_igual_veces(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [0])
        self.assertEqual(e.comunes_que_aparecen_igual_veces(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768, -2, 127])
        self.assertEqual(e.comunes_que_aparecen_igual_veces(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.comunes_que_aparecen_igual_veces(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [9223372036854775807])
        self.assertEqual(e.comunes_que_aparecen_igual_veces(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_valor_comun_mas_repetido_en_alguna(self):
        self.assertEqual(e.valor_comun_mas_repetido_en_alguna(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), 'aba')
        self.assertEqual(e.valor_comun_mas_repetido_en_alguna(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), '')
        self.assertEqual(e.valor_comun_mas_repetido_en_alguna(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), '')
        self.assertEqual(e.valor_comun_mas_repetido_en_alguna(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), '')
        self.assertEqual(e.valor_comun_mas_repetido_en_alguna(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), '')
        self.assertEqual(e.valor_comun_mas_repetido_en_alguna(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), '')

    def test_posiciones_de_comunes_en_segunda(self):
        self.assertEqual(e.posiciones_de_comunes_en_segunda(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), [4])
        self.assertEqual(e.posiciones_de_comunes_en_segunda(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), [])
        self.assertEqual(e.posiciones_de_comunes_en_segunda(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), [])
        self.assertEqual(e.posiciones_de_comunes_en_segunda(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), [])
        self.assertEqual(e.posiciones_de_comunes_en_segunda(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), [])
        self.assertEqual(e.posiciones_de_comunes_en_segunda(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), [])

    def test_comunes_entre_minimo_y_maximo(self):
        self.assertEqual(e.comunes_entre_minimo_y_maximo(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), 2)
        self.assertEqual(e.comunes_entre_minimo_y_maximo(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), 2)
        self.assertEqual(e.comunes_entre_minimo_y_maximo(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), 3)
        self.assertEqual(e.comunes_entre_minimo_y_maximo(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 0)
        self.assertEqual(e.comunes_entre_minimo_y_maximo(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 1)
        self.assertEqual(e.comunes_entre_minimo_y_maximo(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 0)

    def test_primera_mitad_de_la_interseccion(self):
        self.assertEqual(e.primera_mitad_de_la_interseccion(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2])
        self.assertEqual(e.primera_mitad_de_la_interseccion(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-9223372036854775808])
        self.assertEqual(e.primera_mitad_de_la_interseccion(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768])
        self.assertEqual(e.primera_mitad_de_la_interseccion(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.primera_mitad_de_la_interseccion(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [])
        self.assertEqual(e.primera_mitad_de_la_interseccion(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_union_ordenada_por_primera_aparicion(self):
        self.assertEqual(e.union_ordenada_por_primera_aparicion(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67, -23208, -30910, 85157, -132])
        self.assertEqual(e.union_ordenada_por_primera_aparicion(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -71773, 9223372036854775807, -10, 20692, -116, -60989, 31696, -2596, 109, -43])
        self.assertEqual(e.union_ordenada_por_primera_aparicion(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, -110, 32767, -78029, 127, -2071, 64, -80849, 9223372036854775807, -2, -1, 121, 149, 511, -50, 43404, -58573, -95, 1000000, -134, -27, -65, -1000000, 47, -14547])
        self.assertEqual(e.union_ordenada_por_primera_aparicion(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840, 85669, 9223372036854775807, -128, 47, 59, -4, -2147483648, 49870, 50173, 67698, -90, -101, 13, 41865, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])
        self.assertEqual(e.union_ordenada_por_primera_aparicion(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144, -2, 100, 25567, -91277, 46])
        self.assertEqual(e.union_ordenada_por_primera_aparicion(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834, -2147483648, -127, 91159])

    def test_comunes_estables_tras_ordenar_ambas(self):
        self.assertEqual(e.comunes_estables_tras_ordenar_ambas(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), ['aba'])
        self.assertEqual(e.comunes_estables_tras_ordenar_ambas(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), [])
        self.assertEqual(e.comunes_estables_tras_ordenar_ambas(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), [])
        self.assertEqual(e.comunes_estables_tras_ordenar_ambas(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), [])
        self.assertEqual(e.comunes_estables_tras_ordenar_ambas(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), [])
        self.assertEqual(e.comunes_estables_tras_ordenar_ambas(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), [])

    def test_contar_comunes_hasta_limite(self):
        self.assertEqual(e.contar_comunes_hasta_limite(*([-82883, 32767, 4], [-67275], -43)), 0)
        self.assertEqual(e.contar_comunes_hasta_limite(*([32767, -70, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870], [8, 24204, 71855, -32768, 141, -1000000, -128, 38, 24, 2, 1000000], 37280)), 1)
        self.assertEqual(e.contar_comunes_hasta_limite(*([127, 1, 2154, -9406, -128, 2, 83, 76, 142, -48524, -32768, 45001, -106, -2213, 2248, 74210, -2147483648, 103, -94620, -129], [2, 2147483647, 146, 71046, 88713, -32768, 64679, 76, -1, 25935, -2147483648, 56, -65149, -32768, 114, 81204, 1000000, 74, 127, 36509, -52, -16206, -32768], 16722)), 5)
        self.assertEqual(e.contar_comunes_hasta_limite(*([65629, -42856, -118, 2, 0, 62, 66, 91], [62476, 1, -130, -59, -96], True)), 0)
        self.assertEqual(e.contar_comunes_hasta_limite(*([116, -128, 101], [2, -2147483648, -18031, -68355, -74, -150, 22, 127, 110, -130, 1000000, 0, 22, 61957, -128, -7989, -32768, 59552, -48, 24, 2147483647, 1000000, 54, 2147483647, 131, 1000000, 2147483647, 98463, 9223372036854775807, 37510, 71468, -6, 74, 137, -2], 39328)), 1)
        self.assertEqual(e.contar_comunes_hasta_limite(*([27626, -32768, -44, -47535, -2147483648, 41, -2, -30231, -81, -78418, 36611], [78, 98838, 127, 89, -17, -32768, -32768, 137, -18404, 119, -6, -1, -98066, -2, -58, -73, -70153, 127, 6, 99887, -97, 85489, -9223372036854775808, 2, 32767], 16353)), 2)

    def test_suma_de_comunes_unicos(self):
        self.assertEqual(e.suma_de_comunes_unicos(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), -3)
        self.assertEqual(e.suma_de_comunes_unicos(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), -9223372036854775808)
        self.assertEqual(e.suma_de_comunes_unicos(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), -32643)
        self.assertEqual(e.suma_de_comunes_unicos(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 0)
        self.assertEqual(e.suma_de_comunes_unicos(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 9223372036854775807)
        self.assertEqual(e.suma_de_comunes_unicos(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 0)

    def test_contar_elementos_compartidos_con_repeticion(self):
        self.assertEqual(e.contar_elementos_compartidos_con_repeticion(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), 2)
        self.assertEqual(e.contar_elementos_compartidos_con_repeticion(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), 2)
        self.assertEqual(e.contar_elementos_compartidos_con_repeticion(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), 3)
        self.assertEqual(e.contar_elementos_compartidos_con_repeticion(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 0)
        self.assertEqual(e.contar_elementos_compartidos_con_repeticion(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 1)
        self.assertEqual(e.contar_elementos_compartidos_con_repeticion(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 0)

    def test_prefijos_acumulados_enteros(self):
        self.assertEqual(e.prefijos_acumulados_enteros(*([-147],)), [-147])
        self.assertEqual(e.prefijos_acumulados_enteros(*([-79037],)), [-79037])
        self.assertEqual(e.prefijos_acumulados_enteros(*([49383],)), [49383])
        self.assertEqual(e.prefijos_acumulados_enteros(*([85629],)), [85629])
        self.assertEqual(e.prefijos_acumulados_enteros(*([59],)), [59])
        self.assertEqual(e.prefijos_acumulados_enteros(*([57],)), [57])

    def test_prefijos_con_cero_inicial(self):
        self.assertEqual(e.prefijos_con_cero_inicial(*([-147],)), [0, -147])
        self.assertEqual(e.prefijos_con_cero_inicial(*([-79037],)), [0, -79037])
        self.assertEqual(e.prefijos_con_cero_inicial(*([49383],)), [0, 49383])
        self.assertEqual(e.prefijos_con_cero_inicial(*([85629],)), [0, 85629])
        self.assertEqual(e.prefijos_con_cero_inicial(*([59],)), [0, 59])
        self.assertEqual(e.prefijos_con_cero_inicial(*([57],)), [0, 57])

    def test_prefijos_de_palabras_por_longitud(self):
        self.assertEqual(e.prefijos_de_palabras_por_longitud(*([''],)), [0])
        self.assertEqual(e.prefijos_de_palabras_por_longitud(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), [2, 5, 6, 36, 71, 86, 124, 150, 151, 154, 171, 172, 174, 207, 209])
        self.assertEqual(e.prefijos_de_palabras_por_longitud(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), [15, 16, 18, 21, 48, 68, 72, 73, 74, 100, 108, 126, 136, 138, 148, 149, 187])
        self.assertEqual(e.prefijos_de_palabras_por_longitud(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), [27, 28, 29, 56, 85, 86, 111, 126, 138, 140, 155])
        self.assertEqual(e.prefijos_de_palabras_por_longitud(*(['oyc1dfqib0laro9pq2'],)), [18])
        self.assertEqual(e.prefijos_de_palabras_por_longitud(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), [32, 70, 71, 97, 99])

    def test_prefijo_mas_largo_que_no_supera(self):
        self.assertEqual(e.prefijo_mas_largo_que_no_supera(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.prefijo_mas_largo_que_no_supera(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.prefijo_mas_largo_que_no_supera(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 12)
        self.assertEqual(e.prefijo_mas_largo_que_no_supera(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.prefijo_mas_largo_que_no_supera(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 12)
        self.assertEqual(e.prefijo_mas_largo_que_no_supera(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_indice_donde_la_suma_izquierda_iguala_la_derecha(self):
        self.assertEqual(e.indice_donde_la_suma_izquierda_iguala_la_derecha(*([-147],)), 0)
        self.assertEqual(e.indice_donde_la_suma_izquierda_iguala_la_derecha(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1)
        self.assertEqual(e.indice_donde_la_suma_izquierda_iguala_la_derecha(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -1)
        self.assertEqual(e.indice_donde_la_suma_izquierda_iguala_la_derecha(*([-79037],)), 0)
        self.assertEqual(e.indice_donde_la_suma_izquierda_iguala_la_derecha(*([49383],)), 0)
        self.assertEqual(e.indice_donde_la_suma_izquierda_iguala_la_derecha(*([85629],)), 0)

    def test_contar_rangos_con_suma_objetivo(self):
        self.assertEqual(e.contar_rangos_con_suma_objetivo(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.contar_rangos_con_suma_objetivo(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.contar_rangos_con_suma_objetivo(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 1)
        self.assertEqual(e.contar_rangos_con_suma_objetivo(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.contar_rangos_con_suma_objetivo(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 0)
        self.assertEqual(e.contar_rangos_con_suma_objetivo(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_prefijos_modulo_repetido_mas_largo(self):
        self.assertEqual(e.prefijos_modulo_repetido_mas_largo(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.prefijos_modulo_repetido_mas_largo(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.prefijos_modulo_repetido_mas_largo(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 1)
        self.assertEqual(e.prefijos_modulo_repetido_mas_largo(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.prefijos_modulo_repetido_mas_largo(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 12)
        self.assertEqual(e.prefijos_modulo_repetido_mas_largo(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_prefijos_de_suma_de_vocales(self):
        self.assertEqual(e.prefijos_de_suma_de_vocales(*([-147],)), [0])
        self.assertEqual(e.prefijos_de_suma_de_vocales(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), [0, 0, 0, 0, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2])
        self.assertEqual(e.prefijos_de_suma_de_vocales(*('\x00',)), [0])
        self.assertEqual(e.prefijos_de_suma_de_vocales(*('_flbk4gf',)), [0, 0, 0, 0, 0, 0, 0, 0])
        self.assertEqual(e.prefijos_de_suma_de_vocales(*([1000000],)), [0])
        self.assertEqual(e.prefijos_de_suma_de_vocales(*('swrb97wg1tqk3p39d5o5jhe',)), [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2])

    def test_rango_mas_largo_con_suma_cero(self):
        self.assertEqual(e.rango_mas_largo_con_suma_cero(*([-147],)), 0)
        self.assertEqual(e.rango_mas_largo_con_suma_cero(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.rango_mas_largo_con_suma_cero(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.rango_mas_largo_con_suma_cero(*([-79037],)), 0)
        self.assertEqual(e.rango_mas_largo_con_suma_cero(*([49383],)), 0)
        self.assertEqual(e.rango_mas_largo_con_suma_cero(*([85629],)), 0)

    def test_prefijos_ordenados_y_suma_de_rango(self):
        self.assertEqual(e.prefijos_ordenados_y_suma_de_rango(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.prefijos_ordenados_y_suma_de_rango(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.prefijos_ordenados_y_suma_de_rango(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.prefijos_ordenados_y_suma_de_rango(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 4294709340)
        self.assertEqual(e.prefijos_ordenados_y_suma_de_rango(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.prefijos_ordenados_y_suma_de_rango(*([-82883, 32767, 4], True, -43)), 0)

    def test_prefijos_de_productos_acumulados(self):
        self.assertEqual(e.prefijos_de_productos_acumulados(*([-147],)), [-147])
        self.assertEqual(e.prefijos_de_productos_acumulados(*([-79037],)), [-79037])
        self.assertEqual(e.prefijos_de_productos_acumulados(*([49383],)), [49383])
        self.assertEqual(e.prefijos_de_productos_acumulados(*([85629],)), [85629])
        self.assertEqual(e.prefijos_de_productos_acumulados(*([59],)), [59])
        self.assertEqual(e.prefijos_de_productos_acumulados(*([57],)), [57])

    def test_prefijos_de_caracteres_distintos(self):
        self.assertEqual(e.prefijos_de_caracteres_distintos(*([-147],)), [1])
        self.assertEqual(e.prefijos_de_caracteres_distintos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), [1, 2, 3, 4, 5, 6, 6, 7, 8, 9, 9, 10, 11, 12, 13, 14, 15, 16, 17, 17, 17, 17, 18, 18, 19, 19, 20, 20, 21, 21, 21, 22, 22, 23, 23, 23, 24, 24])
        self.assertEqual(e.prefijos_de_caracteres_distintos(*('\x00',)), [1])
        self.assertEqual(e.prefijos_de_caracteres_distintos(*('_flbk4gf',)), [1, 2, 3, 4, 5, 6, 7, 7])
        self.assertEqual(e.prefijos_de_caracteres_distintos(*([1000000],)), [1])
        self.assertEqual(e.prefijos_de_caracteres_distintos(*('swrb97wg1tqk3p39d5o5jhe',)), [1, 2, 3, 4, 5, 6, 6, 7, 8, 9, 10, 11, 12, 13, 13, 13, 14, 15, 16, 16, 17, 18, 19])

    def test_primer_indice_con_suma_de_prefijo_mayor(self):
        self.assertEqual(e.primer_indice_con_suma_de_prefijo_mayor(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.primer_indice_con_suma_de_prefijo_mayor(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.primer_indice_con_suma_de_prefijo_mayor(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.primer_indice_con_suma_de_prefijo_mayor(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.primer_indice_con_suma_de_prefijo_mayor(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.primer_indice_con_suma_de_prefijo_mayor(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_suma_de_rango_con_negativos_y_positivos(self):
        self.assertEqual(e.suma_de_rango_con_negativos_y_positivos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.suma_de_rango_con_negativos_y_positivos(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.suma_de_rango_con_negativos_y_positivos(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.suma_de_rango_con_negativos_y_positivos(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 4293614791)
        self.assertEqual(e.suma_de_rango_con_negativos_y_positivos(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.suma_de_rango_con_negativos_y_positivos(*([-82883, 32767, 4], True, -43)), 0)

    def test_prefijos_de_pares_e_impares(self):
        self.assertEqual(e.prefijos_de_pares_e_impares(*([-147],)), ([0], [1]))
        self.assertEqual(e.prefijos_de_pares_e_impares(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), ([1, 2, 3, 4, 5, 6, 7, 8, 8, 9, 10, 11, 12, 12, 13, 13, 14, 14, 14, 15, 16, 17, 18, 19, 19], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 3, 3, 4, 5, 5, 5, 5, 5, 5, 6]))
        self.assertEqual(e.prefijos_de_pares_e_impares(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), ([0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 8, 8, 9, 9, 10, 11, 12, 13, 13, 13, 14, 14, 15, 16, 16, 17, 18], [1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 3, 4, 4, 5, 5, 5, 5, 5, 6, 7, 7, 8, 8, 8, 9, 9, 9]))
        self.assertEqual(e.prefijos_de_pares_e_impares(*([-79037],)), ([0], [1]))
        self.assertEqual(e.prefijos_de_pares_e_impares(*([49383],)), ([0], [1]))
        self.assertEqual(e.prefijos_de_pares_e_impares(*([85629],)), ([0], [1]))

    def test_prefijos_de_suma_hasta_el_mismo_valor(self):
        self.assertEqual(e.prefijos_de_suma_hasta_el_mismo_valor(*([-147],)), [-147])
        self.assertEqual(e.prefijos_de_suma_hasta_el_mismo_valor(*([-79037],)), [-79037])
        self.assertEqual(e.prefijos_de_suma_hasta_el_mismo_valor(*([49383],)), [49383])
        self.assertEqual(e.prefijos_de_suma_hasta_el_mismo_valor(*([85629],)), [85629])
        self.assertEqual(e.prefijos_de_suma_hasta_el_mismo_valor(*([59],)), [59])
        self.assertEqual(e.prefijos_de_suma_hasta_el_mismo_valor(*([57],)), [57])

    def test_suma_de_prefijos_menores_que_el_maximo(self):
        self.assertEqual(e.suma_de_prefijos_menores_que_el_maximo(*([-147],)), 0)
        self.assertEqual(e.suma_de_prefijos_menores_que_el_maximo(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -322818021332871167393)
        self.assertEqual(e.suma_de_prefijos_menores_que_el_maximo(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 13922298)
        self.assertEqual(e.suma_de_prefijos_menores_que_el_maximo(*([-79037],)), 0)
        self.assertEqual(e.suma_de_prefijos_menores_que_el_maximo(*([49383],)), 0)
        self.assertEqual(e.suma_de_prefijos_menores_que_el_maximo(*([85629],)), 0)

    def test_rango_mas_largo_con_suma_multiplo_de_dos(self):
        self.assertEqual(e.rango_mas_largo_con_suma_multiplo_de_dos(*([-147],)), 0)
        self.assertEqual(e.rango_mas_largo_con_suma_multiplo_de_dos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 25)
        self.assertEqual(e.rango_mas_largo_con_suma_multiplo_de_dos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 26)
        self.assertEqual(e.rango_mas_largo_con_suma_multiplo_de_dos(*([-79037],)), 0)
        self.assertEqual(e.rango_mas_largo_con_suma_multiplo_de_dos(*([49383],)), 0)
        self.assertEqual(e.rango_mas_largo_con_suma_multiplo_de_dos(*([85629],)), 0)

    def test_prefijos_de_suma_de_codigos_hasta_corte(self):
        self.assertEqual(e.prefijos_de_suma_de_codigos_hasta_corte(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), [98, 146, 246, 356, 453, 498, 595, 716, 831, 945, 1045, 1094, 1148, 1264, 1319, 1425, 1547, 1603, 1702, 1824, 1940, 2038, 2091, 2190, 2298, 2352, 2459, 2580, 2684, 2739, 2861])
        self.assertEqual(e.prefijos_de_suma_de_codigos_hasta_corte(*(' ', 'gf_')), [32])
        self.assertEqual(e.prefijos_de_suma_de_codigos_hasta_corte(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), [118])
        self.assertEqual(e.prefijos_de_suma_de_codigos_hasta_corte(*(' ', 'i54')), [32])
        self.assertEqual(e.prefijos_de_suma_de_codigos_hasta_corte(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), [48])
        self.assertEqual(e.prefijos_de_suma_de_codigos_hasta_corte(*('a', 'aba')), [])

    def test_indice_de_corte_con_suma_igual_en_dos_mitades(self):
        self.assertEqual(e.indice_de_corte_con_suma_igual_en_dos_mitades(*([-147],)), -1)
        self.assertEqual(e.indice_de_corte_con_suma_igual_en_dos_mitades(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1)
        self.assertEqual(e.indice_de_corte_con_suma_igual_en_dos_mitades(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -1)
        self.assertEqual(e.indice_de_corte_con_suma_igual_en_dos_mitades(*([-79037],)), -1)
        self.assertEqual(e.indice_de_corte_con_suma_igual_en_dos_mitades(*([49383],)), -1)
        self.assertEqual(e.indice_de_corte_con_suma_igual_en_dos_mitades(*([85629],)), -1)

    def test_suma_de_rango_con_sufijos_compartidos(self):
        self.assertEqual(e.suma_de_rango_con_sufijos_compartidos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), 0)
        self.assertEqual(e.suma_de_rango_con_sufijos_compartidos(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), 0)
        self.assertEqual(e.suma_de_rango_con_sufijos_compartidos(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), 0)
        self.assertEqual(e.suma_de_rango_con_sufijos_compartidos(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), 4293614791)
        self.assertEqual(e.suma_de_rango_con_sufijos_compartidos(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), 0)
        self.assertEqual(e.suma_de_rango_con_sufijos_compartidos(*([-82883, 32767, 4], True, -43)), 0)

    def test_prefijos_de_suma_con_reinicio_en_negativos(self):
        self.assertEqual(e.prefijos_de_suma_con_reinicio_en_negativos(*([-147],)), [0])
        self.assertEqual(e.prefijos_de_suma_con_reinicio_en_negativos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [0, 44, 0, 0, 0, 24, 0, 0, 0, 0, 62, 0, 0, 2147483647, 2147483569, 2147483486, 2147483466, 2147483341, 2147540594, 2147540634, 2147540506, 2147501892, 2146501892, 2146501890, 4293985537])
        self.assertEqual(e.prefijos_de_suma_con_reinicio_en_negativos(*([-79037],)), [0])
        self.assertEqual(e.prefijos_de_suma_con_reinicio_en_negativos(*([49383],)), [49383])
        self.assertEqual(e.prefijos_de_suma_con_reinicio_en_negativos(*([85629],)), [85629])
        self.assertEqual(e.prefijos_de_suma_con_reinicio_en_negativos(*([59],)), [59])

    def test_contar_prefijos_que_superan_a_su_media(self):
        self.assertEqual(e.contar_prefijos_que_superan_a_su_media(*([-147],)), 0)
        self.assertEqual(e.contar_prefijos_que_superan_a_su_media(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 3)
        self.assertEqual(e.contar_prefijos_que_superan_a_su_media(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 13)
        self.assertEqual(e.contar_prefijos_que_superan_a_su_media(*([-79037],)), 0)
        self.assertEqual(e.contar_prefijos_que_superan_a_su_media(*([49383],)), 0)
        self.assertEqual(e.contar_prefijos_que_superan_a_su_media(*([85629],)), 0)

    def test_prefijos_de_suma_de_longitudes_con_espacios(self):
        self.assertEqual(e.prefijos_de_suma_de_longitudes_con_espacios(*([''],)), [1])
        self.assertEqual(e.prefijos_de_suma_de_longitudes_con_espacios(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), [3, 7, 9, 40, 76, 92, 131, 158, 160, 164, 182, 184, 187, 221, 224])
        self.assertEqual(e.prefijos_de_suma_de_longitudes_con_espacios(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), [16, 18, 21, 25, 53, 74, 79, 81, 83, 110, 119, 138, 149, 152, 163, 165, 204])
        self.assertEqual(e.prefijos_de_suma_de_longitudes_con_espacios(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), [28, 30, 32, 60, 90, 92, 118, 134, 147, 150, 166])
        self.assertEqual(e.prefijos_de_suma_de_longitudes_con_espacios(*(['oyc1dfqib0laro9pq2'],)), [19])
        self.assertEqual(e.prefijos_de_suma_de_longitudes_con_espacios(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), [33, 72, 74, 101, 104])

    def test_max_ventana_sin_repetidos(self):
        self.assertEqual(e.max_ventana_sin_repetidos(*([-147],)), 1)
        self.assertEqual(e.max_ventana_sin_repetidos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 14)
        self.assertEqual(e.max_ventana_sin_repetidos(*('\x00',)), 1)
        self.assertEqual(e.max_ventana_sin_repetidos(*('_flbk4gf',)), 7)
        self.assertEqual(e.max_ventana_sin_repetidos(*([1000000],)), 1)
        self.assertEqual(e.max_ventana_sin_repetidos(*('swrb97wg1tqk3p39d5o5jhe',)), 12)

    def test_hay_ventana_anagrama(self):
        self.assertEqual(e.hay_ventana_anagrama(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 'vf93_')), False)
        self.assertEqual(e.hay_ventana_anagrama(*(' ', 'gf_')), False)
        self.assertEqual(e.hay_ventana_anagrama(*('v3s', 's3r57q34lehqeu5s5yyn04f8kf514q')), False)
        self.assertEqual(e.hay_ventana_anagrama(*(' ', 'i54')), False)
        self.assertEqual(e.hay_ventana_anagrama(*('0', '9h7q_hcnf8_rfbgfu1gzcd48')), False)
        self.assertEqual(e.hay_ventana_anagrama(*('a', 'aba')), True)

    def test_max_ventana_suma_menor_que(self):
        self.assertEqual(e.max_ventana_suma_menor_que(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 2)
        self.assertEqual(e.max_ventana_suma_menor_que(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 19)
        self.assertEqual(e.max_ventana_suma_menor_que(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 12)
        self.assertEqual(e.max_ventana_suma_menor_que(*([58, -105, -30, -89828, 1, 2], 46)), 5)
        self.assertEqual(e.max_ventana_suma_menor_que(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 12)
        self.assertEqual(e.max_ventana_suma_menor_que(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 8)

    def test_longitud_ventana_igual_objetivo(self):
        self.assertEqual(e.longitud_ventana_igual_objetivo(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.longitud_ventana_igual_objetivo(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.longitud_ventana_igual_objetivo(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 1)
        self.assertEqual(e.longitud_ventana_igual_objetivo(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.longitud_ventana_igual_objetivo(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 0)
        self.assertEqual(e.longitud_ventana_igual_objetivo(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_min_ventana_con_todos(self):
        self.assertEqual(e.min_ventana_con_todos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.min_ventana_con_todos(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.min_ventana_con_todos(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 12)
        self.assertEqual(e.min_ventana_con_todos(*([58, -105, -30, -89828, 1, 2], 46)), 6)
        self.assertEqual(e.min_ventana_con_todos(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 11)
        self.assertEqual(e.min_ventana_con_todos(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_ventana_mas_larga_suma_cero(self):
        self.assertEqual(e.ventana_mas_larga_suma_cero(*([-147],)), 0)
        self.assertEqual(e.ventana_mas_larga_suma_cero(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.ventana_mas_larga_suma_cero(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.ventana_mas_larga_suma_cero(*([-79037],)), 0)
        self.assertEqual(e.ventana_mas_larga_suma_cero(*([49383],)), 0)
        self.assertEqual(e.ventana_mas_larga_suma_cero(*([85629],)), 0)

    def test_ventana_mas_larga_suma_par(self):
        self.assertEqual(e.ventana_mas_larga_suma_par(*([-147],)), 0)
        self.assertEqual(e.ventana_mas_larga_suma_par(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 25)
        self.assertEqual(e.ventana_mas_larga_suma_par(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 26)
        self.assertEqual(e.ventana_mas_larga_suma_par(*([-79037],)), 0)
        self.assertEqual(e.ventana_mas_larga_suma_par(*([49383],)), 0)
        self.assertEqual(e.ventana_mas_larga_suma_par(*([85629],)), 0)

    def test_ventana_minima_con_suma_negativa(self):
        self.assertEqual(e.ventana_minima_con_suma_negativa(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 1)
        self.assertEqual(e.ventana_minima_con_suma_negativa(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 1)
        self.assertEqual(e.ventana_minima_con_suma_negativa(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 1)
        self.assertEqual(e.ventana_minima_con_suma_negativa(*([58, -105, -30, -89828, 1, 2], 46)), 1)
        self.assertEqual(e.ventana_minima_con_suma_negativa(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 1)
        self.assertEqual(e.ventana_minima_con_suma_negativa(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 1)

    def test_hay_ventana_suma_multiplo(self):
        self.assertEqual(e.hay_ventana_suma_multiplo(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655, -128)), False)
        self.assertEqual(e.hay_ventana_suma_multiplo(*([84502, 1000000, -71, -49066, 77, 22, 72, 144, -24, -58633, 7700, 2, 129, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973], 11, -39633)), False)
        self.assertEqual(e.hay_ventana_suma_multiplo(*([-1, 47164, -128, -47287, -76, -10186, 62033, -150], 2, -95652)), False)
        self.assertEqual(e.hay_ventana_suma_multiplo(*([1, 59, -19, 59269, 2147483647, 110, -57, 2147483647, -83, -2, 7753, -33394, -32768, 10, -67530, -66, 46835, -128, -9, -66, 101, 81210, -84795, -42, 60, 51849, -1, -24096, -1, -32768, 90, 2, 94, -74839, -58338, -85813, -1, -67479, -97, -94489, 2, -128, -1000000, 79817, -22775, 79], 2, 55)), True)
        self.assertEqual(e.hay_ventana_suma_multiplo(*([-2147483648, -71773, 9223372036854775807, -10, 20692, -80472], -116, -6743)), False)
        self.assertEqual(e.hay_ventana_suma_multiplo(*([-82883, 32767, 4], True, -43)), False)

    def test_longitud_de_la_racha_mas_larga_de_multiplos(self):
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_multiplos(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_multiplos(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 1)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_multiplos(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 1)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_multiplos(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_multiplos(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 1)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_multiplos(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_racha_mas_larga_de_valores_iguales_a_su_indice(self):
        self.assertEqual(e.racha_mas_larga_de_valores_iguales_a_su_indice(*([-147],)), 0)
        self.assertEqual(e.racha_mas_larga_de_valores_iguales_a_su_indice(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.racha_mas_larga_de_valores_iguales_a_su_indice(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.racha_mas_larga_de_valores_iguales_a_su_indice(*([-79037],)), 0)
        self.assertEqual(e.racha_mas_larga_de_valores_iguales_a_su_indice(*([49383],)), 0)
        self.assertEqual(e.racha_mas_larga_de_valores_iguales_a_su_indice(*([85629],)), 0)

    def test_racha_mas_larga_de_elementos_unicos_globales(self):
        self.assertEqual(e.racha_mas_larga_de_elementos_unicos_globales(*([-147],)), 1)
        self.assertEqual(e.racha_mas_larga_de_elementos_unicos_globales(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 9)
        self.assertEqual(e.racha_mas_larga_de_elementos_unicos_globales(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 10)
        self.assertEqual(e.racha_mas_larga_de_elementos_unicos_globales(*([-79037],)), 1)
        self.assertEqual(e.racha_mas_larga_de_elementos_unicos_globales(*([49383],)), 1)
        self.assertEqual(e.racha_mas_larga_de_elementos_unicos_globales(*([85629],)), 1)

    def test_racha_mas_larga_de_valores_sobre_la_media(self):
        self.assertEqual(e.racha_mas_larga_de_valores_sobre_la_media(*([-147],)), 0)
        self.assertEqual(e.racha_mas_larga_de_valores_sobre_la_media(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 12)
        self.assertEqual(e.racha_mas_larga_de_valores_sobre_la_media(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.racha_mas_larga_de_valores_sobre_la_media(*([-79037],)), 0)
        self.assertEqual(e.racha_mas_larga_de_valores_sobre_la_media(*([49383],)), 0)
        self.assertEqual(e.racha_mas_larga_de_valores_sobre_la_media(*([85629],)), 0)

    def test_racha_mas_larga_de_unos_cambiando_ceros(self):
        self.assertEqual(e.racha_mas_larga_de_unos_cambiando_ceros(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.racha_mas_larga_de_unos_cambiando_ceros(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.racha_mas_larga_de_unos_cambiando_ceros(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 12)
        self.assertEqual(e.racha_mas_larga_de_unos_cambiando_ceros(*([58, -105, -30, -89828, 1, 2], 46)), 6)
        self.assertEqual(e.racha_mas_larga_de_unos_cambiando_ceros(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 12)
        self.assertEqual(e.racha_mas_larga_de_unos_cambiando_ceros(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_racha_mas_larga_con_diferencia_constante(self):
        self.assertEqual(e.racha_mas_larga_con_diferencia_constante(*([-147],)), 1)
        self.assertEqual(e.racha_mas_larga_con_diferencia_constante(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.racha_mas_larga_con_diferencia_constante(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 3)
        self.assertEqual(e.racha_mas_larga_con_diferencia_constante(*([-79037],)), 1)
        self.assertEqual(e.racha_mas_larga_con_diferencia_constante(*([49383],)), 1)
        self.assertEqual(e.racha_mas_larga_con_diferencia_constante(*([85629],)), 1)

    def test_racha_mas_larga_de_signos_alternos(self):
        self.assertEqual(e.racha_mas_larga_de_signos_alternos(*([-147],)), 1)
        self.assertEqual(e.racha_mas_larga_de_signos_alternos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 3)
        self.assertEqual(e.racha_mas_larga_de_signos_alternos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 4)
        self.assertEqual(e.racha_mas_larga_de_signos_alternos(*([-79037],)), 1)
        self.assertEqual(e.racha_mas_larga_de_signos_alternos(*([49383],)), 1)
        self.assertEqual(e.racha_mas_larga_de_signos_alternos(*([85629],)), 1)

    def test_longitud_de_la_racha_mas_larga_de_vocales(self):
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_vocales(*([-147],)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_vocales(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 1)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_vocales(*('\x00',)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_vocales(*('_flbk4gf',)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_vocales(*([1000000],)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_vocales(*('swrb97wg1tqk3p39d5o5jhe',)), 1)

    def test_longitud_de_la_racha_mas_larga_de_espacios(self):
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_espacios(*([-147],)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_espacios(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_espacios(*('\x00',)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_espacios(*('_flbk4gf',)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_espacios(*([1000000],)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_espacios(*('swrb97wg1tqk3p39d5o5jhe',)), 0)

    def test_racha_mas_larga_sin_repetir_caracteres(self):
        self.assertEqual(e.racha_mas_larga_sin_repetir_caracteres(*([-147],)), 1)
        self.assertEqual(e.racha_mas_larga_sin_repetir_caracteres(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 14)
        self.assertEqual(e.racha_mas_larga_sin_repetir_caracteres(*('\x00',)), 1)
        self.assertEqual(e.racha_mas_larga_sin_repetir_caracteres(*('_flbk4gf',)), 7)
        self.assertEqual(e.racha_mas_larga_sin_repetir_caracteres(*([1000000],)), 1)
        self.assertEqual(e.racha_mas_larga_sin_repetir_caracteres(*('swrb97wg1tqk3p39d5o5jhe',)), 12)

    def test_racha_mas_larga_con_a_lo_sumo_k_caracteres_distintos(self):
        self.assertEqual(e.racha_mas_larga_con_a_lo_sumo_k_caracteres_distintos(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 2)), 3)
        self.assertEqual(e.racha_mas_larga_con_a_lo_sumo_k_caracteres_distintos(*('_flbk4gf', 1000000)), 8)
        self.assertEqual(e.racha_mas_larga_con_a_lo_sumo_k_caracteres_distintos(*('swrb97wg1tqk3p39d5o5jhe', 52152)), 23)
        self.assertEqual(e.racha_mas_larga_con_a_lo_sumo_k_caracteres_distintos(*("'", 1000000)), 1)
        self.assertEqual(e.racha_mas_larga_con_a_lo_sumo_k_caracteres_distintos(*('lrw60_dh7ri49h7q_hcnf', 23846)), 21)
        self.assertEqual(e.racha_mas_larga_con_a_lo_sumo_k_caracteres_distintos(*('你好世界', -32768)), 0)

    def test_longitud_de_la_racha_mas_larga_de_caracteres_ordenados(self):
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_caracteres_ordenados(*([-147],)), 1)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_caracteres_ordenados(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 3)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_caracteres_ordenados(*('\x00',)), 1)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_caracteres_ordenados(*('_flbk4gf',)), 3)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_caracteres_ordenados(*([1000000],)), 1)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_caracteres_ordenados(*('swrb97wg1tqk3p39d5o5jhe',)), 3)

    def test_longitud_de_la_racha_mas_larga_de_palabras_con_prefijo(self):
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_con_prefijo(*(['a', '69-_t__wo_7', '', '你好世界', '-1', '86xmvhiihza8fi0k9', '20i97-c7_ji-3', '1sm_94i4m398dvgb3h8y5qpex1-2rbd4xu-k', '1fp3k6rs', '6g1pj8blgl2c57t66tqzf18', 'aa', 'ldteon4525rf7sup1dc'], 'r')), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_con_prefijo(*(['\n', 'kh3j40qx97rccgy13pz0vncul89uuk_470_jrdv', '1qhik4xokjtc4_r8dxg8b8yfcn9lz-8xw5zu1a_', 'aa', 'ia9tj632euzy-rjccklp53', 'n2izdu9bunueqmu-37qvhkca', 'zltbc219', 'xevu4i5lau', '4cym6ek6u8w-8bn'], 'mtlude20tdr-mw')), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_con_prefijo(*(['áéíóúñÁÉÍÓÚÑüÜ', '\n'], 'ec861g82hejr2bis5vmdc1bn')), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_con_prefijo(*(['ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71', '"', '_9vb9gaq', '   ', '🚀⚡🧠', '0', '2igvweu', '1vb80_g_i33ca4', 'yza1pqob6rkro-r5zzr0xygnv3th99zdlfxy1', '2hm2a1cs-4oguqqvr_ok', '🚀⚡🧠', 'ycu7cqu9evglu4a3kl0ofq6k6lvf'], 'c9s926dckk_ebu0fck')), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_con_prefijo(*(['\n', 'aba', 'b', '5qjfbihpl62tfoxzukelfpvve9z', 'g1cxb', '\\', '6'], '!@#$%^&*()_+{}[]|:;<>?,./~`')), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_con_prefijo(*(['"', '-1', 'a', ' ', '3txa98y4vdvj2zmf', 'ft', 'aa', 'aba', '6m4tv-ilfad9d7kzmxbzgxio5rb', 'ql5aoxphhlnh0phg', 'uh823oh99u9v15la6us66zmp6s', '51s-8h6yy', 'dzh8og8kbtbebdiy93yd2hlp9cu', 'k8uen', '0', 'it4yf56', '0pp3if_vxfogc2z4lzui9wzj-1q31c_', 'kzfo5v4gde', ''], 'mn32twzw6u0f_')), 0)

    def test_longitud_de_la_racha_mas_larga_de_palabras_palindromas(self):
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_palindromas(*([''],)), 1)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_palindromas(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), 3)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_palindromas(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), 2)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_palindromas(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), 2)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_palindromas(*(['oyc1dfqib0laro9pq2'],)), 0)
        self.assertEqual(e.longitud_de_la_racha_mas_larga_de_palabras_palindromas(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), 1)

    def test_racha_mas_larga_tras_cambiar_caracteres(self):
        self.assertEqual(e.racha_mas_larga_tras_cambiar_caracteres(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc', 2)), 4)
        self.assertEqual(e.racha_mas_larga_tras_cambiar_caracteres(*('_flbk4gf', 1000000)), 8)
        self.assertEqual(e.racha_mas_larga_tras_cambiar_caracteres(*('swrb97wg1tqk3p39d5o5jhe', 52152)), 23)
        self.assertEqual(e.racha_mas_larga_tras_cambiar_caracteres(*("'", 1000000)), 1)
        self.assertEqual(e.racha_mas_larga_tras_cambiar_caracteres(*('lrw60_dh7ri49h7q_hcnf', 23846)), 21)
        self.assertEqual(e.racha_mas_larga_tras_cambiar_caracteres(*('你好世界', -32768)), 0)

    def test_amplitud_pila(self):
        self.assertEqual(e.amplitud_pila(*([-147],)), 0)
        self.assertEqual(e.amplitud_pila(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 9223372039002259455)
        self.assertEqual(e.amplitud_pila(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 18446744073709551615)
        self.assertEqual(e.amplitud_pila(*([-79037],)), 0)
        self.assertEqual(e.amplitud_pila(*([49383],)), 0)
        self.assertEqual(e.amplitud_pila(*([85629],)), 0)

    def test_inversiones_ordenacion(self):
        self.assertEqual(e.inversiones_ordenacion(*([-147],)), 0)
        self.assertEqual(e.inversiones_ordenacion(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 128)
        self.assertEqual(e.inversiones_ordenacion(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 194)
        self.assertEqual(e.inversiones_ordenacion(*([-79037],)), 0)
        self.assertEqual(e.inversiones_ordenacion(*([49383],)), 0)
        self.assertEqual(e.inversiones_ordenacion(*([85629],)), 0)

    def test_celda_libre_grilla(self):
        self.assertEqual(e.celda_libre_grilla(*([-147],)), [0])
        self.assertEqual(e.celda_libre_grilla(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -124, -9223372036854775808, 0, -2147483648, -2147483648, -9223372036854775808, -2147483648, -6518, -2147483648, -2147483648, -9223372036854775808, 0, -78, -83, -125, -125, -128, 40, -128, -38614, -1000000, 0, 0, 0])
        self.assertEqual(e.celda_libre_grilla(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [14, -60, 86684, -60, -64, -9223372036854775808, -28, -9223372036854775808, -9223372036854775808, 59, 59, 40, 95, 40, -9223372036854775808, -9223372036854775808, -9223372036854775808, 0, -32918, -32918, 0, -128, 0, 57, -54, 0, 0])
        self.assertEqual(e.celda_libre_grilla(*([-79037],)), [0])
        self.assertEqual(e.celda_libre_grilla(*([49383],)), [0])
        self.assertEqual(e.celda_libre_grilla(*([85629],)), [0])

    def test_pico_a_valle(self):
        self.assertEqual(e.pico_a_valle(*([-147],)), 0)
        self.assertEqual(e.pico_a_valle(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 202914184836574937658)
        self.assertEqual(e.pico_a_valle(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 249031044995086947624)
        self.assertEqual(e.pico_a_valle(*([-79037],)), 0)
        self.assertEqual(e.pico_a_valle(*([49383],)), 0)
        self.assertEqual(e.pico_a_valle(*([85629],)), 0)

    def test_dias_minimo_unico(self):
        self.assertEqual(e.dias_minimo_unico(*([-147],)), 1)
        self.assertEqual(e.dias_minimo_unico(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.dias_minimo_unico(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 5)
        self.assertEqual(e.dias_minimo_unico(*([-79037],)), 1)
        self.assertEqual(e.dias_minimo_unico(*([49383],)), 1)
        self.assertEqual(e.dias_minimo_unico(*([85629],)), 1)

    def test_vecino_mas_frecuente(self):
        self.assertEqual(e.vecino_mas_frecuente(*([-147],)), 0)
        self.assertEqual(e.vecino_mas_frecuente(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.vecino_mas_frecuente(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.vecino_mas_frecuente(*([-79037],)), 0)
        self.assertEqual(e.vecino_mas_frecuente(*([49383],)), 0)
        self.assertEqual(e.vecino_mas_frecuente(*([85629],)), 0)

    def test_umbral_mayoria(self):
        self.assertEqual(e.umbral_mayoria(*([-147],)), 1)
        self.assertEqual(e.umbral_mayoria(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.umbral_mayoria(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.umbral_mayoria(*([-79037],)), 1)
        self.assertEqual(e.umbral_mayoria(*([49383],)), 1)
        self.assertEqual(e.umbral_mayoria(*([85629],)), 1)

    def test_valor_umbral(self):
        self.assertEqual(e.valor_umbral(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.valor_umbral(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.valor_umbral(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.valor_umbral(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.valor_umbral(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.valor_umbral(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_suma_de_frecuencias(self):
        self.assertEqual(e.suma_de_frecuencias(*([-147],)), 1)
        self.assertEqual(e.suma_de_frecuencias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 25)
        self.assertEqual(e.suma_de_frecuencias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 27)
        self.assertEqual(e.suma_de_frecuencias(*([-79037],)), 1)
        self.assertEqual(e.suma_de_frecuencias(*([49383],)), 1)
        self.assertEqual(e.suma_de_frecuencias(*([85629],)), 1)

    def test_producto_de_frecuencias(self):
        self.assertEqual(e.producto_de_frecuencias(*([-147],)), 1)
        self.assertEqual(e.producto_de_frecuencias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 16)
        self.assertEqual(e.producto_de_frecuencias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.producto_de_frecuencias(*([-79037],)), 1)
        self.assertEqual(e.producto_de_frecuencias(*([49383],)), 1)
        self.assertEqual(e.producto_de_frecuencias(*([85629],)), 1)

    def test_frecuencia_bipartida(self):
        self.assertEqual(e.frecuencia_bipartida(*([-147],)), 1)
        self.assertEqual(e.frecuencia_bipartida(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 17)
        self.assertEqual(e.frecuencia_bipartida(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 25)
        self.assertEqual(e.frecuencia_bipartida(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_bipartida(*([49383],)), 1)
        self.assertEqual(e.frecuencia_bipartida(*([85629],)), 1)

    def test_frecuencia_cero_o_uno(self):
        self.assertEqual(e.frecuencia_cero_o_uno(*([-147],)), 1)
        self.assertEqual(e.frecuencia_cero_o_uno(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 17)
        self.assertEqual(e.frecuencia_cero_o_uno(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 25)
        self.assertEqual(e.frecuencia_cero_o_uno(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_cero_o_uno(*([49383],)), 1)
        self.assertEqual(e.frecuencia_cero_o_uno(*([85629],)), 1)

    def test_mayor_frecuencia_distinta(self):
        self.assertEqual(e.mayor_frecuencia_distinta(*([-147],)), 1)
        self.assertEqual(e.mayor_frecuencia_distinta(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.mayor_frecuencia_distinta(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.mayor_frecuencia_distinta(*([-79037],)), 1)
        self.assertEqual(e.mayor_frecuencia_distinta(*([49383],)), 1)
        self.assertEqual(e.mayor_frecuencia_distinta(*([85629],)), 1)

    def test_rango_frecuencias_absoluto(self):
        self.assertEqual(e.rango_frecuencias_absoluto(*([-147],)), 0)
        self.assertEqual(e.rango_frecuencias_absoluto(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.rango_frecuencias_absoluto(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.rango_frecuencias_absoluto(*([-79037],)), 0)
        self.assertEqual(e.rango_frecuencias_absoluto(*([49383],)), 0)
        self.assertEqual(e.rango_frecuencias_absoluto(*([85629],)), 0)

    def test_valor_frecuencia_promedio(self):
        self.assertEqual(e.valor_frecuencia_promedio(*([-147],)), -147)
        self.assertEqual(e.valor_frecuencia_promedio(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1000000)
        self.assertEqual(e.valor_frecuencia_promedio(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854775808)
        self.assertEqual(e.valor_frecuencia_promedio(*([-79037],)), -79037)
        self.assertEqual(e.valor_frecuencia_promedio(*([49383],)), 49383)
        self.assertEqual(e.valor_frecuencia_promedio(*([85629],)), 85629)

    def test_frecuencia_cimera(self):
        self.assertEqual(e.frecuencia_cimera(*([-147],)), 0)
        self.assertEqual(e.frecuencia_cimera(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.frecuencia_cimera(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.frecuencia_cimera(*([-79037],)), 0)
        self.assertEqual(e.frecuencia_cimera(*([49383],)), 0)
        self.assertEqual(e.frecuencia_cimera(*([85629],)), 0)

    def test_valor_cimero(self):
        self.assertEqual(e.valor_cimero(*([-147],)), -1)
        self.assertEqual(e.valor_cimero(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.valor_cimero(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.valor_cimero(*([-79037],)), -1)
        self.assertEqual(e.valor_cimero(*([49383],)), -1)
        self.assertEqual(e.valor_cimero(*([85629],)), -1)

    def test_doble_frecuencia_minima(self):
        self.assertEqual(e.doble_frecuencia_minima(*([-147],)), 2)
        self.assertEqual(e.doble_frecuencia_minima(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.doble_frecuencia_minima(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.doble_frecuencia_minima(*([-79037],)), 2)
        self.assertEqual(e.doble_frecuencia_minima(*([49383],)), 2)
        self.assertEqual(e.doble_frecuencia_minima(*([85629],)), 2)

    def test_valor_frecuencia_doble_media(self):
        self.assertEqual(e.valor_frecuencia_doble_media(*([-147],)), -1)
        self.assertEqual(e.valor_frecuencia_doble_media(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1)
        self.assertEqual(e.valor_frecuencia_doble_media(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -1)
        self.assertEqual(e.valor_frecuencia_doble_media(*([-79037],)), -1)
        self.assertEqual(e.valor_frecuencia_doble_media(*([49383],)), -1)
        self.assertEqual(e.valor_frecuencia_doble_media(*([85629],)), -1)

    def test_frecuencia_mediana(self):
        self.assertEqual(e.frecuencia_mediana(*([-147],)), 1)
        self.assertEqual(e.frecuencia_mediana(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.frecuencia_mediana(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1.0)
        self.assertEqual(e.frecuencia_mediana(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_mediana(*([49383],)), 1)
        self.assertEqual(e.frecuencia_mediana(*([85629],)), 1)

    def test_valor_frecuencia_mediana(self):
        self.assertEqual(e.valor_frecuencia_mediana(*([-147],)), -147)
        self.assertEqual(e.valor_frecuencia_mediana(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1000000)
        self.assertEqual(e.valor_frecuencia_mediana(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854775808)
        self.assertEqual(e.valor_frecuencia_mediana(*([-79037],)), -79037)
        self.assertEqual(e.valor_frecuencia_mediana(*([49383],)), 49383)
        self.assertEqual(e.valor_frecuencia_mediana(*([85629],)), 85629)

    def test_frecuencia_de_modas(self):
        self.assertEqual(e.frecuencia_de_modas(*([-147],)), 1)
        self.assertEqual(e.frecuencia_de_modas(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.frecuencia_de_modas(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.frecuencia_de_modas(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_de_modas(*([49383],)), 1)
        self.assertEqual(e.frecuencia_de_modas(*([85629],)), 1)

    def test_valores_con_frecuencia_distinta(self):
        self.assertEqual(e.valores_con_frecuencia_distinta(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.valores_con_frecuencia_distinta(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.valores_con_frecuencia_distinta(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 0)
        self.assertEqual(e.valores_con_frecuencia_distinta(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.valores_con_frecuencia_distinta(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 0)
        self.assertEqual(e.valores_con_frecuencia_distinta(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_frecuencia_moda_ordenada(self):
        self.assertEqual(e.frecuencia_moda_ordenada(*([-147],)), 1)
        self.assertEqual(e.frecuencia_moda_ordenada(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.frecuencia_moda_ordenada(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.frecuencia_moda_ordenada(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_moda_ordenada(*([49383],)), 1)
        self.assertEqual(e.frecuencia_moda_ordenada(*([85629],)), 1)

    def test_menor_valor_repetido(self):
        self.assertEqual(e.menor_valor_repetido(*([-147],)), -1)
        self.assertEqual(e.menor_valor_repetido(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.menor_valor_repetido(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.menor_valor_repetido(*([-79037],)), -1)
        self.assertEqual(e.menor_valor_repetido(*([49383],)), -1)
        self.assertEqual(e.menor_valor_repetido(*([85629],)), -1)

    def test_mayor_valor_repetido(self):
        self.assertEqual(e.mayor_valor_repetido(*([-147],)), -1)
        self.assertEqual(e.mayor_valor_repetido(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2147483647)
        self.assertEqual(e.mayor_valor_repetido(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.mayor_valor_repetido(*([-79037],)), -1)
        self.assertEqual(e.mayor_valor_repetido(*([49383],)), -1)
        self.assertEqual(e.mayor_valor_repetido(*([85629],)), -1)

    def test_frecuencia_minima_positiva(self):
        self.assertEqual(e.frecuencia_minima_positiva(*([-147],)), 1)
        self.assertEqual(e.frecuencia_minima_positiva(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.frecuencia_minima_positiva(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.frecuencia_minima_positiva(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_minima_positiva(*([49383],)), 1)
        self.assertEqual(e.frecuencia_minima_positiva(*([85629],)), 1)

    def test_suma_valores_frecuencia_par(self):
        self.assertEqual(e.suma_valores_frecuencia_par(*([-147],)), 0)
        self.assertEqual(e.suma_valores_frecuencia_par(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775811)
        self.assertEqual(e.suma_valores_frecuencia_par(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.suma_valores_frecuencia_par(*([-79037],)), 0)
        self.assertEqual(e.suma_valores_frecuencia_par(*([49383],)), 0)
        self.assertEqual(e.suma_valores_frecuencia_par(*([85629],)), 0)

    def test_suma_valores_frecuencia_impar(self):
        self.assertEqual(e.suma_valores_frecuencia_impar(*([-147],)), -147)
        self.assertEqual(e.suma_valores_frecuencia_impar(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1057724)
        self.assertEqual(e.suma_valores_frecuencia_impar(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036853450273)
        self.assertEqual(e.suma_valores_frecuencia_impar(*([-79037],)), -79037)
        self.assertEqual(e.suma_valores_frecuencia_impar(*([49383],)), 49383)
        self.assertEqual(e.suma_valores_frecuencia_impar(*([85629],)), 85629)

    def test_valor_frecuencia_distinta_exacta(self):
        self.assertEqual(e.valor_frecuencia_distinta_exacta(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.valor_frecuencia_distinta_exacta(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.valor_frecuencia_distinta_exacta(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.valor_frecuencia_distinta_exacta(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.valor_frecuencia_distinta_exacta(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.valor_frecuencia_distinta_exacta(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_frecuencia_distinta_total(self):
        self.assertEqual(e.frecuencia_distinta_total(*([-147],)), 0)
        self.assertEqual(e.frecuencia_distinta_total(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 8)
        self.assertEqual(e.frecuencia_distinta_total(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.frecuencia_distinta_total(*([-79037],)), 0)
        self.assertEqual(e.frecuencia_distinta_total(*([49383],)), 0)
        self.assertEqual(e.frecuencia_distinta_total(*([85629],)), 0)

    def test_valor_frecuencia_mayor_que_k(self):
        self.assertEqual(e.valor_frecuencia_mayor_que_k(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -89538)
        self.assertEqual(e.valor_frecuencia_mayor_que_k(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -9223372036854775808)
        self.assertEqual(e.valor_frecuencia_mayor_que_k(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.valor_frecuencia_mayor_que_k(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.valor_frecuencia_mayor_que_k(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.valor_frecuencia_mayor_que_k(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -56886)

    def test_frecuencia_menor_que_k(self):
        self.assertEqual(e.frecuencia_menor_que_k(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.frecuencia_menor_que_k(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.frecuencia_menor_que_k(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 12)
        self.assertEqual(e.frecuencia_menor_que_k(*([58, -105, -30, -89828, 1, 2], 46)), 6)
        self.assertEqual(e.frecuencia_menor_que_k(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 10)
        self.assertEqual(e.frecuencia_menor_que_k(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_valor_frecuencia_menor_que_k(self):
        self.assertEqual(e.valor_frecuencia_menor_que_k(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.valor_frecuencia_menor_que_k(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.valor_frecuencia_menor_que_k(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -95591)
        self.assertEqual(e.valor_frecuencia_menor_que_k(*([58, -105, -30, -89828, 1, 2], 46)), -89828)
        self.assertEqual(e.valor_frecuencia_menor_que_k(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -2147483648)
        self.assertEqual(e.valor_frecuencia_menor_que_k(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_frecuencia_superior(self):
        self.assertEqual(e.frecuencia_superior(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 7)
        self.assertEqual(e.frecuencia_superior(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 31)
        self.assertEqual(e.frecuencia_superior(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 0)
        self.assertEqual(e.frecuencia_superior(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.frecuencia_superior(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 0)
        self.assertEqual(e.frecuencia_superior(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 10)

    def test_valor_frecuencia_superior(self):
        self.assertEqual(e.valor_frecuencia_superior(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -89538)
        self.assertEqual(e.valor_frecuencia_superior(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -9223372036854775808)
        self.assertEqual(e.valor_frecuencia_superior(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.valor_frecuencia_superior(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.valor_frecuencia_superior(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.valor_frecuencia_superior(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -56886)

    def test_frecuencia_inferior(self):
        self.assertEqual(e.frecuencia_inferior(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.frecuencia_inferior(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.frecuencia_inferior(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 12)
        self.assertEqual(e.frecuencia_inferior(*([58, -105, -30, -89828, 1, 2], 46)), 6)
        self.assertEqual(e.frecuencia_inferior(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 10)
        self.assertEqual(e.frecuencia_inferior(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_valor_frecuencia_inferior(self):
        self.assertEqual(e.valor_frecuencia_inferior(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.valor_frecuencia_inferior(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.valor_frecuencia_inferior(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -95591)
        self.assertEqual(e.valor_frecuencia_inferior(*([58, -105, -30, -89828, 1, 2], 46)), -89828)
        self.assertEqual(e.valor_frecuencia_inferior(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -2147483648)
        self.assertEqual(e.valor_frecuencia_inferior(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_frecuencia_exacta_k(self):
        self.assertEqual(e.frecuencia_exacta_k(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 0)
        self.assertEqual(e.frecuencia_exacta_k(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 0)
        self.assertEqual(e.frecuencia_exacta_k(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 0)
        self.assertEqual(e.frecuencia_exacta_k(*([58, -105, -30, -89828, 1, 2], 46)), 0)
        self.assertEqual(e.frecuencia_exacta_k(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 0)
        self.assertEqual(e.frecuencia_exacta_k(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 0)

    def test_valor_frecuencia_exacta_k(self):
        self.assertEqual(e.valor_frecuencia_exacta_k(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.valor_frecuencia_exacta_k(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.valor_frecuencia_exacta_k(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.valor_frecuencia_exacta_k(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.valor_frecuencia_exacta_k(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.valor_frecuencia_exacta_k(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_valor_frecuencia_par(self):
        self.assertEqual(e.valor_frecuencia_par(*([-147],)), -1)
        self.assertEqual(e.valor_frecuencia_par(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.valor_frecuencia_par(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.valor_frecuencia_par(*([-79037],)), -1)
        self.assertEqual(e.valor_frecuencia_par(*([49383],)), -1)
        self.assertEqual(e.valor_frecuencia_par(*([85629],)), -1)

    def test_valor_frecuencia_distinta(self):
        self.assertEqual(e.valor_frecuencia_distinta(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.valor_frecuencia_distinta(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.valor_frecuencia_distinta(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.valor_frecuencia_distinta(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.valor_frecuencia_distinta(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.valor_frecuencia_distinta(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_valor_k_esima_moda(self):
        self.assertEqual(e.valor_k_esima_moda(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -1)
        self.assertEqual(e.valor_k_esima_moda(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.valor_k_esima_moda(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), -1)
        self.assertEqual(e.valor_k_esima_moda(*([58, -105, -30, -89828, 1, 2], 46)), -1)
        self.assertEqual(e.valor_k_esima_moda(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1)
        self.assertEqual(e.valor_k_esima_moda(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -1)

    def test_valor_frecuencia_minima(self):
        self.assertEqual(e.valor_frecuencia_minima(*([-147],)), -147)
        self.assertEqual(e.valor_frecuencia_minima(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1000000)
        self.assertEqual(e.valor_frecuencia_minima(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854775808)
        self.assertEqual(e.valor_frecuencia_minima(*([-79037],)), -79037)
        self.assertEqual(e.valor_frecuencia_minima(*([49383],)), 49383)
        self.assertEqual(e.valor_frecuencia_minima(*([85629],)), 85629)

    def test_valor_frecuencia_maxima_menor(self):
        self.assertEqual(e.valor_frecuencia_maxima_menor(*([-147],)), -1)
        self.assertEqual(e.valor_frecuencia_maxima_menor(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -2147483648)
        self.assertEqual(e.valor_frecuencia_maxima_menor(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854775808)
        self.assertEqual(e.valor_frecuencia_maxima_menor(*([-79037],)), -1)
        self.assertEqual(e.valor_frecuencia_maxima_menor(*([49383],)), -1)
        self.assertEqual(e.valor_frecuencia_maxima_menor(*([85629],)), -1)

    def test_frecuencia_maxima_lista(self):
        self.assertEqual(e.frecuencia_maxima_lista(*([-147],)), 1)
        self.assertEqual(e.frecuencia_maxima_lista(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 2)
        self.assertEqual(e.frecuencia_maxima_lista(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.frecuencia_maxima_lista(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_maxima_lista(*([49383],)), 1)
        self.assertEqual(e.frecuencia_maxima_lista(*([85629],)), 1)

    def test_frecuencia_minima_no_repetida(self):
        self.assertEqual(e.frecuencia_minima_no_repetida(*([-147],)), 1)
        self.assertEqual(e.frecuencia_minima_no_repetida(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 1)
        self.assertEqual(e.frecuencia_minima_no_repetida(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.frecuencia_minima_no_repetida(*([-79037],)), 1)
        self.assertEqual(e.frecuencia_minima_no_repetida(*([49383],)), 1)
        self.assertEqual(e.frecuencia_minima_no_repetida(*([85629],)), 1)

    def test_suma_frecuencias_pares(self):
        self.assertEqual(e.suma_frecuencias_pares(*([-147],)), 0)
        self.assertEqual(e.suma_frecuencias_pares(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 8)
        self.assertEqual(e.suma_frecuencias_pares(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.suma_frecuencias_pares(*([-79037],)), 0)
        self.assertEqual(e.suma_frecuencias_pares(*([49383],)), 0)
        self.assertEqual(e.suma_frecuencias_pares(*([85629],)), 0)

    def test_producto_frecuencias(self):
        self.assertEqual(e.producto_frecuencias(*([-147],)), 1)
        self.assertEqual(e.producto_frecuencias(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 16)
        self.assertEqual(e.producto_frecuencias(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 2)
        self.assertEqual(e.producto_frecuencias(*([-79037],)), 1)
        self.assertEqual(e.producto_frecuencias(*([49383],)), 1)
        self.assertEqual(e.producto_frecuencias(*([85629],)), 1)

    def test_mas_frecuente_antes_de_umbral(self):
        self.assertEqual(e.mas_frecuente_antes_de_umbral(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), -89538)
        self.assertEqual(e.mas_frecuente_antes_de_umbral(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -9223372036854775808)
        self.assertEqual(e.mas_frecuente_antes_de_umbral(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 70)
        self.assertEqual(e.mas_frecuente_antes_de_umbral(*([58, -105, -30, -89828, 1, 2], 46)), 2)
        self.assertEqual(e.mas_frecuente_antes_de_umbral(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), -1000000)
        self.assertEqual(e.mas_frecuente_antes_de_umbral(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), -5963)

    def test_mas_frecuente_despues_de_umbral(self):
        self.assertEqual(e.mas_frecuente_despues_de_umbral(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 1000000)
        self.assertEqual(e.mas_frecuente_despues_de_umbral(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), -1)
        self.assertEqual(e.mas_frecuente_despues_de_umbral(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 46165)
        self.assertEqual(e.mas_frecuente_despues_de_umbral(*([58, -105, -30, -89828, 1, 2], 46)), 58)
        self.assertEqual(e.mas_frecuente_despues_de_umbral(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 73607)
        self.assertEqual(e.mas_frecuente_despues_de_umbral(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 19794)

    def test_enteros_frecuencia_empate_top(self):
        self.assertEqual(e.enteros_frecuencia_empate_top(*([-147],)), -147)
        self.assertEqual(e.enteros_frecuencia_empate_top(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -9223372036854775808)
        self.assertEqual(e.enteros_frecuencia_empate_top(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.enteros_frecuencia_empate_top(*([-79037],)), -79037)
        self.assertEqual(e.enteros_frecuencia_empate_top(*([49383],)), 49383)
        self.assertEqual(e.enteros_frecuencia_empate_top(*([85629],)), 85629)

    def test_enteros_frecuencia_empate_bottom(self):
        self.assertEqual(e.enteros_frecuencia_empate_bottom(*([-147],)), -147)
        self.assertEqual(e.enteros_frecuencia_empate_bottom(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1000000)
        self.assertEqual(e.enteros_frecuencia_empate_bottom(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036854775808)
        self.assertEqual(e.enteros_frecuencia_empate_bottom(*([-79037],)), -79037)
        self.assertEqual(e.enteros_frecuencia_empate_bottom(*([49383],)), 49383)
        self.assertEqual(e.enteros_frecuencia_empate_bottom(*([85629],)), 85629)

    def test_rango_max_distintos(self):
        self.assertEqual(e.rango_max_distintos(*([-147],)), 1)
        self.assertEqual(e.rango_max_distintos(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 21)
        self.assertEqual(e.rango_max_distintos(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 26)
        self.assertEqual(e.rango_max_distintos(*([-79037],)), 1)
        self.assertEqual(e.rango_max_distintos(*([49383],)), 1)
        self.assertEqual(e.rango_max_distintos(*([85629],)), 1)

    def test_cantidad_distintos_inferior(self):
        self.assertEqual(e.cantidad_distintos_inferior(*([-75, -89538, 16, 1000000, -7, 5, 145], -75655)), 7)
        self.assertEqual(e.cantidad_distintos_inferior(*([-1, -58679, 2147483647, -7241, -45, 77, -128, 88272, -83464, 2, -89, 27258, -29, 112, 1000000, 81, 78853, -9223372036854775808, 31351, -1, -60, 4, -32768, 57571, 1000000, 12973, 23732, 127, -9223372036854775808, 76, 1, -1, 47164, -128, -47287, -76], -2147483648)), 31)
        self.assertEqual(e.cantidad_distintos_inferior(*([-95591, 0, 46165, 70, -141, -106, 127, 30, -102, -1, -86, -2], 127)), 12)
        self.assertEqual(e.cantidad_distintos_inferior(*([58, -105, -30, -89828, 1, 2], 46)), 6)
        self.assertEqual(e.cantidad_distintos_inferior(*([-1000000, -109, -1000000, -134, -2147483648, -48, 73607, 22, -1000000, 59, -36, 81], 109)), 10)
        self.assertEqual(e.cantidad_distintos_inferior(*([53, -52, -5963, -56886, -1, -22, 19794, 2, 50, 127], -123)), 10)

    def test_agrupar_por_anagrama_ordenado(self):
        self.assertEqual(e.agrupar_por_anagrama_ordenado(*([''],)), {'': ['']})
        self.assertEqual(e.agrupar_por_anagrama_ordenado(*(['oyc1dfqib0laro9pq2'],)), {'0129abcdfiloopqqry': ['oyc1dfqib0laro9pq2']})
        self.assertEqual(e.agrupar_por_anagrama_ordenado(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'-23588___dfffhhhjjjkkklopqrtuuvy': ['dukhokyfjj8qfh__hv_2pur3j8kt5-lf'], '-1123334678_aabbbcdefhiijkmqqqrrstvxyz': ['kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i'], ' ': [' '], '-02446778bcdeefghjkkmqstwx': ['k4cm7q26gh0ejs7b-8tf4wdxek'], '\n\r': ['\r\n']})
        self.assertEqual(e.agrupar_por_anagrama_ordenado(*(['-1', '\x00', '🚀⚡🧠', '🚀⚡🧠', '0', 'igr9-9s6w0vbraftq3hmg5_q0z1q89e2ovaqjme', '1234567890', 'bvtl9646-zgvoshv6v6x74hfv9_ukpa5j_y9yrm7'],)), {'-1': ['-1'], '\x00': ['\x00'], '⚡🚀🧠': ['🚀⚡🧠', '🚀⚡🧠'], '0': ['0'], '-00123568999_aabeefgghijmmoqqqqrrstvvwz': ['igr9-9s6w0vbraftq3hmg5_q0z1q89e2ovaqjme'], '0123456789': ['1234567890'], '-445666677999__abfghhjklmoprstuvvvvvxyyz': ['bvtl9646-zgvoshv6v6x74hfv9_ukpa5j_y9yrm7']})
        self.assertEqual(e.agrupar_por_anagrama_ordenado(*(['\x00', "'", 'g82ub2mavqzp32hz_4zdgh-s6ebwvt', '-1', '8u5ayk4olk7tn7y8jswehnnf', 'rhdb-l', '🚀⚡🧠', '\t'],)), {'\x00': ['\x00'], "'": ["'"], '-2223468_abbdegghhmpqstuvvwzzz': ['g82ub2mavqzp32hz_4zdgh-s6ebwvt'], '-1': ['-1'], '457788aefhjkklnnnostuwyy': ['8u5ayk4olk7tn7y8jswehnnf'], '-bdhlr': ['rhdb-l'], '⚡🚀🧠': ['🚀⚡🧠'], '\t': ['\t']})
        self.assertEqual(e.agrupar_por_anagrama_ordenado(*(['rwx-q3q1m8ip24fcx8kwkaddnzhskhf', 'tkpf_wo2wp97qkvl8-dt0_wn5-kf4qax', '\x00', 'tykc0buvmmzlktlyacm', "'", "'", '0'],)), {'-123488acddffhhikkkmnpqqrswwxxz': ['rwx-q3q1m8ip24fcx8kwkaddnzhskhf'], '--0245789__adffkkklnoppqqttvwwwx': ['tkpf_wo2wp97qkvl8-dt0_wn5-kf4qax'], '\x00': ['\x00'], '0abcckkllmmmttuvyyz': ['tykc0buvmmzlktlyacm'], "'": ["'", "'"], '0': ['0']})

    def test_agrupar_por_patron_de_repeticion(self):
        self.assertEqual(e.agrupar_por_patron_de_repeticion(*([''],)), {'': ['']})
        self.assertEqual(e.agrupar_por_patron_de_repeticion(*(['oyc1dfqib0laro9pq2'],)), {'0.1.2.3.4.5.6.7.8.9.10.11.12.0.13.14.6.15': ['oyc1dfqib0laro9pq2']})
        self.assertEqual(e.agrupar_por_patron_de_repeticion(*(['\x00', "'", 'g82ub2mavqzp32hz_4zdgh-s6ebwvt', '-1', '8u5ayk4olk7tn7y8jswehnnf', 'rhdb-l', '🚀⚡🧠', '\t'],)), {'0': ['\x00', "'", '\t'], '0.1.2.3.4.2.5.6.7.8.9.10.11.2.12.9.13.14.9.15.0.12.16.17.18.19.4.20.7.21': ['g82ub2mavqzp32hz_4zdgh-s6ebwvt'], '0.1': ['-1'], '0.1.2.3.4.5.6.7.8.5.9.10.11.9.4.0.12.13.14.15.16.11.11.17': ['8u5ayk4olk7tn7y8jswehnnf'], '0.1.2.3.4.5': ['rhdb-l'], '0.1.2': ['🚀⚡🧠']})
        self.assertEqual(e.agrupar_por_patron_de_repeticion(*(['o0fxadyn7mfm3-a5jl', 'e85_j1kpv9cklsfeg'],)), {'0.1.2.3.4.5.6.7.8.9.2.9.10.11.4.12.13.14': ['o0fxadyn7mfm3-a5jl'], '0.1.2.3.4.5.6.7.8.9.10.6.11.12.13.0.14': ['e85_j1kpv9cklsfeg']})

    def test_agrupar_por_borde_prefijo_sufijo_maximo(self):
        self.assertEqual(e.agrupar_por_borde_prefijo_sufijo_maximo(*([''],)), {0: ['']})
        self.assertEqual(e.agrupar_por_borde_prefijo_sufijo_maximo(*(['aa', 'aba', '\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', 'aba', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a'],)), {1: ['aa', 'aba', 'aba'], 0: ['\x00', 'zq32h1666v-3-o1o6l056ad_g4hx4_', '1w3xwjhtmz06fjvtdc5aanqp15mkn7qvoor', 'e5i06mb6wpy5l6o', '3d4xpcf7ywv75i71qfbd63bhjg83-fmgn0fz05', 'yr6_m7n6zqn6-yzjr_9ziw417v', '0', '9fzuz-bm1js3gim7a', '"', 'id', '8l5f2y51u65yn6rj0nczlwvyfl0boxxd1', '3a']})
        self.assertEqual(e.agrupar_por_borde_prefijo_sufijo_maximo(*(['b8e8dgtu94d9ukk', ' ', '\r\n', 'aba', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', 'wcet594znw', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'],)), {0: ['b8e8dgtu94d9ukk', ' ', '\r\n', '!@#$%^&*()_+{}[]|:;<>?,./~`', 'fkbnnj169rnowz_7c44n', '0rd8', '\t', '"', '5ui9bhy9tm2k4u4ml1pb4_tetb', 'd_8nmy8h', 'cevqxqjhgst6fkwf-5', 'rnc926gynm', '-1', '0', 'jxzdhvlskvtcyipm3kkepq6cqwnogwbk9hk7x3'], 1: ['aba', 'wcet594znw']})
        self.assertEqual(e.agrupar_por_borde_prefijo_sufijo_maximo(*(['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5'],)), {0: ['!@#$%^&*()_+{}[]|:;<>?,./~`', '\t', '\\', 'so5lbu0plpsn7qk0lixnp38m-pt', '7wvzp6epjhccwf09azh3v9ak773sp', '0', 'xy5bbrsz01k5p2s-iazrw209s', 'ozqiyecdbno3gft', '5jnczyzht-em', '-1', '3amnkj_en41ojx5']})
        self.assertEqual(e.agrupar_por_borde_prefijo_sufijo_maximo(*(['oyc1dfqib0laro9pq2'],)), {0: ['oyc1dfqib0laro9pq2']})
        self.assertEqual(e.agrupar_por_borde_prefijo_sufijo_maximo(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {0: ['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', '\r\n'], 1: ['k4cm7q26gh0ejs7b-8tf4wdxek']})

    def test_agrupar_por_longitud_permitida(self):
        self.assertEqual(e.agrupar_por_longitud_permitida(*(['', 'au', '!@#$%^&*()_+{}[]|:;<>?,./~`'], [-1, -26529, 74, -4470, 73642, 1])), {'permitida': [], 'no_permitida': ['', 'au', '!@#$%^&*()_+{}[]|:;<>?,./~`']})
        self.assertEqual(e.agrupar_por_longitud_permitida(*(['eut43yfnnn6hf_bbog3y7c5', 'wia_5c61r_k9kkai8_-3xt0l44wl-7dob17pj81', 'das8rq4sfm9lon', 'aj9oc4kxgh', '1234567890'], [89607, -2147483648, -32768, 15362, 148])), {'permitida': [], 'no_permitida': ['eut43yfnnn6hf_bbog3y7c5', 'wia_5c61r_k9kkai8_-3xt0l44wl-7dob17pj81', 'das8rq4sfm9lon', 'aj9oc4kxgh', '1234567890']})
        self.assertEqual(e.agrupar_por_longitud_permitida(*(['!@#$%^&*()_+{}[]|:;<>?,./~`'], [9223372036854775807, 96, -132, 2, -9223372036854775808, 127, 32767, -15178, 75])), {'permitida': [], 'no_permitida': ['!@#$%^&*()_+{}[]|:;<>?,./~`']})
        self.assertEqual(e.agrupar_por_longitud_permitida(*(['0h98hxfv1', '🚀⚡🧠', '-1', '\\', 'wfr48n8hf252', ' ', '1-2wax4cjd4qn_90', 'aa'], [-95, 1087, 1000000, -124, 29664, 2, -53471, -28414, -60942, -32768, -48040, -42084, 127, 148, -16, -63, -38, -41407, -91832, -38390, 0, 57863, 89435, -11, 42619])), {'permitida': ['-1', 'aa'], 'no_permitida': ['0h98hxfv1', '🚀⚡🧠', '\\', 'wfr48n8hf252', ' ', '1-2wax4cjd4qn_90']})
        self.assertEqual(e.agrupar_por_longitud_permitida(*(['79b10hqbvopa1xl1iquu'], [-2, -37, -9223372036854775808, -58543, 56, 127, -1000000, 127, -128, 1, 76676, -9223372036854775808, -84, 39, -40])), {'permitida': [], 'no_permitida': ['79b10hqbvopa1xl1iquu']})
        self.assertEqual(e.agrupar_por_longitud_permitida(*([], [-114, -32768, -2, 93279, -25994, 108, -9223372036854775808, -16557, -112, -85324, -123, 144, -2147483648, -17, 4652, 137, 32, -32768, -124, 120])), {'permitida': [], 'no_permitida': []})

    def test_agrupar_por_primeras_k_letras_ordenadas(self):
        self.assertEqual(e.agrupar_por_primeras_k_letras_ordenadas(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), {'': ['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-']})
        self.assertEqual(e.agrupar_por_primeras_k_letras_ordenadas(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), {'12456778_bbbcgghprrtxxzz': ['xzt6b5xc4bb7r_z7g2gh18rp'], '   ': ['   '], '-468_adfgglmmnvxx': ['gavxld8fmm4_g-nx6'], 'aa': ['aa'], '!#$%&()*+,./:;<>?@[]^_`{|}~': ['!@#$%^&*()_+{}[]|:;<>?,./~`']})
        self.assertEqual(e.agrupar_por_primeras_k_letras_ordenadas(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), {'\\': ['\\'], '-1469ceklllmopqttvwy': ['wlopc-1yt6m9e4vltlqk'], '000289_aeglstuvx': ['xtel2gsau00v89_0'], '-002344456789_bdfijknoqqsvvvwy': ['845vqjivq9w44nk_0y6s0fobd3-72v']})
        self.assertEqual(e.agrupar_por_primeras_k_letras_ordenadas(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), {'-04488_adghhikknppqquxyzz': ['px0kq_zhaud4k8n-zg4y8hqip'], '-012444_abbddefghjlppqqtuuvz': ['u2p4gqv_ez4t4d1qld-ujbfbpha0'], '26befffhijklloppqtuvvxz': ['qjfbihpl62tfoxzukelfpvv'], 'ááééííññóóúúüü': ['áéíóúñÁÉÍÓÚÑüÜ']})
        self.assertEqual(e.agrupar_por_primeras_k_letras_ordenadas(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), {'58p': ['58p'], '世你好界': ['你好世界'], '!#$%&()*+,./:;<>?@[]^_`{|}~': ['!@#$%^&*()_+{}[]|:;<>?,./~`'], '-1': ['-1'], '-589gjlmo': ['lm95g8o-j'], 'ghsu': ['gsuh'], ' ': [' '], 'auzz': ['azzu']})
        self.assertEqual(e.agrupar_por_primeras_k_letras_ordenadas(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), {'': [' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1']})

    def test_agrupar_por_ultimas_k_letras_ordenadas(self):
        self.assertEqual(e.agrupar_por_ultimas_k_letras_ordenadas(*(['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-'], -9223372036854775808)), {'': ['🚀⚡🧠', 'ar3ms7s25ip', 'ish36n39e3fe07l303ci094eya-']})
        self.assertEqual(e.agrupar_por_ultimas_k_letras_ordenadas(*(['xzt6b5xc4bb7r_z7g2gh18rp', '   ', 'gavxld8fmm4_g-nx6', 'aa', '!@#$%^&*()_+{}[]|:;<>?,./~`'], 45022)), {'12456778_bbbcgghprrtxxzz': ['xzt6b5xc4bb7r_z7g2gh18rp'], '   ': ['   '], '-468_adfgglmmnvxx': ['gavxld8fmm4_g-nx6'], 'aa': ['aa'], '!#$%&()*+,./:;<>?@[]^_`{|}~': ['!@#$%^&*()_+{}[]|:;<>?,./~`']})
        self.assertEqual(e.agrupar_por_ultimas_k_letras_ordenadas(*(['\\', 'wlopc-1yt6m9e4vltlqk', 'xtel2gsau00v89_0', '845vqjivq9w44nk_0y6s0fobd3-72v'], 71)), {'\\': ['\\'], '-1469ceklllmopqttvwy': ['wlopc-1yt6m9e4vltlqk'], '000289_aeglstuvx': ['xtel2gsau00v89_0'], '-002344456789_bdfijknoqqsvvvwy': ['845vqjivq9w44nk_0y6s0fobd3-72v']})
        self.assertEqual(e.agrupar_por_ultimas_k_letras_ordenadas(*(['px0kq_zhaud4k8n-zg4y8hqip', 'u2p4gqv_ez4t4d1qld-ujbfbpha0', 'qjfbihpl62tfoxzukelfpvv', 'áéíóúñÁÉÍÓÚÑüÜ'], 9223372036854775807)), {'-04488_adghhikknppqquxyzz': ['px0kq_zhaud4k8n-zg4y8hqip'], '-012444_abbddefghjlppqqtuuvz': ['u2p4gqv_ez4t4d1qld-ujbfbpha0'], '26befffhijklloppqtuvvxz': ['qjfbihpl62tfoxzukelfpvv'], 'ááééííññóóúúüü': ['áéíóúñÁÉÍÓÚÑüÜ']})
        self.assertEqual(e.agrupar_por_ultimas_k_letras_ordenadas(*(['58p', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-1', 'lm95g8o-j', 'gsuh', ' ', 'azzu'], 40477)), {'58p': ['58p'], '世你好界': ['你好世界'], '!#$%&()*+,./:;<>?@[]^_`{|}~': ['!@#$%^&*()_+{}[]|:;<>?,./~`'], '-1': ['-1'], '-589gjlmo': ['lm95g8o-j'], 'ghsu': ['gsuh'], ' ': [' '], 'auzz': ['azzu']})
        self.assertEqual(e.agrupar_por_ultimas_k_letras_ordenadas(*([' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1'], -145)), {'': [' ', '6nlt2fk29cdi87_e7ngu5l_vkp5o80x5', '\n', '你好世界', '!@#$%^&*()_+{}[]|:;<>?,./~`', '-w-0km2nkn-06cf1nnnoew_0q-q5_uz', 'p2lva2en6px92undjvbpm_w5swoxs5ni06ws', '-1']})

    def test_agrupar_por_letras_unicas_ordenadas(self):
        self.assertEqual(e.agrupar_por_letras_unicas_ordenadas(*([''],)), {'': ['']})
        self.assertEqual(e.agrupar_por_letras_unicas_ordenadas(*(['oyc1dfqib0laro9pq2'],)), {'abcdfilopqry': ['oyc1dfqib0laro9pq2']})
        self.assertEqual(e.agrupar_por_letras_unicas_ordenadas(*(['dukhokyfjj8qfh__hv_2pur3j8kt5-lf', 'kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i', ' ', 'k4cm7q26gh0ejs7b-8tf4wdxek', '\r\n'],)), {'dfhjklopqrtuvy': ['dukhokyfjj8qfh__hv_2pur3j8kt5-lf'], 'abcdefhijkmqrstvxyz': ['kb8ajv-q_fxbmb42ed1h31csqtri3zay3rq76i'], '': [' ', '\r\n'], 'bcdefghjkmqstwx': ['k4cm7q26gh0ejs7b-8tf4wdxek']})
        self.assertEqual(e.agrupar_por_letras_unicas_ordenadas(*(['x15frtuw9zab', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2', 'aba', '你好世界', 'ffocn5sikrwinicmsps_s_4tb_hiu0'],)), {'abfrtuwxz': ['x15frtuw9zab'], 'bdefgijlmnqrtuwy': ['m1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n'], 'abefghijlpqrswyz': ['pw00lif4yzrywqs3a3gb2ifyfser3jfeh'], '': ['2'], 'ab': ['aba'], '世你好界': ['你好世界'], 'bcfhikmnoprstuw': ['ffocn5sikrwinicmsps_s_4tb_hiu0']})
        self.assertEqual(e.agrupar_por_letras_unicas_ordenadas(*(['-1', '\x00', '🚀⚡🧠', '🚀⚡🧠', '0', 'igr9-9s6w0vbraftq3hmg5_q0z1q89e2ovaqjme', '1234567890', 'bvtl9646-zgvoshv6v6x74hfv9_ukpa5j_y9yrm7'],)), {'': ['-1', '\x00', '🚀⚡🧠', '🚀⚡🧠', '0', '1234567890'], 'abefghijmoqrstvwz': ['igr9-9s6w0vbraftq3hmg5_q0z1q89e2ovaqjme'], 'abfghjklmoprstuvxyz': ['bvtl9646-zgvoshv6v6x74hfv9_ukpa5j_y9yrm7']})
        self.assertEqual(e.agrupar_por_letras_unicas_ordenadas(*(['🚀⚡🧠', '\x00', 'u46rhiqr_diqcqmqqfmakxdcozdljnh__lg', "'", '"', 'ixkifyceukjcb7', '"', 'ib5owl', '\\', '6_7el93vbupfctvudlwfoqiwafvqg669d_oq4', 'áéíóúñÁÉÍÓÚÑüÜ', '71'],)), {'': ['🚀⚡🧠', '\x00', "'", '"', '"', '\\', '71'], 'acdfghijklmnoqruxz': ['u46rhiqr_diqcqmqqfmakxdcozdljnh__lg'], 'bcefijkuxy': ['ixkifyceukjcb7'], 'bilow': ['ib5owl'], 'abcdefgilopqtuvw': ['6_7el93vbupfctvudlwfoqiwafvqg669d_oq4'], 'áéíñóúü': ['áéíóúñÁÉÍÓÚÑüÜ']})

    def test_comun_mas_cercano_a_objetivo(self):
        self.assertEqual(e.comun_mas_cercano_a_objetivo(*([-82883, 32767, 4], [-67275], -43)), 0)
        self.assertEqual(e.comun_mas_cercano_a_objetivo(*([32767, -70, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870], [8, 24204, 71855, -32768, 141, -1000000, -128, 38, 24, 2, 1000000], 37280)), -128)
        self.assertEqual(e.comun_mas_cercano_a_objetivo(*([127, 1, 2154, -9406, -128, 2, 83, 76, 142, -48524, -32768, 45001, -106, -2213, 2248, 74210, -2147483648, 103, -94620, -129], [2, 2147483647, 146, 71046, 88713, -32768, 64679, 76, -1, 25935, -2147483648, 56, -65149, -32768, 114, 81204, 1000000, 74, 127, 36509, -52, -16206, -32768], 16722)), 127)
        self.assertEqual(e.comun_mas_cercano_a_objetivo(*([65629, -42856, -118, 2, 0, 62, 66, 91], [62476, 1, -130, -59, -96], True)), 0)
        self.assertEqual(e.comun_mas_cercano_a_objetivo(*([116, -128, 101], [2, -2147483648, -18031, -68355, -74, -150, 22, 127, 110, -130, 1000000, 0, 22, 61957, -128, -7989, -32768, 59552, -48, 24, 2147483647, 1000000, 54, 2147483647, 131, 1000000, 2147483647, 98463, 9223372036854775807, 37510, 71468, -6, 74, 137, -2], 39328)), -128)
        self.assertEqual(e.comun_mas_cercano_a_objetivo(*([27626, -32768, -44, -47535, -2147483648, 41, -2, -30231, -81, -78418, 36611], [78, 98838, 127, 89, -17, -32768, -32768, 137, -18404, 119, -6, -1, -98066, -2, -58, -73, -70153, 127, 6, 99887, -97, 85489, -9223372036854775808, 2, 32767], 16353)), -2)

    def test_cantidad_comunes_menores_que(self):
        self.assertEqual(e.cantidad_comunes_menores_que(*([-82883, 32767, 4], [-67275], -43)), 0)
        self.assertEqual(e.cantidad_comunes_menores_que(*([32767, -70, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870], [8, 24204, 71855, -32768, 141, -1000000, -128, 38, 24, 2, 1000000], 37280)), 1)
        self.assertEqual(e.cantidad_comunes_menores_que(*([127, 1, 2154, -9406, -128, 2, 83, 76, 142, -48524, -32768, 45001, -106, -2213, 2248, 74210, -2147483648, 103, -94620, -129], [2, 2147483647, 146, 71046, 88713, -32768, 64679, 76, -1, 25935, -2147483648, 56, -65149, -32768, 114, 81204, 1000000, 74, 127, 36509, -52, -16206, -32768], 16722)), 5)
        self.assertEqual(e.cantidad_comunes_menores_que(*([65629, -42856, -118, 2, 0, 62, 66, 91], [62476, 1, -130, -59, -96], True)), 0)
        self.assertEqual(e.cantidad_comunes_menores_que(*([116, -128, 101], [2, -2147483648, -18031, -68355, -74, -150, 22, 127, 110, -130, 1000000, 0, 22, 61957, -128, -7989, -32768, 59552, -48, 24, 2147483647, 1000000, 54, 2147483647, 131, 1000000, 2147483647, 98463, 9223372036854775807, 37510, 71468, -6, 74, 137, -2], 39328)), 1)
        self.assertEqual(e.cantidad_comunes_menores_que(*([27626, -32768, -44, -47535, -2147483648, 41, -2, -30231, -81, -78418, 36611], [78, 98838, 127, 89, -17, -32768, -32768, 137, -18404, 119, -6, -1, -98066, -2, -58, -73, -70153, 127, 6, 99887, -97, 85489, -9223372036854775808, 2, 32767], 16353)), 2)

    def test_minimo_comun_mayor_que(self):
        self.assertEqual(e.minimo_comun_mayor_que(*([-82883, 32767, 4], [-67275], -43)), 0)
        self.assertEqual(e.minimo_comun_mayor_que(*([32767, -70, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870], [8, 24204, 71855, -32768, 141, -1000000, -128, 38, 24, 2, 1000000], 37280)), 0)
        self.assertEqual(e.minimo_comun_mayor_que(*([127, 1, 2154, -9406, -128, 2, 83, 76, 142, -48524, -32768, 45001, -106, -2213, 2248, 74210, -2147483648, 103, -94620, -129], [2, 2147483647, 146, 71046, 88713, -32768, 64679, 76, -1, 25935, -2147483648, 56, -65149, -32768, 114, 81204, 1000000, 74, 127, 36509, -52, -16206, -32768], 16722)), 0)
        self.assertEqual(e.minimo_comun_mayor_que(*([65629, -42856, -118, 2, 0, 62, 66, 91], [62476, 1, -130, -59, -96], True)), 0)
        self.assertEqual(e.minimo_comun_mayor_que(*([116, -128, 101], [2, -2147483648, -18031, -68355, -74, -150, 22, 127, 110, -130, 1000000, 0, 22, 61957, -128, -7989, -32768, 59552, -48, 24, 2147483647, 1000000, 54, 2147483647, 131, 1000000, 2147483647, 98463, 9223372036854775807, 37510, 71468, -6, 74, 137, -2], 39328)), 0)
        self.assertEqual(e.minimo_comun_mayor_que(*([27626, -32768, -44, -47535, -2147483648, 41, -2, -30231, -81, -78418, 36611], [78, 98838, 127, 89, -17, -32768, -32768, 137, -18404, 119, -6, -1, -98066, -2, -58, -73, -70153, 127, 6, 99887, -97, 85489, -9223372036854775808, 2, 32767], 16353)), 0)

    def test_proporcion_comunes_sobre_union(self):
        self.assertEqual(e.proporcion_comunes_sobre_union(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), 0.06666666666666667)
        self.assertEqual(e.proporcion_comunes_sobre_union(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), 0.0)
        self.assertEqual(e.proporcion_comunes_sobre_union(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), 0.0)
        self.assertEqual(e.proporcion_comunes_sobre_union(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), 0.0)
        self.assertEqual(e.proporcion_comunes_sobre_union(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), 0.0)
        self.assertEqual(e.proporcion_comunes_sobre_union(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), 0.0)

    def test_menor_distancia_entre_valores(self):
        self.assertEqual(e.menor_distancia_entre_valores(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), 0)
        self.assertEqual(e.menor_distancia_entre_valores(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), 0)
        self.assertEqual(e.menor_distancia_entre_valores(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), 0)
        self.assertEqual(e.menor_distancia_entre_valores(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 667)
        self.assertEqual(e.menor_distancia_entre_valores(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 0)
        self.assertEqual(e.menor_distancia_entre_valores(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 4)

    def test_comunes_multiplos_de(self):
        self.assertEqual(e.comunes_multiplos_de(*([-82883, 32767, 4], [-67275], -43)), [])
        self.assertEqual(e.comunes_multiplos_de(*([32767, -70, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870], [8, 24204, 71855, -32768, 141, -1000000, -128, 38, 24, 2, 1000000], 37280)), [])
        self.assertEqual(e.comunes_multiplos_de(*([127, 1, 2154, -9406, -128, 2, 83, 76, 142, -48524, -32768, 45001, -106, -2213, 2248, 74210, -2147483648, 103, -94620, -129], [2, 2147483647, 146, 71046, 88713, -32768, 64679, 76, -1, 25935, -2147483648, 56, -65149, -32768, 114, 81204, 1000000, 74, 127, 36509, -52, -16206, -32768], 16722)), [])
        self.assertEqual(e.comunes_multiplos_de(*([65629, -42856, -118, 2, 0, 62, 66, 91], [62476, 1, -130, -59, -96], True)), [])
        self.assertEqual(e.comunes_multiplos_de(*([116, -128, 101], [2, -2147483648, -18031, -68355, -74, -150, 22, 127, 110, -130, 1000000, 0, 22, 61957, -128, -7989, -32768, 59552, -48, 24, 2147483647, 1000000, 54, 2147483647, 131, 1000000, 2147483647, 98463, 9223372036854775807, 37510, 71468, -6, 74, 137, -2], 39328)), [])
        self.assertEqual(e.comunes_multiplos_de(*([27626, -32768, -44, -47535, -2147483648, 41, -2, -30231, -81, -78418, 36611], [78, 98838, 127, 89, -17, -32768, -32768, 137, -18404, 119, -6, -1, -98066, -2, -58, -73, -70153, 127, 6, 99887, -97, 85489, -9223372036854775808, 2, 32767], 16353)), [])

    def test_comunes_que_empiezan_por(self):
        self.assertEqual(e.comunes_que_empiezan_por(*(['你好世界', 'aba', '58f7rymq__rp_-', '5mz', 'r', 'afcaz55swhd_', '\r\n', '5xjs_zl3aqnqo2m8', '   ', 'p55b1kl4rwd6syf', 'aba', 'aba', 'pyhm1erc9qkpva0leshehny5uilb5lcypl', 'yhit3g1jw38xs684h8', '-1', 'lpy88pc1zbuxyt', "'", '\r\n', '', 'scrvly5srs49m70-0sk1qld-b3kx1m-yctdw6h'], ['aa'], 'umotwx8uiuf')), [])
        self.assertEqual(e.comunes_que_empiezan_por(*([' '], ['🚀⚡🧠', 'qbrs2dr4jp_x', '你好世界', '9gphvicsj13', 'x6luut8draoqqlt0'], 'aa')), [])
        self.assertEqual(e.comunes_que_empiezan_por(*(['0', "'"], [], '8019cdcq9tl54080k35ia5rt96cfye2bnz9rxm')), [])
        self.assertEqual(e.comunes_que_empiezan_por(*(['\t', "'", '-vta074v74ux', 'pfrt_7atry65ircj', 'fzw5t_fevoucdopbdxliri6v50ru-jm_1tva439', '0', '9paarwb_2o44pft2toqht-iccejtgkpcxy7chopd', '"', '', 'aa', 'ox42a370i4khdcevdxsjylrqjmrqsu7d2tu6'], ['5us7'], '1xlkbdf2kf9pbt')), [])
        self.assertEqual(e.comunes_que_empiezan_por(*(['d9mfkkln8sdsgr6c', 'njnbq7zwtmsf89s_9ukvbawlbm9', '你好世界', '\t', 'jz706ba4w-_ir', 'dh', '!@#$%^&*()_+{}[]|:;<>?,./~`', '6jxksp5gk6v66mckhazu9f84k'], ['   '], '\x00')), [])

    def test_union_ordenada_por_longitud(self):
        self.assertEqual(e.union_ordenada_por_longitud(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), ['', '\n', '"', '\\', '   ', '9wg', 'aba', '🚀⚡🧠', '1234567890', 'v3cu8t05bu7w', 'dyr3vrl34w_5m3dy', '3bv83uwrawe2878kyy0abiltpf-', '2wc-s0gue44lm0mhlquasznpy66s', 'jpv27fijy12bv4pk-kljyat5dzq9', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'])
        self.assertEqual(e.union_ordenada_por_longitud(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), ['\t', '\n', ' ', 'aa', 'xf4', '🚀⚡🧠', '66wia_5c61', 'áéíóúñÁÉÍÓÚÑüÜ', 'k9kkai8_-3xt0l4', '-5htk0ylf7dxiyrpfvpr', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q'])
        self.assertEqual(e.union_ordenada_por_longitud(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), ['0', '2', 'b', '   ', 'vz2qqz_p5go1u79', 'bc24wfvi-7-6i1l0f', '7sklcp1n1f51ge9fyz6u', 'c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n'])
        self.assertEqual(e.union_ordenada_por_longitud(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), ['\t', "'", '0', 'aa', 'aba', '🚀⚡🧠', 'lfe4_rou', '_12j8_8iga', '2v7vq84agaw', 'l3t2f_g-8pnmfjf9mcles', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo'])
        self.assertEqual(e.union_ordenada_por_longitud(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), ['', ' ', '\r\n', 'v-', 'm7_', 'w32lbh7j4va55m210t', 'fnwkkur8-xx_u0ne1ir4', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', 'kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918'])
        self.assertEqual(e.union_ordenada_por_longitud(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), ['\r\n', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw'])

    def test_valores_absolutos_comunes(self):
        self.assertEqual(e.valores_absolutos_comunes(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [1, 2])
        self.assertEqual(e.valores_absolutos_comunes(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [0, 9223372036854775808])
        self.assertEqual(e.valores_absolutos_comunes(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [2, 127, 32768])
        self.assertEqual(e.valores_absolutos_comunes(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [])
        self.assertEqual(e.valores_absolutos_comunes(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [46, 9223372036854775807])
        self.assertEqual(e.valores_absolutos_comunes(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [])

    def test_comunes_tras_normalizar_texto(self):
        self.assertEqual(e.comunes_tras_normalizar_texto(*(['"', 'aba', 'dyr3vrl34w_5m3dy', '2wc-s0gue44lm0mhlquasznpy66s', '🚀⚡🧠', '1234567890', '\n', '   ', 'fugqg27bm4qlg6x44uiu4yzelsh-ungbx-3'], ['\\', 'v3cu8t05bu7w', '', '3bv83uwrawe2878kyy0abiltpf-', 'aba', 'jpv27fijy12bv4pk-kljyat5dzq9', '9wg'])), ['', 'aba'])
        self.assertEqual(e.comunes_tras_normalizar_texto(*(['\n', '-5htk0ylf7dxiyrpfvpr', ' ', '\t', 'wtc8r1auf6vzbb9koq08z-r4un2t2_ef0h96_q', 'xf4', '🚀⚡🧠', 'áéíóúñÁÉÍÓÚÑüÜ'], ['66wia_5c61', 'k9kkai8_-3xt0l4', 'af8w1sqhouj40ndas8rq4sfm9lon3f8ltbf3x_', 'aa'])), [])
        self.assertEqual(e.comunes_tras_normalizar_texto(*(['c2hpnoh_5f560r-9sxwiw8nz6qgzdyy', 'bc24wfvi-7-6i1l0f', '0', 'vz2qqz_p5go1u79'], ['   ', '7sklcp1n1f51ge9fyz6u', '   ', 'b', 'm1r9tfyf9r4_5bbyewdm4liy42fqnwgujbjn1f4n', 'pw00lif4yzrywqs3a3gb2ifyfser3jfeh', '2'])), [])
        self.assertEqual(e.comunes_tras_normalizar_texto(*(['0', 'x2982v5w_19jhhx1un0q3pcwj0wlopc-1yt6m', 'lfe4_rou', 'vyfsv2g13rgn95url845vqjivq9w44nk_0y6s0fo', '\t', 'aa', '2v7vq84agaw', '_12j8_8iga', 'l3t2f_g-8pnmfjf9mcles', '🚀⚡🧠', 'aba', "'"], [])), [])
        self.assertEqual(e.comunes_tras_normalizar_texto(*(['v-', '\r\n', '', '5i_n560wnvf0w5g2crghbz', 'rlhccrg7zlo-txsidkx2p6z', ' ', 'wp_f0060innoj5kxeaqnte0tyto5gqhkv4h918', 'fnwkkur8-xx_u0ne1ir4', 'w32lbh7j4va55m210t'], ['kiu-m1wr27pcfpgp_wxtw85fqlcu-hfwuj7r', 'm7_'])), [])
        self.assertEqual(e.comunes_tras_normalizar_texto(*([], ['eilyt8apjlh-ohtvwsm02ihj9et9neu5qzadur', 'cnkvsm0ef467espspmfrimtx8bwl89x951j-v', 'n86nvei', 'jb3seylu_tl5y4rop69-4ljoshfgftpy', 'p070j_y9l_-l1o0xaqkwmarog5g-ql9m858fz_', '8a3hwg4wzpmi3afpjo3gq_sqgow775hmrukz_gw', '\r\n', '3223eq9r26q1ze56rmcgl0wdssi2ea2lex'])), [])

    def test_union_con_comunes_al_inicio(self):
        self.assertEqual(e.union_con_comunes_al_inicio(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [-2, -1, -2147483648, -1000000, -34976, -32768, -104, -98, 2, 16, 67, 14666, 21844, 38386, 68296, 1000000, 2147483647, -30910, -23208, -132, 85157])
        self.assertEqual(e.union_con_comunes_al_inicio(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [-9223372036854775808, 0, -2147483648, -73828, -71773, -45503, -32768, -150, -128, -126, -82, -10, 79, 85, 110, 127, 149, 20692, 59794, 67297, 1000000, 9223372036854775807, -60989, -2596, -116, -43, 109, 31696])
        self.assertEqual(e.union_con_comunes_al_inicio(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-32768, -2, 127, -9223372036854775808, -80849, -78029, -72940, -49712, -21466, -2071, -110, -1, 0, 1, 11, 38, 64, 107, 5963, 32767, 94366, 9223372036854775807, -1000000, -58573, -14547, -134, -95, -65, -50, -27, 47, 121, 149, 511, 43404, 1000000])
        self.assertEqual(e.union_con_comunes_al_inicio(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840, -2147483648, -36964, -131, -128, -101, -100, -90, -15, -14, -8, -4, 1, 2, 13, 47, 59, 87, 121, 41865, 49870, 50173, 67698, 69598, 85669, 92462, 1000000, 2147483647, 9223372036854775807])
        self.assertEqual(e.union_con_comunes_al_inicio(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [9223372036854775807, -2147483648, -1000000, -32768, -136, -128, -119, -73, -46, -45, 0, 1, 10, 13, 31, 43, 57, 59, 63, 64, 102, 112, 144, 150, 6917, 11697, 74793, 2147483647, -91277, -2, 46, 100, 25567])
        self.assertEqual(e.union_con_comunes_al_inicio(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-24834, -11386, -131, -114, -93, 0, 13, 34, 40, 73, 128, 147, 17638, 23934, 1000000, -2147483648, -127, 91159])

    def test_comunes_que_aparecen_en_texto(self):
        self.assertEqual(e.comunes_que_aparecen_en_texto(*(['你好世界', 'aba', '58f7rymq__rp_-', '5mz', 'r', 'afcaz55swhd_', '\r\n', '5xjs_zl3aqnqo2m8', '   ', 'p55b1kl4rwd6syf', 'aba', 'aba', 'pyhm1erc9qkpva0leshehny5uilb5lcypl', 'yhit3g1jw38xs684h8', '-1', 'lpy88pc1zbuxyt', "'", '\r\n', '', 'scrvly5srs49m70-0sk1qld-b3kx1m-yctdw6h'], ['aa'], 'umotwx8uiuf')), [])
        self.assertEqual(e.comunes_que_aparecen_en_texto(*([' '], ['🚀⚡🧠', 'qbrs2dr4jp_x', '你好世界', '9gphvicsj13', 'x6luut8draoqqlt0'], 'aa')), [])
        self.assertEqual(e.comunes_que_aparecen_en_texto(*(['0', "'"], [], '8019cdcq9tl54080k35ia5rt96cfye2bnz9rxm')), [])
        self.assertEqual(e.comunes_que_aparecen_en_texto(*(['\t', "'", '-vta074v74ux', 'pfrt_7atry65ircj', 'fzw5t_fevoucdopbdxliri6v50ru-jm_1tva439', '0', '9paarwb_2o44pft2toqht-iccejtgkpcxy7chopd', '"', '', 'aa', 'ox42a370i4khdcevdxsjylrqjmrqsu7d2tu6'], ['5us7'], '1xlkbdf2kf9pbt')), [])
        self.assertEqual(e.comunes_que_aparecen_en_texto(*(['d9mfkkln8sdsgr6c', 'njnbq7zwtmsf89s_9ukvbawlbm9', '你好世界', '\t', 'jz706ba4w-_ir', 'dh', '!@#$%^&*()_+{}[]|:;<>?,./~`', '6jxksp5gk6v66mckhazu9f84k'], ['   '], '\x00')), [])

    def test_amplitud_de_los_comunes(self):
        self.assertEqual(e.amplitud_de_los_comunes(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), 1)
        self.assertEqual(e.amplitud_de_los_comunes(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), 9223372036854775808)
        self.assertEqual(e.amplitud_de_los_comunes(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), 32895)
        self.assertEqual(e.amplitud_de_los_comunes(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), 0)
        self.assertEqual(e.amplitud_de_los_comunes(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), 0)
        self.assertEqual(e.amplitud_de_los_comunes(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), 0)

