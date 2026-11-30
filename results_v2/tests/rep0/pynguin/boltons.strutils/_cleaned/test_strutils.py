#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.strutils

strutils_ = sys.modules["boltons.strutils"]
import re


def test_0():
    var_39 = strutils_.HTMLTextExtractor()
    assert var_39.strict is False
    assert var_39.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")




@pytest.mark.xfail(strict=True)
def test_2():
    var_0 = strutils_.HTMLTextExtractor()
    assert var_0.strict is False
    assert var_0.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_0.handle_entityref(
        name={"%s expected at most 1 argument, got %s": -80.02, "://": ")Q|v\t7\tB+cI"}
    )


@pytest.mark.xfail(strict=True)
def test_3():
    var_46 = strutils_.unit_len(sized_iterable="sh")
    assert var_46 == "2 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_48 = strutils_.singularize(word=var_46)
    assert var_48 == "2 item"
    var_53 = strutils_.HTMLTextExtractor()
    assert var_53.strict is False
    assert var_53.convert_charrefs is True
    var_53.handle_entityref(name=2628)






def test_6():
    var_44 = strutils_.escape_shell_args(
        args={
            "``AtomicSaver`` is a configurable `context manager`_ that provides\n    a writable :class:`file` which will be moved into place as long as\n    no exceptions are raised within the context manager's block. These\n    \"part files\" are created in the same directory as the destination\n    path to ensure atomic move operations (i.e., no cross-filesystem\n    moves occur).\n\n    Args:\n        dest_path (str): The path where the completed file will be\n            written.\n        overwrite (bool): Whether to overwrite the destination file if\n            it exists at completion time. Defaults to ``True``.\n        file_perms (int): Integer representation of file permissions\n            for the newly-created file. Defaults are, when the\n            destination path already exists, to copy the permissions\n            from the previous file, or if the file did not exist, to\n            respect the user's configured `umask`_, usually resulting\n            in octal 0644 or 0664.\n        text_mode (bool): Whether to open the destination file in text\n            mode (i.e., ``'w'`` not ``'wb'``). Defaults to ``False`` (``wb``).\n        part_file (str): Name of the temporary *part_file*. Defaults\n            to *dest_path* + ``.part``. Note that this argument is\n            just the filename, and not the full path of the part\n            file. To guarantee atomic saves, part files are always\n            created in the same directory as the destination path.\n        overwrite_part (bool): Whether to overwrite the *part_file*,\n            should it exist at setup time. Defaults to ``False``,\n            which results in an :exc:`OSError` being raised on\n            pre-existing part files. Be careful of setting this to\n            ``True`` in situations when multiple threads or processes\n            could be writing to the same part file.\n        rm_part_on_exc (bool): Remove *part_file* on exception cases.\n            Defaults to ``True``, but ``False`` can be useful for\n            recovery in some cases. Note that resumption is not\n            automatic and by default an :exc:`OSError` is raised if\n            the *part_file* exists.\n\n    Practically, the AtomicSaver serves a few purposes:\n\n      * Avoiding overwriting an existing, valid file with a partially\n        written one.\n      * Providing a reasonable guarantee that a part file only has one\n        writer at a time.\n      * Optional recovery of partial data in failure cases.\n\n    .. _context manager: https://docs.python.org/2/reference/compound_stmts.html#with\n    .. _umask: https://en.wikipedia.org/wiki/Umask\n\n    ": False,
            "Python's :mod:`datetime` module provides some of the most complex\nand powerful primitives in the Python standard library. Time is\nnontrivial, but thankfully its support is first-class in\nPython. ``dateutils`` provides some additional tools for working with\ntime.\n\nAdditionally, timeutils provides a few basic utilities for working\nwith timezones in Python. The Python :mod:`datetime` module's\ndocumentation describes how to create a\n:class:`~datetime.datetime`-compatible :class:`~datetime.tzinfo`\nsubtype. It even provides a few examples.\n\nThe following module defines usable forms of the timezones in those\ndocs, as well as a couple other useful ones, :data:`UTC` (aka GMT) and\n:data:`LocalTZ` (representing the local timezone as configured in the\noperating system). For timezones beyond these, as well as a higher\ndegree of accuracy in corner cases, check out `pytz`_ and `dateutil`_.\n\n.. _pytz: https://pypi.python.org/pypi/pytz\n.. _dateutil: https://dateutil.readthedocs.io/en/stable/index.html\n": 470.67,
            '"expected" takes string name, sequence of string names, iterable of (name, default) pairs, or a mapping of  {name: default}, not %r': -1505,
        },
        sep={},
    )
    assert (
        var_44
        == '"``AtomicSaver`` is a configurable `context manager`_ that provides\n    a writable :class:`file` which will be moved into place as long as\n    no exceptions are raised within the context manager\'s block. These\n    \\"part files\\" are created in the same directory as the destination\n    path to ensure atomic move operations (i.e., no cross-filesystem\n    moves occur).\n\n    Args:\n        dest_path (str): The path where the completed file will be\n            written.\n        overwrite (bool): Whether to overwrite the destination file if\n            it exists at completion time. Defaults to ``True``.\n        file_perms (int): Integer representation of file permissions\n            for the newly-created file. Defaults are, when the\n            destination path already exists, to copy the permissions\n            from the previous file, or if the file did not exist, to\n            respect the user\'s configured `umask`_, usually resulting\n            in octal 0644 or 0664.\n        text_mode (bool): Whether to open the destination file in text\n            mode (i.e., ``\'w\'`` not ``\'wb\'``). Defaults to ``False`` (``wb``).\n        part_file (str): Name of the temporary *part_file*. Defaults\n            to *dest_path* + ``.part``. Note that this argument is\n            just the filename, and not the full path of the part\n            file. To guarantee atomic saves, part files are always\n            created in the same directory as the destination path.\n        overwrite_part (bool): Whether to overwrite the *part_file*,\n            should it exist at setup time. Defaults to ``False``,\n            which results in an :exc:`OSError` being raised on\n            pre-existing part files. Be careful of setting this to\n            ``True`` in situations when multiple threads or processes\n            could be writing to the same part file.\n        rm_part_on_exc (bool): Remove *part_file* on exception cases.\n            Defaults to ``True``, but ``False`` can be useful for\n            recovery in some cases. Note that resumption is not\n            automatic and by default an :exc:`OSError` is raised if\n            the *part_file* exists.\n\n    Practically, the AtomicSaver serves a few purposes:\n\n      * Avoiding overwriting an existing, valid file with a partially\n        written one.\n      * Providing a reasonable guarantee that a part file only has one\n        writer at a time.\n      * Optional recovery of partial data in failure cases.\n\n    .. _context manager: https://docs.python.org/2/reference/compound_stmts.html#with\n    .. _umask: https://en.wikipedia.org/wiki/Umask\n\n    " "Python\'s :mod:`datetime` module provides some of the most complex\nand powerful primitives in the Python standard library. Time is\nnontrivial, but thankfully its support is first-class in\nPython. ``dateutils`` provides some additional tools for working with\ntime.\n\nAdditionally, timeutils provides a few basic utilities for working\nwith timezones in Python. The Python :mod:`datetime` module\'s\ndocumentation describes how to create a\n:class:`~datetime.datetime`-compatible :class:`~datetime.tzinfo`\nsubtype. It even provides a few examples.\n\nThe following module defines usable forms of the timezones in those\ndocs, as well as a couple other useful ones, :data:`UTC` (aka GMT) and\n:data:`LocalTZ` (representing the local timezone as configured in the\noperating system). For timezones beyond these, as well as a higher\ndegree of accuracy in corner cases, check out `pytz`_ and `dateutil`_.\n\n.. _pytz: https://pypi.python.org/pypi/pytz\n.. _dateutil: https://dateutil.readthedocs.io/en/stable/index.html\n" "\\"expected\\" takes string name, sequence of string names, iterable of (name, default) pairs, or a mapping of  {name: default}, not %r"'
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_55 = strutils_.multi_replace(text=var_44, sub_map={var_44, var_44})
    assert (
        var_55
        == "```AtomicSaver`` is a configurable `context manager`_ that provides\n    a writable :class:`file` which will be moved into place as long as\n    no exceptions are raised within the context manager's block. These\n    \\`part files\\` are created in the same directory as the destination\n    path to ensure atomic move operations (i.e., no cross-filesystem\n    moves occur).\n\n    Args:\n        dest_path (str): The path where the completed file will be\n            written.\n        overwrite (bool): Whether to overwrite the destination file if\n            it exists at completion time. Defaults to ``True``.\n        file_perms (int): Integer representation of file permissions\n            for the newly-created file. Defaults are, when the\n            destination path already exists, to copy the permissions\n            from the previous file, or if the file did not exist, to\n            respect the user's configured `umask`_, usually resulting\n            in octal 0644 or 0664.\n        text_mode (bool): Whether to open the destination file in text\n            mode (i.e., ``'w'`` not ``'wb'``). Defaults to ``False`` (``wb``).\n        part_file (str): Name of the temporary *part_file*. Defaults\n            to *dest_path* + ``.part``. Note that this argument is\n            just the filename, and not the full path of the part\n            file. To guarantee atomic saves, part files are always\n            created in the same directory as the destination path.\n        overwrite_part (bool): Whether to overwrite the *part_file*,\n            should it exist at setup time. Defaults to ``False``,\n            which results in an :exc:`OSError` being raised on\n            pre-existing part files. Be careful of setting this to\n            ``True`` in situations when multiple threads or processes\n            could be writing to the same part file.\n        rm_part_on_exc (bool): Remove *part_file* on exception cases.\n            Defaults to ``True``, but ``False`` can be useful for\n            recovery in some cases. Note that resumption is not\n            automatic and by default an :exc:`OSError` is raised if\n            the *part_file* exists.\n\n    Practically, the AtomicSaver serves a few purposes:\n\n      * Avoiding overwriting an existing, valid file with a partially\n        written one.\n      * Providing a reasonable guarantee that a part file only has one\n        writer at a time.\n      * Optional recovery of partial data in failure cases.\n\n    .. _context manager: https://docs.python.org/2/reference/compound_stmts.html#with\n    .. _umask: https://en.wikipedia.org/wiki/Umask\n\n    ` `Python's :mod:`datetime` module provides some of the most complex\nand powerful primitives in the Python standard library. Time is\nnontrivial, but thankfully its support is first-class in\nPython. ``dateutils`` provides some additional tools for working with\ntime.\n\nAdditionally, timeutils provides a few basic utilities for working\nwith timezones in Python. The Python :mod:`datetime` module's\ndocumentation describes how to create a\n:class:`~datetime.datetime`-compatible :class:`~datetime.tzinfo`\nsubtype. It even provides a few examples.\n\nThe following module defines usable forms of the timezones in those\ndocs, as well as a couple other useful ones, :data:`UTC` (aka GMT) and\n:data:`LocalTZ` (representing the local timezone as configured in the\noperating system). For timezones beyond these, as well as a higher\ndegree of accuracy in corner cases, check out `pytz`_ and `dateutil`_.\n\n.. _pytz: https://pypi.python.org/pypi/pytz\n.. _dateutil: https://dateutil.readthedocs.io/en/stable/index.html\n` `\\`expected\\` takes string name, sequence of string names, iterable of (name, default) pairs, or a mapping of  {name: default}, not %r`"
    )


def test_7():
    with pytest.raises(ValueError):
        strutils_.is_ascii(text=tuple)










@pytest.mark.xfail(strict=True)
def test_12():
    strutils_.gunzip_bytes(bytestring=-3516.67)


def test_13():
    var_14 = strutils_.cardinalize(
        unit_noun="dYY", count=complex(-5060.241, 1484.11723)
    )
    assert var_14 == "dyies"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    strutils_.a10n(string=())




def test_15():
    var_21 = strutils_.HTMLTextExtractor()
    assert var_21.strict is False
    assert var_21.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_22 = var_21.get_text()
    assert var_22 == ""


@pytest.mark.xfail(strict=True)
def test_16():
    strutils_.html2text(html=644.52)


@pytest.mark.xfail(strict=True)
def test_17():
    lambda *args, **kwargs: 3
    assert len(strutils_.DEACCENT_MAP) == 116
    strutils_.is_uuid(obj=b"\x99zy4\xbf\xbe\xf1e\x9c")
    strutils_.args2cmd(args='u }]Hu \rLG"#\\7')
    strutils_.gzip_bytes(bytestring=complex(839.2261, -997.489834))


def test_18():
    var_45 = strutils_.indent(text="z3nn-5CJ\\G=B/*|:P5w", margin="sYo")
    assert var_45 == "sYoz3nn-5CJ\\G=B/*|:P5w"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")




def test_20():
    var_11 = strutils_.slugify(text={})
    assert var_11 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_21():
    var_11 = strutils_.unit_len(sized_iterable=b"\x16{5\x04")
    assert var_11 == "4 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")






