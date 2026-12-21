"""Gimnasio real (ancla): versiones LENTAS de funciones que expertos aceleraron en proyectos reales.
Generado por `entrenamiento/gimnasio_real.py`: no editar a mano. La solución de cada una está en
`soluciones.jsonl` (versión del experto)."""
from _pylong import int_to_decimal
from _pyrepl.utils import ANSI_ESCAPE_SEQUENCE
from _pyrepl.utils import str_width
from copy import Error
from copy import _copy_dispatch
from copy import _copy_immutable
from copy import _reconstruct
from copy import dispatch_table
from dataclasses import _ATOMIC_TYPES
from dataclasses import _is_dataclass_instance
from dataclasses import fields
from ntpath import _reserved_chars
from ntpath import _reserved_names
from shlex import _find_unsafe
from textwrap import _leading_whitespace_re
from textwrap import _whitespace_only_re
import copy
import re


# cpython@bce45bcaf8: gh-130167: Improve ``difflib.IS_LINE_JUNK`` performance by using string methods (#130170)
def IS_LINE_JUNK_cpy_bce45b(line, pat=re.compile(r"\s*(?:#\s*)?$").match):
    r"""
    Return True for ignorable line: iff `line` is blank or contains a single '#'.

    Examples:

    >>> IS_LINE_JUNK_cpy_bce45b('\n')
    True
    >>> IS_LINE_JUNK_cpy_bce45b('  #   \n')
    True
    >>> IS_LINE_JUNK_cpy_bce45b('hello\n')
    False
    """

    return pat(line) is not None


# cpython@06a26fda60: gh-118761: Optimise import time for ``shlex`` (#132036)
def quote_cpy_06a26f(s):
    """Return a shell-escaped version of the string *s*."""
    if not s:
        return "''"
    if _find_unsafe(s) is None:
        return s

    # use single quotes, and put single quotes into double quotes
    # the string $'b is then quoted as '$'"'"'b'
    return "'" + s.replace("'", "'\"'\"'") + "'"


# cpython@51e0f2b06c: gh-107369: Optimise ``textwrap.indent()`` (#131923)
def indent_cpy_51e0f2(text, prefix, predicate=None):
    """Adds 'prefix' to the beginning of selected lines in 'text'.

    If 'predicate' is provided, 'prefix' will only be added to the lines
    where 'predicate(line)' is True. If 'predicate' is not provided,
    it will default to adding 'prefix' to all non-empty lines that do not
    consist solely of whitespace characters.
    """
    if predicate is None:
        # str.splitlines(True) doesn't produce empty string.
        #  ''.splitlines(True) => []
        #  'foo\n'.splitlines(True) => ['foo\n']
        # So we can use just `not s.isspace()` here.
        predicate = lambda s: not s.isspace()

    prefixed_lines = []
    for line in text.splitlines(True):
        if predicate(line):
            prefixed_lines.append(prefix)
        prefixed_lines.append(line)

    return ''.join(prefixed_lines)


# cpython@6aa88a2cb3: gh-130167: Optimise ``textwrap.dedent()`` (#131919)
def dedent_cpy_6aa88a(text):
    """Remove any common leading whitespace from every line in `text`.

    This can be used to make triple-quoted strings line up with the left
    edge of the display, while still presenting them in the source code
    in indented form.

    Note that tabs and spaces are both treated as whitespace, but they
    are not equal: the lines "  hello" and "\\thello" are
    considered to have no common leading whitespace.

    Entirely blank lines are normalized to a newline character.
    """
    # Look for the longest leading string of spaces and tabs common to
    # all lines.
    margin = None
    text = _whitespace_only_re.sub('', text)
    indents = _leading_whitespace_re.findall(text)
    for indent in indents:
        if margin is None:
            margin = indent

        # Current line more deeply indented than previous winner:
        # no change (previous winner is still on top).
        elif indent.startswith(margin):
            pass

        # Current line consistent with and no deeper than previous winner:
        # it's the new winner.
        elif margin.startswith(indent):
            margin = indent

        # Find the largest common whitespace between current line and previous
        # winner.
        else:
            for i, (x, y) in enumerate(zip(margin, indent)):
                if x != y:
                    margin = margin[:i]
                    break

    # sanity check (testing/debugging only)
    if 0 and margin:
        for line in text.split("\n"):
            assert not line or line.startswith(margin), \
                   "line = %r, margin = %r" % (line, margin)

    if margin:
        text = re.sub(r'(?m)^' + margin, '', text)
    return text


# cpython@32a0faba43: gh-119517: Fixes for pasting in pyrepl (#120253)
def wlen_cpy_32a0fa(s: str) -> int:
    length = sum(str_width(i) for i in s)
    # remove lengths of any escape sequences
    sequence = ANSI_ESCAPE_SEQUENCE.findall(s)
    return length - sum(len(i) for i in sequence)


