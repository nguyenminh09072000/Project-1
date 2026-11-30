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
import string_utils.manipulation

manipulation_ = sys.modules["string_utils.manipulation"]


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


def test_0():
    var_26 = manipulation_.prettify(
        input_string="\n    Checks if an object is a string.\n\n    *Example:*\n\n    >>> is_string('foo') # returns true\n    >>> is_string(b'foo') # returns false\n\n    :param obj: Object to test.\n    :return: True if string, false otherwise.\n    M((<([a-z]+:)?[a-z]+[^>]*/?>)(.*?(</([a-z]+:)?[a-z]+>))?|<!--.*-->|<!doctype.*>)M\n    Checks if the given string contains HTML/XML tags.\n\n    By design, this function matches ANY type of tag, so don't expect to use it\n    as an HTML validator, its goal is to detect \"malicious\" or undesired tags in the text.\n\n    *Examples:*\n\n    >>> contains_html('my string is <strong>bold</strong>') # returns true\n    >>> contains_html('my string is not bold') # returns false\n\n    :param input_string: Text to check\n    :type input_string: str\n    :return: True if string contains html, false otherwise.\n    M^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$"
    )
    assert (
        var_26
        == "Checks if an object is a string. * Example: *\n>>> is_string ('foo') # returns true\n>>> is_string (b'foo') # returns false: param obj: Object to test.: return: True if string, false otherwise.\nM (<([a - z] + :)? [a - z] + [^>] *  / ? >) (. * ? (< / ([a - z] + :)? [a - z] + >)? |<! - . *  - >|<! Doctype. * >)M\nChecks if the given string contains HTML / XML tags.\nBy design, this function matches ANY type of tag, so don't expect to use it\nas an HTML validator, its goal is to detect \"malicious\" or undesired tags in the text. * Examples: *\n>>> contains_html ('my string is <strong>bold</strong>') # returns true\n>>> contains_html ('my string is not bold') # returns false: param input_string: Text to check: type input_string: str: return: True if string contains html, false otherwise.\nM^\\s * [\\[{]\\s *  (. *) \\s * [\\}\\]\\s * $"
    )


def test_1():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.encode(
            input_number=b"\xb1\xd3\xa0S\xd4w\xf4\x13\x16"
        )


@pytest.mark.xfail(strict=True)
def test_2():
    var_2 = "Invalid encodingIIn-valid input, only strings or integers are allowed"
    var_3 = manipulation_.compress(input_string=var_2)
    assert (
        var_3
        == "eNolyeEJgEAIBtBVvgFqEMeQTg5BNNSKtu-gv--R32w6IH7EUJ9Evv-ifl69IdxeVOe6QuTililZ4BSwWTwyPoS4GdY="
    )
    manipulation_.__StringCompressor.decompress(input_string={-2339.62}, encoding=var_2)


@pytest.mark.xfail(strict=True)
def test_3():
    manipulation_.decompress(
        input_string="\n    Generates a random string using secure low level random generator (os.urandom).\n\n    **Bear in mind**: due to hex conversion, the returned string will have a size that is exactly    the double of the given `byte_count`.\n\n    *Example:*\n\n    >>> secure_random_hex(9) # possible output: 'aac4cf1d1d87bd5036'\n\n    :param byte_count: Number of random bytes to generate\n    :type byte_count: int\n    :return: Hexadecimal string representation of generated random bytes\n    yrandom_stringyis_integeryis_string"
    )


@pytest.mark.xfail(strict=True)
def test_4():
    manipulation_.compress(input_string="2", compression_level=1986)


def test_5():
    with pytest.raises(InvalidInputError):
        manipulation_.__StringFormatter(input_string=complex(404.46, 233.3159))


@pytest.mark.xfail(strict=True)
def test_6():
    manipulation_.roman_decode(
        input_string="SAXON_GENITIVE+\n    Check if a string is a valid url.\n\n    *Examples:*\n\n    >>> is_url('http://www.mysite.com') # returns true\n    >>> is_url('https://mysite.com') # returns true\n    >>> is_url('.mysite.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :param allowed_schemes: List of valid schemes ('http', 'https', 'ftp'...). Default to None (any scheme is valid).\n    :type allowed_schemes: Optional[List[str]]\n    :return: True if url, false otherwise\n    "
    )