def test_24():
    strutils_.int_ranges_from_int_list(range_string="")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")




def test_26():
    var_16 = strutils_.ordinalize(number=1729.22)
    assert var_16 == "1729.22nd"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")




def test_28():
    var_43 = strutils_.args2sh(
        args={
            "r": 1997.13,
            "\n        Render and return a query string.\n\n        Args:\n           full_quote (bool): Whether or not to percent-quote special\n              characters or leave them decoded for readability.\n        ": -5284.55,
            "xmpp": 1939.45,
        },
        sep=strutils_.camel2under,
    )
    assert (
        var_43
        == "r '\n        Render and return a query string.\n\n        Args:\n           full_quote (bool): Whether or not to percent-quote special\n              characters or leave them decoded for readability.\n        ' xmpp"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_29():
    var_16 = strutils_.ordinalize(number=False)
    assert var_16 == "False"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_30():
    var_38 = strutils_.bytes2human(nbytes=-337.01)
    assert var_38 == "-337B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


@pytest.mark.xfail(strict=True)
def test_31():
    var_11 = strutils_.DeaccenterDict()
    assert len(strutils_.DEACCENT_MAP) == 116
    var_11.__missing__(key=strutils_.args2sh)




def test_33():
    var_42 = strutils_.escape_shell_args(
        args={"unicode_wide": "`,", "namedtuple_%s": -1417}
    )
    assert var_42 == "unicode_wide namedtuple_%s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")










