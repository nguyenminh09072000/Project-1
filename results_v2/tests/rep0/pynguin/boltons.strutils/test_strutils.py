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


def test_1():
    strutils_.is_ascii(
        text=b"\xca\xc1\xbd\xcf\x93\xb2\xdc\xfa\xea\xf0\x9f\x1acx\x16\xc0"
    )
    assert len(strutils_.DEACCENT_MAP) == 116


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


def test_4():
    strutils_.MultiReplace(sub_map=[])
    assert len(strutils_.DEACCENT_MAP) == 116


def test_5():
    var_11 = strutils_.unit_len(sized_iterable=[])
    assert len(strutils_.DEACCENT_MAP) == 116
    strutils_.escape_shell_args(args=var_11, sep=-1394.72)
    strutils_.find_hashtags(string=var_11)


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


def test_8():
    var_23 = strutils_.singularize(word="V%Qu")
    assert len(strutils_.DEACCENT_MAP) == 116
    strutils_.slugify(text=var_23)


def test_9():
    strutils_.unit_len(sized_iterable=set(), unit_noun="item")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_10():
    strutils_.a10n(string=b"\x95\x08t\x06")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_11():
    strutils_.asciify(
        text="quStrips tags from HTML text, returning markup-free text. Also, does\n    a best effort replacement of entities like \"&nbsp;\"\n\n    >>> r = html2text(u'<a href=\"#\">Test &amp;<em>(Δ&#x03b7;&#956;&#x03CE;)</em></a>')\n    >>> r == u'Test &(Δημώ)'\n    True\n    uoverwrite_partuwatch",
        ignore=-1498,
    )
    assert len(strutils_.DEACCENT_MAP) == 116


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


def test_14():
    strutils_.under2camel(
        under_string="syllabus,error reading object #%s around byte %s in %s"
    )
    assert len(strutils_.DEACCENT_MAP) == 116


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


def test_19():
    strutils_.singularize(word="V%Qu")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_20():
    var_11 = strutils_.slugify(text={})
    assert var_11 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_21():
    var_11 = strutils_.unit_len(sized_iterable=b"\x16{5\x04")
    assert var_11 == "4 items"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_22():
    strutils_.singularize(word="&lg\n)|4HrS")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_23():
    strutils_.singularize(word="5G")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_41 = strutils_.HTMLTextExtractor()
    var_41.handle_data(d=complex(-923.9, 2365.458))


def test_24():
    strutils_.int_ranges_from_int_list(range_string="")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_25():
    var_17 = strutils_.strip_ansi(text="261")
    assert len(strutils_.DEACCENT_MAP) == 116
    strutils_.int_ranges_from_int_list(range_string=var_17)


def test_26():
    var_16 = strutils_.ordinalize(number=1729.22)
    assert var_16 == "1729.22nd"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_27():
    strutils_.is_uuid(obj=True)
    assert len(strutils_.DEACCENT_MAP) == 116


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


def test_32():
    strutils_.escape_shell_args(args={})
    assert len(strutils_.DEACCENT_MAP) == 116


def test_33():
    var_42 = strutils_.escape_shell_args(
        args={"unicode_wide": "`,", "namedtuple_%s": -1417}
    )
    assert var_42 == "unicode_wide namedtuple_%s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


def test_34():
    strutils_.bytes2human(nbytes=-3758.04)
    assert len(strutils_.DEACCENT_MAP) == 116


def test_35():
    strutils_.escape_shell_args(
        args={"no ceil options greater than or equal to: %r": 0.25}
    )
    assert len(strutils_.DEACCENT_MAP) == 116


def test_36():
    strutils_.escape_shell_args(args='h~#RVGfVE\rNAE2_\tlR"')
    assert len(strutils_.DEACCENT_MAP) == 116