def test_7():
    var_29 = "UPPERCASE_AFTER_SIGNDslugify"
    var_52 = manipulation_.snake_case_to_camel(input_string=var_29)
    assert var_52 == "UppercaseAfterSigndslugify"
    var_53 = manipulation_.__StringFormatter(input_string=var_52)
    assert isinstance(var_53, manipulation_.__StringFormatter)
    var_54 = var_53.format()
    assert var_54 == "UppercaseAfterSigndslugify"
    var_55 = manipulation_.__RomanNumbers.encode(input_number=1443)
    assert var_55 == "MCDXLIII"
    var_64 = manipulation_.slugify(input_string=var_29)
    assert var_64 == "uppercase-after-signdslugify"
    var_68 = manipulation_.slugify(input_string=var_29, separator=var_29)
    var_69 = lambda *args, **kwargs: "("
    with pytest.raises(InvalidInputError):
        manipulation_.snake_case_to_camel(input_string=var_69, separator=var_68)


def test_8():
    with pytest.raises(InvalidInputError):
        manipulation_.shuffle(input_string=b"\xfc7\x1br\xee\xa1$")


def test_9():
    var_41 = manipulation_.slugify(input_string="MZkrK$c5", separator=".")
    assert var_41 == "mzkrk.c5"


def test_10():
    var_37 = manipulation_.roman_encode(input_number=320)
    assert var_37 == "CCCXX"


@pytest.mark.xfail(strict=True)
def test_11():
    var_0 = manipulation_.snake_case_to_camel(input_string="cClW")
    assert var_0 == "cClW"
    var_1 = -833.09
    manipulation_.decompress(input_string=var_0, encoding=var_1)


def test_12():
    var_2 = "Invalid encodingIInvalid input, only strings or integers are allowed"
    var_3 = manipulation_.compress(input_string=var_2)
    assert (
        var_3
        == "eNotydENgDAIBcBV3gAuwhhESENCwFCqcXv74e8dxc1uAo0zxWIQ_WBxrT6Q4S9m166JrM2tQ2uCS8Hu-ah8dL8ZqQ=="
    )
    manipulation_.__RomanNumbers()


def test_13():
    with pytest.raises(InvalidInputError):
        manipulation_.reverse(input_string=[])


def test_14():
    var_0 = manipulation_.snake_case_to_camel(
        input_string="\n    Checks if a string is a valid ip (either v4 or v6).\n\n    *Examples:*\n\n    >>> is_ip('255.200.100.75') # returns true\n    >>> is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') # returns true\n    >>> is_ip('1.2.3') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if an ip, false otherwise.\n    $\n    Remove html code contained into the given string.\n\n    *Examples:*\n\n    >>> strip_html('test: <a href=\"foo/bar\">click here</a>') # returns 'test: '\n    >>> strip_html('test: <a href=\"foo/bar\">click here</a>', keep_tag_content=True) # returns 'test: click here'\n\n    :param input_string: String to manipulate.\n    :type input_string: str\n    :param keep_tag_content: True to preserve tag content, False to remove tag and its content too (default).\n    :type keep_tag_content: bool\n    :return: String with html removed.\n    $\n    Check if a string is a valid json.\n\n    *Examples:*\n\n    >>> is_json('{\"name\": \"Peter\"}') # returns true\n    >>> is_json('[1, 2, 3]') # returns true\n    >>> is_json('{nope}') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if json, false otherwise\n    $([a-z-]+://)([a-z_\\d-]+:[a-z_\\d-]+@)?(www\\.)?((?<!\\.)[a-z\\d]+[a-z\\d.-]+\\.[a-z]{2,6}|\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}|localhost)(:\\d{2,})?(/[a-z\\d_%+-]*)*(\\.[a-z\\d_%+-]+)*(\\?[a-z\\d_+%-=]*)?(#\\S*)?"
    )
    assert (
        var_0
        == "\n    Checks if a string is a valid ip (either v4 or v6).\n\n    *Examples:*\n\n    >>> is_ip('255.200.100.75') # returns true\n    >>> is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') # returns true\n    >>> is_ip('1.2.3') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if an ip, false otherwise.\n    $\n    Remove html code contained into the given string.\n\n    *Examples:*\n\n    >>> strip_html('test: <a href=\"foo/bar\">click here</a>') # returns 'test: '\n    >>> strip_html('test: <a href=\"foo/bar\">click here</a>', keep_tag_content=True) # returns 'test: click here'\n\n    :param input_string: String to manipulate.\n    :type input_string: str\n    :param keep_tag_content: True to preserve tag content, False to remove tag and its content too (default).\n    :type keep_tag_content: bool\n    :return: String with html removed.\n    $\n    Check if a string is a valid json.\n\n    *Examples:*\n\n    >>> is_json('{\"name\": \"Peter\"}') # returns true\n    >>> is_json('[1, 2, 3]') # returns true\n    >>> is_json('{nope}') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if json, false otherwise\n    $([a-z-]+://)([a-z_\\d-]+:[a-z_\\d-]+@)?(www\\.)?((?<!\\.)[a-z\\d]+[a-z\\d.-]+\\.[a-z]{2,6}|\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}|localhost)(:\\d{2,})?(/[a-z\\d_%+-]*)*(\\.[a-z\\d_%+-]+)*(\\?[a-z\\d_+%-=]*)?(#\\S*)?"
    )