@pytest.mark.xfail(strict=True)
def test_38():
    strutils_.asciify(text=True)




def test_40():
    var_43 = strutils_.strip_ansi(text="nSRs6\r")
    assert var_43 == "nSRs6\r"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_44 = strutils_.HTMLTextExtractor()
    assert var_44.strict is False
    assert var_44.convert_charrefs is True








def test_44():
    var_16 = strutils_.is_ascii(text="`^NtRDpYa")
    assert var_16 is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_45():
    with pytest.raises(ValueError):
        strutils_.escape_shell_args(
            args="Python's :mod:`datetime` module provides some of the most complex\nand powerful primitives in the Python standard library. Time is\nnontrivial, but thankfully its support is first-class in\nPython. ``dateutils`` provides some additional tools for working with\ntime.\n\nAdditionally, timeutils provides a few basic utilities for working\nwith timezones in Python. The Python :mod:`datetime` module's\ndocumentation describes how to create a\n:class:`~datetime.datetime`-compatible :class:`~datetime.tzinfo`\nsubtype. It even provides a few examples.\n\nThe following module defines usable forms of the timezones in those\ndocs, as well as a couple other useful ones, :data:`UTC` (aka GMT) and\n:data:`LocalTZ` (representing the local timezone as configured in the\noperating system). For timezones beyond these, as well as a higher\ndegree of accuracy in corner cases, check out `pytz`_ and `dateutil`_.\n\n.. _pytz: https://pypi.python.org/pypi/pytz\n.. _dateutil: https://dateutil.readthedocs.io/en/stable/index.html\nN:class:`DeferredValue` is a wrapper type, used to defer computing\n    values which would otherwise be expensive to stringify and\n    format. This is most valuable in areas like logging, where one\n    would not want to waste time formatting a value for a log message\n    which will subsequently be filtered because the message's log\n    level was DEBUG and the logger was set to only emit CRITICAL\n    messages.\n\n    The :class:``DeferredValue`` is initialized with a callable that\n    takes no arguments and returns the value, which can be of any\n    type. By default DeferredValue only calls that callable once, and\n    future references will get a cached value. This behavior can be\n    disabled by setting *cache_value* to ``False``.\n\n    Args:\n\n        func (function): A callable that takes no arguments and\n            computes the value being represented.\n        cache_value (bool): Whether subsequent usages will call *func*\n            again. Defaults to ``True``.\n\n    >>> import sys\n    >>> dv = DeferredValue(lambda: len(sys._current_frames()))\n    >>> output = \"works great in all {0} threads!\".format(dv)\n\n    PROTIP: To keep lines shorter, use: ``from formatutils import\n    DeferredValue as DV``\n    ",
            style=lambda *args, **kwargs: 2153,
        )




