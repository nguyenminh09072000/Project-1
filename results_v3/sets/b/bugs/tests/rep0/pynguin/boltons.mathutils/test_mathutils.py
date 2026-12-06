#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.mathutils

mathutils_ = sys.modules["boltons.mathutils"]
from boltons.mathutils import Bits


def test_0():
    var_2 = mathutils_.clamp(x=True)
    assert var_2 is True


def test_1():
    var_23 = mathutils_.ceil(x=-3574.96)
    assert var_23 == -3574


@pytest.mark.xfail(strict=True)
def test_2():
    mathutils_.floor(x=-69)


def test_3():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")


def test_4():
    var_35 = mathutils_.Bits(val=[])
    assert len(var_35) == 0


def test_5():
    var_35 = mathutils_.Bits(val=[])
    assert len(var_35) == 0
    var_23 = var_35.__eq__(other=var_35)
    assert var_23 is True


@pytest.mark.xfail(strict=True)
def test_6():
    mathutils_.Bits.from_hex(hex="VJ:")


def test_7():
    var_25 = mathutils_.floor(x=False, options=1.2921762081488715e-114)
    assert var_25 == 0
    var_69 = mathutils_.Bits()
    assert var_69 == Bits("0")
    var_71 = var_69.from_bytes(bytes_=b"\x93\xc4\x7f\xa5")
    assert var_71 == Bits("10010011110001000111111110100101")
    var_72 = var_69.__hash__()
    assert var_72 == 0
    with pytest.raises(TypeError):
        var_69.__getitem__(k=var_69)


def test_8():
    var_23 = mathutils_.Bits()
    assert var_23 == Bits("0")
    var_23.as_list()
    var_23.__eq__(other=var_23)


def test_9():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")
    var_22 = var_16.__repr__()
    assert var_22 == "Bits('0')"
    var_21 = var_16.__and__(other=var_16)
    assert var_21 == Bits("0")


def test_10():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_1 = var_0.as_bin()
    assert var_1 == "0"
    var_16 = var_0.as_hex()
    assert var_16 == "00"
    var_3 = var_0.as_int()
    assert var_3 == 0
    with pytest.raises(TypeError):
        var_0.__getitem__(k=set())


@pytest.mark.xfail(strict=True)
def test_11():
    var_22 = -5672
    mathutils_.Bits.from_list(list_=var_22)


def test_12():
    var_35 = mathutils_.Bits(val=2610, len_=None)
    assert var_35 == Bits("101000110010")
    var_38 = var_35.__len__()
    var_39 = var_35.from_bytes(bytes_=b"\x93\xc4\x7f\xa5")
    assert var_39 == Bits("10010011110001000111111110100101")
    var_43 = mathutils_.Bits()
    assert var_43 == Bits("0")
    var_35.__eq__(other=var_35)
    var_48 = mathutils_.Bits.from_bin(bin=var_38)
    assert var_48 == Bits("1100")


def test_13():
    var_25 = mathutils_.floor(x=False, options=1.2921762081488715e-114)
    assert var_25 == 0
    var_55 = mathutils_.Bits()
    assert var_55 == Bits("0")
    var_55.__eq__(other=-1734)
    var_60 = var_55.from_bytes(bytes_=b"\x93\xc4\x7f\xa5")
    assert var_60 == Bits("10010011110001000111111110100101")
    with pytest.raises(TypeError):
        var_55.__getitem__(k=lambda *args, **kwargs: "NZiW<(\t0*I")


def test_14():
    with pytest.raises(TypeError):
        mathutils_.Bits(val=repr)


def test_15():
    var_16 = mathutils_.Bits(len_=4)
    assert var_16 == Bits("0000")


def test_16():
    var_22 = mathutils_.Bits()
    assert var_22 == Bits("0")
    var_23 = var_22.__getitem__(k=-376)
    assert var_23 is False


def test_17():
    var_16 = mathutils_.Bits(len_=-1769.01)
    assert isinstance(var_16, mathutils_.Bits)
    var_16.__or__(other="ty4~b;D^~`")


