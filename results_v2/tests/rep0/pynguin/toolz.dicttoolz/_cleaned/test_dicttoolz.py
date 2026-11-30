#  This file was automatically generated using Pynguin.

import pytest
import sys
import toolz.dicttoolz

dicttoolz_ = sys.modules["toolz.dicttoolz"]


def test_0():
    dicttoolz_.dissoc(d=())


def test_1():
    dicttoolz_.merge()


def test_2():
    dicttoolz_.valmap(func=set(), d={})


def test_3():
    dicttoolz_.assoc(d={}, key=False, value=set())


def test_4():
    dicttoolz_.assoc_in(d=set(), keys=b"\x14\xe1Zf\x08JI", value={})


def test_5():
    dicttoolz_.keymap(
        func={
            "print": True,
            "keys": " Return a new dict with new key value pair\n\n    New dict has d[key] set to value. Does not modify the initial dictionary.\n\n    >>> assoc({'x': 1}, 'x', 2)\n    {'x': 2}\n    >>> assoc({'x': 1}, 'y', 3)   # doctest: +SKIP\n    {'x': 1, 'y': 3}\n    -_partial-count",
        },
        d={},
    )


def test_6():
    dicttoolz_.itemmap(func=bool, d={})


def test_7():
    dicttoolz_.get_in(
        keys=b"Wh.\xc7\x8e\x9dNW`\xef\xden\xd3\x15\xdb\xee\x83\x90\xbb",
        coll=False,
        default=None,
    )


def test_8():
    with pytest.raises(TypeError):
        dicttoolz_.get_in(
            keys=b"G\xa5\xbd\xdf\xd6",
            coll=128,
            default=lambda *args, **kwargs: "x<yW%F3 Nb",
            no_default=1393,
        )


def test_9():
    dicttoolz_.dissoc(
        d={
            " Is x iterable?\n\n    >>> isiterable([1, 2, 3])\n    True\n    >>> isiterable('abc')\n    True\n    >>> isiterable(5)\n    False\n    ": -2822,
            "get": 0.6,
            "reduceby": "__get__: Return only unique elements of a sequence\n\n    >>> tuple(unique((1, 2, 3)))\n    (1, 2, 3)\n    >>> tuple(unique((1, 2, 1, 3)))\n    (1, 2, 3)\n\n    Uniqueness can be defined by key keyword\n\n    >>> tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len))\n    ('cat', 'mouse')\n    ",
        }
    )


def test_10():
    var_14 = dicttoolz_.dissoc(d={"range": "#|*"})
    dicttoolz_.assoc_in(d=var_14, keys=var_14, value=var_14)


def test_11():
    dicttoolz_.merge_with(set())


def test_12():
    dicttoolz_.valfilter(predicate=lambda *args, **kwargs: [], d={"diff": "6"})


def test_13():
    dicttoolz_.keyfilter(predicate=None, d={})


def test_14():
    dicttoolz_.keyfilter(
        predicate=lambda *args, **kwargs: [2377, True],
        d={
            " Perform a simultaneous groupby and reduction\n\n    The computation:\n\n    >>> result = reduceby(key, binop, seq, init)      # doctest: +SKIP\n\n    is equivalent to the following:\n\n    >>> def reduction(group):                           # doctest: +SKIP\n    ...     return reduce(binop, group, init)           # doctest: +SKIP\n\n    >>> groups = groupby(key, seq)                    # doctest: +SKIP\n    >>> result = valmap(reduction, groups)              # doctest: +SKIP\n\n    But the former does not build the intermediate groups, allowing it to\n    operate in much less space.  This makes it suitable for larger datasets\n    that do not fit comfortably in memory\n\n    The ``init`` keyword argument is the default initialization of the\n    reduction.  This can be either a constant value like ``0`` or a callable\n    like ``lambda : 0`` as might be used in ``defaultdict``.\n\n    Simple Examples\n    ---------------\n\n    >>> from operator import add, mul\n    >>> iseven = lambda x: x % 2 == 0\n\n    >>> data = [1, 2, 3, 4, 5]\n\n    >>> reduceby(iseven, add, data)  # doctest: +SKIP\n    {False: 9, True: 6}\n\n    >>> reduceby(iseven, mul, data)  # doctest: +SKIP\n    {False: 15, True: 8}\n\n    Complex Example\n    ---------------\n\n    >>> projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},\n    ...             {'name': 'fight crime', 'state': 'IL', 'cost': 100000},\n    ...             {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},\n    ...             {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]\n\n    >>> reduceby('state',                        # doctest: +SKIP\n    ...          lambda acc, x: acc + x['cost'],\n    ...          projects, 0)\n    {'CA': 1200000, 'IL': 2100000}\n\n    Example Using ``init``\n    ----------------------\n\n    >>> def set_add(s, i):\n    ...     s.add(i)\n    ...     return s\n\n    >>> reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)  # doctest: +SKIP\n    {True:  set([2, 4]),\n     False: set([1, 3])}\n    ": "$B+B6"
        },
    )


def test_15():
    dicttoolz_.itemfilter(predicate=-6115.54, d={})


def test_16():
    var_14 = dicttoolz_.dissoc(d={"range": "#|*"})
    var_46 = lambda *args, **kwargs: True
    dicttoolz_.itemfilter(predicate=var_46, d=var_14)