def test_15():
    var_2 = "is_string"
    var_3 = manipulation_.strip_html(input_string=var_2)
    assert var_3 == "is_string"


def test_16():
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(input_string=False)


def test_17():
    var_30 = manipulation_.booleanize(input_string="DISCOVER ([.?!]\\s\\w) $")
    assert var_30 is False


def test_18():
    var_32 = manipulation_.shuffle(
        input_string="\n    Similarly to native Python's `range()`, returns a Generator object which generates a new roman number\n    on each iteration instead of an integer.\n\n    *Example:*\n\n    >>> for n in roman_range(7): print(n)\n    >>> # prints: I, II, III, IV, V, VI, VII\n    >>> for n in roman_range(start=7, stop=1, step=-1): print(n)\n    >>> # prints: VII, VI, V, IV, III, II, I\n\n    :param stop: Number at which the generation must stop (must be <= 3999).\n    :param start: Number at which the generation must start (must be >= 1).\n    :param step: Increment of each generation step (default to 1).\n    :return: Generator of roman numbers.\n    Dis_snake_caseDI"
    )
    assert (
        var_32
        == "    #tsIe  ri tPnwo h  Dtb  ),in m>rt\n_ > m nn rttI op r a p a  e uht\n1:vmts,t:\nsennc:oaob eeti:r  o smnlte ))eppncaa. m>ggVi_a nngcescIm tah pl oaeIn =o_r:peo:fatainIw,I  u=n=i sst\n iu a.rhgruI\n 1*pt  m r   aatge\nrS  iG rabrItxsttow r\n`V>e tea pi eon nas n no u\nI,1,)iI n=trVri\nremu\nar  <  af rhb,p n f  \n_ .aee nmhe>ateN\ntp :t , s mtecct\n \niiII roran .1Ifte(rr >tp e>r  r  kasswmrdGf e(n=r eV 9u:V ig(' aer  >n e> un ut o ,opes:Do  scim: (7ato,ntl  ,n)hangh`# eao >  h:ooftV> tIrst  mt>p sle  bs m  .a,ai, a-y>I eI e I  nrn Inte(rr taio Ir:nmer7sn)md ee: iaINt Vna( 9t erraenneInVa,ernn rym(uuj3sn,iic somE\ntte9bhoarIea )*atpthe), r  osnns(egsb e"
    )


def test_19():
    var_26 = manipulation_.prettify(input_string="I$IQNapN(+|+")
    assert var_26 == "I$IQNapN( + |+"
    var_32 = manipulation_.strip_margin(input_string=var_26)
    assert var_32 == "I$IQNapN( + |+"


def test_20():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.decode(input_string=[])


def test_21():
    with pytest.raises(InvalidInputError):
        manipulation_.camel_case_to_snake(input_string=-1422)


@pytest.mark.xfail(strict=True)
def test_22():
    manipulation_.roman_decode(input_string="&OShGjL")


def test_23():
    var_23 = manipulation_.prettify(input_string="igTk\x0cNs3X_Gc<\r{\x0b")
    assert var_23 == "IgTk\x0cNs3X_Gc<\r{"
    var_28 = lambda *args, **kwargs: -3335
    with pytest.raises(InvalidInputError):
        manipulation_.strip_html(input_string=var_28)


@pytest.mark.xfail(strict=True)
def test_24():
    var_2 = ""
    manipulation_.compress(input_string=var_2)


