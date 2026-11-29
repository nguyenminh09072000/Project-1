#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.mathutils

mathutils_ = sys.modules["boltons.mathutils"]
from boltons.mathutils import Bits


def test_0():
    var_30 = mathutils_.clamp(x=1431.61, lower=False)
    assert var_30 == pytest.approx(1431.61, abs=0.01, rel=0.01)


@pytest.mark.xfail(strict=True)
def test_1():
    var_5 = set
    mathutils_.ceil(x=var_5)


def test_2():
    var_21 = mathutils_.floor(x=False)
    assert var_21 == 0


def test_3():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")


def test_4():
    var_43 = mathutils_.Bits.from_bytes(bytes_=b"\x94\xf3\x01")
    assert var_43 == Bits("100101001111001100000001")


def test_5():
    var_36 = mathutils_.Bits()
    assert var_36 == Bits("0")
    var_36.__eq__(other=var_36)


@pytest.mark.xfail(strict=True)
def test_6():
    mathutils_.Bits.from_hex(hex="<ul<R_77:~qQtU")


def test_7():
    var_37 = mathutils_.Bits(len_=-608)
    assert isinstance(var_37, mathutils_.Bits)
    var_47 = var_37.__eq__(other=var_37)
    assert var_47 is True
    var_48 = var_37.__hash__()
    assert var_48 == 0


def test_8():
    var_43 = mathutils_.Bits.from_bytes(bytes_=b"\x94\xf3\x01")
    assert var_43 == Bits("100101001111001100000001")
    var_48 = mathutils_.Bits()
    assert var_48 == Bits("0")
    var_48.as_list()


def test_9():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")
    var_20 = var_16.as_bin()
    assert var_20 == "0"


def test_10():
    var_0 = mathutils_.Bits(len_=-1443)
    assert isinstance(var_0, mathutils_.Bits)
    var_41 = var_0.as_int()
    assert var_41 == 0


@pytest.mark.xfail(strict=True)
def test_11():
    var_37 = mathutils_.Bits(len_=-608)
    assert isinstance(var_37, mathutils_.Bits)
    mathutils_.Bits.from_list(list_=complex(6298.6586, 2605.48356))


def test_12():
    var_16 = mathutils_.Bits()
    assert var_16 == Bits("0")
    var_29 = var_16.as_bytes()
    assert var_29 == b"\x00"
    var_30 = var_16.as_list()
    var_31 = var_16.from_bin(bin=var_30)
    assert var_31 == Bits("0")
    var_16.as_bin()


@pytest.mark.xfail(strict=True)
def test_13():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    mathutils_.Bits.from_bin(bin=False)


def test_14():
    var_28 = mathutils_.Bits(len_=0.75)
    assert isinstance(var_28, mathutils_.Bits)


def test_15():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_42 = mathutils_.ceil(x=-2435.91, options=var_0)
    assert var_42 is False


@pytest.mark.xfail(strict=True)
def test_16():
    var_36 = mathutils_.Bits()
    assert var_36 == Bits("0")
    var_37 = bytes
    var_36.__or__(other=var_37)
    mathutils_.Bits.from_bin(bin="OF1qx2")


def test_17():
    var_0 = mathutils_.Bits(len_=-1443)
    assert isinstance(var_0, mathutils_.Bits)
    var_0.__and__(other=None)


def test_18():
    var_51 = mathutils_.Bits.from_bytes(bytes_=b"I8\xd3")
    assert var_51 == Bits("010010010011100011010011")
    var_61 = mathutils_.Bits()
    assert var_61 == Bits("0")
    var_62 = var_61.as_bytes()
    assert var_62 == b"\x00"


@pytest.mark.xfail(strict=True)
def test_19():
    var_21 = mathutils_.floor(x=-297.75)
    assert var_21 == -298
    var_34 = mathutils_.Bits()
    assert var_34 == Bits("0")
    var_35 = var_34.__repr__()
    assert var_35 == "Bits('0')"
    var_32 = dict
    mathutils_.Bits.from_hex(hex=var_32)


