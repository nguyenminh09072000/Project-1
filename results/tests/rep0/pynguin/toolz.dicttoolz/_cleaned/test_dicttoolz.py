#  This file was automatically generated using Pynguin.

import pytest
import sys
import toolz.dicttoolz

dicttoolz_ = sys.modules["toolz.dicttoolz"]


def test_0():
    dicttoolz_.merge()


def test_1():
    dicttoolz_.valmap(func=4, d={})


def test_2():
    dicttoolz_.assoc(d=set(), key=(), value=complex(2936.09764, 3154.8))


def test_3():
    dicttoolz_.assoc_in(
        d=set(), keys="iterate", value={"zip": -2190.39, "itervalues": 4}
    )


def test_4():
    dicttoolz_.keymap(func=set(), d={})


def test_5():
    dicttoolz_.keyfilter(predicate=0.0, d={})


def test_6():
    var_2 = dicttoolz_.get_in(
        keys=complex(4864.0, -348.984), coll={}, default=b"\xa1\xf7"
    )
    assert var_2 == b"\xa1\xf7"


def test_7():
    dicttoolz_.itemmap(func={}, d={})


def test_8():
    dicttoolz_.merge_with(func=0.6)


def test_9():
    with pytest.raises(TypeError):
        dicttoolz_.get_in(keys="s~sb&q\x0c}", coll=bool, default=(), no_default=(1, 0))


def test_10():
    dicttoolz_.dissoc(d=[])


def test_11():
    dicttoolz_.valfilter(predicate=1893, d={})


def test_12():
    var_5 = bool
    dicttoolz_.keyfilter(
        predicate=var_5,
        d={
            "countby": -3107,
            "*args, **kwargs": " Partition a sequence according to a function\n\n    Partition `s` into a sequence of lists such that, when traversing\n    `s`, every time the output of `func` changes a new list is started\n    and that and subsequent items are collected into that list.\n\n    >>> is_space = lambda c: c == \" \"\n    >>> list(partitionby(is_space, \"I have space\"))\n    [('I',), (' ',), ('h', 'a', 'v', 'e'), (' ',), ('s', 'p', 'a', 'c', 'e')]\n\n    >>> is_large = lambda x: x > 10\n    >>> list(partitionby(is_large, [1, 2, 1, 99, 88, 33, 99, -1, 5]))\n    [(1, 2, 1), (99, 88, 33, 99), (-1, 5)]\n\n    See also:\n        partition\n        groupby\n        itertools.groupby\n    ",
        },
    )


def test_13():
    dicttoolz_.dissoc(
        d={
            " Group a collection by a key function\n\n    >>> names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']\n    >>> groupby(len, names)  # doctest: +SKIP\n    {3: ['Bob', 'Dan'], 5: ['Alice', 'Edith', 'Frank'], 7: ['Charlie']}\n\n    >>> iseven = lambda x: x % 2 == 0\n    >>> groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8])  # doctest: +SKIP\n    {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}\n\n    Non-callable keys imply grouping on a member.\n\n    >>> groupby('gender', [{'name': 'Alice', 'gender': 'F'},\n    ...                    {'name': 'Bob', 'gender': 'M'},\n    ...                    {'name': 'Charlie', 'gender': 'M'}]) # doctest:+SKIP\n    {'F': [{'gender': 'F', 'name': 'Alice'}],\n     'M': [{'gender': 'M', 'name': 'Bob'},\n           {'gender': 'M', 'name': 'Charlie'}]}\n\n    Not to be confused with ``itertools.groupby``\n\n    See Also:\n        countby\n    ": False,
            "valfilter": -3635.35,
        }
    )


def test_14():
    var_15 = lambda *args, **kwargs: False
    dicttoolz_.itemfilter(predicate=var_15, d={"flip": ")szuKY6m6Jc", "topk": -2090})


@pytest.mark.xfail(strict=True)
def test_15():
    var_5 = dicttoolz_.dissoc(
        d={
            " Group a collection by a key function\n\n    >>> names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']\n    >>> groupby(len, names)  # doctest: +SKIP\n    {3: ['Bob', 'Dan'], 5: ['Alice', 'Edith', 'Frank'], 7: ['Charlie']}\n\n    >>> iseven = lambda x: x % 2 == 0\n    >>> groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8])  # doctest: +SKIP\n    {False: [1, 3, 5, 7], True: [2, 4, 6, 8]}\n\n    Non-callable keys imply grouping on a member.\n\n    >>> groupby('gender', [{'name': 'Alice', 'gender': 'F'},\n    ...                    {'name': 'Bob', 'gender': 'M'},\n    ...                    {'name': 'Charlie', 'gender': 'M'}]) # doctest:+SKIP\n    {'F': [{'gender': 'F', 'name': 'Alice'}],\n     'M': [{'gender': 'M', 'name': 'Bob'},\n           {'gender': 'M', 'name': 'Charlie'}]}\n\n    Not to be confused with ``itertools.groupby``\n\n    See Also:\n        countby\n    ": False,
            "valfilter": -3635.35,
        }
    )
    dicttoolz_.assoc_in(d=var_5, keys=var_5, value={})


