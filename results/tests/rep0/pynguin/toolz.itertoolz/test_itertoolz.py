#  This file was automatically generated using Pynguin.

import pytest
import sys
import toolz.itertoolz

itertoolz_ = sys.modules["toolz.itertoolz"]


def test_0():
    itertoolz_.groupby(
        key=itertoolz_.getter, seq=[True, "PY34:__no__default__:__no__default__", 15]
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_1():
    itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"


def test_2():
    var_41 = itertoolz_.isiterable(x=lambda *args, **kwargs: True)
    assert var_41 is False
    assert itertoolz_.no_pad == "__no__pad__"


def test_3():
    itertoolz_.reduceby(key=set(), binop=repr, seq=set(), init=414)
    assert itertoolz_.no_pad == "__no__pad__"


def test_4():
    itertoolz_.reduceby(key=[], binop=lambda *args, **kwargs: [], seq=(True, 3356))
    assert itertoolz_.no_pad == "__no__pad__"


def test_5():
    itertoolz_.pluck(ind=complex(4859.845801, -696.29), seqs={1832})
    assert itertoolz_.no_pad == "__no__pad__"


def test_6():
    itertoolz_.getter(index="OZ EoNbW}~v)")


def test_7():
    var_46 = itertoolz_.join(
        leftkey=[],
        leftseq=b"\x9f\x15\xe3",
        rightkey=complex(-1589.846, 3522.4116948),
        rightseq=[],
        right_default=[0],
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_46)


def test_8():
    var_62 = itertoolz_.join(
        leftkey=tuple,
        leftseq={"__module__": -1259.04},
        rightkey=repr,
        rightseq="groupby:__no__default__,__no__default__:sep: Return a new dict with new key value pair\n\n    New dict has d[key] set to value. Does not modify the initial dictionary.\n\n    >>> assoc({'x': 1}, 'x', 2)\n    {'x': 2}\n    >>> assoc({'x': 1}, 'y', 3)   # doctest: +SKIP\n    {'x': 1, 'y': 3}\n    -thread_last-groupby:__no__default__,__no__default__:sep: Return a new dict with new key value pair\n\n    New dict has d[key] set to value. Does not modify the initial dictionary.\n\n    >>> assoc({'x': 1}, 'x', 2)\n    {'x': 2}\n    >>> assoc({'x': 1}, 'y', 3)   # doctest: +SKIP\n    {'x': 1, 'y': 3}\n    -r",
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.groupby(key=var_62, seq=var_62)


def test_9():
    itertoolz_.random_sample(prob=(), seq=(), random_state=itertoolz_.unique)
    assert itertoolz_.no_pad == "__no__pad__"


def test_10():
    itertoolz_.remove(
        predicate={
            " Variadic version of concat\n\n    >>> list(concatv([], [\"a\"], [\"b\", \"c\"]))\n    ['a', 'b', 'c']\n\n    See also:\n        itertools.chain\n    ": 345,
            "get_in": True,
            "Internal module for better introspection of builtins.\n\nThe main functions are ``is_builtin_valid_args``, ``is_builtin_partial_args``,\nand ``has_unknown_args``.  Other functions in this module support these three.\n\nNotably, we create a ``signatures`` registry to enable introspection of\nbuiltin functions in any Python version.  This includes builtins that\nhave more than one valid signature.  Currently, the registry includes\nbuiltins from ``builtins``, ``functools``, ``itertools``, and ``operator``\nmodules.  More can be added as requested.  We don't guarantee full coverage.\n\nEverything in this module should be regarded as implementation details.\nUsers should try to not use this module directly.\n": 0,
        },
        seq=b"\xec\xbb$,\xbd\x06e\x8f",
    )


def test_11():
    itertoolz_.cons(el={}, seq=itertoolz_.nth)


def test_12():
    itertoolz_.peek(seq="zk_yaq{D|bM")
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_13():
    itertoolz_.reduceby(
        key=True,
        binop=set(),
        seq=lambda *args, **kwargs: "',8+z|w",
        init=lambda *args, **kwargs: 4843,
    )


def test_14():
    {False, 1}
    assert itertoolz_.no_pad == "__no__pad__"
    var_39 = itertoolz_.diff(
        *{
            " Every nth item in seq\n\n    >>> list(take_nth(2, [10, 20, 30, 40, 50]))\n    [10, 30, 50]\n    ": -32.88,
            " Concatenate zero or more iterables, any of which may be infinite.\n\n    An infinite sequence will prevent the rest of the arguments from\n    being included.\n\n    We use chain.from_iterable rather than ``chain(*seqs)`` so that seqs\n    can be a generator.\n\n    >>> list(concat([[], [1], [2, 3]]))\n    [1, 2, 3]\n\n    See also:\n        itertools.chain.from_iterable  equivalent\n    ": 1105,
            "__no__default__": 2396.39,
        }
    )
    next(var_39)


@pytest.mark.xfail(strict=True)
def test_15():
    var_54 = itertoolz_.diff()
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_54)


def test_16():
    var_0 = {False}
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.sliding_window(n=True, seq=[var_0])


@pytest.mark.xfail(strict=True)
def test_17():
    var_5 = itertoolz_.unique(seq=[3255, -182, -2644.14])
    assert itertoolz_.no_pad == "__no__pad__"
    var_7 = itertoolz_.interleave(seqs=var_5)
    next(var_7)


def test_18():
    var_38 = itertoolz_.first(seq=(True,))
    assert var_38 is True
    assert itertoolz_.no_pad == "__no__pad__"


def test_19():
    itertoolz_.iterate(func=True, x={})
    assert itertoolz_.no_pad == "__no__pad__"


def test_20():
    itertoolz_.frequencies(
        seq={
            "A wrapper around a function to catch exceptions and\n    dispatch to a handler.\n\n    This is like a functional try/except block, in the same way that\n    ifexprs are functional if/else blocks.\n\n    Examples\n    --------\n    >>> excepting = excepts(\n    ...     ValueError,\n    ...     lambda a: [1, 2].index(a),\n    ...     lambda _: -1,\n    ... )\n    >>> excepting(1)\n    0\n    >>> excepting(3)\n    -1\n\n    Multiple exceptions and default except clause.\n\n    >>> excepting = excepts((IndexError, KeyError), lambda a: a[0])\n    >>> excepting([])\n    >>> excepting([1])\n    1\n    >>> excepting({})\n    >>> excepting({0: 1})\n    1\n    ": -4334,
            "truth": "4):]+dvzqksp_(C[p4",
            "__doc__": 0,
        }
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_21():
    itertoolz_.mapcat(
        func={"invert": -2934.86, "apply": "__no__default__"},
        seqs=["__no__default__:__no__default__:__no__default__:__no__default__", 0.6],
    )


def test_22():
    itertoolz_.topk(k=2, seq=b"\x10f\xef\xbe_\x0e\xb6%\xd3\xc4\xd7")
    assert itertoolz_.no_pad == "__no__pad__"


def test_23():
    itertoolz_.concatv()


def test_24():
    var_0 = itertoolz_.get(ind="{f}({g})", seq="+e\x0c4", default=-1964.03)
    assert var_0 == pytest.approx(-1964.03, abs=0.01, rel=0.01)
    assert itertoolz_.no_pad == "__no__pad__"


def test_25():
    itertoolz_.pluck(ind=-1255, seqs={1584.14, True, 9}, default={})
    assert itertoolz_.no_pad == "__no__pad__"


def test_26():
    itertoolz_.take(n=None, seq=[1386.42, False])


def test_27():
    itertoolz_.drop(n=None, seq=[])


def test_28():
    itertoolz_.take_nth(n=None, seq=[])


def test_29():
    with pytest.raises(TypeError):
        itertoolz_.get(ind=False, seq=True)


def test_30():
    itertoolz_.groupby(key=[], seq={})
    assert itertoolz_.no_pad == "__no__pad__"


def test_31():
    itertoolz_.peekn(n=1198, seq=(-46.34,))
    assert itertoolz_.no_pad == "__no__pad__"


def test_32():
    var_0 = itertoolz_.concat(seqs=set())
    var_8 = itertoolz_.unique(seq=var_0, key=itertoolz_.unique)
    assert itertoolz_.no_pad == "__no__pad__"
    var_17 = itertoolz_.isdistinct(seq=var_8)
    assert var_17 is True


def test_33():
    itertoolz_.pluck(ind=[], seqs=(1740, 301, 0.0), default=672.16)
    assert itertoolz_.no_pad == "__no__pad__"


def test_34():
    var_18 = itertoolz_.isdistinct(seq=b"\xe8kl\x8fN\x04G\x8a\xd8")
    assert var_18 is True
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_35():
    var_40 = itertoolz_.interleave(seqs=())
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_40)


def test_36():
    itertoolz_.reduceby(
        key=int,
        binop=lambda *args, **kwargs: "reverse",
        seq=b"{n\xc1\xf9\xcb\xder\xf7|k",
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_37():
    itertoolz_.interpose(el=1388, seq="v{&c`\\e=")


def test_38():
    var_0 = itertoolz_.concat(seqs="wqU!*v i[\x0csmJUW~>E")
    var_8 = itertoolz_.unique(seq=var_0, key=itertoolz_.unique)
    assert itertoolz_.no_pad == "__no__pad__"
    var_19 = next(var_8)
    assert var_19 == "w"


def test_39():
    var_5 = itertoolz_.accumulate(
        binop=None, seq=b"\xda\x18\x17n\x025\xa7\xb1>4WYn\xfa\x08"
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_6 = next(var_5)
    assert var_6 == 218


def test_40():
    var_21 = itertoolz_.last(seq={True, True, "DpUN,h7AN."})
    assert var_21 is True
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_41():
    var_40 = itertoolz_.interleave(seqs=lambda *args, **kwargs: [])
    assert itertoolz_.no_pad == "__no__pad__"
    var_44 = itertoolz_.accumulate(binop=("v\n{#FW,vLs!wlc", -2231.46, 0.6), seq=var_40)
    next(var_44)


@pytest.mark.xfail(strict=True)
def test_42():
    var_40 = itertoolz_.interleave(seqs=["&B7e"])
    assert itertoolz_.no_pad == "__no__pad__"
    var_42 = next(var_40)
    assert var_42 == "&"
    var_43 = bool
    itertoolz_.partition(n=var_43, seq=var_43)


def test_43():
    var_21 = itertoolz_.last(seq=(-1565.43, -2309))
    assert var_21 == -2309
    assert itertoolz_.no_pad == "__no__pad__"


def test_44():
    var_4 = itertoolz_.second(seq="LzSt,6V4b4k{t=")
    assert var_4 == "z"
    assert itertoolz_.no_pad == "__no__pad__"


def test_45():
    itertoolz_.groupby(key=b"\x17\x03\x99\x7f1", seq=())
    assert itertoolz_.no_pad == "__no__pad__"


def test_46():
    itertoolz_.getter(index=[2875.6, -1010, -1639.48])


def test_47():
    var_0 = itertoolz_.pluck(ind=[], seqs=(1740, 301, 0.0), default=672.16)
    assert itertoolz_.no_pad == "__no__pad__"
    var_46 = itertoolz_.count(seq=var_0)
    assert var_46 == 3


def test_48():
    var_60 = itertoolz_.count(seq=[True, "!Bcy", 1039.72])
    assert var_60 == 3
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_49():
    itertoolz_.nth(n=[1, -1161, True], seq="@:")


def test_50():
    var_46 = itertoolz_.join(
        leftkey=itertoolz_.interpose,
        leftseq={},
        rightkey=bool,
        rightseq=[4334.2],
        left_default=-770,
        right_default=False,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_46)


@pytest.mark.xfail(strict=True)
def test_51():
    var_46 = itertoolz_.join(
        leftkey=b"|r\x01",
        leftseq=[],
        rightkey=-1552.51,
        rightseq=None,
        left_default=itertoolz_.interpose,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_46)


def test_52():
    var_5 = itertoolz_.accumulate(binop=(False, True), seq=[])
    assert itertoolz_.no_pad == "__no__pad__"
    var_7 = itertoolz_.isdistinct(seq=var_5)
    assert var_7 is True


def test_53():
    var_69 = itertoolz_.nth(
        n=False,
        seq={
            " Partition sequence into tuples of length n\n\n    >>> list(partition(2, [1, 2, 3, 4]))\n    [(1, 2), (3, 4)]\n\n    If the length of ``seq`` is not evenly divisible by ``n``, the final tuple\n    is dropped if ``pad`` is not specified, or filled to length ``n`` by pad:\n\n    >>> list(partition(2, [1, 2, 3, 4, 5]))\n    [(1, 2), (3, 4)]\n\n    >>> list(partition(2, [1, 2, 3, 4, 5], pad=None))\n    [(1, 2), (3, 4), (5, None)]\n\n    See Also:\n        partition_all\n    ": True,
            " Return a new dict with new, potentially nested, key value pair\n\n    >>> purchase = {'name': 'Alice',\n    ...             'order': {'items': ['Apple', 'Orange'],\n    ...                       'costs': [0.50, 1.25]},\n    ...             'credit card': '5555-1234-1234-1234'}\n    >>> assoc_in(purchase, ['order', 'costs'], [0.25, 1.00]) # doctest: +SKIP\n    {'credit card': '5555-1234-1234-1234',\n     'name': 'Alice',\n     'order': {'costs': [0.25, 1.00], 'items': ['Apple', 'Orange']}}\n    ": "]{/'|",
        },
    )
    assert (
        var_69
        == " Partition sequence into tuples of length n\n\n    >>> list(partition(2, [1, 2, 3, 4]))\n    [(1, 2), (3, 4)]\n\n    If the length of ``seq`` is not evenly divisible by ``n``, the final tuple\n    is dropped if ``pad`` is not specified, or filled to length ``n`` by pad:\n\n    >>> list(partition(2, [1, 2, 3, 4, 5]))\n    [(1, 2), (3, 4)]\n\n    >>> list(partition(2, [1, 2, 3, 4, 5], pad=None))\n    [(1, 2), (3, 4), (5, None)]\n\n    See Also:\n        partition_all\n    "
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_54():
    var_65 = itertoolz_.accumulate(
        binop=823.15,
        seq=[-961.47, 0.0, -2761.37],
        initial="__no__default__,__no__default__",
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_66 = next(var_65)
    assert var_66 == "__no__default__,__no__default__"


def test_55():
    var_0 = itertoolz_.concat(seqs="__no__default__")
    var_8 = itertoolz_.unique(seq=var_0)
    assert itertoolz_.no_pad == "__no__pad__"
    var_9 = next(var_8)
    assert var_9 == "_"
    itertoolz_.interpose(el=True, seq=var_8)


@pytest.mark.xfail(strict=True)
def test_56():
    itertoolz_.topk(k=(-1924.88,), seq="not_", key=itertoolz_.reduceby)


@pytest.mark.xfail(strict=True)
def test_57():
    itertoolz_.topk(
        k={
            "partitionby": False,
            "assoc_in": 4,
            " Does a function have keyword arguments?\n\n    This function relies on introspection and does not call the function.\n    Returns None if validity can't be determined.\n\n    >>> def f(x, y=0):\n    ...     return x + y\n\n    >>> has_keywords(f)\n    True\n    ": False,
        },
        seq={"partitionby": False, "isdistinct": "])O4|_ *?q0x/u*5E"},
        key={True},
    )


def test_58():
    var_46 = itertoolz_.join(
        leftkey=[],
        leftseq=(False, 2, 291.81),
        rightkey=itertoolz_.merge_sorted,
        rightseq="V,t`95i\t",
        right_default=itertoolz_.peek,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_46)


def test_59():
    var_0 = itertoolz_.concat(seqs="wqU!*v i[\x0csmJUW~>E")
    var_8 = itertoolz_.unique(seq=var_0, key=itertoolz_.unique)
    assert itertoolz_.no_pad == "__no__pad__"
    var_11 = next(var_8)
    assert var_11 == "w"
    var_17 = itertoolz_.isdistinct(seq=var_8)
    assert var_17 is False


def test_60():
    itertoolz_.get(ind=complex(-3647.50015, 4776.0), seq={}, default=())
    assert itertoolz_.no_pad == "__no__pad__"


def test_61():
    with pytest.raises(KeyError):
        itertoolz_.get(
            ind=None,
            seq={
                "fillvalue": "\\G",
                " Compose functions to operate in series.\n\n    Returns a function that applies other functions in sequence.\n\n    Functions are applied from right to left so that\n    ``compose(f, g, h)(x, y)`` is the same as ``f(g(h(x, y)))``.\n\n    If no arguments are provided, the identity function (f(x) = x) is returned.\n\n    >>> inc = lambda i: i + 1\n    >>> compose(str, inc)(3)\n    '4'\n\n    See Also:\n        compose_left\n        pipe\n    ": -3737.69,
            },
        )


def test_62():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.sliding_window(n=True, seq=var_0)


@pytest.mark.xfail(strict=True)
def test_63():
    var_5 = itertoolz_.unique(seq=())
    assert itertoolz_.no_pad == "__no__pad__"
    var_7 = itertoolz_.interleave(seqs=var_5)
    next(var_7)


def test_64():
    var_46 = itertoolz_.join(
        leftkey=[],
        leftseq=b"\x9f\x15\xe3",
        rightkey=complex(-1589.846, 3522.4116948),
        rightseq=[],
        right_default=[0],
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_69 = itertoolz_.isiterable(x=var_46)
    assert var_69 is True
    itertoolz_.tail(n=var_69, seq=var_46)


@pytest.mark.xfail(strict=True)
def test_65():
    itertoolz_.groupby(
        key=[-1066.84], seq=[1246, "complement-Rk8&\x0bZAcIGc6-__no__default__"]
    )


def test_66():
    itertoolz_.getter(index=[2])
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_67():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_5 = itertoolz_.join(
        leftkey=-1964.03, leftseq={}, rightkey=var_0, rightseq=var_0, left_default=False
    )
    next(var_5)


@pytest.mark.xfail(strict=True)
def test_68():
    var_5 = itertoolz_.accumulate(binop=[], seq=("k4viX9>DN", -1964.03))
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.second(seq=var_5)


def test_69():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_6 = itertoolz_.count(seq=var_0)
    assert var_6 == 0


def test_70():
    itertoolz_.get(ind=[True], seq="p~.[]vBf")
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_71():
    var_46 = itertoolz_.join(
        leftkey=b"|r\x01",
        leftseq=[],
        rightkey=-1552.51,
        rightseq=None,
        left_default=itertoolz_.interpose,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_50 = 0
    var_53 = itertoolz_.partition_all(n=var_50, seq=var_46)
    next(var_53)


@pytest.mark.xfail(strict=True)
def test_72():
    var_46 = itertoolz_.join(
        leftkey=False,
        leftseq={"N"},
        rightkey=[2063],
        rightseq=complex(598.6861, -135.92126),
        left_default=(),
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_50 = 37
    var_53 = itertoolz_.partition_all(n=var_50, seq=var_46)
    next(var_53)


def test_73():
    itertoolz_.get(ind=[], seq=itertoolz_.remove, default="rz\x0c2F9=%Ii=N0RF[YN")
    assert itertoolz_.no_pad == "__no__pad__"


def test_74():
    itertoolz_.get(ind=["flip:MQ,.{eOd", 1386.42], seq={}, default=1)
    assert itertoolz_.no_pad == "__no__pad__"


def test_75():
    itertoolz_.partition(n=False, seq=())
    assert itertoolz_.no_pad == "__no__pad__"


def test_76():
    with pytest.raises(TypeError):
        itertoolz_.get(ind=["!", "AVmMV(aD,}7BM5p_-)", True], seq=None)


def test_77():
    itertoolz_.get(ind=[], seq=2805.53)
    assert itertoolz_.no_pad == "__no__pad__"


def test_78():
    with pytest.raises(TypeError):
        itertoolz_.get(ind=[870.59], seq=b";\x1dw", default=None)


def test_79():
    var_41 = itertoolz_.isiterable(x=b"g\x8ca476?\t\xd0\x90\\\x9b")
    assert var_41 is True
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.partition(n=var_41, seq={var_41, var_41, "itemmap"}, pad=[])


@pytest.mark.xfail(strict=True)
def test_80():
    var_5 = itertoolz_.accumulate(binop=set(), seq={"__no__pad__": 1831})
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.second(seq=var_5)


@pytest.mark.xfail(strict=True)
def test_81():
    var_20 = itertoolz_.random_sample(
        prob=complex(3394.6840512, -5513.268851), seq={"_abs": True}
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.interpose(el=-1244, seq=var_20)


@pytest.mark.xfail(strict=True)
def test_82():
    var_0 = itertoolz_.interleave(seqs="QJ 'Pdh")
    assert itertoolz_.no_pad == "__no__pad__"
    var_1 = next(var_0)
    assert var_1 == "Q"
    var_2 = itertoolz_.last(seq=var_0)
    assert var_2 == "h"
    var_3 = itertoolz_.getter(index={True})
    itertoolz_.cons(
        el=var_3,
        seq="groupby:__no__default__,__no__default__:sep: Return a new dict with new key value pair\n\n    New dict has d[key] set to value. Does not modify the initial dictionary.\n\n    >>> assoc({'x': 1}, 'x', 2)\n    {'x': 2}\n    >>> assoc({'x': 1}, 'y', 3)   # doctest: +SKIP\n    {'x': 1, 'y': 3}\n    ",
    )
    itertoolz_.mapcat(func=var_1, seqs=None)


def test_83():
    var_20 = itertoolz_.cons(el="Rk8&\x0bZAcIGc6", seq="/:Nl<,jz5]}WI7-~B")
    var_22 = itertoolz_.count(seq=var_20)
    assert var_22 == 18
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_84():
    var_21 = itertoolz_.join(
        leftkey=1655,
        leftseq=[],
        rightkey={},
        rightseq=b"\x0b\xf4F\x8b\xcc\x03%c",
        left_default=set(),
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_21)


@pytest.mark.xfail(strict=True)
def test_85():
    var_0 = itertoolz_.pluck(ind=-1255, seqs={1584.14, True, 9}, default={})
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.last(seq=var_0)


@pytest.mark.xfail(strict=True)
def test_86():
    itertoolz_.reduceby(
        key=bool,
        binop={"itemmap": -1231.41},
        seq={True},
        init=lambda *args, **kwargs: [-46.34, True, -1473.35],
    )


@pytest.mark.xfail(strict=True)
def test_87():
    var_46 = itertoolz_.join(
        leftkey=bool,
        leftseq="qK+?q=S$c)8pw|Y[r[^",
        rightkey=list,
        rightseq={"concat": 2270, "join": -2502.84, "__no__pad__": 1508.38},
        left_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.groupby(key=var_46, seq=var_46)


@pytest.mark.xfail(strict=True)
def test_88():
    var_17 = itertoolz_.diff(*["U~\\(fj3bv\x0bpqZa&hN|["])
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_17)


def test_89():
    var_10 = itertoolz_.partition_all(n=3071, seq=b"\xb0_\xe7\xf3J\xbf\xaa\x8f")
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_10)


def test_90():
    var_0 = {
        True,
        "__no__default__,__no__default__ The toolz.compatibility module is no longer needed in Python 3 and has been deprecated. Please import these utilities directly from the standard library. This module will be removed in a future release.",
        True,
    }
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.merge_sorted(*var_0)


@pytest.mark.xfail(strict=True)
def test_91():
    var_0 = {199, False, False}
    assert itertoolz_.no_pad == "__no__pad__"
    var_12 = itertoolz_.merge_sorted(*var_0)
    itertoolz_.isdistinct(seq=var_12)


@pytest.mark.xfail(strict=True)
def test_92():
    var_0 = itertoolz_.pluck(
        ind=-2039.64,
        seqs=set(),
        default={"lGJ", "\\^TXP];eio}fG_.", "valfilter:iterate:keyfilter"},
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.second(seq=var_0)


@pytest.mark.xfail(strict=True)
def test_93():
    var_0 = {
        "__no__default__,__no__default__ The toolz.compatibility module is no longer needed in Python 3 and has been deprecated. Please import these utilities directly from the standard library. This module will be removed in a future release.",
        "p}rq\\_z_SNyL^p",
        -1368,
        "",
    }
    assert itertoolz_.no_pad == "__no__pad__"
    var_17 = itertoolz_.merge_sorted(*var_0)
    itertoolz_.count(seq=var_17)


@pytest.mark.xfail(strict=True)
def test_94():
    var_0 = {
        "__no__default__,__no__default__ The toolz.compatibility module is no longer needed in Python 3 and has been deprecated. Please import these utilities directly from the standard library. This module will be removed in a future release.",
        True,
        "p}rq\\_z_SNyL^p",
        False,
        -1368,
        "TTH5 S2_d\x0b`ov.=",
        "",
    }
    assert itertoolz_.no_pad == "__no__pad__"
    var_17 = itertoolz_.merge_sorted(*var_0)
    itertoolz_.count(seq=var_17)


@pytest.mark.xfail(strict=True)
def test_95():
    var_0 = itertoolz_.concat(
        seqs={
            "sliding_window": 612,
            " Like ``is_partial_args`` for builtins in our ``signatures`` registry": " Is x iterable?\n\n    >>> isiterable([1, 2, 3])\n    True\n    >>> isiterable('abc')\n    True\n    >>> isiterable(5)\n    False\n    -x;\\R09dzvAC|N._[,3-r-identity",
            " Like ``is_valid_args`` for the given signature spec": "nRYS'H\x0b\r5re\"2ABhc",
        }
    )
    var_21 = itertoolz_.frequencies
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.reduceby(key=False, binop=var_21, seq=var_0, init=set())


def test_96():
    var_0 = "lbc}y,1]1i\x0b|55:1v"
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.sliding_window(n=1310, seq=(var_0, var_0))


@pytest.mark.xfail(strict=True)
def test_97():
    var_46 = itertoolz_.join(
        leftkey=itertoolz_.interpose,
        leftseq={},
        rightkey=bool,
        rightseq=[4334.2],
        left_default=-770,
        right_default=False,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_46)
    itertoolz_.peek(seq=var_46)


def test_98():
    var_10 = itertoolz_.partition_all(n=True, seq=b"YT\xfa\xcb\xcd\xf7}\xdc\xfb\t")
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_10)


@pytest.mark.xfail(strict=True)
def test_99():
    var_0 = {
        "__no__default__,__no__default__ The toolz.compatibility module is no longer needed in Python 3 and has been deprecated. Please import these utilities directly from the standard library. This module will be removed in a future release.",
        True,
        "p}rq\\_z_SNyL^p",
        False,
        -1368,
        "TTH5 S2_d\x0b`ov.=",
        "",
        "HfmL;yese9px\x0co|B\n>",
    }
    assert itertoolz_.no_pad == "__no__pad__"
    var_17 = itertoolz_.merge_sorted(*var_0)
    itertoolz_.count(seq=var_17)


@pytest.mark.xfail(strict=True)
def test_100():
    var_0 = {
        "__no__default__,__no__default__ The toolz.compatibility module is no longer needed in Python 3 and has been deprecated. Please import these utilities directly from the standard library. This module will be removed in a future release.",
        True,
        "p}rq\\_z_SNyL^p",
        False,
        -1368,
        "TTH5 S2_d\x0b`ov.=",
        "",
        "HfmL;yese9px\x0co|B\n>",
        -1680,
        1,
    }
    assert itertoolz_.no_pad == "__no__pad__"
    var_17 = itertoolz_.merge_sorted(*var_0)
    itertoolz_.count(seq=var_17)