def test_37():
    var_46 = strutils_.asciify(
        text="read %s bytes without finding delimiter: %r.W.Check if a string or bytestring, *text*, is composed of ascii\n    characters only. Raises :exc:`ValueError` if argument is not text.\n\n    Args:\n        text (str): The string to be checked.\n\n    >>> is_ascii('Beyoncé')\n    False\n    >>> is_ascii('Beyonce')\n    True\n    ",
        ignore={},
    )
    assert (
        var_46
        == b"read %s bytes without finding delimiter: %r.W.Check if a string or bytestring, *text*, is composed of ascii\n    characters only. Raises :exc:`ValueError` if argument is not text.\n\n    Args:\n        text (str): The string to be checked.\n\n    >>> is_ascii('Beyonce')\n    False\n    >>> is_ascii('Beyonce')\n    True\n    "
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


@pytest.mark.xfail(strict=True)
def test_38():
    strutils_.asciify(text=True)


def test_39():
    var_13 = strutils_.MultiReplace(sub_map={"\nH4&^t2=6#=`81Be", "e'[4PPpd6#d"})
    assert var_13.group_map == {"group0": "'", "group1": "H"}
    assert var_13.combined_pattern == re.compile("(?P<group0>e)|(?P<group1>\\\n)")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_40():
    var_43 = strutils_.strip_ansi(text="nSRs6\r")
    assert var_43 == "nSRs6\r"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    var_44 = strutils_.HTMLTextExtractor()
    assert var_44.strict is False
    assert var_44.convert_charrefs is True


def test_41():
    lambda *args, **kwargs: True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_28 = "Like :meth:`str.splitlines`, but returns an iterator of lines\n    instead of a list. Also similar to :meth:`file.next`, as that also\n    lazily reads and yields lines from a file.\n\n    This function works with a variety of line endings, but as always,\n    be careful when mixing line endings within a file.\n\n    >>> list(iter_splitlines('\\nhi\\nbye\\n'))\n    ['', 'hi', 'bye', '']\n    >>> list(iter_splitlines('\\r\\nhi\\rbye\\r\\n'))\n    ['', 'hi', 'bye', '']\n    >>> list(iter_splitlines(''))\n    []\n    "
    var_29 = strutils_.removeprefix(text=var_28, prefix=var_28)
    assert var_29 == ""
    var_25 = strutils_.HTMLTextExtractor()
    assert var_25.strict is False
    assert var_25.convert_charrefs is True
    var_26 = var_25.get_text()
    assert var_26 == ""


def test_42():
    var_2 = strutils_.format_int_list(int_list={})
    assert var_2 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_43():
    var_2 = strutils_.format_int_list(
        int_list=b"\xfc\xb2\xa7\x85\x8b\\\xe3\xee\xc7\xa6T?\x8a\x1b\xd7",
        delim_space=["c", -1986.61],
    )
    assert (
        var_2 == "27, 63, 84, 92, 133, 138-139, 166-167, 178, 199, 215, 227, 238, 252"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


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


def test_46():
    {
        "Create an :class:`ExceptionInfo` object from the current exception\n        being handled, by way of :func:`sys.exc_info`. Will raise an\n        exception if no exception is currently being handled.\n        ": -693.26,
        "JSONLIterator": "I",
        "ordinalize": -807.38,
        '^File "(?P<filepath>.+)", line (?P<lineno>\\d+)': 6100,
    }
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_29 = strutils_.removeprefix(text="Nxrwxx6", prefix="\nN")
    assert var_29 == "Nxrwxx6"


@pytest.mark.xfail(strict=True)
def test_47():
    strutils_.camel2under(camel_string=-1)


def test_48():
    var_17 = strutils_.strip_ansi(text=b"\n")
    assert var_17 == b"\n"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_49():
    var_42 = strutils_.unwrap_text(text="{\\2\\radius")
    assert var_42 == "{\\2\\radius"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")


@pytest.mark.xfail(strict=True)
def test_50():
    strutils_.args2sh(args={False, -3513}, sep={False, -2466, True})


def test_51():
    var_23 = strutils_.format_int_list(
        int_list=b"\x95\xd4\xa2\x94\xbc\x8f}\xda\x81\xe3't\xf6\xbc\x8a\xae`F\x17"
    )
    assert (
        var_23 == "23,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,246"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_34 = strutils_.slugify(text=var_23, delim=var_23, lower=b"", ascii=var_23)
    assert (
        var_34
        == b"2323,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,2463923,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,2467023,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,2469623,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24611623,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24612523,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24612923,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24613823,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24614323,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24614823,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24614923,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24616223,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24617423,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24618823,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24621223,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24621823,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,24622723,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,246246"
    )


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


def test_54():
    var_11 = strutils_.unit_len(sized_iterable=(True,))
    assert var_11 == "1 item"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_55():
    var_37 = strutils_.MultiReplace(
        sub_map={" ": False, "parse_int_list": "", "Table": True}
    )
    assert var_37.group_map == {"group0": False, "group1": "", "group2": True}
    assert var_37.combined_pattern == re.compile(
        "(?P<group0>\\ )|(?P<group1>parse_int_list)|(?P<group2>Table)"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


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


def test_59():
    var_14 = strutils_.cardinalize(
        unit_noun="dYY", count=complex(-5060.241, 1484.11723)
    )
    assert var_14 == "dyies"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_60():
    var_7 = strutils_.ordinalize(number=0)
    assert var_7 == "0th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_61():
    var_44 = strutils_.escape_shell_args(args='"G,c\x0cb&Q$6<qGQ')
    assert var_44 == '\\" G , c \x0c b & Q $ 6 < q G Q'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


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


def test_64():
    var_44 = strutils_.escape_shell_args(args="'F,$(1\\!d(iNk}j")
    assert var_44 == "' F , $ ( 1 \\ ! d ( i N k } j"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_65():
    var_44 = strutils_.escape_shell_args(
        args={
            "got invalid chars %r in permission specification %r, expected empty string or one or more of %r": "%0jH\n{:{b`O",
            "({{)|(}})|({[:!.\\[}])": "8aQBPecoM)Nbq.",
        }
    )
    assert (
        var_44
        == '"got invalid chars %r in permission specification %r, expected empty string or one or more of %r" ({{)|(}})|({[:!.\\[}])'
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_66():
    var_21 = strutils_.pluralize(word="3 3:Nz\x0b+4\r")
    assert var_21 == "3 3:Nz\x0b+4S"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_67():
    var_23 = strutils_.singularize(word="")
    assert var_23 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_68():
    var_68 = strutils_.unwrap_text(
        text="\n-Implements a one-to-one mapping dictionary. In addition to\n    inheriting from and behaving exactly like the builtin\n    :class:`dict`, all values are automatically added as keys on a\n    reverse mapping, available as the `inv` attribute. This\n    arrangement keeps key and value namespaces distinct.\n\n    Basic operations are intuitive:\n\n    >>> oto = OneToOne({'a': 1, 'b': 2})\n    >>> print(oto['a'])\n    1\n    >>> print(oto.inv[1])\n    a\n    >>> len(oto)\n    2\n\n    Overwrites happens in both directions:\n\n    >>> oto.inv[1] = 'c'\n    >>> print(oto.get('a'))\n    None\n    >>> len(oto)\n    2\n\n    For a very similar project, with even more one-to-one\n    functionality, check out `bidict <https://github.com/jab/bidict>`_.\n    "
    )
    assert (
        var_68
        == "\n\n-Implements a one-to-one mapping dictionary. In addition to inheriting from and behaving exactly like the builtin :class:`dict`, all values are automatically added as keys on a reverse mapping, available as the `inv` attribute. This arrangement keeps key and value namespaces distinct.\n\nBasic operations are intuitive:\n\n>>> oto = OneToOne({'a': 1, 'b': 2}) >>> print(oto['a']) 1 >>> print(oto.inv[1]) a >>> len(oto) 2\n\nOverwrites happens in both directions:\n\n>>> oto.inv[1] = 'c' >>> print(oto.get('a')) None >>> len(oto) 2\n\nFor a very similar project, with even more one-to-one functionality, check out `bidict <https://github.com/jab/bidict>`_."
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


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


def test_71():
    var_46 = strutils_.unit_len(sized_iterable=b"\x9ey\xb9,\xb7", unit_noun="0")
    assert var_46 == "5 0s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_47 = strutils_.complement_int_list(
        range_string=var_46, delim=var_46, range_delim=var_46
    )
    assert var_47 == ""


def test_72():
    var_23 = strutils_.singularize(word="scarves")
    assert var_23 == "scarf"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_73():
    var_17 = strutils_.strip_ansi(text=b"\n")
    assert var_17 == b"\n"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_21 = strutils_.HTMLTextExtractor()
    assert var_21.strict is False
    assert var_21.convert_charrefs is True
    var_22 = var_21.get_text()
    strutils_.ordinalize(number=var_21)
    var_25 = strutils_.ordinalize(number=var_22)
    assert var_25 == ""


def test_74():
    var_23 = []
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_34 = strutils_.slugify(text=var_23)
    var_36 = strutils_.under2camel(under_string=var_34)
    assert var_36 == "_"


def test_75():
    var_45 = strutils_.indent(text=";?VG%\x0c%\x0b~`g", margin="nK_WB#edO;6\x0bBY")
    assert var_45 == "nK_WB#edO;6\x0bBY;?VG%\nnK_WB#edO;6\x0bBY%\nnK_WB#edO;6\x0bBY~`g"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


@pytest.mark.xfail(strict=True)
def test_76():
    var_7 = strutils_.ordinalize(number=[])
    assert var_7 == "[]"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_10 = strutils_.slugify(text=var_7, delim=var_7)
    assert var_10 == "[]"
    strutils_.bytes2human(nbytes=var_10)


def test_77():
    var_45 = strutils_.indent(
        text='T.v.DYY ~-._0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEFGHIJKLMNOPQRSTUVWXYZ "GETS A BASIC :CLASS:`DICT` OF THE ITEMS IN THIS DICTIONARY. KEYS\n        ARE THE SAME AS THE OMD, VALUES ARE THE MOST RECENTLY INSERTED\n        VALUES FOR EACH KEY.\n\n        SETTING THE *MULTI* ARG TO ``TRUE`` IS YIELDS THE SAME\n        RESULT AS CALLING :CLASS:`DICT` ON THE OMD, EXCEPT THAT ALL THE\n        VALUE LISTS ARE COPIES THAT CAN BE SAFELY MUTATED.\n        "',
        margin="yL\x0b",
    )
    assert (
        var_45
        == 'yL\x0bT.v.DYY ~-._0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEFGHIJKLMNOPQRSTUVWXYZ "GETS A BASIC :CLASS:`DICT` OF THE ITEMS IN THIS DICTIONARY. KEYS\nyL\x0b        ARE THE SAME AS THE OMD, VALUES ARE THE MOST RECENTLY INSERTED\nyL\x0b        VALUES FOR EACH KEY.\n\nyL\x0b        SETTING THE *MULTI* ARG TO ``TRUE`` IS YIELDS THE SAME\nyL\x0b        RESULT AS CALLING :CLASS:`DICT` ON THE OMD, EXCEPT THAT ALL THE\nyL\x0b        VALUE LISTS ARE COPIES THAT CAN BE SAFELY MUTATED.\nyL\x0b        "'
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_78():
    var_21 = strutils_.pluralize(word="hypothesis")
    assert var_21 == "hypotheses"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_79():
    var_23 = strutils_.singularize(word="shsobjsmonthswaiseses")
    assert var_23 == "shsobjsmonthswaises"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_80():
    var_21 = strutils_.pluralize(word="o")
    assert var_21 == "os"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_29 = strutils_.cardinalize(unit_noun=var_21, count=set())
    assert var_29 == "oses"
    var_33 = strutils_.unit_len(sized_iterable=var_21, unit_noun=var_29)
    assert var_33 == "2 oses"


def test_81():
    var_44 = strutils_.singularize(word="shrinkuser\np.manytomanies")
    assert var_44 == "shrinkuser\np.manytomany"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_82():
    var_21 = strutils_.pluralize(word="o")
    assert var_21 == "os"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_29 = strutils_.singularize(word=var_21)
    assert var_29 == "o"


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


def test_84():
    var_21 = strutils_.pluralize(word="hypothesis")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_37 = strutils_.cardinalize(
        unit_noun=var_21,
        count={
            "p.manytomany": 'o"ri9kjA[zW?Qh',
            "    {name} = _property(_itemgetter({index:d}), doc='Alias for field {index:d}')\n": -1238,
            "^[~^ ]*$": False,
        },
    )
    assert var_37 == "hypotheses"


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


def test_87():
    var_17 = strutils_.strip_ansi(text=b"\n")
    assert var_17 == b"\n"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_34 = strutils_.format_int_list(
        int_list=b"\x90[$\xf1\xd8S%%\xad\xe2\x84`\xecd\xea\xbeS", delim_space=True
    )
    assert (
        var_34 == "36-37, 83, 91, 96, 100, 132, 144, 173, 190, 216, 226, 234, 236, 241"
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


def test_92():
    strutils_.unwrap_text(
        text="non-zero flags not supported: %r.expected trailing ',' after message.tooth.d~()|drt#s]",
        ending=None,
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116


def test_93():
    var_23 = strutils_.ordinalize(number=3)
    assert var_23 == "3rd"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 116
    var_30 = strutils_.singularize(word="genus")
    assert var_30 == "genus"
