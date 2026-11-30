#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.strutils

strutils_ = sys.modules["boltons.strutils"]
import re


def test_0():
    strutils_.a10n(string=set())
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_1():
    var_13 = strutils_.HTMLTextExtractor()
    assert var_13.strict is False
    assert var_13.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_13.handle_entityref(name=var_13)


def test_2():
    var_31 = strutils_.MultiReplace(sub_map=("]2\x0c'EH6c!",))
    assert var_31.group_map == {"group0": "2"}
    assert var_31.combined_pattern == re.compile("(?P<group0>\\])")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_3():
    var_16 = strutils_.singularize(word="S")
    assert var_16 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_35 = strutils_.camel2under(camel_string=var_16)
    assert var_35 == ""


def test_4():
    var_9 = strutils_.under2camel(under_string="Q-E_<Ba-#@2Md")
    assert var_9 == "Q-e<ba-#@2md"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_5():
    var_3 = strutils_.escape_shell_args(
        args={"I*\t^(S,O*_\\rRLg-8"},
        sep=b"\x1a\xec\xcaG\xaf\xb9\xb5\x02;\xf8q\x9ccj\x04",
    )
    assert var_3 == '"I*\t^(S,O*_\\rRLg-8"'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_9 = strutils_.slugify(text=var_3)
    assert var_9 == "i_s_o_\\rrlg_8"


def test_6():
    var_10 = strutils_.HTMLTextExtractor()
    assert var_10.strict is False
    assert var_10.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_7():
    strutils_.gunzip_bytes(bytestring=())


@pytest.mark.xfail(strict=True)
def test_8():
    strutils_.gzip_bytes(bytestring="=\n&Um4F\x0c`hd]J@:z3EZ", level="A<Tm{Ey}b<.zJh")


def test_9():
    var_1 = strutils_.is_ascii(
        text=b"B\x15\xa3\xf1a\x82~\xe4\xae'\xfd'\xb1\xa6\xc83\xe2"
    )
    assert var_1 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_10():
    var_30 = strutils_.args2sh(args={}, sep="I8(qL]|=&4 @V")
    assert var_30 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_11():
    var_23 = strutils_.bytes2human(nbytes=43.5)
    assert var_23 == "44B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_24 = strutils_.html2text(html=var_23)
    assert var_24 == "44B"


def test_12():
    with pytest.raises(ValueError):
        strutils_.is_ascii(text={})


def test_13():
    var_16 = strutils_.unit_len(sized_iterable={})
    assert var_16 == "No items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_14():
    var_16 = strutils_.unit_len(sized_iterable="analysis")
    assert var_16 == "8 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_15():
    var_3 = strutils_.escape_shell_args(args=set())
    assert var_3 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_6 = strutils_.unit_len(sized_iterable=var_3, unit_noun=var_3)
    assert var_6 == "No "


def test_16():
    var_10 = strutils_.is_uuid(obj=lambda *args, **kwargs: True)
    assert var_10 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_17():
    var_3 = strutils_.escape_shell_args(
        args="/V223X8D<yM1", sep=lambda *args, **kwargs: [1248, -1480.49, False]
    )
    assert var_3 == "/ V 2 2 3 X 8 D < y M 1"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_18():
    var_32 = strutils_.MultiReplace(sub_map={"query_params": True})
    assert var_32.group_map == {"group0": True}
    assert var_32.combined_pattern == re.compile("(?P<group0>query_params)")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_19():
    strutils_.find_hashtags(string="GJ/ \rm\x0b")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_20():
    var_9 = strutils_.under2camel(under_string="Q-E_<Ba-#@2Md")
    assert var_9 == "Q-e<ba-#@2md"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_10 = strutils_.multi_replace(text=var_9, sub_map={"@<s/cXL~(t\\yPtjT/"})
    assert var_10 == "Q-e<ba-#<2md"


