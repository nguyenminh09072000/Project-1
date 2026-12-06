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
        x = 1001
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
    _pynguin_random.seed(1001)
    _pynguin_instances = getattr(
        _pynguin_random.Random.seed, "__pynguin_instances__", None
    )
    if _pynguin_instances is not None:
        for _inst in list(_pynguin_instances):
            _inst.seed(1001)
    yield
    _pynguin_random.Random.seed = _pynguin_orig_seed


@pytest.mark.xfail(strict=True)
def test_0():
    validation_.is_isbn_10(input_string=[], normalize=(570, "|6La:S"))


def test_1():
    var_5 = validation_.is_isbn_10(input_string='T"GMv', normalize=True)
    assert var_5 is False


def test_2():
    var_23 = validation_.is_isbn(input_string="l&J.~$\nI4", normalize=False)
    assert var_23 is False


def test_3():
    var_0 = validation_.is_ip_v6(input_string=complex(-1107.038626, 586.989084))
    assert var_0 is False


def test_4():
    var_9 = validation_.is_email(input_string="{r$47%m]5dfbUw\x0bsu]")
    assert var_9 is False


@pytest.mark.xfail(strict=True)
def test_5():
    validation_.is_integer(input_string=())


def test_6():
    var_28 = validation_.is_decimal(
        input_string="\n    Checks if a string is a valid number.\n\n    The number can be a signed (eg: +1, -2, -3.3) or unsigned (eg: 1, 2, 3.3) integer or double\n    or use the \"scientific notation\" (eg: 1e5).\n\n    *Examples:*\n\n    >>> is_number('42') # returns true\n    >>> is_number('19.99') # returns true\n    >>> is_number('-9.12') # returns true\n    >>> is_number('1e3') # returns true\n    >>> is_number('1 2 3') # returns false\n\n    :param input_string: String to check\n    :type input_string: str\n    :return: True if the string represents a number, false otherwise\n    ,\n,$"
    )
    assert var_28 is False


def test_7():
    var_9 = validation_.is_email(input_string=1250.48)
    assert var_9 is False


def test_8():
    var_22 = validation_.is_credit_card(input_string=True)
    assert var_22 is False


def test_9():
    var_32 = validation_.is_camel_case(input_string=complex(3615.3236, 3817.1))
    assert var_32 is False


def test_10():
    var_20 = validation_.is_snake_case(input_string=-141.19)
    assert var_20 is False


def test_11():
    var_22 = validation_.is_uuid(input_string=b"\x98D\xc7")
    assert var_22 is False


def test_12():
    var_17 = validation_.is_ip_v4(input_string=0)
    assert var_17 is False


def test_13():
    var_27 = validation_.is_ip(input_string=18)
    assert var_27 is False


def test_14():
    var_17 = validation_.is_palindrome(input_string=[False, -936.22])
    assert var_17 is False


def test_15():
    var_31 = validation_.is_pangram(input_string=True)
    assert var_31 is False


def test_16():
    var_0 = validation_.is_credit_card(
        input_string=[],
        card_type={
            "\\s": "\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    Lprettify",
            "^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$": 1059,
        },
    )
    assert var_0 is False
    var_1 = validation_.is_isogram
    var_2 = validation_.is_uuid(input_string=var_1)
    assert var_2 is False
    var_3 = validation_.is_slug(input_string=var_2)
    assert var_3 is False
    var_4 = "_"
    var_7 = validation_.is_number(input_string="\x0b&ZYl$ko(jz2xN{0f")
    assert var_7 is False
    var_8 = validation_.is_pangram(input_string=var_4)
    assert var_8 is False
    var_9 = validation_.is_ip(input_string=var_7)
    assert var_9 is False
    var_11 = validation_.is_string(obj=set())
    assert var_11 is False
    validation_.is_slug(input_string=var_0, separator=var_4)
    with pytest.raises(InvalidInputError):
        validation_.is_number(input_string={"is_ip_v6": False})


def test_17():
    var_0 = validation_.is_isogram(input_string=str)
    assert var_0 is False


def test_18():
    var_24 = validation_.is_slug(input_string=False)
    assert var_24 is False


def test_19():
    var_23 = validation_.words_count(input_string="&l7>e")
    assert var_23 == 2


def test_20():
    var_20 = validation_.is_isbn_13(input_string="q")
    assert var_20 is False


def test_21():
    var_11 = validation_.is_url(input_string=lambda *args, **kwargs: [])
    assert var_11 is False


def test_22():
    var_13 = validation_.is_json(input_string=-667)
    assert var_13 is False


def test_23():
    with pytest.raises(InvalidInputError):
        validation_.contains_html(input_string=3839)


