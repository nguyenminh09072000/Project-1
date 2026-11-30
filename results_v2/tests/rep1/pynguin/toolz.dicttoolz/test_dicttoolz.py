#  This file was automatically generated using Pynguin.

import pytest
import sys
import toolz.dicttoolz

dicttoolz_ = sys.modules["toolz.dicttoolz"]


def test_0():
    dicttoolz_.merge()


def test_1():
    dicttoolz_.get_in(keys=None, coll=10)


def test_2():
    dicttoolz_.valmap(func=complex(-4322.7169637, -285.7987), d={})


def test_3():
    dicttoolz_.keymap(func=3, d={})


def test_4():
    dicttoolz_.assoc(d=(), key=True, value=b"W\xc9e\xcb\x9e")


def test_5():
    with pytest.raises(TypeError):
        dicttoolz_.get_in(
            keys=bytes,
            coll={},
            no_default=b"\xc2\x12r\x88\xabW\x8fE\xba\\o\x9fC\xe9D\xbf%",
        )


def test_6():
    dicttoolz_.itemmap(func=b"\xd6", d={})


def test_7():
    dicttoolz_.itemfilter(
        predicate=lambda *args, **kwargs: "SK",
        d={
            " Like ``is_partial_args`` for the given signature spec": "\n2\"UP3VD]wi'#$`I/T#"
        },
    )


def test_8():
    dicttoolz_.assoc_in(d=[], keys={"pypy_version_info", "join", 4.8}, value=[False])


def test_9():
    dicttoolz_.merge_with(func=hash)


def test_10():
    dicttoolz_.dissoc(d={"remove": "itervalues"})


def test_11():
    dicttoolz_.dissoc(d="")


def test_12():
    var_52 = dicttoolz_.itemfilter(
        predicate=lambda *args, **kwargs: "SK",
        d={
            " Like ``is_partial_args`` for the given signature spec": "\n2\"UP3VD]wi'#$`I/T#"
        },
    )
    dicttoolz_.keyfilter(predicate=lambda *args, **kwargs: "flush_partial", d=var_52)


def test_13():
    dicttoolz_.keyfilter(predicate=None, d={})


def test_14():
    dicttoolz_.valfilter(predicate=set(), d={})


def test_15():
    var_52 = dicttoolz_.itemfilter(
        predicate=lambda *args, **kwargs: "SK",
        d={
            " Like ``is_partial_args`` for the given signature spec": "\n2\"UP3VD]wi'#$`I/T#"
        },
    )
    var_61 = bool
    dicttoolz_.valfilter(predicate=var_61, d=var_52)


@pytest.mark.xfail(strict=True)
def test_16():
    var_51 = dicttoolz_.dissoc(d={"remove": "itervalues"})
    dicttoolz_.merge_with(var_51, **var_51)


@pytest.mark.xfail(strict=True)
def test_17():
    dicttoolz_.merge(*["dX5M66w-V&}A!xyk"])


def test_18():
    var_51 = dicttoolz_.dissoc(d={"remove": "itervalues"})
    dicttoolz_.assoc_in(d=var_51, keys=var_51, value=var_51)


def test_19():
    var_67 = ["F_8ss);ds0NZFu:", -1377.69]
    dicttoolz_.dissoc(
        {
            " Count elements of a collection by a key function\n\n    >>> countby(len, ['cat', 'mouse', 'dog'])\n    {3: 2, 5: 1}\n\n    >>> def iseven(x): return x % 2 == 0\n    >>> countby(iseven, [1, 2, 3])  # doctest:+SKIP\n    {True: 1, False: 2}\n\n    See Also:\n        groupby\n    ": 1244.84,
            "__no__pad__": " Retrieve the next n elements of a sequence\n\n    Returns a tuple of the first n elements and an iterable equivalent\n    to the original, still having the elements retrieved.\n\n    >>> seq = [0, 1, 2, 3, 4]\n    >>> first_two, seq = peekn(2, seq)\n    >>> first_two\n    (0, 1)\n    >>> list(seq)\n    [0, 1, 2, 3, 4]\n    ",
            "{}() got an unexpected keyword argument '{}'": -2399,
        },
        *var_67
    )


@pytest.mark.xfail(strict=True)
def test_20():
    dicttoolz_.merge_with([True, False, True], *{-1352})


@pytest.mark.xfail(strict=True)
def test_21():
    var_67 = ["j2AT"]
    dicttoolz_.merge_with(b"\xabC\x1b\x81\x92\xb6h", *var_67)


@pytest.mark.xfail(strict=True)
def test_22():
    dicttoolz_.merge(*[-188.39])


