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
        validation_.__ISBNChecker(input_string=b"\x14c a\xe1\x9f\x90Zl")


def test_1():
    var_8 = validation_.is_isbn_10(input_string="f:f:f", normalize=True)
    assert var_8 is False


def test_2():
    var_7 = validation_.is_isbn(input_string="fIbIb")
    assert var_7 is False


def test_3():
    var_6 = validation_.is_url(input_string=2)
    assert var_6 is False


def test_4():
    var_13 = validation_.is_camel_case(
        input_string="\n    Similarly to native Python's `range()`, returns a Generator object which generates a new roman number\n    on each iteration instead of an integer.\n\n    *Example:*\n\n    >>> for n in roman_range(7): print(n)\n    >>> # prints: I, II, III, IV, V, VI, VII\n    >>> for n in roman_range(start=7, stop=1, step=-1): print(n)\n    >>> # prints: VII, VI, V, IV, III, II, I\n\n    :param stop: Number at which the generation must stop (must be <= 3999).\n    :param start: Number at which the generation must start (must be >= 1).\n    :param step: Increment of each generation step (default to 1).\n    :return: Generator of roman numbers.\n    .b.ascii"
    )
    assert var_13 is False


def test_5():
    with pytest.raises(InvalidInputError):
        validation_.is_number(input_string=())


def test_6():
    var_18 = validation_.is_integer(input_string="^;")
    assert var_18 is False


def test_7():
    var_12 = validation_.is_decimal(input_string="!-}$cVhKPQU*P\n)~6,")
    assert var_12 is False


def test_8():
    var_10 = validation_.is_email(input_string="os")
    assert var_10 is False


def test_9():
    var_14 = validation_.is_credit_card(input_string=None)
    assert var_14 is False


def test_10():
    var_13 = validation_.is_camel_case(
        input_string=b"Q\x9e\xdd\xe0\xfc\x83\xc708o\x9d|b\xc5"
    )
    assert var_13 is False


def test_11():
    var_11 = validation_.is_uuid(input_string=[])
    assert var_11 is False


def test_12():
    var_9 = validation_.is_ip(input_string=validation_.is_slug)
    assert var_9 is False


def test_13():
    var_10 = validation_.is_palindrome(input_string=set())
    assert var_10 is False


def test_14():
    var_11 = validation_.is_isogram(input_string={})
    assert var_11 is False


def test_15():
    var_11 = validation_.is_slug(input_string=None)
    assert var_11 is False


def test_16():
    var_12 = validation_.contains_html(input_string="%5_lQ")
    assert var_12 is False


def test_17():
    var_13 = validation_.words_count(input_string="2")
    assert var_13 == 1


def test_18():
    var_19 = validation_.is_isbn_13(input_string="is_number7'7_7&")
    assert var_19 is False


def test_19():
    var_12 = validation_.is_snake_case(input_string=-2886.05)
    assert var_12 is False


def test_20():
    var_11 = validation_.is_ip(input_string="5-H#7\\wt\x0b-9")
    assert var_11 is False


def test_21():
    var_11 = validation_.is_pangram(input_string=-852.97)
    assert var_11 is False


def test_22():
    var_0 = validation_.is_url(input_string=complex(1525.0, -2765.43562))
    assert var_0 is False
    var_5 = lambda *args, **kwargs: True
    var_8 = validation_.is_isogram(input_string=var_5)
    assert var_8 is False
    var_12 = 'EQD~$d\n;}c>Ho,Ht\x0b"m'
    var_13 = validation_.is_isbn_13(input_string=var_12)
    assert var_13 is False
    var_14 = validation_.is_palindrome(
        input_string=b"&\xae\x8c\x1a\xb1f\x9f", ignore_case=var_0
    )
    assert var_14 is False
    var_62 = validation_.is_camel_case(input_string=var_5)
    assert var_62 is False
    var_43 = validation_.is_integer(input_string="90ggtZr\n$9")
    assert var_43 is False
    var_44 = validation_.is_isogram(input_string="L")
    assert var_44 is True
    validation_.is_isogram(input_string=b"\xad_x")
    var_46 = validation_.is_isbn(input_string=var_12)
    assert var_46 is False
    var_47 = "UUC`>h,?7(_"
    var_48 = False
    validation_.is_isbn_13(input_string=var_47, normalize=var_48)
    var_50 = validation_.is_ip_v6(input_string=-1400.53)
    assert var_50 is False
    var_63 = validation_.is_slug(input_string=var_12)
    assert var_63 is False
    validation_.__ISBNChecker(input_string=var_12, normalize=False)


def test_23():
    var_21 = validation_.is_slug(input_string="(_)([a-z\\d])")
    assert var_21 is False


def test_24():
    with pytest.raises(InvalidInputError):
        validation_.words_count(input_string=None)


def test_25():
    var_7 = validation_.is_isbn(input_string=')K\\\rR6G),&"2lpG', normalize=False)
    assert var_7 is False


def test_26():
    var_8 = validation_.is_email(input_string=None)
    assert var_8 is False


def test_27():
    var_7 = validation_.is_isbn(input_string=".BS*\x0c'H1'?C7m")
    assert var_7 is False


