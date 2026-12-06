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
    var_31 = manipulation_.reverse(
        input_string="Invalid start/stop/step configuration,\n    Checks if a given string is a slug (as created by `slugify()`).\n\n    *Examples:*\n\n    >>> is_slug('my-blog-post-title') # returns true\n    >>> is_slug('My blog post title') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :param separator: Join sign used by the slug.\n    :type separator: str\n    :return: True if slug, false otherwise.\n    ,roman_range,({})"
    )
    assert (
        var_31
        == ")}{(,egnar_namor,    \n.esiwrehto eslaf ,guls fi eurT :nruter:    \nrts :rotarapes epyt:    \n.guls eht yb desu ngis nioJ :rotarapes marap:    \nrts :gnirts_tupni epyt:    \n.kcehc ot gnirtS :gnirts_tupni marap:    \n\neslaf snruter # )'eltit tsop golb yM'(guls_si >>>    \neurt snruter # )'eltit-tsop-golb-ym'(guls_si >>>    \n\n*:selpmaxE*    \n\n.)`)(yfiguls` yb detaerc sa( guls a si gnirts nevig a fi skcehC    \n,noitarugifnoc pets/pots/trats dilavnI"
    )


@pytest.mark.xfail(strict=True)
def test_1():
    var_40 = manipulation_.camel_case_to_snake(input_string="e8Go;U\x0cOR1g")
    assert var_40 == "e8Go;U\x0cOR1g"
    manipulation_.roman_decode(input_string=var_40)


def test_2():
    var_0 = manipulation_.roman_encode(input_number=3999)
    assert var_0 == "MMMCMXCIX"
    var_36 = manipulation_.roman_decode(input_string=var_0)
    assert var_36 == 3999
    var_37 = manipulation_.snake_case_to_camel(input_string=var_0)
    assert var_37 == "MMMCMXCIX"


def test_3():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.decode(input_string={-3214, 1525})


def test_4():
    var_0 = manipulation_.compress(input_string="wd+")
    assert var_0 == "eNorT9EGAAJbAQc="


@pytest.mark.xfail(strict=True)
def test_5():
    manipulation_.prettify(input_string=-984.73)


def test_6():
    var_20 = manipulation_.prettify(input_string="ho(6c!Lh7V")
    assert var_20 == "Ho(6c! Lh7V"


def test_7():
    var_27 = manipulation_.snake_case_to_camel(input_string=">+QK")
    assert var_27 == ">+QK"


def test_8():
    var_43 = manipulation_.shuffle(
        input_string="\n    Checks if a given string is a slug (as created by `slugify()`).\n\n    *Examples:*\n\n    >>> is_slug('my-blog-post-title') # returns true\n    >>> is_slug('My blog post title') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :param separator: Join sign used by the slug.\n    :type separator: str\n    :return: True if slug, false otherwise.\n    is_ip_v4"
    )
    assert (
        var_43
        == "ufu:etsmu:n     f# y\n i#urt s ae> r ars  r tnl\ne t ergx 4iE.a-s:Srg t>a(sy:rrtiust>nno:ni :(gg:i hlg _oe  e)p> s\ns t \n l ir c yusioi ao\n  t_elaT h csei vr obtsvega s  n_ etM   sl`t _::f seen to er\nkss.ieai ltus *  lyltu e g la(strgnsr _mnr.ps'gpst' rlihCylegd w \nppeipeebu\nr  a'bsy tl\n.aripep J pgugetumrp t  n\ny)ai\nsgcfnht: tot e_fn tiog :lir srscb\na>st` p-im (rsu,\n pie>k-  u'uts) o)ia*  rads  "
    )


def test_9():
    var_38 = manipulation_.strip_html(input_string="4:xxHYotI'Xn.{l")
    assert var_38 == "4:xxHYotI'Xn.{l"


def test_10():
    var_32 = manipulation_.slugify(input_string="fyh\t")
    assert var_32 == "fyh"


def test_11():
    var_20 = manipulation_.prettify(input_string="H%\nzs~sb&q\x0c}25=U")
    assert var_20 == "H%\nzs~sb&q\x0c}25 = U"


@pytest.mark.xfail(strict=True)
def test_12():
    manipulation_.roman_encode(input_number=-2048.33)


@pytest.mark.xfail(strict=True)
def test_13():
    manipulation_.compress(input_string=[])


def test_14():
    with pytest.raises(InvalidInputError):
        manipulation_.shuffle(input_string=["p*+", -5784.87, "+Qi\t\nc.4MPCCq% iI"])


