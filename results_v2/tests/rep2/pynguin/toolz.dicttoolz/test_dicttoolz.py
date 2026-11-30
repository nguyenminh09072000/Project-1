#  This file was automatically generated using Pynguin.

import pytest
import sys
import toolz.dicttoolz

dicttoolz_ = sys.modules["toolz.dicttoolz"]


def test_0():
    dicttoolz_.merge_with((-790.17,))


def test_1():
    dicttoolz_.dissoc(
        {
            " Is ``func(*args, **kwargs)`` a valid function call?\n\n    This function relies on introspection and does not call the function.\n    Returns None if validity can't be determined.\n\n    >>> def add(x, y):\n    ...     return x + y\n\n    >>> is_valid_args(add, (1,), {})\n    False\n    >>> is_valid_args(add, (1, 2), {})\n    True\n    >>> is_valid_args(map, (), {})\n    False\n\n    **Implementation notes**\n    Python 2 relies on ``inspect.getargspec``, which only works for\n    user-defined functions.  Python 3 uses ``inspect.signature``, which\n    works for many more types of callables.\n\n    Many builtins in the standard library are also supported.\n    ": 318,
            " Thread value through a sequence of functions/forms\n\n    >>> def double(x): return 2*x\n    >>> def inc(x):    return x + 1\n    >>> thread_last(1, inc, double)\n    4\n\n    If the function expects more than one input you can specify those inputs\n    in a tuple.  The value is used as the last input.\n\n    >>> def add(x, y): return x + y\n    >>> def pow(x, y): return x**y\n    >>> thread_last(1, (add, 4), (pow, 2))  # pow(2, add(4, 1))\n    32\n\n    So in general\n        thread_last(x, f, (g, y, z))\n    expands to\n        g(y, z, f(x))\n\n    >>> def iseven(x):\n    ...     return x % 2 == 0\n    >>> list(thread_last([1, 2, 3], (map, inc), (filter, iseven)))\n    [2, 4]\n\n    See Also:\n        thread_first\n    ": False,
            " Creates a function that calls several functions with the same arguments\n\n    Takes several functions and returns a function that applies its arguments\n    to each of those functions then returns a tuple of the results.\n\n    Name comes from juxtaposition: the fact of two things being seen or placed\n    close together with contrasting effect.\n\n    >>> inc = lambda x: x + 1\n    >>> double = lambda x: x * 2\n    >>> juxt(inc, double)(10)\n    (11, 20)\n    >>> juxt([inc, double])(10)\n    (11, 20)\n    ": False,
        }
    )


def test_2():
    dicttoolz_.valmap(func=(92, "E+<'`\tB@\x0bzBV@pU2_A"), d={})


def test_3():
    dicttoolz_.merge()


def test_4():
    dicttoolz_.dissoc(d=[])


def test_5():
    dicttoolz_.get_in(
        keys={"file": 1236.01, "pos": "countby:iterkeys:func"},
        coll=b"l\xd4e\x97\x04\xc3\x1ct\xc5\xfa\xda\xf2\xe8\nd\x1e\xe6",
    )


def test_6():
    dicttoolz_.keymap(func={64, -2856.39}, d={})


def test_7():
    dicttoolz_.itemmap(func=None, d={})


def test_8():
    with pytest.raises(TypeError):
        dicttoolz_.get_in(
            keys=dicttoolz_.get_in, coll=dicttoolz_.keymap, no_default=-2623.32
        )


def test_9():
    var_25 = lambda *args, **kwargs: -3062
    var_13 = dicttoolz_.update_in(d=(), keys=(2268, True), func=var_25, default=var_25)
    dicttoolz_.keyfilter(predicate=lambda *args, **kwargs: [3], d=var_13)


def test_10():
    dicttoolz_.assoc_in(
        d={"dissoc": True, "file": "k3", "__index__": "=U<O"},
        keys=["1!c-:`r_}", False, 'X\\Bg"|)O'],
        value=True,
    )


def test_11():
    dicttoolz_.assoc(
        d={"tail": True},
        key=False,
        value=b"\xa7\xa1E\x94P]\xcc4\\\xc5t\x95\xa3\xc3\xbf\xa5",
    )


def test_12():
    dicttoolz_.valfilter(predicate=False, d={})


def test_13():
    dicttoolz_.keyfilter(predicate={}, d={})


@pytest.mark.xfail(strict=True)
def test_14():
    var_0 = dicttoolz_.dissoc(
        {
            " Is ``func(*args, **kwargs)`` a valid function call?\n\n    This function relies on introspection and does not call the function.\n    Returns None if validity can't be determined.\n\n    >>> def add(x, y):\n    ...     return x + y\n\n    >>> is_valid_args(add, (1,), {})\n    False\n    >>> is_valid_args(add, (1, 2), {})\n    True\n    >>> is_valid_args(map, (), {})\n    False\n\n    **Implementation notes**\n    Python 2 relies on ``inspect.getargspec``, which only works for\n    user-defined functions.  Python 3 uses ``inspect.signature``, which\n    works for many more types of callables.\n\n    Many builtins in the standard library are also supported.\n    ": 318,
            " Thread value through a sequence of functions/forms\n\n    >>> def double(x): return 2*x\n    >>> def inc(x):    return x + 1\n    >>> thread_last(1, inc, double)\n    4\n\n    If the function expects more than one input you can specify those inputs\n    in a tuple.  The value is used as the last input.\n\n    >>> def add(x, y): return x + y\n    >>> def pow(x, y): return x**y\n    >>> thread_last(1, (add, 4), (pow, 2))  # pow(2, add(4, 1))\n    32\n\n    So in general\n        thread_last(x, f, (g, y, z))\n    expands to\n        g(y, z, f(x))\n\n    >>> def iseven(x):\n    ...     return x % 2 == 0\n    >>> list(thread_last([1, 2, 3], (map, inc), (filter, iseven)))\n    [2, 4]\n\n    See Also:\n        thread_first\n    ": False,
            " Creates a function that calls several functions with the same arguments\n\n    Takes several functions and returns a function that applies its arguments\n    to each of those functions then returns a tuple of the results.\n\n    Name comes from juxtaposition: the fact of two things being seen or placed\n    close together with contrasting effect.\n\n    >>> inc = lambda x: x + 1\n    >>> double = lambda x: x * 2\n    >>> juxt(inc, double)(10)\n    (11, 20)\n    >>> juxt([inc, double])(10)\n    (11, 20)\n    ": False,
        }
    )
    dicttoolz_.update_in(d=var_0, keys=var_0, func={"repeat": True}, default=0.0)


