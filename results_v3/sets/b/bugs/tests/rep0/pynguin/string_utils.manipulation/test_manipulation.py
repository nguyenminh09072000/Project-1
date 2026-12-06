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


@pytest.mark.xfail(strict=True)
def test_0():
    manipulation_.roman_decode(input_string="-")


def test_1():
    var_63 = manipulation_.roman_decode(input_string="X")
    assert var_63 == 10


@pytest.mark.xfail(strict=True)
def test_2():
    manipulation_.roman_decode(input_string=set())


def test_3():
    var_10 = manipulation_.compress(input_string="X'/ P{d\t5hByuJ<Elf~")
    assert var_10 == "eNqLUNdXCKhO4TTNcKos9bJxzUmrAwA1kAXv"


def test_4():
    with pytest.raises(InvalidInputError):
        manipulation_.__StringFormatter(input_string=True)


def test_5():
    with pytest.raises(InvalidInputError):
        manipulation_.snake_case_to_camel(input_string="] ~]C0")


def test_6():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_html(input_string="7")


@pytest.mark.xfail(strict=True)
def test_7():
    manipulation_.slugify(input_string="|", separator='h;i3%?B?!0Z"$!!')


@pytest.mark.xfail(strict=True)
def test_8():
    manipulation_.roman_encode(
        input_number="\n    Checks if the given string represents a valid ISBN 10 (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn_10('1506715214') # returns true\n    >>> is_isbn_10('150-6715214') # returns true\n    >>> is_isbn_10('150-6715214', normalize=False) # returns false\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN 10, false otherwise.\n    ,DINERS_CLUB,\n    Checks if the string is an isogram (https://en.wikipedia.org/wiki/Isogram).\n\n    *Examples:*\n\n    >>> is_isogram('dermatoglyphics') # returns true\n    >>> is_isogram('hello') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if isogram, false otherwise.\n    ,\n    Checks if the given string represents a valid ISBN 10 (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn_10('1506715214') # returns true\n    >>> is_isbn_10('150-6715214') # returns true\n    >>> is_isbn_10('150-6715214', normalize=False) # returns false\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN 10, false otherwise.\n    "
    )


@pytest.mark.xfail(strict=True)
def test_9():
    manipulation_.__StringCompressor.decompress(input_string=553)


def test_10():
    with pytest.raises(InvalidInputError):
        manipulation_.shuffle(input_string=[])


def test_11():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_margin(input_string={})


def test_12():
    var_9 = manipulation_.roman_encode(input_number=9)
    assert var_9 == "IX"


def test_13():
    var_25 = manipulation_.asciify(
        input_string="booleanize_Invalid encoding_\n_words_count"
    )
    assert var_25 == "booleanize_Invalid encoding_\n_words_count"


@pytest.mark.xfail(strict=True)
def test_14():
    manipulation_.decompress(
        input_string="slugify UPPERCASE_FIRST_LETTER is_decimal roman_decode",
        encoding="hy(HXi#V,s",
    )


def test_15():
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(input_string=b"(;\xd6\xfd\xe9")


def test_16():
    var_29 = manipulation_.shuffle(input_string="ZMhcVSMXvBeU")
    assert var_29 == "VhvXBcZSUMeM"


def test_17():
    var_24 = manipulation_.booleanize(input_string="slugify")
    assert var_24 is False


def test_18():
    var_30 = manipulation_.strip_margin(
        input_string="\n    Check if a string is a valid email.\n\n    Reference: https://tools.ietf.org/html/rfc3696#section-3\n\n    *Examples:*\n\n    >>> is_email('my.email@the-provider.com') # returns true\n    >>> is_email('@gmail.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if email, false otherwise.\n    ,utf-8"
    )
    assert (
        var_30
        == "\nCheck if a string is a valid email.\n\nReference: https://tools.ietf.org/html/rfc3696#section-3\n\n*Examples:*\n\n>>> is_email('my.email@the-provider.com') # returns true\n>>> is_email('@gmail.com') # returns false\n\n:param input_string: String to check.\n:type input_string: str\n:return: True if email, false otherwise.\n,utf-8"
    )


def test_19():
    with pytest.raises(InvalidInputError):
        manipulation_.camel_case_to_snake(input_string=True)


def test_20():
    var_12 = manipulation_.prettify(input_string="/hLcw")
    assert var_12 == "/hLcw"


def test_21():
    var_12 = manipulation_.prettify(input_string="oZ MC$")
    assert var_12 == "OZ MC$"


