#  This file was automatically generated using Pynguin.

import pytest
import sys
import toolz.itertoolz

itertoolz_ = sys.modules["toolz.itertoolz"]


def test_0():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_41 = itertoolz_.accumulate(
        binop=var_0,
        seq="__no__default__ __no__default__ factory  Every nth item in seq\n\n    >>> list(take_nth(2, [10, 20, 30, 40, 50]))\n    [10, 30, 50]\n    ",
    )
    var_42 = next(var_41)
    assert var_42 == "_"


def test_1():
    itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"


def test_2():
    var_44 = itertoolz_.last(
        seq={
            " Apply func to each sequence in seqs, concatenating results.\n\n    >>> list(mapcat(lambda s: [c.upper() for c in s],\n    ...             [[\"a\", \"b\"], [\"c\", \"d\", \"e\"]]))\n    ['A', 'B', 'C', 'D', 'E']\n    ": True,
            " Can partial(func, *args, **kwargs)(*args2, **kwargs2) be a valid call?\n\n    Returns True *only* if the call is valid or if it is possible for the\n    call to become valid by adding more positional or keyword arguments.\n\n    This function relies on introspection and does not call the function.\n    Returns None if validity can't be determined.\n\n    >>> def add(x, y):\n    ...     return x + y\n\n    >>> is_partial_args(add, (1,), {})\n    True\n    >>> is_partial_args(add, (1, 2), {})\n    True\n    >>> is_partial_args(add, (1, 2, 3), {})\n    False\n    >>> is_partial_args(map, (), {})\n    True\n\n    **Implementation notes**\n    Python 2 relies on ``inspect.getargspec``, which only works for\n    user-defined functions.  Python 3 uses ``inspect.signature``, which\n    works for many more types of callables.\n\n    Many builtins in the standard library are also supported.\n    ": "AV+5J",
        }
    )
    assert (
        var_44
        == " Can partial(func, *args, **kwargs)(*args2, **kwargs2) be a valid call?\n\n    Returns True *only* if the call is valid or if it is possible for the\n    call to become valid by adding more positional or keyword arguments.\n\n    This function relies on introspection and does not call the function.\n    Returns None if validity can't be determined.\n\n    >>> def add(x, y):\n    ...     return x + y\n\n    >>> is_partial_args(add, (1,), {})\n    True\n    >>> is_partial_args(add, (1, 2), {})\n    True\n    >>> is_partial_args(add, (1, 2, 3), {})\n    False\n    >>> is_partial_args(map, (), {})\n    True\n\n    **Implementation notes**\n    Python 2 relies on ``inspect.getargspec``, which only works for\n    user-defined functions.  Python 3 uses ``inspect.signature``, which\n    works for many more types of callables.\n\n    Many builtins in the standard library are also supported.\n    "
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_3():
    itertoolz_.getter(index=b"\x02:\xff\xbe\n\x1c\xad\x1c\x10\x8ebL")


def test_4():
    itertoolz_.topk(
        k=18,
        seq=":W plucks an element or several elements from each item in a sequence.\n\n    ``pluck`` maps ``itertoolz.get`` over a sequence and returns one or more\n    elements of each item in the sequence.\n\n    This is equivalent to running `map(curried.get(ind), seqs)`\n\n    ``ind`` can be either a single string/index or a list of strings/indices.\n    ``seqs`` should be sequence containing sequences or dicts.\n\n    e.g.\n\n    >>> data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]\n    >>> list(pluck('name', data))\n    ['Cheese', 'Pies']\n    >>> list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]]))\n    [(1, 2), (4, 5)]\n\n    See Also:\n        get\n        map\n    ",
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_5():
    itertoolz_.take(n=True, seq={-913, 973})


def test_6():
    itertoolz_.take_nth(
        n=None,
        seq=" Like @property, but returns ``classval`` when used as a class attribute\n\n    Should not be used directly.  Use ``instanceproperty`` instead.\n    ",
    )


def test_7():
    var_30 = itertoolz_.second(seq=b"s\x92\xa2\x9d\xf8\xfdQ\x03b\x11\xbf\xa2\xc0\x96")
    assert var_30 == 146
    assert itertoolz_.no_pad == "__no__pad__"


def test_8():
    var_8 = itertoolz_.last(seq=b"\xdd\x04_\xdb\x99rO\xdf\xf4\x12\xcb*\x80\xd6\xd240")
    assert var_8 == 48
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_9():
    var_0 = itertoolz_.isiterable(x=0)
    assert var_0 is False
    assert itertoolz_.no_pad == "__no__pad__"
    var_1 = itertoolz_.sliding_window
    itertoolz_.groupby(key=var_1, seq=())
    var_3 = itertoolz_.iterate(func=var_1, x=var_1)
    next(var_3)
    var_5 = itertoolz_.accumulate(binop=var_3, seq=var_3)
    next(var_5)


def test_10():
    itertoolz_.peekn(n=False, seq=set())
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_11():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_41 = itertoolz_.accumulate(binop=var_0, seq=var_0)
    next(var_41)


def test_12():
    itertoolz_.groupby(key=[], seq=[2117, -477, -177.25])
    assert itertoolz_.no_pad == "__no__pad__"


def test_13():
    var_28 = itertoolz_.isdistinct(seq=(0.6, 3194.2, False))
    assert var_28 is True
    assert itertoolz_.no_pad == "__no__pad__"


def test_14():
    var_73 = itertoolz_.nth(n=None, seq={"filterfalse": -2194.56, ".": -1247})
    assert var_73 == "filterfalse"
    assert itertoolz_.no_pad == "__no__pad__"


def test_15():
    itertoolz_.pluck(ind=-5001, seqs=[], default=[])
    assert itertoolz_.no_pad == "__no__pad__"


def test_16():
    itertoolz_.remove(predicate=(True, -3484.64), seq=b"\x99\xc8BrV\x14\xdb}\xf8\xca")


def test_17():
    itertoolz_.sliding_window(n=True, seq=b"\xdb\x0b\x97\x8c\xbd\x88\x8e'\x06H\xda")
    assert itertoolz_.no_pad == "__no__pad__"


def test_18():
    itertoolz_.groupby(
        key=itertoolz_.count,
        seq={
            " Add el to beginning of (possibly infinite) sequence seq.\n\n    >>> list(cons(1, [2, 3]))\n    [1, 2, 3]\n    ": False,
            " Return a new dict with new, potentially nested, key value pair\n\n    >>> purchase = {'name': 'Alice',\n    ...             'order': {'items': ['Apple', 'Orange'],\n    ...                       'costs': [0.50, 1.25]},\n    ...             'credit card': '5555-1234-1234-1234'}\n    >>> assoc_in(purchase, ['order', 'costs'], [0.25, 1.00]) # doctest: +SKIP\n    {'credit card': '5555-1234-1234-1234',\n     'name': 'Alice',\n     'order': {'costs': [0.25, 1.00], 'items': ['Apple', 'Orange']}}\n    ": ";3sD'9b JH-;3sD'9b JH-r-PY3",
        },
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_19():
    itertoolz_.pluck(
        ind="mJD$(~]u. Is x iterable?\n\n    >>> isiterable([1, 2, 3])\n    True\n    >>> isiterable('abc')\n    True\n    >>> isiterable(5)\n    False\n    . The sequence following the first n elements\n\n    >>> list(drop(2, [10, 20, 30, 40, 50]))\n    [30, 40, 50]\n\n    See Also:\n        take\n        tail\n    .key",
        seqs=set(),
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_20():
    itertoolz_.peek(seq=("__no__default__.;3sD'9b JH", True))
    assert itertoolz_.no_pad == "__no__pad__"


def test_21():
    itertoolz_.get(
        ind={
            "reduce": 0,
            " Like @property, but returns ``classval`` when used as a class attribute\n\n    Should not be used directly.  Use ``instanceproperty`` instead.\n    ": 3421,
        },
        seq=(),
        default={True, 0},
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_22():
    with pytest.raises(TypeError):
        itertoolz_.get(ind=">4\\AxlZXDh{{B-", seq=complex(-1637.711, -814.0582622))


def test_23():
    itertoolz_.concatv()


@pytest.mark.xfail(strict=True)
def test_24():
    var_0 = itertoolz_.interleave(seqs={3, 0.0, 1370})
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_0)


def test_25():
    var_51 = itertoolz_.first(seq="~I-__get__")
    assert var_51 == "~"
    assert itertoolz_.no_pad == "__no__pad__"


def test_26():
    var_55 = itertoolz_.diff(*"G4[GKxGZ{")
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_55)


@pytest.mark.xfail(strict=True)
def test_27():
    var_42 = itertoolz_.diff()
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_42)


def test_28():
    itertoolz_.cons(el={False, 61, 2488.35}, seq=2449.05)


def test_29():
    itertoolz_.frequencies(seq=())
    assert itertoolz_.no_pad == "__no__pad__"


def test_30():
    itertoolz_.reduceby(key=(), binop=None, seq=())
    assert itertoolz_.no_pad == "__no__pad__"


def test_31():
    itertoolz_.reduceby(
        key=lambda *args, **kwargs: "_qBAufq~dUO%\t`\\'",
        binop={-830.72, -1910.56},
        seq=[True],
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_32():
    lambda *args, **kwargs: []
    assert itertoolz_.no_pad == "__no__pad__"
    var_5 = itertoolz_.unique(seq="__no__default__")
    var_6 = next(var_5)
    assert var_6 == "_"
    var_7 = next(var_5)
    assert var_7 == "n"
    itertoolz_.remove(
        predicate=var_7,
        seq="curry object has incorrect argumentsruniquer__no__default__r;3sD'9b JH",
    )


def test_33():
    itertoolz_.topk(k=True, seq=set(), key=b"\x06\xfbd \x03\xa4\xd7")
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_34():
    itertoolz_.topk(k='|"+=|Z?', seq=0.788548045160999, key=itertoolz_.sliding_window)


def test_35():
    var_12 = itertoolz_.count(seq=b"o\xa6\x0b\x9b\xd1%,#L\xe0\xbc\xcd{\x99\xa0\xd1")
    assert var_12 == 16
    assert itertoolz_.no_pad == "__no__pad__"


def test_36():
    itertoolz_.drop(n=True, seq={})


def test_37():
    var_32 = itertoolz_.partition(n=-1353, seq=())
    assert itertoolz_.no_pad == "__no__pad__"
    var_33 = itertoolz_.count(seq=var_32)
    assert var_33 == 0


@pytest.mark.xfail(strict=True)
def test_38():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_45 = itertoolz_.interleave(
        seqs=(var_0, var_0, "__no__default____no__default__")
    )
    next(var_45)


def test_39():
    var_43 = itertoolz_.isiterable(x=None)
    assert var_43 is False
    assert itertoolz_.no_pad == "__no__pad__"


def test_40():
    itertoolz_.reduceby(key=itertoolz_.tail, binop={3710.48}, seq={})
    assert itertoolz_.no_pad == "__no__pad__"


def test_41():
    itertoolz_.mapcat(func=0.0, seqs={";\\|hzK62\r!mh';", True})


@pytest.mark.xfail(strict=True)
def test_42():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_41 = itertoolz_.accumulate(
        binop=var_0,
        seq="__no__default__ __no__default__ factory  Every nth item in seq\n\n    >>> list(take_nth(2, [10, 20, 30, 40, 50]))\n    [10, 30, 50]\n    ",
    )
    var_42 = next(var_41)
    assert var_42 == "_"
    next(var_41)


def test_43():
    var_51 = itertoolz_.join(
        leftkey=lambda *args, **kwargs: 1136,
        leftseq=(),
        rightkey=itertoolz_.count,
        rightseq="J,R,__no__default__, Like ``is_partial_args`` for the given signature spec",
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.frequencies(seq=var_51)


def test_44():
    var_52 = itertoolz_.join(
        leftkey=(False,),
        leftseq=[],
        rightkey=itertoolz_.unique,
        rightseq=[
            True,
            True,
            "__no__default__  Add el to beginning of (possibly infinite) sequence seq.\n\n    >>> list(cons(1, [2, 3]))\n    [1, 2, 3]\n    r Apply function to values of dictionary\n\n    >>> bills = {\"Alice\": [20, 15, 30], \"Bob\": [10, 35]}\n    >>> valmap(sum, bills)  # doctest: +SKIP\n    {'Alice': 65, 'Bob': 45}\n\n    See Also:\n        keymap\n        itemmap\n    ritemfilterrfrequencies",
        ],
        left_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_52)


def test_45():
    var_52 = itertoolz_.join(
        leftkey=-318,
        leftseq={},
        rightkey=False,
        rightseq=(".V,KPQ\tqo<Vg6-8e", "&", "itemfilter.7"),
        left_default=lambda *args, **kwargs: False,
        right_default=complex(2359.15201, 76.657526),
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_52)


def test_46():
    itertoolz_.frequencies(seq=(2354, -3869.09))
    assert itertoolz_.no_pad == "__no__pad__"


def test_47():
    itertoolz_.partition(n=-1353, seq=())
    assert itertoolz_.no_pad == "__no__pad__"


def test_48():
    var_4 = lambda *args, **kwargs: []
    assert itertoolz_.no_pad == "__no__pad__"
    var_5 = itertoolz_.unique(
        seq={
            " The second element in a sequence\n\n    >>> second('ABC')\n    'B'\n    ": var_4,
            "interleave": var_4,
            "fillvalue": var_4,
        }
    )
    var_6 = next(var_5)
    assert (
        var_6
        == " The second element in a sequence\n\n    >>> second('ABC')\n    'B'\n    "
    )
    var_7 = next(var_5)
    assert var_7 == "interleave"


@pytest.mark.xfail(strict=True)
def test_49():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_41 = itertoolz_.accumulate(binop=var_0, seq=var_0, initial=None)
    next(var_41)
    next(var_41)


def test_50():
    var_93 = itertoolz_.nth(n=-1, seq="t u]J.vOnK^")
    assert var_93 == "^"
    assert itertoolz_.no_pad == "__no__pad__"


def test_51():
    var_47 = itertoolz_.unique(seq=set(), key={1247.09})
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.reduceby(key="E\r^z", binop=-1018.9, seq=var_47)


@pytest.mark.xfail(strict=True)
def test_52():
    var_28 = itertoolz_.isdistinct(seq=(0.6, 3194.2, False))
    assert var_28 is True
    assert itertoolz_.no_pad == "__no__pad__"
    var_32 = itertoolz_.unique(seq=[])
    next(var_32)


def test_53():
    itertoolz_.random_sample(prob=(False,), seq=[True])
    assert itertoolz_.no_pad == "__no__pad__"


def test_54():
    itertoolz_.interpose(el=[], seq=b"\xc7\xdb\xf4\x93\xf3\xe9P\xd9\xb77\x93")


def test_55():
    var_47 = itertoolz_.unique(seq="p(\\u/e", key=lambda *args, **kwargs: 1203)
    assert itertoolz_.no_pad == "__no__pad__"
    var_60 = next(var_47)
    assert var_60 == "p"


def test_56():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_47 = itertoolz_.isdistinct(seq=var_0)
    assert var_47 is True


def test_57():
    var_51 = itertoolz_.join(
        leftkey=[True],
        leftseq=['i&Uttv&8"a"OyQe0f'],
        rightkey=True,
        rightseq=set(),
        right_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_51)


def test_58():
    itertoolz_.reduceby(
        key=itertoolz_.interleave, binop=lambda *args, **kwargs: -575, seq={}, init=bool
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_59():
    itertoolz_.reduceby(key={"keywords": 0.6, "dO/": True}, binop=None, seq=(), init=[])
    assert itertoolz_.no_pad == "__no__pad__"


def test_60():
    var_61 = itertoolz_.partition_all(n=False, seq={"85l{M2QQK8~t("})
    assert itertoolz_.no_pad == "__no__pad__"
    var_73 = itertoolz_.isdistinct(seq=var_61)
    assert var_73 is True


def test_61():
    itertoolz_.getter(index=[1486])
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_62():
    var_51 = itertoolz_.join(
        leftkey=[],
        leftseq={"/}Pay3oC!q", True},
        rightkey=[-835.4, 0.20188509882425587],
        rightseq=set(),
        right_default=itertoolz_.partition_all,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.reduceby(
        key=[], binop=var_51, seq=var_51, init=b"\xc4\xb8\x11y\x82\xa1\xca"
    )


def test_63():
    itertoolz_.reduceby(key=[2489.57, False], binop="iterkeys", seq=[])
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_64():
    var_55 = itertoolz_.diff(*"G4[GKxGZ{")
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.reduceby(
        key=False, binop=complex(-3966.018, 703.645391), seq=var_55, init=object
    )


def test_65():
    var_52 = itertoolz_.join(
        leftkey=-318,
        leftseq={},
        rightkey=False,
        rightseq=(".V,KPQ\tqo<Vg6-8e", "&", "itemfilter.7"),
        left_default=lambda *args, **kwargs: False,
        right_default=complex(2359.15201, 76.657526),
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.reduceby(
        key=lambda *args, **kwargs: False, binop=itertoolz_.remove, seq=var_52
    )


def test_66():
    itertoolz_.get(ind=[], seq=161, default="b\t`c+0d")
    assert itertoolz_.no_pad == "__no__pad__"


def test_67():
    itertoolz_.get(ind=[], seq=itertoolz_.diff)
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_68():
    var_46 = itertoolz_.random_sample(prob="mJD$(~]u", seq=(-3918.44, 1911.65))
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.last(seq=var_46)


def test_69():
    with pytest.raises(TypeError):
        itertoolz_.get(ind=[705.95], seq=complex(2019.657, 1060.87))


def test_70():
    var_51 = itertoolz_.join(
        leftkey=[True],
        leftseq=['i&Uttv&8"a"OyQe0f'],
        rightkey=True,
        rightseq=set(),
        right_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_74 = itertoolz_.isdistinct(seq=var_51)
    assert var_74 is True


def test_71():
    itertoolz_.get(ind=None, seq={}, default=itertoolz_.cons)
    assert itertoolz_.no_pad == "__no__pad__"


def test_72():
    with pytest.raises(KeyError):
        itertoolz_.get(ind=complex(2662.30772, 927.01), seq={})


def test_73():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.partition(n=-1202, seq=var_0, pad=b"\xacv\xeb\xc5\xf3\xbd4\x94")


def test_74():
    var_52 = itertoolz_.join(
        leftkey=(False,),
        leftseq=[],
        rightkey=itertoolz_.unique,
        rightseq=[
            True,
            True,
            "__no__default__  Add el to beginning of (possibly infinite) sequence seq.\n\n    >>> list(cons(1, [2, 3]))\n    [1, 2, 3]\n    r Apply function to values of dictionary\n\n    >>> bills = {\"Alice\": [20, 15, 30], \"Bob\": [10, 35]}\n    >>> valmap(sum, bills)  # doctest: +SKIP\n    {'Alice': 65, 'Bob': 45}\n\n    See Also:\n        keymap\n        itemmap\n    ritemfilterrfrequencies",
        ],
        left_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.frequencies(seq=var_52)


def test_75():
    itertoolz_.get(ind=[False, False], seq=(True, "c"))
    assert itertoolz_.no_pad == "__no__pad__"


def test_76():
    with pytest.raises(TypeError):
        itertoolz_.get(
            ind=[0.5209484070219088, "ZU\\($O>O\trS:L\\", -467.36],
            seq=lambda *args, **kwargs: "QH}Yr!Kg%ge**+_",
            default=b"(\x1b\xe1\x83)\xdf\xa7",
        )


def test_77():
    var_16 = itertoolz_.partition_all(
        n=False, seq=b"\x8f\xfe\x90\xcc\xccV7\x15\xe44\xbf\xba|\r\xd6m"
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.get(ind=[False, 1616.59], seq={}, default=var_16)


@pytest.mark.xfail(strict=True)
def test_78():
    var_50 = lambda *args, **kwargs: False
    assert itertoolz_.no_pad == "__no__pad__"
    var_55 = itertoolz_.pluck(ind=var_50, seqs=set(), default=itertoolz_.second)
    itertoolz_.peek(seq=var_55)


def test_79():
    var_49 = itertoolz_.partition_all(n=True, seq=(-1, 1474))
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_49)


def test_80():
    var_61 = itertoolz_.partition_all(n=5, seq=(0.0,))
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_61)


def test_81():
    var_61 = itertoolz_.partition_all(n=True, seq=[-2081.22, True, 589.79])
    assert itertoolz_.no_pad == "__no__pad__"
    var_73 = itertoolz_.isdistinct(seq=var_61)
    assert var_73 is True


def test_82():
    itertoolz_.pluck(ind=[True], seqs="y LHH|e?M36+", default=False)
    assert itertoolz_.no_pad == "__no__pad__"


def test_83():
    var_36 = itertoolz_.sliding_window(
        n=True,
        seq={
            " Like ``is_partial_args`` for builtins in our ``signatures`` registry": 0.5209484070219088,
            "get": "__no__default__,mJD$(~]u,complement,get",
        },
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_40 = itertoolz_.isdistinct(seq=var_36)
    assert var_40 is True


def test_84():
    var_51 = itertoolz_.join(
        leftkey=[-2713.83, "pA[%!Fes@S]KLc}\x0bg\n", -2032.46],
        leftseq=[],
        rightkey=[],
        rightseq=b"\x14\r\x95\x8c\xac\xda\xcd\x8bdp\xa5",
        right_default={2038.96},
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.reduceby(key=abs, binop=lambda *args, **kwargs: [-583], seq=var_51)


def test_85():
    var_55 = itertoolz_.diff(*"G4[GKxGZ{")
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.frequencies(seq=var_55)


def test_86():
    var_50 = lambda *args, **kwargs: False
    assert itertoolz_.no_pad == "__no__pad__"
    var_55 = itertoolz_.pluck(
        ind=[], seqs=[var_50, -754.82], default=[True, var_50, 1585.0]
    )
    itertoolz_.peek(seq=var_55)


@pytest.mark.xfail(strict=True)
def test_87():
    var_50 = lambda *args, **kwargs: False
    assert itertoolz_.no_pad == "__no__pad__"
    var_55 = itertoolz_.pluck(ind=var_50, seqs="rXzE", default=var_50)
    itertoolz_.peek(seq=var_55)


@pytest.mark.xfail(strict=True)
def test_88():
    var_47 = itertoolz_.unique(seq="p(\\u/e", key=lambda *args, **kwargs: 1203)
    assert itertoolz_.no_pad == "__no__pad__"
    var_60 = next(var_47)
    assert var_60 == "p"
    next(var_47)


def test_89():
    var_65 = itertoolz_.merge_sorted(*"SlvWl&7WZaJ=R\r_S")
    assert itertoolz_.no_pad == "__no__pad__"
    var_66 = itertoolz_.count(seq=var_65)
    assert var_66 == 16


def test_90():
    var_50 = lambda *args, **kwargs: False
    assert itertoolz_.no_pad == "__no__pad__"
    var_55 = itertoolz_.pluck(
        ind=[], seqs=[var_50, -754.82], default=[True, var_50, 1585.0]
    )
    itertoolz_.peek(seq=var_55)
    var_60 = itertoolz_.partition_all(n=True, seq=var_55)
    next(var_60)


def test_91():
    itertoolz_.merge_sorted(*"SlvWl&7WZaJ=R\r_S")
    assert itertoolz_.no_pad == "__no__pad__"


def test_92():
    var_52 = itertoolz_.join(
        leftkey=(False,),
        leftseq=[],
        rightkey=itertoolz_.unique,
        rightseq=[
            True,
            True,
            "__no__default__  Add el to beginning of (possibly infinite) sequence seq.\n\n    >>> list(cons(1, [2, 3]))\n    [1, 2, 3]\n    r Apply function to values of dictionary\n\n    >>> bills = {\"Alice\": [20, 15, 30], \"Bob\": [10, 35]}\n    >>> valmap(sum, bills)  # doctest: +SKIP\n    {'Alice': 65, 'Bob': 45}\n\n    See Also:\n        keymap\n        itemmap\n    ritemfilterrfrequencies",
        ],
        left_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_74 = itertoolz_.diff(*var_52)
    next(var_74)


def test_93():
    var_52 = itertoolz_.join(
        leftkey=(False,),
        leftseq=[],
        rightkey=itertoolz_.unique,
        rightseq=[
            True,
            True,
            "__no__default__  Add el to beginning of (possibly infinite) sequence seq.\n\n    >>> list(cons(1, [2, 3]))\n    [1, 2, 3]\n    r Apply function to values of dictionary\n\n    >>> bills = {\"Alice\": [20, 15, 30], \"Bob\": [10, 35]}\n    >>> valmap(sum, bills)  # doctest: +SKIP\n    {'Alice': 65, 'Bob': 45}\n\n    See Also:\n        keymap\n        itemmap\n    ritemfilterrfrequencies",
        ],
        left_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_78 = itertoolz_.isdistinct(seq=var_52)
    assert var_78 is False


def test_94():
    var_36 = itertoolz_.sliding_window(n=True, seq={"Input must be callable": -782.42})
    assert itertoolz_.no_pad == "__no__pad__"
    var_59 = itertoolz_.partition_all(n=13, seq=var_36)
    next(var_59)


@pytest.mark.xfail(strict=True)
def test_95():
    var_51 = itertoolz_.join(
        leftkey=itertoolz_.merge_sorted,
        leftseq=" Cache a function's result for speedy future evaluation\n\n    Considerations:\n        Trades memory for speed.\n        Only use on pure functions.\n\n    >>> def add(x, y):  return x + y\n    >>> add = memoize(add)\n\n    Or use as a decorator\n\n    >>> @memoize\n    ... def add(x, y):\n    ...     return x + y\n\n    Use the ``cache`` keyword to provide a dict-like object as an initial cache\n\n    >>> @memoize(cache={(1, 2): 3})\n    ... def add(x, y):\n    ...     return x + y\n\n    Note that the above works as a decorator because ``memoize`` is curried.\n\n    It is also possible to provide a ``key(args, kwargs)`` function that\n    calculates keys used for the cache, which receives an ``args`` tuple and\n    ``kwargs`` dict as input, and must return a hashable value.  However,\n    the default key function should be sufficient most of the time.\n\n    >>> # Use key function that ignores extraneous keyword arguments\n    >>> @memoize(key=lambda args, kwargs: args)\n    ... def add(x, y, verbose=False):\n    ...     if verbose:\n    ...         print('Calculating %s + %s' % (x, y))\n    ...     return x + y\n    -mJD$(~]u",
        rightkey=(1014, 2358.29),
        rightseq=itertoolz_.isiterable,
        right_default=itertoolz_.merge_sorted,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.reduceby(key=0.04809800715767443, binop=[], seq=var_51)


@pytest.mark.xfail(strict=True)
def test_96():
    var_70 = itertoolz_.pluck(ind=[True], seqs="y LHH|e?M36+", default=False)
    assert itertoolz_.no_pad == "__no__pad__"
    var_71 = itertoolz_.interleave(seqs=var_70)
    var_72 = next(var_71)
    assert var_72 is False
    itertoolz_.second(seq={"_": False})


def test_97():
    var_112 = lambda *args, **kwargs: "hT@g8pdm\n,|\t"
    assert itertoolz_.no_pad == "__no__pad__"
    var_115 = itertoolz_.join(
        leftkey=var_112,
        leftseq=b"(",
        rightkey=var_112,
        rightseq={"r", True},
        left_default={},
        right_default=complex(1801.868338, -2574.8789),
    )
    next(var_115)
    next(var_115)


def test_98():
    itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.mapcat(func=set(), seqs=("\n",))
    var_132 = lambda *args, **kwargs: True
    var_133 = itertoolz_.join(
        leftkey=var_132, leftseq=[True], rightkey=var_132, rightseq="$!Xq\to\\MF@\r5+as"
    )
    next(var_133)


def test_99():
    itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.mapcat(func=set(), seqs=("\n",))
    var_132 = lambda *args, **kwargs: True
    var_133 = itertoolz_.join(
        leftkey=var_132, leftseq=[True], rightkey=var_132, rightseq="$!Xq\to\\MF@\r5+as"
    )
    next(var_133)
    next(var_133)


@pytest.mark.xfail(strict=True)
def test_100():
    var_151 = itertoolz_.merge_sorted(*b"\xd5\xa7dBgy\x91\x8c\xf6")
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.count(seq=var_151)


@pytest.mark.xfail(strict=True)
def test_101():
    var_151 = itertoolz_.merge_sorted(*b"\xd5\xa7dBgy\x91\x8c\xf6")
    assert itertoolz_.no_pad == "__no__pad__"
    var_169 = itertoolz_.partition_all(n=2360, seq=var_151)
    next(var_169)
