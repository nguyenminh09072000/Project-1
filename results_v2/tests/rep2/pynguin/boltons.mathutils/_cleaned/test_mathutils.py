#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.mathutils

mathutils_ = sys.modules["boltons.mathutils"]
from boltons.mathutils import Bits


@pytest.mark.xfail(strict=True)
def test_0():
    mathutils_.clamp(x="}*]QA2mZ^\t")


def test_1():
    with pytest.raises(ValueError):
        mathutils_.clamp(
            x=complex(-451.239, -2222.3), lower={'7H20{"^@I\rH8M _^'}, upper=set()
        )


def test_2():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")


def test_3():
    var_19 = mathutils_.Bits.from_bytes(bytes_=b"\xcc,\xa2\x87|i\x1e")
    assert var_19 == Bits("11001100001011001010001010000111011111000110100100011110")


def test_4():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_0.__eq__(other=var_0)


def test_5():
    var_19 = mathutils_.Bits.from_bytes(bytes_=b"\xcc,\xa2\x87|i\x1e")
    assert var_19 == Bits("11001100001011001010001010000111011111000110100100011110")
    var_39 = mathutils_.ceil(x=-4104.85, options=var_19)
    assert var_39 is False


def test_6():
    var_26 = mathutils_.Bits.from_list(list_=[])
    assert len(var_26) == 0


@pytest.mark.xfail(strict=True)
def test_7():
    mathutils_.Bits.from_bin(bin=413.41)


def test_8():
    var_1 = mathutils_.Bits()
    assert var_1 == Bits("0")
    var_3 = var_1.__hash__()
    assert var_3 == 0
    var_1.as_list()
    var_1.__eq__(other=var_1)
    var_9 = var_1.__len__()
    assert var_9 == 1


@pytest.mark.xfail(strict=True)
def test_9():
    var_0 = lambda *args, **kwargs: [True, -2906, True]
    var_2 = mathutils_.Bits()
    assert var_2 == Bits("0")
    var_2.__rshift__(other=var_0)


def test_10():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_5 = var_0.as_bin()
    assert var_5 == "0"


def test_11():
    var_19 = mathutils_.ceil(x=6.4758e-319)
    assert var_19 == 1
    var_23 = mathutils_.Bits()
    assert var_23 == Bits("0")
    var_24 = var_23.as_int()
    assert var_24 == 0


@pytest.mark.xfail(strict=True)
def test_12():
    mathutils_.Bits.from_int(int_=())


def test_13():
    var_19 = mathutils_.Bits.from_bytes(bytes_=b"\xcc,\xa2\x87|i\x1e")
    assert var_19 == Bits("11001100001011001010001010000111011111000110100100011110")
    var_23 = mathutils_.Bits()
    assert var_23 == Bits("0")
    var_24 = var_23.__repr__()
    assert var_24 == "Bits('0')"


def test_14():
    var_9 = mathutils_.ceil(x=-4453)
    assert var_9 == -4453


def test_15():
    var_24 = mathutils_.Bits()
    assert var_24 == Bits("0")
    var_25 = var_24.as_hex()
    assert var_25 == "00"
    var_23 = mathutils_.floor(x=2)
    assert var_23 == 2


def test_16():
    var_23 = mathutils_.Bits()
    assert var_23 == Bits("0")
    var_25 = var_23.as_bytes()
    assert var_25 == b"\x00"
    with pytest.raises(TypeError):
        var_23.__getitem__(k=var_23)


def test_17():
    var_13 = mathutils_.Bits.from_bin(bin=[])
    assert len(var_13) == 0


def test_18():
    with pytest.raises(ValueError):
        mathutils_.ceil(x="bD1/A~N[1av$r|", options=[])


def test_19():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_3 = var_0.__len__()
    assert var_3 == 1
    var_0.__or__(other=var_3)


@pytest.mark.xfail(strict=True)
def test_20():
    mathutils_.Bits.from_hex(hex="s#C=6")


def test_21():
    var_38 = mathutils_.Bits(val=b"", len_=False)
    assert len(var_38) == 0
    with pytest.raises(TypeError):
        var_38.__getitem__(k={"PfHSw7", 2})


