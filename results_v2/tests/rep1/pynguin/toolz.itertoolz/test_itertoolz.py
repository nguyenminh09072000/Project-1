#  This file was automatically generated using Pynguin.

import pytest
import sys
import toolz.itertoolz

itertoolz_ = sys.modules["toolz.itertoolz"]


def test_0():
    itertoolz_.groupby(key=itertoolz_.drop, seq=[])
    assert itertoolz_.no_pad == "__no__pad__"


def test_1():
    itertoolz_.groupby(key=True, seq=())
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_2():
    var_21 = itertoolz_.interleave(seqs=[True, "n:W:i:nth"])
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_21)


def test_3():
    var_8 = itertoolz_.last(
        seq={
            True,
            -2355,
            " Like ``is_valid_args`` for builtins in our ``signatures`` registry",
        }
    )
    assert var_8 == -2355
    assert itertoolz_.no_pad == "__no__pad__"


def test_4():
    var_66 = itertoolz_.nth(n=None, seq={"__get__": "b", ".<\x0c\t1nP\tdi_v;": 3389.87})
    assert var_66 == "__get__"
    assert itertoolz_.no_pad == "__no__pad__"


def test_5():
    itertoolz_.frequencies(
        seq={
            "iterkeys": "merge_withrtruthrrandom_sample",
            " Merge a collection of dictionaries\n\n    >>> merge({1: 'one'}, {2: 'two'})\n    {1: 'one', 2: 'two'}\n\n    Later dictionaries have precedence\n\n    >>> merge({1: 2, 3: 4}, {3: 3, 4: 4})\n    {1: 2, 3: 3, 4: 4}\n\n    See Also:\n        merge_with\n    ": -2928,
            "isdistinct": False,
        }
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_6():
    itertoolz_.reduceby(
        key={"9", "dissoc,__no__default__,__no__default__", True},
        binop=-851.73,
        seq=[],
        init="invert",
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_7():
    itertoolz_.reduceby(
        key=[], binop=complex(-2203.5646705, 2493.8), seq=[0.6077933997757088]
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_8():
    itertoolz_.getter(index={})


def test_9():
    var_61 = itertoolz_.join(
        leftkey=None,
        leftseq={},
        rightkey=[],
        rightseq={
            "memoize": -666.52,
            " Return those items of sequence for which predicate(item) is False\n\n    >>> def iseven(x):\n    ...     return x % 2 == 0\n    >>> list(remove(iseven, [1, 2, 3, 4]))\n    [1, 3]\n    ": 302,
        },
        left_default=2312,
        right_default=complex(2145.895, -685.314378),
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_61)


def test_10():
    var_38 = itertoolz_.join(
        leftkey=itertoolz_.count,
        leftseq=set(),
        rightkey=bool,
        rightseq=('"mOgEO8R-\x0c', -85),
        left_default=-1,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_38)


def test_11():
    var_38 = itertoolz_.join(
        leftkey=4,
        leftseq=set(),
        rightkey=True,
        rightseq={
            " Find the k largest elements of a sequence\n\n    Operates lazily in ``n*log(k)`` time\n\n    >>> topk(2, [1, 100, 10, 1000])\n    (1000, 100)\n\n    Use a key function to change sorted order\n\n    >>> topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len)\n    ('Charlie', 'Alice')\n\n    See also:\n        heapq.nlargest\n    ": 17,
            "A composition of functions": 25.16,
            "?P#]`5] ": False,
        },
        right_default="W",
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.groupby(key="#:_:truth:m", seq=var_38)


def test_12():
    itertoolz_.take_nth(n=3, seq={})


def test_13():
    var_7 = itertoolz_.first(seq=b"\x812\xc4`\xb6\xc5\x88m\xa5")
    assert var_7 == 129
    assert itertoolz_.no_pad == "__no__pad__"


def test_14():
    var_14 = itertoolz_.second(seq="L\x0c YS)q+dg+$(y")
    assert var_14 == "\x0c"
    assert itertoolz_.no_pad == "__no__pad__"


def test_15():
    itertoolz_.interpose(el="TR\x0ci(0BZ!]W,\t?-w\rr", seq="JZ?%F{3_&u+[2")


def test_16():
    itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"


def test_17():
    var_0 = {
        " Update value in a (potentially) nested dictionary\n\n    inputs:\n    d - dictionary on which to operate\n    keys - list or tuple giving the location of the value to be changed in d\n    func - function to operate on that value\n\n    If keys == [k0,..,kX] and d[k0]..[kX] == v, update_in returns a copy of the\n    original dictionary with v replaced by func(v), but does not mutate the\n    original dictionary.\n\n    If k0 is not a key in d, update_in creates nested dictionaries to the depth\n    specified by the keys, with the innermost value set to func(default).\n\n    >>> inc = lambda x: x + 1\n    >>> update_in({'a': 0}, ['a'], inc)\n    {'a': 1}\n\n    >>> transaction = {'name': 'Alice',\n    ...                'purchase': {'items': ['Apple', 'Orange'],\n    ...                             'costs': [0.50, 1.25]},\n    ...                'credit card': '5555-1234-1234-1234'}\n    >>> update_in(transaction, ['purchase', 'costs'], sum) # doctest: +SKIP\n    {'credit card': '5555-1234-1234-1234',\n     'name': 'Alice',\n     'purchase': {'costs': 1.75, 'items': ['Apple', 'Orange']}}\n\n    >>> # updating a value when k0 is not in d\n    >>> update_in({}, [1, 2, 3], str, default=\"bar\")\n    {1: {2: {3: 'bar'}}}\n    >>> update_in({1: 'foo'}, [2, 3, 4], inc, 0)\n    {1: 'foo', 2: {3: {4: 1}}}\n    ": True,
        "9{": 0.6,
        " Private function to aid in introspection compatibly across Python versions.\n\nIf a callable doesn't have a signature (Python 3) or an argspec (Python 2),\nthe signature registry in toolz._signatures is used.\n": True,
        "assoc_in": 4058,
        " Count elements of a collection by a key function\n\n    >>> countby(len, ['cat', 'mouse', 'dog'])\n    {3: 2, 5: 1}\n\n    >>> def iseven(x): return x % 2 == 0\n    >>> countby(iseven, [1, 2, 3])  # doctest:+SKIP\n    {True: 1, False: 2}\n\n    See Also:\n        groupby\n    ": "yu\ty<[&r\t=t\tL]tPh\n",
    }
    assert itertoolz_.no_pad == "__no__pad__"
    var_42 = itertoolz_.join(
        leftkey=itertoolz_.second,
        leftseq=var_0,
        rightkey=lambda *args, **kwargs: "E$iM|;49\\zWfN",
        rightseq=var_0,
    )
    itertoolz_.groupby(key="#:_:truth:m", seq=var_42)


def test_18():
    var_10 = itertoolz_.unique(seq={"partitionby": -1360.16})
    assert itertoolz_.no_pad == "__no__pad__"
    var_12 = next(var_10)
    assert var_12 == "partitionby"


def test_19():
    var_19 = itertoolz_.isdistinct(seq=[2644, False, -986])
    assert var_19 is True
    assert itertoolz_.no_pad == "__no__pad__"


def test_20():
    var_9 = itertoolz_.nth(n=1, seq=b"z\x8fa\xe5")
    assert var_9 == 143
    assert itertoolz_.no_pad == "__no__pad__"


def test_21():
    itertoolz_.get(
        ind="yr\tX!=!#o|%\t^",
        seq=itertoolz_.partition_all,
        default=itertoolz_.random_sample,
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_22():
    itertoolz_.mapcat(func=None, seqs=[2, 2360, "neg"])


def test_23():
    itertoolz_.peekn(n=False, seq=b"\x0e9O\x82mW")
    assert itertoolz_.no_pad == "__no__pad__"


def test_24():
    itertoolz_.get(ind=[], seq=None)
    assert itertoolz_.no_pad == "__no__pad__"


def test_25():
    var_3 = itertoolz_.isiterable(x=True)
    assert var_3 is False
    assert itertoolz_.no_pad == "__no__pad__"


def test_26():
    itertoolz_.random_sample(prob=[], seq=b"q\xf7\x01\xa9\xcd[\x03Z")
    assert itertoolz_.no_pad == "__no__pad__"


def test_27():
    itertoolz_.drop(n=True, seq="n~<iz2=l5o,@")


def test_28():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_4 = itertoolz_.count(seq=var_0)
    assert var_4 == 0


def test_29():
    itertoolz_.take(n=False, seq={True, "z@8dS6L}yL@-<'.e`/", True})


def test_30():
    itertoolz_.peek(seq=b"\x0b[\r\xd1>X5!\xfa\xbc\x1f\x07\xdc}\xaa\xbb\x9a")
    assert itertoolz_.no_pad == "__no__pad__"


def test_31():
    with pytest.raises(TypeError):
        itertoolz_.get(ind=lambda *args, **kwargs: 0, seq=b"(\xb4e\n")


def test_32():
    var_64 = itertoolz_.diff(*"#eL*jT1!L0")
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_64)


@pytest.mark.xfail(strict=True)
def test_33():
    var_3 = itertoolz_.diff()
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_3)


def test_34():
    itertoolz_.concatv()


def test_35():
    itertoolz_.getter(index=[True, False, -147])


def test_36():
    itertoolz_.remove(predicate={}, seq=set())


def test_37():
    itertoolz_.cons(el=-2530, seq=None)


def test_38():
    itertoolz_.getter(index=[])
    assert itertoolz_.no_pad == "__no__pad__"


def test_39():
    itertoolz_.groupby(
        key=False,
        seq={
            "__init__() takes at least 2 arguments (1 given)": 169.65,
            " Repeatedly apply a function func onto an original input\n\n    Yields x, then func(x), then func(func(x)), then func(func(func(x))), etc..\n\n    >>> def inc(x):  return x + 1\n    >>> counter = iterate(inc, 0)\n    >>> next(counter)\n    0\n    >>> next(counter)\n    1\n    >>> next(counter)\n    2\n\n    >>> double = lambda x: x * 2\n    >>> powers_of_two = iterate(double, 1)\n    >>> next(powers_of_two)\n    1\n    >>> next(powers_of_two)\n    2\n    >>> next(powers_of_two)\n    4\n    >>> next(powers_of_two)\n    8\n    ": -1309.87,
            " The nth element in a sequence\n\n    >>> nth(1, 'ABC')\n    'B'\n    ": "Internal module for better introspection of builtins.\n\nThe main functions are ``is_builtin_valid_args``, ``is_builtin_partial_args``,\nand ``has_unknown_args``.  Other functions in this module support these three.\n\nNotably, we create a ``signatures`` registry to enable introspection of\nbuiltin functions in any Python version.  This includes builtins that\nhave more than one valid signature.  Currently, the registry includes\nbuiltins from ``builtins``, ``functools``, ``itertools``, and ``operator``\nmodules.  More can be added as requested.  We don't guarantee full coverage.\n\nEverything in this module should be regarded as implementation details.\nUsers should try to not use this module directly.\n",
        },
    )
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_40():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_4 = itertoolz_.accumulate(
        binop=itertoolz_.groupby, seq=var_0, initial=itertoolz_.topk
    )
    next(var_4)
    next(var_4)


def test_41():
    var_4 = itertoolz_.get(ind=(True, True), seq={}, default="jo^$H1AA")
    assert var_4 == "jo^$H1AA"
    assert itertoolz_.no_pad == "__no__pad__"


def test_42():
    with pytest.raises(IndexError):
        itertoolz_.get(ind=True, seq=b"U")


def test_43():
    var_7 = itertoolz_.count(seq=[True])
    assert var_7 == 1
    assert itertoolz_.no_pad == "__no__pad__"


def test_44():
    itertoolz_.sliding_window(n=True, seq={2792})
    assert itertoolz_.no_pad == "__no__pad__"


def test_45():
    var_0 = itertoolz_.partition_all(n=True, seq={})
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.frequencies(seq=var_0)


@pytest.mark.xfail(strict=True)
def test_46():
    var_37 = itertoolz_.pluck(
        ind="\x0cFo`b9A#\x0b)*3^-__inv__- Call the function call with the arguments flipped\n\n    This function is curried.\n\n    >>> def div(a, b):\n    ...     return a // b\n    ...\n    >>> flip(div, 2, 6)\n    3\n    >>> div_by_two = flip(div, 2)\n    >>> div_by_two(4)\n    2\n\n    This is particularly useful for built in functions and functions defined\n    in C extensions that accept positional only arguments. For example:\n    isinstance, issubclass.\n\n    >>> data = [1, 'a', 'b', 2, 1.5, object(), 3]\n    >>> only_ints = list(filter(flip(isinstance, int), data))\n    >>> only_ints\n    [1, 2, 3]\n    ",
        seqs=b"\x9d\x0f\xa8'\x17\x1b\xa7",
        default=lambda *args, **kwargs: False,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_38 = itertoolz_.accumulate(binop=None, seq=var_37)
    next(var_38)


def test_47():
    itertoolz_.pluck(
        ind=lambda *args, **kwargs: -1121, seqs={}, default=itertoolz_.isdistinct
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_48():
    itertoolz_.get(ind=[False], seq="m")
    assert itertoolz_.no_pad == "__no__pad__"


def test_49():
    itertoolz_.topk(k=False, seq={171.03})
    assert itertoolz_.no_pad == "__no__pad__"


def test_50():
    itertoolz_.merge_sorted(*{"inv": 340, "": True, "__module__": False})
    assert itertoolz_.no_pad == "__no__pad__"


def test_51():
    itertoolz_.pluck(ind=list, seqs={"__module__": True})
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_52():
    var_13 = itertoolz_.interleave(seqs={})
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_13)


def test_53():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_3 = itertoolz_.isdistinct(seq=var_0)
    assert var_3 is True


def test_54():
    itertoolz_.topk(
        k=-1333,
        seq=b"\xcb,\x1f\xc2\x92\xaf\x13\x11x\x97\x86AL\xc2",
        key="w#]W,XZH?%8mj\n])",
    )
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_55():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_4 = itertoolz_.accumulate(binop=var_0, seq=var_0)
    next(var_4)


@pytest.mark.xfail(strict=True)
def test_56():
    var_4 = itertoolz_.iterate(func=None, x=False)
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.count(seq=var_4)


def test_57():
    var_3 = itertoolz_.random_sample(
        prob=1881.92, seq="yb|", random_state=b"\t\xba\xa2\x8d$^#\x1fN\xb8\xfe"
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_6 = itertoolz_.interleave(seqs=var_3)
    var_7 = next(var_6)
    assert var_7 == "y"
    var_4 = itertoolz_.accumulate(binop=var_3, seq=var_3)
    var_5 = next(var_4)
    assert var_5 == "b"


def test_58():
    var_10 = itertoolz_.unique(seq={-2077.67, "_/%NtoNr\x0b", -969})
    assert itertoolz_.no_pad == "__no__pad__"
    var_17 = itertoolz_.last(seq=var_10)
    assert var_17 == -969
    var_18 = itertoolz_.nth(n=0, seq={var_17})
    assert var_18 == -969


def test_59():
    itertoolz_.reduceby(key=set(), binop=bytes, seq={})
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_60():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_4 = itertoolz_.accumulate(binop=var_0, seq=b"\xdax\x00\xec\x84\xa0\xda")
    var_5 = next(var_4)
    assert var_5 == 218
    next(var_4)


def test_61():
    itertoolz_.reduceby(
        key=lambda *args, **kwargs: -1981,
        binop=lambda *args, **kwargs: False,
        seq=b"\xa3\x81\xf9\xb0#\x12J\x93\xa8\xcb\xb4\x12I\xaf|k\x890\x95",
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_62():
    itertoolz_.reduceby(
        key=complex(619.93356, 1632.0),
        binop={
            "__inv__": 2122,
            ' All values in sequence are distinct\n\n    >>> isdistinct([1, 2, 3])\n    True\n    >>> isdistinct([1, 2, 1])\n    False\n\n    >>> isdistinct("Hello")\n    False\n    >>> isdistinct("World")\n    True\n    ': False,
            " A sequence of overlapping subsequences\n\n    >>> list(sliding_window(2, [1, 2, 3, 4]))\n    [(1, 2), (2, 3), (3, 4)]\n\n    This function creates a sliding window suitable for transformations like\n    sliding means / smoothing\n\n    >>> mean = lambda seq: float(sum(seq)) / len(seq)\n    >>> list(map(mean, sliding_window(2, [1, 2, 3, 4])))\n    [1.5, 2.5, 3.5]\n    ": 28.12,
        },
        seq=[],
        init=tuple,
    )
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_63():
    itertoolz_.reduceby(
        key=itertoolz_.interleave,
        binop=[],
        seq=b"P\xa2#\xdbq\xe6|\x01N\xa7\tj\x8b",
        init=itertoolz_.last,
    )


def test_64():
    itertoolz_.get(
        ind=[True, True], seq=b"b5\xc9\xb4\x06\xc3\xcf\xbb\xba\xb8J\x87\x07\xbb"
    )
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_65():
    itertoolz_.reduceby(
        key=True,
        binop=lambda *args, **kwargs: "nbc*SPWx`\r\x0cu<W",
        seq=["PWa?NlG", False, True],
        init=complex(1498.072349, 453.67),
    )


def test_66():
    var_10 = itertoolz_.unique(seq=(True,), key=lambda *args, **kwargs: False)
    assert itertoolz_.no_pad == "__no__pad__"
    var_13 = next(var_10)
    assert var_13 is True


def test_67():
    var_0 = itertoolz_.merge_sorted(*{"inv": 340, "": True, "__module__": False})
    assert itertoolz_.no_pad == "__no__pad__"
    var_19 = itertoolz_.last(seq=var_0)
    assert var_19 == "v"


def test_68():
    with pytest.raises(TypeError):
        itertoolz_.get(
            ind=[-3681.49, True, 607],
            seq=complex(-29.8386, 1072.3934),
            default=("]n/^kbUf1T,A", -1563.99, "2tr${f23:$^rUnT"),
        )


def test_69():
    itertoolz_.get(
        ind=[55, True],
        seq=b"\xa0\xc7\x9a\xd6\x06\xb0\xee\x03\\\xde\xe9he3}a%",
        default=lambda *args, **kwargs: False,
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_70():
    itertoolz_.partition(n=-466, seq="'\r", pad=itertoolz_.interleave)


def test_71():
    var_0 = itertoolz_.merge_sorted(*{"inv": 340, "": True, "__module__": False})
    assert itertoolz_.no_pad == "__no__pad__"
    var_26 = itertoolz_.isdistinct(seq=var_0)
    assert var_26 is False


def test_72():
    var_38 = itertoolz_.join(
        leftkey=itertoolz_.count,
        leftseq=set(),
        rightkey=bool,
        rightseq=('"mOgEO8R-\x0c', -85),
        left_default=-1,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.merge_sorted(*var_38)


@pytest.mark.xfail(strict=True)
def test_73():
    itertoolz_.topk(
        k={
            " Add el to beginning of (possibly infinite) sequence seq.\n\n    >>> list(cons(1, [2, 3]))\n    [1, 2, 3]\n    ": -1326.19,
            " Like ``is_valid_args`` for builtins in our ``signatures`` registry": "",
        },
        seq=itertoolz_.iterate,
        key=itertoolz_.drop,
    )


def test_74():
    var_10 = itertoolz_.unique(
        seq={
            " Return the names of position-only arguments if func has **kwargs": True,
            " Identity function. Return x\n\n    >>> identity(3)\n    3\n    ": 3146.45,
        },
        key=lambda *args, **kwargs: 412,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_24 = next(var_10)
    assert var_24 == " Return the names of position-only arguments if func has **kwargs"
    itertoolz_.frequencies(seq=var_10)


def test_75():
    var_10 = itertoolz_.unique(
        seq=b"\xa2\xde\xa7\t\x9d\xa4\x8b\x1d\xcb\x1d\x8b\xfe\x18\x12"
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_17 = itertoolz_.last(seq=var_10)
    assert var_17 == 18


@pytest.mark.xfail(strict=True)
def test_76():
    itertoolz_.pluck(
        ind=[1586],
        seqs=None,
        default=lambda *args, **kwargs: " Find number of occurrences of each value in seq\n\n    >>> frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])  #doctest: +SKIP\n    {'cat': 3, 'ox': 1, 'pig': 2}\n\n    See Also:\n        countby\n        groupby\n    ",
    )


def test_77():
    var_61 = itertoolz_.join(
        leftkey=None,
        leftseq={},
        rightkey=[],
        rightseq={
            "memoize": -666.52,
            " Return those items of sequence for which predicate(item) is False\n\n    >>> def iseven(x):\n    ...     return x % 2 == 0\n    >>> list(remove(iseven, [1, 2, 3, 4]))\n    [1, 3]\n    ": 302,
        },
        left_default=2312,
        right_default=complex(2145.895, -685.314378),
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.merge_sorted(*var_61)


def test_78():
    itertoolz_.getter(index=[613])
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_79():
    var_0 = itertoolz_.merge_sorted()
    assert itertoolz_.no_pad == "__no__pad__"
    var_23 = itertoolz_.interleave(seqs=[var_0, var_0, var_0])
    next(var_23)


def test_80():
    var_0 = itertoolz_.merge_sorted(*{"inv": 340, "": True, "__module__": False})
    assert itertoolz_.no_pad == "__no__pad__"
    var_28 = itertoolz_.count(seq=var_0)
    assert var_28 == 13


def test_81():
    var_51 = itertoolz_.partition_all(
        n=3, seq=["lambda *args, **kwargs: ", 158, "{m_2X"]
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_51)


def test_82():
    itertoolz_.partition(
        n=False, seq=b"\xba\xb3\xc6\xf9z[\xdd\x9d\x98*\xa9\x04I\xce3\x0bz\xa7\xf8"
    )
    assert itertoolz_.no_pad == "__no__pad__"


def test_83():
    var_51 = itertoolz_.partition_all(n=1348, seq=(-1345,))
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_51)


def test_84():
    var_26 = itertoolz_.first(seq='5]|#j""D\t829WT^aF`')
    assert var_26 == "5"
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.merge_sorted(*var_26)


def test_85():
    var_28 = itertoolz_.partition_all(n=True, seq=[-4199, "/; %<u4Hc/7A`5djFT,"])
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_28)


@pytest.mark.xfail(strict=True)
def test_86():
    var_37 = itertoolz_.pluck(
        ind="\x0cFo`b9A#\x0b)*3^-__inv__- Call the function call with the arguments flipped\n\n    This function is curried.\n\n    >>> def div(a, b):\n    ...     return a // b\n    ...\n    >>> flip(div, 2, 6)\n    3\n    >>> div_by_two = flip(div, 2)\n    >>> div_by_two(4)\n    2\n\n    This is particularly useful for built in functions and functions defined\n    in C extensions that accept positional only arguments. For example:\n    isinstance, issubclass.\n\n    >>> data = [1, 'a', 'b', 2, 1.5, object(), 3]\n    >>> only_ints = list(filter(flip(isinstance, int), data))\n    >>> only_ints\n    [1, 2, 3]\n    ",
        seqs=b"\x9d\x0f\xa8'\x17\x1b\xa7",
        default=lambda *args, **kwargs: False,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.last(seq=var_37)


def test_87():
    itertoolz_.groupby(
        key=[-3],
        seq={
            " Filter items in dictionary by item\n\n    >>> def isvalid(item):\n    ...     k, v = item\n    ...     return k % 2 == 0 and v < 4\n\n    >>> d = {1: 2, 2: 3, 3: 4, 4: 5}\n    >>> itemfilter(isvalid, d)\n    {2: 3}\n\n    See Also:\n        keyfilter\n        valfilter\n        itemmap\n    ": ":a",
            " Return only unique elements of a sequence\n\n    >>> tuple(unique((1, 2, 3)))\n    (1, 2, 3)\n    >>> tuple(unique((1, 2, 1, 3)))\n    (1, 2, 3)\n\n    Uniqueness can be defined by key keyword\n\n    >>> tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len))\n    ('cat', 'mouse')\n    ": -1054.69,
        },
    )
    assert itertoolz_.no_pad == "__no__pad__"


@pytest.mark.xfail(strict=True)
def test_88():
    var_11 = itertoolz_.sliding_window(n=4, seq=())
    assert itertoolz_.no_pad == "__no__pad__"
    var_35 = itertoolz_.pluck(ind=var_11, seqs=var_11, default=-58)
    itertoolz_.interpose(el=False, seq=var_35)


@pytest.mark.xfail(strict=True)
def test_89():
    var_0 = itertoolz_.partition_all(n=2470, seq=set())
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_0)


def test_90():
    var_38 = itertoolz_.join(
        leftkey=lambda *args, **kwargs: "1eD|CLR<2vf.",
        leftseq=b"\xc2",
        rightkey=lambda *args, **kwargs: False,
        rightseq={
            "filterfalse:\x0cFo`b9A#\x0b)*3^": "Zca\rwwQ?",
            "sliding_window": False,
        },
        right_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_38)


def test_91():
    var_38 = itertoolz_.join(
        leftkey=lambda *args, **kwargs: "1eD|CLR<2vf.",
        leftseq=b"\xc2",
        rightkey=lambda *args, **kwargs: False,
        rightseq={
            "filterfalse:\x0cFo`b9A#\x0b)*3^": "Zca\rwwQ?",
            "sliding_window": False,
        },
        right_default=True,
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.groupby(key=[], seq=var_38)


def test_92():
    var_0 = itertoolz_.diff(
        *{"partition_all": True, "frequencies": 3832, "juxt": 1205.97}
    )
    assert itertoolz_.no_pad == "__no__pad__"
    itertoolz_.merge_sorted(*var_0)


@pytest.mark.xfail(strict=True)
def test_93():
    var_67 = itertoolz_.diff(*"?")
    assert itertoolz_.no_pad == "__no__pad__"
    next(var_67)


def test_94():
    var_0 = itertoolz_.diff(
        *{"partition_all": True, "frequencies": 3832, "juxt": 1205.97}
    )
    assert itertoolz_.no_pad == "__no__pad__"
    var_9 = itertoolz_.merge_sorted(*var_0)
    var_12 = itertoolz_.nth(n=True, seq=var_9)
    assert var_12 == "p"


def test_95():
    var_0 = lambda *args, **kwargs: False
    assert itertoolz_.no_pad == "__no__pad__"
    var_1 = itertoolz_.join(
        leftkey=var_0, leftseq="count_T(bz", rightkey=var_0, rightseq=(1542.99,)
    )
    next(var_1)


def test_96():
    var_0 = lambda *args, **kwargs: False
    assert itertoolz_.no_pad == "__no__pad__"
    var_1 = itertoolz_.join(
        leftkey=var_0, leftseq="count_T(bz", rightkey=var_0, rightseq=(1542.99,)
    )
    var_39 = itertoolz_.merge_sorted(*var_1)
    itertoolz_.random_sample(prob=var_0, seq=var_39, random_state=var_1)


def test_97():
    var_0 = itertoolz_.merge_sorted(*{"inv": 340, "": True, "__module__": False})
    assert itertoolz_.no_pad == "__no__pad__"
    var_43 = itertoolz_.partition_all(n=1071, seq=var_0)
    next(var_43)