@pytest.mark.xfail(strict=True)
def test_15():
    manipulation_.decompress(input_string="-w%f{<0BmI]Y5F\x0bv")


def test_16():
    var_0 = manipulation_.roman_encode(input_number=372)
    assert var_0 == "CCCLXXII"


def test_17():
    var_0 = 'd1`/iTXi"-$``,idQ\x0c\\'
    var_3 = manipulation_.strip_html(
        input_string=var_0, keep_tag_content=complex(3952.48344, -3731.0)
    )
    assert var_3 == 'd1`/iTXi"-$``,idQ\x0c\\'


def test_18():
    with pytest.raises(InvalidInputError):
        manipulation_.camel_case_to_snake(input_string=manipulation_.reverse)


@pytest.mark.xfail(strict=True)
def test_19():
    var_0 = manipulation_.roman_encode(input_number=1)
    assert var_0 == "I"
    var_1 = ""
    manipulation_.compress(input_string=var_1)


def test_20():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.encode(input_number=-1155)


def test_21():
    var_24 = manipulation_.strip_margin(input_string="2:?6k")
    assert var_24 == "2:?6k"


def test_22():
    manipulation_.__RomanNumbers()
    var_1 = " "
    var_2 = manipulation_.slugify(input_string=var_1)
    assert var_2 == ""
    var_3 = manipulation_.decompress
    with pytest.raises(InvalidInputError):
        manipulation_.asciify(input_string=var_3)


def test_23():
    var_20 = manipulation_.prettify(
        input_string="*?)*[a-z\\d]$ ((?<=[^\\s\\d]),(?=[^\\s\\d])|\\s,\\s|\\s,(?=[^\\s\\d])|\\s,(?!.)|(?<=[^\\s\\d.])\\.+(?=[^\\s\\d.])|\\s\\.+\\s|\\s\\.+(?=[^\\s\\d])|\\s\\.+(?!\\.)|(?<=\\S);(?=\\S)|\\s;\\s|\\s;(?=\\S)|\\s;(?!.)|(?<=\\S):(?=\\S)|\\s:\\s|\\s:(?=\\S)|\\s:(?!.)|(?<=[^\\s!])!+(?=[^\\s!])|\\s!+\\s|\\s!+(?=[^\\s!])|\\s!+(?!!)|(?<=[^\\s?])\\?+(?=[^\\s?])|\\s\\?+\\s|\\s\\?+(?=[^\\s?])|\\s\\?+(?!\\?)|\\d%(?=\\S)|(?<=\\d)\\s%\\s|(?<=\\d)\\s%(?=\\S)|(?<=\\d)\\s%(?!.)) ^[^\\S\\r\\n]+"
    )
    assert (
        var_20
        == "*? ) * [a - z\\d]$ (? < = [^\\s\\d]), (? =[^\\s\\d]) |\\s, \\s|\\s, (? =[^\\s\\d]) |\\s, (? ! .) | (? <=[^\\s\\d. ]) \\. +  (? =[^\\s\\d. ]) |\\s\\. + \\s|\\s\\. +  (? =[^\\s\\d]) |\\s\\. +  (? ! \\.) | (? < = \\S); (? =\\S) |\\s; \\s|\\s; (? =\\S) |\\s; (? ! .) | (? < = \\S): (? =\\S) |\\s: \\s|\\s: (? =\\S) |\\s: (? ! .) | (? < = [^\\s! ])! +  (? =[^\\s! ]) |\\s! + \\s|\\s! +  (? =[^\\s! ]) |\\s! +  (? !!) | (? <=[^\\s? ]) \\? +  (? =[^\\s? ]) |\\s\\? + \\s|\\s\\? +  (? =[^\\s? ]) |\\s\\? +  (? ! \\?) |\\d% (? =\\S) | (? <=\\d) \\s%\\s| (? <=\\d) \\s% (? =\\S) | (? <=\\d) \\s% (? ! .) ^[^\\S\\r\\n]+"
    )


def test_24():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_margin(input_string={})


def test_25():
    var_40 = manipulation_.camel_case_to_snake(input_string="!0ME/9/;)^Ms/$*\x0c~\x0bQ")
    assert var_40 == "!0ME/9/;)^Ms/$*\x0c~\x0bQ"


@pytest.mark.xfail(strict=True)
def test_26():
    var_0 = 'd1`/#TXi"-$``,idQ\x0c\\'
    var_2 = manipulation_.strip_margin(input_string=var_0)
    assert var_2 == 'd1`/#TXi"-$``,idQ\x0c\\'
    manipulation_.strip_margin(input_string=var_2)
    var_4 = ";HM~2HRi^"
    var_5 = -718
    manipulation_.compress(input_string=var_4, compression_level=var_5)


