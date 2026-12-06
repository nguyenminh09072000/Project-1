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


@pytest.mark.xfail(strict=True)
def test_0():
    validation_.is_isbn(input_string=complex(-127.0, 1863.51319))


def test_1():
    var_39 = validation_.is_isbn(input_string="compress random_string prettify")
    assert var_39 is False


def test_2():
    var_62 = validation_.is_palindrome(input_string=validation_.is_number)
    assert var_62 is False


def test_3():
    var_40 = validation_.is_palindrome(input_string="is_email", ignore_spaces=440.96)
    assert var_40 is False


@pytest.mark.xfail(strict=True)
def test_4():
    validation_.is_integer(
        input_string={
            "^([+\\-]?)((\\d+)(\\.\\d+)?(e\\d+)?|\\.\\d+)$": True,
            "\n    Convert a snake case string into a camel case one.\n    (The original string is returned if is not a valid snake case string)\n\n    *Example:*\n\n    >>> snake_case_to_camel('the_snake_is_green') # returns 'TheSnakeIsGreen'\n\n    :param input_string: String to convert.\n    :type input_string: str\n    :param upper_case_first: True to turn the first letter into uppercase (default).\n    :type upper_case_first: bool\n    :param separator: Sign to use as separator (default to \"_\").\n    :type separator: str\n    :return: Converted string\n    ": False,
        }
    )


def test_5():
    var_19 = validation_.is_integer(input_string="\x0bUXZi")
    assert var_19 is False


def test_6():
    var_21 = validation_.is_decimal(input_string="{w=5(&N%C(h")
    assert var_21 is False


def test_7():
    var_22 = validation_.is_url(input_string=set)
    assert var_22 is False


def test_8():
    var_47 = validation_.is_credit_card(input_string=None)
    assert var_47 is False


@pytest.mark.xfail(strict=True)
def test_9():
    validation_.is_camel_case(input_string=-3090)


def test_10():
    var_47 = validation_.is_camel_case(
        input_string="\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    \\+"
    )
    assert var_47 is True


def test_11():
    var_48 = validation_.is_uuid(input_string=set())
    assert var_48 is False


def test_12():
    var_39 = validation_.is_ip(input_string=set())
    assert var_39 is False


def test_13():
    var_71 = validation_.is_isogram(
        input_string={
            "\n    Checks if the string is an isogram (https://en.wikipedia.org/wiki/Isogram).\n\n    *Examples:*\n\n    >>> is_isogram('dermatoglyphics') # returns true\n    >>> is_isogram('hello') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if isogram, false otherwise.\n    ": 3,
            "camel_case_to_snake": 6,
            "(\\({2,}|\\){2,}|\\[{2,}|\\]{2,}|{{2,}|\\}{2,}|:{2,}|,{2,}|;{2,}|\\+{2,}|-{2,}|\\s{2,}|%{2,}|={2,}|\"{2,}|\\'{2,})": "2 is_url e",
        }
    )
    assert var_71 is False


def test_14():
    var_54 = validation_.is_slug(
        input_string=b'H>\x9f\x11\x1d\x19\xfc\xde"\xebX\xfa\xa7\xc7\xbf'
    )
    assert var_54 is False


def test_15():
    with pytest.raises(InvalidInputError):
        validation_.contains_html(input_string="\x0c8*i.(.")


def test_16():
    var_49 = validation_.words_count(input_string="aEV\x0cTw;Mx.^")
    assert var_49 == 3


def test_17():
    var_48 = validation_.is_isbn_10(input_string=" M")
    assert var_48 is False


def test_18():
    var_48 = validation_.is_snake_case(input_string=False)
    assert var_48 is True


def test_19():
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=None)


def test_20():
    var_53 = validation_.is_isbn_13(input_string="*>NZAkS@BpLd{DZh3cJ", normalize=False)
    assert var_53 is False


def test_21():
    var_39 = validation_.is_ip(input_string="2_i")
    assert var_39 is False


def test_22():
    var_46 = validation_.is_isogram(input_string="2")
    assert var_46 is True


