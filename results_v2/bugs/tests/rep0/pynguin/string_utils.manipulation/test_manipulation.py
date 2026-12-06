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
    var_12 = manipulation_.shuffle(input_string="@")
    assert var_12 == "@"


@pytest.mark.xfail(strict=True)
def test_1():
    manipulation_.roman_decode(
        input_string="\n    Check if a string is a valid UUID.\n\n    *Example:*\n\n    >>> is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') # returns true\n    >>> is_uuid('6f8aa2f9686c4ac387665712354a04cf') # returns false\n    >>> is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) # returns true\n\n    :param input_string: String to check.\n    :type input_string: str\n    :param allow_hex: True to allow UUID hex representation as valid, false otherwise (default)\n    :type allow_hex: bool\n    :return: True if UUID, false otherwise\n    "
    )


def test_2():
    var_35 = manipulation_.roman_encode(input_number=2916)
    assert var_35 == "MMCMXVI"
    var_39 = manipulation_.__RomanNumbers.decode(input_string=var_35)
    assert var_39 == 2916


def test_3():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.decode(input_string=1364.45)


def test_4():
    var_15 = manipulation_.compress(input_string="/mxrL@s)&y,_4E")
    assert var_15 == "eNrTz60o8nEo1lSr1Ik3cQUAIlkEUg=="


def test_5():
    with pytest.raises(InvalidInputError):
        manipulation_.__StringFormatter(input_string=complex(-875.41018, 2441.2))


def test_6():
    var_1 = manipulation_.snake_case_to_camel(
        input_string="\nMZd2m{6rp", separator="HMAN}N\x0b|;+w>ik\ru~xD"
    )
    assert var_1 == "\nMzd2M{6Rp"


def test_7():
    var_39 = manipulation_.strip_html(input_string=":t[!5r_tB", keep_tag_content=False)
    assert var_39 == ":t[!5r_tB"


def test_8():
    with pytest.raises(InvalidInputError):
        manipulation_.asciify(input_string="NFKD")


def test_9():
    with pytest.raises(InvalidInputError):
        manipulation_.slugify(
            input_string="'5AHG&(n-Y('k@)KWt", separator="R+X=e5&-lM@.B|R"
        )


@pytest.mark.xfail(strict=True)
def test_10():
    manipulation_.roman_decode(input_string=None)


def test_11():
    var_0 = 'd1`/iTXi"-$``,idQ\x0c\\'
    var_1 = manipulation_.snake_case_to_camel(input_string=var_0, separator=var_0)
    assert var_1 == ""


@pytest.mark.xfail(strict=True)
def test_12():
    manipulation_.roman_encode(
        input_number="\n    Checks if the given string represents a valid ISBN 10 (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn_10('1506715214') # returns true\n    >>> is_isbn_10('150-6715214') # returns true\n    >>> is_isbn_10('150-6715214', normalize=False) # returns false\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN 10, false otherwise.\n    ,DINERS_CLUB,\n    Checks if the string is an isogram (https://en.wikipedia.org/wiki/Isogram).\n\n    *Examples:*\n\n    >>> is_isogram('dermatoglyphics') # returns true\n    >>> is_isogram('hello') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if isogram, false otherwise.\n    ,\n    Checks if the given string represents a valid ISBN 10 (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn_10('1506715214') # returns true\n    >>> is_isbn_10('150-6715214') # returns true\n    >>> is_isbn_10('150-6715214', normalize=False) # returns false\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN 10, false otherwise.\n    "
    )


@pytest.mark.xfail(strict=True)
def test_13():
    manipulation_.decompress(input_string=3102)


def test_14():
    with pytest.raises(InvalidInputError):
        manipulation_.shuffle(input_string=None)


def test_15():
    var_30 = manipulation_.__RomanNumbers.encode(input_number=157)
    assert var_30 == "CLVII"
    var_31 = manipulation_.slugify
    with pytest.raises(InvalidInputError):
        manipulation_.strip_margin(input_string=var_31)


