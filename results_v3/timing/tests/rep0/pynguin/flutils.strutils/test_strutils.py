#  This file was automatically generated using Pynguin.

import pytest
import sys
import flutils.strutils

strutils_ = sys.modules["flutils.strutils"]


def test_0():
    var_0 = "\rPYh>'$q*\\1=}"
    var_1 = strutils_.as_escaped_unicode_literal(text=var_0)
    assert var_1 == "\\x0d\\x50\\x59\\x68\\x3e\\x27\\x24\\x71\\x2a\\x5c\\x31\\x3d\\x7d"


def test_1():
    var_0 = "\\uK]!p^"
    var_1 = strutils_.underscore_to_camel(text="s")
    assert var_1 == "s"
    var_2 = strutils_.as_escaped_utf8_literal(text=var_1)
    assert var_2 == "\\x73"
    var_3 = strutils_.underscore_to_camel(text=var_1, lower_first=False)
    assert var_3 == "S"
    strutils_.underscore_to_camel(text=var_0, lower_first=False)
    strutils_.underscore_to_camel(text=var_0)
    var_42 = "encode: substituted in sys.modules during a lazy load:Find all paths that match the given :term:`glob pattern`.\n\n    This function pre-processes the given ``pattern`` with\n    :obj:`~flutils.normalize_path`.\n\n    Args:\n        pattern (:obj:`str`, :obj:`bytes` or :obj:`Path <pathlib.Path>`):\n            The path to find; which may contain a :term:`glob pattern`.\n\n    :rtype:\n        :obj:`Generator <typing.Generator>`\n\n    Yields:\n        :obj:`pathlib.PosixPath` or :obj:`pathlib.WindowsPath`\n\n    Example:\n        >>> from flutils.pathutils import find_paths\n        >>> list(find_paths('~/tmp/*'))\n        [PosixPath('/home/test_user/tmp/file_one'),\n        PosixPath('/home/test_user/tmp/dir_one')]\n\n    "
    var_43 = strutils_.convert_escaped_unicode_literal(text=var_42)
    assert (
        var_43
        == "encode: substituted in sys.modules during a lazy load:Find all paths that match the given :term:`glob pattern`.\n\n    This function pre-processes the given ``pattern`` with\n    :obj:`~flutils.normalize_path`.\n\n    Args:\n        pattern (:obj:`str`, :obj:`bytes` or :obj:`Path <pathlib.Path>`):\n            The path to find; which may contain a :term:`glob pattern`.\n\n    :rtype:\n        :obj:`Generator <typing.Generator>`\n\n    Yields:\n        :obj:`pathlib.PosixPath` or :obj:`pathlib.WindowsPath`\n\n    Example:\n        >>> from flutils.pathutils import find_paths\n        >>> list(find_paths('~/tmp/*'))\n        [PosixPath('/home/test_user/tmp/file_one'),\n        PosixPath('/home/test_user/tmp/dir_one')]\n\n    "
    )
    var_44 = strutils_.as_escaped_unicode_literal(text=var_42)
    assert (
        var_44
        == "\\x65\\x6e\\x63\\x6f\\x64\\x65\\x3a\\x20\\x73\\x75\\x62\\x73\\x74\\x69\\x74\\x75\\x74\\x65\\x64\\x20\\x69\\x6e\\x20\\x73\\x79\\x73\\x2e\\x6d\\x6f\\x64\\x75\\x6c\\x65\\x73\\x20\\x64\\x75\\x72\\x69\\x6e\\x67\\x20\\x61\\x20\\x6c\\x61\\x7a\\x79\\x20\\x6c\\x6f\\x61\\x64\\x3a\\x46\\x69\\x6e\\x64\\x20\\x61\\x6c\\x6c\\x20\\x70\\x61\\x74\\x68\\x73\\x20\\x74\\x68\\x61\\x74\\x20\\x6d\\x61\\x74\\x63\\x68\\x20\\x74\\x68\\x65\\x20\\x67\\x69\\x76\\x65\\x6e\\x20\\x3a\\x74\\x65\\x72\\x6d\\x3a\\x60\\x67\\x6c\\x6f\\x62\\x20\\x70\\x61\\x74\\x74\\x65\\x72\\x6e\\x60\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x54\\x68\\x69\\x73\\x20\\x66\\x75\\x6e\\x63\\x74\\x69\\x6f\\x6e\\x20\\x70\\x72\\x65\\x2d\\x70\\x72\\x6f\\x63\\x65\\x73\\x73\\x65\\x73\\x20\\x74\\x68\\x65\\x20\\x67\\x69\\x76\\x65\\x6e\\x20\\x60\\x60\\x70\\x61\\x74\\x74\\x65\\x72\\x6e\\x60\\x60\\x20\\x77\\x69\\x74\\x68\\x0a\\x20\\x20\\x20\\x20\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x7e\\x66\\x6c\\x75\\x74\\x69\\x6c\\x73\\x2e\\x6e\\x6f\\x72\\x6d\\x61\\x6c\\x69\\x7a\\x65\\x5f\\x70\\x61\\x74\\x68\\x60\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x41\\x72\\x67\\x73\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x70\\x61\\x74\\x74\\x65\\x72\\x6e\\x20\\x28\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x73\\x74\\x72\\x60\\x2c\\x20\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x62\\x79\\x74\\x65\\x73\\x60\\x20\\x6f\\x72\\x20\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x50\\x61\\x74\\x68\\x20\\x3c\\x70\\x61\\x74\\x68\\x6c\\x69\\x62\\x2e\\x50\\x61\\x74\\x68\\x3e\\x60\\x29\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x54\\x68\\x65\\x20\\x70\\x61\\x74\\x68\\x20\\x74\\x6f\\x20\\x66\\x69\\x6e\\x64\\x3b\\x20\\x77\\x68\\x69\\x63\\x68\\x20\\x6d\\x61\\x79\\x20\\x63\\x6f\\x6e\\x74\\x61\\x69\\x6e\\x20\\x61\\x20\\x3a\\x74\\x65\\x72\\x6d\\x3a\\x60\\x67\\x6c\\x6f\\x62\\x20\\x70\\x61\\x74\\x74\\x65\\x72\\x6e\\x60\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x3a\\x72\\x74\\x79\\x70\\x65\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x47\\x65\\x6e\\x65\\x72\\x61\\x74\\x6f\\x72\\x20\\x3c\\x74\\x79\\x70\\x69\\x6e\\x67\\x2e\\x47\\x65\\x6e\\x65\\x72\\x61\\x74\\x6f\\x72\\x3e\\x60\\x0a\\x0a\\x20\\x20\\x20\\x20\\x59\\x69\\x65\\x6c\\x64\\x73\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x70\\x61\\x74\\x68\\x6c\\x69\\x62\\x2e\\x50\\x6f\\x73\\x69\\x78\\x50\\x61\\x74\\x68\\x60\\x20\\x6f\\x72\\x20\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x70\\x61\\x74\\x68\\x6c\\x69\\x62\\x2e\\x57\\x69\\x6e\\x64\\x6f\\x77\\x73\\x50\\x61\\x74\\x68\\x60\\x0a\\x0a\\x20\\x20\\x20\\x20\\x45\\x78\\x61\\x6d\\x70\\x6c\\x65\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x66\\x72\\x6f\\x6d\\x20\\x66\\x6c\\x75\\x74\\x69\\x6c\\x73\\x2e\\x70\\x61\\x74\\x68\\x75\\x74\\x69\\x6c\\x73\\x20\\x69\\x6d\\x70\\x6f\\x72\\x74\\x20\\x66\\x69\\x6e\\x64\\x5f\\x70\\x61\\x74\\x68\\x73\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x6c\\x69\\x73\\x74\\x28\\x66\\x69\\x6e\\x64\\x5f\\x70\\x61\\x74\\x68\\x73\\x28\\x27\\x7e\\x2f\\x74\\x6d\\x70\\x2f\\x2a\\x27\\x29\\x29\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x5b\\x50\\x6f\\x73\\x69\\x78\\x50\\x61\\x74\\x68\\x28\\x27\\x2f\\x68\\x6f\\x6d\\x65\\x2f\\x74\\x65\\x73\\x74\\x5f\\x75\\x73\\x65\\x72\\x2f\\x74\\x6d\\x70\\x2f\\x66\\x69\\x6c\\x65\\x5f\\x6f\\x6e\\x65\\x27\\x29\\x2c\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x50\\x6f\\x73\\x69\\x78\\x50\\x61\\x74\\x68\\x28\\x27\\x2f\\x68\\x6f\\x6d\\x65\\x2f\\x74\\x65\\x73\\x74\\x5f\\x75\\x73\\x65\\x72\\x2f\\x74\\x6d\\x70\\x2f\\x64\\x69\\x72\\x5f\\x6f\\x6e\\x65\\x27\\x29\\x5d\\x0a\\x0a\\x20\\x20\\x20\\x20"
    )
    var_45 = strutils_.as_escaped_utf8_literal(text=var_0)
    assert var_45 == "\\x5c\\x75\\x4b\\x5d\\x21\\x70\\x5e"
    var_46 = strutils_.convert_escaped_utf8_literal(text="%Q{\x0c0@4W")
    assert var_46 == "%Q{\x0c0@4W"
    var_47 = strutils_.underscore_to_camel(text=var_43)
    assert (
        var_47
        == "encode: substituted in sys.modules during a lazy load:find all paths that match the given :term:`glob pattern`.\n\n    this function pre-processes the given ``pattern`` with\n    :obj:`~flutils.normalizePath`.\n\n    args:\n        pattern (:obj:`str`, :obj:`bytes` or :obj:`path <pathlib.path>`):\n            the path to find; which may contain a :term:`glob pattern`.\n\n    :rtype:\n        :obj:`generator <typing.generator>`\n\n    yields:\n        :obj:`pathlib.posixpath` or :obj:`pathlib.windowspath`\n\n    example:\n        >>> from flutils.pathutils import findPaths\n        >>> list(findPaths('~/tmp/*'))\n        [posixpath('/home/testUser/tmp/fileOne'),\n        posixpath('/home/testUser/tmp/dirOne')]\n\n    "
    )
    var_48 = "__cherry_pick__"
    strutils_.convert_escaped_utf8_literal(text=var_48)
    var_54 = "Check that given ``obj`` acts like a list and is iterable.\n\n    List-like objects are instances of:\n\n    - :obj:`UserList <collections.UserList>`\n    - :obj:`Iterator <collections.abc.Iterator>`\n    - :obj:`KeysView <collections.abc.KeysView>`\n    - :obj:`ValuesView <collections.abc.ValuesView>`\n    - :obj:`deque <collections.deque>`\n    - :obj:`frozenset`\n    - :obj:`list`\n    - :obj:`set`\n    - :obj:`tuple`\n\n    List-like objects are **NOT** instances of:\n\n    - :obj:`None`\n    - :obj:`bool`\n    - :obj:`bytes`\n    - :obj:`ChainMap <collections.ChainMap>`\n    - :obj:`Counter <collections.Counter>`\n    - :obj:`OrderedDict <collections.OrderedDict>`\n    - :obj:`UserDict <collections.UserDict>`\n    - :obj:`UserString <collections.UserString>`\n    - :obj:`defaultdict <collections.defaultdict>`\n    - :obj:`Decimal <decimal.Decimal>`\n    - :obj:`dict`\n    - :obj:`float`\n    - :obj:`int`\n    - :obj:`str`\n    - etc...\n\n    Args:\n        obj (:obj:`Any <typing.Any>`): The object to check.\n\n    :rtype:\n        :obj:`bool`\n\n        * :obj:`True` if the given ``obj`` is list-like; :\n        * :obj:`False` otherwise.\n\n    Examples:\n        >>> from flutils.objutils import is_list_like\n        >>> is_list_like([1, 2, 3])\n        True\n        >>> is_list_like(reversed([1, 2, 4]))\n        True\n        >>> is_list_like('hello')\n        False\n        >>> is_list_like(sorted('hello'))\n        True\n    "
    strutils_.as_escaped_unicode_literal(text=var_54)
    var_56 = "\rq{9rxqNc_9u6"
    var_57 = strutils_.camel_to_underscore(text=var_56)
    assert var_57 == "\rq{9rxq_nc_9u6"


