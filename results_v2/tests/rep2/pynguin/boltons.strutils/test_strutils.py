#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.strutils

strutils_ = sys.modules["boltons.strutils"]
import re


def test_0():
    strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_1():
    strutils_.asciify(text=b"\xf3\xfc^\x03\x06\x9f")


def test_2():
    var_5 = strutils_.is_ascii(text=b"\xb4O\x8fRK2\x9b\xe3\x02U\xcf\xe9\xa1|O")
    assert var_5 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_3():
    var_55 = strutils_.MultiReplace(sub_map=["M*)BqM;\nf98[M*)BQM;\nF98"])
    assert var_55.group_map == {"group0": "*"}
    assert var_55.combined_pattern == re.compile("(?P<group0>M)")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_4():
    var_55 = strutils_.MultiReplace(
        sub_map={
            '\x0c&"Ob;xG{J*': 2159.72,
            "Add an iterable of values underneath a specific key, preserving\n        any values already under that key.\n\n        >>> omd = OrderedMultiDict([('a', -1)])\n        >>> omd.addlist('a', range(3))\n        >>> omd\n        OrderedMultiDict([('a', -1), ('a', 0), ('a', 1), ('a', 2)])\n\n        Called ``addlist`` for consistency with :meth:`getlist`, but\n        tuples and other sequences and iterables work.\n        ": True,
            'A **bounded** dict-like Mapping from keys to counts. The\n    ThresholdCounter automatically compacts after every (1 /\n    *threshold*) additions, maintaining exact counts for any keys\n    whose count represents at least a *threshold* ratio of the total\n    data. In other words, if a particular key is not present in the\n    ThresholdCounter, its count represents less than *threshold* of\n    the total data.\n\n    >>> tc = ThresholdCounter(threshold=0.1)\n    >>> tc.add(1)\n    >>> tc.items()\n    [(1, 1)]\n    >>> tc.update([2] * 10)\n    >>> tc.get(1)\n    0\n    >>> tc.add(5)\n    >>> 5 in tc\n    True\n    >>> len(list(tc.elements()))\n    11\n\n    As you can see above, the API is kept similar to\n    :class:`collections.Counter`. The most notable feature omissions\n    being that counted items cannot be set directly, uncounted, or\n    removed, as this would disrupt the math.\n\n    Use the ThresholdCounter when you need best-effort long-lived\n    counts for dynamically-keyed data. Without a bounded datastructure\n    such as this one, the dynamic keys often represent a memory leak\n    and can impact application reliability. The ThresholdCounter\'s\n    item replacement strategy is fully deterministic and can be\n    thought of as *Amortized Least Relevant*. The absolute upper bound\n    of keys it will store is *(2/threshold)*, but realistically\n    *(1/threshold)* is expected for uniformly random datastreams, and\n    one or two orders of magnitude better for real-world data.\n\n    This algorithm is an implementation of the Lossy Counting\n    algorithm described in "Approximate Frequency Counts over Data\n    Streams" by Manku & Motwani. Hat tip to Kurt Rose for discovery\n    and initial implementation.\n\n    ': 800.01,
        }
    )
    assert var_55.group_map == {"group0": 2159.72, "group1": True, "group2": 800.01}
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_5():
    var_36 = strutils_.unit_len(sized_iterable=b"\xf6\xf6z1\x9f\xd9\x7f")
    assert var_36 == "7 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_39 = strutils_.unwrap_text(text=var_36)
    assert var_39 == "7 items"
    strutils_.complement_int_list(
        range_string=var_36, range_start=-89, range_end=(), delim=var_39
    )


@pytest.mark.xfail(strict=True)
def test_6():
    strutils_.indent(text="ndbulae", margin=[], key=strutils_.unwrap_text)


def test_7():
    var_5 = strutils_.removeprefix(text=":/", prefix="")
    assert var_5 == ":/"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_7 = strutils_.bytes2human(nbytes=199)
    assert var_7 == "199B"