def test_25():
    var_26 = manipulation_.prettify(
        input_string="\n    Checks if an object is a string.\n\n    *Example:*\n\n    >>> is_string('foo') # returns true\n    >>> is_string(b'foo') # returns false\n\n    :param obj: Object to test.\n    :return: True if string, false otherwise.\n    M((<([a-z]+:)?[a-z]+[^>]*/?>)(.*?(</([a-z]+:)?[a-z]+>))?|<!--.*-->|<!doctype.*>)M\n    Checks if the given string contains HTML/XML tags.\n\n    By design, this function matches ANY type of tag, so don't expect to use it\n    as an HTML validator, its goal is to detect \"malicious\" or undesired tags in the text.\n\n    *Examples:*\n\n    >>> contains_html('my string is <strong>bold</strong>') # returns true\n    >>> contains_html('my string is not bold') # returns false\n\n    :param input_string: Text to check\n    :type input_string: str\n    :return: True if string contains html, false otherwise.\n    M^\\s*[\\[{]\\s*(.*)\\s*[\\}\\]]\\s*$"
    )
    assert (
        var_26
        == "Checks if an object is a string. * Example: *\n>>> is_string ('foo') # returns true\n>>> is_string (b'foo') # returns false: param obj: Object to test.: return: True if string, false otherwise.\nM (<([a - z] + :)? [a - z] + [^>] *  / ? >) (. * ? (< / ([a - z] + :)? [a - z] + >)? |<! - . *  - >|<! Doctype. * >)M\nChecks if the given string contains HTML / XML tags.\nBy design, this function matches ANY type of tag, so don't expect to use it\nas an HTML validator, its goal is to detect \"malicious\" or undesired tags in the text. * Examples: *\n>>> contains_html ('my string is <strong>bold</strong>') # returns true\n>>> contains_html ('my string is not bold') # returns false: param input_string: Text to check: type input_string: str: return: True if string contains html, false otherwise.\nM^\\s * [\\[{]\\s *  (. *) \\s * [\\}\\]\\s * $"
    )
    var_32 = manipulation_.reverse(input_string=var_26)
    assert (
        var_32
        == "$ * s\\]\\}\\[ * s\\ )* .(  * s\\]{[\\[ * s\\^M\n.esiwrehto eslaf ,lmth sniatnoc gnirts fi eurT :nruter :rts :gnirts_tupni epyt :kcehc ot txeT :gnirts_tupni marap :eslaf snruter # )'dlob ton si gnirts ym'( lmth_sniatnoc >>>\neurt snruter # )'>gnorts/<dlob>gnorts< si gnirts ym'( lmth_sniatnoc >>>\n* :selpmaxE * .txet eht ni sgat derisednu ro \"suoicilam\" tceted ot si laog sti ,rotadilav LMTH na sa\nti esu ot tcepxe t'nod os ,gat fo epyt YNA sehctam noitcnuf siht ,ngised yB\n.sgat LMX / LMTH sniatnoc gnirts nevig eht fi skcehC\nM)> * .epytcoD !<|> -  * . - !<| ?)> + ]z - a[ ?): + ]z - a[( / <( ? * .( )> ? /  * ]>^[ + ]z - a[ ?): + ]z - a[(<( M\n.esiwrehto eslaf ,gnirts fi eurT :nruter :.tset ot tcejbO :jbo marap :eslaf snruter # )'oof'b( gnirts_si >>>\neurt snruter # )'oof'( gnirts_si >>>\n* :elpmaxE * .gnirts a si tcejbo na fi skcehC"
    )
    var_33 = manipulation_.slugify(input_string=var_26)
    assert (
        var_33
        == "checks-if-an-object-is-a-string-example-is-string-foo-returns-true-is-string-b-foo-returns-false-param-obj-object-to-test-return-true-if-string-false-otherwise-m-a-z-a-z-a-z-a-z-doctype-m-checks-if-the-given-string-contains-html-xml-tags-by-design-this-function-matches-any-type-of-tag-so-don-t-expect-to-use-it-as-an-html-validator-its-goal-is-to-detect-malicious-or-undesired-tags-in-the-text-examples-contains-html-my-string-is-strong-bold-strong-returns-true-contains-html-my-string-is-not-bold-returns-false-param-input-string-text-to-check-type-input-string-str-return-true-if-string-contains-html-false-otherwise-m-s-s-s-s"
    )
    with pytest.raises(ValueError):
        manipulation_.__StringCompressor.compress(
            input_string=var_26, compression_level=var_33
        )


def test_26():
    var_32 = manipulation_.camel_case_to_snake(
        input_string="Input must be a non empty string"
    )
    assert var_32 == "Input must be a non empty string"


@pytest.mark.xfail(strict=True)
def test_27():
    var_0 = manipulation_.snake_case_to_camel(input_string="cClW")
    assert var_0 == "cClW"
    var_27 = manipulation_.camel_case_to_snake(input_string=var_0)
    assert var_27 == "c_cl_w"
    manipulation_.roman_decode(input_string=complex(1880.641, 1188.907))