@pytest.mark.xfail(strict=True)
def test_2():
    var_0 = "has_callables"
    var_1 = strutils_.as_escaped_unicode_literal(text=var_0)
    assert var_1 == "\\x68\\x61\\x73\\x5f\\x63\\x61\\x6c\\x6c\\x61\\x62\\x6c\\x65\\x73"
    var_2 = strutils_.convert_escaped_utf8_literal(text="\\6~P,@C-ES")
    assert var_2 == "\x06~P,@C-ES"
    var_42 = strutils_.convert_escaped_unicode_literal(
        text="__module__mstrictmdirectory"
    )
    assert var_42 == "__module__mstrictmdirectory"
    var_45 = strutils_.underscore_to_camel(text=var_42)
    assert var_45 == "moduleMstrictmdirectory"
    strutils_.convert_escaped_unicode_literal(text=var_1)
    var_47 = "encode: substituted in sys.modules during a lazy load:Find all paths that match the given :term:`glob pattern`.\n\n    This function pre-processes the given ``pattern`` with\n    :obj:`~flutils.normalize_path`.\n\n    Args:\n        pattern (:obj:`str`, :obj:`bytes` or :obj:`Path <pathlib.Path>`):\n            The path to find; which may contain a :term:`glob pattern`.\n\n    :rtype:\n        :obj:`Generator <typing.Generator>`\n\n    Yields:\n        :obj:`pathlib.PosixPath` or :obj:`pathlib.WindowsPath`\n\n    Example:\n        >>> from flutils.pathutils import find_paths\n        >>> list(find_paths('~/tmp/*'))\n        [PosixPath('/home/test_user/tmp/file_one'),\n        PosixPath('/home/test_user/tmp/dir_one')]\n\n    "
    strutils_.convert_escaped_unicode_literal(text=var_47)
    strutils_.as_escaped_unicode_literal(
        text={
            "A module that manages attributes pointing to lazy-loaded-modules\n    and lazy-loaded-module-attributes.\n    ": False
        }
    )