@pytest.mark.xfail(strict=True)
def test_8():
    strutils_.find_hashtags(string={})


def test_9():
    var_1 = strutils_.HTMLTextExtractor()
    assert var_1.strict is False
    assert var_1.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_10():
    with pytest.raises(ValueError):
        strutils_.is_ascii(text=False)


def test_11():
    var_33 = strutils_.strip_ansi(text="g=%/^QxFaAe")
    assert var_33 == "g=%/^QxFaAe"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_12():
    var_38 = strutils_.args2cmd(args=set())
    assert var_38 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_13():
    var_5 = strutils_.removeprefix(text="criteria", prefix="? ")
    assert var_5 == "criteria"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_14():
    var_41 = strutils_.slugify(text="esfs,.s^O3\x0c\x0c]\x0cIG", ascii=[False, False])
    assert var_41 == b"esfs_s_o3_ig"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_15():
    var_38 = strutils_.args2cmd(args=set())
    assert var_38 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_41 = strutils_.HTMLTextExtractor()
    assert var_41.strict is False
    assert var_41.convert_charrefs is True
    var_42 = str
    var_41.handle_data(d=var_42)
    assert len(var_41.result) == 1
    var_40 = strutils_.MultiReplace(sub_map=var_38)
    assert var_40.combined_pattern == re.compile("")


def test_16():
    strutils_.ordinalize(number=strutils_.cardinalize)
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_17():
    strutils_.gzip_bytes(bytestring={})


def test_18():
    var_3 = strutils_.is_uuid(
        obj={
            "skewness": "O9_C@rVoFPvc-`EXE\x0cq",
            "Create a Callpoint from the traceback of the current\n        exception. Main difference with :meth:`from_frame` is that\n        ``lineno`` and ``lasti`` come from the traceback, which is to\n        say the line that failed in the try block, not the line\n        currently being executed (in the except block).\n        ": -1,
            "exceptions": 1575.8200000000002,
        }
    )
    assert var_3 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_19():
    var_5 = strutils_.is_ascii(text=b"\xb4O\x8fRK2\x9b\xe3\x02U\xcf\xe9\xa1|O")
    assert var_5 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_7 = strutils_.format_int_list(int_list={}, delim_space=1397)
    assert var_7 == ""
    var_12 = strutils_.HTMLTextExtractor()
    assert var_12.strict is False
    assert var_12.convert_charrefs is True
    var_13 = var_12.get_text()
    assert var_13 == ""


@pytest.mark.xfail(strict=True)
def test_20():
    var_42 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_43 = var_42.__missing__(key=True)
    assert var_43 is True
    strutils_.html2text(html=2.0)


def test_21():
    var_43 = strutils_.multi_replace(
        text="n-OLZo.", sub_map={"mosquito": -2210, "args2cmd": "nebuaewnebtlae"}
    )
    assert var_43 == "n-OLZo."
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_22():
    var_7 = strutils_.ordinalize(number=None, ext_only=-1659.57)
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_31 = strutils_.camel2under(camel_string=var_7)
    assert var_31 == ""
    strutils_.unwrap_text(text=var_31, ending=None)


def test_23():
    var_3 = strutils_.args2sh(args=())
    assert var_3 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_24():
    var_5 = strutils_.format_int_list(
        int_list=b"1\xa4\x85\xe0.\x85\x19\xb6\x1a\xe1\xa9\x90Jd"
    )
    assert var_5 == "25-26,46,49,74,100,133,144,164,169,182,224-225"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_25():
    strutils_.int_ranges_from_int_list(range_string="\n")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_26():
    var_36 = strutils_.unit_len(sized_iterable=b"\x9aT\x04+\xc1\xeb\x0f")
    assert var_36 == "7 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_27():
    var_1 = strutils_.HTMLTextExtractor()
    assert var_1.strict is False
    assert var_1.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_61 = strutils_.a10n(string=b"\x89O\xe7\xc2l\xf6_\xf0\xcb\x85")
    assert var_61 == "1378133"