def test_23():
    var_40 = validation_.is_slug(input_string=":z^3[47]\\d{13}$z:")
    assert var_40 is False


@pytest.mark.xfail(strict=True)
def test_24():
    validation_.contains_html(input_string=65)


def test_25():
    var_39 = validation_.is_isbn(input_string="Wb2lL", normalize=False)
    assert var_39 is False


def test_26():
    var_39 = validation_.is_isbn(input_string="x\r4~Xtzi*=")
    assert var_39 is False


def test_27():
    var_31 = validation_.is_json(input_string={})
    assert var_31 is False


def test_28():
    var_62 = validation_.is_pangram(input_string=-421.73)
    assert var_62 is False


def test_29():
    var_57 = validation_.is_url(input_string="2YTN/eG+?}/9fz~}")
    assert var_57 is False


def test_30():
    var_47 = validation_.is_credit_card(input_string=")r-\r_JTJ'Y\r4")
    assert var_47 is False


def test_31():
    var_36 = validation_.is_email(input_string="\n")
    assert var_36 is False


def test_32():
    var_61 = validation_.is_pangram(input_string=",C{;_dX")
    assert var_61 is False


def test_33():
    var_50 = validation_.is_email(input_string="'j:T{+7\"v4F|X .Cd%3")
    assert var_50 is False


def test_34():
    var_26 = validation_.is_snake_case(input_string=" mKnDH+DG0CAhNf")
    assert var_26 is False


def test_35():
    var_39 = validation_.is_isbn(input_string="}@\nN}5)Y-@\\Pfs")
    assert var_39 is False


def test_36():
    var_22 = validation_.is_uuid(input_string=True, allow_hex=407.15)
    assert var_22 is False


def test_37():
    var_40 = validation_.is_palindrome(input_string="H=l", ignore_case=True)
    assert var_40 is False


def test_38():
    var_39 = validation_.is_isbn(input_string="9a('I=om?ce!\t")
    assert var_39 is False


def test_39():
    var_52 = validation_.is_url(input_string="^", allowed_schemes=(True, 1631))
    assert var_52 is False


def test_40():
    with pytest.raises(KeyError):
        validation_.is_credit_card(input_string="\n, ", card_type=568)


def test_41():
    var_26 = validation_.is_json(
        input_string="ei2i0i\n    Checks if a string is a valid credit card number.\n    If card type is provided then it checks against that specific type only,\n    otherwise any known credit card number will be accepted.\n\n    Supported card types are the following:\n\n    - VISA\n    - MASTERCARD\n    - AMERICAN_EXPRESS\n    - DINERS_CLUB\n    - DISCOVER\n    - JCB\n\n    :param input_string: String to check.\n    :type input_string: str\n    :param card_type: Card type. Default to None (any card).\n    :type card_type: str\n\n    :return: True if credit card, false otherwise.\n    "
    )
    assert var_26 is False


def test_42():
    var_0 = "JCB"
    var_58 = validation_.is_ip(input_string=var_0)
    assert var_58 is False
    var_60 = validation_.is_credit_card(input_string=var_0, card_type=var_0)
    assert var_60 is False
    var_70 = validation_.is_json(input_string=[])
    assert var_70 is False


def test_43():
    var_40 = validation_.is_palindrome(input_string="S", ignore_case=True)
    assert var_40 is True


def test_44():
    var_8 = "2"
    var_21 = validation_.is_decimal(input_string=var_8)
    assert var_21 is False
    with pytest.raises(InvalidInputError):
        validation_.__ISBNChecker(
            input_string=var_21, normalize=b"\x99`_\x12h\xc2\x92\xd5]"
        )


def test_45():
    var_26 = validation_.is_integer(input_string="2")
    assert var_26 is True


def test_46():
    var_59 = validation_.is_json(
        input_string="[a-zA-Z\\d._\\+\\-'`!%#$&*/=\\?\\^\\{\\}\\|~\\\\]+@[a-z\\d-]+\\.?[a-z\\d-]+\\.[a-z]{2,4}"
    )
    assert var_59 is False
