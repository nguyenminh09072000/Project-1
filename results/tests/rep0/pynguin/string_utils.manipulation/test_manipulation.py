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
import string_utils.manipulation

manipulation_ = sys.modules["string_utils.manipulation"]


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
    manipulation_.__RomanNumbers()


@pytest.mark.xfail(strict=True)
def test_1():
    manipulation_.roman_decode(input_string="NdF'-<+}TAw3")


def test_2():
    var_47 = manipulation_.roman_decode(input_string="V")
    assert var_47 == 5


def test_3():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.decode(input_string=set())


@pytest.mark.xfail(strict=True)
def test_4():
    manipulation_.compress(input_string="")


def test_5():
    var_26 = "jk{``6^"
    var_27 = manipulation_.__StringCompressor.compress(input_string=var_26)
    assert var_27 == "eNrLyq5OSDCLAwALQAKl"


def test_6():
    with pytest.raises(InvalidInputError):
        manipulation_.__StringFormatter(input_string=0)


def test_7():
    var_30 = manipulation_.prettify(
        input_string="SPACES_INSIDE\n\n    Checks if the given string represents a valid ISBN (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn('9780312498580') # returns true\n    >>> is_isbn('1506715214') # returns true\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN (10 or 13), false otherwise.\n    "
    )
    assert (
        var_30
        == "SPACES_INSIDE\nChecks if the given string represents a valid ISBN (International Standard Book Number).\nBy default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\nfunction with `normalize = False` only digit - only strings will pass the validation. * Examples: *\n>>> is_isbn ('9780312498580') # returns true\n>>> is_isbn ('1506715214') # returns true: param input_string: String to check.: param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.: return: True if valid ISBN (10 or 13), false otherwise."
    )


def test_8():
    var_25 = manipulation_.reverse(
        input_string="\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    "
    )
    assert (
        var_25
        == "    \nsetyb modnar detareneg fo noitatneserper gnirts lamicedaxeH :nruter:    \ntni :tnuoc_etyb epyt:    \netareneg ot setyb modnar fo rebmuN :tnuoc_etyb marap:    \n\n'6305db78d1d1fc4caa' :tuptuo elbissop # )9(xeh_modnar_eruces >>>    \n\n*:elpmaxE*    \n\n.`tnuoc_etyb` nevig eht fo elbuod eht    yltcaxe si taht ezis a evah lliw gnirts denruter eht ,noisrevnoc xeh ot eud :**dnim ni raeB**    \n\n.)modnaru.so( rotareneg modnar level wol eruces gnisu gnirts modnar a setareneG    \n"
    )


def test_9():
    var_32 = manipulation_.snake_case_to_camel(
        input_string="\n    Checks if the given string contains HTML/XML tags.\n\n    By design, this function matches ANY type of tag, so don't expect to use it\n    as an HTML validator, its goal is to detect \"malicious\" or undesired tags in the text.\n\n    *Examples:*\n\n    >>> contains_html('my string is <strong>bold</strong>') # returns true\n    >>> contains_html('my string is not bold') # returns false\n\n    :param input_string: Text to check\n    :type input_string: str\n    :return: True if string contains html, false otherwise.\n    -(\\({2,}|\\){2,}|\\[{2,}|\\]{2,}|{{2,}|\\}{2,}|:{2,}|,{2,}|;{2,}|\\+{2,}|-{2,}|\\s{2,}|%{2,}|={2,}|\"{2,}|\\'{2,})",
        upper_case_first=False,
    )
    assert (
        var_32
        == "\n    Checks if the given string contains HTML/XML tags.\n\n    By design, this function matches ANY type of tag, so don't expect to use it\n    as an HTML validator, its goal is to detect \"malicious\" or undesired tags in the text.\n\n    *Examples:*\n\n    >>> contains_html('my string is <strong>bold</strong>') # returns true\n    >>> contains_html('my string is not bold') # returns false\n\n    :param input_string: Text to check\n    :type input_string: str\n    :return: True if string contains html, false otherwise.\n    -(\\({2,}|\\){2,}|\\[{2,}|\\]{2,}|{{2,}|\\}{2,}|:{2,}|,{2,}|;{2,}|\\+{2,}|-{2,}|\\s{2,}|%{2,}|={2,}|\"{2,}|\\'{2,})"
    )