@pytest.mark.xfail(strict=True)
def test_20():
    var_30 = mathutils_.clamp(x=-510, lower=0, upper=3)
    assert var_30 == 0
    var_37 = mathutils_.Bits(val=[])
    assert len(var_37) == 0
    var_37.as_bytes()


def test_21():
    var_28 = mathutils_.Bits()
    assert var_28 == Bits("0")
    with pytest.raises(TypeError):
        var_28.__getitem__(k=var_28)


def test_22():
    var_37 = mathutils_.Bits(len_=-608)
    assert isinstance(var_37, mathutils_.Bits)
    var_37.__eq__(other=[])


@pytest.mark.xfail(strict=True)
def test_23():
    var_0 = mathutils_.Bits()
    assert var_0 == Bits("0")
    var_2 = var_0.__len__()
    assert var_2 == 1
    var_3 = var_0.__repr__()
    assert var_3 == "Bits('0')"
    var_0.from_list(list_=b"\x13\xd2\x96\x90h\xd9~\x82\n")


@pytest.mark.xfail(strict=True)
def test_24():
    var_0 = mathutils_.Bits(len_=-1443)
    assert isinstance(var_0, mathutils_.Bits)
    var_43 = var_0.__eq__(other=var_0)
    assert var_43 is True
    mathutils_.Bits.from_int(int_=set())


@pytest.mark.xfail(strict=True)
def test_25():
    mathutils_.floor(x=dict, options=['3"PM', -70.29])


@pytest.mark.xfail(strict=True)
def test_26():
    var_37 = mathutils_.Bits(len_=-608)
    assert isinstance(var_37, mathutils_.Bits)
    var_37.__lshift__(other={False})


@pytest.mark.xfail(strict=True)
def test_27():
    var_28 = mathutils_.Bits()
    assert var_28 == Bits("0")
    var_28.__rshift__(other=var_28)


def test_28():
    with pytest.raises(ValueError):
        mathutils_.floor(x=0.5, options=b"\x82\x8aS\xb8")


def test_29():
    var_38 = mathutils_.Bits()
    assert var_38 == Bits("0")
    var_35 = var_38.__or__(other=var_38)
    assert var_35 == Bits("0")


def test_30():
    var_21 = mathutils_.floor(x=-297.75)
    assert var_21 == -298
    with pytest.raises(ValueError):
        mathutils_.Bits(val=var_21)