def test_28():
    "n."
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_69 = strutils_.pluralize(word="tun!a\\.5sY?,L")
    assert var_69 == "tun!a\\.5sy?,ls"
    var_74 = strutils_.HTMLTextExtractor()
    assert var_74.strict is False
    assert var_74.convert_charrefs is True
    var_74.handle_entityref(name=var_69)
    assert var_74.result == ["&tun!a\\.5sy?,ls;"]
    var_79 = strutils_.args2cmd(args=var_69, sep=-506.95)
    assert var_79 == "t u n ! a \\ . 5 s y ? , l s"


def test_29():
    var_33 = strutils_.ordinalize(number=hash, ext_only={True})
    assert var_33 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_30():
    strutils_.gunzip_bytes(bytestring={})


def test_31():
    strutils_.a10n(string={-887.31, ""})
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_32():
    var_33 = strutils_.under2camel(under_string="(\r8hSvs6)Z9qm_")
    assert var_33 == "(\r8hsvs6)z9qm_"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_35 = lambda *args, **kwargs: "yziEDSm\x0bu3>BYYcAzik"
    strutils_.iter_splitlines(text=var_35)


def test_33():
    with pytest.raises(ValueError):
        strutils_.escape_shell_args(
            args=0, style="encountered compound format arg: %rtableauxcmd"
        )


def test_34():
    var_41 = strutils_.escape_shell_args(args="", style=0)
    assert var_41 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_35():
    var_7 = strutils_.bytes2human(nbytes=199)
    assert var_7 == "199B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_36():
    var_7 = strutils_.ordinalize(number=None, ext_only=-1659.57)
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_31 = strutils_.camel2under(camel_string=var_7)
    assert var_31 == ""
    var_32 = strutils_.singularize(word=var_31)
    assert var_32 == ""
    var_33 = strutils_.is_uuid(obj=3)
    assert var_33 is False
    var_38 = list
    var_39 = strutils_.DeaccenterDict()
    var_39.__missing__(key=var_38)


def test_37():
    var_36 = strutils_.unit_len(
        sized_iterable={
            "Returns a copy of the :class:`OrderedMultiDict` with the same keys\n        in the same order as the original OMD, but the values within\n        each keyspace have been sorted according to *key* and\n        *reverse*.\n\n        Args:\n            key (callable): A single-argument callable to determine\n              the sort key of each element. The callable should expect\n              an **item** (key-value pair tuple).\n            reverse (bool): Set to ``True`` to reverse the ordering.\n\n        >>> omd = OrderedMultiDict()\n        >>> omd.addlist('even', [6, 2])\n        >>> omd.addlist('odd', [1, 5])\n        >>> omd.add('even', 4)\n        >>> omd.add('odd', 3)\n        >>> somd = omd.sortedvalues()\n        >>> somd.getlist('even')\n        [2, 4, 6]\n        >>> somd.keys(multi=True) == omd.keys(multi=True)\n        True\n        >>> omd == somd\n        False\n        >>> somd\n        OrderedMultiDict([('even', 2), ('even', 4), ('odd', 1), ('odd', 3), ('even', 6), ('odd', 5)])\n\n        As demonstrated above, contents and key order are\n        retained. Only value order changes.\n        ": 6
        }
    )
    assert var_36 == "1 item"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_38():
    var_5 = strutils_.is_ascii(text="qFb6^Fb2\x0chn~cFef$")
    assert var_5 is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_39():
    var_48 = strutils_.ordinalize(number=b"\xcd\xe5B\\K\xfc\xc2>", ext_only=set())
    assert var_48 == "b'\\xcd\\xe5B\\\\K\\xfc\\xc2>'"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_52 = strutils_.indent(text=var_48, margin=var_48)
    assert var_52 == "b'\\xcd\\xe5B\\\\K\\xfc\\xc2>'b'\\xcd\\xe5B\\\\K\\xfc\\xc2>'"