def test_10():
    var_29 = manipulation_.__RomanNumbers.encode(input_number=2594)
    assert var_29 == "MMDXCIV"
    var_37 = manipulation_.roman_decode(input_string=var_29)
    assert var_37 == 2594
    var_38 = manipulation_.shuffle(input_string=var_29)
    assert var_38 == "DCMIMXV"


def test_11():
    var_26 = manipulation_.strip_html(
        input_string="\n    Similarly to native Python's `range()`, returns a Generator object which generates a new roman number\n    on each iteration instead of an integer.\n\n    *Example:*\n\n    >>> for n in roman_range(7): print(n)\n    >>> # prints: I, II, III, IV, V, VI, VII\n    >>> for n in roman_range(start=7, stop=1, step=-1): print(n)\n    >>> # prints: VII, VI, V, IV, III, II, I\n\n    :param stop: Number at which the generation must stop (must be <= 3999).\n    :param start: Number at which the generation must start (must be >= 1).\n    :param step: Increment of each generation step (default to 1).\n    :return: Generator of roman numbers.\n    0Invalid input, only strings or integers are allowed0\n    Checks if the string is a pangram (https://en.wikipedia.org/wiki/Pangram).\n\n    *Examples:*\n\n    >>> is_pangram('The quick brown fox jumps over the lazy dog') # returns true\n    >>> is_pangram('hello world') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if the string is a pangram, False otherwise.\n    0is_url"
    )
    assert (
        var_26
        == "\n    Similarly to native Python's `range()`, returns a Generator object which generates a new roman number\n    on each iteration instead of an integer.\n\n    *Example:*\n\n    >>> for n in roman_range(7): print(n)\n    >>> # prints: I, II, III, IV, V, VI, VII\n    >>> for n in roman_range(start=7, stop=1, step=-1): print(n)\n    >>> # prints: VII, VI, V, IV, III, II, I\n\n    :param stop: Number at which the generation must stop (must be <= 3999).\n    :param start: Number at which the generation must start (must be >= 1).\n    :param step: Increment of each generation step (default to 1).\n    :return: Generator of roman numbers.\n    0Invalid input, only strings or integers are allowed0\n    Checks if the string is a pangram (https://en.wikipedia.org/wiki/Pangram).\n\n    *Examples:*\n\n    >>> is_pangram('The quick brown fox jumps over the lazy dog') # returns true\n    >>> is_pangram('hello world') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if the string is a pangram, False otherwise.\n    0is_url"
    )


def test_12():
    var_35 = manipulation_.asciify(input_string="Invalid encoding")
    assert var_35 == "Invalid encoding"


def test_13():
    var_31 = manipulation_.camel_case_to_snake(
        input_string="[^\\w\\d]+|_+,Input must be >= 1 and <= 3999"
    )
    assert var_31 == "[^\\w\\d]+|_+,Input must be >= 1 and <= 3999"
    var_32 = "strip_html,+"
    var_33 = manipulation_.slugify(input_string=var_32)
    assert var_33 == "strip-html"


def test_14():
    var_47 = manipulation_.roman_decode(input_string="x")
    assert var_47 == 10


def test_15():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.encode(input_number=())


@pytest.mark.xfail(strict=True)
def test_16():
    manipulation_.__StringCompressor.compress(input_string=1087.18)


def test_17():
    with pytest.raises(InvalidInputError):
        manipulation_.shuffle(input_string=[0, False, "L"])


@pytest.mark.xfail(strict=True)
def test_18():
    manipulation_.__StringCompressor.decompress(input_string=None)


def test_19():
    var_0 = manipulation_.roman_encode(input_number=1)
    assert var_0 == "I"


def test_20():
    var_26 = manipulation_.strip_html(
        input_string="aV[^\\w\\d]+|_+VignoreVis_isbn_10", keep_tag_content=True
    )
    assert var_26 == "aV[^\\w\\d]+|_+VignoreVis_isbn_10"


def test_21():
    with pytest.raises(InvalidInputError):
        manipulation_.camel_case_to_snake(input_string=complex(-669.0, -1638.0))