def test_16():
    var_35 = manipulation_.roman_encode(input_number=1731)
    assert var_35 == "MDCCXXXI"


def test_17():
    var_39 = manipulation_.strip_html(input_string="HM\x0b[\x0b", keep_tag_content=True)
    assert var_39 == "HM\x0b[\x0b"


def test_18():
    var_20 = manipulation_.prettify(input_string="f2 +%q@L;2t~\tL]")
    assert var_20 == "F2 + %q@L; 2t~\tL]"


def test_19():
    with pytest.raises(InvalidInputError):
        manipulation_.camel_case_to_snake(input_string=set())


@pytest.mark.xfail(strict=True)
def test_20():
    manipulation_.decompress(input_string="[vHk\nQ'XpN", encoding='s(""-$7B:KL|\x0bc')


@pytest.mark.xfail(strict=True)
def test_21():
    manipulation_.slugify(input_string=2428)


def test_22():
    var_15 = manipulation_.prettify(
        input_string="+.\n    Checks if a string is a valid ip v4.\n\n    *Examples:*\n\n    >>> is_ip_v4('255.200.100.75') # returns true\n    >>> is_ip_v4('nope') # returns false (not an ip)\n    >>> is_ip_v4('255.200.100.999') # returns false (999 is out of range)\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if an ip v4, false otherwise.\n    "
    )
    assert (
        var_15
        == "+.\nChecks if a string is a valid ip v4. * Examples: *\n>>> is_ip_v4 ('255.200.100.75') # returns true\n>>> is_ip_v4 ('nope') # returns false (not an ip)\n>>> is_ip_v4 ('255.200.100.999') # returns false (999 is out of range): param input_string: String to check.: type input_string: str: return: True if an ip v4, false otherwise."
    )


def test_23():
    var_39 = manipulation_.strip_margin(input_string="is_full_string")
    assert var_39 == "is_full_string"


def test_24():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_html(input_string=[False])


def test_25():
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(input_string=713.5)


@pytest.mark.xfail(strict=True)
def test_26():
    manipulation_.decompress(input_string="")


def test_27():
    with pytest.raises(InvalidInputError):
        manipulation_.snake_case_to_camel(input_string=[False])


def test_28():
    var_5 = manipulation_.snake_case_to_camel(
        input_string="step \n    Check if a string is not empty (it must contains at least one non space character).\n\n    *Examples:*\n\n    >>> is_full_string(None) # returns false\n    >>> is_full_string('') # returns false\n    >>> is_full_string(' ') # returns false\n    >>> is_full_string('hello') # returns true\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if not empty, false otherwise.\n     \n    Return a new string containing same chars of the given one but in a randomized order.\n\n    *Example:*\n\n    >>> shuffle('hello world') # possible output: 'l wodheorll'\n\n    :param input_string: String to shuffle\n    :type input_string: str\n    :return: Shuffled string\n    ",
        upper_case_first=False,
        separator="\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    V^3(?:0[0-5]|[68]\\d)\\d{11}$V({})VInput must be >= 1 and <= 3999",
    )
    assert (
        var_5
        == "step \n    check if a string is not empty (it must contains at least one non space character).\n\n    *examples:*\n\n    >>> is_full_string(none) # returns false\n    >>> is_full_string('') # returns false\n    >>> is_full_string(' ') # returns false\n    >>> is_full_string('hello') # returns true\n\n    :param input_string: string to check.\n    :type input_string: str\n    :return: true if not empty, false otherwise.\n     \n    return a new string containing same chars of the given one but in a randomized order.\n\n    *example:*\n\n    >>> shuffle('hello world') # possible output: 'l wodheorll'\n\n    :param input_string: string to shuffle\n    :type input_string: str\n    :return: shuffled string\n    "
    )


def test_29():
    with pytest.raises(InvalidInputError):
        manipulation_.reverse(input_string={})