def test_16():
    dicttoolz_.itemfilter(predicate={"bGRp{~?\rl}vdL", -1727.2, "func"}, d={})


def test_17():
    dicttoolz_.valfilter(
        predicate=int,
        d={
            " Return only unique elements of a sequence\n\n    >>> tuple(unique((1, 2, 3)))\n    (1, 2, 3)\n    >>> tuple(unique((1, 2, 1, 3)))\n    (1, 2, 3)\n\n    Uniqueness can be defined by key keyword\n\n    >>> tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len))\n    ('cat', 'mouse')\n    ": -1441,
            "remove": 586,
            "toolz": False,
        },
    )


@pytest.mark.xfail(strict=True)
def test_18():
    var_13 = dicttoolz_.assoc_in(
        d=set(), keys="iterate", value={"zip": -2190.39, "itervalues": 4}
    )
    dicttoolz_.merge_with(var_13, **var_13)


@pytest.mark.xfail(strict=True)
def test_19():
    dicttoolz_.merge_with(
        5740,
        *{
            "{.__class__.__name__}{!r}": False,
            " Like ``is_valid_args`` for the given signature spec": 1308,
            "                A wrapper around {inst.func.__name__!r} that will except:\n                {exc}\n                and handle any exceptions with {inst.handler.__name__!r}.\n\n                Docs for {inst.func.__name__!r}:\n                {inst.func.__doc__}\n\n                Docs for {inst.handler.__name__!r}:\n                {inst.handler.__doc__}\n                ": 0,
        }
    )


@pytest.mark.xfail(strict=True)
def test_20():
    dicttoolz_.merge(*b"OR\x821Q\xf4^")


@pytest.mark.xfail(strict=True)
def test_21():
    var_11 = dicttoolz_.merge_with(func=False)
    dicttoolz_.merge_with(var_11, *{2})


@pytest.mark.xfail(strict=True)
def test_22():
    dicttoolz_.merge(*[1])


def test_23():
    var_15 = lambda *args, **kwargs: False
    dicttoolz_.itemfilter(
        predicate=bool,
        d={
            " Returns coll[i0][i1]...[iX] where [i0, i1, ..., iX]==keys.\n\n    If coll[i0][i1]...[iX] cannot be found, returns ``default``, unless\n    ``no_default`` is specified, then it raises KeyError or IndexError.\n\n    ``get_in`` is a generalization of ``operator.getitem`` for nested data\n    structures such as dictionaries and lists.\n\n    >>> transaction = {'name': 'Alice',\n    ...                'purchase': {'items': ['Apple', 'Orange'],\n    ...                             'costs': [0.50, 1.25]},\n    ...                'credit card': '5555-1234-1234-1234'}\n    >>> get_in(['purchase', 'items', 0], transaction)\n    'Apple'\n    >>> get_in(['name'], transaction)\n    'Alice'\n    >>> get_in(['purchase', 'total'], transaction)\n    >>> get_in(['purchase', 'items', 'apple'], transaction)\n    >>> get_in(['purchase', 'items', 10], transaction)\n    >>> get_in(['purchase', 'total'], transaction, 0)\n    0\n    >>> get_in(['y'], {}, no_default=True)\n    Traceback (most recent call last):\n        ...\n    KeyError: 'y'\n\n    See Also:\n        itertoolz.get\n        operator.getitem\n    ": -531,
            "_or_": var_15,
        },
        factory=dict,
    )


def test_24():
    var_12 = lambda *args, **kwargs: False
    dicttoolz_.keyfilter(
        predicate=var_12,
        d={
            " Return only unique elements of a sequence\n\n    >>> tuple(unique((1, 2, 3)))\n    (1, 2, 3)\n    >>> tuple(unique((1, 2, 1, 3)))\n    (1, 2, 3)\n\n    Uniqueness can be defined by key keyword\n\n    >>> tuple(unique(['cat', 'mouse', 'dog', 'hen'], key=len))\n    ('cat', 'mouse')\n    ": 0,
            "reverse": "uPG=wirXtn&y1>Ch",
        },
    )


def test_25():
    var_13 = dicttoolz_.assoc_in(
        d=set(), keys="iterate", value={"zip": -2190.39, "itervalues": 4}
    )
    dicttoolz_.assoc_in(d=var_13, keys=var_13, value=True)
    dicttoolz_.dissoc(var_13, *b"\xa3\x00\xc0")


def test_26():
    var_13 = dicttoolz_.assoc_in(
        d=set(), keys="iterate", value={"zip": -2190.39, "itervalues": 4}
    )
    dicttoolz_.assoc_in(d=var_13, keys=var_13, value=True)