def test_22():
    with pytest.raises(InvalidInputError):
        manipulation_.asciify(input_string=[])


@pytest.mark.xfail(strict=True)
def test_23():
    manipulation_.decompress(input_string=b"\xb8\x9a")


def test_24():
    var_31 = manipulation_.camel_case_to_snake(
        input_string="[^\\w\\d]+|_+,Input must be >= 1 and <= 3999"
    )
    assert var_31 == "[^\\w\\d]+|_+,Input must be >= 1 and <= 3999"


def test_25():
    var_28 = manipulation_.booleanize(input_string="gF1\\/R")
    assert var_28 is False


def test_26():
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(input_string=[])


def test_27():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_margin(input_string=set())


@pytest.mark.xfail(strict=True)
def test_28():
    manipulation_.roman_encode(input_number=-577)


def test_29():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_html(input_string=(), keep_tag_content=[])


def test_30():
    var_0 = manipulation_.roman_encode(input_number=1)
    assert var_0 == "I"
    var_27 = manipulation_.snake_case_to_camel(
        input_string="is_isbn_10", separator=var_0
    )
    assert var_27 == "Is_Isbn_10"
    var_33 = manipulation_.__RomanNumbers.decode(input_string=var_0)
    assert var_33 == 1
    var_34 = "6_"
    var_35 = manipulation_.strip_margin(input_string=var_34)
    assert var_35 == "6_"
    manipulation_.strip_margin(input_string=var_35)
    manipulation_.__RomanNumbers()


@pytest.mark.xfail(strict=True)
def test_31():
    var_28 = "OZ EoNbW}~v)6"
    var_29 = -1322
    manipulation_.compress(input_string=var_28, compression_level=var_29)


def test_32():
    with pytest.raises(InvalidInputError):
        manipulation_.slugify(input_string=-1523.84)


def test_33():
    with pytest.raises(InvalidInputError):
        manipulation_.reverse(input_string={})


@pytest.mark.xfail(strict=True)
def test_34():
    var_28 = "sy<?L"
    var_29 = float
    manipulation_.compress(input_string=var_28, encoding=var_29)


def test_35():
    with pytest.raises(InvalidInputError):
        manipulation_.snake_case_to_camel(input_string={}, upper_case_first=False)


@pytest.mark.xfail(strict=True)
def test_36():
    manipulation_.roman_decode(input_string="ascii")


def test_37():
    var_28 = manipulation_.roman_encode(input_number=578)
    assert var_28 == "DLXXVIII"


def test_38():
    var_0 = manipulation_.roman_encode(input_number=1)
    assert var_0 == "I"
    var_27 = manipulation_.__StringCompressor.compress(input_string=var_0)
    assert var_27 == "eNrzBAAASgBK"
    var_28 = manipulation_.__StringCompressor()
    var_29 = "a \n    Force string content to be ascii-only by translating all non-ascii chars into the closest possible representation\n    (eg: ó -> o, Ë -> E, ç -> c...).\n\n    **Bear in mind**: Some chars may be lost if impossible to translate.\n\n    *Example:*\n\n    >>> asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') # returns 'eeuuooaaeynAAACIINOE'\n\n    :param input_string: String to convert\n    :return: Ascii utf-8 string\n    "
    var_30 = repr
    with pytest.raises(ValueError):
        var_28.compress(input_string=var_29, compression_level=var_30)


def test_39():
    var_29 = manipulation_.__RomanNumbers.encode(input_number=2594)
    assert var_29 == "MMDXCIV"


@pytest.mark.xfail(strict=True)
def test_40():
    var_28 = manipulation_.roman_encode(input_number=107)
    assert var_28 == "CVII"
    var_29 = manipulation_.shuffle(input_string=var_28)
    assert var_29 == "VCII"
    var_30 = manipulation_.asciify
    manipulation_.prettify(input_string=var_30)


def test_41():
    var_0 = manipulation_.roman_encode(input_number=1)
    assert var_0 == "I"
    var_27 = manipulation_.prettify(input_string="\tCc|?D\x0cCr1%$E Y%")
    assert var_27 == "Cc|? D\x0cCr1% $E Y%"
    var_28 = 18
    with pytest.raises(ValueError):
        manipulation_.__StringCompressor.compress(
            input_string=var_0, compression_level=var_28
        )


