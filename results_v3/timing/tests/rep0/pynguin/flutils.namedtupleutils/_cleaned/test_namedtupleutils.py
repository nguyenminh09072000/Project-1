#  This file was automatically generated using Pynguin.

import pytest
import sys
import flutils.namedtupleutils

namedtupleutils_ = sys.modules["flutils.namedtupleutils"]


@pytest.mark.xfail(strict=True)
def test_0():
    namedtupleutils_.to_namedtuple(obj=2027.96)


def test_1():
    var_2 = namedtupleutils_.to_namedtuple(obj={})
    assert len(var_2) == 0


def test_2():
    namedtupleutils_.to_namedtuple(
        obj=["R?NWzC>xha58C}&$", True, "The name of the cherry-picked module."]
    )


def test_3():
    var_11 = namedtupleutils_.to_namedtuple(
        obj={
            "A property decorator that is only computed once per instance and then\n    replaces itself with an ordinary attribute.\n\n    Deleting the attribute resets the property.\n\n    Note:\n        In Python 3.8 the :obj:`functools.cached_property` decorator was\n        added. It is recommended to use the built-in\n        :obj:`functools.cached_property`; provided you're using\n        Python >= 3.8.  :obj:`~flutils.decorators.cached_property` remains\n        for use with Python 3.6 and 3.7.\n\n    Example:\n\n        Code::\n\n            from flutils.decorators import cached_property\n\n            class MyClass:\n\n                def __init__(self):\n                    self.x = 5\n\n                @cached_property\n                def y(self):\n                    return self.x + 1\n\n        Usage:\n\n            >>> obj = MyClass()\n            >>> obj.y\n            6\n\n    *New in version 0.2.0*\n\n    This decorator is a derivative work of\n    `cached_property <https://bit.ly/2R9U3Qa>`__ and is:\n\n    `Copyright © 2015 Daniel Greenfeld; All Rights Reserved\n    <https://bit.ly/2CwtJM1>`__\n\n    Also this decorator is a derivative work of\n    `cached_property  <https://bit.ly/2JbYB5L>`__ and is:\n\n    `Copyright © 2011 Marcel Hellkamp <https://bit.ly/2ECEO0M>`__\n\n    ": "L8bXRn~di",
            "Wraps a single paragraph.\n\n        Args:\n            text (str): The text to be wrapped.\n\n         Returns:\n              A single :obj:`str` containing the wrapped paragraph.\n        ": -1065.04,
        }
    )
    assert len(var_11) == 0
    var_18 = namedtupleutils_.to_namedtuple(obj=var_11)
    assert len(var_18) == 0


@pytest.mark.xfail(strict=True)
def test_4():
    namedtupleutils_.to_namedtuple(
        obj=b"\x16c\xfe\xbf\xbaw\x91X\xf1\xe9\x07\xc8S\xa0\x1e\x02\x12\x08"
    )


def test_5():
    namedtupleutils_.to_namedtuple(obj=())


def test_6():
    var_11 = namedtupleutils_.to_namedtuple(
        obj={
            "A property decorator that is only computed once per instance and then\n    replaces itself with an ordinary attribute.\n\n    Deleting the attribute resets the property.\n\n    Note:\n        In Python 3.8 the :obj:`functools.cached_property` decorator was\n        added. It is recommended to use the built-in\n        :obj:`functools.cached_property`; provided you're using\n        Python >= 3.8.  :obj:`~flutils.decorators.cached_property` remains\n        for use with Python 3.6 and 3.7.\n\n    Example:\n\n        Code::\n\n            from flutils.decorators import cached_property\n\n            class MyClass:\n\n                def __init__(self):\n                    self.x = 5\n\n                @cached_property\n                def y(self):\n                    return self.x + 1\n\n        Usage:\n\n            >>> obj = MyClass()\n            >>> obj.y\n            6\n\n    *New in version 0.2.0*\n\n    This decorator is a derivative work of\n    `cached_property <https://bit.ly/2R9U3Qa>`__ and is:\n\n    `Copyright © 2015 Daniel Greenfeld; All Rights Reserved\n    <https://bit.ly/2CwtJM1>`__\n\n    Also this decorator is a derivative work of\n    `cached_property  <https://bit.ly/2JbYB5L>`__ and is:\n\n    `Copyright © 2011 Marcel Hellkamp <https://bit.ly/2ECEO0M>`__\n\n    ": "L8bXRn~di",
            "Wraps a single paragraph.\n\n        Args:\n            text (str): The text to be wrapped.\n\n         Returns:\n              A single :obj:`str` containing the wrapped paragraph.\n        ": -1065.04,
        }
    )
    assert len(var_11) == 0


def test_7():
    var_8 = namedtupleutils_.to_namedtuple(
        obj={
            "Return the character length of the given\n    :obj:`Sequence <typing.Sequence>` without counting any ANSI codes.\n\n    *New in version 0.6*\n\n    Args:\n         seq (:obj:`Sequence <typing.Sequence>`): A string or a list/tuple\n             of strings.\n\n    :rtype:\n        :obj:`int`\n\n    Example:\n        >>> from flutils.txtutils import len_without_ansi\n        >>> text = '\\x1b[38;5;209mfoobar\\x1b[0m'\n        >>> len_without_ansi(text)\n        6\n    ": "file",
            "decode": 70,
            "The given 'cmd', %r, must be of type: str, bytes, list or tuple.  Got: %r": 389,
        }
    )
    assert len(var_8) == 1


def test_8():
    var_8 = namedtupleutils_.to_namedtuple(
        obj={
            "Return the character length of the given\n    :obj:`Sequence <typing.Sequence>` without counting any ANSI codes.\n\n    *New in version 0.6*\n\n    Args:\n         seq (:obj:`Sequence <typing.Sequence>`): A string or a list/tuple\n             of strings.\n\n    :rtype:\n        :obj:`int`\n\n    Example:\n        >>> from flutils.txtutils import len_without_ansi\n        >>> text = '\\x1b[38;5;209mfoobar\\x1b[0m'\n        >>> len_without_ansi(text)\n        6\n    ": "file",
            "decode": 70,
            "The given 'cmd', %r, must be of type: str, bytes, list or tuple.  Got: %r": 389,
        }
    )
    assert len(var_8) == 1
    var_10 = namedtupleutils_.to_namedtuple(obj=var_8)
    assert len(var_10) == 1