@pytest.mark.xfail(strict=True)
def test_47():
    strutils_.camel2under(camel_string=-1)




def test_49():
    var_42 = strutils_.unwrap_text(text="{\\2\\radius")
    assert var_42 == "{\\2\\radius"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


@pytest.mark.xfail(strict=True)
def test_50():
    strutils_.args2sh(args={False, -3513}, sep={False, -2466, True})




def test_52():
    var_16 = strutils_.ordinalize(
        number=complex(638.6, 873.8), ext_only={-1196, "zk]f%/G(u\x0ccX.mW=~", 1867}
    )
    assert var_16 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


@pytest.mark.xfail(strict=True)
def test_53():
    var_42 = strutils_.HTMLTextExtractor()
    assert var_42.strict is False
    assert var_42.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_42.handle_charref(number=("k",))






@pytest.mark.xfail(strict=True)
def test_56():
    var_16 = strutils_.ordinalize(number=strutils_.escape_shell_args, ext_only=-3347)
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_17 = strutils_.pluralize(word=var_16)
    assert var_17 == ""
    var_18 = "&lg\n)|4hrs-cmd"
    strutils_.removeprefix(text=True, prefix=var_18)


def test_57():
    var_17 = strutils_.pluralize(word="shsobjsmonthswais")
    assert var_17 == "shsobjsmonthswaises"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_58():
    strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_42 = strutils_.ordinalize(number=2198.11, ext_only=None)
    assert var_42 == "2198.11th"
    strutils_.find_hashtags(string=var_42)
    var_43 = strutils_.strip_ansi(text=var_42)
    assert var_43 == "2198.11th"