def test_40():
    var_42 = strutils_.pluralize(word='\x0c&"Ob;xG{J*')
    assert var_42 == '&"ob;xg{j*s'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_41():
    var_38 = strutils_.args2cmd(args=[])
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_41 = strutils_.HTMLTextExtractor()
    assert var_41.strict is False
    assert var_41.convert_charrefs is True
    var_44 = var_41.get_text()
    assert var_44 == ""
    var_46 = strutils_.ordinalize(number=var_38)
    assert var_46 == ""
    var_47 = strutils_.ordinalize(number=var_46, ext_only=var_41)
    assert var_47 == ""


def test_42():
    var_6 = strutils_.slugify(text=None)
    assert var_6 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_43():
    var_42 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_43 = var_42.__missing__(key=True)
    assert var_43 is True


@pytest.mark.xfail(strict=True)
def test_44():
    var_42 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_42.__missing__(key=5451.71)


def test_45():
    var_41 = strutils_.escape_shell_args(args="ayG{esO ")
    assert var_41 == 'a y G { e s O " "'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_46():
    var_5 = strutils_.is_ascii(text=b"\xb4O\x8fRK2\x9b\xe3\x02U\xcf\xe9\xa1|O")
    assert var_5 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_7 = strutils_.format_int_list(int_list={}, delim_space=1397)
    assert var_7 == ""


def test_47():
    var_7 = strutils_.ordinalize(number=1272, ext_only={})
    assert var_7 == "1272nd"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_48():
    var_0 = "\x0b]{=6qUc\x0boHm&P]"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_1 = strutils_.removeprefix(text=var_0, prefix=var_0)
    assert var_1 == ""
    strutils_.unwrap_text(text=var_0, ending=complex(-1163.0, -4959.0812712))


