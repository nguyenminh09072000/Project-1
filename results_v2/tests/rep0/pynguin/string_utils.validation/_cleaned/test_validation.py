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
    validation_.is_isbn_13(input_string=[True, True, "G(@'5@8Vd&2+VF<.!"])


def test_1():
    var_4 = validation_.is_isbn(input_string="vC%*Jpdu")
    assert var_4 is False


def test_2():
    var_2 = validation_.is_json(input_string=complex(1320.834873, -2357.223208))
    assert var_2 is False


def test_3():
    var_17 = validation_.is_ip_v4(input_string="start")
    assert var_17 is False


@pytest.mark.xfail(strict=True)
def test_4():
    validation_.is_decimal(input_string=1)


def test_5():
    var_6 = validation_.is_integer(input_string="7j")
    assert var_6 is False


def test_6():
    var_18 = validation_.is_decimal(input_string="].U:w\nPysk`<Lbs6pV")
    assert var_18 is False


def test_7():
    var_11 = validation_.is_url(input_string={"e)9v+AD.&u", 2339, "!2"})
    assert var_11 is False


def test_8():
    var_22 = validation_.is_email(input_string="An''V")
    assert var_22 is False


def test_9():
    var_16 = validation_.is_credit_card(input_string=True)
    assert var_16 is False


def test_10():
    var_22 = validation_.is_camel_case(input_string=b"i\xcc\x97P\x1e")
    assert var_22 is False


def test_11():
    var_17 = validation_.is_camel_case(input_string="w#\\q75?'/x&y>F?!{ts")
    assert var_17 is False


def test_12():
    var_30 = validation_.is_uuid(input_string={"D6[}V);[VoZDE", True, 2})
    assert var_30 is False


def test_13():
    var_17 = validation_.is_ip_v4(input_string=complex(-49.0, -595.7686))
    assert var_17 is False


def test_14():
    var_15 = validation_.is_ip(input_string=False)
    assert var_15 is False


def test_15():
    var_16 = validation_.is_palindrome(input_string=1)
    assert var_16 is False


def test_16():
    var_4 = validation_.is_isogram(input_string=[-796, 1280, True])
    assert var_4 is False


def test_17():
    var_14 = validation_.is_slug(input_string=130)
    assert var_14 is False


def test_18():
    var_14 = validation_.contains_html(input_string="SyZ?ylH}o/6H\t")
    assert var_14 is False


def test_19():
    var_17 = validation_.words_count(input_string="")
    assert var_17 == 0


def test_20():
    var_30 = validation_.is_isbn_10(
        input_string="\n    Check if a string is not empty (it must contains at least one non space character).\n\n    *Examples:*\n\n    >>> is_full_string(None) # returns false\n    >>> is_full_string('') # returns false\n    >>> is_full_string(' ') # returns false\n    >>> is_full_string('hello') # returns true\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if not empty, false otherwise.\n    ",
        normalize=True,
    )
    assert var_30 is False


def test_21():
    var_21 = validation_.is_isbn_13(input_string="N'q/I")
    assert var_21 is False


def test_22():
    var_21 = validation_.is_snake_case(input_string=-1183.21)
    assert var_21 is False


def test_23():
    var_28 = validation_.is_ip(input_string="NH!C")
    assert var_28 is False


def test_24():
    var_9 = validation_.is_pangram(input_string=set())
    assert var_9 is False


def test_25():
    var_7 = validation_.is_isogram(input_string="B[V8,.t 3/KJ1(,%R,c")
    assert var_7 is False


def test_26():
    var_21 = validation_.is_slug(input_string="l\nia0")
    assert var_21 is False


def test_27():
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=())


def test_28():
    var_4 = validation_.is_isbn(
        input_string="\n    Checks if a string is a valid ip v6.\n\n    *Examples:*\n\n    >>> is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') # returns true\n    >>> is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') # returns false (invalid \"?\")\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if a v6 ip, false otherwise.\n    \"\\s",
        normalize=False,
    )
    assert var_4 is False


def test_29():
    var_4 = validation_.is_isbn(input_string="\r/\n9orrj;j\n|B")
    assert var_4 is False


def test_30():
    var_4 = validation_.is_email(input_string=set())
    assert var_4 is False


def test_31():
    var_4 = validation_.is_isbn(input_string="1\x0beC1H\\ D*N*\x0b")
    assert var_4 is False


def test_32():
    var_4 = validation_.is_isbn(input_string=">B,<1]o}oJ")
    assert var_4 is False


def test_33():
    var_16 = validation_.is_credit_card(input_string=')[VG=(ohS\\{",')
    assert var_16 is False