def test_18():
    var_21 = mathutils_.Bits
    var_24 = mathutils_.Bits()
    assert var_24 == Bits("0")
    var_24.__and__(other=var_21)


def test_19():
    var_30 = mathutils_.Bits(val=[False, True, 4907])
    assert var_30 == Bits("011")
    var_31 = var_30.__len__()
    assert var_31 == 3
    var_28 = var_30.as_bytes()
    assert var_28 == b"\x03"
    var_28.__hash__()


def test_20():
    var_22 = mathutils_.Bits()
    assert var_22 == Bits("0")
    var_22.__eq__(other=var_22)
    var_28 = var_22.as_hex()
    assert var_28 == "00"


def test_21():
    var_22 = mathutils_.Bits()
    assert var_22 == Bits("0")
    with pytest.raises(TypeError):
        var_22.__getitem__(k=var_22)


def test_22():
    with pytest.raises(ValueError):
        mathutils_.Bits(val="\n}", len_=5802)


@pytest.mark.xfail(strict=True)
def test_23():
    mathutils_.Bits.from_int(int_=b"A\xef\x97\xfc_K`\x91F\x829)\xe5\x13\xf29")


@pytest.mark.xfail(strict=True)
def test_24():
    var_22 = mathutils_.Bits()
    assert var_22 == Bits("0")
    var_23 = var_22.__getitem__(k=-376)
    assert var_23 is False
    var_22.__lshift__(other=())


def test_25():
    var_37 = mathutils_.floor(x=True, options=complex(1569.16, -1066.619))
    assert var_37 == 1


@pytest.mark.xfail(strict=True)
def test_26():
    var_21 = mathutils_.Bits()
    assert var_21 == Bits("0")
    var_22 = var_21.as_hex()
    assert var_22 == "00"
    var_21.__rshift__(other=var_21)


def test_27():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_0.__eq__(other="Vwn\r:'eN$;O)")


def test_28():
    var_37 = mathutils_.floor(x=True, options=complex(1569.16, -1066.619))
    assert var_37 == 1
    var_38 = mathutils_.Bits()
    assert var_38 == Bits("0")
    var_39 = var_38.as_hex()
    assert var_39 == "00"
    var_40 = var_38.as_bytes()
    assert var_40 == b"\x00"


@pytest.mark.xfail(strict=True)
def test_29():
    mathutils_.ceil(x=[2, True], options="]#ItZ oI?e")


def test_30():
    var_22 = mathutils_.Bits(val=[True, 632.98, False])
    assert var_22 == Bits("110")
    var_22.__eq__(other=var_22)


def test_31():
    with pytest.raises(ValueError):
        mathutils_.ceil(x=-2274, options=b"\n")


def test_32():
    with pytest.raises(ValueError):
        mathutils_.Bits(val=353, len_=-655)


@pytest.mark.xfail(strict=True)
def test_33():
    var_16 = mathutils_.Bits(len_=-1769.01)
    assert isinstance(var_16, mathutils_.Bits)
    var_23 = var_16.__or__(other=var_16)
    assert isinstance(var_23, mathutils_.Bits)
    var_24 = object
    mathutils_.floor(x=var_24)


def test_34():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    with pytest.raises(IndexError):
        var_25.__getitem__(k=95)


@pytest.mark.xfail(strict=True)
def test_35():
    mathutils_.ceil(x=complex(2877.7596872, 559.7438), options=set())


def test_36():
    with pytest.raises(ValueError):
        mathutils_.clamp(
            x=lambda *args, **kwargs: "(-__delattr__", lower=2880.44, upper=False
        )


@pytest.mark.xfail(strict=True)
def test_37():
    var_25 = mathutils_.floor(x=False, options=1.2921762081488715e-114)
    assert var_25 == 0
    var_55 = mathutils_.Bits()
    assert var_55 == Bits("0")
    var_60 = var_55.from_bytes(bytes_=b"\x93\xc4\x7f\xa5")
    assert var_60 == Bits("10010011110001000111111110100101")
    var_55.__eq__(other=var_60)
    var_76 = var_55.as_hex()
    assert var_76 == "00"
    mathutils_.floor(x=list)