def test_21():
    var_26 = strutils_.format_int_list(
        int_list=b"I\x89W\xc9\xb3\x1c\xec\x06\xa4\x15c;\xbc\x9ev\x8c"
    )
    assert var_26 == "6,21,28,59,73,87,99,118,137,140,158,164,179,188,201,236"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_22():
    var_14 = strutils_.is_ascii(text="?1'\"6]9->eR")
    assert var_14 is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_23():
    var_3 = strutils_.escape_shell_args(
        args={"guid": -1603, "arg %r not found in %s argument list: %r": True}
    )
    assert var_3 == 'guid "arg %r not found in %s argument list: %r"'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_24():
    var_28 = strutils_.strip_ansi(text="\t,1,1,<")
    assert var_28 == "\t,1,1,<"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_25():
    var_0 = strutils_.args2sh(args={"l 7 print_exception rb", False, False})
    assert var_0 == "'l 7 print_exception rb' ''"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_26():
    strutils_.html2text(
        html={
            "\n    A base class shared by the SpooledBytesIO and SpooledStringIO classes.\n\n    The SpooledTemporaryFile class is missing several attributes and methods\n    present in the StringIO implementation. This brings the api as close to\n    parity as possible so that classes derived from SpooledIOBase can be used\n    as near drop-in replacements to save memory.\n    ": '8,",\n    Remove `prefix` from start of `text` if present.\n\n    Backport of `str.removeprefix` for Python versions less than 3.9.\n\n    Args:\n        text: A string to remove the prefix from.\n        prefix: The string to remove from the beginning of `text`.\n    ',
            "rwx": True,
        }
    )


@pytest.mark.xfail(strict=True)
def test_27():
    var_3 = strutils_.args2sh(args="tokenize_format_str ellipsis s")
    assert var_3 == "t o k e n i z e _ f o r m a t _ s t r ' ' e l l i p s i s ' ' s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_4 = strutils_.HTMLTextExtractor()
    assert var_4.strict is False
    assert var_4.convert_charrefs is True
    var_9 = object
    var_11 = strutils_.slugify(text=None, delim=var_4, ascii=var_9)
    assert var_11 == b""
    strutils_.defaultdict()


def test_28():
    var_0 = strutils_.indent(text="L", margin="eE\x0bnv\\?")
    assert var_0 == "eE\x0bnv\\?L"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_29():
    var_38 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_39 = var_38.__missing__(key=False)
    assert var_39 is False