def test_15():
    dicttoolz_.itemfilter(predicate={2, 87.05}, d={})


def test_16():
    var_0 = dicttoolz_.dissoc(
        d={
            " Identity function. Return x\n\n    >>> identity(3)\n    3\n    ": "P,\n`?\r",
            "func argument is required": "0%QR",
            " Filter items in dictionary by value\n\n    >>> iseven = lambda x: x % 2 == 0\n    >>> d = {1: 2, 2: 3, 3: 4, 4: 5}\n    >>> valfilter(iseven, d)\n    {1: 2, 3: 4}\n\n    See Also:\n        keyfilter\n        itemfilter\n        valmap\n    ": "juxt",
        }
    )
    var_31 = repr
    dicttoolz_.valfilter(predicate=var_31, d=var_0)


@pytest.mark.xfail(strict=True)
def test_17():
    var_0 = dicttoolz_.dissoc(d={"keymap": False})
    dicttoolz_.update_in(d=var_0, keys=var_0, func=-1634.13)


def test_18():
    var_19 = set
    dicttoolz_.itemfilter(
        predicate=var_19,
        d={
            " Return a new dict with the given key(s) removed.\n\n    New dict has d[key] deleted for each supplied key.\n    Does not modify the initial dictionary.\n\n    >>> dissoc({'x': 1, 'y': 2}, 'y')\n    {'x': 1}\n    >>> dissoc({'x': 1, 'y': 2}, 'y', 'x')\n    {}\n    >>> dissoc({'x': 1}, 'y') # Ignores missing keys\n    {'x': 1}\n    ": False
        },
    )


@pytest.mark.xfail(strict=True)
def test_19():
    dicttoolz_.dissoc((True, "\n}IFV.", 1467.97), *"u7<s=h\n")


@pytest.mark.xfail(strict=True)
def test_20():
    dicttoolz_.merge(
        **{
            "filterfalse": 0.6,
            " Interleave a sequence of sequences\n\n    >>> list(interleave([[1, 2], [3, 4]]))\n    [1, 3, 2, 4]\n\n    >>> ''.join(interleave(('ABC', 'XY')))\n    'AXBYC'\n\n    Both the individual sequences and the sequence of sequences may be infinite\n\n    Returns a lazy iterator\n    ": -599.26,
        }
    )


def test_21():
    var_19 = bool
    var_26 = dicttoolz_.itemfilter(
        predicate=var_19,
        d={
            " Return a new dict with the given key(s) removed.\n\n    New dict has d[key] deleted for each supplied key.\n    Does not modify the initial dictionary.\n\n    >>> dissoc({'x': 1, 'y': 2}, 'y')\n    {'x': 1}\n    >>> dissoc({'x': 1, 'y': 2}, 'y', 'x')\n    {}\n    >>> dissoc({'x': 1}, 'y') # Ignores missing keys\n    {'x': 1}\n    ": False
        },
    )
    dicttoolz_.valfilter(predicate=var_19, d=var_26)


@pytest.mark.xfail(strict=True)
def test_22():
    dicttoolz_.merge_with(-859.95, *"(%s)")


def test_23():
    var_0 = lambda *args, **kwargs: []
    dicttoolz_.itemfilter(predicate=var_0, d={"keys": "__qualname__"})
    dicttoolz_.merge()


@pytest.mark.xfail(strict=True)
def test_24():
    dicttoolz_.merge(*b"\x12Y\x8f\xa8\xd3.Z\x1d\x05\xf6\x8a\x85(\x98+)\x91\x15\xee")


@pytest.mark.xfail(strict=True)
def test_25():
    dicttoolz_.merge(*(1590,))


@pytest.mark.xfail(strict=True)
def test_26():
    dicttoolz_.merge_with((-1557.97, 1623), *[3094])


def test_27():
    var_0 = dicttoolz_.dissoc(
        d={
            "invert": 2722,
            "__not__": 14,
            "{}() got an unexpected keyword argument '{}'": "m\nl]",
        }
    )
    var_44 = dicttoolz_.merge_with
    dicttoolz_.keyfilter(predicate=var_44, d=var_0)


def test_28():
    dicttoolz_.dissoc(
        {
            " Identity function. Return x\n\n    >>> identity(3)\n    3\n    ": -2173,
            "__module__": -2453,
            ":": 10,
        },
        *b"\x0f"
    )