def test_24():
    var_27 = validation_.is_isbn(input_string="q-sPNH\r\x0bQ6);Zo")
    assert var_27 is False


def test_25():
    var_9 = validation_.is_uuid(input_string=b"\xab", allow_hex=True)
    assert var_9 is False
    var_10 = validation_.is_slug(input_string=var_9)
    assert var_10 is False
    var_11 = "_"
    var_12 = validation_.is_number(input_string="\x0b&ZYl$ko(jz2xN{0f")
    assert var_12 is False
    var_13 = validation_.is_pangram(input_string=var_11)
    assert var_13 is False
    var_14 = validation_.is_ip(input_string=var_12)
    assert var_14 is False
    var_15 = validation_.is_string(obj=set())
    assert var_15 is False
    validation_.is_slug(input_string=var_14, separator=var_11)
    with pytest.raises(InvalidInputError):
        validation_.is_number(input_string={"is_ip_v6": False})


def test_26():
    var_23 = validation_.contains_html(input_string="j")
    assert var_23 is False


def test_27():
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=('d"f\n`4 P;6+(b&', "_c::AtAPBK*v"))


def test_28():
    var_27 = validation_.is_isbn(input_string="d<IL@1o/OR")
    assert var_27 is False


def test_29():
    var_17 = validation_.is_snake_case(input_string="oF`\x0bZV+K99s")
    assert var_17 is False


def test_30():
    var_13 = validation_.is_ip_v4(input_string="wi\r6hNsC")
    assert var_13 is False


def test_31():
    var_13 = validation_.is_json(input_string='*t\r?o"Da*E%')
    assert var_13 is False


def test_32():
    var_22 = validation_.is_integer(input_string="\n z")
    assert var_22 is False


def test_33():
    var_0 = 'LH8_HUpID\r)"@O?'
    var_1 = validation_.__ISBNChecker(input_string=var_0)
    assert isinstance(var_1, validation_.__ISBNChecker)
    var_2 = validation_.is_full_string(input_string=False)
    assert var_2 is False
    validation_.is_isogram(input_string=b"\xd9\x81*pt7")
    var_4 = validation_.is_isogram(input_string=var_0)
    assert var_4 is False
    var_5 = validation_.is_integer(input_string=var_0)
    assert var_5 is False
    var_6 = validation_.is_isbn(input_string=var_0)
    assert var_6 is False
    var_7 = "."
    var_8 = validation_.is_decimal(input_string=var_7)
    assert var_8 is False
    var_9 = hash
    var_10 = validation_.is_palindrome(input_string=var_9)
    assert var_10 is False
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=var_4)


def test_34():
    var_0 = 'LH8_HUpID\r)"@O?'
    var_1 = validation_.__ISBNChecker(input_string=var_0)
    assert isinstance(var_1, validation_.__ISBNChecker)
    var_2 = validation_.is_full_string(input_string=False)
    assert var_2 is False
    validation_.is_isogram(input_string=b"\xd9\x81*pt7")
    var_4 = validation_.is_isogram(input_string=var_0)
    assert var_4 is False
    var_5 = validation_.is_integer(input_string=var_0)
    assert var_5 is False
    var_6 = validation_.is_isbn(input_string=var_0)
    assert var_6 is False
    var_7 = "93\n"
    var_8 = validation_.is_decimal(input_string=var_7)
    assert var_8 is False
    var_9 = hash
    var_10 = validation_.is_palindrome(input_string=var_9)
    assert var_10 is False
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=var_4)


def test_35():
    var_23 = validation_.is_credit_card(input_string='wGB"w?q=w%z', card_type=None)
    assert var_23 is False


def test_36():
    var_24 = validation_.is_palindrome(
        input_string="\n    Checks whether the given string represents a decimal or not.\n\n    A decimal may be signed or unsigned or use a \"scientific notation\".\n\n    >>> is_decimal('42.0') # returns true\n    >>> is_decimal('42') # returns false\n\n    :param input_string: String to check\n    :type input_string: str\n    :return: True if integer, false otherwise\n    C^([a-z]+\\d*_[a-z\\d_]*|_+[a-z\\d]+[a-z\\d_]*)$C([a-z]+\\d*-[a-z\\d-]*|-+[a-z\\d]+[a-z\\d-]*)$"
    )
    assert var_24 is False


def test_37():
    var_32 = validation_.is_camel_case(input_string="wf*S#@Z=z~Sww")
    assert var_32 is False


def test_38():
    var_35 = validation_.is_url(input_string="?W~t@")
    assert var_35 is False