def test_22():
    var_12 = manipulation_.prettify(
        input_string="\n    Checks whether the given string represents an integer or not.\n\n    An integer may be signed or unsigned or use a \"scientific notation\".\n\n    *Examples:*\n\n    >>> is_integer('42') # returns true\n    >>> is_integer('42.0') # returns false\n\n    :param input_string: String to check\n    :type input_string: str\n    :return: True if integer, false otherwise\n    -is_ip_v6-([a-z]|[A-Z]+)(?=[A-Z])-\n    Force string content to be ascii-only by translating all non-ascii chars into the closest possible representation\n    (eg: ó -> o, Ë -> E, ç -> c...).\n\n    **Bear in mind**: Some chars may be lost if impossible to translate.\n\n    *Example:*\n\n    >>> asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') # returns 'eeuuooaaeynAAACIINOE'\n\n    :param input_string: String to convert\n    :return: Ascii utf-8 string\n    "
    )
    assert (
        var_12
        == "Checks whether the given string represents an integer or not.\nAn integer may be signed or unsigned or use a \"scientific notation\". * Examples: *\n>>> is_integer ('42') # returns true\n>>> is_integer ('42.0') # returns false: param input_string: String to check: type input_string: str: return: True if integer, false otherwise - is_ip_v6 -  ([a-z]|[A-Z]+)  (? =[A-Z])  - Force string content to be ascii - only by translating all non - ascii chars into the closest possible representation (eg: ó - > o, Ë - > E, ç - > c...). *  * Bear in mind *  * : Some chars may be lost if impossible to translate. * Example: *\n>>> asciify ('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') # returns 'eeuuooaaeynAAACIINOE': param input_string: String to convert: return: Ascii utf - 8 string"
    )


@pytest.mark.xfail(strict=True)
def test_23():
    manipulation_.strip_html(
        input_string=("Invalid encoding",),
        keep_tag_content={
            "^4\\d{12}(?:\\d{3})?$-is_slug-\n    Checks if the string is a pangram (https://en.wikipedia.org/wiki/Pangram).\n\n    *Examples:*\n\n    >>> is_pangram('The quick brown fox jumps over the lazy dog') # returns true\n    >>> is_pangram('hello world') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if the string is a pangram, False otherwise.\n    -(\\({2,}|\\){2,}|\\[{2,}|\\]{2,}|{{2,}|\\}{2,}|:{2,}|,{2,}|;{2,}|\\+{2,}|-{2,}|\\s{2,}|%{2,}|={2,}|\"{2,}|\\'{2,})",
            True,
            False,
        },
    )


@pytest.mark.xfail(strict=True)
def test_24():
    manipulation_.strip_html(input_string=False)


@pytest.mark.xfail(strict=True)
def test_25():
    manipulation_.compress(
        input_string="Xods", encoding="+WH#pp ", compression_level=426
    )


@pytest.mark.xfail(strict=True)
def test_26():
    manipulation_.roman_encode(input_number=-1641)


def test_27():
    with pytest.raises(InvalidInputError):
        manipulation_.asciify(input_string=[True])


@pytest.mark.xfail(strict=True)
def test_28():
    manipulation_.roman_decode(input_string="snake_case_to_camel")


@pytest.mark.xfail(strict=True)
def test_29():
    manipulation_.compress(
        input_string="\nAMy;~{}RhsKhwC)", encoding="[t)D", compression_level=-479
    )


def test_30():
    with pytest.raises(InvalidInputError):
        manipulation_.slugify(input_string=False)


def test_31():
    with pytest.raises(InvalidInputError):
        manipulation_.reverse(input_string=None)


def test_32():
    var_12 = manipulation_.snake_case_to_camel(
        input_string=complex(-2561.94408, 1388.62)
    )
    assert var_12 == (-2561.94408 + 1388.62j)


def test_33():
    var_0 = "[QKrI"
    var_1 = manipulation_.prettify(input_string=var_0)
    assert var_1 == "[QKrI"
    var_2 = 'uuid$\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    $\n    Checks whether the given string represents an integer or not.\n\n    An integer may be signed or unsigned or use a "scientific notation".\n\n    *Examples:*\n\n    >>> is_integer(\'42\') # returns true\n    >>> is_integer(\'42.0\') # returns false\n\n    :param input_string: String to check\n    :type input_string: str\n    :return: True if integer, false otherwise\n    '
    var_3 = manipulation_.prettify(input_string=var_2)
    assert (
        var_3
        == 'Uuid$\nReformat a string by applying the following basic grammar and formatting rules:\n- String cannot start or end with spaces\n- The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n- String cannot have multiple sequential spaces, empty lines or punctuation (except for "? ", "! " and ". ")\n- Arithmetic operators (+ , - , / , \\ * , =) must have one, and only one space before and after themselves\n- One, and only one space should follow a dot, a comma, an exclamation or a question mark\n- Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and after quotes (foo " bar" baz - > foo "bar " baz)\n- Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and after brackets (" foo (bar) baz "->"foo (bar) baz")\n- Percentage sign (" % ") cannot be preceded by a space if there is a number before ("100%"->"100%")\n- Saxon genitive is correct ("Dave\'s dog"->"Dave\'s dog")\n*Examples: *\n>>> prettify (\' unprettified string, like this one, will be"prettified". It\\\' s awesome! \')>>> # -> \'Unprettified string, like this one, will be"prettified". It\'s awesome! \': param input_string: String to manipulate: return: Prettified string.\n$\nChecks whether the given string represents an integer or not.\nAn integer may be signed or unsigned or use a"scientific notation". * Examples: *\n>>> is_integer (\'42\') # returns true\n>>> is_integer (\'42.0\') # returns false: param input_string: String to check: type input_string: str: return: True if integer, false otherwise'
    )
    with pytest.raises(InvalidInputError):
        manipulation_.slugify(input_string=-1245)