@pytest.mark.xfail(strict=True)
def test_42():
    manipulation_.roman_decode(input_string="@?HUYxm")


def test_43():
    var_0 = "hG"
    var_2 = manipulation_.reverse(input_string=var_0)
    assert var_2 == "Gh"
    var_4 = manipulation_.camel_case_to_snake(input_string=var_2, separator=872.28)
    assert var_4 == "gh"
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(input_string=-2404)


def test_44():
    var_28 = manipulation_.snake_case_to_camel(input_string="dPm6_")
    assert var_28 == "Dpm6"


def test_45():
    var_38 = manipulation_.prettify(
        input_string='\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    '
    )
    assert (
        var_38
        == 'Reformat a string by applying the following basic grammar and formatting rules:\n- String cannot start or end with spaces\n- The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n- String cannot have multiple sequential spaces, empty lines or punctuation (except for "? ", "! " and ". ")\n- Arithmetic operators (+ , - , / , \\ * , =) must have one, and only one space before and after themselves\n- One, and only one space should follow a dot, a comma, an exclamation or a question mark\n- Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and after quotes (foo " bar" baz - > foo "bar " baz)\n- Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and after brackets (" foo (bar) baz "->"foo (bar) baz")\n- Percentage sign (" % ") cannot be preceded by a space if there is a number before ("100%"->"100%")\n- Saxon genitive is correct ("Dave\'s dog"->"Dave\'s dog")\n*Examples: *\n>>> prettify (\' unprettified string, like this one, will be"prettified". It\\\' s awesome! \')>>> # -> \'Unprettified string, like this one, will be"prettified". It\'s awesome! \': param input_string: String to manipulate: return: Prettified string.'
    )


@pytest.mark.xfail(strict=True)
def test_46():
    var_0 = "hGa"
    var_2 = manipulation_.reverse(input_string=var_0)
    assert var_2 == "aGh"
    manipulation_.camel_case_to_snake(input_string=var_2, separator=872.28)


@pytest.mark.xfail(strict=True)
def test_47():
    manipulation_.roman_encode(input_number=4412)


def test_48():
    var_33 = manipulation_.prettify(
        input_string="MASTERCARD:strip_html:\n    Checks if the string is an isogram (https://en.wikipedia.org/wiki/Isogram).\n\n    *Examples:*\n\n    >>> is_isogram('dermatoglyphics') # returns true\n    >>> is_isogram('hello') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if isogram, false otherwise.\n    "
    )
    assert (
        var_33
        == "MASTERCARD: strip_html:\nChecks if the string is an isogram (https://en.wikipedia.org/wiki/Isogram). * Examples: *\n>>> is_isogram ('dermatoglyphics') # returns true\n>>> is_isogram ('hello') # returns false: param input_string: String to check.: type input_string: str: return: True if isogram, false otherwise."
    )


@pytest.mark.xfail(strict=True)
def test_49():
    var_0 = manipulation_.roman_encode(input_number=1)
    assert var_0 == "I"
    var_28 = manipulation_.snake_case_to_camel(
        input_string="is_credit_card.roman_encode",
        upper_case_first=False,
        separator=var_0,
    )
    assert var_28 == "is_credit_card.roman_encode"
    manipulation_.decompress(input_string="Ns<")


def test_50():
    var_33 = manipulation_.prettify(
        input_string="\n        :param input_data: Any received object\n         \n    Check if a string is a valid email.\n\n    Reference: https://tools.ietf.org/html/rfc3696#section-3\n\n    *Examples:*\n\n    >>> is_email('my.email@the-provider.com') # returns true\n    >>> is_email('@gmail.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if email, false otherwise.\n     DISCOVER"
    )
    assert (
        var_33
        == ": param input_data: Any received object\nCheck if a string is a valid email.\nReference: https://tools.ietf.org/html/rfc3696#section-3 * Examples: *\n>>> is_email ('my.email@the-provider.com') # returns true\n>>> is_email ('@gmail.com') # returns false: param input_string: String to check.: type input_string: str: return: True if email, false otherwise.\nDISCOVER"
    )
    var_40 = manipulation_.prettify
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.decode(input_string=var_40)
