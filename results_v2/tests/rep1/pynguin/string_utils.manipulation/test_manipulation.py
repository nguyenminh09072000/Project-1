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
import string_utils.manipulation

manipulation_ = sys.modules["string_utils.manipulation"]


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


def test_0():
    manipulation_.__StringCompressor()


@pytest.mark.xfail(strict=True)
def test_1():
    manipulation_.roman_encode(input_number=[True, "U\r>LTH';\tkZ", True])


def test_2():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.decode(input_string=-1126)


@pytest.mark.xfail(strict=True)
def test_3():
    manipulation_.__StringCompressor.compress(input_string=complex(3361.979, 111.09887))


def test_4():
    var_0 = "({})8+MATERCURD"
    var_1 = manipulation_.compress(input_string=var_0)
    assert var_1 == "eNrTqK7VtND2dQxxDXIODXIBACKwBFQ="


def test_5():
    with pytest.raises(InvalidInputError):
        manipulation_.__StringFormatter(input_string=[False])


def test_6():
    var_1 = manipulation_.prettify(input_string="w>mKKL")
    assert var_1 == "W>mKKL"


def test_7():
    var_0 = "n@;}]J"
    var_3 = manipulation_.camel_case_to_snake(input_string=var_0)
    assert var_3 == "n@;}]J"


def test_8():
    var_0 = "n@;}]J"
    var_6 = manipulation_.camel_case_to_snake(input_string=var_0)
    assert var_6 == "n@;}]J"
    var_7 = lambda *args, **kwargs: ")n}"
    with pytest.raises(InvalidInputError):
        manipulation_.strip_html(input_string=var_7)


def test_9():
    with pytest.raises(InvalidInputError):
        manipulation_.slugify(input_string=215.39)


def test_10():
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(input_string=None)


@pytest.mark.xfail(strict=True)
def test_11():
    manipulation_.__StringCompressor.decompress(
        input_string=complex(104.286, -919.6156975)
    )


@pytest.mark.xfail(strict=True)
def test_12():
    manipulation_.compress(
        input_string=b"3p\x12&\xee\xc9\x8e\xa58\xcd\xf3\xcc\x96\xb0\x10v\x10\xfc",
        encoding='\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    y\n    Returns a string of the specified size containing random characters (uppercase/lowercase ascii letters and digits).\n\n    *Example:*\n\n    >>> random_string(9) # possible output: "cx3QQbzYg"\n\n    :param size: Desired string size\n    :type size: int\n    :return: Random string\n    ',
    )


@pytest.mark.xfail(strict=True)
def test_13():
    manipulation_.decompress(input_string=b"\x0c\xa9.4i\xea.\xc9=3\xf6\x02A/\xcc")


def test_14():
    var_10 = manipulation_.roman_encode(input_number=867)
    assert var_10 == "DCCCLXVII"


def test_15():
    var_10 = manipulation_.roman_encode(input_number=867)
    assert var_10 == "DCCCLXVII"
    var_11 = manipulation_.strip_margin(input_string=var_10)
    assert var_11 == "DCCCLXVII"
    var_12 = manipulation_.roman_decode(input_string=var_11)
    assert var_12 == 867
    var_13 = "ignoreI\n    Checks if the given string represents a valid ISBN 13 (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn_13('9780312498580') # returns true\n    >>> is_isbn_13('978-0312498580') # returns true\n    >>> is_isbn_13('978-0312498580', normalize=False) # returns false\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN 13, false otherwise.\n    I\n    Checks if a string is a valid ip v6.\n\n    *Examples:*\n\n    >>> is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') # returns true\n    >>> is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') # returns false (invalid \"?\")\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if a v6 ip, false otherwise.\n    IMASTERCARD"
    var_14 = manipulation_.strip_html(input_string=var_13)
    assert (
        var_14
        == "ignoreI\n    Checks if the given string represents a valid ISBN 13 (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn_13('9780312498580') # returns true\n    >>> is_isbn_13('978-0312498580') # returns true\n    >>> is_isbn_13('978-0312498580', normalize=False) # returns false\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN 13, false otherwise.\n    I\n    Checks if a string is a valid ip v6.\n\n    *Examples:*\n\n    >>> is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') # returns true\n    >>> is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') # returns false (invalid \"?\")\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if a v6 ip, false otherwise.\n    IMASTERCARD"
    )