def test_27():
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(
            input_string=b"%\xf9\x16\xcc\x1fY\xbf\xb0\xe6\xe5\xd3\xe9A\xe2\x9cD\xbf\xcb\x87"
        )


def test_28():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_html(input_string=[57.85, -249.86, False])


def test_29():
    var_35 = manipulation_.booleanize(
        input_string='(?!"[^"]*)@+(?=[^"]*")|\\\\@-byte_count must be >= 1-Invalid encoding'
    )
    assert var_35 is False


def test_30():
    with pytest.raises(InvalidInputError):
        manipulation_.reverse(input_string=b"_\x14~\xc4\x91\xfd\xb5D\xf9|\x0fS\xead")


@pytest.mark.xfail(strict=True)
def test_31():
    manipulation_.compress(input_string="v+6j", compression_level=4576)


def test_32():
    var_0 = manipulation_.compress(input_string="wd+")
    assert var_0 == "eNorT9EGAAJbAQc="
    var_7 = manipulation_.decompress(input_string=var_0)
    assert var_7 == "wd+"
    var_8 = lambda *args, **kwargs: [True]
    with pytest.raises(InvalidInputError):
        manipulation_.slugify(input_string=var_8)


def test_33():
    var_20 = manipulation_.prettify(input_string="t$=-9Heplp/+\r3")
    assert var_20 == "T$ =  - 9Heplp /  + 3"
    var_27 = manipulation_.snake_case_to_camel(input_string=var_20)
    assert var_27 == "T$ =  - 9Heplp /  + 3"
    with pytest.raises(ValueError):
        manipulation_.__StringCompressor.compress(
            input_string=var_27, encoding=var_27, compression_level=None
        )


def test_34():
    var_0 = manipulation_.roman_encode(input_number=3999)
    assert var_0 == "MMMCMXCIX"


def test_35():
    var_0 = manipulation_.roman_encode(input_number=500)
    assert var_0 == "D"


def test_36():
    with pytest.raises(InvalidInputError):
        manipulation_.snake_case_to_camel(input_string=[True])


def test_37():
    var_0 = manipulation_.strip_html(input_string=",<EW")
    assert var_0 == ",<EW"
    var_1 = manipulation_.compress
    with pytest.raises(ValueError):
        manipulation_.__StringCompressor.compress(input_string=var_0, encoding=var_1)


def test_38():
    var_38 = manipulation_.prettify(
        input_string="\n    Checks if the string is a palindrome (https://en.wikipedia.org/wiki/Palindrome).\n\n    *Examples:*\n\n    >>> is_palindrome('LOL') # returns true\n    >>> is_palindrome('Lol') # returns false\n    >>> is_palindrome('Lol', ignore_case=True) # returns true\n    >>> is_palindrome('ROTFL') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :param ignore_spaces: False if white spaces matter (default), true otherwise.\n    :type ignore_spaces: bool\n    :param ignore_case: False if char case matters (default), true otherwise.\n    :type ignore_case: bool\n    :return: True if the string is a palindrome (like \"otto\", or \"i topi non avevano nipoti\" if strict=False),    False otherwise\n    \"\n    Check if a string is a valid email.\n\n    Reference: https://tools.ietf.org/html/rfc3696#section-3\n\n    *Examples:*\n\n    >>> is_email('my.email@the-provider.com') # returns true\n    >>> is_email('@gmail.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if email, false otherwise.\n    \"LEFT_SPACE\"\\ "
    )
    assert (
        var_38
        == "Checks if the string is a palindrome (https://en.wikipedia.org/wiki/Palindrome). * Examples: *\n>>> is_palindrome ('LOL') # returns true\n>>> is_palindrome ('Lol') # returns false\n>>> is_palindrome ('Lol', ignore_case=True) # returns true\n>>> is_palindrome ('ROTFL') # returns false: param input_string: String to check.: type input_string: str: param ignore_spaces: False if white spaces matter (default), true otherwise.: type ignore_spaces: bool: param ignore_case: False if char case matters (default), true otherwise.: type ignore_case: bool: return: True if the string is a palindrome (like \"otto \", or \" i topi non avevano nipoti \" if strict=False), False otherwise\n\"Check if a string is a valid email.\nReference: https://tools.ietf.org/html/rfc3696#section-3 * Examples: *\n>>> is_email ('my.email@the-provider.com') # returns true\n>>> is_email ('@gmail.com') # returns false: param input_string: String to check.: type input_string: str: return: True if email, false otherwise.\"LEFT_SPACE\" \\"
    )
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.encode(input_number="k5sKScq'Z/\t+gUjQ\r")


