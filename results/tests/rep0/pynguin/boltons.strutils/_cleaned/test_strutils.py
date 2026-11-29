#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.strutils

strutils_ = sys.modules["boltons.strutils"]
import re


def test_0():
    var_20 = strutils_.slugify(text="<Nnf8>K*ju;<i\rgAZ")
    assert var_20 == "nnf8_k_ju_i_gaz"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_1():
    var_0 = strutils_.ordinalize(number={-434})
    assert var_0 == "{-434}"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_2():
    strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_3():
    var_0 = strutils_.HTMLTextExtractor()
    assert var_0.strict is False
    assert var_0.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_0.handle_entityref(name=var_0)


def test_4():
    var_18 = strutils_.escape_shell_args(args=set(), sep=())
    assert var_18 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_5():
    var_35 = strutils_.MultiReplace(sub_map=set())
    assert isinstance(var_35, strutils_.MultiReplace)
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_6():
    var_35 = strutils_.html2text(html="<tr>")
    assert var_35 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_7():
    strutils_.gunzip_bytes(bytestring=[True, -236.91])


def test_8():
    var_61 = strutils_.ordinalize(number=741, ext_only=7944)
    assert var_61 == "st"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_9():
    var_13 = strutils_.is_ascii(text=b"J\xec\xc04m_\xb5\x90_\x8d\xbc\xb4\x86")
    assert var_13 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_10():
    strutils_.multi_replace(text=[False, "oJ-Kjw_y4CLmI?", True], sub_map=[80])


def test_11():
    var_82 = strutils_.camel2under(camel_string="=jG9Zzqp@rR")
    assert var_82 == "=j_g9_zzqp@r_r"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_12():
    strutils_.find_hashtags(string="b")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_13():
    with pytest.raises(ValueError):
        strutils_.is_ascii(
            text={
                "<td>": -1016.52,
                "Read up to the specified *amt*, seamlessly bridging across\n        files. Returns the appropriate type of string (bytes or text)\n        for the input, and returns an empty string when the files are\n        exhausted.\n        ": 3,
            }
        )


@pytest.mark.xfail(strict=True)
def test_14():
    strutils_.multi_replace(text=None, sub_map={"UTC": False, "IndexedSet": 1512.82})


def test_15():
    var_39 = strutils_.unwrap_text(text="2 d")
    assert var_39 == "2 d"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_16():
    var_4 = strutils_.html2text(html="Callpoint")
    assert var_4 == "Callpoint"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_17():
    with pytest.raises(ValueError):
        strutils_.escape_shell_args(args=strutils_.under2camel, style=b"\xf3\xb9b\x97")


def test_18():
    var_0 = strutils_.ordinalize(number=complex(1956.519681, 175.0), ext_only=None)
    assert var_0 == "(1956.519681+175j)"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_84 = strutils_.indent(text=var_0, margin=var_0)
    assert var_84 == "(1956.519681+175j)(1956.519681+175j)"


def test_19():
    var_11 = strutils_.bytes2human(nbytes=1)
    assert var_11 == "1B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_20():
    strutils_.gzip_bytes(bytestring=-1807.93, level="")


def test_21():
    var_33 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_35 = var_33.__missing__(key=3600)
    assert var_35 == 3600