@pytest.mark.xfail(strict=True)
def test_3():
    var_13 = strutils_.as_escaped_unicode_literal(text="*bt@R#]7\rc1%q{P")
    assert (
        var_13
        == "\\x2a\\x62\\x74\\x40\\x52\\x23\\x5d\\x37\\x0d\\x63\\x31\\x25\\x71\\x7b\\x50"
    )
    var_49 = strutils_.convert_escaped_utf8_literal(text="%Q{\x0c0@4W")
    assert var_49 == "%Q{\x0c0@4W"
    var_67 = ""
    var_68 = strutils_.convert_escaped_unicode_literal(text=var_67)
    assert var_68 == ""
    strutils_.convert_escaped_utf8_literal(text=var_13)
    strutils_.underscore_to_camel(text=complex(3198.8, 558.1701))


@pytest.mark.xfail(strict=True)
def test_4():
    var_13 = strutils_.as_escaped_unicode_literal(text="*bt@R#]7\rc1%q{P")
    assert (
        var_13
        == "\\x2a\\x62\\x74\\x40\\x52\\x23\\x5d\\x37\\x0d\\x63\\x31\\x25\\x71\\x7b\\x50"
    )
    var_49 = strutils_.convert_escaped_utf8_literal(text="is_package")
    assert var_49 == "is_package"
    strutils_.convert_escaped_utf8_literal(text=var_13)
    strutils_.convert_escaped_utf8_literal(text="Et")
    strutils_.as_escaped_utf8_literal(text=complex(3474.104629, -1262.293074))