def test_28():
    with pytest.raises(InvalidInputError):
        manipulation_.slugify(input_string={})


def test_29():
    with pytest.raises(InvalidInputError):
        manipulation_.strip_margin(input_string=b"rLY\xa8%\xff\xfd\xa7\xabrZ\xdfa%")


def test_30():
    with pytest.raises(InvalidInputError):
        manipulation_.asciify(input_string=-3525.74)


@pytest.mark.xfail(strict=True)
def test_31():
    manipulation_.compress(
        input_string="iuRqT>`s+eHshC\n*",
        encoding="is_string,compress,({})",
        compression_level=-987,
    )


@pytest.mark.xfail(strict=True)
def test_32():
    var_2 = "Invalid encodingIIn-valid input, only strings o8r integers are alloxdd"
    var_3 = manipulation_.compress(input_string="\x0c!EX1W{upx\x0c(0j]220")
    assert var_3 == "eNrjUXSNMAyvLi2o4NEwyIo1MjIAAC5XBOo="
    manipulation_.roman_decode(input_string=var_2)


def test_33():
    var_23 = manipulation_.prettify(
        input_string="UPPERCASE_AFTER_SIGNIis_emailIis_email"
    )
    assert var_23 == "UPPERCASE_AFTER_SIGNIis_emailIis_email"
    var_28 = "is_credit_card:contains_html:\n    Remove html code contained into the given string.\n\n    *Examples:*\n\n    >>> strip_html('test: <a href=\"foo/bar\">click here</a>') # returns 'test: '\n    >>> strip_html('test: <a href=\"foo/bar\">click here</a>', keep_tag_content=True) # returns 'test: click here'\n\n    :param input_string: String to manipulate.\n    :type input_string: str\n    :param keep_tag_content: True to preserve tag content, False to remove tag and its content too (default).\n    :type keep_tag_content: bool\n    :return: String with html removed.\n    "
    var_29 = True
    var_30 = manipulation_.strip_html(input_string=var_28, keep_tag_content=var_29)
    assert (
        var_30
        == "is_credit_card:contains_html:\n    Remove html code contained into the given string.\n\n    *Examples:*\n\n    >>> strip_html('test: click here') # returns 'test: '\n    >>> strip_html('test: click here', keep_tag_content=True) # returns 'test: click here'\n\n    :param input_string: String to manipulate.\n    :type input_string: str\n    :param keep_tag_content: True to preserve tag content, False to remove tag and its content too (default).\n    :type keep_tag_content: bool\n    :return: String with html removed.\n    "
    )


def test_34():
    var_34 = manipulation_.__RomanNumbers.encode(input_number=1443)
    assert var_34 == "MCDXLIII"


def test_35():
    with pytest.raises(ValueError):
        manipulation_.__RomanNumbers.encode(input_number=-2330)


def test_36():
    var_37 = manipulation_.snake_case_to_camel(input_string="M_is_isbn_13")
    assert var_37 == "MIsIsbn13"


def test_37():
    var_20 = manipulation_.roman_decode(input_string="M")
    assert var_20 == 1000
    with pytest.raises(InvalidInputError):
        manipulation_.booleanize(input_string=-1284)


def test_38():
    var_29 = "UPPERCASE_AFTER_SIGNDslugify"
    var_34 = manipulation_.snake_case_to_camel(
        input_string=var_29, upper_case_first=False
    )
    assert var_34 == "uppercaseAfterSigndslugify"


def test_39():
    var_23 = manipulation_.prettify(
        input_string="\n    Check if a string is a valid url.\n\n    *Examples:*\n\n    >>> is_url('http://www.mysite.com') # returns true\n    >>> is_url('https://mysite.com') # returns true\n    >>> is_url('.mysite.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :param allowed_schemes: List of valid schemes ('http', 'https', 'ftp'...). Default to None (any scheme is valid).\n    :type allowed_schemes: Optional[List[str]]\n    :return: True if url, false otherwise\n    "
    )
    assert (
        var_23
        == "Check if a string is a valid url. * Examples: *\n>>> is_url ('http://www.mysite.com') # returns true\n>>> is_url ('https://mysite.com') # returns true\n>>> is_url ('. Mysite. Com') # returns false: param input_string: String to check.: type input_string: str: param allowed_schemes: List of valid schemes ('http', 'https', 'ftp'...). Default to None (any scheme is valid).: type allowed_schemes: Optional[List[str]: return: True if url, false otherwise"
    )


