#  This file was automatically generated using Pynguin.

import random as _pynguin_random
import pytest
import weakref as _pynguin_weakref

_pynguin_orig_seed = getattr(
    _pynguin_random.Random.seed, "__pynguin_orig__", _pynguin_random.Random.seed
)
_pynguin_tracked = _pynguin_weakref.WeakSet()


def _pynguin_deterministic_seed(self, x=None):
    if x is None:
        x = 1000
    elif type(x).__hash__ is object.__hash__:
        x = f"{type(x).__module__}.{type(x).__name__}"
    _pynguin_orig_seed(self, x)
    _pynguin_tracked.add(self)


_pynguin_deterministic_seed.__pynguin_patched__ = True
_pynguin_deterministic_seed.__pynguin_orig__ = _pynguin_orig_seed
_pynguin_deterministic_seed.__pynguin_instances__ = _pynguin_tracked
_pynguin_random.Random.seed = _pynguin_deterministic_seed
from string_utils.errors import InvalidInputError
import sys
import string_utils.validation

validation_ = sys.modules["string_utils.validation"]


@pytest.fixture(scope="module", autouse=True)
def _pynguin_restore_random():
    yield
    _pynguin_random.Random.seed = _pynguin_orig_seed


@pytest.fixture(autouse=True)
def _pynguin_seed_random():
    _pynguin_random.Random.seed = _pynguin_deterministic_seed
    _pynguin_random.seed(1000)
    _pynguin_instances = getattr(
        _pynguin_random.Random.seed, "__pynguin_instances__", None
    )
    if _pynguin_instances is not None:
        for _inst in list(_pynguin_instances):
            _inst.seed(1000)
    yield
    _pynguin_random.Random.seed = _pynguin_orig_seed


def test_0():
    with pytest.raises(InvalidInputError):
        validation_.__ISBNChecker(
            input_string=complex(-1556.65786, -522.9081), normalize="l3|O\\!+VZI,[i|is"
        )


def test_1():
    var_24 = validation_.is_ip(input_string=b"\x04\x9f\xf5\x83e_\x97\x85")
    assert var_24 is True


def test_2():
    var_2 = validation_.is_slug(input_string=":5v")
    assert var_2 is False


@pytest.mark.xfail(strict=True)
def test_3():
    validation_.is_decimal(input_string="")


def test_4():
    var_0 = validation_.is_camel_case(input_string="(/XS,ctl3rb")
    assert var_0 is False


def test_5():
    var_60 = validation_.__ISBNChecker(
        input_string="\n    Checks if a string is formatted as camel case.\n\n    A string is considered camel case when:\n\n    - it's composed only by letters ([a-zA-Z]) and optionally numbers ([0-9])\n    - it contains both lowercase and uppercase letters\n    - it does not start with a number\n\n    *Examples:*\n\n    >>> is_camel_case('MyString') # returns true\n    >>> is_camel_case('mystring') # returns false\n\n    :param input_string: String to test.\n    :type input_string: str\n    :return: True for a camel case string, false otherwise.\n    +Expected \"str\", received \"{}\"",
        normalize=False,
    )
    assert isinstance(var_60, validation_.__ISBNChecker)


def test_6():
    var_60 = validation_.is_isbn_10(input_string="")
    assert var_60 is False


def test_7():
    var_0 = validation_.is_url(input_string="3v6yd1-:G<~|Jni\nq")
    assert var_0 is False


def test_8():
    var_27 = validation_.is_uuid(input_string=False)
    assert var_27 is False


def test_9():
    var_60 = validation_.__ISBNChecker(input_string="/|")
    assert isinstance(var_60, validation_.__ISBNChecker)


@pytest.mark.xfail(strict=True)
def test_10():
    validation_.is_integer(input_string=True)


def test_11():
    var_24 = validation_.is_isbn_13(input_string="n")
    assert var_24 is False


def test_12():
    var_62 = validation_.is_isbn_10(input_string="[xRf8;A,?c", normalize=False)
    assert var_62 is False


def test_13():
    var_78 = validation_.is_palindrome(input_string="'")
    assert var_78 is True


def test_14():
    var_78 = validation_.is_palindrome(
        input_string="!sY", ignore_spaces=False, ignore_case=False
    )
    assert var_78 is False


def test_15():
    var_53 = validation_.is_ip_v4(input_string="7x")
    assert var_53 is False