def test_16():
    with pytest.raises(InvalidInputError):
        manipulation_.camel_case_to_snake(input_string=complex(-1172.197, 717.159))


def test_17():
    with pytest.raises(InvalidInputError):
        manipulation_.snake_case_to_camel(
            input_string=complex(-3042.5, -1790.0),
            upper_case_first=(
                "\n    Check if a string is not empty (it must contains at least one non space character).\n\n    *Examples:*\n\n    >>> is_full_string(None) # returns false\n    >>> is_full_string('') # returns false\n    >>> is_full_string(' ') # returns false\n    >>> is_full_string('hello') # returns true\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if not empty, false otherwise.\n    ",
                "q\x0c1\x0bqYpJ",
                2648.63,
            ),
        )


def test_18():
    with pytest.raises(InvalidInputError):
        manipulation_.asciify(input_string=complex(-2854.7092925, 1912.0))


def test_19():
    var_13 = manipulation_.booleanize(input_string='(?!"[^"]*)@+(?=[^"]*")|\\\\@')
    assert var_13 is False


def test_20():
    with pytest.raises(InvalidInputError):
        manipulation_.reverse(input_string=complex(-1569.07, -2446.203))


def test_21():
    var_10 = manipulation_.roman_encode(input_number=1241)
    assert var_10 == "MCCXLI"
    var_14 = manipulation_.shuffle(input_string=var_10)
    assert var_14 == "XLCICM"
    var_15 = manipulation_.__StringFormatter(input_string=var_14)
    assert isinstance(var_15, manipulation_.__StringFormatter)
    var_16 = var_15.format()
    assert var_16 == "XLCICM"


def test_22():
    var_13 = manipulation_.slugify(input_string="is_integer")
    assert var_13 == "is-integer"


def test_23():
    var_25 = manipulation_.strip_margin(input_string="'Azf\tQ}%6eI6*")
    assert var_25 == "'Azf\tQ}%6eI6*"


def test_24():
    var_1 = manipulation_.prettify(input_string="*?)*[a-z\\d]$")
    assert var_1 == "*? ) * [a - z\\d]$"


@pytest.mark.xfail(strict=True)
def test_25():
    var_0 = ""
    manipulation_.compress(input_string=var_0)


@pytest.mark.xfail(strict=True)
def test_26():
    manipulation_.roman_decode(input_string="~7A&")


def test_27():
    var_19 = manipulation_.reverse(input_string="i<U$~il 2C\x0c\nA]D\t")
    assert var_19 == "\tD]A\n\x0cC2 li~$U<i"


@pytest.mark.xfail(strict=True)
def test_28():
    var_10 = "2L:[Y\t1ard9!P@S"
    var_15 = lambda *args, **kwargs: True
    manipulation_.decompress(input_string=var_10, encoding=var_15)


def test_29():
    var_5 = manipulation_.snake_case_to_camel(input_string="is_string")
    assert var_5 == "IsString"
    with pytest.raises(InvalidInputError):
        manipulation_.shuffle(input_string=None)


def test_30():
    var_1 = manipulation_.prettify(
        input_string="@-\n    Similarly to native Python's `range()`, returns a Generator object which generates a new roman number\n    on each iteration instead of an integer.\n\n    *Example:*\n\n    >>> for n in roman_range(7): print(n)\n    >>> # prints: I, II, III, IV, V, VI, VII\n    >>> for n in roman_range(start=7, stop=1, step=-1): print(n)\n    >>> # prints: VII, VI, V, IV, III, II, I\n\n    :param stop: Number at which the generation must stop (must be <= 3999).\n    :param start: Number at which the generation must start (must be >= 1).\n    :param step: Increment of each generation step (default to 1).\n    :return: Generator of roman numbers.\n    "
    )
    assert (
        var_1
        == "@ - Similarly to native Python's `range()`, returns a Generator object which generates a new roman number\non each iteration instead of an integer. * Example: *\n>>> for n in roman_range (7): print (n) >>> # prints: I, II, III, IV, V, VI, VII\n>>> for n in roman_range (start = 7, stop = 1, step =  - 1): print (n) >>> # prints: VII, VI, V, IV, III, II, I: param stop: Number at which the generation must stop (must be < = 3999).: param start: Number at which the generation must start (must be > = 1).: param step: Increment of each generation step (default to 1).: return: Generator of roman numbers."
    )