@pytest.mark.xfail(strict=True)
def test_17():
    var_14 = dicttoolz_.dissoc(
        d={
            " Is x iterable?\n\n    >>> isiterable([1, 2, 3])\n    True\n    >>> isiterable('abc')\n    True\n    >>> isiterable(5)\n    False\n    ": -2822,
            "get": 0.6,
            "reduceby": "__get__: Return only unique elements of a sequence\n\n    >>> tuple(unique((1, 2, 3)))\n    (1, 2, 3)\n    >>> tuple(unique((1, 2, 1, 3)))\n    (1, 2, 3)\n\n    Uniqueness can be defined by key keyword\n\n    >>> tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len))\n    ('cat', 'mouse')\n    ",
        }
    )
    dicttoolz_.dissoc(complex(-2717.093, -965.562), **var_14)


def test_18():
    var_16 = lambda *args, **kwargs: 260
    dicttoolz_.valfilter(
        predicate=var_16,
        d={
            " Count the number of items in seq\n\n    Like the builtin ``len`` but works on lazy sequences.\n\n    Not to be confused with ``itertools.count``\n\n    See also:\n        len\n    ": "__init__() takes at least 2 arguments (1 given)",
            "take_nth": "=:!'H(z^[}>b,b{",
        },
    )


def test_19():
    var_14 = dicttoolz_.dissoc(d=set())
    var_30 = dicttoolz_.itemfilter(predicate=var_14, d=var_14)
    var_31 = dicttoolz_.itemfilter(
        predicate=lambda *args, **kwargs: [],
        d={"values": var_14, "toolz.functoolz": var_30, "apply": var_30},
        factory=lambda *args, **kwargs: False,
    )
    assert var_31 is False
    dicttoolz_.keyfilter(predicate=2, d=var_30)


@pytest.mark.xfail(strict=True)
def test_20():
    dicttoolz_.merge(*["*8\x0cn3wF=tH+@"])


@pytest.mark.xfail(strict=True)
def test_21():
    var_14 = dicttoolz_.dissoc(d={"_partial": 128, "merge_with": 2878.24})
    dicttoolz_.update_in(d=var_14, keys=var_14, func=var_14)


@pytest.mark.xfail(strict=True)
def test_22():
    dicttoolz_.merge(*"^fma\t<@N\\f*{95qW")


@pytest.mark.xfail(strict=True)
def test_23():
    dicttoolz_.merge_with(
        set(), *("{f}({g})", "(r|`enYn_4", "__doc__.sliding_window.update_in")
    )


@pytest.mark.xfail(strict=True)
def test_24():
    dicttoolz_.merge_with(
        {
            251.82,
            "N#]qEp{nh",
            "excepts.merge_sorted. A composition of functions\n\n    See Also:\n        compose\n    ",
        },
        *(547.73,)
    )


def test_25():
    var_37 = dicttoolz_.keyfilter(
        predicate=lambda *args, **kwargs: [2377, True],
        d={
            " Perform a simultaneous groupby and reduction\n\n    The computation:\n\n    >>> result = reduceby(key, binop, seq, init)      # doctest: +SKIP\n\n    is equivalent to the following:\n\n    >>> def reduction(group):                           # doctest: +SKIP\n    ...     return reduce(binop, group, init)           # doctest: +SKIP\n\n    >>> groups = groupby(key, seq)                    # doctest: +SKIP\n    >>> result = valmap(reduction, groups)              # doctest: +SKIP\n\n    But the former does not build the intermediate groups, allowing it to\n    operate in much less space.  This makes it suitable for larger datasets\n    that do not fit comfortably in memory\n\n    The ``init`` keyword argument is the default initialization of the\n    reduction.  This can be either a constant value like ``0`` or a callable\n    like ``lambda : 0`` as might be used in ``defaultdict``.\n\n    Simple Examples\n    ---------------\n\n    >>> from operator import add, mul\n    >>> iseven = lambda x: x % 2 == 0\n\n    >>> data = [1, 2, 3, 4, 5]\n\n    >>> reduceby(iseven, add, data)  # doctest: +SKIP\n    {False: 9, True: 6}\n\n    >>> reduceby(iseven, mul, data)  # doctest: +SKIP\n    {False: 15, True: 8}\n\n    Complex Example\n    ---------------\n\n    >>> projects = [{'name': 'build roads', 'state': 'CA', 'cost': 1000000},\n    ...             {'name': 'fight crime', 'state': 'IL', 'cost': 100000},\n    ...             {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},\n    ...             {'name': 'help farmers', 'state': 'CA', 'cost': 200000}]\n\n    >>> reduceby('state',                        # doctest: +SKIP\n    ...          lambda acc, x: acc + x['cost'],\n    ...          projects, 0)\n    {'CA': 1200000, 'IL': 2100000}\n\n    Example Using ``init``\n    ----------------------\n\n    >>> def set_add(s, i):\n    ...     s.add(i)\n    ...     return s\n\n    >>> reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)  # doctest: +SKIP\n    {True:  set([2, 4]),\n     False: set([1, 3])}\n    ": "$B+B6"
        },
    )
    var_57 = lambda *args, **kwargs: False
    dicttoolz_.keyfilter(predicate=var_57, d=var_37)
    dicttoolz_.merge()


def test_26():
    dicttoolz_.dissoc(
        {
            "__index__": 2,
            " Convert the signature spec in ``module_info`` to add to ``signatures``\n\n    The input signature spec is one of:\n        - ``lambda_func``\n        - ``(num_position_args, lambda_func)``\n        - ``(num_position_args, lambda_func, keyword_only_args)``\n\n    The output signature spec is:\n        ``(num_position_args, lambda_func, keyword_exclude, sigspec)``\n\n    where ``keyword_exclude`` includes keyword only arguments and, if variadic\n    keywords is present, the names of position-only argument.  The latter is\n    included to support builtins such as ``partial(func, *args, **kwargs)``,\n    which allows ``func=`` to be used as a keyword even though it's the name\n    of a positional argument.\n    ": "]\tt",
        },
        *(734, True)
    )