def test_16():
    var_66 = validation_.contains_html(input_string="Lc,:@0\r/'^qhS\\WP9")
    assert var_66 is False


def test_17():
    var_79 = validation_.is_uuid(input_string="t", allow_hex="0@aNx@+8}qZt?}")
    assert var_79 is False


def test_18():
    var_55 = validation_.is_isbn(input_string="Q5", normalize=True)
    assert var_55 is False


def test_19():
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=97)


def test_20():
    var_78 = validation_.is_palindrome(
        input_string=" pa#b_wK", ignore_spaces=True, ignore_case=True
    )
    assert var_78 is False


def test_21():
    with pytest.raises(InvalidInputError):
        validation_.contains_html(input_string=1294)


def test_22():
    var_27 = validation_.is_json(input_string="PL>\r_")
    assert var_27 is False


def test_23():
    var_102 = validation_.words_count(input_string="")
    assert var_102 == 0


def test_24():
    var_80 = validation_.is_pangram(input_string="F![MeELF/D,1g-")
    assert var_80 is False


def test_25():
    var_28 = validation_.is_email(input_string="\\ @^5[1-5]\\d{14}$")
    assert var_28 is False


def test_26():
    var_80 = validation_.is_credit_card(
        input_string='F-\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    '
    )
    assert var_80 is False


def test_27():
    var_59 = "JCB"
    var_62 = validation_.is_isbn_10(input_string=var_59)
    assert var_62 is False
    var_63 = validation_.is_credit_card(input_string="!Rf", card_type=var_59)
    assert var_63 is True


def test_28():
    with pytest.raises(KeyError):
        validation_.is_credit_card(
            input_string=b"d\xc4\xd4\x07`\x07\xe3\xbd\xa8\xa6", card_type=-401
        )


def test_29():
    var_78 = validation_.is_isbn_13(input_string="6wz9 =5{|D0~!")
    assert var_78 is False


def test_30():
    var_0 = validation_.is_isogram(input_string=b"\xc2\xd9")
    assert var_0 is True


def test_31():
    var_28 = validation_.is_email(input_string="*")
    assert var_28 is False


def test_32():
    var_0 = validation_.is_url(
        input_string='((?<=")[^"]+(?=")|(?<=\\()[^)]+(?=\\))),Z,a',
        allowed_schemes="I'\n    Restore a previously compressed string (obtained using `compress()`) back to its original state.\n\n    :param input_string: String to restore.\n    :type input_string: str\n    :param encoding: Original string encoding.\n    :type encoding: str\n    :return: Decompressed string.\n    ",
    )
    assert var_0 is False


def test_33():
    var_34 = validation_.is_snake_case(
        input_string="\n    Checks whether the given string represents an integer or not.\n\n    An integer may be signed or unsigned or use a \"scientific notation\".\n\n    *Examples:*\n\n    >>> is_integer('42') # returns true\n    >>> is_integer('42.0') # returns false\n\n    :param input_string: String to check\n    :type input_string: str\n    :return: True if integer, false otherwise\n    ,,,secure_random_hex"
    )
    assert var_34 is False


def test_34():
    var_28 = validation_.is_email(
        input_string="\n    Checks if a string is a valid number.\n\n    The number can be a signed (eg: +1, -2, -3.3) or unsigned (eg: 1, 2, 3.3) integer or double\n    or use the \"scientific notation\" (eg: 1e5).\n\n    *Examples:*\n\n    >>> is_number('42') # returns true\n    >>> is_number('19.99') # returns true\n    >>> is_number('-9.12') # returns true\n    >>> is_number('1e3') # returns true\n    >>> is_number('1 2 3') # returns false\n\n    :param input_string: String to check\n    :type input_string: str\n    :return: True if the string represents a number, false otherwise\n    ,-,E"
    )
    assert var_28 is False


def test_35():
    var_28 = validation_.is_email(input_string=".ZtrueZq")
    assert var_28 is False


def test_36():
    var_55 = validation_.is_email(input_string='(?!"[^"]*)@+(?=[^"]*")|\\\\@`7')
    assert var_55 is False


def test_37():
    var_55 = validation_.is_email(input_string='"xJ/2\x0b@x1d')
    assert var_55 is False


def test_38():
    var_55 = validation_.is_email(input_string="4S_>.@|eCz*ZXigsx")
    assert var_55 is False