def test_31():
    var_1 = manipulation_.prettify(input_string="^[a-z]{2}_[A-Z]{2}$")
    assert var_1 == "^[a - z]{2}_[A - Z]{2}$"


@pytest.mark.xfail(strict=True)
def test_32():
    var_0 = "true-uuid"
    manipulation_.roman_decode(input_string=var_0)


def test_33():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_margin(input_string=())


def test_34():
    var_1 = manipulation_.prettify(
        input_string="\n    Check if a string is a valid email.\n\n    Reference: https://tools.ietf.org/html/rfc3696#section-3\n\n    *Examples:*\n\n    >>> is_email('my.email@the-provider.com') # returns true\n    >>> is_email('@gmail.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if email, false otherwise.\n    "
    )
    assert (
        var_1
        == "Check if a string is a valid email.\nReference: https://tools.ietf.org/html/rfc3696#section-3 * Examples: *\n>>> is_email ('my.email@the-provider.com') # returns true\n>>> is_email ('@gmail.com') # returns false: param input_string: String to check.: type input_string: str: return: True if email, false otherwise."
    )
    var_3 = manipulation_.camel_case_to_snake(input_string=var_1)
    assert (
        var_3
        == "Check if a string is a valid email.\nReference: https://tools.ietf.org/html/rfc3696#section-3 * Examples: *\n>>> is_email ('my.email@the-provider.com') # returns true\n>>> is_email ('@gmail.com') # returns false: param input_string: String to check.: type input_string: str: return: True if email, false otherwise."
    )


def test_35():
    var_1 = manipulation_.prettify(input_string='"bz Z?32!NAc+p')
    assert var_1 == '"bz Z? 32! NAc + p'


def test_36():
    var_5 = manipulation_.snake_case_to_camel(input_string="hf]xWE*cWA\t")
    assert var_5 == "hf]xWE*cWA\t"


def test_37():
    var_10 = manipulation_.roman_encode(input_number=2654)
    assert var_10 == "MMDCLIV"


def test_38():
    var_0 = manipulation_.roman_encode(input_number=916)
    assert var_0 == "CMXVI"


def test_39():
    var_15 = "[TMe-nWsz"
    var_16 = True
    var_17 = manipulation_.strip_html(input_string=var_15, keep_tag_content=var_16)
    assert var_17 == "[TMe-nWsz"
    with pytest.raises(InvalidInputError):
        manipulation_.camel_case_to_snake(input_string=[], separator={})


@pytest.mark.xfail(strict=True)
def test_40():
    var_5 = '((?<=\\S)\\++(?=\\S)|(?<=\\S)\\+\\s|\\s\\+(?=\\S)|(?<=\\S)-(?=\\S)|(?<=\\S)-\\s|\\s-(?=\\S)|(?<=\\S)/(?=\\S)|(?<=\\S)/\\s|\\s/(?=\\S)|(?<=\\S)\\*(?=\\S)|(?<=\\S)\\*\\s|\\s\\*(?=\\S)|(?<=\\S)=(?=\\S)|(?<=\\S)=\\s|\\s=(?=\\S)|\\s"[^"]+"(?=[^\\s?.:!,;])|(?<=\\S)"[^"]+"\\s|(?<=\\S)"[^"]+"(?=[^\\s?.:!,;])|\\s\\([^)]+\\)(?=[^\\s?.:!,;])|(?<=\\S)\\([^)]+\\)\\s|(?<=\\S)(\\([^)]+\\))(?=[^\\s?.:!,;]))'
    manipulation_.compress(input_string=var_5, compression_level={"^\\s*\\w"})