def test_40():
    var_23 = manipulation_.prettify(
        input_string='*?)*[a-z\\d]$\nInvalid token found: "{}"\n\n    Reformat a string by applying the following basic grammar and formatting rules:\n\n    - String cannot start or end with spaces\n    - The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n    - String cannot have multiple sequential spaces, empty lines or punctuation (except for "?", "!" and ".")\n    - Arithmetic operators (+, -, /, \\*, =) must have one, and only one space before and after themselves\n    - One, and only one space should follow a dot, a comma, an exclamation or a question mark\n    - Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and     after quotes (foo" bar"baz -> foo "bar" baz)\n    - Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and     after brackets ("foo(bar )baz" -> "foo (bar) baz")\n    - Percentage sign ("%") cannot be preceded by a space if there is a number before ("100 %" -> "100%")\n    - Saxon genitive is correct ("Dave\' s dog" -> "Dave\'s dog")\n\n    *Examples:*\n\n    >>> prettify(\' unprettified string ,, like this one,will be"prettified" .it\\\' s awesome! \')\n    >>> # -> \'Unprettified string, like this one, will be "prettified". It\'s awesome!\'\n\n    :param input_string: String to manipulate\n    :return: Prettified string.\n    \nInvalid input, only strings or integers are allowed'
    )
    assert (
        var_23
        == '*? ) * [a - z\\d]$\nInvalid token found: "{}"Reformat a string by applying the following basic grammar and formatting rules:\n- String cannot start or end with spaces\n- The first letter in the string and the ones after a dot, an exclamation or a question mark must be uppercase\n- String cannot have multiple sequential spaces, empty lines or punctuation (except for"?","!"and".")\n- Arithmetic operators ( + , - , / , \\ * , = ) must have one, and only one space before and after themselves\n- One, and only one space should follow a dot, a comma, an exclamation or a question mark\n- Text inside double quotes cannot start or end with spaces, but one, and only one space must come first and after quotes (foo"bar"baz - > foo"bar"baz)\n- Text inside round brackets cannot start or end with spaces, but one, and only one space must come first and after brackets ("foo (bar ) baz"->"foo (bar) baz")\n- Percentage sign (" % ") cannot be preceded by a space if there is a number before ("100%"->"100%")\n- Saxon genitive is correct ("Dave\'s dog"->"Dave\'s dog")\n*Examples: *\n>>> prettify (\' unprettified string, like this one, will be"prettified". It\\\' s awesome! \')>>> # -> \'Unprettified string, like this one, will be"prettified". It\'s awesome! \': param input_string: String to manipulate: return: Prettified string.\nInvalid input, only strings or integers are allowed'
    )


def test_41():
    var_42 = manipulation_.__RomanNumbers.encode(input_number=579)
    assert var_42 == "DLXXIX"


def test_42():
    var_37 = manipulation_.snake_case_to_camel(input_string="P_")
    assert var_37 == "P"


@pytest.mark.xfail(strict=True)
def test_43():
    manipulation_.roman_encode(input_number=4771)


def test_44():
    var_23 = manipulation_.prettify(
        input_string="\n    Checks if a string is a valid ip (either v4 or v6).\n\n    *Examples:*\n\n    >>> is_ip('255.200.100.75') # returns true\n    >>> is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') # returns true\n    >>> is_ip('1.2.3') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if an ip, false otherwise.\n    0..0\n    Check if a string is a valid email.\n\n    Reference: https://tools.ietf.org/html/rfc3696#section-3\n\n    *Examples:*\n\n    >>> is_email('my.email@the-provider.com') # returns true\n    >>> is_email('@gmail.com') # returns false\n\n    :param input_string: String to check.\n    :type input_string: str\n    :return: True if email, false otherwise.\n    "
    )
    assert (
        var_23
        == "Checks if a string is a valid ip (either v4 or v6). * Examples: *\n>>> is_ip ('255.200.100.75') # returns true\n>>> is_ip ('2001: db8: 85a3: 0000: 0000: 8a2e: 370: 7334') # returns true\n>>> is_ip ('1.2.3') # returns false: param input_string: String to check.: type input_string: str: return: True if an ip, false otherwise.\n0..0\nCheck if a string is a valid email.\nReference: https://tools.ietf.org/html/rfc3696#section-3 * Examples: *\n>>> is_email ('my.email@the-provider.com') # returns true\n>>> is_email ('@gmail.com') # returns false: param input_string: String to check.: type input_string: str: return: True if email, false otherwise."
    )
