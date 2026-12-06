#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.mathutils

mathutils_ = sys.modules["boltons.mathutils"]
from boltons.mathutils import Bits


def test_0():
    var_0 = mathutils_.ceil(x=1.0)
    assert var_0 == 1


def test_1():
    var_25 = mathutils_.Bits(len_=-1549.93)
    assert isinstance(var_25, mathutils_.Bits)


def test_2():
    var_0 = mathutils_.Bits.from_list(list_=["d*zY^k&ykdO'\x0c."])
    assert var_0 == Bits("1")


def test_3():
    var_43 = mathutils_.floor(x=0)
    assert var_43 == 0
    var_44 = mathutils_.Bits()
    assert var_44 == Bits("0")
    var_44.__eq__(other=var_43)


def test_4():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    var_25.as_list()


@pytest.mark.xfail(strict=True)
def test_5():
    mathutils_.Bits.from_hex(hex={"tFR\r{X7\nE>Z_b3p>w", False, False})


@pytest.mark.xfail(strict=True)
def test_6():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_0.__lshift__(other=var_0)


def test_7():
    var_36 = mathutils_.Bits()
    assert var_36 == Bits("0")
    var_37 = var_36.as_bytes()
    assert var_37 == b"\x00"
    with pytest.raises(TypeError):
        var_36.__getitem__(k=[858.0, 0, "$X0p9J,29"])


def test_8():
    var_50 = mathutils_.Bits()
    assert var_50 == Bits("0")
    var_51 = var_50.as_int()
    assert var_51 == 0
    with pytest.raises(TypeError):
        var_50.__getitem__(k={})


@pytest.mark.xfail(strict=True)
def test_9():
    var_34 = mathutils_.Bits()
    assert var_34 == Bits("0")
    var_34.__eq__(other=True)
    var_34.from_int(int_=var_34)


def test_10():
    var_0 = mathutils_.Bits.from_bytes(bytes_=b"\x01\x1c\x99\x03\x90*\x0c")
    assert var_0 == Bits("00000001000111001001100100000011100100000010101000001100")


@pytest.mark.xfail(strict=True)
def test_11():
    mathutils_.Bits.from_hex(hex=b"")


@pytest.mark.xfail(strict=True)
def test_12():
    var_27 = mathutils_.Bits()
    assert var_27 == Bits("0")
    var_38 = var_27.__getitem__(k=-1985)
    assert var_38 is False
    mathutils_.Bits.from_list(list_=var_38)


def test_13():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")


def test_14():
    var_43 = mathutils_.floor(x=0)
    assert var_43 == 0


def test_15():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    var_27 = mathutils_.floor(x=417, options=var_25)
    assert var_27 is False


@pytest.mark.xfail(strict=True)
def test_16():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    var_26 = var_25.__eq__(other="]-W")
    var_25.__rshift__(other=var_26)


def test_17():
    var_46 = mathutils_.Bits()
    assert var_46 == Bits("0")
    var_46.__or__(other=(-2765, "x`|75eBNH[?*&`;"))


def test_18():
    var_5 = mathutils_.Bits()
    assert var_5 == Bits("0")
    var_5.__and__(
        other="BarrelList,Add an iterable of values underneath a specific key, preserving\n        any values already under that key.\n\n        >>> omd = OrderedMultiDict([('a', -1)])\n        >>> omd.addlist('a', range(3))\n        >>> omd\n        OrderedMultiDict([('a', -1), ('a', 0), ('a', 1), ('a', 2)])\n\n        Called ``addlist`` for consistency with :meth:`getlist`, but\n        tuples and other sequences and iterables work.\n        ,bacillus,\n    MultiReplace is a tool for doing multiple find/replace actions in one pass.\n\n    Given a mapping of values to be replaced it allows for all of the matching\n    values to be replaced in a single pass which can save a lot of performance\n    on very large strings. In addition to simple replace, it also allows for\n    replacing based on regular expressions.\n\n    Keyword Arguments:\n\n    :type regex: bool\n    :param regex: Treat search keys as regular expressions [Default: False]\n    :type flags: int\n    :param flags: flags to pass to the regex engine during compile\n\n    Dictionary Usage::\n\n        from boltons import strutils\n        s = strutils.MultiReplace({\n            'foo': 'zoo',\n            'cat': 'hat',\n            'bat': 'kraken'\n        })\n        new = s.sub('The foo bar cat ate a bat')\n        new == 'The zoo bar hat ate a kraken'\n\n    Iterable Usage::\n\n        from boltons import strutils\n        s = strutils.MultiReplace([\n            ('foo', 'zoo'),\n            ('cat', 'hat'),\n            ('bat', 'kraken)'\n        ])\n        new = s.sub('The foo bar cat ate a bat')\n        new == 'The zoo bar hat ate a kraken'\n\n\n    The constructor can be passed a dictionary or other mapping as well as\n    an iterable of tuples. If given an iterable, the substitution will be run\n    in the order the replacement values are specified in the iterable. This is\n    also true if it is given an OrderedDict. If given a dictionary then the\n    order will be non-deterministic::\n\n        >>> 'foo bar baz'.replace('foo', 'baz').replace('baz', 'bar')\n        'bar bar bar'\n        >>> m = MultiReplace({'foo': 'baz', 'baz': 'bar'})\n        >>> m.sub('foo bar baz')\n        'baz bar bar'\n\n    This is because the order of replacement can matter if you're inserting\n    something that might be replaced by a later substitution. Pay attention and\n    if you need to rely on order then consider using a list of tuples instead\n    of a dictionary.\n    "
    )