def test_39():
    var_0 = "8"
    var_1 = validation_.__ISBNChecker(input_string=var_0)
    assert isinstance(var_1, validation_.__ISBNChecker)
    var_2 = validation_.is_full_string(input_string=False)
    assert var_2 is False
    var_3 = validation_.is_isogram(input_string=b"\xd9\x81*pt7")
    assert var_3 is False
    var_4 = validation_.is_isogram(input_string=var_0)
    assert var_4 is True
    var_5 = validation_.is_integer(input_string=var_0)
    assert var_5 is True
    var_6 = validation_.is_isbn(input_string=var_0)
    assert var_6 is False
    var_7 = "93\n"
    var_8 = validation_.is_decimal(input_string=var_7)
    assert var_8 is False
    var_9 = hash
    var_10 = validation_.is_palindrome(input_string=var_9)
    assert var_10 is False
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=var_4)


def test_40():
    var_36 = validation_.is_slug(
        input_string="([a-z-]+://)([a-z_\\d-]+:[a-z_\\d-]+@)?(www\\.)?((?<!\\.)[a-z\\d]+[a-z\\d.-]+\\.[a-z]{2,6}|\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}|localhost)(:\\d{2,})?(/[a-z\\d_%+-]*)*(\\.[a-z\\d_%+-]+)*(\\?[a-z\\d_+%-=]*)?(#\\S*)?"
    )
    assert var_36 is False


def test_41():
    var_30 = validation_.is_ip(input_string="zC~")
    assert var_30 is False


def test_42():
    var_27 = validation_.is_isbn(input_string="7h%;rWZ\ta/4NN", normalize=False)
    assert var_27 is False


def test_43():
    var_22 = "JCB"
    var_29 = validation_.is_credit_card(input_string=var_22, card_type=var_22)
    assert var_29 is False


def test_44():
    with pytest.raises(KeyError):
        validation_.is_credit_card(
            input_string="q", card_type=b"\x00\x8c\xf8w\x86\x04\x8b\xb6\x07N"
        )


def test_45():
    var_0 = "_;Bi@ShJ^"
    var_23 = validation_.is_url(
        input_string=var_0,
        allowed_schemes={
            "[^\\w\\d]+|_+": 845.48,
            "\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    ": var_0,
            "^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$": False,
        },
    )
    assert var_23 is False


def test_46():
    var_0 = validation_.is_email(input_string="W2gRA/ULw,@cT6ER")
    assert var_0 is False


def test_47():
    var_0 = ".([5DeNx\x0b&de"
    var_23 = validation_.is_url(
        input_string=var_0,
        allowed_schemes={
            "[^\\w\\d]+|_+": 845.48,
            "\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    ": var_0,
            "^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$": False,
        },
    )
    assert var_23 is False
    var_25 = validation_.is_email(input_string=var_0)
    assert var_25 is False


def test_48():
    var_0 = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa4B\r5\t\t%^7[ \x0b~7!`}1="
    var_23 = validation_.is_url(
        input_string=var_0,
        allowed_schemes={
            "[^\\w\\d]+|_+": 845.48,
            "\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    ": var_0,
            "^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$": False,
        },
    )
    assert var_23 is False
    var_25 = validation_.is_email(input_string=var_0)
    assert var_25 is False


def test_49():
    var_0 = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaea%ba.=@pxCL}P"
    var_23 = validation_.is_url(
        input_string=var_0,
        allowed_schemes={
            "[^\\w\\d]+|_+": 845.48,
            "\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    ": var_0,
            "^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$": False,
        },
    )
    assert var_23 is False
    var_25 = validation_.is_email(input_string=var_0)
    assert var_25 is False


def test_50():
    var_0 = "\x0c`.B#T8G@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaSCi:^\\S("
    var_25 = validation_.is_email(input_string=var_0)
    assert var_25 is False


def test_51():
    var_0 = '"=\tm@D#W_'
    var_25 = validation_.is_email(input_string=var_0)
    assert var_25 is False


def test_52():
    var_32 = "[a-zA-Z\\d._\\+\\-'`!%#$&*/=\\?\\^\\{\\}\\|~\\\\]+@[a-z\\d-]+\\.?[a-z\\d-]+\\,.[a-z]{2,4}"
    var_38 = validation_.is_json(input_string=var_32)
    assert var_38 is False


def test_53():
    var_24 = validation_.is_palindrome(
        input_string="bgr]+eX?iXo4b=_HBs", ignore_spaces=True
    )
    assert var_24 is False


def test_54():
    var_32 = "_"
    var_46 = validation_.is_palindrome(input_string=var_32, ignore_spaces=True)
    assert var_46 is True