def test_30():
    var_30 = strutils_.indent(
        text="Make a generic key from a function's positional and keyword\n    arguments, suitable for use in caches. Arguments within *args* and\n    *kwargs* must be `hashable`_. If *typed* is ``True``, ``3`` and\n    ``3.0`` will be treated as separate keys.\n\n    The key is constructed in a way that is flat as possible rather than\n    as a nested structure that would take more memory.\n\n    If there is only a single argument and its data type is known to cache\n    its hash value, then that argument is returned without a wrapper.  This\n    saves space and improves lookup speed.\n\n    >>> tuple(make_cache_key(('a', 'b'), {'c': ('d')}))\n    ('a', 'b', _KWARG_MARK, ('c', 'd'))\n\n    .. _hashable: https://docs.python.org/2/glossary.html#term-hashable\n    ",
        margin="=a4yK(\r'\x0baFr~:",
    )
    assert (
        var_30
        == "=a4yK(\r'\x0baFr~:Make a generic key from a function's positional and keyword\n=a4yK(\r'\x0baFr~:    arguments, suitable for use in caches. Arguments within *args* and\n=a4yK(\r'\x0baFr~:    *kwargs* must be `hashable`_. If *typed* is ``True``, ``3`` and\n=a4yK(\r'\x0baFr~:    ``3.0`` will be treated as separate keys.\n\n=a4yK(\r'\x0baFr~:    The key is constructed in a way that is flat as possible rather than\n=a4yK(\r'\x0baFr~:    as a nested structure that would take more memory.\n\n=a4yK(\r'\x0baFr~:    If there is only a single argument and its data type is known to cache\n=a4yK(\r'\x0baFr~:    its hash value, then that argument is returned without a wrapper.  This\n=a4yK(\r'\x0baFr~:    saves space and improves lookup speed.\n\n=a4yK(\r'\x0baFr~:    >>> tuple(make_cache_key(('a', 'b'), {'c': ('d')}))\n=a4yK(\r'\x0baFr~:    ('a', 'b', _KWARG_MARK, ('c', 'd'))\n\n=a4yK(\r'\x0baFr~:    .. _hashable: https://docs.python.org/2/glossary.html#term-hashable\n=a4yK(\r'\x0baFr~:    "
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_31():
    var_3 = strutils_.escape_shell_args(
        args={"I*\t^(S,O*_\\rRLg-8"},
        sep=b"\x1a\xec\xcaG\xaf\xb9\xb5\x02;\xf8q\x9ccj\x04",
    )
    assert var_3 == '"I*\t^(S,O*_\\rRLg-8"'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_32():
    var_12 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_12.__missing__(key=strutils_.html2text)


def test_33():
    var_27 = strutils_.unit_len(sized_iterable={" .. remap exit:": "i"})
    assert var_27 == "1 item"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_34():
    var_24 = strutils_.slugify(text=False, lower="+-R6Y52$\rX\x0bQZM")
    assert var_24 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_35():
    var_16 = strutils_.unit_len(sized_iterable="analysis")
    assert var_16 == "8 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_17 = strutils_.a10n(string=var_16)
    assert var_17 == "85s"


@pytest.mark.xfail(strict=True)
def test_36():
    var_3 = strutils_.escape_shell_args(args={}, style=None)
    assert var_3 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_13 = strutils_.removeprefix(text=var_3, prefix=var_3)
    assert var_13 == ""
    var_14 = strutils_.html2text(html=var_3)
    assert var_14 == ""
    strutils_.args2sh(args=False, sep=var_14)


def test_37():
    var_9 = strutils_.under2camel(under_string="Q-E_<Ba-#@2Md")
    assert var_9 == "Q-e<ba-#@2md"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.int_ranges_from_int_list(range_string=var_9, delim=var_9)


def test_38():
    var_1 = strutils_.is_ascii(
        text=b"B\x15\xa3\xf1a\x82~\xe4\xae'\xfd'\xb1\xa6\xc83\xe2"
    )
    assert var_1 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_8 = strutils_.slugify(text=var_1, lower=var_1)
    assert var_8 == ""


@pytest.mark.xfail(strict=True)
def test_39():
    strutils_.asciify(text=complex(-901.29975, 2946.2629))


def test_40():
    var_9 = strutils_.ordinalize(number="mF_Lyq8\x0c)$", ext_only={1175})
    assert var_9 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_41():
    var_11 = "e)(]eY(\t2LdE=uu"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_12 = '_\n"m_VT}Ol)\x0bb'
    var_13 = strutils_.removeprefix(text=var_11, prefix=var_12)
    assert var_13 == "e)(]eY(\t2LdE=uu"
    var_14 = lambda *args, **kwargs: True
    strutils_.gzip_bytes(bytestring=var_14)


def test_42():
    var_23 = strutils_.ordinalize(number=1)
    assert var_23 == "1st"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_43():
    var_23 = strutils_.ordinalize(number=455)
    assert var_23 == "455th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_44():
    with pytest.raises(ValueError):
        strutils_.escape_shell_args(
            args="mv-WCxq*t+.Jd)Kv7",
            sep=strutils_.a10n,
            style=b"X\xa4\xc3\x8d\xe1\xa5\x02.\x8c\x02\xb7?d\xa1\xb5",
        )


def test_45():
    var_26 = strutils_.format_int_list(
        int_list=b"\xb7\xe2ixZ3 z{N\xd6", delim_space=lambda *args, **kwargs: 2935
    )
    assert var_26 == "32, 51, 78, 90, 105, 120, 122-123, 183, 214, 226"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.int_ranges_from_int_list(range_string=var_26)


@pytest.mark.xfail(strict=True)
def test_46():
    var_13 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_16 = strutils_.HTMLTextExtractor()
    assert var_16.strict is False
    assert var_16.convert_charrefs is True
    var_16.handle_data(d=complex(3581.51811, -3460.7))
    assert var_16.result == [3581.51811 - 3460.7j]
    var_16.handle_entityref(name=var_13)


def test_47():
    var_23 = strutils_.bytes2human(nbytes=True)
    assert var_23 == "1B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_48():
    var_26 = strutils_.format_int_list(int_list={}, delim_space=389.79)
    assert var_26 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_49():
    var_23 = strutils_.ordinalize(number="", ext_only=())
    assert var_23 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_50():
    var_16 = strutils_.singularize(word="NO ITEMS")
    assert var_16 == "NO ITEM"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_51():
    var_9 = strutils_.HTMLTextExtractor()
    assert var_9.strict is False
    assert var_9.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_9.handle_charref(number="mMe#f>P4^!nbziD]Y+h")


def test_52():
    var_23 = strutils_.bytes2human(nbytes=2043)
    assert var_23 == "2K"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_53():
    var_28 = strutils_.strip_ansi(text=b"")
    assert var_28 == b""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_54():
    var_42 = strutils_.pluralize(word="gY.i4b/\r7$:iSShAY")
    assert var_42 == "gy.i4b/\r7$:isshays"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_47 = strutils_.unwrap_text(
        text="Send the contents of the internal send buffer, as well as *data*,\n        to the receiving end of the connection. Returns the total\n        number of bytes sent. If no exception is raised, all of *data* was\n        sent and the internal send buffer is empty.\n\n        Args:\n            data (bytes): The bytes to send.\n            flags (int): Kept for API compatibility with sockets. Only\n                the default 0 is valid.\n            timeout (float): The timeout for this operation. Can be 0 for\n                nonblocking and None for no timeout. Defaults to the value\n                set in the constructor of BufferedSocket.\n\n        Will raise :exc:`Timeout` if the send operation fails to\n        complete before *timeout*. In the event of an exception, use\n        :meth:`BufferedSocket.getsendbuffer` to see which data was\n        unsent.\n        .s.bcdoxXn"
    )
    assert (
        var_47
        == "Send the contents of the internal send buffer, as well as *data*, to the receiving end of the connection. Returns the total number of bytes sent. If no exception is raised, all of *data* was sent and the internal send buffer is empty.\n\nArgs: data (bytes): The bytes to send. flags (int): Kept for API compatibility with sockets. Only the default 0 is valid. timeout (float): The timeout for this operation. Can be 0 for nonblocking and None for no timeout. Defaults to the value set in the constructor of BufferedSocket.\n\nWill raise :exc:`Timeout` if the send operation fails to complete before *timeout*. In the event of an exception, use :meth:`BufferedSocket.getsendbuffer` to see which data was unsent. .s.bcdoxXn"
    )


@pytest.mark.xfail(strict=True)
def test_55():
    var_1 = strutils_.is_ascii(
        text=b"B\x15\xa3\xf1a\x82~\xe4\xae'\xfd'\xb1\xa6\xc83\xe2"
    )
    assert var_1 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_8 = strutils_.slugify(text=var_1, lower=var_1)
    assert var_8 == ""
    strutils_.unwrap_text(text=var_8, ending=complex(1848.5, 2666.7224))


def test_56():
    var_3 = strutils_.escape_shell_args(
        args={"I*\t^(S,O*_\\rRLg-8"},
        sep=b"\x1a\xec\xcaG\xaf\xb9\xb5\x02;\xf8q\x9ccj\x04",
    )
    assert var_3 == '"I*\t^(S,O*_\\rRLg-8"'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_11 = strutils_.escape_shell_args(args=var_3)
    assert var_11 == '\\" I * "\t" ^ ( S , O * _ \\ r R L g - 8 \\"'


def test_57():
    var_48 = strutils_.escape_shell_args(
        args='T,st1bjttryi"\x0bbut|50_raw:5mw:as=t3 itemses', sep=strutils_.cardinalize
    )
    assert (
        var_48
        == 'T , s t 1 b j t t r y i \\" \x0b b u t | 5 0 _ r a w : 5 m w : a s = t 3 " " i t e m s e s'
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_58():
    var_16 = strutils_.singularize(word="O%d_/@W\nuk\x0bU~yW")
    assert var_16 == "O%d_/@W\nuk\x0bU~yW"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_59():
    var_16 = strutils_.ordinalize(number=12, ext_only=complex(-1905.19, -4347.5))
    assert var_16 == "th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_60():
    var_16 = strutils_.unit_len(sized_iterable=[True, "win32"], unit_noun="iTvD1[")
    assert var_16 == "2 itvd1[s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_61():
    var_10 = strutils_.pluralize(word="@=Yp@A`")
    assert var_10 == "@=Yp@A`S"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_62():
    var_26 = strutils_.format_int_list(
        int_list=b"\xb7\xe2ixZ3 z{N\xd6", delim_space=lambda *args, **kwargs: 2935
    )
    assert var_26 == "32, 51, 78, 90, 105, 120, 122-123, 183, 214, 226"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_63():
    var_0 = "+"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_31 = strutils_.slugify(text=var_0)
    assert var_31 == "_"
    var_35 = strutils_.camel2under(camel_string=var_0)
    assert var_35 == "+"


def test_64():
    var_10 = strutils_.pluralize(word="xY6\n=,GLS")
    assert var_10 == "xy6\n=,glses"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_65():
    var_26 = strutils_.format_int_list(int_list={}, delim_space=389.79)
    assert var_26 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.unwrap_text(text=var_26, ending=None)
    var_31 = lambda *args, **kwargs: False
    strutils_.MultiReplace(sub_map=var_31)


@pytest.mark.xfail(strict=True)
def test_66():
    var_28 = strutils_.strip_ansi(text="1stSxS2")
    assert var_28 == "1stSxS2"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.complement_int_list(
        range_string=var_28, range_end=b"z\xd4\x9e\x0b\xf8m\xd8EV@\xd8md", delim=var_28
    )


def test_67():
    var_26 = strutils_.format_int_list(
        int_list=b'6\xe8\x9d"\xe2\x9c\x03\xf4\xe7\x98"', delim_space=-157.2
    )
    assert var_26 == "3, 34, 54, 152, 156-157, 226, 231-232, 244"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_68():
    var_0 = strutils_.singularize(word=b"")
    assert var_0 == b""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_25 = strutils_.format_int_list(int_list=var_0, delim=var_0)
    assert var_25 == b""
    var_26 = strutils_.unit_len
    strutils_.indent(text=var_0, margin=var_26, newline=var_25, key="n ?")


@pytest.mark.xfail(strict=True)
def test_69():
    var_9 = strutils_.under2camel(under_string="")
    assert var_9 == "_"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.UserDict.fromkeys(iterable=var_9, value=var_9)


def test_70():
    var_0 = strutils_.indent(
        text="hf",
        margin=complex(-1941.86, -2218.300772),
        key=lambda *args, **kwargs: [],
    )
    assert var_0 == "hf"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_71():
    var_16 = strutils_.unit_len(sized_iterable=[False, -911])
    assert var_16 == "2 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.complement_int_list(range_string=var_16, range_start=set(), delim=var_16)


def test_72():
    var_0 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_11 = var_0.__missing__(key=258)
    assert var_11 == 65


def test_73():
    var_16 = strutils_.singularize(word="heroes")
    assert var_16 == "hero"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_74():
    var_10 = strutils_.pluralize(word="~theses")
    assert var_10 == "~theses"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_75():
    var_0 = strutils_.format_int_list(int_list=b"y~\x9c=\x81Kg\xb18}\x8b\xd3Z\xd2\x9br")
    assert var_0 == "56,61,75,90,103,114,121,125-126,129,139,155-156,177,210-211"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_76():
    var_16 = strutils_.singularize(word="m")
    assert var_16 == "m"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_34 = strutils_.cardinalize(unit_noun=var_16, count=0)
    assert var_34 == "ms"
    var_36 = strutils_.singularize(word=var_34)
    assert var_36 == "m"


def test_77():
    var_0 = strutils_.HTMLTextExtractor()
    assert var_0.strict is False
    assert var_0.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_1 = strutils_.cardinalize(
        unit_noun='ST1bjttryi"\x0bbuT|50_RaW:5MW:aS=T3 items', count=var_0
    )
    assert var_1 == 'st1bjttryi"\x0bbut|50_raw:5mw:as=t3 itemses'
    var_2 = strutils_.camel2under(camel_string="*?\tN7[%9hgb13g")
    assert var_2 == "*?\tn7[%9hgb13g"
    var_4 = strutils_.singularize(word=var_1)
    assert var_4 == 'st1bjttryi"\x0bbut|50_raw:5mw:as=t3 items'


@pytest.mark.xfail(strict=True)
def test_78():
    var_0 = strutils_.format_int_list(int_list=b"y~\x9c=\x81Kg\xb18}\x8b\xd3Z\xd2\x9br")
    assert var_0 == "56,61,75,90,103,114,121,125-126,129,139,155-156,177,210-211"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.complement_int_list(
        range_string=var_0, range_start=complex(-3357.6667687, 2989.4569769)
    )


@pytest.mark.xfail(strict=True)
def test_79():
    var_0 = strutils_.cardinalize(unit_noun="ms item sh", count=199)
    assert var_0 == "ms item shes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_1 = strutils_.is_ascii
    strutils_.pluralize(word=var_1)


@pytest.mark.xfail(strict=True)
def test_80():
    var_16 = strutils_.singularize(
        word="1556,61,75,90,103,114,121,125-126,129,139,155-156,177,210-2115t5input_size"
    )
    assert (
        var_16
        == "1556,61,75,90,103,114,121,125-126,129,139,155-156,177,210-2115t5input_size"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_33 = strutils_.unwrap_text
    var_34 = strutils_.cardinalize(unit_noun=var_16, count=var_33)
    assert (
        var_34
        == "1556,61,75,90,103,114,121,125-126,129,139,155-156,177,210-2115t5input_sizes"
    )
    var_36 = strutils_.singularize(word=var_34)
    assert (
        var_36
        == "1556,61,75,90,103,114,121,125-126,129,139,155-156,177,210-2115t5input_size"
    )
    strutils_.singularize(word=set())


def test_81():
    var_42 = strutils_.pluralize(word="ubC\x0bptBH/;*7fhA}^ch")
    assert var_42 == "ubc\x0bptbh/;*7fha}^ches"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_82():
    var_42 = strutils_.pluralize(word="gY.i4b/\r7$:iSShAY")
    assert var_42 == "gy.i4b/\r7$:isshays"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_83():
    var_42 = strutils_.pluralize(word="oases")
    assert var_42 == "oases"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_84():
    var_33 = strutils_.singularize(word="antenna")
    assert var_33 == "antenna"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.int_ranges_from_int_list(range_string=strutils_.split_punct_ws)


@pytest.mark.xfail(strict=True)
def test_85():
    var_10 = strutils_.pluralize(word="xY6\n=,GLS")
    assert var_10 == "xy6\n=,glses"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_16 = strutils_.HTMLTextExtractor()
    assert var_16.strict is False
    assert var_16.convert_charrefs is True
    var_16.handle_charref(number=var_10)


@pytest.mark.xfail(strict=True)
def test_86():
    var_42 = strutils_.pluralize(word="}.Y")
    assert var_42 == "}.IES"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_55 = strutils_.DeaccenterDict()
    var_55.__missing__(key=var_42)


def test_87():
    var_48 = strutils_.format_int_list(
        int_list=b"\x00 a\xad\x0b\xda\xd9\xd8\xda\xa7\x997\xb8",
        range_delim="&qieBbabK\x0c*g-p\x0b|3.o",
    )
    assert var_48 == "0,11,32,55,97,153,167,173,184,216&qieBbabK\x0c*g-p\x0b|3.o218"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_61 = strutils_.is_ascii(text=var_48)
    assert var_61 is True


def test_88():
    var_0 = strutils_.indent(text="\r", margin=-164)
    assert var_0 == "\n"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_89():
    var_14 = strutils_.is_ascii(
        text="8@h@\n    SpooledStringIO is a spooled file-like-object that only accepts unicode\n    values. On Python 2.x this means the 'unicode' type and on Python 3.x this\n    means the 'str' type. Values are accepted as unicode and then coerced into\n    utf-8 encoded bytes for storage. On retrieval, the values are returned as\n    unicode.\n\n    Example::\n\n        >>> from boltons import ioutils\n        >>> with ioutils.SpooledStringIO() as f:\n        ...     f.write(u\"— Hey, an emdash!\")\n        ...     _ = f.seek(0)\n        ...     isinstance(f.read(), str)\n        True\n\n    @scissors"
    )
    assert var_14 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_90():
    var_16 = strutils_.singularize(word="heroes")
    assert var_16 == "hero"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_30 = strutils_.pluralize(word=var_16)
    assert var_30 == "heroes"