def test_49():
    var_43 = strutils_.singularize(word="s")
    assert var_43 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_50():
    var_7 = strutils_.bytes2human(nbytes=-1937.43)
    assert var_7 == "-2K"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_51():
    var_44 = strutils_.singularize(word='gY?O\x0b\t"Q(cm@&u6@)~')
    assert var_44 == 'gY?O\x0b\t"Q(cm@&u6@)~'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_52():
    var_3 = strutils_.args2sh(
        args={
            'The ContextualTracebackInfo type is a :class:`TracebackInfo`\n    subtype that uses the :class:`ContextualCallpoint` as its\n    frame-representing primitive.\n\n    It carries with it most of the exception information required to\n    recreate the widely recognizable "500" page for debugging Django\n    applications.\n    ': 3600.0
        }
    )
    assert (
        var_3
        == "'The ContextualTracebackInfo type is a :class:`TracebackInfo`\n    subtype that uses the :class:`ContextualCallpoint` as its\n    frame-representing primitive.\n\n    It carries with it most of the exception information required to\n    recreate the widely recognizable \"500\" page for debugging Django\n    applications.\n    '"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_53():
    var_5 = strutils_.is_ascii(text=b"\xb4O\x8fRK2\x9b\xe3\x02U\xcf\xe9\xa1|O")
    assert var_5 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_6 = strutils_.args2sh(args={False}, sep=var_5)
    assert var_6 == "''"


@pytest.mark.xfail(strict=True)
def test_54():
    var_42 = strutils_.pluralize(word='\x0c&"Ob;xG{J*')
    assert var_42 == '&"ob;xg{j*s'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.int_ranges_from_int_list(range_string=var_42)


@pytest.mark.xfail(strict=True)
def test_55():
    var_42 = strutils_.pluralize(word="HD=n3\rh%^s6y61O")
    assert var_42 == "hd=n3\rh%^s6y61os"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_43 = strutils_.singularize(word=var_42)
    assert var_43 == "hd=n3\rh%^s6y61o"
    var_45 = strutils_.HTMLTextExtractor()
    assert var_45.strict is False
    assert var_45.convert_charrefs is True
    var_45.handle_entityref(
        name={
            "gzip_bytes": 1575.8200000000002,
            " .. remap stack size now:": True,
            "module_name": True,
        }
    )


def test_56():
    var_3 = strutils_.args2sh(args="s5B&~-t\n+6qDo")
    assert var_3 == "s 5 B '&' '~' - t '\n' + 6 q D o"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_10 = strutils_.HTMLTextExtractor()
    assert var_10.strict is False
    assert var_10.convert_charrefs is True


def test_57():
    var_41 = strutils_.slugify(text="-", lower=False, ascii=strutils_.camel2under)
    assert var_41 == b"_"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_58():
    var_7 = strutils_.ordinalize(number=711)
    assert var_7 == "711th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_59():
    var_7 = strutils_.HTMLTextExtractor()
    assert var_7.strict is False
    assert var_7.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_7.handle_charref(number=b" \xa7\xece{\x8ab\xff\x87\xf6l\xdb2")


def test_60():
    var_33 = strutils_.strip_ansi(text=b"w<\t")
    assert var_33 == b"w<\t"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_61():
    var_43 = strutils_.singularize(word="s")
    assert var_43 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_58 = strutils_.complement_int_list(range_string=var_43)
    assert var_58 == ""


@pytest.mark.xfail(strict=True)
def test_62():
    var_43 = strutils_.format_int_list(
        int_list=b"n\nw\xeb\xb4bt\xed_\xc9~\x83\xb0\xec="
    )
    assert var_43 == "10,61,95,98,110,116,119,126,131,176,180,201,235-237"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.asciify(text=None)


@pytest.mark.xfail(strict=True)
def test_63():
    var_33 = strutils_.ordinalize(number=(True, -391))
    assert var_33 == "(True, -391)"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_36 = strutils_.unit_len(
        sized_iterable={
            "Returns a copy of the :class:`OrderedMultiDict` with the same keys\n        in the same order as the original OMD, but the values within\n        each keyspace have been sorted according to *key* and\n        *reverse*.\n\n        Args:\n            key (callable): A single-argument callable to determine\n              the sort key of each element. The callable should expect\n              an **item** (key-value pair tuple).\n            reverse (bool): Set to ``True`` to reverse the ordering.\n\n        >>> omd = OrderedMultiDict()\n        >>> omd.addlist('even', [6, 2])\n        >>> omd.addlist('odd', [1, 5])\n        >>> omd.add('even', 4)\n        >>> omd.add('odd', 3)\n        >>> somd = omd.sortedvalues()\n        >>> somd.getlist('even')\n        [2, 4, 6]\n        >>> somd.keys(multi=True) == omd.keys(multi=True)\n        True\n        >>> omd == somd\n        False\n        >>> somd\n        OrderedMultiDict([('even', 2), ('even', 4), ('odd', 1), ('odd', 3), ('even', 6), ('odd', 5)])\n\n        As demonstrated above, contents and key order are\n        retained. Only value order changes.\n        ": 6
        }
    )
    assert var_36 == "1 item"
    strutils_.parse_int_list(range_string=var_36, range_delim=var_36)


def test_64():
    var_42 = strutils_.iter_splitlines(text="QX\rJ")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_53 = next(var_42)
    assert var_53 == "QX"


def test_65():
    var_41 = strutils_.escape_shell_args(args="9--LtH#Z3&[.&f\x0c")
    assert var_41 == "9 - - L t H # Z 3 & [ . & f \x0c"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_42 = strutils_.iter_splitlines(text=var_41)
    var_44 = next(var_42)
    assert var_44 == "9 - - L t H # Z 3 & [ . & f "
    var_52 = next(var_42)
    assert var_52 == ""


def test_66():
    var_36 = strutils_.unit_len(sized_iterable={})
    assert var_36 == "No items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_67():
    var_79 = strutils_.pluralize(word="/?5TA(S\\")
    assert var_79 == "/?5TA(S\\S"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_68():
    var_48 = strutils_.ordinalize(number=None, ext_only=None)
    assert var_48 == "None"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_52 = strutils_.multi_replace(text=var_48, sub_map=(var_48,))
    assert var_52 == "oone"


def test_69():
    var_42 = strutils_.pluralize(word="4(X1w9c+==Ts\n")
    assert var_42 == "4(x1w9c+==tses"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_70():
    var_48 = strutils_.ordinalize(number=1)
    assert var_48 == "1st"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_71():
    var_41 = strutils_.escape_shell_args(
        args='u0        Indicates how much data is in the tails of the distribution. The\n        result is always positive, with the normal "bell-curve"\n        distribution having a kurtosis of 3.\n\n        http://en.wikipedia.org/wiki/Kurtosis\n\n        See the module docstring for more about statistical moments.\n\n        >>> kurtosis(range(9))\n        1.99125\n\n        With a kurtosis of 1.99125, [0, 1, 2, 3, 4, 5, 6, 7, 8] is more\n        centrally distributed than the normal curve.\n        ',
        sep=(),
        style=False,
    )
    assert (
        var_41
        == 'u 0 " " " " " " " " " " " " " " " " I n d i c a t e s " " h o w " " m u c h " " d a t a " " i s " " i n " " t h e " " t a i l s " " o f " " t h e " " d i s t r i b u t i o n . " " T h e \n " " " " " " " " " " " " " " " " r e s u l t " " i s " " a l w a y s " " p o s i t i v e , " " w i t h " " t h e " " n o r m a l " " \\" b e l l - c u r v e \\" \n " " " " " " " " " " " " " " " " d i s t r i b u t i o n " " h a v i n g " " a " " k u r t o s i s " " o f " " 3 . \n \n " " " " " " " " " " " " " " " " h t t p : / / e n . w i k i p e d i a . o r g / w i k i / K u r t o s i s \n \n " " " " " " " " " " " " " " " " S e e " " t h e " " m o d u l e " " d o c s t r i n g " " f o r " " m o r e " " a b o u t " " s t a t i s t i c a l " " m o m e n t s . \n \n " " " " " " " " " " " " " " " " > > > " " k u r t o s i s ( r a n g e ( 9 ) ) \n " " " " " " " " " " " " " " " " 1 . 9 9 1 2 5 \n \n " " " " " " " " " " " " " " " " W i t h " " a " " k u r t o s i s " " o f " " 1 . 9 9 1 2 5 , " " [ 0 , " " 1 , " " 2 , " " 3 , " " 4 , " " 5 , " " 6 , " " 7 , " " 8 ] " " i s " " m o r e \n " " " " " " " " " " " " " " " " c e n t r a l l y " " d i s t r i b u t e d " " t h a n " " t h e " " n o r m a l " " c u r v e . \n " " " " " " " " " " " " " " " "'
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_72():
    var_42 = strutils_.pluralize(word='\x0c&"Ob;xG{J*')
    assert var_42 == '&"ob;xg{j*s'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_61 = strutils_.format_int_list(
        int_list=b"\xd1\xb4\xbdL\xc6\xdf8'D\x87\n\xbca\xaf", range_delim=var_42
    )
    assert var_61 == '10,39,56,68,76,97,135,175,180,188&"ob;xg{j*s189,198,209,223'


@pytest.mark.xfail(strict=True)
def test_73():
    var_42 = ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_60 = strutils_.pluralize(word=var_42)
    assert var_60 == ""
    strutils_.slugify(text=True)


def test_74():
    var_36 = strutils_.unit_len(sized_iterable="", unit_noun='{54S&Ex"R{7')
    assert var_36 == 'No {54S&Ex"R{7S'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_75():
    var_41 = strutils_.escape_shell_args(args="y\\lLuL~.eR@")
    assert var_41 == "y \\ l L u L ~ . e R @"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_76():
    var_28 = strutils_.iter_splitlines(text="nf\x0b77C")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_38 = strutils_.MultiReplace(sub_map=var_28)
    assert var_38.group_map == {"group0": "f", "group1": "7"}
    assert var_38.combined_pattern == re.compile("(?P<group0>n)|(?P<group1>7)")


@pytest.mark.xfail(strict=True)
def test_77():
    var_43 = strutils_.singularize(word="neurosis")
    assert var_43 == "neurosis"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.camel2under(camel_string=None)


def test_78():
    var_42 = strutils_.pluralize(word="_calc_=k")
    assert var_42 == "_calc_=ks"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_64 = strutils_.unit_len(sized_iterable=var_42, unit_noun=var_42)
    assert var_64 == "9 _calc_=kses"
    var_65 = strutils_.singularize(word=var_64)
    assert var_65 == "9 _calc_=ks"


@pytest.mark.xfail(strict=True)
def test_79():
    var_42 = strutils_.pluralize(
        word="Add an iterable of values underneath a specific key, preserving\n        any values already under that key.\n\n        >>> omd = OrderedMultiDict([('a', -1)])\n        >>> omd.addlist('a', range(3))\n        >>> omd\n        OrderedMultiDict([('a', -1), ('a', 0), ('a', 1), ('a', 2)])\n\n        Called ``addlist`` for consistency with :meth:`getlist`, but\n        tuples and other sequences and iterables work.\n        "
    )
    assert (
        var_42
        == "add an iterable of values underneath a specific key, preserving\n        any values already under that key.\n\n        >>> omd = orderedmultidict([('a', -1)])\n        >>> omd.addlist('a', range(3))\n        >>> omd\n        orderedmultidict([('a', -1), ('a', 0), ('a', 1), ('a', 2)])\n\n        called ``addlist`` for consistency with :meth:`getlist`, but\n        tuples and other sequences and iterables work.s"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.indent(text=var_42, margin=var_42, newline=2787)


@pytest.mark.xfail(strict=True)
def test_80():
    var_49 = strutils_.is_uuid(
        obj=lambda *args, **kwargs: "get_format_argsStrips values from the beginning of an iterable. Stripped items will\n    match the value of the argument strip_value. Functionality is analogous\n    to that of the method str.lstrip. Returns a generator.\n\n    >>> list(lstrip_iter(['Foo', 'Bar', 'Bam'], 'Foo'))\n    ['Bar', 'Bam']\n\n    ,",
        version=(False,),
    )
    assert var_49 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_51 = strutils_.format_int_list(
        int_list=b"\xca\xd3k\xa6\xcb\xe3\x95g<g\x9a\xd3\x8c[I\xd2\xe8Z"
    )
    assert var_51 == "60,73,90-91,103,107,140,149,154,166,202-203,210-211,227,232"
    strutils_.pluralize(word=var_49)


def test_81():
    var_42 = strutils_.pluralize(word="_calc_=ks")
    assert var_42 == "_calc_=kses"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_64 = strutils_.unit_len(sized_iterable=var_42, unit_noun=var_42)
    assert var_64 == "11 _calc_=kses"


def test_82():
    var_55 = "nebulae"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_83 = strutils_.pluralize(word=var_55)
    assert var_83 == "nebulae"


def test_83():
    var_51 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_53 = var_51.__missing__(key=210)
    assert var_53 == 79


@pytest.mark.xfail(strict=True)
def test_84():
    var_42 = strutils_.is_ascii(text=b"\xb2m\xe5\xfde")
    assert var_42 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.args2cmd(args=("Ay7|\\v", False, -1450.88), sep=var_42)


def test_85():
    var_41 = strutils_.escape_shell_args(args="M[Hk:Y7J\tT\x0c[\x0b@\x0c2_Zay")
    assert var_41 == 'M [ H k : Y 7 J "\t" T \x0c [ \x0b @ \x0c 2 _ Z a y'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_86():
    var_42 = strutils_.pluralize(
        word="M[hK:y7J\tt\x0c[\x0b@\x0c2_ZYa M[Hk:Y7J\tT\x0c[A\x0b@\x0c2_Zy M[HK:Y7J\tT\x0cA[\x0b@\x0c2_ZY M[Hk:Y7J\tT\x0c[\x0b@\x0c2_Azy"
    )
    assert (
        var_42
        == "m[hk:y7j\tt\x0c[\x0b@\x0c2_zya m[hk:y7j\tt\x0c[a\x0b@\x0c2_zy m[hk:y7j\tt\x0ca[\x0b@\x0c2_zy m[hk:y7j\tt\x0c[\x0b@\x0c2_azies"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_87():
    var_55 = "y"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_83 = strutils_.pluralize(word=var_55)
    assert var_83 == "ys"


def test_88():
    var_42 = strutils_.pluralize(word=":")
    assert var_42 == ":s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_64 = strutils_.unit_len(sized_iterable=var_42, unit_noun=var_42)
    assert var_64 == "2 :ses"
    var_79 = strutils_.singularize(word=var_42)
    assert var_79 == ":"


@pytest.mark.xfail(strict=True)
def test_89():
    var_42 = strutils_.pluralize(word="_calc_=k")
    assert var_42 == "_calc_=ks"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_82 = strutils_.HTMLTextExtractor()
    assert var_82.strict is False
    assert var_82.convert_charrefs is True
    var_82.handle_charref(number="X.z")


def test_90():
    var_58 = strutils_.unit_len(
        sized_iterable={
            "indent": 721,
            "\n        Render and return a query string.\n\n        Args:\n           full_quote (bool): Whether or not to percent-quote special\n              characters or leave them decoded for readability.\n        ": -940,
        },
        unit_noun="sh",
    )
    assert var_58 == "2 shes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_91():
    var_42 = strutils_.pluralize(word="W18]10[a}We")
    assert var_42 == "w18]10[a}wes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_64 = strutils_.unit_len(sized_iterable=[], unit_noun=var_42)
    var_87 = strutils_.singularize(word=var_64)
    assert var_87 == "no w18]10[a}we"
    strutils_.find_hashtags(string=complex(19.811654, -3189.526725))


def test_92():
    var_43 = strutils_.singularize(word="tE^EzEseries")
    assert var_43 == "te^ezesery"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_93():
    var_54 = strutils_.pluralize(word="vertebra")
    assert var_54 == "vertebrae"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    with pytest.raises(ValueError):
        strutils_.is_ascii(text=-868)


@pytest.mark.xfail(strict=True)
def test_94():
    strutils_.int_ranges_from_int_list(range_string="\n")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_75 = strutils_.HTMLTextExtractor()
    assert var_75.strict is False
    assert var_75.convert_charrefs is True
    var_75.handle_charref(number="x-I")


def test_95():
    var_0 = strutils_.is_ascii(
        text="theses{fungi{Converts from a :class:`~datetime.datetime` object to an integer\n    timestamp, suitable interoperation with :func:`time.time` and\n    other `Epoch-based timestamps`.\n\n    .. _Epoch-based timestamps: https://en.wikipedia.org/wiki/Unix_time\n\n    >>> timestamp = int(time.time())\n    >>> utc_dt = datetime.fromtimestamp(timestamp, timezone.utc)\n    >>> timestamp - dt_to_timestamp(utc_dt)\n    0.0\n\n    ``dt_to_timestamp`` supports both timezone-aware and naïve\n    :class:`~datetime.datetime` objects. Note that it assumes naïve\n    datetime objects are implied UTC, such as those generated with\n    :meth:`datetime.datetime.utcnow`. If your datetime objects are\n    local time, such as those generated with\n    :meth:`datetime.datetime.now`, first convert it using the\n    :meth:`datetime.datetime.replace` method with ``tzinfo=``\n    :class:`LocalTZ` object in this module, then pass the result of\n    that to ``dt_to_timestamp``.\n    "
    )
    assert var_0 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_22 = strutils_.unit_len(sized_iterable=set())
    assert var_22 == "No items"
    var_53 = strutils_.strip_ansi(text=var_22)
    assert var_53 == "No items"