def test_39():
    var_44 = "is_email"
    var_45 = manipulation_.snake_case_to_camel(
        input_string=var_44, upper_case_first=b"Z\xd6\xc9\x99\xaf%h"
    )
    assert var_45 == "IsEmail"


def test_40():
    var_44 = "s_emai"
    var_45 = manipulation_.snake_case_to_camel(
        input_string=var_44, upper_case_first=b"Z\xd6\xc9\x99\xaf%h"
    )
    assert var_45 == "SEmai"
    var_49 = manipulation_.camel_case_to_snake(input_string=var_45)
    assert var_49 == "s_emai"
    var_50 = "|mo$h)O"
    var_51 = manipulation_.snake_case_to_camel(input_string=var_50)
    assert var_51 == "|mo$h)O"


def test_41():
    var_0 = manipulation_.roman_encode(input_number=1094)
    assert var_0 == "MXCIV"


def test_42():
    var_44 = "s_email"
    var_51 = manipulation_.snake_case_to_camel(
        input_string=var_44, upper_case_first=False
    )
    assert var_51 == "sEmail"
    manipulation_.__RomanNumbers()
    var_53 = manipulation_.__StringFormatter(input_string=var_44)
    assert isinstance(var_53, manipulation_.__StringFormatter)
    var_54 = var_53.format()
    assert var_54 == "S_email"


def test_43():
    var_44 = "_email"
    var_51 = manipulation_.snake_case_to_camel(
        input_string=var_44, upper_case_first=False
    )
    assert var_51 == "email"
    manipulation_.__RomanNumbers()
    var_53 = manipulation_.__StringFormatter(input_string=var_44)
    assert isinstance(var_53, manipulation_.__StringFormatter)
    var_54 = var_53.format()
    assert var_54 == "_email"


def test_44():
    var_38 = manipulation_.prettify(input_string="yV7Qg+$&f-Eyo`lXl2T")
    assert var_38 == "YV7Qg + $&f - Eyo`lXl2T"
    var_51 = '\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    '
    var_49 = manipulation_.prettify(input_string=var_51)
    assert (
        var_49
        == 'Reformat a string by applying the following basic grammar and formatting rules:\n- String cannot start or end with spaces\n- The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n- String cannot have multiple sequential spaces, empty lines or punctuation (except for "? ", "! " and ". ")\n- Arithmetic operators (+ , - , / , \\ * , =) must have one, and only one space before and after themselves\n- One, and only one space should follow a dot, a comma, an exclamation or a question mark\n- Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and after quotes (foo " bar" baz - > foo "bar " baz)\n- Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and after brackets (" foo (bar) baz "->"foo (bar) baz")\n- Percentage sign (" % ") cannot be preceded by a space if there is a number before ("100%"->"100%")\n- Saxon genitive is correct ("Dave\'s dog"->"Dave\'s dog")\n*Examples: *\n>>> prettify (\' unprettified string, like this one, will be"prettified". It\\\' s awesome! \')>>> # -> \'Unprettified string, like this one, will be"prettified". It\'s awesome! \': param input_string: String to manipulate: return: Prettified string.'
    )
    var_50 = manipulation_.snake_case_to_camel(input_string=var_49, separator="_c1XL")
    assert (
        var_50
        == 'Reformat a string by applying the following basic grammar and formatting rules:\n- String cannot start or end with spaces\n- The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n- String cannot have multiple sequential spaces, empty lines or punctuation (except for "? ", "! " and ". ")\n- Arithmetic operators (+ , - , / , \\ * , =) must have one, and only one space before and after themselves\n- One, and only one space should follow a dot, a comma, an exclamation or a question mark\n- Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and after quotes (foo " bar" baz - > foo "bar " baz)\n- Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and after brackets (" foo (bar) baz "->"foo (bar) baz")\n- Percentage sign (" % ") cannot be preceded by a space if there is a number before ("100%"->"100%")\n- Saxon genitive is correct ("Dave\'s dog"->"Dave\'s dog")\n*Examples: *\n>>> prettify (\' unprettified string, like this one, will be"prettified". It\\\' s awesome! \')>>> # -> \'Unprettified string, like this one, will be"prettified". It\'s awesome! \': param input_string: String to manipulate: return: Prettified string.'
    )


@pytest.mark.xfail(strict=True)
def test_45():
    manipulation_.roman_encode(input_number=4603)