def test_28():
    var_7 = validation_.is_isbn(input_string="%fH*A`O/@p", normalize=True)
    assert var_7 is False


def test_29():
    var_11 = validation_.is_uuid(input_string=[], allow_hex=True)
    assert var_11 is False


def test_30():
    var_10 = validation_.is_json(input_string=914)
    assert var_10 is False


def test_31():
    var_48 = validation_.is_palindrome(input_string="tqm-TPZWSsj:`U0Vq")
    assert var_48 is False


def test_32():
    var_11 = validation_.is_url(input_string="n", allowed_schemes=True)
    assert var_11 is False


def test_33():
    var_11 = validation_.is_url(input_string="q", allowed_schemes=())
    assert var_11 is False


def test_34():
    var_20 = validation_.is_credit_card(input_string="m")
    assert var_20 is False


def test_35():
    var_19 = validation_.is_pangram(input_string="<:words_count:_:K")
    assert var_19 is False


def test_36():
    with pytest.raises(InvalidInputError):
        validation_.contains_html(input_string=())


def test_37():
    var_0 = "2q!|3\x0b*\t@R\x0c~Y"
    var_6 = validation_.is_credit_card(
        input_string={
            "asciify": var_0,
            "\n    Generated an UUID string (using `uuid.uuid4()`).\n\n    *Examples:*\n\n    >>> uuid() # possible output: '97e3a716-6b33-4ab9-9bb1-8128cb24d76b'\n    >>> uuid(as_hex=True) # possible output: '97e3a7166b334ab99bb18128cb24d76b'\n\n    :param as_hex: True to return the hex value of the UUID, False to get its default representation (default).\n    :return: uuid string.\n    ": var_0,
            "is_ip": " <8#Ud`L",
        }
    )
    assert var_6 is False
    var_7 = validation_.is_isbn(input_string=var_0, normalize=var_6)
    assert var_7 is False


def test_38():
    var_0 = "2q!|3\x0b*\t@R\x0c~Y"
    var_8 = validation_.is_url(input_string=var_0)
    assert var_8 is False
    var_9 = validation_.is_credit_card(
        input_string=b"\xf3\xdc\xd3\xe6\x12\xc1\rh\xaa\xe9\x0f\xa7\xbd\x17\xd8\x08/"
    )
    assert var_9 is False
    var_11 = validation_.is_snake_case(input_string=var_0)
    assert var_11 is False


def test_39():
    var_0 = "JCB"
    var_6 = validation_.is_url(input_string=var_0)
    assert var_6 is False
    var_7 = validation_.is_credit_card(input_string=var_0, card_type=var_0)
    assert var_7 is False


def test_40():
    var_0 = "2q!(|3W\x0b*\t@\x0c~Y"
    var_6 = validation_.is_url(input_string=var_0)
    assert var_6 is False
    with pytest.raises(KeyError):
        validation_.is_credit_card(input_string=var_0, card_type=var_0)


def test_41():
    var_0 = "2q!n3\x0b*\t@\x0c~Y"
    var_6 = validation_.is_email(input_string=var_0)
    assert var_6 is False


def test_42():
    var_0 = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaau.=@n%;=\\#aYe."
    var_6 = validation_.is_email(input_string=var_0)
    assert var_6 is False


def test_43():
    var_0 = ".KzzwtQ4WZ#w"
    var_6 = validation_.is_email(input_string=var_0)
    assert var_6 is False


def test_44():
    var_11 = validation_.is_json(input_string="IQaJpou")
    assert var_11 is False


def test_45():
    var_0 = "[FecU@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaasv6^XR\x0c'"
    var_6 = validation_.is_email(input_string=var_0)
    assert var_6 is False


def test_46():
    var_0 = "e$].@"
    var_6 = validation_.is_email(input_string=var_0)
    assert var_6 is False


def test_47():
    var_12 = validation_.is_decimal(input_string="9")
    assert var_12 is False


def test_48():
    var_10 = validation_.is_email(
        input_string="\n    Checks if a string is formatted as camel case.\n\n    A string is considered camel case when:\n\n    - it's composed only by letters ([a-zA-Z]) and optionally numbers ([0-9])\n    - it contains both lowercase and uppercase letters\n    - it does not start with a number\n\n    *Examples:*\n\n    >>> is_camel_case('MyString') # returns true\n    >>> is_camel_case('mystring') # returns false\n\n    :param input_string: String to test.\n    :type input_string: str\n    :return: True for a camel case string, false otherwise.\n    :(-)([a-z\\d])"
    )
    assert var_10 is False


@pytest.mark.xfail(strict=True)
def test_49():
    var_18 = validation_.is_integer(input_string="4")
    assert var_18 is True
    var_42 = validation_.is_pangram(input_string=var_18)
    assert var_42 is False
    var_43 = validation_.is_slug
    validation_.is_isbn(input_string=var_43, normalize=())


def test_50():
    var_17 = "4W%a6nj"
    var_18 = validation_.is_palindrome(input_string=var_17, ignore_spaces=True)
    assert var_18 is False


def test_51():
    var_17 = "4"
    var_18 = validation_.is_palindrome(input_string=var_17, ignore_spaces=True)
    assert var_18 is True