# cpython@711c80bfca: gh-118164: Break a loop between _pydecimal and _pylong and optimize int to str conversion 
def int_to_decimal_string_cpy_711c80(n):
    """Asymptotically fast conversion of an 'int' to a decimal string."""
    return str(int_to_decimal(n))


# cpython@cae4cdd07d: gh-117349: Micro-optimize a few `os.path` functions (#117350)
def isreservedname_cpy_cae4cd(name):
    """Return true if the filename is reserved by the system."""
    # Trailing dots and spaces are reserved.
    if name.endswith(('.', ' ')) and name not in ('.', '..'):
        return True
    # Wildcards, separators, colon, and pipe (*?"<>/\:|) are reserved.
    # ASCII control characters (0-31) are reserved.
    # Colon is reserved for file streams (e.g. "name:stream[:type]").
    if _reserved_chars.intersection(name):
        return True
    # DOS device names are reserved (e.g. "nul" or "nul .txt"). The rules
    # are complex and vary across Windows versions. On the side of
    # caution, return True for names that may not be reserved.
    if name.partition('.')[0].rstrip(' ').upper() in _reserved_names:
        return True
    return False


# cpython@2d3f6b56c5: gh-114087: Speed up dataclasses._asdict_inner (#114088)
def astuple_inner_cpy_2d3f6b(obj, tuple_factory):
    if type(obj) in _ATOMIC_TYPES:
        return obj
    elif _is_dataclass_instance(obj):
        result = []
        for f in fields(obj):
            value = astuple_inner_cpy_2d3f6b(getattr(obj, f.name), tuple_factory)
            result.append(value)
        return tuple_factory(result)
    elif isinstance(obj, tuple) and hasattr(obj, '_fields'):
        # obj is a namedtuple.  Recurse into it, but the returned
        # object is another namedtuple of the same type.  This is
        # similar to how other list- or tuple-derived classes are
        # treated (see below), but we just need to create them
        # differently because a namedtuple's __init__ needs to be
        # called differently (see bpo-34363).
        return type(obj)(*[astuple_inner_cpy_2d3f6b(v, tuple_factory) for v in obj])
    elif isinstance(obj, (list, tuple)):
        # Assume we can create an object of this type by passing in a
        # generator (which is not true for namedtuples, handled
        # above).
        return type(obj)(astuple_inner_cpy_2d3f6b(v, tuple_factory) for v in obj)
    elif isinstance(obj, dict):
        obj_type = type(obj)
        if hasattr(obj_type, 'default_factory'):
            # obj is a defaultdict, which has a different constructor from
            # dict as it requires the default_factory as its first arg.
            result = obj_type(getattr(obj, 'default_factory'))
            for k, v in obj.items():
                result[astuple_inner_cpy_2d3f6b(k, tuple_factory)] = astuple_inner_cpy_2d3f6b(v, tuple_factory)
            return result
        return obj_type((astuple_inner_cpy_2d3f6b(k, tuple_factory), astuple_inner_cpy_2d3f6b(v, tuple_factory))
                          for k, v in obj.items())
    else:
        return copy.deepcopy(obj)


# cpython@818e18dd94: Issue #26167: Minimized overhead in copy.copy() and copy.deepcopy(). Optimized copying and
def copy_cpy_818e18(x):
    """Shallow copy operation on arbitrary Python objects.

    See the module's __doc__ string for more info.
    """

    cls = type(x)

    copier = _copy_dispatch.get(cls)
    if copier:
        return copier(x)

    try:
        issc = issubclass(cls, type)
    except TypeError: # cls is not a class
        issc = False
    if issc:
        # treat it as a regular class:
        return _copy_immutable(x)

    copier = getattr(cls, "__copy__", None)
    if copier:
        return copier(x)

    reductor = dispatch_table.get(cls)
    if reductor:
        rv = reductor(x)
    else:
        reductor = getattr(x, "__reduce_ex__", None)
        if reductor:
            rv = reductor(4)
        else:
            reductor = getattr(x, "__reduce__", None)
            if reductor:
                rv = reductor()
            else:
                raise Error("un(shallow)copyable object of type %s" % cls)

    return _reconstruct(x, rv, 0)


# more-itertools@5161c34553: Improve performance of ilen function.
def ilen_mor_5161c3(iterable):
    """Return the number of items in *iterable*.

        >>> ilen_mor_5161c3(x for x in range(1000000) if x % 3 == 0)
        333334

    This consumes the iterable, so handle with care.

    """
    length = 0
    for length, _ in enumerate(iterable, 1):
        pass
    return length