def test_22():
    var_34 = strutils_.cardinalize(
        unit_noun="6,millennium,Return first element of *iterable* that evaluates to ``True``, else\n    return ``None`` or optional *default*. Similar to :func:`one`.\n\n    >>> first([0, False, None, [], (), 42])\n    42\n    >>> first([0, False, None, [], ()]) is None\n    True\n    >>> first([0, False, None, [], ()], default='ohai')\n    'ohai'\n    >>> import re\n    >>> m = first(re.match(regex, 'abc') for regex in ['b.*', 'a(.*)'])\n    >>> m.group(1)\n    'bc'\n\n    The optional *key* argument specifies a one-argument predicate function\n    like that used for *filter()*.  The *key* argument, if supplied, should be\n    in keyword form. For example, finding the first even number in an iterable:\n\n    >>> first([1, 1, 3, 4, 5], key=lambda x: x % 2 == 0)\n    4\n\n    Contributed by Hynek Schlawack, author of `the original standalone module`_.\n\n    .. _the original standalone module: https://github.com/hynek/first\n    ,1",
        count=-1459.7,
    )
    assert (
        var_34
        == "6,millennium,return first element of *iterable* that evaluates to ``true``, else\n    return ``none`` or optional *default*. similar to :func:`one`.\n\n    >>> first([0, false, none, [], (), 42])\n    42\n    >>> first([0, false, none, [], ()]) is none\n    true\n    >>> first([0, false, none, [], ()], default='ohai')\n    'ohai'\n    >>> import re\n    >>> m = first(re.match(regex, 'abc') for regex in ['b.*', 'a(.*)'])\n    >>> m.group(1)\n    'bc'\n\n    the optional *key* argument specifies a one-argument predicate function\n    like that used for *filter()*.  the *key* argument, if supplied, should be\n    in keyword form. for example, finding the first even number in an iterable:\n\n    >>> first([1, 1, 3, 4, 5], key=lambda x: x % 2 == 0)\n    4\n\n    contributed by hynek schlawack, author of `the original standalone module`_.\n\n    .. _the original standalone module: https://github.com/hynek/first\n    ,1s"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_23():
    var_72 = strutils_.args2sh(args=set())
    assert var_72 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_24():
    var_0 = strutils_.ordinalize(
        number=strutils_.unit_len, ext_only=lambda *args, **kwargs: [True, ""]
    )
    assert var_0 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_49 = strutils_.ordinalize(number=var_0)
    assert var_49 == ""


def test_25():
    var_11 = strutils_.under2camel(under_string="M92W=*bcJv\nn\\<O")
    assert var_11 == "M92w=*bcjv\nn\\<o"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_26():
    var_11 = strutils_.bytes2human(nbytes=3836)
    assert var_11 == "4K"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_27():
    strutils_.asciify(text=[3494.67])


@pytest.mark.xfail(strict=True)
def test_28():
    var_17 = strutils_.unwrap_text(
        text="dwarf:6,millennium,Return first element of *iterable* that evaluates to ``True``, else\n    return ``None`` or optional *default*. Similar to :func:`one`.\n\n    >>> first([0, False, None, [], (), 42])\n    42\n    >>> first([0, False, None, [], ()]) is None\n    True\n    >>> first([0, False, None, [], ()], default='ohai')\n    'ohai'\n    >>> import re\n    >>> m = first(re.match(regex, 'abc') for regex in ['b.*', 'a(.*)'])\n    >>> m.group(1)\n    'bc'\n\n    The optional *key* argument specifies a one-argument predicate function\n    like that used for *filter()*.  The *key* argument, if supplied, should be\n    in keyword form. For example, finding the first even number in an iterable:\n\n    >>> first([1, 1, 3, 4, 5], key=lambda x: x % 2 == 0)\n    4\n\n    Contributed by Hynek Schlawack, author of `the original standalone module`_.\n\n    .. _the original standalone module: https://github.com/hynek/first\n    ,1:mosquito"
    )
    assert (
        var_17
        == "dwarf:6,millennium,Return first element of *iterable* that evaluates to ``True``, else return ``None`` or optional *default*. Similar to :func:`one`.\n\n>>> first([0, False, None, [], (), 42]) 42 >>> first([0, False, None, [], ()]) is None True >>> first([0, False, None, [], ()], default='ohai') 'ohai' >>> import re >>> m = first(re.match(regex, 'abc') for regex in ['b.*', 'a(.*)']) >>> m.group(1) 'bc'\n\nThe optional *key* argument specifies a one-argument predicate function like that used for *filter()*.  The *key* argument, if supplied, should be in keyword form. For example, finding the first even number in an iterable:\n\n>>> first([1, 1, 3, 4, 5], key=lambda x: x % 2 == 0) 4\n\nContributed by Hynek Schlawack, author of `the original standalone module`_.\n\n.. _the original standalone module: https://github.com/hynek/first ,1:mosquito"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.Counter()


@pytest.mark.xfail(strict=True)
def test_29():
    strutils_.multi_replace(text={"could not parse url: %r": -2051.18}, sub_map="")


@pytest.mark.xfail(strict=True)
def test_30():
    var_0 = strutils_.HTMLTextExtractor()
    assert var_0.strict is False
    assert var_0.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_0.handle_charref(number=b"\x91P\x07")


def test_31():
    var_0 = strutils_.args2cmd(args="/OmtaJ\x0cNOSZcyG~%P")
    assert var_0 == "/ O m t a J \x0c N O S Z c y G ~ % P"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_32():
    strutils_.a10n(string={651, 1877})
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_33():
    var_3 = strutils_.is_uuid(obj=lambda *args, **kwargs: [], version="Oi0MB8YZ[vN")
    assert var_3 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_34():
    var_34 = strutils_.cardinalize(unit_noun=complex(913.0, 1063.814191), count=1)
    assert var_34 == (913 + 1063.814191j)
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_35():
    var_33 = 'x-+.u5@\x0chM/UJ\\"L'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_34 = strutils_.removeprefix(text=var_33, prefix=var_33)
    assert var_34 == ""


def test_36():
    var_35 = strutils_.a10n(string=b"\xcf\xd3\xbf\xbd\xb81\xc2\xc1")
    assert var_35 == "2076193"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_37():
    var_36 = strutils_.complement_int_list(range_string="6")
    assert var_36 == "0-5"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_38():
    var_71 = strutils_.format_int_list(int_list={})
    assert var_71 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_39():
    var_71 = strutils_.format_int_list(
        int_list=(False, False, 1389), delim_space=strutils_.a10n
    )
    assert var_71 == "0, 1389"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_40():
    var_35 = strutils_.a10n(string=b"\xcf\xd3\xbf\xbd\xb81\xc2\xc1")
    assert var_35 == "2076193"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.int_ranges_from_int_list(range_string=var_35)


def test_41():
    var_80 = strutils_.pluralize(word="KH#RM")
    assert var_80 == "KH#RMS"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_42():
    strutils_.multi_replace(text=1089, sub_map={})


def test_43():
    var_1 = strutils_.strip_ansi(text="KUD")
    assert var_1 == "KUD"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_44():
    var_19 = strutils_.ordinalize(number=1)
    assert var_19 == "1st"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_45():
    var_0 = strutils_.HTMLTextExtractor()
    assert var_0.strict is False
    assert var_0.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_0.handle_entityref(name={"pop on empty queue": var_0})


def test_46():
    var_83 = strutils_.args2sh(args={"A": -1250})
    assert var_83 == "A"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_47():
    var_43 = strutils_.args2cmd(args="Bl|xR;%}b\\f@uiuln-f")
    assert var_43 == "B l | x R ; % } b \\ f @ u i u l n - f"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_48():
    var_71 = strutils_.format_int_list(int_list=[True, False, True])
    assert var_71 == "0-1"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_74 = []
    var_75 = strutils_.slugify(text=var_74, ascii=False)
    assert var_75 == ""


def test_49():
    var_18 = strutils_.escape_shell_args(
        args={
            "Print exception up to 'limit' stack trace entries from 'tb' to 'file'.\n\n    This differs from print_tb() in the following ways: (1) if\n    traceback is not None, it prints a header \"Traceback (most recent\n    call last):\"; (2) it prints the exception type and value after the\n    stack trace; (3) if type is SyntaxError and value has the\n    appropriate format, it prints the line where the syntax error\n    occurred with a caret on the next line indicating the approximate\n    position of the error.\n    ": True,
            "JSONLIterator": 'lM_\x0cWO"rj{0Mal1',
        },
        sep=None,
    )
    assert (
        var_18
        == "\"Print exception up to 'limit' stack trace entries from 'tb' to 'file'.\n\n    This differs from print_tb() in the following ways: (1) if\n    traceback is not None, it prints a header \\\"Traceback (most recent\n    call last):\\\"; (2) it prints the exception type and value after the\n    stack trace; (3) if type is SyntaxError and value has the\n    appropriate format, it prints the line where the syntax error\n    occurred with a caret on the next line indicating the approximate\n    position of the error.\n    \" JSONLIterator"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_50():
    var_80 = strutils_.pluralize(word="overwrite_part")
    assert var_80 == "overwrite_parts"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_51():
    var_53 = strutils_.unit_len(sized_iterable=())
    assert var_53 == "No items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_52():
    var_1 = strutils_.strip_ansi(text=b"")
    assert var_1 == b""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_53():
    var_13 = strutils_.is_ascii(text="nIk!gi~W*kQ{.")
    assert var_13 is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_54():
    var_0 = strutils_.ordinalize(number=-248, ext_only=())
    assert var_0 == "-248th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.ordinalize(number=strutils_.a10n)
    strutils_.int_ranges_from_int_list(range_string=var_0)


def test_55():
    var_81 = strutils_.unit_len(
        sized_iterable={
            "</thead>": 472.25,
            "Does very basic splitting of a format string, returns a list of\n    strings. For full tokenization, see :func:`tokenize_format_str`.\n\n    ": 2259.09,
            "hostfqdn": True,
        }
    )
    assert var_81 == "3 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_56():
    strutils_.MultiReplace(sub_map={False, 2229.2795488453216})


def test_57():
    var_22 = strutils_.args2sh(args=("fsFt}O'NO+be\x0bTc51wu", False), sep=True)
    assert var_22 == "'fsFt}O'\"'\"'NO+be\x0bTc51wu' ''"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_28 = strutils_.asciify(text=var_22)
    assert var_28 == b"'fsFt}O'\"'\"'NO+be\x0bTc51wu' ''"
    var_27 = strutils_.format_int_list(int_list={})
    assert var_27 == ""


def test_58():
    var_20 = strutils_.slugify(text="$Dm", ascii=lambda *args, **kwargs: True)
    assert var_20 == b"dm"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_59():
    var_81 = strutils_.singularize(
        word="geoOdOThat\nIterate Over The Omd'S Keys In Insertion Order. By Default, Yields\n        Each Key Once, According To The Most Recent Insertion. Set\n        *Multi* To ``True`` To Get All Keys, Including Duplicates, In\n        Insertion Order.\n        Es"
    )
    assert (
        var_81
        == "geoodothat\niterate over the omd's keys in insertion order. by default, yields\n        each key once, according to the most recent insertion. set\n        *multi* to ``true`` to get all keys, including duplicates, in\n        insertion order.\n        e"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_60():
    var_81 = strutils_.singularize(word="UfcF'd}CP-sIp9=w;J")
    assert var_81 == "UfcF'd}CP-sIp9=w;J"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_61():
    var_61 = strutils_.ordinalize(
        number=strutils_.gunzip_bytes, ext_only=lambda *args, **kwargs: -1
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_71 = strutils_.cardinalize(unit_noun=var_61, count=var_61)
    assert var_71 == ""


def test_62():
    var_81 = strutils_.pluralize(
        word="that\nIterate over the OMD's keys in insertion order. By default, yields\n        each key once, according to the most recent insertion. Set\n        *multi* to ``True`` to get all keys, including duplicates, in\n        insertion order.\n        es"
    )
    assert (
        var_81
        == "that\niterate over the omd's keys in insertion order. by default, yields\n        each key once, according to the most recent insertion. set\n        *multi* to ``true`` to get all keys, including duplicates, in\n        insertion order.\n        es"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_63():
    var_0 = strutils_.ordinalize(number=[])
    assert var_0 == "[]"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_76 = strutils_.HTMLTextExtractor()
    assert var_76.strict is False
    assert var_76.convert_charrefs is True
    var_86 = strutils_.slugify(text=var_0)
    assert var_86 == "_"
    var_81 = strutils_.pluralize(
        word="that\nIterate over the OMD's keys in insertion order. By default, yields\n        each key once, according to the most recent insertion. Set\n        *multi* to ``True`` to get all keys, including duplicates, in\n        insertion order.\n        es"
    )
    assert (
        var_81
        == "that\niterate over the omd's keys in insertion order. by default, yields\n        each key once, according to the most recent insertion. set\n        *multi* to ``true`` to get all keys, including duplicates, in\n        insertion order.\n        es"
    )


@pytest.mark.xfail(strict=True)
def test_64():
    var_0 = strutils_.ordinalize(number=complex(1996.845, -1228.3344795))
    assert var_0 == "(1996.845-1228.3344795j)"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.DeaccenterDict()
    var_83 = "VzGK5jS"
    var_84 = "The ContextualTracebackInfo type is a :class:`TracebackInfo`\n    subtype that is used by :class:`ContextualExceptionInfo` and uses\n    the :class:`ContextualCallpoint` as its frame-representing\n    primitive.\n    "
    var_85 = strutils_.removeprefix(text=var_83, prefix=var_84)
    assert var_85 == "VzGK5jS"
    strutils_.under2camel(under_string=True)


def test_65():
    var_61 = strutils_.ordinalize(
        number={'{e{["', ";+#9v*=P715n\t8Nkgim"}, ext_only=hash
    )
    assert var_61 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_71 = strutils_.singularize(word=var_61)
    var_72 = strutils_.camel2under(camel_string=var_71)
    assert var_72 == ""


def test_66():
    var_71 = strutils_.format_int_list(
        int_list=[], delim_space=complex(-2907.096, 3039.1)
    )
    assert var_71 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_67():
    var_71 = strutils_.format_int_list(
        int_list=[], delim_space=complex(-2907.096, 3039.1)
    )
    assert var_71 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_72 = strutils_.HTMLTextExtractor()
    assert var_72.strict is False
    assert var_72.convert_charrefs is True
    var_72.handle_data(d=None)
    assert var_72.result == [None]
    var_75 = strutils_.under2camel(under_string=var_71)
    assert var_75 == "_"


def test_68():
    var_20 = strutils_.slugify(text="authority(1084.51351-876.5j)!", lower=None)
    assert var_20 == "authority_1084_51351_876_5j"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_23 = strutils_.html2text(html="1}xpi$r]")
    assert var_23 == "1}xpi$r]"


def test_69():
    var_19 = ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.int_ranges_from_int_list(range_string=var_19)


def test_70():
    var_36 = strutils_.complement_int_list(range_string="")
    assert var_36 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_71():
    var_11 = strutils_.bytes2human(nbytes=1)
    assert var_11 == "1B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.indent(text="\x0c%@/(;?G=%@_=)", margin=(-1, var_11))


def test_72():
    var_19 = strutils_.ordinalize(number=-413)
    assert var_19 == "-413th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_73():
    var_80 = strutils_.pluralize(word="\\")
    assert var_80 == "\\s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_81 = strutils_.camel2under(camel_string="=jG9Zzqp@rR")
    assert var_81 == "=j_g9_zzqp@r_r"
    var_82 = strutils_.cardinalize(unit_noun=var_80, count=complex(-1116.53, 1284.93))
    assert var_82 == "\\ses"
    var_83 = strutils_.ordinalize(number=var_80)
    assert var_83 == "\\s"


@pytest.mark.xfail(strict=True)
def test_74():
    strutils_.unwrap_text(text=b"", ending=strutils_.asciify)


def test_75():
    var_71 = strutils_.format_int_list(int_list=[True, False, True])
    assert var_71 == "0-1"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_76():
    var_34 = strutils_.cardinalize(unit_noun="Wk", count={488.87, False, False})
    assert var_34 == "Wks"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_77():
    var_80 = strutils_.pluralize(word="\\")
    assert var_80 == "\\s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_83 = strutils_.singularize(word=var_80)
    assert var_83 == "\\"


@pytest.mark.xfail(strict=True)
def test_78():
    strutils_.format_int_list(
        int_list=b"\xf2\x9f\x16\x8f\x8e\xcbx\xa2\xe8]\xbe#-", delim=float
    )


@pytest.mark.xfail(strict=True)
def test_79():
    var_11 = strutils_.bytes2human(nbytes=3836)
    assert var_11 == "4K"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.multi_replace(text=var_11, sub_map=())


@pytest.mark.xfail(strict=True)
def test_80():
    var_77 = strutils_.HTMLTextExtractor()
    assert var_77.strict is False
    assert var_77.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_77.handle_charref(number="X")


def test_81():
    var_80 = strutils_.pluralize(word="=O=Ztma3_L[zo")
    assert var_80 == "=o=ztma3_l[zos"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_83 = strutils_.singularize(word=var_80)
    assert var_83 == "=o=ztma3_l[zo"


@pytest.mark.xfail(strict=True)
def test_82():
    strutils_.escape_shell_args(args={'yIF*t"{>5\x0by\t*V`=', True, -1051.69})


def test_83():
    var_33 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_35 = var_33.__missing__(key=3600)
    var_36 = var_33.__missing__(key=var_35)
    assert var_36 == 3600


@pytest.mark.xfail(strict=True)
def test_84():
    var_47 = strutils_.cardinalize(unit_noun="thesis", count=None)
    assert var_47 == "theses"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_53 = strutils_.pluralize(word=var_47)
    assert var_53 == "theses"
    var_54 = strutils_.DeaccenterDict()
    var_54.__missing__(key=None)


def test_85():
    var_47 = strutils_.cardinalize(unit_noun="thesis", count=None)
    assert var_47 == "theses"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_86():
    var_0 = strutils_.ordinalize(number="w-(04s0uC\ru")
    assert var_0 == "w-(04s0uC\ru"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_75 = "x:errata:\\:The ``BarrelList`` is a :class:`list` subtype backed by many\n    dynamically-scaled sublists, to provide better scaling and random\n    insertion/deletion characteristics. It is a subtype of the builtin\n    :class:`list` and has an identical API, supporting indexing,\n    slicing, sorting, etc. If application requirements call for\n    something more performant, consider the `blist module available on\n    PyPI`_.\n\n    The name comes by way of Kurt Rose, who said it reminded him of\n    barrel shifters. Not sure how, but it's BList-like, so the name\n    stuck. BList is of course a reference to `B-trees`_.\n\n    Args:\n        iterable: An optional iterable of initial values for the list.\n\n    >>> blist = BList(range(100000))\n    >>> blist.pop(50000)\n    50000\n    >>> len(blist)\n    99999\n    >>> len(blist.lists)  # how many underlying lists\n    8\n    >>> slice_idx = blist.lists[0][-1]\n    >>> blist[slice_idx:slice_idx + 2]\n    BarrelList([11637, 11638])\n\n    Slicing is supported and works just fine across list borders,\n    returning another instance of the BarrelList.\n\n    .. _blist module available on PyPI: https://pypi.python.org/pypi/blist\n    .. _B-trees: https://en.wikipedia.org/wiki/B-tree\n\n    "
    var_85 = strutils_.HTMLTextExtractor()
    assert var_85.strict is False
    assert var_85.convert_charrefs is True
    var_85.handle_charref(number=var_75)


def test_87():
    var_1 = strutils_.strip_ansi(text=b"")
    assert var_1 == b""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_66 = strutils_.escape_shell_args(args=["A'<*:%;,]\\^yK+"], style=0.0)
    assert var_66 == "A'<*:%;,]\\^yK+"


def test_88():
    var_36 = strutils_.complement_int_list(range_string="")
    assert var_36 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_39 = strutils_.complement_int_list(range_string=var_36, range_end=True)
    assert var_39 == "0"
