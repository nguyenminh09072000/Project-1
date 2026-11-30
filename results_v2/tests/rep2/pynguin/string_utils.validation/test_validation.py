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
        x = 1002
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
    _pynguin_random.seed(1002)
    _pynguin_instances = getattr(
        _pynguin_random.Random.seed, "__pynguin_instances__", None
    )
    if _pynguin_instances is not None:
        for _inst in list(_pynguin_instances):
            _inst.seed(1002)
    yield
    _pynguin_random.Random.seed = _pynguin_orig_seed


@pytest.mark.xfail(strict=True)
def test_0():
    validation_.is_isbn(input_string=())


def test_1():
    var_57 = validation_.is_isbn_13(input_string="eKWTZ`:BaNlQM")
    assert var_57 is False


def test_2():
    var_57 = validation_.is_isbn_13(input_string="D\x0br6m", normalize=True)
    assert var_57 is False


def test_3():
    var_17 = validation_.is_isbn(input_string="bb")
    assert var_17 is False


def test_4():
    var_0 = validation_.is_palindrome(input_string=True)
    assert var_0 is False


def test_5():
    var_26 = validation_.is_email(input_string='?"#cG')
    assert var_26 is False


def test_6():
    with pytest.raises(InvalidInputError):
        validation_.is_number(
            input_string=b"\x9a\xdb\xc6\xc6\x1e\xd5\xfa\xc8A+\xb4\xaa\xc2{\xde"
        )


def test_7():
    var_9 = validation_.is_integer(input_string="is_email")
    assert var_9 is False


def test_8():
    var_62 = validation_.is_url(
        input_string=b"j\xf2\x16\x84\x89\xc8\xba\xc9\n@'p-9\x921\x86\xaf\xee"
    )
    assert var_62 is False


def test_9():
    var_10 = validation_.is_email(input_string={"utf-8+asciify"})
    assert var_10 is False


def test_10():
    var_62 = validation_.is_camel_case(input_string={1565.39})
    assert var_62 is False


def test_11():
    var_24 = validation_.is_json(input_string=set())
    assert var_24 is False


def test_12():
    var_33 = validation_.is_json(input_string="\\l:0G\n1j1h3")
    assert var_33 is False


def test_13():
    var_23 = validation_.is_uuid(
        input_string=lambda *args, **kwargs: [
            "\n    Checks whether the given string represents a decimal or not.\n\n    A decimal may be signed or unsigned or use a \"scientific notation\".\n\n    >>> is_decimal('42.0') # returns true\n    >>> is_decimal('42') # returns false\n\n    :param input_string: String to check\n    :type input_string: str\n    :return: True if integer, false otherwise\n    "
        ]
    )
    assert var_23 is False


def test_14():
    var_8 = validation_.is_ip_v4(input_string=False)
    assert var_8 is False


def test_15():
    var_61 = validation_.is_ip(input_string=set())
    assert var_61 is False


def test_16():
    var_64 = validation_.is_pangram(input_string=complex(8573.2, 877.714895))
    assert var_64 is False


def test_17():
    var_25 = validation_.is_slug(input_string=())
    assert var_25 is False


def test_18():
    with pytest.raises(InvalidInputError):
        validation_.contains_html(input_string=["'ZFckzp", "60`"])


def test_19():
    var_31 = validation_.words_count(input_string="X}&&6c\x0cL1mjE)Nzy,\nm")
    assert var_31 == 5


def test_20():
    var_68 = validation_.is_isbn_10(input_string="FF0s01-")
    assert var_68 is False


def test_21():
    var_17 = validation_.is_isbn(input_string='Qy\nvGF1sX0d;Kp"$\t', normalize=False)
    assert var_17 is False


def test_22():
    var_61 = validation_.is_decimal(input_string="ge=e9Tu|o%")
    assert var_61 is False


def test_23():
    var_70 = validation_.is_snake_case(input_string=(True, 2165.96))
    assert var_70 is False


def test_24():
    var_60 = validation_.is_isogram(input_string=-3315.05)
    assert var_60 is False


def test_25():
    var_61 = validation_.contains_html(input_string='$-%-"')
    assert var_61 is False


def test_26():
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=1933.14)


def test_27():
    var_17 = validation_.is_isbn(input_string="yUt\x0b+*^{o(")
    assert var_17 is False


def test_28():
    var_20 = validation_.is_credit_card(
        input_string=bool, card_type=b"\x94D\xa2]P1\xf0B\xc4\xa9\x86\xbbw\x04>"
    )
    assert var_20 is False


def test_29():
    var_28 = validation_.is_camel_case(
        input_string="\x0c:snake_case_to_camel:5:\n    Check if a string is not empty (it must contains at least one non space character).\n\n    *Examples:*\n\n    >>> is_full_string(None) # returns false\n    >>> is_full_string('') # returns false\n    >>> is_full_string(' ') # returns false\n    >>> is_full_string('hello') # returns true\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if not empty, false otherwise.\n    "
    )
    assert var_28 is False


def test_30():
    var_27 = validation_.is_slug(input_string="K{~)jG8C+Dh:N%")
    assert var_27 is False


def test_31():
    var_17 = validation_.is_url(
        input_string="VB]", allowed_schemes=complex(-3497.5, -4243.525)
    )
    assert var_17 is False


