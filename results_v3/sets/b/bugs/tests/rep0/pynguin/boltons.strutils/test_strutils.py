#  This file was automatically generated using Pynguin.

import pytest
import sys
import boltons.strutils

strutils_ = sys.modules["boltons.strutils"]
import re


def test_0():
    var_11 = strutils_.slugify(text=None)
    assert var_11 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_1():
    var_42 = strutils_.is_ascii(text=b"\xcd\x832_\xa5\xc0\x89")
    assert var_42 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_2():
    var_0 = strutils_.HTMLTextExtractor()
    assert var_0.strict is False
    assert var_0.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_0.handle_entityref(
        name={"%s expected at most 1 argument, got %s": -80.02, "://": ")Q|v\t7\tB+cI"}
    )


@pytest.mark.xfail(strict=True)
def test_3():
    var_25 = strutils_.pluralize(word="m")
    assert var_25 == "mes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_26 = strutils_.singularize(word=var_25)
    assert var_26 == "m"
    var_27 = strutils_.HTMLTextExtractor()
    assert var_27.strict is False
    assert var_27.convert_charrefs is True
    var_27.handle_entityref(name=var_27)


def test_4():
    var_27 = strutils_.MultiReplace(sub_map=["QYc"])
    assert var_27.group_map == {"group0": "Y"}
    assert var_27.combined_pattern == re.compile("(?P<group0>Q)")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_5():
    strutils_.find_hashtags(
        string="Exception inheriting from :exc:`ValueError`, raised when failing to\n    parse a URL. Mostly raised on invalid ports and IPv6 addresses.\n    "
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_6():
    var_39 = strutils_.HTMLTextExtractor()
    assert var_39.strict is False
    assert var_39.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_7():
    strutils_.multi_replace(text="+a\x0bnKB", sub_map=-958.63)


def test_8():
    with pytest.raises(ValueError):
        strutils_.is_ascii(text=None)


def test_9():
    var_11 = strutils_.slugify(
        text="Remove all values under key *k*, returning them in the form of\n        a list. Raises :exc:`KeyError` if the key is not present and no\n        *default* is provided.\n        0s0In the spirit of :func:`range` and :func:`xrange`, the `daterange`\n    generator that yields a sequence of :class:`~datetime.date`\n    objects, starting at *start*, incrementing by *step*, until *stop*\n    is reached.\n\n    When *inclusive* is True, the final date may be *stop*, **if**\n    *step* falls evenly on it. By default, *step* is one day. See\n    details below for many more details.\n\n    Args:\n        start (datetime.date): The starting date The first value in\n            the sequence.\n        stop (datetime.date): The stopping date. By default not\n            included in return. Can be `None` to yield an infinite\n            sequence.\n        step (int): The value to increment *start* by to reach\n            *stop*. Can be an :class:`int` number of days, a\n            :class:`datetime.timedelta`, or a :class:`tuple` of integers,\n            `(year, month, day)`. Positive and negative *step* values\n            are supported.\n        inclusive (bool): Whether or not the *stop* date can be\n            returned. *stop* is only returned when a *step* falls evenly\n            on it.\n\n    >>> christmas = date(year=2015, month=12, day=25)\n    >>> boxing_day = date(year=2015, month=12, day=26)\n    >>> new_year = date(year=2016, month=1,  day=1)\n    >>> for day in daterange(christmas, new_year):\n    ...     print(repr(day))\n    datetime.date(2015, 12, 25)\n    datetime.date(2015, 12, 26)\n    datetime.date(2015, 12, 27)\n    datetime.date(2015, 12, 28)\n    datetime.date(2015, 12, 29)\n    datetime.date(2015, 12, 30)\n    datetime.date(2015, 12, 31)\n    >>> for day in daterange(christmas, boxing_day):\n    ...     print(repr(day))\n    datetime.date(2015, 12, 25)\n    >>> for day in daterange(date(2017, 5, 1), date(2017, 8, 1),\n    ...                      step=(0, 1, 0), inclusive=True):\n    ...     print(repr(day))\n    datetime.date(2017, 5, 1)\n    datetime.date(2017, 6, 1)\n    datetime.date(2017, 7, 1)\n    datetime.date(2017, 8, 1)\n\n    *Be careful when using stop=None, as this will yield an infinite\n    sequence of dates.*\n    0s"
    )
    assert (
        var_11
        == "remove_all_values_under_key_k_returning_them_in_the_form_of_a_list_raises_exc_keyerror_if_the_key_is_not_present_and_no_default_is_provided_0s0in_the_spirit_of_func_range_and_func_xrange_the_daterange_generator_that_yields_a_sequence_of_class_datetime_date_objects_starting_at_start_incrementing_by_step_until_stop_is_reached_when_inclusive_is_true_the_final_date_may_be_stop_if_step_falls_evenly_on_it_by_default_step_is_one_day_see_details_below_for_many_more_details_args_start_datetime_date_the_starting_date_the_first_value_in_the_sequence_stop_datetime_date_the_stopping_date_by_default_not_included_in_return_can_be_none_to_yield_an_infinite_sequence_step_int_the_value_to_increment_start_by_to_reach_stop_can_be_an_class_int_number_of_days_a_class_datetime_timedelta_or_a_class_tuple_of_integers_year_month_day_positive_and_negative_step_values_are_supported_inclusive_bool_whether_or_not_the_stop_date_can_be_returned_stop_is_only_returned_when_a_step_falls_evenly_on_it_christmas_date_year_2015_month_12_day_25_boxing_day_date_year_2015_month_12_day_26_new_year_date_year_2016_month_1_day_1_for_day_in_daterange_christmas_new_year_print_repr_day_datetime_date_2015_12_25_datetime_date_2015_12_26_datetime_date_2015_12_27_datetime_date_2015_12_28_datetime_date_2015_12_29_datetime_date_2015_12_30_datetime_date_2015_12_31_for_day_in_daterange_christmas_boxing_day_print_repr_day_datetime_date_2015_12_25_for_day_in_daterange_date_2017_5_1_date_2017_8_1_step_0_1_0_inclusive_true_print_repr_day_datetime_date_2017_5_1_datetime_date_2017_6_1_datetime_date_2017_7_1_datetime_date_2017_8_1_be_careful_when_using_stop_none_as_this_will_yield_an_infinite_sequence_of_dates_0s"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_10():
    var_19 = strutils_.cardinalize(unit_noun='Ir[;";a2]c`=9cVC\rrx', count={})
    assert var_19 == 'ir[;";a2]c`=9cvc\rrxes'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_11():
    var_5 = strutils_.a10n(
        string=', should be 0, 1, or 2)~overwrite~The number of items in this Stats object. Returns the same as\n        :func:`len` on a Stats object, but provided for pandas terminology\n        parallelism.\n\n        >>> Stats(range(20)).count\n        20\n        ~", line '
    )
    assert var_5 == ",254 "
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_6 = strutils_.HTMLTextExtractor()
    assert var_6.strict is False
    assert var_6.convert_charrefs is True
    var_6.handle_data(data=complex(627.1386514, -1834.98706))


def test_12():
    var_43 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_45 = var_43.__missing__(key=True)
    assert var_45 is True


@pytest.mark.xfail(strict=True)
def test_13():
    strutils_.gunzip_bytes(bytestring=0.15)


def test_14():
    strutils_.a10n(string=set())
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_15():
    var_23 = strutils_.HTMLTextExtractor()
    assert var_23.strict is False
    assert var_23.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_27 = strutils_.ordinalize(number=-2524.49)
    assert var_27 == "-2524.49th"
    var_28 = strutils_.under2camel(under_string=var_27)
    assert var_28 == "-2524.49th"


def test_16():
    var_21 = strutils_.HTMLTextExtractor()
    assert var_21.strict is False
    assert var_21.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_22 = var_21.get_text()
    assert var_22 == ""


def test_17():
    var_25 = strutils_.format_int_list(
        int_list=b"kB\xec\xbdL\x16\xaf|B?OEF", delim_space=set()
    )
    assert var_25 == "22,63,66,69-70,76,79,107,124,175,189,236"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_28 = strutils_.html2text(html=var_25)
    assert var_28 == "22,63,66,69-70,76,79,107,124,175,189,236"


@pytest.mark.xfail(strict=True)
def test_18():
    var_0 = strutils_.unwrap_text(text="5,s")
    assert var_0 == "5,s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.gzip_bytes(bytestring=var_0)


def test_19():
    var_37 = strutils_.indent(text="\nbdelb.b*", margin="UP=g\tk$K8mq](\x0c/\x0ct")
    assert var_37 == "\nUP=g\tk$K8mq](\x0c/\x0ctbdelb.b*"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_20():
    var_42 = strutils_.singularize(word="oO7")
    assert var_42 == "oO7"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_21():
    var_38 = strutils_.unit_len(sized_iterable={-3736, -1})
    assert var_38 == "2 itemes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_22():
    var_48 = strutils_.MultiReplace(sub_map=[",\\mN0GAuP~],u[U2sP"])
    assert var_48.combined_pattern == re.compile("(?P<group0>,)")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_49 = var_48.sub(
        text='D6KE ^"\\,Stores the ``rwx``-formatted *group* permission.'
    )
    assert var_49 == 'D6KE ^"\\\\Stores the ``rwx``-formatted *group* permission.'


def test_23():
    var_19 = strutils_.cardinalize(unit_noun="item", count="{,(Qm|QO;4h`BvA")
    assert var_19 == "itemes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_24():
    var_25 = strutils_.format_int_list(
        int_list=(), delim=b"\xee\xac\xfa\xb2*/\xc3\xaf\xd6\x86\xb6\xf4"
    )
    assert var_25 == b""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_25():
    var_42 = strutils_.format_int_list(
        int_list=b"\x95\xd4\xa2\x94\xbc\x8f}\xda\x81\xe3't\xf6\xbc\x8a\xae`F\x17"
    )
    assert (
        var_42 == "23,39,70,96,116,125,129,138,143,148-149,162,174,188,212,218,227,246"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_26():
    var_38 = strutils_.HTMLTextExtractor()
    assert var_38.strict is False
    assert var_38.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_38.handle_charref(number="wZ#SDqY")


def test_27():
    var_39 = strutils_.bytes2human(nbytes=True)
    assert var_39 == "1B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_51 = strutils_.complement_int_list(range_string=var_39, delim=var_39)
    assert var_51 == ""


@pytest.mark.xfail(strict=True)
def test_28():
    strutils_.complement_int_list(
        range_string="5;X;x", range_start=lambda *args, **kwargs: "j]"
    )


def test_29():
    var_26 = strutils_.strip_ansi(text="S*Ee")
    assert var_26 == "S*Ee"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_30():
    var_0 = strutils_.unwrap_text(text="5,s")
    assert var_0 == "5,s"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_31():
    var_52 = strutils_.unit_len(sized_iterable={})
    assert var_52 == "No itemes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_32():
    var_26 = strutils_.is_uuid(obj=strutils_.iter_splitlines)
    assert var_26 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_33():
    var_34 = strutils_.camel2under(camel_string="C yv1qr]\rY8lcRd")
    assert var_34 == "c yv1qr]\ry8lc_rd"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_34():
    var_43 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_43.__missing__(key=4.0)


@pytest.mark.xfail(strict=True)
def test_35():
    strutils_.asciify(text=b"0\x92\xf9\xf5\x17j\x91^|\x10\xa0\xbe\xd4X\xc23\xc0")


def test_36():
    var_19 = strutils_.cardinalize(unit_noun=4.0, count=True)
    assert var_19 == pytest.approx(4.0, abs=0.01, rel=0.01)
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_37():
    var_39 = strutils_.bytes2human(nbytes=False)
    assert var_39 == "0B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_38():
    var_13 = "g@xla6wJ03"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_14 = strutils_.removeprefix(text=var_13, prefix=var_13)
    assert var_14 == ""
    strutils_.DeaccenterDict()
    var_20 = lambda *args, **kwargs: "mrw2|c@V"
    strutils_.complement_int_list(range_string=var_20, delim=3)


def test_39():
    var_25 = strutils_.pluralize(word="Bits cannot represent negative values")
    assert var_25 == "bits cannot represent negative valuess"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_40():
    var_11 = strutils_.slugify(text="Zo}E5$#0fS9.4+]},}", lower=None)
    assert var_11 == "Zo_E5_0fS9_4"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_41():
    var_19 = strutils_.ordinalize(number="X", ext_only=[2521, 3])
    assert var_19 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_42():
    var_11 = strutils_.slugify(text=None, delim="x.:/?#[]@.m.x", lower=None)
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_21 = strutils_.pluralize(word=var_11)
    assert var_21 == ""
    with pytest.raises(ValueError):
        strutils_.escape_shell_args(args=var_21)


def test_43():
    var_26 = strutils_.strip_ansi(text=b"\x19W")
    assert var_26 == b"\x19W"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_44():
    with pytest.raises(ValueError):
        strutils_.escape_shell_args(args=b"\x9a")


def test_45():
    var_53 = strutils_.escape_shell_args(args=[], style=b"L\xcfj\xd2Y")
    assert var_53 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_46():
    var_25 = strutils_.pluralize(word="u6o/ry")
    assert var_25 == "u6o/ries"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_42 = strutils_.singularize(word=var_25)
    assert var_42 == "u6o/ry"
    var_43 = "Raised when receiving and the connection is unexpectedly closed\n    from the sending end. Raised from :class:`BufferedSocket`'s\n    :meth:`~BufferedSocket.peek`, :meth:`~BufferedSocket.recv_until`,\n    and :meth:`~BufferedSocket.recv_size`, and never from its\n    :meth:`~BufferedSocket.recv` or\n    :meth:`~BufferedSocket.recv_close`.\n    "
    var_44 = strutils_.removeprefix(text=var_42, prefix=var_43)
    assert var_44 == "u6o/ry"


def test_47():
    var_25 = strutils_.ordinalize(number=-3132.39)
    assert var_25 == "-3132.39th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_48():
    var_7 = strutils_.format_int_list(
        int_list=b"\xb2\x02\xef\xe7 H=f\x0c\x14&\xca\xa4\x7f\xee\x1dm\x1b\xb1"
    )
    assert var_7 == "2,12,20,27,29,32,38,61,72,102,109,127,164,177-178,202,231,238-239"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_49():
    var_42 = strutils_.format_int_list(int_list=(), delim_space=745.64)
    assert var_42 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_50():
    var_11 = strutils_.slugify(text=None, ascii="^YFnf\x0c'(HG<z")
    assert var_11 == b""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_51():
    var_46 = strutils_.args2cmd(
        args="}\x0c\x0b?RE/^q#a\ttUxwin321ssh1traceback (most recent call last):\n13x-xsh"
    )
    assert (
        var_46
        == "} \x0c \x0b ? R E / ^ q # a \t t U x w i n 3 2 1 s s h 1 t r a c e b a c k   ( m o s t   r e c e n t   c a l l   l a s t ) : \n 1 3 x - x s h"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_52():
    var_27 = strutils_.MultiReplace(sub_map={})
    assert var_27.combined_pattern == re.compile("")
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_53():
    var_39 = strutils_.bytes2human(nbytes=-1986.13)
    assert var_39 == "-2K"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_54():
    var_42 = strutils_.is_ascii(text="\x0c\tHSnN#q")
    assert var_42 is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_55():
    var_44 = strutils_.singularize(word=b"")
    assert var_44 == b""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_56():
    var_27 = strutils_.args2cmd(args={})
    assert var_27 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_57():
    var_19 = strutils_.ordinalize(number=())
    assert var_19 == "()"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_25 = strutils_.slugify(text=var_19, ascii=True)
    assert var_25 == b"_"
    with pytest.raises(ValueError):
        strutils_.escape_shell_args(args=var_19)


def test_58():
    var_25 = strutils_.pluralize(word="Xo+X.>/")
    assert var_25 == "Xo+X.>/Es"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_59():
    var_25 = strutils_.args2sh(
        args="expected upper bound (%r) >= lower bound (%r)", sep=-619.0
    )
    assert (
        var_25
        == "e x p e c t e d ' ' u p p e r ' ' b o u n d ' ' '(' % r ')' ' ' '>' = ' ' l o w e r ' ' b o u n d ' ' '(' % r ')'"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_60():
    var_19 = strutils_.ordinalize(number=1811)
    assert var_19 == "1811th"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.int_ranges_from_int_list(range_string="$jv?Uj7/NE-YXcQ}")


def test_61():
    var_25 = strutils_.pluralize(word="G0")
    assert var_25 == "G0ES"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_62():
    var_45 = strutils_.ordinalize(number=1)
    assert var_45 == "1st"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_63():
    var_44 = strutils_.singularize(word="*\\torpedoes")
    assert var_44 == "*\\torpedo"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_64():
    var_0 = "\x0cqJ:\n"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_1 = strutils_.removeprefix(text=var_0, prefix=var_0)
    var_2 = strutils_.slugify(text=var_1, lower=var_1)
    assert var_2 == ""
    var_3 = strutils_.under2camel(under_string=var_1)
    assert var_3 == "_"


def test_65():
    var_0 = strutils_.unwrap_text(
        text="Monitor an object for interactions. Whenever code calls a method,\n    gets an attribute, or sets an attribute, an event is called. By\n    default the trace output is printed, but a custom tracing *hook*\n    can be passed.\n\n    Args:\n       obj (object): New- or old-style object to be traced. Built-in\n           objects like lists and dicts also supported.\n       hook (callable): A function called once for every event. See\n           below for details.\n       which (str): One or more attribute names to trace, or a\n           function accepting attribute name and value, and returning\n           True/False.\n       events (str): One or more kinds of events to call *hook*\n           on. Expected values are ``['get', 'set', 'del', 'call',\n           'raise', 'return']``. Defaults to all events.\n       label (str): A name to associate with the traced object\n           Defaults to hexadecimal memory address, similar to repr.\n\n    The object returned is not the same object as the one passed\n    in. It will not pass identity checks. However, it will pass\n    :func:`isinstance` checks, as it is a new instance of a new\n    subtype of the object passed.\n\n    "
    )
    assert (
        var_0
        == "Monitor an object for interactions. Whenever code calls a method, gets an attribute, or sets an attribute, an event is called. By default the trace output is printed, but a custom tracing *hook* can be passed.\n\nArgs: obj (object): New- or old-style object to be traced. Built-in objects like lists and dicts also supported. hook (callable): A function called once for every event. See below for details. which (str): One or more attribute names to trace, or a function accepting attribute name and value, and returning True/False. events (str): One or more kinds of events to call *hook* on. Expected values are ``['get', 'set', 'del', 'call', 'raise', 'return']``. Defaults to all events. label (str): A name to associate with the traced object Defaults to hexadecimal memory address, similar to repr.\n\nThe object returned is not the same object as the one passed in. It will not pass identity checks. However, it will pass :func:`isinstance` checks, as it is a new instance of a new subtype of the object passed.\n\n"
    )
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_66():
    strutils_.args2sh(
        args={False, "Lt]TxHD`\tbZ~](Gk2", -3023.86},
        sep=b"\x85L\xcePy\xad\x86\xfa\xe8\xac",
    )


def test_67():
    var_45 = strutils_.ordinalize(number="")
    assert var_45 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_68():
    var_46 = strutils_.args2cmd(args={'Wv|)Df%"cu"3@'}, sep=[False, 1986.13])
    assert var_46 == 'Wv|)Df%\\"cu\\"3@'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_69():
    var_44 = strutils_.singularize(word="s")
    assert var_44 == ""
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_70():
    var_25 = strutils_.format_int_list(
        int_list=b"kB\xec\xbdL\x16\xaf|B?OEF", delim_space=set()
    )
    assert var_25 == "22,63,66,69-70,76,79,107,124,175,189,236"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_28 = strutils_.html2text(html=var_25)
    assert var_28 == "22,63,66,69-70,76,79,107,124,175,189,236"
    strutils_.complement_int_list(range_string=var_28, range_end=var_25)


def test_71():
    var_25 = strutils_.pluralize(word="m")
    assert var_25 == "mes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.int_ranges_from_int_list(range_string=var_25, delim=var_25)


def test_72():
    var_25 = strutils_.pluralize(word="scarf")
    assert var_25 == "scarves"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_73():
    var_25 = strutils_.pluralize(word="u6o/ry")
    assert var_25 == "u6o/ries"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_74():
    var_44 = strutils_.singularize(word="*\\torpedoes")
    assert var_44 == "*\\torpedo"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_59 = strutils_.escape_shell_args(args=var_44, style=var_44)
    assert var_59 == "* \\ t o r p e d o"


@pytest.mark.xfail(strict=True)
def test_75():
    strutils_.args2cmd(args={"gk36FTr\\DJ4=T=sh=umask", -2094.21})


def test_76():
    var_34 = strutils_.camel2under(camel_string="C yv1qr]\rY8lcRd")
    assert var_34 == "c yv1qr]\ry8lc_rd"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    strutils_.unwrap_text(text=var_34, ending=None)


def test_77():
    var_34 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_36 = var_34.__missing__(key=-1316)
    assert var_36 == -1316
    var_37 = var_34.__missing__(key=var_36)
    assert var_37 == -1316


def test_78():
    var_25 = strutils_.pluralize(word="u6o/ry")
    assert var_25 == "u6o/ries"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_42 = strutils_.singularize(word=var_25)
    assert var_42 == "u6o/ry"


def test_79():
    var_34 = strutils_.DeaccenterDict()
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_36 = var_34.__missing__(key=890)
    assert var_36 == 890


@pytest.mark.xfail(strict=True)
def test_80():
    var_25 = strutils_.pluralize(word='ip"$*\t!Y{ 3IRhC')
    assert var_25 == 'ip"$*\t!y{ 3irhces'
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_42 = strutils_.asciify(text=var_25)
    assert var_42 == b'ip"$*\t!y{ 3irhces'
    var_43 = strutils_.format_int_list(int_list=var_42)
    assert var_43 == "9,32-34,36,42,51,99,101,104-105,112,114-115,121,123"
    strutils_.bytes2human(nbytes=var_42)


def test_81():
    var_25 = strutils_.pluralize(word="bureaus")
    assert var_25 == "bureaus"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_40 = strutils_.HTMLTextExtractor()
    assert var_40.strict is False
    assert var_40.convert_charrefs is True
    var_40.handle_data(d=b"\x11\xb1\x9a\xde\xad\x10&\xf9\xceg@\x15A\x06t")
    assert var_40.result == [b"\x11\xb1\x9a\xde\xad\x10&\xf9\xceg@\x15A\x06t"]


def test_82():
    var_25 = strutils_.pluralize(word="s")
    assert var_25 == "ss"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_41 = strutils_.HTMLTextExtractor()
    assert var_41.strict is False
    assert var_41.convert_charrefs is True
    var_42 = var_41.get_text()
    assert var_42 == ""
    var_43 = strutils_.singularize(word=var_25)
    assert var_43 == "s"


@pytest.mark.xfail(strict=True)
def test_83():
    var_0 = "@l}ABUvp\r"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_1 = "radius"
    var_2 = strutils_.removeprefix(text=var_0, prefix=var_1)
    assert var_2 == "@l}ABUvp\r"
    var_3 = strutils_.iter_splitlines(text=var_0)
    var_4 = next(var_3)
    assert var_4 == "@l}ABUvp"
    var_5 = next(var_3)
    assert var_5 == ""
    var_6 = lambda *args, **kwargs: "V\t~Pvpa-Yb "
    strutils_.complement_int_list(
        range_string=var_6,
        range_end=b"F\xe9f\xde@\xfe\xc8\xbc\xcd\x9fE\x08B",
        range_delim=var_4,
    )


def test_84():
    var_25 = strutils_.pluralize(word="55}~,t(0aY")
    assert var_25 == "55}~,t(0ayes"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


def test_85():
    var_70 = strutils_.is_ascii(
        text="Along the same lines as builtins, :func:`all` and :func:`any`, and\n    similar to :func:`first`, ``one()`` returns the single object in\n    the given iterable *src* that evaluates to ``True``, as determined\n    by callable *key*. If unset, *key* defaults to :class:`bool`. If\n    no such objects are found, *default* is returned. If *default* is\n    not passed, ``None`` is returned.\n\n    If *src* has more than one object that evaluates to ``True``, or\n    if there is no object that fulfills such condition, return\n    *default*. It's like an `XOR`_ over an iterable.\n\n    >>> one((True, False, False))\n    True\n    >>> one((True, False, True))\n    >>> one((0, 0, 'a'))\n    'a'\n    >>> one((0, False, None))\n    >>> one((True, True), default=False)\n    False\n    >>> bool(one(('', 1)))\n    True\n    >>> one((10, 20, 30, 42), key=lambda i: i > 40)\n    42\n\n    See `Martín Gaitán's original repo`_ for further use cases.\n\n    .. _Martín Gaitán's original repo: https://github.com/mgaitan/one\n    .. _XOR: https://en.wikipedia.org/wiki/Exclusive_or\n\n    -sh"
    )
    assert var_70 is False
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47


@pytest.mark.xfail(strict=True)
def test_86():
    var_39 = strutils_.bytes2human(nbytes=True)
    assert var_39 == "1B"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_53 = strutils_.args2cmd(args=["g0.+0ox4\rD~<M\x0bcw7s", ""])
    assert var_53 == 'g0.+0ox4\rD~<M\x0bcw7s ""'
    strutils_.under2camel(under_string=())


@pytest.mark.xfail(strict=True)
def test_87():
    var_31 = strutils_.HTMLTextExtractor()
    assert var_31.strict is False
    assert var_31.convert_charrefs is True
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_31.handle_charref(
        number="X,3,Limit a value to a given range.\n\n    Args:\n        x (int or float): Number to be clamped.\n        lower (int or float): Minimum value for x.\n        upper (int or float): Maximum value for x.\n\n    The returned value is guaranteed to be between *lower* and\n    *upper*. Integers, floats, and other comparable types can be\n    mixed.\n\n    >>> clamp(1.0, 0, 5)\n    1.0\n    >>> clamp(-1.0, 0, 5)\n    0\n    >>> clamp(101.0, 0, 5)\n    5\n    >>> clamp(123, upper=5)\n    5\n\n    Similar to `numpy's clip`_ function.\n\n    .. _numpy's clip: http://docs.scipy.org/doc/numpy/reference/generated/numpy.clip.html\n\n    ,item"
    )


@pytest.mark.xfail(strict=True)
def test_88():
    var_25 = strutils_.format_int_list(
        int_list=b"kB\xec\xbdL\x16\xaf|B?OEF", delim_space=set()
    )
    assert var_25 == "22,63,66,69-70,76,79,107,124,175,189,236"
    assert strutils_.HASHTAG_RE == re.compile("(?:^|\\s)[＃#]{1}(\\w+)")
    assert len(strutils_.DEACCENT_MAP) == 47
    var_28 = strutils_.html2text(html=var_25)
    assert var_28 == "22,63,66,69-70,76,79,107,124,175,189,236"
    strutils_.complement_int_list(range_string=var_28, range_start=var_25)