@pytest.mark.xfail(strict=True)
def test_5():
    var_13 = strutils_.as_escaped_unicode_literal(
        text="Convert any escaped Unicode literal hexadecimal character(s) to the\n    proper character(s).\n\n    This function will convert a string, that may contain escaped Unicode\n    literal hexadecimal characters, into a string with the proper characters.\n\n    Args:\n        text (:obj:`str`): The string that may have escaped Unicode\n            hexadecimal.\n\n    :rtype:\n        :obj:`str`\n\n            A string with each escaped Unicode hexadecimal character converted\n            into the proper character.\n\n\n    The following Unicode literal formats are supported::\n\n        \\x31\n        \\u0031\n        \\U00000031\n\n    Examples:\n\n        Basic usage::\n\n            >>> from flutils.strutils import convert_escaped_unicode_literal\n            >>> a = '\\\\x31\\\\x2e\\\\u2605\\\\x20\\\\U0001f6d1'\n            >>> convert_escaped_unicode_literal(a)\n            '1.★ 🛑'\n\n        This function is intended for cases when the value of an environment\n        variable contains escaped Unicode literal characters that need to be\n        converted to proper characters::\n\n            $ export TEST='\\x31\\x2e\\u2605\\x20\\U0001f6d1'\n            $ python\n\n        ::\n\n            >>> import os\n            >>> from flutils.strutils import convert_escaped_unicode_literal\n            >>> a = os.getenv('TEST')\n            >>> a\n            '\\\\x31\\\\x2e\\\\u2605\\\\x20\\\\U0001f6d1'\n            >>> convert_escaped_unicode_literal(a)\n            '1.★ 🛑'\n\n     decode"
    )
    assert (
        var_13
        == "\\x43\\x6f\\x6e\\x76\\x65\\x72\\x74\\x20\\x61\\x6e\\x79\\x20\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x20\\x55\\x6e\\x69\\x63\\x6f\\x64\\x65\\x20\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x20\\x68\\x65\\x78\\x61\\x64\\x65\\x63\\x69\\x6d\\x61\\x6c\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x28\\x73\\x29\\x20\\x74\\x6f\\x20\\x74\\x68\\x65\\x0a\\x20\\x20\\x20\\x20\\x70\\x72\\x6f\\x70\\x65\\x72\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x28\\x73\\x29\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x54\\x68\\x69\\x73\\x20\\x66\\x75\\x6e\\x63\\x74\\x69\\x6f\\x6e\\x20\\x77\\x69\\x6c\\x6c\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x20\\x61\\x20\\x73\\x74\\x72\\x69\\x6e\\x67\\x2c\\x20\\x74\\x68\\x61\\x74\\x20\\x6d\\x61\\x79\\x20\\x63\\x6f\\x6e\\x74\\x61\\x69\\x6e\\x20\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x20\\x55\\x6e\\x69\\x63\\x6f\\x64\\x65\\x0a\\x20\\x20\\x20\\x20\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x20\\x68\\x65\\x78\\x61\\x64\\x65\\x63\\x69\\x6d\\x61\\x6c\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x73\\x2c\\x20\\x69\\x6e\\x74\\x6f\\x20\\x61\\x20\\x73\\x74\\x72\\x69\\x6e\\x67\\x20\\x77\\x69\\x74\\x68\\x20\\x74\\x68\\x65\\x20\\x70\\x72\\x6f\\x70\\x65\\x72\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x73\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x41\\x72\\x67\\x73\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x74\\x65\\x78\\x74\\x20\\x28\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x73\\x74\\x72\\x60\\x29\\x3a\\x20\\x54\\x68\\x65\\x20\\x73\\x74\\x72\\x69\\x6e\\x67\\x20\\x74\\x68\\x61\\x74\\x20\\x6d\\x61\\x79\\x20\\x68\\x61\\x76\\x65\\x20\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x20\\x55\\x6e\\x69\\x63\\x6f\\x64\\x65\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x68\\x65\\x78\\x61\\x64\\x65\\x63\\x69\\x6d\\x61\\x6c\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x3a\\x72\\x74\\x79\\x70\\x65\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x73\\x74\\x72\\x60\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x41\\x20\\x73\\x74\\x72\\x69\\x6e\\x67\\x20\\x77\\x69\\x74\\x68\\x20\\x65\\x61\\x63\\x68\\x20\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x20\\x55\\x6e\\x69\\x63\\x6f\\x64\\x65\\x20\\x68\\x65\\x78\\x61\\x64\\x65\\x63\\x69\\x6d\\x61\\x6c\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x65\\x64\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x69\\x6e\\x74\\x6f\\x20\\x74\\x68\\x65\\x20\\x70\\x72\\x6f\\x70\\x65\\x72\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x2e\\x0a\\x0a\\x0a\\x20\\x20\\x20\\x20\\x54\\x68\\x65\\x20\\x66\\x6f\\x6c\\x6c\\x6f\\x77\\x69\\x6e\\x67\\x20\\x55\\x6e\\x69\\x63\\x6f\\x64\\x65\\x20\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x20\\x66\\x6f\\x72\\x6d\\x61\\x74\\x73\\x20\\x61\\x72\\x65\\x20\\x73\\x75\\x70\\x70\\x6f\\x72\\x74\\x65\\x64\\x3a\\x3a\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x5c\\x78\\x33\\x31\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x5c\\x75\\x30\\x30\\x33\\x31\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x5c\\x55\\x30\\x30\\x30\\x30\\x30\\x30\\x33\\x31\\x0a\\x0a\\x20\\x20\\x20\\x20\\x45\\x78\\x61\\x6d\\x70\\x6c\\x65\\x73\\x3a\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x42\\x61\\x73\\x69\\x63\\x20\\x75\\x73\\x61\\x67\\x65\\x3a\\x3a\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x66\\x72\\x6f\\x6d\\x20\\x66\\x6c\\x75\\x74\\x69\\x6c\\x73\\x2e\\x73\\x74\\x72\\x75\\x74\\x69\\x6c\\x73\\x20\\x69\\x6d\\x70\\x6f\\x72\\x74\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x5f\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x5f\\x75\\x6e\\x69\\x63\\x6f\\x64\\x65\\x5f\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x61\\x20\\x3d\\x20\\x27\\x5c\\x5c\\x78\\x33\\x31\\x5c\\x5c\\x78\\x32\\x65\\x5c\\x5c\\x75\\x32\\x36\\x30\\x35\\x5c\\x5c\\x78\\x32\\x30\\x5c\\x5c\\x55\\x30\\x30\\x30\\x31\\x66\\x36\\x64\\x31\\x27\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x5f\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x5f\\x75\\x6e\\x69\\x63\\x6f\\x64\\x65\\x5f\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x28\\x61\\x29\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x27\\x31\\x2e\\u2605\\x20\\U0001f6d1\\x27\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x54\\x68\\x69\\x73\\x20\\x66\\x75\\x6e\\x63\\x74\\x69\\x6f\\x6e\\x20\\x69\\x73\\x20\\x69\\x6e\\x74\\x65\\x6e\\x64\\x65\\x64\\x20\\x66\\x6f\\x72\\x20\\x63\\x61\\x73\\x65\\x73\\x20\\x77\\x68\\x65\\x6e\\x20\\x74\\x68\\x65\\x20\\x76\\x61\\x6c\\x75\\x65\\x20\\x6f\\x66\\x20\\x61\\x6e\\x20\\x65\\x6e\\x76\\x69\\x72\\x6f\\x6e\\x6d\\x65\\x6e\\x74\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x76\\x61\\x72\\x69\\x61\\x62\\x6c\\x65\\x20\\x63\\x6f\\x6e\\x74\\x61\\x69\\x6e\\x73\\x20\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x20\\x55\\x6e\\x69\\x63\\x6f\\x64\\x65\\x20\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x73\\x20\\x74\\x68\\x61\\x74\\x20\\x6e\\x65\\x65\\x64\\x20\\x74\\x6f\\x20\\x62\\x65\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x65\\x64\\x20\\x74\\x6f\\x20\\x70\\x72\\x6f\\x70\\x65\\x72\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x73\\x3a\\x3a\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x24\\x20\\x65\\x78\\x70\\x6f\\x72\\x74\\x20\\x54\\x45\\x53\\x54\\x3d\\x27\\x5c\\x78\\x33\\x31\\x5c\\x78\\x32\\x65\\x5c\\x75\\x32\\x36\\x30\\x35\\x5c\\x78\\x32\\x30\\x5c\\x55\\x30\\x30\\x30\\x31\\x66\\x36\\x64\\x31\\x27\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x24\\x20\\x70\\x79\\x74\\x68\\x6f\\x6e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3a\\x3a\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x69\\x6d\\x70\\x6f\\x72\\x74\\x20\\x6f\\x73\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x66\\x72\\x6f\\x6d\\x20\\x66\\x6c\\x75\\x74\\x69\\x6c\\x73\\x2e\\x73\\x74\\x72\\x75\\x74\\x69\\x6c\\x73\\x20\\x69\\x6d\\x70\\x6f\\x72\\x74\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x5f\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x5f\\x75\\x6e\\x69\\x63\\x6f\\x64\\x65\\x5f\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x61\\x20\\x3d\\x20\\x6f\\x73\\x2e\\x67\\x65\\x74\\x65\\x6e\\x76\\x28\\x27\\x54\\x45\\x53\\x54\\x27\\x29\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x61\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x27\\x5c\\x5c\\x78\\x33\\x31\\x5c\\x5c\\x78\\x32\\x65\\x5c\\x5c\\x75\\x32\\x36\\x30\\x35\\x5c\\x5c\\x78\\x32\\x30\\x5c\\x5c\\x55\\x30\\x30\\x30\\x31\\x66\\x36\\x64\\x31\\x27\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x5f\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x5f\\x75\\x6e\\x69\\x63\\x6f\\x64\\x65\\x5f\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x28\\x61\\x29\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x27\\x31\\x2e\\u2605\\x20\\U0001f6d1\\x27\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x64\\x65\\x63\\x6f\\x64\\x65"
    )
    var_45 = "encode: substituted in sys.modules during a lazy load:Find all paths that match the given :term:`glob pattern`.\n\n    This function pre-processes the given ``pattern`` with\n    :obj:`~flutils.normalize_path`.\n\n    Args:\n        pattern (:obj:`str`, :obj:`bytes` or :obj:`Path <pathlib.Path>`):\n            The path to find; which may contain a :term:`glob pattern`.\n\n    :rtype:\n        :obj:`Generator <typing.Generator>`\n\n    Yields:\n        :obj:`pathlib.PosixPath` or :obj:`pathlib.WindowsPath`\n\n    Example:\n        >>> from flutils.pathutils import find_paths\n        >>> list(find_paths('~/tmp/*'))\n        [PosixPath('/home/test_user/tmp/file_one'),\n        PosixPath('/home/test_user/tmp/dir_one')]\n\n    "
    var_46 = strutils_.convert_escaped_unicode_literal(text=var_45)
    assert (
        var_46
        == "encode: substituted in sys.modules during a lazy load:Find all paths that match the given :term:`glob pattern`.\n\n    This function pre-processes the given ``pattern`` with\n    :obj:`~flutils.normalize_path`.\n\n    Args:\n        pattern (:obj:`str`, :obj:`bytes` or :obj:`Path <pathlib.Path>`):\n            The path to find; which may contain a :term:`glob pattern`.\n\n    :rtype:\n        :obj:`Generator <typing.Generator>`\n\n    Yields:\n        :obj:`pathlib.PosixPath` or :obj:`pathlib.WindowsPath`\n\n    Example:\n        >>> from flutils.pathutils import find_paths\n        >>> list(find_paths('~/tmp/*'))\n        [PosixPath('/home/test_user/tmp/file_one'),\n        PosixPath('/home/test_user/tmp/dir_one')]\n\n    "
    )
    strutils_.as_escaped_unicode_literal(
        text={
            "A module that manages attributes pointing to lazy-loaded-modules\n    and lazy-loaded-module-attributes.\n    ": False
        }
    )
