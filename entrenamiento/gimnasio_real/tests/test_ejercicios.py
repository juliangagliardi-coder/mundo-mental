"""Contrato del gimnasio real: resultados de la versión rápida del experto."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ejercicios as e  # noqa: E402


class TestReal(unittest.TestCase):
    def test_IS_LINE_JUNK_cpy_bce45b(self):
        self.assertEqual(e.IS_LINE_JUNK_cpy_bce45b(*(' hefe_6',)), False)
        self.assertEqual(e.IS_LINE_JUNK_cpy_bce45b(*('ba',)), False)
        self.assertEqual(e.IS_LINE_JUNK_cpy_bce45b(*('cb7fdb9_5gfg0d',)), False)
        self.assertEqual(e.IS_LINE_JUNK_cpy_bce45b(*('bbbaba',)), False)
        self.assertEqual(e.IS_LINE_JUNK_cpy_bce45b(*('',)), True)
        self.assertEqual(e.IS_LINE_JUNK_cpy_bce45b(*(' ',)), True)
        self.assertEqual(e.IS_LINE_JUNK_cpy_bce45b(*('aaaa',)), False)
        self.assertEqual(e.IS_LINE_JUNK_cpy_bce45b(*('',)), True)

    def test_quote_cpy_06a26f(self):
        self.assertEqual(e.quote_cpy_06a26f(*(' hefe_6',)), "' hefe_6'")
        self.assertEqual(e.quote_cpy_06a26f(*('ba',)), 'ba')
        self.assertEqual(e.quote_cpy_06a26f(*('cb7fdb9_5gfg0d',)), 'cb7fdb9_5gfg0d')
        self.assertEqual(e.quote_cpy_06a26f(*('bbbaba',)), 'bbbaba')
        self.assertEqual(e.quote_cpy_06a26f(*('',)), "''")
        self.assertEqual(e.quote_cpy_06a26f(*(' ',)), "' '")
        self.assertEqual(e.quote_cpy_06a26f(*('aaaa',)), 'aaaa')
        self.assertEqual(e.quote_cpy_06a26f(*('',)), "''")

    def test_indent_cpy_51e0f2(self):
        self.assertEqual(e.indent_cpy_51e0f2(*('Hi.\nThis is a test.\nTesting.', '', None)), 'Hi.\nThis is a test.\nTesting.')
        self.assertEqual(e.indent_cpy_51e0f2(*('Hi.\nThis is a test.\n\nTesting.', '', None)), 'Hi.\nThis is a test.\n\nTesting.')
        self.assertEqual(e.indent_cpy_51e0f2(*('Hi.\nThis is a test.\nTesting.', '\t\t', None)), '\t\tHi.\n\t\tThis is a test.\n\t\tTesting.')
        self.assertEqual(e.indent_cpy_51e0f2(*('Hi.\nThis is a test.\nTesting.', '  ', None)), '  Hi.\n  This is a test.\n  Testing.')
        self.assertEqual(e.indent_cpy_51e0f2(*('\nHi.\nThis is a test.\nTesting.\n', '', None)), '\nHi.\nThis is a test.\nTesting.\n')
        self.assertEqual(e.indent_cpy_51e0f2(*('Hi.\nThis is a test.\n\nTesting.', '\t\t', None)), '\t\tHi.\n\t\tThis is a test.\n\n\t\tTesting.')
        self.assertEqual(e.indent_cpy_51e0f2(*('Hi.\nThis is a test.\n\nTesting.', '  ', None)), '  Hi.\n  This is a test.\n\n  Testing.')
        self.assertEqual(e.indent_cpy_51e0f2(*('Hi.\nThis is a test.\nTesting.', '    ', None)), '    Hi.\n    This is a test.\n    Testing.')

    def test_dedent_cpy_6aa88a(self):
        self.assertEqual(e.dedent_cpy_6aa88a(*('',)), '')
        self.assertEqual(e.dedent_cpy_6aa88a(*('\t\t\t\t',)), '')
        self.assertEqual(e.dedent_cpy_6aa88a(*('    ',)), '')
        self.assertEqual(e.dedent_cpy_6aa88a(*(' \t  \t\t  \t ',)), '')
        self.assertEqual(e.dedent_cpy_6aa88a(*('     Foo\n    Bar\n',)), ' Foo\nBar\n')
        self.assertEqual(e.dedent_cpy_6aa88a(*('     Foo\n\n    Bar\n',)), ' Foo\n\nBar\n')
        self.assertEqual(e.dedent_cpy_6aa88a(*(' hefe_6',)), 'hefe_6')
        self.assertEqual(e.dedent_cpy_6aa88a(*('ba',)), 'ba')

    def test_wlen_cpy_32a0fa(self):
        self.assertEqual(e.wlen_cpy_32a0fa(*('ab',)), 2)
        self.assertEqual(e.wlen_cpy_32a0fa(*(' ',)), 1)
        self.assertEqual(e.wlen_cpy_32a0fa(*('aa',)), 2)
        self.assertEqual(e.wlen_cpy_32a0fa(*('aaaaa',)), 5)
        self.assertEqual(e.wlen_cpy_32a0fa(*('-_e0j',)), 5)
        self.assertEqual(e.wlen_cpy_32a0fa(*('ba',)), 2)
        self.assertEqual(e.wlen_cpy_32a0fa(*('aa',)), 2)
        self.assertEqual(e.wlen_cpy_32a0fa(*('aaaaa',)), 5)

    def test_int_to_decimal_string_cpy_711c80(self):
        self.assertEqual(e.int_to_decimal_string_cpy_711c80(*(956,)), '956')
        self.assertEqual(e.int_to_decimal_string_cpy_711c80(*(-7,)), '-7')
        self.assertEqual(e.int_to_decimal_string_cpy_711c80(*(1,)), '1')
        self.assertEqual(e.int_to_decimal_string_cpy_711c80(*(-46,)), '-46')
        self.assertEqual(e.int_to_decimal_string_cpy_711c80(*(3,)), '3')
        self.assertEqual(e.int_to_decimal_string_cpy_711c80(*(1,)), '1')
        self.assertEqual(e.int_to_decimal_string_cpy_711c80(*(516,)), '516')
        self.assertEqual(e.int_to_decimal_string_cpy_711c80(*(-1,)), '-1')

    def test_isreservedname_cpy_cae4cd(self):
        self.assertEqual(e.isreservedname_cpy_cae4cd(*(' hefe_6',)), False)
        self.assertEqual(e.isreservedname_cpy_cae4cd(*('ba',)), False)
        self.assertEqual(e.isreservedname_cpy_cae4cd(*('cb7fdb9_5gfg0d',)), False)
        self.assertEqual(e.isreservedname_cpy_cae4cd(*('bbbaba',)), False)
        self.assertEqual(e.isreservedname_cpy_cae4cd(*('',)), False)
        self.assertEqual(e.isreservedname_cpy_cae4cd(*(' ',)), True)
        self.assertEqual(e.isreservedname_cpy_cae4cd(*('aaaa',)), False)
        self.assertEqual(e.isreservedname_cpy_cae4cd(*('',)), False)

    def test_astuple_inner_cpy_2d3f6b(self):
        self.assertEqual(e.astuple_inner_cpy_2d3f6b(*([-98, 108, -56, 56, 131, -150, -100, -77, 175, -171, -134, 107, -176, -160, -163, 94, -26, 168, -131, -198, -104, -62, 74, 128, -193], [-92, -36, -33, 183, -187, 132, 48, 7, 112, 147, -28, -111, -171, 12, -177, -156, 120, 113, -29, 197])), [-98, 108, -56, 56, 131, -150, -100, -77, 175, -171, -134, 107, -176, -160, -163, 94, -26, 168, -131, -198, -104, -62, 74, 128, -193])
        self.assertEqual(e.astuple_inner_cpy_2d3f6b(*([-69, 37, -194, -187, -38, 88, 134, -40, -172, 12, 114, 163, 170, -32, -120, -153, -191, -121, -93, -127, 71, 192, -154, -17, -15, 16, -24, 75, 148, 101, 84, -122, 136, 108, 94, -31, -83, 179], [44, 190, -184, 197, 131, -42, 133, 195, 81, 161, 32, 86, -58, -15, 67, 71])), [-69, 37, -194, -187, -38, 88, 134, -40, -172, 12, 114, 163, 170, -32, -120, -153, -191, -121, -93, -127, 71, 192, -154, -17, -15, 16, -24, 75, 148, 101, 84, -122, 136, 108, 94, -31, -83, 179])
        self.assertEqual(e.astuple_inner_cpy_2d3f6b(*([-196, 85, 43, -149, 135, 196, -15, -123], [187, -154, -186, 119, -132, -138, -170, 78, 56, -96, 84, 198, -107, -68])), [-196, 85, 43, -149, 135, 196, -15, -123])
        self.assertEqual(e.astuple_inner_cpy_2d3f6b(*([1, 1, 1, 3], [])), [1, 1, 1, 3])
        self.assertEqual(e.astuple_inner_cpy_2d3f6b(*([2, 1, -1, 2, 2], [0])), [2, 1, -1, 2, 2])
        self.assertEqual(e.astuple_inner_cpy_2d3f6b(*([2, -1, 0, 1, 3], [1, 0, -1])), [2, -1, 0, 1, 3])
        self.assertEqual(e.astuple_inner_cpy_2d3f6b(*([], [-1, 1, -1])), [])
        self.assertEqual(e.astuple_inner_cpy_2d3f6b(*([-1, -1, 2, 1, 3, 1], [1, -1, -1])), [-1, -1, 2, 1, 3, 1])

    def test_copy_cpy_818e18(self):
        self.assertEqual(e.copy_cpy_818e18(*([1, 30, 164],)), [1, 30, 164])
        self.assertEqual(e.copy_cpy_818e18(*([-116, -32, -103, -106, 134, 68, 182],)), [-116, -32, -103, -106, 134, 68, 182])
        self.assertEqual(e.copy_cpy_818e18(*([140, 171],)), [140, 171])
        self.assertEqual(e.copy_cpy_818e18(*([2, 1, 0],)), [2, 1, 0])
        self.assertEqual(e.copy_cpy_818e18(*([],)), [])
        self.assertEqual(e.copy_cpy_818e18(*([],)), [])
        self.assertEqual(e.copy_cpy_818e18(*([],)), [])
        self.assertEqual(e.copy_cpy_818e18(*([-1],)), [-1])

    def test_ilen_mor_5161c3(self):
        self.assertEqual(e.ilen_mor_5161c3(*([0, 1, 2, 3, 4, 5],)), 6)
        self.assertEqual(e.ilen_mor_5161c3(*([1, 30, 164],)), 3)
        self.assertEqual(e.ilen_mor_5161c3(*([-116, -32, -103, -106, 134, 68, 182],)), 7)
        self.assertEqual(e.ilen_mor_5161c3(*([140, 171],)), 2)
        self.assertEqual(e.ilen_mor_5161c3(*([2, 1, 0],)), 3)
        self.assertEqual(e.ilen_mor_5161c3(*([],)), 0)
        self.assertEqual(e.ilen_mor_5161c3(*([],)), 0)
        self.assertEqual(e.ilen_mor_5161c3(*([],)), 0)


if __name__ == "__main__":
    unittest.main()
