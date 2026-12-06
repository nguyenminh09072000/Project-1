#  This file was automatically generated using Pynguin.

import pytest
import sys
import toolz.dicttoolz

dicttoolz_ = sys.modules["toolz.dicttoolz"]


@pytest.mark.xfail(strict=True)
def test_0():
    dicttoolz_.merge()


def test_1():
    dicttoolz_.valmap(func=(), d={})


def test_2():
    dicttoolz_.assoc(d={}, key=b"\x03\xb5\xd5\xe1\xf9+t\xbf\xb4", value=-1223.23)


@pytest.mark.xfail(strict=True)
def test_3():
    dicttoolz_.assoc_in(
        d=" Create a hash key that uses equality comparisons between items.\n\n    This may be used to create hash keys for otherwise unhashable types:\n\n    >>> from toolz import curry\n    >>> EqualityHashDefault = curry(EqualityHashKey, None)\n    >>> set(map(EqualityHashDefault, [[], (), [1], [1]]))  # doctest: +SKIP\n    {=[]=, =()=, =[1]=}\n\n    **Caution:** adding N ``EqualityHashKey`` items to a hash container\n    may require O(N**2) operations, not O(N) as for typical hashable types.\n    Therefore, a suitable key function such as ``tuple`` or ``frozenset``\n    is usually preferred over using ``EqualityHashKey`` if possible.\n\n    The ``key`` argument to ``EqualityHashKey`` should be a function or\n    index that returns a hashable object that effectively distinguishes\n    unequal items.  This helps avoid the poor scaling that occurs when\n    using the default key.  For example, the above example can be improved\n    by using a key function that distinguishes items by length or type:\n\n    >>> EqualityHashLen = curry(EqualityHashKey, len)\n    >>> EqualityHashType = curry(EqualityHashKey, type)  # this works too\n    >>> set(map(EqualityHashLen, [[], (), [1], [1]]))  # doctest: +SKIP\n    {=[]=, =()=, =[1]=}\n\n    ``EqualityHashKey`` is convenient to use when a suitable key function\n    is complicated or unavailable.  For example, the following returns all\n    unique values based on equality:\n\n    >>> from toolz import unique\n    >>> vals = [[], [], (), [1], [1], [2], {}, {}, {}]\n    >>> list(unique(vals, key=EqualityHashDefault))\n    [[], (), [1], [2], {}]\n\n    **Warning:** don't change the equality value of an item already in a hash\n    container.  Unhashable types are unhashable for a reason.  For example:\n\n    >>> L1 = [1] ; L2 = [2]\n    >>> s = set(map(EqualityHashDefault, [L1, L2]))\n    >>> s  # doctest: +SKIP\n    {=[1]=, =[2]=}\n\n    >>> L1[0] = 2  # Don't do this!  ``s`` now has duplicate items!\n    >>> s  # doctest: +SKIP\n    {=[2]=, =[2]=}\n\n    Although this may appear problematic, immutable data types is a common\n    idiom in functional programming, and``EqualityHashKey`` easily allows\n    the same idiom to be used by convention rather than strict requirement.\n\n    See Also:\n        identity\n    :second: Merge dictionaries and apply function to combined values\n\n    A key may occur in more than one dict, and all values mapped from the key\n    will be passed to the function as a list, such as func([val1, val2, ...]).\n\n    >>> merge_with(sum, {1: 1, 2: 2}, {1: 10, 2: 20})\n    {1: 11, 2: 22}\n\n    >>> merge_with(first, {1: 1, 2: 2}, {2: 20, 3: 30})  # doctest: +SKIP\n    {1: 1, 2: 2, 3: 30}\n\n    See Also:\n        merge\n    ",
        keys={1668.78},
        value=None,
    )


def test_4():
    dicttoolz_.dissoc(
        d={
            " The nth element in a sequence\n\n    >>> nth(1, 'ABC')\n    'B'\n    ": "XltT{d)/",
            "file": 0,
            "end": 1640,
        }
    )


def test_5():
    dicttoolz_.keymap(func="/Frvb*kB,s\nV", d={})


def test_6():
    dicttoolz_.dissoc([])


def test_7():
    dicttoolz_.itemmap(func=dicttoolz_.itemmap, d={})


@pytest.mark.xfail(strict=True)
def test_8():
    dicttoolz_.merge_with(-2318.54)


def test_9():
    dicttoolz_.keyfilter(predicate=False, d={})


