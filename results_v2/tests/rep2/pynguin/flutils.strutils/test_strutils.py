#  This file was automatically generated using Pynguin.

import pytest
import sys
import flutils.strutils

strutils_ = sys.modules["flutils.strutils"]


def test_0():
    var_2 = strutils_.underscore_to_camel(text='|`8`"t')
    assert var_2 == '|`8`"t'
    var_72 = strutils_.as_escaped_unicode_literal(text=var_2)
    assert var_72 == "\\x7c\\x60\\x38\\x60\\x22\\x74"


@pytest.mark.xfail(strict=True)
def test_1():
    var_0 = "HHH"
    var_1 = strutils_.camel_to_underscore(text=var_0)
    assert var_1 == "hhh"
    var_2 = strutils_.as_escaped_utf8_literal(text=var_1)
    assert var_2 == "\\x68\\x68\\x68"
    var_21 = strutils_.as_escaped_unicode_literal(
        text="Convert the given ``text``  into a string of escaped Unicode\n    hexadecimal.\n\n    Args:\n         text (:obj:`str`): The string to convert.\n\n    :rtype:\n        :obj:`str`\n\n            A string with each character of the given ``text`` converted\n            into an escaped Python literal.\n\n    Example:\n        >>> from flutils.strutils import as_escaped_unicode_literal\n        >>> t = '1.★ 🛑'\n        >>> as_literal(t)\n        '\\\\x31\\\\x2e\\\\u2605\\\\x20\\\\U0001f6d1'\n    "
    )
    assert (
        var_21
        == "\\x43\\x6f\\x6e\\x76\\x65\\x72\\x74\\x20\\x74\\x68\\x65\\x20\\x67\\x69\\x76\\x65\\x6e\\x20\\x60\\x60\\x74\\x65\\x78\\x74\\x60\\x60\\x20\\x20\\x69\\x6e\\x74\\x6f\\x20\\x61\\x20\\x73\\x74\\x72\\x69\\x6e\\x67\\x20\\x6f\\x66\\x20\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x20\\x55\\x6e\\x69\\x63\\x6f\\x64\\x65\\x0a\\x20\\x20\\x20\\x20\\x68\\x65\\x78\\x61\\x64\\x65\\x63\\x69\\x6d\\x61\\x6c\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x41\\x72\\x67\\x73\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x74\\x65\\x78\\x74\\x20\\x28\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x73\\x74\\x72\\x60\\x29\\x3a\\x20\\x54\\x68\\x65\\x20\\x73\\x74\\x72\\x69\\x6e\\x67\\x20\\x74\\x6f\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x3a\\x72\\x74\\x79\\x70\\x65\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3a\\x6f\\x62\\x6a\\x3a\\x60\\x73\\x74\\x72\\x60\\x0a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x41\\x20\\x73\\x74\\x72\\x69\\x6e\\x67\\x20\\x77\\x69\\x74\\x68\\x20\\x65\\x61\\x63\\x68\\x20\\x63\\x68\\x61\\x72\\x61\\x63\\x74\\x65\\x72\\x20\\x6f\\x66\\x20\\x74\\x68\\x65\\x20\\x67\\x69\\x76\\x65\\x6e\\x20\\x60\\x60\\x74\\x65\\x78\\x74\\x60\\x60\\x20\\x63\\x6f\\x6e\\x76\\x65\\x72\\x74\\x65\\x64\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x69\\x6e\\x74\\x6f\\x20\\x61\\x6e\\x20\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x20\\x50\\x79\\x74\\x68\\x6f\\x6e\\x20\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x2e\\x0a\\x0a\\x20\\x20\\x20\\x20\\x45\\x78\\x61\\x6d\\x70\\x6c\\x65\\x3a\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x66\\x72\\x6f\\x6d\\x20\\x66\\x6c\\x75\\x74\\x69\\x6c\\x73\\x2e\\x73\\x74\\x72\\x75\\x74\\x69\\x6c\\x73\\x20\\x69\\x6d\\x70\\x6f\\x72\\x74\\x20\\x61\\x73\\x5f\\x65\\x73\\x63\\x61\\x70\\x65\\x64\\x5f\\x75\\x6e\\x69\\x63\\x6f\\x64\\x65\\x5f\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x74\\x20\\x3d\\x20\\x27\\x31\\x2e\\u2605\\x20\\U0001f6d1\\x27\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x3e\\x3e\\x3e\\x20\\x61\\x73\\x5f\\x6c\\x69\\x74\\x65\\x72\\x61\\x6c\\x28\\x74\\x29\\x0a\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x20\\x27\\x5c\\x5c\\x78\\x33\\x31\\x5c\\x5c\\x78\\x32\\x65\\x5c\\x5c\\x75\\x32\\x36\\x30\\x35\\x5c\\x5c\\x78\\x32\\x30\\x5c\\x5c\\x55\\x30\\x30\\x30\\x31\\x66\\x36\\x64\\x31\\x27\\x0a\\x20\\x20\\x20\\x20"
    )
    strutils_.underscore_to_camel(text=-361, lower_first=-3517.26)


