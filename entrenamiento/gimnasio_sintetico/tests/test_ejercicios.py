"""Contrato del gimnasio sintético: resultados de la versión rápida original."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ejercicios as e  # noqa: E402


class TestSintetico(unittest.TestCase):
    def test_contar_vocales_set_a_lista(self):
        self.assertEqual(e.contar_vocales_set_a_lista(*([-147],)), 0)
        self.assertEqual(e.contar_vocales_set_a_lista(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 2)
        self.assertEqual(e.contar_vocales_set_a_lista(*('\x00',)), 0)
        self.assertEqual(e.contar_vocales_set_a_lista(*('_flbk4gf',)), 0)
        self.assertEqual(e.contar_vocales_set_a_lista(*([1000000],)), 0)
        self.assertEqual(e.contar_vocales_set_a_lista(*('swrb97wg1tqk3p39d5o5jhe',)), 2)

    def test_contar_vocales_meter_invariante(self):
        self.assertEqual(e.contar_vocales_meter_invariante(*([-147],)), 0)
        self.assertEqual(e.contar_vocales_meter_invariante(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 2)
        self.assertEqual(e.contar_vocales_meter_invariante(*('\x00',)), 0)
        self.assertEqual(e.contar_vocales_meter_invariante(*('_flbk4gf',)), 0)
        self.assertEqual(e.contar_vocales_meter_invariante(*([1000000],)), 0)
        self.assertEqual(e.contar_vocales_meter_invariante(*('swrb97wg1tqk3p39d5o5jhe',)), 2)

    def test_contar_vocales_set_a_lista_meter_invariante(self):
        self.assertEqual(e.contar_vocales_set_a_lista_meter_invariante(*([-147],)), 0)
        self.assertEqual(e.contar_vocales_set_a_lista_meter_invariante(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 2)
        self.assertEqual(e.contar_vocales_set_a_lista_meter_invariante(*('\x00',)), 0)
        self.assertEqual(e.contar_vocales_set_a_lista_meter_invariante(*('_flbk4gf',)), 0)
        self.assertEqual(e.contar_vocales_set_a_lista_meter_invariante(*([1000000],)), 0)
        self.assertEqual(e.contar_vocales_set_a_lista_meter_invariante(*('swrb97wg1tqk3p39d5o5jhe',)), 2)

    def test_deduplicar_set_a_lista(self):
        self.assertEqual(e.deduplicar_set_a_lista(*([-147],)), [-147])
        self.assertEqual(e.deduplicar_set_a_lista(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000])
        self.assertEqual(e.deduplicar_set_a_lista(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, -128, 86516, 57, -54, 88])
        self.assertEqual(e.deduplicar_set_a_lista(*([-79037],)), [-79037])
        self.assertEqual(e.deduplicar_set_a_lista(*([49383],)), [49383])
        self.assertEqual(e.deduplicar_set_a_lista(*([85629],)), [85629])

    def test_diferencia_set_a_lista(self):
        self.assertEqual(e.diferencia_set_a_lista(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, 1000000, -32768, -34976, -98, 16, 67])
        self.assertEqual(e.diferencia_set_a_lista(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692])
        self.assertEqual(e.diferencia_set_a_lista(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, 1, -21466, 0, 1, -110, 32767, -78029, -2071, 64, 1, -80849, 9223372036854775807, -1])
        self.assertEqual(e.diferencia_set_a_lista(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840])
        self.assertEqual(e.diferencia_set_a_lista(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 57, -2147483648, 144])
        self.assertEqual(e.diferencia_set_a_lista(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834])

    def test_diferencia_meter_invariante(self):
        self.assertEqual(e.diferencia_meter_invariante(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, 1000000, -32768, -34976, -98, 16, 67])
        self.assertEqual(e.diferencia_meter_invariante(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692])
        self.assertEqual(e.diferencia_meter_invariante(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, 1, -21466, 0, 1, -110, 32767, -78029, -2071, 64, 1, -80849, 9223372036854775807, -1])
        self.assertEqual(e.diferencia_meter_invariante(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840])
        self.assertEqual(e.diferencia_meter_invariante(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 57, -2147483648, 144])
        self.assertEqual(e.diferencia_meter_invariante(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834])

    def test_diferencia_set_a_lista_meter_invariante(self):
        self.assertEqual(e.diferencia_set_a_lista_meter_invariante(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, 1000000, -32768, -34976, -98, 16, 67])
        self.assertEqual(e.diferencia_set_a_lista_meter_invariante(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692])
        self.assertEqual(e.diferencia_set_a_lista_meter_invariante(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, 1, -21466, 0, 1, -110, 32767, -78029, -2071, 64, 1, -80849, 9223372036854775807, -1])
        self.assertEqual(e.diferencia_set_a_lista_meter_invariante(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840])
        self.assertEqual(e.diferencia_set_a_lista_meter_invariante(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 57, -2147483648, 144])
        self.assertEqual(e.diferencia_set_a_lista_meter_invariante(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834])

    def test_diferencia_simetrica_set_a_lista(self):
        self.assertEqual(e.diferencia_simetrica_set_a_lista(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, 1000000, -32768, -34976, -98, 16, 67, -23208, -30910, 85157, -132])
        self.assertEqual(e.diferencia_simetrica_set_a_lista(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -2147483648, -32768, 67297, 85, -126, -71773, 9223372036854775807, -10, 20692, -116, -60989, 31696, -2596, 109, -43])
        self.assertEqual(e.diferencia_simetrica_set_a_lista(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, 1, -21466, 0, -110, 32767, -78029, -2071, 64, -80849, 9223372036854775807, -1, 121, 149, 511, -50, 43404, -58573, -95, 1000000, -134, -27, -65, -1000000, 47, -14547])
        self.assertEqual(e.diferencia_simetrica_set_a_lista(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840, 85669, 9223372036854775807, -128, 47, 59, -4, -2147483648, 49870, 50173, 67698, -90, -101, 13, 41865, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])
        self.assertEqual(e.diferencia_simetrica_set_a_lista(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -46, -45, 2147483647, 57, -2147483648, 144, -2, 100, 25567, -91277, 46])
        self.assertEqual(e.diferencia_simetrica_set_a_lista(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834, -2147483648, -127, 91159])

    def test_diferencia_simetrica_meter_invariante(self):
        self.assertEqual(e.diferencia_simetrica_meter_invariante(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, 1000000, -32768, -34976, -98, 16, 67, -23208, -30910, 85157, -132])
        self.assertEqual(e.diferencia_simetrica_meter_invariante(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -2147483648, -32768, 67297, 85, -126, -71773, 9223372036854775807, -10, 20692, -116, -60989, 31696, -2596, 109, -43])
        self.assertEqual(e.diferencia_simetrica_meter_invariante(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, 1, -21466, 0, -110, 32767, -78029, -2071, 64, -80849, 9223372036854775807, -1, 121, 149, 511, -50, 43404, -58573, -95, 1000000, -134, -27, -65, -1000000, 47, -14547])
        self.assertEqual(e.diferencia_simetrica_meter_invariante(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840, 85669, 9223372036854775807, -128, 47, 59, -4, -2147483648, 49870, 50173, 67698, -90, -101, 13, 41865, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])
        self.assertEqual(e.diferencia_simetrica_meter_invariante(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -46, -45, 2147483647, 57, -2147483648, 144, -2, 100, 25567, -91277, 46])
        self.assertEqual(e.diferencia_simetrica_meter_invariante(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834, -2147483648, -127, 91159])

    def test_diferencia_simetrica_set_a_lista_meter_invariante(self):
        self.assertEqual(e.diferencia_simetrica_set_a_lista_meter_invariante(*([38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, -1, 1000000, -32768, -34976, -98, -2, 16, 67], [-23208, -30910, -1, 85157, -132, -2])), [38386, -2147483648, 2, -104, 68296, 21844, 14666, -1000000, 2147483647, 1000000, -32768, -34976, -98, 16, 67, -23208, -30910, 85157, -132])
        self.assertEqual(e.diferencia_simetrica_set_a_lista_meter_invariante(*([127, -73828, 0, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -9223372036854775808, -2147483648, -32768, 67297, 85, -126, -2147483648, -71773, 9223372036854775807, -10, 20692], [-116, -60989, 31696, -2596, 0, 109, -9223372036854775808, -9223372036854775808, -43])), [127, -73828, 79, -128, 149, 59794, -82, 1000000, -150, 110, -45503, -2147483648, -32768, 67297, 85, -126, -71773, 9223372036854775807, -10, 20692, -116, -60989, 31696, -2596, 109, -43])
        self.assertEqual(e.diferencia_simetrica_set_a_lista_meter_invariante(*([-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, -32768, 1, -21466, 0, 1, -110, 32767, -78029, 127, -2071, 64, 1, -80849, 9223372036854775807, -2, -1], [-2, 121, 149, 511, -50, 127, 43404, -58573, -95, -32768, 1000000, -134, -27, -65, -1000000, 47, -14547])), [-49712, 94366, -9223372036854775808, 11, 38, 5963, -72940, 107, 1, -21466, 0, -110, 32767, -78029, -2071, 64, -80849, 9223372036854775807, -1, 121, 149, 511, -50, 43404, -58573, -95, 1000000, -134, -27, -65, -1000000, 47, -14547])
        self.assertEqual(e.diferencia_simetrica_set_a_lista_meter_invariante(*([50840], [85669, 9223372036854775807, -128, 47, 59, -4, 9223372036854775807, -2147483648, -2147483648, 49870, 50173, 67698, -90, -128, -101, 13, 41865, 9223372036854775807, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])), [50840, 85669, 9223372036854775807, -128, 47, 59, -4, -2147483648, 49870, 50173, 67698, -90, -101, 13, 41865, -14, -100, 1000000, 87, -15, 2147483647, -36964, 1, 2, 121, -131, 69598, 92462, -8])
        self.assertEqual(e.diferencia_simetrica_set_a_lista_meter_invariante(*([6917, 43, -136, 0, -32768, 64, 1, 102, 0, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -128, -46, -45, 2147483647, 9223372036854775807, 57, -2147483648, 144], [-2, 100, 25567, -91277, 9223372036854775807, 46])), [6917, 43, -136, 0, -32768, 64, 1, 102, 11697, 13, 10, 59, 31, -1000000, 74793, -128, 112, -119, 150, 63, -73, -46, -45, 2147483647, 57, -2147483648, 144, -2, 100, 25567, -91277, 46])
        self.assertEqual(e.diferencia_simetrica_set_a_lista_meter_invariante(*([-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834], [-2147483648, -127, 91159])), [-11386, 23934, 17638, -131, 0, 73, 1000000, -114, 34, 128, 13, 147, 40, -93, -24834, -2147483648, -127, 91159])

    def test_frecuencias_get_a_busqueda(self):
        self.assertEqual(e.frecuencias_get_a_busqueda(*([-147],)), {-147: 1})
        self.assertEqual(e.frecuencias_get_a_busqueda(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), {-32768: 1, 44: 1, -124: 1, -9223372036854775808: 2, -2: 2, 24: 1, -2147483648: 2, -36554: 1, -135: 1, -6518: 1, 62: 1, 2147483647: 2, -78: 1, -83: 1, -20: 1, -125: 1, 57253: 1, 40: 1, -128: 1, -38614: 1, -1000000: 1})
        self.assertEqual(e.frecuencias_get_a_busqueda(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), {39: 1, 14: 1, 1000000: 1, 86684: 1, -60: 1, -64: 1, 42490: 1, -28: 1, -2: 1, 90561: 1, 9223372036854775807: 2, 59: 1, 150: 1, 95: 1, 40: 1, 120: 1, 52060: 1, -9223372036854775808: 1, -101: 1, -83: 1, -32918: 1, -128: 1, 86516: 1, 57: 1, -54: 1, 88: 1})
        self.assertEqual(e.frecuencias_get_a_busqueda(*([-79037],)), {-79037: 1})
        self.assertEqual(e.frecuencias_get_a_busqueda(*([49383],)), {49383: 1})
        self.assertEqual(e.frecuencias_get_a_busqueda(*([85629],)), {85629: 1})

    def test_hay_tramo_suma_cero_set_a_lista(self):
        self.assertEqual(e.hay_tramo_suma_cero_set_a_lista(*([-147],)), False)
        self.assertEqual(e.hay_tramo_suma_cero_set_a_lista(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), False)
        self.assertEqual(e.hay_tramo_suma_cero_set_a_lista(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), False)
        self.assertEqual(e.hay_tramo_suma_cero_set_a_lista(*([-79037],)), False)
        self.assertEqual(e.hay_tramo_suma_cero_set_a_lista(*([49383],)), False)
        self.assertEqual(e.hay_tramo_suma_cero_set_a_lista(*([85629],)), False)

    def test_letras_mas_comunes_meter_invariante(self):
        self.assertEqual(e.letras_mas_comunes_meter_invariante(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'c')
        self.assertEqual(e.letras_mas_comunes_meter_invariante(*('\x00',)), '')
        self.assertEqual(e.letras_mas_comunes_meter_invariante(*('_flbk4gf',)), 'f')
        self.assertEqual(e.letras_mas_comunes_meter_invariante(*('swrb97wg1tqk3p39d5o5jhe',)), 'w')
        self.assertEqual(e.letras_mas_comunes_meter_invariante(*("'",)), '')
        self.assertEqual(e.letras_mas_comunes_meter_invariante(*('lrw60_dh7ri49h7q_hcnf',)), 'h')

    def test_letras_mas_comunes_set_a_lista_meter_invariante(self):
        self.assertEqual(e.letras_mas_comunes_set_a_lista_meter_invariante(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 'c')
        self.assertEqual(e.letras_mas_comunes_set_a_lista_meter_invariante(*('\x00',)), '')
        self.assertEqual(e.letras_mas_comunes_set_a_lista_meter_invariante(*('_flbk4gf',)), 'f')
        self.assertEqual(e.letras_mas_comunes_set_a_lista_meter_invariante(*('swrb97wg1tqk3p39d5o5jhe',)), 'w')
        self.assertEqual(e.letras_mas_comunes_set_a_lista_meter_invariante(*("'",)), '')
        self.assertEqual(e.letras_mas_comunes_set_a_lista_meter_invariante(*('lrw60_dh7ri49h7q_hcnf',)), 'h')

    def test_mayoritario_meter_invariante(self):
        self.assertEqual(e.mayoritario_meter_invariante(*([-147],)), -147)
        self.assertEqual(e.mayoritario_meter_invariante(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), None)
        self.assertEqual(e.mayoritario_meter_invariante(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), None)
        self.assertEqual(e.mayoritario_meter_invariante(*([-79037],)), -79037)
        self.assertEqual(e.mayoritario_meter_invariante(*([49383],)), 49383)
        self.assertEqual(e.mayoritario_meter_invariante(*([85629],)), 85629)

    def test_ordenar_por_frecuencia_meter_invariante(self):
        self.assertEqual(e.ordenar_por_frecuencia_meter_invariante(*([-147],)), [-147])
        self.assertEqual(e.ordenar_por_frecuencia_meter_invariante(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2, -2147483648, 2147483647, -32768, 44, -124, 24, -36554, -135, -6518, 62, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000])
        self.assertEqual(e.ordenar_por_frecuencia_meter_invariante(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [9223372036854775807, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, -128, 86516, 57, -54, 88])
        self.assertEqual(e.ordenar_por_frecuencia_meter_invariante(*([-79037],)), [-79037])
        self.assertEqual(e.ordenar_por_frecuencia_meter_invariante(*([49383],)), [49383])
        self.assertEqual(e.ordenar_por_frecuencia_meter_invariante(*([85629],)), [85629])

    def test_ordenar_por_frecuencia_set_a_lista_meter_invariante(self):
        self.assertEqual(e.ordenar_por_frecuencia_set_a_lista_meter_invariante(*([-147],)), [-147])
        self.assertEqual(e.ordenar_por_frecuencia_set_a_lista_meter_invariante(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-9223372036854775808, -2, -2147483648, 2147483647, -32768, 44, -124, 24, -36554, -135, -6518, 62, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000])
        self.assertEqual(e.ordenar_por_frecuencia_set_a_lista_meter_invariante(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [9223372036854775807, 39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, -128, 86516, 57, -54, 88])
        self.assertEqual(e.ordenar_por_frecuencia_set_a_lista_meter_invariante(*([-79037],)), [-79037])
        self.assertEqual(e.ordenar_por_frecuencia_set_a_lista_meter_invariante(*([49383],)), [49383])
        self.assertEqual(e.ordenar_por_frecuencia_set_a_lista_meter_invariante(*([85629],)), [85629])

    def test_pares_que_suman_cero_get_a_busqueda(self):
        self.assertEqual(e.pares_que_suman_cero_get_a_busqueda(*([-147],)), 0)
        self.assertEqual(e.pares_que_suman_cero_get_a_busqueda(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 0)
        self.assertEqual(e.pares_que_suman_cero_get_a_busqueda(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 0)
        self.assertEqual(e.pares_que_suman_cero_get_a_busqueda(*([-79037],)), 0)
        self.assertEqual(e.pares_que_suman_cero_get_a_busqueda(*([49383],)), 0)
        self.assertEqual(e.pares_que_suman_cero_get_a_busqueda(*([85629],)), 0)

    def test_posiciones_por_caracter_set_a_lista(self):
        self.assertEqual(e.posiciones_por_caracter_set_a_lista(*([-147],)), {-147: [0]})
        self.assertEqual(e.posiciones_por_caracter_set_a_lista(*('\x00',)), {'\x00': [0]})
        self.assertEqual(e.posiciones_por_caracter_set_a_lista(*('_flbk4gf',)), {'_': [0], 'f': [1, 7], 'l': [2], 'b': [3], 'k': [4], '4': [5], 'g': [6]})
        self.assertEqual(e.posiciones_por_caracter_set_a_lista(*([1000000],)), {1000000: [0]})
        self.assertEqual(e.posiciones_por_caracter_set_a_lista(*('swrb97wg1tqk3p39d5o5jhe',)), {'s': [0], 'w': [1, 6], 'r': [2], 'b': [3], '9': [4, 15], '7': [5], 'g': [7], '1': [8], 't': [9], 'q': [10], 'k': [11], '3': [12, 14], 'p': [13], 'd': [16], '5': [17, 19], 'o': [18], 'j': [20], 'h': [21], 'e': [22]})
        self.assertEqual(e.posiciones_por_caracter_set_a_lista(*([52152],)), {52152: [0]})

    def test_primer_repetido_set_a_lista(self):
        self.assertEqual(e.primer_repetido_set_a_lista(*([-147],)), None)
        self.assertEqual(e.primer_repetido_set_a_lista(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -2147483648)
        self.assertEqual(e.primer_repetido_set_a_lista(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 9223372036854775807)
        self.assertEqual(e.primer_repetido_set_a_lista(*([-79037],)), None)
        self.assertEqual(e.primer_repetido_set_a_lista(*([49383],)), None)
        self.assertEqual(e.primer_repetido_set_a_lista(*([85629],)), None)

    def test_primer_unico_counter_a_count(self):
        self.assertEqual(e.primer_unico_counter_a_count(*([-147],)), 0)
        self.assertEqual(e.primer_unico_counter_a_count(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 3)
        self.assertEqual(e.primer_unico_counter_a_count(*('\x00',)), 0)
        self.assertEqual(e.primer_unico_counter_a_count(*('_flbk4gf',)), 0)
        self.assertEqual(e.primer_unico_counter_a_count(*([1000000],)), 0)
        self.assertEqual(e.primer_unico_counter_a_count(*('swrb97wg1tqk3p39d5o5jhe',)), 0)

    def test_primer_unico_meter_invariante(self):
        self.assertEqual(e.primer_unico_meter_invariante(*([-147],)), 0)
        self.assertEqual(e.primer_unico_meter_invariante(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 3)
        self.assertEqual(e.primer_unico_meter_invariante(*('\x00',)), 0)
        self.assertEqual(e.primer_unico_meter_invariante(*('_flbk4gf',)), 0)
        self.assertEqual(e.primer_unico_meter_invariante(*([1000000],)), 0)
        self.assertEqual(e.primer_unico_meter_invariante(*('swrb97wg1tqk3p39d5o5jhe',)), 0)

    def test_primer_unico_counter_a_count_meter_invariante(self):
        self.assertEqual(e.primer_unico_counter_a_count_meter_invariante(*([-147],)), 0)
        self.assertEqual(e.primer_unico_counter_a_count_meter_invariante(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 3)
        self.assertEqual(e.primer_unico_counter_a_count_meter_invariante(*('\x00',)), 0)
        self.assertEqual(e.primer_unico_counter_a_count_meter_invariante(*('_flbk4gf',)), 0)
        self.assertEqual(e.primer_unico_counter_a_count_meter_invariante(*([1000000],)), 0)
        self.assertEqual(e.primer_unico_counter_a_count_meter_invariante(*('swrb97wg1tqk3p39d5o5jhe',)), 0)

    def test_primeros_unicos_get_a_busqueda(self):
        self.assertEqual(e.primeros_unicos_get_a_busqueda(*([-147],)), [-147])
        self.assertEqual(e.primeros_unicos_get_a_busqueda(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), [-32768, 44, -124, 24, -36554, -135, -6518, 62, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000])
        self.assertEqual(e.primeros_unicos_get_a_busqueda(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), [39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, -128, 86516, 57, -54, 88])
        self.assertEqual(e.primeros_unicos_get_a_busqueda(*([-79037],)), [-79037])
        self.assertEqual(e.primeros_unicos_get_a_busqueda(*([49383],)), [49383])
        self.assertEqual(e.primeros_unicos_get_a_busqueda(*([85629],)), [85629])

    def test_repetidos_distintos_set_a_lista(self):
        self.assertEqual(e.repetidos_distintos_set_a_lista(*([-147],)), 0)
        self.assertEqual(e.repetidos_distintos_set_a_lista(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.repetidos_distintos_set_a_lista(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.repetidos_distintos_set_a_lista(*([-79037],)), 0)
        self.assertEqual(e.repetidos_distintos_set_a_lista(*([49383],)), 0)
        self.assertEqual(e.repetidos_distintos_set_a_lista(*([85629],)), 0)

    def test_repetidos_distintos_meter_invariante(self):
        self.assertEqual(e.repetidos_distintos_meter_invariante(*([-147],)), 0)
        self.assertEqual(e.repetidos_distintos_meter_invariante(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.repetidos_distintos_meter_invariante(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.repetidos_distintos_meter_invariante(*([-79037],)), 0)
        self.assertEqual(e.repetidos_distintos_meter_invariante(*([49383],)), 0)
        self.assertEqual(e.repetidos_distintos_meter_invariante(*([85629],)), 0)

    def test_repetidos_distintos_set_a_lista_meter_invariante(self):
        self.assertEqual(e.repetidos_distintos_set_a_lista_meter_invariante(*([-147],)), 0)
        self.assertEqual(e.repetidos_distintos_set_a_lista_meter_invariante(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), 4)
        self.assertEqual(e.repetidos_distintos_set_a_lista_meter_invariante(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), 1)
        self.assertEqual(e.repetidos_distintos_set_a_lista_meter_invariante(*([-79037],)), 0)
        self.assertEqual(e.repetidos_distintos_set_a_lista_meter_invariante(*([49383],)), 0)
        self.assertEqual(e.repetidos_distintos_set_a_lista_meter_invariante(*([85629],)), 0)

    def test_suma_de_unicos_meter_invariante(self):
        self.assertEqual(e.suma_de_unicos_meter_invariante(*([-147],)), -147)
        self.assertEqual(e.suma_de_unicos_meter_invariante(*([-32768, 44, -124, -9223372036854775808, -2, 24, -2147483648, -36554, -135, -6518, 62, -2147483648, -9223372036854775808, 2147483647, -78, -83, -20, -125, 57253, 40, -128, -38614, -1000000, -2, 2147483647],)), -1057724)
        self.assertEqual(e.suma_de_unicos_meter_invariante(*([39, 14, 1000000, 86684, -60, -64, 42490, -28, -2, 90561, 9223372036854775807, 59, 150, 95, 40, 120, 52060, -9223372036854775808, -101, -83, -32918, 9223372036854775807, -128, 86516, 57, -54, 88],)), -9223372036853450273)
        self.assertEqual(e.suma_de_unicos_meter_invariante(*([-79037],)), -79037)
        self.assertEqual(e.suma_de_unicos_meter_invariante(*([49383],)), 49383)
        self.assertEqual(e.suma_de_unicos_meter_invariante(*([85629],)), 85629)

    def test_suma_digitos_set_a_lista(self):
        self.assertEqual(e.suma_digitos_set_a_lista(*([-147],)), 0)
        self.assertEqual(e.suma_digitos_set_a_lista(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 49)
        self.assertEqual(e.suma_digitos_set_a_lista(*('\x00',)), 0)
        self.assertEqual(e.suma_digitos_set_a_lista(*('_flbk4gf',)), 4)
        self.assertEqual(e.suma_digitos_set_a_lista(*([1000000],)), 0)
        self.assertEqual(e.suma_digitos_set_a_lista(*('swrb97wg1tqk3p39d5o5jhe',)), 42)

    def test_suma_digitos_meter_invariante(self):
        self.assertEqual(e.suma_digitos_meter_invariante(*([-147],)), 0)
        self.assertEqual(e.suma_digitos_meter_invariante(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 49)
        self.assertEqual(e.suma_digitos_meter_invariante(*('\x00',)), 0)
        self.assertEqual(e.suma_digitos_meter_invariante(*('_flbk4gf',)), 4)
        self.assertEqual(e.suma_digitos_meter_invariante(*([1000000],)), 0)
        self.assertEqual(e.suma_digitos_meter_invariante(*('swrb97wg1tqk3p39d5o5jhe',)), 42)

    def test_suma_digitos_set_a_lista_meter_invariante(self):
        self.assertEqual(e.suma_digitos_set_a_lista_meter_invariante(*([-147],)), 0)
        self.assertEqual(e.suma_digitos_set_a_lista_meter_invariante(*('b0dna-aysrd16t7jz8cztb5cl6kyh7z9cm0ygc',)), 49)
        self.assertEqual(e.suma_digitos_set_a_lista_meter_invariante(*('\x00',)), 0)
        self.assertEqual(e.suma_digitos_set_a_lista_meter_invariante(*('_flbk4gf',)), 4)
        self.assertEqual(e.suma_digitos_set_a_lista_meter_invariante(*([1000000],)), 0)
        self.assertEqual(e.suma_digitos_set_a_lista_meter_invariante(*('swrb97wg1tqk3p39d5o5jhe',)), 42)