def test_31():
    with pytest.raises(ValueError):
        mathutils_.Bits(
            val="Returns a new subclass of list with named fields.\n\n    >>> Point = namedlist('Point', ['x', 'y'])\n    >>> Point.__doc__                   # docstring for the new class\n    'Point(x, y)'\n    >>> p = Point(11, y=22)             # instantiate with pos args or keywords\n    >>> p[0] + p[1]                     # indexable like a plain list\n    33\n    >>> x, y = p                        # unpack like a regular list\n    >>> x, y\n    (11, 22)\n    >>> p.x + p.y                       # fields also accessible by name\n    33\n    >>> d = p._asdict()                 # convert to a dictionary\n    >>> d['x']\n    11\n    >>> Point(**d)                      # convert from a dictionary\n    Point(x=11, y=22)\n    >>> p._replace(x=100)               # _replace() is like str.replace() but targets named fields\n    Point(x=100, y=22)\n    -flags-Quote the fragment part of the URL. Fragments don't have\n    subdelimiters, so the whole URL fragment can be passed.\n    -Mainly provides recv_until and recv_size. recv, send, sendall, and\n    peek all function as similarly as possible to the built-in socket\n    API.\n\n    This type has been tested against both the built-in socket type as\n    well as those from gevent and eventlet. It also features support\n    for sockets with timeouts set to 0 (aka nonblocking), provided the\n    caller is prepared to handle the EWOULDBLOCK exceptions.\n\n    Args:\n        sock (socket): The connected socket to be wrapped.\n        timeout (float): The default timeout for sends and recvs, in\n            seconds. Set to ``None`` for no timeout, and 0 for\n            nonblocking. Defaults to *sock*'s own timeout if already set,\n            and 10 seconds otherwise.\n        maxsize (int): The default maximum number of bytes to be received\n            into the buffer before it is considered full and raises an\n            exception. Defaults to 32 kilobytes.\n        recvsize (int): The number of bytes to recv for every\n            lower-level :meth:`socket.recv` call. Defaults to *maxsize*.\n\n    *timeout* and *maxsize* can both be overridden on individual socket\n    operations.\n\n    All ``recv`` methods return bytestrings (:class:`bytes`) and can\n    raise :exc:`socket.error`. :exc:`Timeout`,\n    :exc:`ConnectionClosed`, and :exc:`MessageTooLong` all inherit\n    from :exc:`socket.error` and exist to provide better error\n    messages. Received bytes are always buffered, even if an exception\n    is raised. Use :meth:`BufferedSocket.getrecvbuffer` to retrieve\n    partial recvs.\n\n    BufferedSocket does not replace the built-in socket by any\n    means. While the overlapping parts of the API are kept parallel to\n    the built-in :class:`socket.socket`, BufferedSocket does not\n    inherit from socket, and most socket functionality is only\n    available on the underlying socket. :meth:`socket.getpeername`,\n    :meth:`socket.getsockname`, :meth:`socket.fileno`, and others are\n    only available on the underlying socket that is wrapped. Use the\n    ``BufferedSocket.sock`` attribute to access it. See the examples\n    for more information on how to use BufferedSockets with built-in\n    sockets.\n\n    The BufferedSocket is threadsafe, but consider the semantics of\n    your protocol before accessing a single socket from multiple\n    threads. Similarly, once the BufferedSocket is constructed, avoid\n    using the underlying socket directly. Only use it for operations\n    unrelated to messages, e.g., :meth:`socket.getpeername`.\n\n    ",
            len_=-1372.99,
        )


def test_32():
    var_0 = mathutils_.Bits(len_=-1443)
    assert isinstance(var_0, mathutils_.Bits)
    var_42 = abs
    with pytest.raises(ValueError):
        mathutils_.ceil(x=var_42, options=set())


def test_33():
    var_46 = mathutils_.Bits(val=["%C@i*h9D\x0b#"])
    assert var_46 == Bits("1")
    with pytest.raises(TypeError):
        var_46.__getitem__(k=var_46)


def test_34():
    var_32 = mathutils_.Bits()
    assert var_32 == Bits("0")
    var_32.__eq__(other=var_32)
    var_37 = var_32.__and__(other=var_32)
    assert var_37 == Bits("0")
    var_39 = mathutils_.ceil(x=-2435.91, options=var_32)
    assert var_39 is False


@pytest.mark.xfail(strict=True)
def test_35():
    var_38 = mathutils_.Bits()
    assert var_38 == Bits("0")
    var_39 = var_38.__eq__(other=var_38)
    var_40 = mathutils_.floor(x=var_39, options=var_38)
    assert var_40 is False
    var_38.from_int(int_=var_40)


@pytest.mark.xfail(strict=True)
def test_36():
    var_48 = mathutils_.Bits()
    assert var_48 == Bits("0")
    var_48.__eq__(other=var_48)
    var_48.from_int(int_=13229191575625746708, len_=True)


def test_37():
    var_37 = mathutils_.Bits(len_=-608)
    assert isinstance(var_37, mathutils_.Bits)
    var_45 = mathutils_.Bits.from_bytes(bytes_=b"I8\xd3")
    assert var_45 == Bits("010010010011100011010011")
    var_46 = mathutils_.clamp(x=441.83)
    assert var_46 == pytest.approx(441.83, abs=0.01, rel=0.01)
    var_37.__eq__(other=var_45)


def test_38():
    with pytest.raises(ValueError):
        mathutils_.clamp(x=list, lower=True, upper=False)