@pytest.mark.xfail(strict=True)
def test_2():
    var_0 = "HHHH"
    var_1 = strutils_.camel_to_underscore(text=var_0)
    assert var_1 == "hhhh"
    var_2 = strutils_.as_escaped_utf8_literal(text=var_1)
    assert var_2 == "\\x68\\x68\\x68\\x68"
    var_3 = "AUA."
    var_4 = strutils_.as_escaped_utf8_literal(text=var_3)
    var_7 = strutils_.as_escaped_unicode_literal(text=var_2)
    assert (
        var_7
        == "\\x5c\\x78\\x36\\x38\\x5c\\x78\\x36\\x38\\x5c\\x78\\x36\\x38\\x5c\\x78\\x36\\x38"
    )
    var_8 = strutils_.underscore_to_camel(text=var_1)
    assert var_8 == "hhhh"
    var_9 = strutils_.convert_escaped_utf8_literal(text=var_0)
    assert var_9 == "HHHH"
    strutils_.as_escaped_unicode_literal(text=var_4)
    var_11 = "hYjth7jsApg-dH'M"
    strutils_.as_escaped_unicode_literal(text=var_11)
    var_13 = "zm;YZV/Q&_M@Dvb"
    var_14 = strutils_.camel_to_underscore(text=var_13)
    assert var_14 == "zm;yzv/q&_m@_dvb"
    var_15 = "Wy7"
    strutils_.as_escaped_utf8_literal(text=var_15)
    var_17 = strutils_.as_escaped_unicode_literal(text=var_4)
    var_18 = strutils_.convert_escaped_unicode_literal(text=var_17)
    assert var_18 == "\\x41\\x55\\x41\\x2e"
    var_19 = "{P?F\\"
    strutils_.convert_escaped_utf8_literal(text=var_19)


def test_3():
    var_0 = "'6/^}^]+F"
    var_1 = strutils_.convert_escaped_utf8_literal(text=var_0)
    assert var_1 == "'6/^}^]+F"


@pytest.mark.xfail(strict=True)
def test_4():
    var_34 = "chown The path: %r must NOT contain any glob patterns. %sa%s __attr_map__ contains an invalid item of: "
    var_35 = strutils_.underscore_to_camel(text=var_34)
    assert (
        var_35
        == "chown the path: %r must not contain any glob patterns. %sa%s AttrMap contains an invalid item of: "
    )
    strutils_.as_escaped_utf8_literal(text=b"k\xbc\xfb/lo\x15H\xad")


@pytest.mark.xfail(strict=True)
def test_5():
    var_2 = "R"
    var_3 = strutils_.convert_escaped_utf8_literal(text='PFH}\x0b!-D(ommiP-%9"G')
    assert var_3 == 'PFH}\x0b!-D(ommiP-%9"G'
    var_4 = strutils_.as_escaped_unicode_literal(text=var_3)
    assert (
        var_4
        == "\\x50\\x46\\x48\\x7d\\x0b\\x21\\x2d\\x44\\x28\\x6f\\x6d\\x6d\\x69\\x50\\x2d\\x25\\x39\\x22\\x47"
    )
    var_5 = strutils_.convert_escaped_unicode_literal(text=var_3)
    assert var_5 == 'PFH}\x0b!-D(ommiP-%9"G'
    var_6 = "loadermaintainer"
    strutils_.convert_escaped_utf8_literal(text=var_6)
    var_8 = strutils_.underscore_to_camel(text=var_6)
    assert var_8 == "loadermaintainer"
    var_9 = "encode-i__path__"
    var_10 = strutils_.convert_escaped_utf8_literal(text=var_9)
    strutils_.convert_escaped_utf8_literal(text=var_4)
    strutils_.as_escaped_unicode_literal(text={})
    var_13 = strutils_.as_escaped_unicode_literal(text=var_2)
    var_14 = strutils_.underscore_to_camel(text=var_13)
    var_15 = strutils_.convert_escaped_unicode_literal(text=var_10)
    var_16 = "=\nW v\\sxh"
    var_17 = strutils_.underscore_to_camel(text=var_16, lower_first=-938)
    assert var_17 == "=\nw v\\sxh"
    strutils_.as_escaped_unicode_literal(text=var_8)
    var_19 = "pre_num"
    var_20 = strutils_.camel_to_underscore(text=var_19)
    assert var_20 == "pre_num"
    strutils_.camel_to_underscore(text=var_14)
    strutils_.camel_to_underscore(text=var_2)
    var_24 = "S8XQ\nlq"
    var_25 = strutils_.as_escaped_utf8_literal(text=var_24)
    assert var_25 == "\\x53\\x38\\x58\\x51\\xa\\x6c\\x71"
    strutils_.convert_escaped_unicode_literal(text=var_17)
    strutils_.camel_to_underscore(text=var_13)
    strutils_.as_escaped_unicode_literal(text=var_15)
    strutils_.as_escaped_unicode_literal(text=var_13)
    strutils_.convert_escaped_unicode_literal(text=var_15)
    strutils_.camel_to_underscore(text=complex(-910.858, -980.702))
