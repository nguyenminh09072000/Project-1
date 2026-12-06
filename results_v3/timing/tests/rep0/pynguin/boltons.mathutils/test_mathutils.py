#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.mathutils

mathutils_ = sys.modules["boltons.mathutils"]
from boltons.mathutils import Bits


def test_0():
    var_24 = mathutils_.clamp(x=True)
    assert var_24 is True


def test_1():
    var_23 = mathutils_.ceil(x=3)
    assert var_23 == 3


def test_2():
    var_21 = mathutils_.floor(x=False)
    assert var_21 == 0


def test_3():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")


@pytest.mark.xfail(strict=True)
def test_4():
    mathutils_.Bits.from_int(int_="bN", len_=5.58)


def test_5():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    var_25.__eq__(other=var_25)


@pytest.mark.xfail(strict=True)
def test_6():
    mathutils_.Bits.from_hex(hex=3.0)


def test_7():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_1 = var_0.__hash__()
    assert var_1 == 0


def test_8():
    var_38 = mathutils_.ceil(x=-1687.07)
    assert var_38 == -1687
    var_41 = mathutils_.Bits()
    assert var_41 == Bits("0")
    var_41.as_list()


def test_9():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    var_27 = var_25.as_int()
    assert var_27 == 0
    var_25.__eq__(other=var_25)


@pytest.mark.xfail(strict=True)
def test_10():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    var_27 = var_25.as_int()
    assert var_27 == 0
    var_25.__eq__(other=var_25)
    var_28 = abs
    mathutils_.Bits.from_list(list_=var_28)


@pytest.mark.xfail(strict=True)
def test_11():
    mathutils_.Bits.from_bin(bin=False)


def test_12():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")
    var_22 = var_16.from_bytes(bytes_=b",")
    assert var_22 == Bits("00101100")


def test_13():
    with pytest.raises(TypeError):
        mathutils_.Bits(val=repr)


def test_14():
    var_22 = mathutils_.Bits(len_=True)
    assert len(var_22) == 1


def test_15():
    var_22 = mathutils_.Bits(val=[0, "iYoql0\\>t9O!f", "BcqH"])
    assert var_22 == Bits("011")
    with pytest.raises(TypeError):
        var_22.__getitem__(k=list)


@pytest.mark.xfail(strict=True)
def test_16():
    var_0 = repr
    var_1 = mathutils_.Bits()
    assert var_1 == Bits("0")
    var_25 = var_1.__len__()
    assert var_25 == 1
    var_1.__or__(other=var_0)
    var_1.__and__(other=False)
    mathutils_.Bits.from_bin(bin=False)


def test_17():
    var_27 = mathutils_.Bits()
    assert var_27 == Bits("0")
    var_27.__and__(other=complex(-174.52, -1570.6375583))


def test_18():
    var_22 = mathutils_.Bits()
    assert var_22 == Bits("0")
    var_24 = var_22.__len__()
    assert var_24 == 1
    var_25 = var_22.__getitem__(k=-1522)
    assert var_25 is False


@pytest.mark.xfail(strict=True)
def test_19():
    var_22 = mathutils_.Bits(len_=-485.37)
    assert isinstance(var_22, mathutils_.Bits)
    var_22.as_bytes()


@pytest.mark.xfail(strict=True)
def test_20():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_0.__eq__(other=var_0)
    var_6 = var_0.__repr__()
    assert var_6 == "Bits('0')"
    mathutils_.ceil(x=var_0, options=var_6)


def test_21():
    var_22 = mathutils_.Bits()
    assert var_22 == Bits("0")
    with pytest.raises(TypeError):
        var_22.__getitem__(k=(False, -1933.48))


@pytest.mark.xfail(strict=True)
def test_22():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_2 = var_0.__len__()
    assert var_2 == 1
    var_3 = var_0.__repr__()
    assert var_3 == "Bits('0')"
    var_0.from_list(list_=b"\x13\xd2\x96\x90h\xd9~\x82\n")


@pytest.mark.xfail(strict=True)
def test_23():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_0.__lshift__(other=var_0)


@pytest.mark.xfail(strict=True)
def test_24():
    mathutils_.floor(x=bool, options=complex(440.2, 1022.082))


def test_25():
    var_21 = mathutils_.floor(x=2320.49)
    assert var_21 == 2320
    var_22 = mathutils_.Bits(val=[])
    assert len(var_22) == 0
    var_23 = var_22.__rshift__(other=var_21)
    assert isinstance(var_23, mathutils_.Bits)


@pytest.mark.xfail(strict=True)
def test_26():
    mathutils_.Bits.from_int(int_=None)


def test_27():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    var_25.__eq__(other=b"`\xdd\xd2^\xf3g\xbd'\xa0\xbbfj")


def test_28():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_1 = var_0.__or__(other=var_0)
    assert var_1 == Bits("0")


@pytest.mark.xfail(strict=True)
def test_29():
    mathutils_.ceil(x=-2377.67, options=complex(617.983209, 3155.0))


def test_30():
    var_27 = mathutils_.Bits(len_=210)
    assert var_27 == Bits(
        "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
    )
    var_28 = var_27.__and__(other=var_27)
    assert var_28 == Bits(
        "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
    )
    var_30 = var_27.__or__(other=var_27)
    assert var_30 == Bits(
        "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"
    )


@pytest.mark.xfail(strict=True)
def test_31():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")
    var_22 = var_16.from_bytes(bytes_=b",")
    assert var_22 == Bits("00101100")
    mathutils_.floor(x=var_22, options=var_16)


def test_32():
    with pytest.raises(ValueError):
        mathutils_.floor(x={'7&sE"Cd1', False, 1}, options={})


def test_33():
    with pytest.raises(ValueError):
        mathutils_.ceil(x="BaseFormatField", options=set())


def test_34():
    var_24 = mathutils_.clamp(x=-192)
    assert var_24 == -192
    var_29 = mathutils_.Bits()
    assert var_29 == Bits("0")
    with pytest.raises(ValueError):
        mathutils_.Bits(val=var_24)


def test_35():
    with pytest.raises(ValueError):
        mathutils_.Bits(val=119, len_=-619)


def test_36():
    var_25 = mathutils_.Bits()
    assert var_25 == Bits("0")
    var_28 = var_25.from_bytes(bytes_=b",")
    assert var_28 == Bits("00101100")
    var_25.__eq__(other=var_28)