@pytest.mark.xfail(strict=True)
def test_30():
    manipulation_.asciify(input_string=True)


def test_31():
    var_32 = manipulation_.booleanize(
        input_string="MASTERCARDD\n    Checks if a string is a valid ip v4.\n\n    *Examples:*\n\n    >>> is_ip_v4('255.200.100.75') # returns true\n    >>> is_ip_v4('nope') # returns false (not an ip)\n    >>> is_ip_v4('255.200.100.999') # returns false (999 is out of range)\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if an ip v4, false otherwise.\n    "
    )
    assert var_32 is True


def test_32():
    var_11 = manipulation_.camel_case_to_snake(input_string="ignore", separator=set())
    assert var_11 == "ignore"


def test_33():
    var_14 = manipulation_.snake_case_to_camel(input_string="UPPERCASE_AFTER_SIGN")
    assert var_14 == "UPPERCASE_AFTER_SIGN"


@pytest.mark.xfail(strict=True)
def test_34():
    manipulation_.compress(
        input_string='xlU@\x0cl7y7^<v-"9pLD', compression_level=-3908
    )


def test_35():
    var_16 = manipulation_.__RomanNumbers.encode(input_number=3)
    assert var_16 == "III"


@pytest.mark.xfail(strict=True)
def test_36():
    manipulation_.roman_encode(input_number=-1)


@pytest.mark.xfail(strict=True)
def test_37():
    manipulation_.compress(
        input_string="\n    Force string content to be ascii-only by translating all non-ascii chars into the closest possible representation\n    (eg: ó -> o, Ë -> E, ç -> c...).\n\n    **Bear in mind**: Some chars may be lost if impossible to translate.\n\n    *Example:*\n\n    >>> asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') # returns 'eeuuooaaeynAAACIINOE'\n\n    :param input_string: String to convert\n    :return: Ascii utf-8 string\n    L([a-z]+\\d*{sign}[a-z\\d{sign}]*|{sign}+[a-z\\d]+[a-z\\d{sign}]*)",
        compression_level=3999,
    )


@pytest.mark.xfail(strict=True)
def test_38():
    var_35 = manipulation_.roman_encode(input_number=2916)
    assert var_35 == "MMCMXVI"
    manipulation_.compress(input_string=var_35, compression_level=var_35)


def test_39():
    var_16 = manipulation_.__RomanNumbers.encode(input_number=157)
    assert var_16 == "CLVII"


def test_40():
    var_39 = manipulation_.strip_html(input_string="v")
    assert var_39 == "v"
    var_40 = 719
    var_41 = manipulation_.compress(input_string=var_39)
    assert var_41 == "eNorAwAAdwB3"
    var_42 = manipulation_.camel_case_to_snake(input_string=var_41, separator=var_40)
    assert var_42 == "noaadb3"


@pytest.mark.xfail(strict=True)
def test_41():
    var_12 = "AMERICA$_EXP$RESS"
    var_20 = manipulation_.__StringCompressor.compress(input_string=var_12)
    assert var_20 == "eNpz9HUN8nR2VIl3jQhQCXINDgYAKlAExA=="
    var_30 = manipulation_.__RomanNumbers.encode(input_number=157)
    assert var_30 == "CLVII"
    var_31 = set
    manipulation_.decompress(input_string=var_30, encoding=var_31)


def test_42():
    var_35 = manipulation_.roman_encode(input_number=2164)
    assert var_35 == "MMCLXIV"


def test_43():
    var_37 = manipulation_.prettify(
        input_string="\n    Checks if the string is a pangram (https://en.wikipedia.org/wiki/Pangram).\n\n    *Examples:*\n\n    >>> is_pangram('The quick brown fox jumps over the lazy dog') # returns true\n    >>> is_pangram('hello world') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if the string is a pangram, False otherwise.\n    .is_isbn_10"
    )
    assert (
        var_37
        == "Checks if the string is a pangram (https://en.wikipedia.org/wiki/Pangram). * Examples: *\n>>> is_pangram ('The quick brown fox jumps over the lazy dog') # returns true\n>>> is_pangram ('hello world') # returns false: param input_string: String to check.: type input_string: str: return: True if the string is a pangram, False otherwise.. Is_isbn_10"
    )