@pytest.mark.xfail(strict=True)
def test_23():
    var_51 = dicttoolz_.dissoc(
        d={
            "values": True,
            " Does a function have only n positional arguments?\n\n    This function relies on introspection and does not call the function.\n    Returns None if validity can't be determined.\n\n    >>> def f(x):\n    ...     return x\n    >>> is_arity(1, f)\n    True\n    >>> def g(x, y=1):\n    ...     return x + y\n    >>> is_arity(1, g)\n    False\n    ": True,
            " Filter items in dictionary by value\n\n    >>> iseven = lambda x: x % 2 == 0\n    >>> d = {1: 2, 2: 3, 3: 4, 4: 5}\n    >>> valfilter(iseven, d)\n    {1: 2, 3: 4}\n\n    See Also:\n        keyfilter\n        itemfilter\n        valmap\n    ": 327.68,
        }
    )
    dicttoolz_.assoc_in(d=var_51, keys=var_51, value=var_51)


@pytest.mark.xfail(strict=True)
def test_24():
    var_51 = dicttoolz_.merge_with(func=())
    var_73 = [var_51, var_51, -708.17, var_51, 3028]
    dicttoolz_.merge_with(b"\xabC\x1b\x81\x92\xb6h", *var_73)


def test_25():
    var_51 = dicttoolz_.dissoc(d={"remove": "itervalues"})
    var_62 = lambda *args, **kwargs: 0
    dicttoolz_.keyfilter(predicate=var_62, d=var_51)


def test_26():
    dicttoolz_.itemfilter(
        predicate=lambda *args, **kwargs: "",
        d={
            "_sigspec": False,
            "__init__() takes at least 2 arguments (1 given)": True,
            " The first n elements of a sequence\n\n    >>> list(take(2, [10, 20, 30, 40, 50]))\n    [10, 20]\n\n    See Also:\n        drop\n        tail\n    ": "=jH",
        },
    )


def test_27():
    var_52 = dicttoolz_.itemfilter(
        predicate=lambda *args, **kwargs: "SK",
        d={
            " Like ``is_partial_args`` for the given signature spec": "\n2\"UP3VD]wi'#$`I/T#"
        },
    )
    var_74 = lambda *args, **kwargs: []
    dicttoolz_.valfilter(predicate=var_74, d=var_52)


def test_28():
    var_67 = ["F_8ss);ds0NZFu:"]
    dicttoolz_.dissoc(
        {
            " Count elements of a collection by a key function\n\n    >>> countby(len, ['cat', 'mouse', 'dog'])\n    {3: 2, 5: 1}\n\n    >>> def iseven(x): return x % 2 == 0\n    >>> countby(iseven, [1, 2, 3])  # doctest:+SKIP\n    {True: 1, False: 2}\n\n    See Also:\n        groupby\n    ": 1244.84,
            "__no__pad__": " Retrieve the next n elements of a sequence\n\n    Returns a tuple of the first n elements and an iterable equivalent\n    to the original, still having the elements retrieved.\n\n    >>> seq = [0, 1, 2, 3, 4]\n    >>> first_two, seq = peekn(2, seq)\n    >>> first_two\n    (0, 1)\n    >>> list(seq)\n    [0, 1, 2, 3, 4]\n    ",
            "{}() got an unexpected keyword argument '{}'": -2399,
        },
        *var_67
    )


@pytest.mark.xfail(strict=True)
def test_29():
    var_51 = {"attrgetter": -895.64, "__qualname__": 423.89}
    var_73 = [
        var_51,
        var_51,
        var_51,
        "filter",
        "excepts: Like ``is_partial_args`` for builtins in our ``signatures`` registry:assoc:isdistinct",
        var_51,
        -691,
        1,
        var_51,
        1,
        2941.87,
        1870.2,
        var_51,
        "-!0U",
        24,
        var_51,
        var_51,
        var_51,
        var_51,
        True,
        var_51,
        "d'.kJ]",
        var_51,
        "@l{g",
        var_51,
        var_51,
        True,
        var_51,
    ]
    dicttoolz_.merge_with(b"\xabC\x1b\x81\x92\xb6h", *var_73)


@pytest.mark.xfail(strict=True)
def test_30():
    var_67 = ["__no__pad__"]
    dicttoolz_.dissoc(
        {
            " Count elements of a collection by a key function\n\n    >>> countby(len, ['cat', 'mouse', 'dog'])\n    {3: 2, 5: 1}\n\n    >>> def iseven(x): return x % 2 == 0\n    >>> countby(iseven, [1, 2, 3])  # doctest:+SKIP\n    {True: 1, False: 2}\n\n    See Also:\n        groupby\n    ": 1244.84,
            "__no__pad__": " Retrieve the next n elements of a sequence\n\n    Returns a tuple of the first n elements and an iterable equivalent\n    to the original, still having the elements retrieved.\n\n    >>> seq = [0, 1, 2, 3, 4]\n    >>> first_two, seq = peekn(2, seq)\n    >>> first_two\n    (0, 1)\n    >>> list(seq)\n    [0, 1, 2, 3, 4]\n    ",
            "{}() got an unexpected keyword argument '{}'": -2399,
        },
        *var_67
    )
    dicttoolz_.get_in(keys=True, coll=complex(279.164, 538.0))
    dicttoolz_.merge_with(func=list)
    dicttoolz_.merge(*var_67)