def test_22():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")
    var_17 = (
        lambda *args, **kwargs: "goose Virtually every Python programmer has used Python for wrangling\ndisk contents, and ``fileutils`` collects solutions to some of the\nmost commonly-found gaps in the standard library.\n scrub"
    )
    var_16.__eq__(other=var_17)
    var_15 = mathutils_.Bits.from_list(list_=[])
    assert len(var_15) == 0


def test_23():
    var_12 = mathutils_.Bits.from_bin(bin=[3, "j{K{\x0b4P5DVS", -1105])
    assert var_12 == Bits("111")


def test_24():
    var_12 = mathutils_.Bits()
    assert var_12 == Bits("0")
    with pytest.raises(TypeError):
        var_12.__getitem__(k=None)


def test_25():
    var_25 = mathutils_.floor(
        x="Takes a list of open files or file-like objects and provides an\n    interface to read from them all contiguously. Like\n    :func:`itertools.chain()`, but for reading files.\n\n       >>> mfr = MultiFileReader(BytesIO(b'ab'), BytesIO(b'cd'), BytesIO(b'e'))\n       >>> mfr.read(3).decode('ascii')\n       u'abc'\n       >>> mfr.read(3).decode('ascii')\n       u'de'\n\n    The constructor takes as many fileobjs as you hand it, and will\n    raise a TypeError on non-file-like objects. A ValueError is raised\n    when file-like objects are a mix of bytes- and text-handling\n    objects (for instance, BytesIO and StringIO).\n    ulimit_softLike dict.update() but add counts instead of replacing them, used\n        to add multiple items in one call.\n\n        Source can be an iterable of keys to add, or a mapping of keys\n        to integer counts.\n        __func__",
        options="pHhZt]*",
    )
    assert var_25 == "H"


@pytest.mark.xfail(strict=True)
def test_26():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_0.__eq__(other=var_0)
    var_2 = var_0.__len__()
    assert var_2 == 1
    var_0.__lshift__(other=-52)


@pytest.mark.xfail(strict=True)
def test_27():
    var_18 = mathutils_.Bits(len_=530.03)
    assert isinstance(var_18, mathutils_.Bits)
    var_15 = var_18.__and__(other=var_18)
    assert isinstance(var_15, mathutils_.Bits)
    mathutils_.floor(x="( \x0beDt=n}")


def test_28():
    var_12 = mathutils_.Bits()
    assert var_12 == Bits("0")
    var_12.__eq__(other=var_12)
    var_14 = var_12.__or__(other=var_12)
    assert var_14 == Bits("0")


def test_29():
    var_0 = mathutils_.Bits.from_int(int_=[])
    assert len(var_0) == 0
    var_1 = mathutils_.Bits()
    assert var_1 == Bits("0")
    var_1.__and__(other=[-510, "0h\n<|\x0bB"])


@pytest.mark.xfail(strict=True)
def test_30():
    var_19 = mathutils_.ceil(x=-317)
    assert var_19 == -317
    mathutils_.Bits.from_list(list_=var_19)


def test_31():
    var_12 = mathutils_.Bits.from_bin(bin=[3, "j{K{\x0b4P5DVS", -1105])
    assert var_12 == Bits("111")
    with pytest.raises(ValueError):
        mathutils_.Bits(val=973, len_=False)


def test_32():
    var_10 = mathutils_.Bits(val=[False, "html2text"])
    assert var_10 == Bits("01")
    var_10.__eq__(other=var_10)


def test_33():
    with pytest.raises(ValueError):
        mathutils_.floor(x=lambda *args, **kwargs: "-Cb)rD5oe(3#iix", options=[])


@pytest.mark.xfail(strict=True)
def test_34():
    var_19 = mathutils_.Bits.from_bytes(bytes_=b"\xcc,\xa2\x87|i\x1e")
    assert var_19 == Bits("11001100001011001010001010000111011111000110100100011110")
    var_23 = mathutils_.Bits()
    assert var_23 == Bits("0")
    var_23.__eq__(other=var_19)
    mathutils_.Bits.from_hex(hex=complex(-1765.0, -4452.0737))