def test_44():
    var_29 = manipulation_.prettify(
        input_string="\n    Check if a string is a valid email.\n\n    Reference: https://tools.ietf.org/html/rfc3696#section-3\n\n    *Examples:*\n\n    >>> is_email('my.email@the-provider.com') # returns true\n    >>> is_email('@gmail.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if email, false otherwise.\n    $[^\\w\\d]+|_+$\n    Checks if a string is a valid credit card number.\n    If card type is provided then it checks against that specific type only,\n    otherwise any known credit card number will be accepted.\n\n    Supported card types are the following:\n\n    - VISA\n    - MASTERCARD\n    - AMERICAN_EXPRESS\n    - DINERS_CLUB\n    - DISCOVER\n    - JCB\n\n    :param input_string: String to check.\n    :type input_string: str\n    :param card_type: Card type. Default to None (any card).\n    :type card_type: str\n\n    :return: True if credit card, false otherwise.\n    "
    )
    assert (
        var_29
        == "Check if a string is a valid email.\nReference: https://tools.ietf.org/html/rfc3696#section-3 * Examples: *\n>>> is_email ('my.email@the-provider.com') # returns true\n>>> is_email ('@gmail.com') # returns false: param input_string: String to check.: type input_string: str: return: True if email, false otherwise.\n$[^\\w\\d] + |_ + $\nChecks if a string is a valid credit card number.\nIf card type is provided then it checks against that specific type only,\notherwise any known credit card number will be accepted.\nSupported card types are the following:\n- VISA\n- MASTERCARD\n- AMERICAN_EXPRESS\n- DINERS_CLUB\n- DISCOVER\n- JCB: param input_string: String to check.: type input_string: str: param card_type: Card type. Default to None (any card).: type card_type: str: return: True if credit card, false otherwise."
    )
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(input_string=complex(2928.162, 476.4))


def test_45():
    var_35 = manipulation_.roman_encode(input_number=2916)
    assert var_35 == "MMCMXVI"


@pytest.mark.xfail(strict=True)
def test_46():
    manipulation_.roman_encode(input_number=6409)


def test_47():
    var_35 = manipulation_.roman_encode(input_number=1001)
    assert var_35 == "MI"
    var_44 = manipulation_.strip_margin(input_string=var_35)
    assert var_44 == "MI"


def test_48():
    var_39 = manipulation_.strip_html(
        input_string='\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    ',
        keep_tag_content=False,
    )
    assert (
        var_39
        == '\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    '
    )
    var_43 = manipulation_.prettify(input_string=var_39)
    assert (
        var_43
        == 'Reformat a string by applying the following basic grammar and formatting rules:\n- String cannot start or end with spaces\n- The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n- String cannot have multiple sequential spaces, empty lines or punctuation (except for "? ", "! " and ". ")\n- Arithmetic operators (+ , - , / , \\ * , =) must have one, and only one space before and after themselves\n- One, and only one space should follow a dot, a comma, an exclamation or a question mark\n- Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and after quotes (foo " bar" baz - > foo "bar " baz)\n- Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and after brackets (" foo (bar) baz "->"foo (bar) baz")\n- Percentage sign (" % ") cannot be preceded by a space if there is a number before ("100%"->"100%")\n- Saxon genitive is correct ("Dave\'s dog"->"Dave\'s dog")\n*Examples: *\n>>> prettify (\' unprettified string, like this one, will be"prettified". It\\\' s awesome! \')>>> # -> \'Unprettified string, like this one, will be"prettified". It\'s awesome! \': param input_string: String to manipulate: return: Prettified string.'
    )