def test_62():
    var_44 = strutils_.escape_shell_args(
        args={
            "Dyy": -1140.05,
            "~-._0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz": 1519,
            "Gets a basic :class:`dict` of the items in this dictionary. Keys\n        are the same as the OMD, values are the most recently inserted\n        values for each key.\n\n        Setting the *multi* arg to ``True`` is yields the same\n        result as calling :class:`dict` on the OMD, except that all the\n        value lists are copies that can be safely mutated.\n        ": 52.09,
        },
        sep=set(),
    )
    assert (
        var_44
        == 'Dyy ~-._0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz "Gets a basic :class:`dict` of the items in this dictionary. Keys\n        are the same as the OMD, values are the most recently inserted\n        values for each key.\n\n        Setting the *multi* arg to ``True`` is yields the same\n        result as calling :class:`dict` on the OMD, except that all the\n        value lists are copies that can be safely mutated.\n        "'
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_55 = strutils_.multi_replace(text=var_44, sub_map={"7$/z6\\+0j|r2>Lk", var_44})
    assert (
        var_55
        == 'yyy ~-._0123456$89ABCyEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz "Gets a basic :class:`dict` of the items in this dictionary. Keys\n        are the same as the OMy, values are the most recently inserted\n        values for each key.\n\n        Setting the *multi* arg to ``True`` is yields the same\n        result as calling :class:`dict` on the OMy, except that all the\n        value lists are copies that can be safely mutated.\n        "'
    )


@pytest.mark.xfail(strict=True)
def test_63():
    var_7 = strutils_.ordinalize(number=0)
    assert var_7 == "0th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    strutils_.complement_int_list(range_string=var_7, delim=None, range_delim=var_7)












def test_69():
    var_21 = strutils_.pluralize(word="C")
    assert var_21 == "CS"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


@pytest.mark.xfail(strict=True)
def test_70():
    var_39 = strutils_.slugify(text="8D?AySF{>^W|")
    assert var_39 == "8d_aysf_w"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_39.handle_entityref(name=var_39)












@pytest.mark.xfail(strict=True)
def test_76():
    var_7 = strutils_.ordinalize(number=[])
    assert var_7 == "[]"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_10 = strutils_.slugify(text=var_7, delim=var_7)
    assert var_10 == "[]"
    strutils_.bytes2human(nbytes=var_10)














@pytest.mark.xfail(strict=True)
def test_83():
    var_46 = strutils_.unit_len(sized_iterable="W'bYx.,El")
    assert var_46 == "9 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_47 = strutils_.complement_int_list(
        range_string=var_46, delim=var_46, range_delim=var_46
    )
    assert var_47 == ""
    var_48 = strutils_.complement_int_list
    strutils_.complement_int_list(range_string=var_47, range_end=var_48)