def test_34():
    var_12 = validation_.is_pangram(input_string="m")
    assert var_12 is False


@pytest.mark.xfail(strict=True)
def test_35():
    var_0 = "2q!|3\x0b*@~Y"
    var_6 = lambda *args, **kwargs: []
    var_7 = validation_.is_snake_case(input_string=var_0, separator=var_0)
    assert var_7 is False
    validation_.is_integer(input_string=var_6)


def test_36():
    var_2 = validation_.is_json(input_string="&fL;ELss")
    assert var_2 is False


def test_37():
    var_24 = validation_.is_uuid(
        input_string={},
        allow_hex=b"\xb6.\xe7y\xc0\xd8\x9a\xaf\xfb&\xa8\x06l\xc4\x18H\xf0\xdb\xb3",
    )
    assert var_24 is False


def test_38():
    var_0 = validation_.is_email(input_string="dL:&q,zk]5@<$`i%xC")
    assert var_0 is False


def test_39():
    var_2 = validation_.is_palindrome(input_string="Vd&\"z'?a,s(Icr\x0c2!d")
    assert var_2 is False


def test_40():
    with pytest.raises(InvalidInputError):
        validation_.contains_html(input_string={})


def test_41():
    var_16 = validation_.is_decimal(input_string="0")
    assert var_16 is False
    var_18 = validation_.is_isbn(input_string="f<")
    assert var_18 is False
    with pytest.raises(InvalidInputError):
        validation_.__ISBNChecker(input_string=var_18)


def test_42():
    var_12 = "B2Zzt;w<+)~FE_,B"
    var_14 = validation_.contains_html(input_string=var_12)
    assert var_14 is False
    var_16 = validation_.is_palindrome(input_string=var_12)
    assert var_16 is False


def test_43():
    var_18 = validation_.is_url(input_string="/")
    assert var_18 is False


def test_44():
    var_1 = "`G.@8QF"
    var_18 = validation_.is_email(input_string=var_1)
    assert var_18 is False
    var_27 = validation_.is_isbn(input_string=var_1, normalize=False)
    assert var_27 is False


def test_45():
    var_6 = validation_.is_integer(input_string="2")
    assert var_6 is True


def test_46():
    var_1 = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaMO+'{@/CV^"
    var_4 = validation_.is_email(input_string=var_1)
    assert var_4 is False


def test_47():
    var_22 = validation_.is_url(
        input_string="l_Ed|y XP{ca", allowed_schemes=complex(637.3177, 1187.32)
    )
    assert var_22 is False


def test_48():
    with pytest.raises(KeyError):
        validation_.is_credit_card(
            input_string="ey([a-z-]+://)([a-z_\\d-]+:[a-z_\\d-]+@)?(www\\.)?((?<!\\.)[a-z\\d]+[a-z\\d.-]+\\.[a-z]{2,6}|\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}|localhost)(:\\d{2,})?(/[a-z\\d_%+-]*)*(\\.[a-z\\d_%+-]+)*(\\?[a-z\\d_+%-=]*)?(#\\S*)?ycontains_html",
            card_type=b"L-\xfdhK\xba9\xc2\xd1\xfe\xf8\xa2",
        )


def test_49():
    var_12 = "1 A ({}) \n    Checks whether the given string represents an integer or not.\n\n    An integer may be signed or unsigned or use a \"scientific notation\".\n\n    *Examples:*\n\n    >>> is_integer('42') # returns true\n    >>> is_integer('42.0') # returns false\n\n    :param input_string: String to check\n    :type input_string: str\n    :return: True if integer, false otherwise\n    "
    var_17 = validation_.is_string(obj=lambda *args, **kwargs: [-2259.1])
    assert var_17 is False
    var_18 = validation_.is_email(input_string=var_12)
    assert var_18 is False


def test_50():
    var_1 = ".,,,- l"
    var_4 = validation_.is_email(input_string=var_1)
    assert var_4 is False


def test_51():
    var_1 = "@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaak&w:sZDU*`{Qby,"
    var_18 = validation_.is_email(input_string=var_1)
    assert var_18 is False
    var_27 = validation_.is_isbn(input_string=var_1, normalize=False)
    assert var_27 is False


def test_52():
    var_12 = "G"
    var_14 = validation_.contains_html(input_string=var_12)
    assert var_14 is False
    var_16 = validation_.is_palindrome(input_string=var_12)
    assert var_16 is True


def test_53():
    var_30 = validation_.is_palindrome(input_string="ac;*D*", ignore_spaces=True)
    assert var_30 is False


def test_54():
    var_1 = "wED.xL(amiTK\\@\\Yj@"
    var_4 = validation_.is_email(input_string=var_1)
    assert var_4 is False