def test_34():
    var_9 = manipulation_.roman_encode(input_number=100)
    assert var_9 == "C"


@pytest.mark.xfail(strict=True)
def test_35():
    var_64 = "?:4!p"
    manipulation_.compress(
        input_string="reverse-^([a-z]+\\d*_[a-z\\d_]*|_+[a-z\\d]+[a-z\\d_]*)$",
        compression_level=var_64,
    )


def test_36():
    var_27 = manipulation_.camel_case_to_snake(
        input_string="\n    Checks if the given string represents a valid ISBN (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn('9780312498580') # returns true\n    >>> is_isbn('1506715214') # returns true\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN (10 or 13), false otherwise.\n    ",
        separator=set(),
    )
    assert (
        var_27
        == "\n    Checks if the given string represents a valid ISBN (International Standard Book Number).\n    By default hyphens in the string are ignored, so digits can be separated in different ways, by calling this\n    function with `normalize=False` only digit-only strings will pass the validation.\n\n    *Examples:*\n\n    >>> is_isbn('9780312498580') # returns true\n    >>> is_isbn('1506715214') # returns true\n\n    :param input_string: String to check.\n    :param normalize: True to ignore hyphens (\"-\") in the string (default), false otherwise.\n    :return: True if valid ISBN (10 or 13), false otherwise.\n    "
    )


@pytest.mark.xfail(strict=True)
def test_37():
    manipulation_.compress(input_string="")


def test_38():
    var_0 = manipulation_.__RomanNumbers.encode(input_number=64)
    assert var_0 == "LXIV"


def test_39():
    var_38 = "/Yel"
    var_39 = manipulation_.compress(input_string=var_38)
    assert var_39 == "eNrTj0zNAQADAQFa"
    var_42 = manipulation_.__StringCompressor()
    var_43 = var_42.compress(input_string=var_39)
    assert var_43 == "eNpL9SsKyTKo8nMMdHRxDHRLBAAt-QUs"
    var_44 = manipulation_.camel_case_to_snake(input_string=var_39)
    assert var_44 == "e_nr_tj0z_naqadaq_fa"


@pytest.mark.xfail(strict=True)
def test_40():
    var_0 = manipulation_.snake_case_to_camel(input_string=875)
    assert var_0 == 875
    var_8 = "AMERICAN_EXPRESSIcamel_case_to_snakeI^[a-z]{2}_[A-Z]{2}$Iis_isbn"
    manipulation_.__StringCompressor.decompress(input_string=var_8, encoding=set())


def test_41():
    var_12 = manipulation_.prettify(
        input_string="\n    Checks if the string is an isogram (https://en.wikipedia.org/wiki/Isogram).\n\n    *Examples:*\n\n    >>> is_isogram('dermatoglyphics') # returns true\n    >>> is_isogram('hello') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if isogram, false otherwise.\n    ,Invalid token found: \"{}\",VISA"
    )
    assert (
        var_12
        == "Checks if the string is an isogram (https://en.wikipedia.org/wiki/Isogram). * Examples: *\n>>> is_isogram ('dermatoglyphics') # returns true\n>>> is_isogram ('hello') # returns false: param input_string: String to check.: type input_string: str: return: True if isogram, false otherwise., Invalid token found: \"{}\", VISA"
    )


def test_42():
    var_12 = manipulation_.prettify(
        input_string="_-({})-\n    Check if a string is a valid email.\n\n    Reference: https://tools.ietf.org/html/rfc3696#section-3\n\n    *Examples:*\n\n    >>> is_email('my.email@the-provider.com') # returns true\n    >>> is_email('@gmail.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if email, false otherwise.\n    "
    )
    assert (
        var_12
        == "_ -  ({})  - Check if a string is a valid email.\nReference: https://tools.ietf.org/html/rfc3696#section-3 * Examples: *\n>>> is_email ('my.email@the-provider.com') # returns true\n>>> is_email ('@gmail.com') # returns false: param input_string: String to check.: type input_string: str: return: True if email, false otherwise."
    )


def test_43():
    var_24 = manipulation_.roman_encode(input_number=2025)
    assert var_24 == "MMXXV"


@pytest.mark.xfail(strict=True)
def test_44():
    manipulation_.roman_encode(input_number=4516)