@pytest.mark.xfail(strict=True)
def test_41():
    var_13 = "\n    Force string content to be ascii-only by translating all non-ascii chars into the closest possible representation\n    (eg: ó -> o, Ë -> E, ç -> c...).\n\n    **Bear in mind**: Some chars may be lost if impossible to translate.\n\n    *Example:*\n\n    >>> asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') # returns 'eeuuooaaeynAAACIINOE'\n\n    :param input_string: String to convert\n    :return: Ascii utf-8 string\n    "
    manipulation_.compress(input_string=var_13, encoding="e9", compression_level=735)


@pytest.mark.xfail(strict=True)
def test_42():
    manipulation_.roman_encode(input_number=-2716)


@pytest.mark.xfail(strict=True)
def test_43():
    var_10 = manipulation_.roman_encode(input_number=867)
    assert var_10 == "DCCCLXVII"
    manipulation_.compress(
        input_string="eM-*h7&\tA2DU<m",
        encoding="Invalid encoding",
        compression_level=-234,
    )


def test_44():
    var_0 = manipulation_.roman_encode(input_number=3120)
    assert var_0 == "MMMCXX"


def test_45():
    var_5 = manipulation_.snake_case_to_camel(input_string="is_string")
    assert var_5 == "IsString"


@pytest.mark.xfail(strict=True)
def test_46():
    var_5 = manipulation_.snake_case_to_camel(input_string="is_string")
    assert var_5 == "IsString"
    var_7 = manipulation_.camel_case_to_snake(input_string=var_5)
    assert var_7 == "is_string"
    manipulation_.roman_decode(input_string=var_5)


def test_47():
    var_5 = manipulation_.snake_case_to_camel(input_string="JE_")
    assert var_5 == "Je"
    var_15 = manipulation_.__RomanNumbers()
    var_17 = set
    with pytest.raises(ValueError):
        var_15.encode(input_number=var_17)


@pytest.mark.xfail(strict=True)
def test_48():
    var_5 = manipulation_.snake_case_to_camel(
        input_string="MASTERCARDC_", upper_case_first=False
    )
    assert var_5 == "mastercardc"
    var_25 = manipulation_.__RomanNumbers()
    var_26 = var_25.encode(input_number=3495)
    assert var_26 == "MMMCDXCV"
    var_28 = var_25.encode(input_number=3263)
    assert var_28 == "MMMCCLXIII"
    var_25.encode(input_number=3263)
    var_43 = "'#r9O]#wJV"
    manipulation_.__StringCompressor.decompress(input_string=var_43)


def test_49():
    var_25 = manipulation_.__RomanNumbers()
    with pytest.raises(ValueError):
        var_25.encode(input_number=5128)


def test_50():
    var_1 = manipulation_.prettify(
        input_string='NFKDXInput string cannot be emptyX[^\\w\\d]+|_+X\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    '
    )
    assert (
        var_1
        == 'NFKDXInput string cannot be emptyX[^\\w\\d] + |_ + X\nReformat a string by applying the following basic grammar and formatting rules:\n- String cannot start or end with spaces\n- The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n- String cannot have multiple sequential spaces, empty lines or punctuation (except for "? ", "! " and ". ")\n- Arithmetic operators (+ , - , / , \\ * , =) must have one, and only one space before and after themselves\n- One, and only one space should follow a dot, a comma, an exclamation or a question mark\n- Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and after quotes (foo " bar" baz - > foo "bar " baz)\n- Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and after brackets (" foo (bar) baz "->"foo (bar) baz")\n- Percentage sign (" % ") cannot be preceded by a space if there is a number before ("100%"->"100%")\n- Saxon genitive is correct ("Dave\'s dog"->"Dave\'s dog")\n*Examples: *\n>>> prettify (\' unprettified string, like this one, will be"prettified". It\\\' s awesome! \')>>> # -> \'Unprettified string, like this one, will be"prettified". It\'s awesome! \': param input_string: String to manipulate: return: Prettified string.'
    )