def test_85():
    var_46 = strutils_.asciify(
        text="read %s bytes without finding delimiter: %r.W.Check if a string or bytestring, *text*, is composed of ascii\n    characters only. Raises :exc:`ValueError` if argument is not text.\n\n    Args:\n        text (str): The string to be checked.\n\n    >>> is_ascii('Beyoncé')\n    False\n    >>> is_ascii('Beyonce')\n    True\n    ",
        ignore={},
    )
    assert (
        var_46
        == b"read %s bytes without finding delimiter: %r.W.Check if a string or bytestring, *text*, is composed of ascii\n    characters only. Raises :exc:`ValueError` if argument is not text.\n\n    Args:\n        text (str): The string to be checked.\n\n    >>> is_ascii('Beyonce')\n    False\n    >>> is_ascii('Beyonce')\n    True\n    "
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_47 = strutils_.format_int_list(int_list=var_46)
    assert (
        var_47
        == "10,32,37,39-42,44,46,58,62,65-67,69-70,82,84,86-87,95-105,107-112,114-117,119-121"
    )


def test_86():
    var_2 = strutils_.format_int_list(int_list=b"P$\t\xb23c\xe6\x0f\xbc6\x96\xdc\xfcv")
    assert var_2 == "9,15,36,51,54,80,99,118,150,178,188,220,230,252"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_16 = strutils_.strip_ansi(text=var_2)
    assert var_16 == "9,15,36,51,54,80,99,118,150,178,188,220,230,252"
    var_15 = strutils_.slugify(text=set(), lower=False, ascii=3406)
    assert var_15 == b""
    var_13 = strutils_.complement_int_list(range_string=var_2)
    assert (
        var_13
        == "0-8,10-14,16-35,37-50,52-53,55-79,81-98,100-117,119-149,151-177,179-187,189-219,221-229,231-251"
    )




@pytest.mark.xfail(strict=True)
def test_88():
    var_21 = strutils_.pluralize(word="Y")
    assert var_21 == "YS"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    strutils_.singularize(word=complex(436.913863, 922.805809))


@pytest.mark.xfail(strict=True)
def test_89():
    var_21 = strutils_.pluralize(word="DU^B-AE")
    assert var_21 == "DU^B-AES"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_29 = strutils_.singularize(word=var_21)
    assert var_29 == "DU^B-AE"
    strutils_.split_punct_ws(text=4.0)


@pytest.mark.xfail(strict=True)
def test_90():
    var_18 = strutils_.ordinalize(number=2)
    assert var_18 == "2nd"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_25 = strutils_.HTMLTextExtractor()
    assert var_25.strict is False
    assert var_25.convert_charrefs is True
    var_25.handle_charref(number="x")


@pytest.mark.xfail(strict=True)
def test_91():
    var_60 = strutils_.bytes2human(nbytes=-3521.49)
    assert var_60 == "-3K"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_61 = strutils_.HTMLTextExtractor()
    assert var_61.strict is False
    assert var_61.convert_charrefs is True
    var_61.handle_charref(number="XFbjods\"'$6T.,#X]H*")