def test_10():
    dicttoolz_.keyfilter(
        predicate=lambda *args, **kwargs: [3, "T", 4436],
        d={
            " Does a function have keyword arguments?\n\n    This function relies on introspection and does not call the function.\n    Returns None if validity can't be determined.\n\n    >>> def f(x, y=0):\n    ...     return x + y\n\n    >>> has_keywords(f)\n    True\n    ": 1244.07,
            " Return elements from a sequence with probability of prob\n\n    Returns a lazy iterator of random items from seq.\n\n    ``random_sample`` considers each item independently and without\n    replacement. See below how the first time it returned 13 items and the\n    next time it returned 6 items.\n\n    >>> seq = list(range(100))\n    >>> list(random_sample(0.1, seq)) # doctest: +SKIP\n    [6, 9, 19, 35, 45, 50, 58, 62, 68, 72, 78, 86, 95]\n    >>> list(random_sample(0.1, seq)) # doctest: +SKIP\n    [6, 44, 54, 61, 69, 94]\n\n    Providing an integer seed for ``random_state`` will result in\n    deterministic sampling. Given the same seed it will return the same sample\n    every time.\n\n    >>> list(random_sample(0.1, seq, random_state=2016))\n    [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]\n    >>> list(random_sample(0.1, seq, random_state=2016))\n    [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]\n\n    ``random_state`` can also be any object with a method ``random`` that\n    returns floats between 0.0 and 1.0 (exclusive).\n\n    >>> from random import Random\n    >>> randobj = Random(2016)\n    >>> list(random_sample(0.1, seq, random_state=randobj))\n    [7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]\n    ": "Jd.c,A@$$Kb2`",
            '\n{\n "date": "2024-10-04T11:15:31-0500",\n "dirty": false,\n "error": null,\n "full-revisionid": "07f30a9c75e07a4b7095d0ec93ba4e963504f259",\n "version": "1.0.0"\n}\n': True,
        },
    )


def test_11():
    dicttoolz_.get_in(keys=complex(566.008, 4500.8075058), coll={3, False, True})


@pytest.mark.xfail(strict=True)
def test_12():
    dicttoolz_.assoc_in(d="", keys="repeat", value=complex(-98.9036, 1670.8))


def test_13():
    with pytest.raises(TypeError):
        dicttoolz_.get_in(
            keys=-1923.84, coll=set(), no_default=complex(-465.97844, -2231.3530137)
        )


@pytest.mark.xfail(strict=True)
def test_14():
    var_5 = dicttoolz_.dissoc(
        d={
            " The nth element in a sequence\n\n    >>> nth(1, 'ABC')\n    'B'\n    ": "XltT{d)/",
            "file": 0,
            "end": 1640,
        }
    )
    dicttoolz_.assoc_in(d=var_5, keys=var_5, value=var_5)


def test_15():
    dicttoolz_.valfilter(predicate=repr, d={"toolz.functoolz": 149.4})


def test_16():
    dicttoolz_.valfilter(predicate=set(), d={})


@pytest.mark.xfail(strict=True)
def test_17():
    dicttoolz_.merge(*("d",))


def test_18():
    dicttoolz_.itemfilter(predicate=None, d={})


def test_19():
    var_12 = lambda *args, **kwargs: False
    dicttoolz_.itemfilter(
        predicate=var_12,
        d={"sliding_window": -257.38, "tail": 1310.31, "%s:%s": "Qg/XM75(\n<Xd\x0bR"},
    )


def test_20():
    var_43 = dicttoolz_.valfilter(predicate=repr, d={"toolz.functoolz": 149.4})
    dicttoolz_.dissoc(var_43, *{"0", -2835, 2057.93})


@pytest.mark.xfail(strict=True)
def test_21():
    dicttoolz_.dissoc(
        b'$\xa4F\x01\xbe\x0b"lVf\xf3N\x89N\xf0\xc9\xa4',
        **{"assoc_in": False, "_sigspec": 0.0}
    )


@pytest.mark.xfail(strict=True)
def test_22():
    dicttoolz_.merge_with(
        -2296.19, *{"__pos__": True, "get": True, "take": "__invert__"}
    )