def test_19():
    var_22 = mathutils_.Bits.from_bin(bin=2)
    assert var_22 == Bits("10")


def test_20():
    with pytest.raises(ValueError):
        mathutils_.Bits(val=b"\n", len_=b"")


def test_21():
    var_25 = mathutils_.Bits(len_=-1549.93)
    assert isinstance(var_25, mathutils_.Bits)
    with pytest.raises(ValueError):
        mathutils_.floor(x=417, options=var_25)


def test_22():
    var_49 = mathutils_.clamp(x=-2388)
    assert var_49 == -2388


def test_23():
    var_25 = mathutils_.Bits(len_=-1549.93)
    assert isinstance(var_25, mathutils_.Bits)
    with pytest.raises(TypeError):
        var_25.__getitem__(k=None)


def test_24():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    with pytest.raises(TypeError):
        var_25.__getitem__(k={593.56, var_25})


def test_25():
    var_49 = mathutils_.ceil(x=1801.52, options={1479.07, -50.02, 1986})
    assert var_49 == 1986


def test_26():
    var_49 = mathutils_.clamp(x=True)
    assert var_49 is True
    var_50 = mathutils_.Bits()
    assert var_50 == Bits("0")
    var_51 = var_50.__repr__()
    assert var_51 == "Bits('0')"


def test_27():
    var_27 = mathutils_.Bits(val=[])
    assert len(var_27) == 0
    var_40 = var_27.__eq__(other=var_27)
    assert var_40 is True


def test_28():
    var_25 = mathutils_.Bits(val=[])
    assert len(var_25) == 0
    var_25.__and__(
        other="BarrelList,Add an iterable of values underneath a specific key, preserving\n        any values already under that key.\n\n        >>> omd = OrderedMultiDict([('a', -1)])\n        >>> omd.addlist('a', range(3))\n        >>> omd\n        OrderedMultiDict([('a', -1), ('a', 0), ('a', 1), ('a', 2)])\n\n        Called ``addlist`` for consistency with :meth:`getlist`, but\n        tuples and other sequences and iterables work.\n        ,bacillus,\n    MultiReplace is a tool for doing multiple find/replace actions in one pass.\n\n    Given a mapping of values to be replaced it allows for all of the matching\n    values to be replaced in a single pass which can save a lot of performance\n    on very large strings. In addition to simple replace, it also allows for\n    replacing based on regular expressions.\n\n    Keyword Arguments:\n\n    :type regex: bool\n    :param regex: Treat search keys as regular expressions [Default: False]\n    :type flags: int\n    :param flags: flags to pass to the regex engine during compile\n\n    Dictionary Usage::\n\n        from boltons import strutils\n        s = strutils.MultiReplace({\n            'foo': 'zoo',\n            'cat': 'hat',\n            'bat': 'kraken'\n        })\n        new = s.sub('The foo bar cat ate a bat')\n        new == 'The zoo bar hat ate a kraken'\n\n    Iterable Usage::\n\n        from boltons import strutils\n        s = strutils.MultiReplace([\n            ('foo', 'zoo'),\n            ('cat', 'hat'),\n            ('bat', 'kraken)'\n        ])\n        new = s.sub('The foo bar cat ate a bat')\n        new == 'The zoo bar hat ate a kraken'\n\n\n    The constructor can be passed a dictionary or other mapping as well as\n    an iterable of tuples. If given an iterable, the substitution will be run\n    in the order the replacement values are specified in the iterable. This is\n    also true if it is given an OrderedDict. If given a dictionary then the\n    order will be non-deterministic::\n\n        >>> 'foo bar baz'.replace('foo', 'baz').replace('baz', 'bar')\n        'bar bar bar'\n        >>> m = MultiReplace({'foo': 'baz', 'baz': 'bar'})\n        >>> m.sub('foo bar baz')\n        'baz bar bar'\n\n    This is because the order of replacement can matter if you're inserting\n    something that might be replaced by a later substitution. Pay attention and\n    if you need to rely on order then consider using a list of tuples instead\n    of a dictionary.\n    "
    )
    var_28 = var_25.__and__(other=var_25)
    assert isinstance(var_28, mathutils_.Bits)


def test_29():
    var_55 = mathutils_.Bits(len_=True)
    assert len(var_55) == 1
    var_0 = var_55.__eq__(other=var_55)
    assert var_0 is True


def test_30():
    var_34 = mathutils_.Bits()
    assert var_34 == Bits("0")
    var_34.__eq__(other=var_34)
    var_35 = var_34.__or__(other=var_34)
    assert var_35 == Bits("0")


def test_31():
    var_43 = mathutils_.floor(x=0)
    assert var_43 == 0
    with pytest.raises(ValueError):
        mathutils_.Bits(val=-765, len_=mathutils_.ceil)


def test_32():
    with pytest.raises(TypeError):
        mathutils_.Bits(val=[257, False, 335], len_=(1292.9,))


def test_33():
    with pytest.raises(ValueError):
        mathutils_.ceil(x={}, options=set())


def test_34():
    with pytest.raises(ValueError):
        mathutils_.Bits(val=8, len_=2)


def test_35():
    var_47 = mathutils_.Bits(val=524)
    assert var_47 == Bits("1000001100")
    var_47.__eq__(other="9>+G&>7`Q")
    var_52 = mathutils_.Bits()
    assert var_52 == Bits("0")
    var_52.__eq__(other=var_47)
    var_53 = var_52.as_bin()
    assert var_53 == "0"
    var_54 = mathutils_.Bits()
    var_54.as_list()