def test_32():
    var_64 = validation_.is_pangram(input_string=" Y:Ye")
    assert var_64 is False


def test_33():
    var_17 = validation_.is_url(input_string="M\n)")
    assert var_17 is False


def test_34():
    var_29 = validation_.is_snake_case(input_string="It\n9>k")
    assert var_29 is False


def test_35():
    var_23 = validation_.is_uuid(
        input_string=b"K\xeeJ}{\xdd\xc8\xe3\xb8\n[", allow_hex=True
    )
    assert var_23 is False


def test_36():
    var_20 = validation_.is_credit_card(input_string="[w&X")
    assert var_20 is False


def test_37():
    var_61 = validation_.is_ip(
        input_string="^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$.2.^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$"
    )
    assert var_61 is False


def test_38():
    var_35 = validation_.is_palindrome(input_string="4.:Lp")
    assert var_35 is False


def test_39():
    var_39 = validation_.is_palindrome(input_string="2")
    assert var_39 is True


def test_40():
    var_60 = validation_.is_isogram(input_string="s2\tN-kYsEJjmAQ~8GF")
    assert var_60 is False


def test_41():
    var_17 = validation_.is_isbn(input_string="7$(Dm)i.\\S\n\x0bc")
    assert var_17 is False


def test_42():
    var_26 = validation_.is_email(input_string="uc}?@\x0bH+n")
    assert var_26 is False


def test_43():
    var_61 = "2"
    var_57 = validation_.is_decimal(input_string=var_61)
    assert var_57 is False


def test_44():
    var_16 = 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa;"3Gq ]:i>9"D.ORL@p'
    var_17 = "\\ shuf]le"
    var_18 = validation_.is_email(input_string=var_16)
    assert var_18 is False
    var_19 = validation_.contains_html(input_string=var_17)
    assert var_19 is False
    var_20 = validation_.is_pangram
    var_21 = validation_.is_camel_case(input_string=var_16)
    assert var_21 is False
    var_22 = validation_.is_credit_card(input_string=var_17)
    assert var_22 is False
    var_23 = validation_.is_json(input_string=var_20)
    assert var_23 is False
    var_24 = validation_.is_credit_card(input_string=0)
    assert var_24 is False


def test_45():
    with pytest.raises(KeyError):
        validation_.is_credit_card(
            input_string="B", card_type=b"7\xffuv\xb59\xc8\x10\x95\x80g\x13#\x11\xbf"
        )


def test_46():
    var_5 = "JCB"
    var_20 = validation_.is_credit_card(input_string=var_5, card_type=var_5)
    assert var_20 is False


def test_47():
    var_16 = "@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaab]>[ze=huMwQQdUA6o"
    var_18 = validation_.is_email(input_string=var_16)
    assert var_18 is False
    var_19 = set()
    var_20 = validation_.is_isbn(input_string=var_16, normalize=var_19)
    assert var_20 is False


def test_48():
    var_16 = '".dY@*E[Nh~}'
    var_18 = validation_.is_email(input_string=var_16)
    assert var_18 is False


def test_49():
    var_39 = validation_.is_palindrome(
        input_string="size must be >= 1:@", ignore_spaces=True
    )
    assert var_39 is False


def test_50():
    var_9 = validation_.is_integer(input_string="2")
    assert var_9 is True


def test_51():
    var_21 = validation_.is_email(
        input_string='\n    Turns a string into a boolean based on its content (CASE INSENSITIVE).\n\n    A positive boolean (True) is returned if the string value is one of the following:\n\n    - "true"\n    - "1"\n    - "yes"\n    - "y"\n\n    Otherwise False is returned.\n\n    *Examples:*\n\n    >>> booleanize(\'true\') # returns True\n    >>> booleanize(\'YES\') # returns True\n    >>> booleanize(\'nope\') # returns False\n\n    :param input_string: String to convert\n    :type input_string: str\n    :return: True if the string contains a boolean-like positive value, false otherwise\n    .d.DISCOVER.F'
    )
    assert var_21 is False


def test_52():
    var_19 = validation_.is_email(input_string=".>G-p!\x0bu\x0c.y4>L")
    assert var_19 is False


def test_53():
    var_16 = '".@*ONk~}'
    var_27 = validation_.is_email(input_string=var_16)
    assert var_27 is False


@pytest.mark.xfail(strict=True)
def test_54():
    var_0 = '(?!"[^"]*)@+(?=[^"]*")|\\\\@'
    var_1 = validation_.is_decimal(input_string=var_0)
    assert var_1 is False
    var_2 = validation_.is_isogram(input_string=var_1)
    assert var_2 is False
    var_3 = validation_.is_json(input_string=var_0)
    assert var_3 is False
    var_4 = validation_.is_email(input_string=var_0)
    assert var_4 is False
    var_5 = validation_.__ISBNChecker(input_string=var_0)
    assert isinstance(var_5, validation_.__ISBNChecker)
    var_6 = var_5.is_isbn_13()
    assert var_6 is False
    var_7 = '|q!q"qVISA'
    validation_.is_decimal(input_string=var_7)
    var_9 = str
    validation_.is_decimal(input_string=var_9)