def test_23():
    dicttoolz_.keyfilter(
        predicate=lambda *args, **kwargs: [
            "Internal module for better introspection of builtins.\n\nThe main functions are ``is_builtin_valid_args``, ``is_builtin_partial_args``,\nand ``has_unknown_args``.  Other functions in this module support these three.\n\nNotably, we create a ``signatures`` registry to enable introspection of\nbuiltin functions in any Python version.  This includes builtins that\nhave more than one valid signature.  Currently, the registry includes\nbuiltins from ``builtins``, ``functools``, ``itertools``, and ``operator``\nmodules.  More can be added as requested.  We don't guarantee full coverage.\n\nEverything in this module should be regarded as implementation details.\nUsers should try to not use this module directly.\n"
        ],
        d={
            " Join two sequences on common attributes\n\n    This is a semi-streaming operation.  The LEFT sequence is fully evaluated\n    and placed into memory.  The RIGHT sequence is evaluated lazily and so can\n    be arbitrarily large.\n\n    (Note: If right_default is defined, then unique keys of rightseq\n        will also be stored in memory.)\n\n    >>> friends = [('Alice', 'Edith'),\n    ...            ('Alice', 'Zhao'),\n    ...            ('Edith', 'Alice'),\n    ...            ('Zhao', 'Alice'),\n    ...            ('Zhao', 'Edith')]\n\n    >>> cities = [('Alice', 'NYC'),\n    ...           ('Alice', 'Chicago'),\n    ...           ('Dan', 'Sydney'),\n    ...           ('Edith', 'Paris'),\n    ...           ('Edith', 'Berlin'),\n    ...           ('Zhao', 'Shanghai')]\n\n    >>> # Vacation opportunities\n    >>> # In what cities do people have friends?\n    >>> result = join(second, friends,\n    ...               first, cities)\n    >>> for ((a, b), (c, d)) in sorted(unique(result)):\n    ...     print((a, d))\n    ('Alice', 'Berlin')\n    ('Alice', 'Paris')\n    ('Alice', 'Shanghai')\n    ('Edith', 'Chicago')\n    ('Edith', 'NYC')\n    ('Zhao', 'Chicago')\n    ('Zhao', 'NYC')\n    ('Zhao', 'Berlin')\n    ('Zhao', 'Paris')\n\n    Specify outer joins with keyword arguments ``left_default`` and/or\n    ``right_default``.  Here is a full outer join in which unmatched elements\n    are paired with None.\n\n    >>> identity = lambda x: x\n    >>> list(join(identity, [1, 2, 3],\n    ...           identity, [2, 3, 4],\n    ...           left_default=None, right_default=None))\n    [(2, 2), (3, 3), (None, 4), (1, None)]\n\n    Usually the key arguments are callables to be applied to the sequences.  If\n    the keys are not obviously callable then it is assumed that indexing was\n    intended, e.g. the following is a legal change.\n    The join is implemented as a hash join and the keys of leftseq must be\n    hashable. Additionally, if right_default is defined, then keys of rightseq\n    must also be hashable.\n\n    >>> # result = join(second, friends, first, cities)\n    >>> result = join(1, friends, 0, cities)  # doctest: +SKIP\n    ": " Returns coll[i0][i1]...[iX] where [i0, i1, ..., iX]==keys.\n\n    If coll[i0][i1]...[iX] cannot be found, returns ``default``, unless\n    ``no_default`` is specified, then it raises KeyError or IndexError.\n\n    ``get_in`` is a generalization of ``operator.getitem`` for nested data\n    structures such as dictionaries and lists.\n\n    >>> transaction = {'name': 'Alice',\n    ...                'purchase': {'items': ['Apple', 'Orange'],\n    ...                             'costs': [0.50, 1.25]},\n    ...                'credit card': '5555-1234-1234-1234'}\n    >>> get_in(['purchase', 'items', 0], transaction)\n    'Apple'\n    >>> get_in(['name'], transaction)\n    'Alice'\n    >>> get_in(['purchase', 'total'], transaction)\n    >>> get_in(['purchase', 'items', 'apple'], transaction)\n    >>> get_in(['purchase', 'items', 10], transaction)\n    >>> get_in(['purchase', 'total'], transaction, 0)\n    0\n    >>> get_in(['y'], {}, no_default=True)\n    Traceback (most recent call last):\n        ...\n    KeyError: 'y'\n\n    See Also:\n        itertoolz.get\n        operator.getitem\n    rA composition of functions",
            " Variadic version of concat\n\n    >>> list(concatv([], [\"a\"], [\"b\", \"c\"]))\n    ['a', 'b', 'c']\n\n    See also:\n        itertools.chain\n    ": -1052.19,
        },
    )
    var_21 = lambda *args, **kwargs: [3191, "$>P T"]
    dicttoolz_.itemfilter(
        predicate=var_21,
        d={
            " Variadic version of concat\n\n    >>> list(concatv([], [\"a\"], [\"b\", \"c\"]))\n    ['a', 'b', 'c']\n\n    See also:\n        itertools.chain\n    ": True,
            " Return the number of positional arguments.  ``f(x, y=1)`` has 1": False,
            "factory": 1,
        },
    )


def test_24():
    var_5 = dicttoolz_.dissoc(d={"utf8": False})
    dicttoolz_.assoc_in(d=var_5, keys=var_5, value=None)


def test_25():
    dicttoolz_.valfilter(
        predicate=lambda *args, **kwargs: [],
        d={
            " The last element in a sequence\n\n    >>> last('ABC')\n    'C'\n    ": True
        },
    )


@pytest.mark.xfail(strict=True)
def test_26():
    dicttoolz_.merge_with(
        {" Return the names of position-only arguments if func has **kwargs": True},
        *["compose_left"]
    )


def test_27():
    dicttoolz_.get_in(keys=complex(47.246296, 395.55567), coll=526)
    var_45 = lambda *args, **kwargs: []
    dicttoolz_.keyfilter(
        predicate=var_45,
        d={
            "pluck": True,
            " Filter items in dictionary by key\n\n    >>> iseven = lambda x: x % 2 == 0\n    >>> d = {1: 2, 2: 3, 3: 4, 4: 5}\n    >>> keyfilter(iseven, d)\n    {2: 3, 4: 5}\n\n    See Also:\n        valfilter\n        itemfilter\n        keymap\n    ": "join__module__ Return the names of position-only arguments if func has **kwargsfilterfalse",
        },
    )
