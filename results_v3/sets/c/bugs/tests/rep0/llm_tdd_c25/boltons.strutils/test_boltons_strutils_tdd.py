import re
import uuid

import pytest

from boltons.strutils import (
    MultiReplace,
    a10n,
    args2cmd,
    args2sh,
    asciify,
    bytes2human,
    camel2under,
    cardinalize,
    complement_int_list,
    escape_shell_args,
    find_hashtags,
    format_int_list,
    gunzip_bytes,
    gzip_bytes,
    html2text,
    indent,
    int_ranges_from_int_list,
    is_ascii,
    is_uuid,
    iter_splitlines,
    multi_replace,
    ordinalize,
    parse_int_list,
    pluralize,
    removeprefix,
    singularize,
    slugify,
    split_punct_ws,
    strip_ansi,
    under2camel,
    unit_len,
    unwrap_text,
)


# ---------------------------------------------------------------- camel2under

def test_camel2under_basic_camel_case():
    assert camel2under('BasicParseTest') == 'basic_parse_test'


# ---------------------------------------------------------------- under2camel

def test_under2camel_basic_underscored():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


# ------------------------------------------------------------------- slugify

def test_slugify_removes_punctuation_and_whitespace():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_custom_delimiter():
    assert slugify('First post! Hi!!!!~1    ', delim='-') == 'first-post-hi-1'


def test_slugify_lower_false_keeps_case():
    assert slugify('First post! Hi!!!!~1    ', lower=False) == 'First_post_Hi_1'


def test_slugify_ascii_flag_returns_ascii_bytes():
    assert slugify("Kurt Gödel's pretty cool.", ascii=True) == b'kurt_goedel_s_pretty_cool'


# --------------------------------------------------------------- split_punct_ws

def test_split_punct_ws_splits_on_punctuation_and_whitespace():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


# ------------------------------------------------------------------- unit_len

def test_unit_len_pluralizes_for_many_items():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_string_iterable():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_iterable_is_no_worries():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_default_noun_is_item():
    assert unit_len([1, 2]) == '2 items'


def test_unit_len_default_noun_singular():
    assert unit_len([1]) == '1 item'


# ------------------------------------------------------------------ ordinalize

def test_ordinalize_first():
    assert ordinalize(1) == '1st'


def test_ordinalize_second_and_third():
    assert ordinalize(2) == '2nd'
    assert ordinalize(3) == '3rd'


def test_ordinalize_fourth():
    assert ordinalize(4) == '4th'


def test_ordinalize_large_number():
    assert ordinalize(3694839230) == '3694839230th'


def test_ordinalize_numeric_string_input():
    assert ordinalize('3') == '3rd'


def test_ordinalize_non_digit_string_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_number_ending_in_five():
    assert ordinalize(1515) == '1515th'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'


# ----------------------------------------------------------------- cardinalize

def test_cardinalize_plural_for_five():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_plural_with_es_and_case_preserved():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_singular_for_one():
    assert cardinalize('vowel', 1) == 'vowel'


# ------------------------------------------------------------------ singularize

def test_singularize_chances():
    assert singularize('chances') == 'chance'


def test_singularize_preserves_title_case():
    assert singularize('Activities') == 'Activity'


def test_singularize_glasses():
    assert singularize('Glasses') == 'Glass'


def test_singularize_preserves_upper_case():
    assert singularize('FEET') == 'FOOT'


# ------------------------------------------------------------------- pluralize

def test_pluralize_regular_noun():
    assert pluralize('friend') == 'friends'


def test_pluralize_y_to_ies():
    assert pluralize('enemy') == 'enemies'


def test_pluralize_invariant_noun():
    assert pluralize('Sheep') == 'Sheep'


# ----------------------------------------------------------------- find_hashtags

def test_find_hashtags_ignores_url_anchor():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_multiple_hashtags():
    assert find_hashtags('#one and #two') == ['one', 'two']


def test_find_hashtags_fullwidth_hashmark():
    assert find_hashtags('\uff03tag') == ['tag']


# ------------------------------------------------------------------------ a10n

def test_a10n_abbreviation():
    assert a10n('abbreviation') == 'a10n'


def test_a10n_internationalization():
    assert a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert a10n('') == ''


# -------------------------------------------------------------------- strip_ansi

def test_strip_ansi_removes_escape_codes_from_str():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_bytes_returns_bytes():
    assert strip_ansi(b'\x1b[1mhi\x1b[0m') == b'hi'


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[1mhi\x1b[0m'))
    assert result == bytearray(b'hi')
    assert isinstance(result, bytearray)


# ----------------------------------------------------------------------- asciify

def test_asciify_deaccents_to_bytes():
    assert asciify('Beyoncé') == b'Beyonce'


def test_asciify_returns_bytes_type():
    assert isinstance(asciify('Beyoncé'), bytes)


# ----------------------------------------------------------------------- is_ascii

def test_is_ascii_false_for_accented_text():
    assert is_ascii('Beyoncé') is False


def test_is_ascii_true_for_plain_text():
    assert is_ascii('Beyonce') is True


def test_is_ascii_bytes_ascii_true():
    assert is_ascii(b'Beyonce') is True


def test_is_ascii_bytes_non_ascii_false():
    assert is_ascii('Beyoncé'.encode('utf-8')) is False


def test_is_ascii_non_text_raises_value_error():
    with pytest.raises(ValueError):
        is_ascii(123)


def test_is_ascii_none_raises_value_error():
    with pytest.raises(ValueError):
        is_ascii(None)


# ------------------------------------------------------------------ bytes2human

def test_bytes2human_kilobytes_rounded():
    assert bytes2human(128991) == '126K'


def test_bytes2human_megabytes_rounded():
    assert bytes2human(100001221) == '95M'


def test_bytes2human_zero_with_two_digits():
    assert bytes2human(0, 2) == '0.00B'


# -------------------------------------------------------------- complement_int_list

def test_complement_int_list_default_range():
    assert complement_int_list('1,3,5-8,10-11,15') == '0,2,4,9,12-14'


def test_complement_int_list_range_start_zero():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=0) == '0,2,4,9,12-14'


def test_complement_int_list_range_start_one():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=1) == '2,4,9,12-14'


def test_complement_int_list_range_start_two():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=2) == '2,4,9,12-14'


def test_complement_int_list_range_start_three():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=3) == '4,9,12-14'


def test_complement_int_list_range_end_fifteen():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=15) == '0,2,4,9,12-14'


def test_complement_int_list_range_end_fourteen():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=14) == '0,2,4,9,12-13'


def test_complement_int_list_range_end_thirteen():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=13) == '0,2,4,9,12'


def test_complement_int_list_range_end_beyond_max():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=20) == '0,2,4,9,12-14,16-19'


def test_complement_int_list_range_end_zero_is_empty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=0) == ''


def test_complement_int_list_negative_range_start_ignored():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=-1) == '0,2,4,9,12-14'


def test_complement_int_list_negative_range_end_is_empty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=-1) == ''


def test_complement_int_list_empty_window_start_equals_end():
    assert complement_int_list('1,3,5-8', range_start=1, range_end=1) == ''


def test_complement_int_list_single_value_window():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


def test_complement_int_list_window_start_after_end_is_empty():
    assert complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_empty_input_is_empty():
    assert complement_int_list('') == ''


# --------------------------------------------------------------------- html2text

def test_html2text_strips_tags_and_decodes_entities():
    html = '<a href="#">Test &amp;<em>(Δ&#x03b7;&#956;&#x03CE;)</em></a>'
    assert html2text(html) == 'Test &(Δημώ)'


def test_html2text_plain_tags_removed():
    assert html2text('<p>hi</p>') == 'hi'


# ------------------------------------------------------------ gzip / gunzip

def test_gzip_bytes_repetitive_input_length():
    assert len(gzip_bytes(b'a' * 10000)) == 46


def test_gunzip_bytes_roundtrip_default_level():
    data = b'bytesahoy!'
    assert gunzip_bytes(gzip_bytes(data)) == data


def test_gunzip_bytes_roundtrip_level_one():
    data = b'bytesahoy!'
    assert gunzip_bytes(gzip_bytes(data, level=1)) == data


def test_gunzip_bytes_roundtrip_level_nine():
    data = b'bytesahoy!'
    assert gunzip_bytes(gzip_bytes(data, level=9)) == data


def test_gunzip_bytes_roundtrip_empty():
    assert gunzip_bytes(gzip_bytes(b'')) == b''


# ----------------------------------------------------------------- iter_splitlines

def test_iter_splitlines_newline_endings():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_mixed_cr_and_crlf_endings():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string_yields_nothing():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_returns_iterator():
    result = iter_splitlines('a\nb')
    assert hasattr(result, '__next__')


# ------------------------------------------------------------------------- indent

def test_indent_prefixes_non_empty_lines():
    assert indent('hi\nbye', '  ') == '  hi\n  bye'


def test_indent_skips_empty_lines_by_default():
    assert indent('hi\n\nbye', '  ') == '  hi\n\n  bye'


def test_indent_custom_newline_used_for_rejoin():
    assert indent('a\nb', '>', newline='\r\n') == '>a\r\n>b'


# ------------------------------------------------------------------------- is_uuid

def test_is_uuid_valid_v4_string_default_version():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_v1_string_fails_default_version_four():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_v1_string_passes_version_one():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_accepts_uuid_object():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


# ------------------------------------------------------------------ escape_shell_args

def test_escape_shell_args_sh_style_matches_args2sh():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert escape_shell_args(args, style='sh') == args2sh(args)


def test_escape_shell_args_cmd_style_matches_args2cmd():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert escape_shell_args(args, style='cmd') == args2cmd(args)


def test_escape_shell_args_custom_separator():
    assert escape_shell_args(['aa', 'bb'], sep=',', style='sh') == 'aa,bb'


# ------------------------------------------------------------------------- args2sh

def test_args2sh_plain_arguments_not_escaped():
    assert args2sh(['aa', 'bb']) == 'aa bb'


def test_args2sh_documented_example():
    assert args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_custom_separator():
    assert args2sh(['aa', 'bb'], sep=',') == 'aa,bb'


# ------------------------------------------------------------------------- args2cmd

def test_args2cmd_plain_arguments_not_escaped():
    assert args2cmd(['aa', 'bb']) == 'aa bb'


def test_args2cmd_custom_separator():
    assert args2cmd(['aa', 'bb'], sep=',') == 'aa,bb'


def test_args2cmd_brackets_and_single_quote_left_unquoted():
    assert args2cmd(['aa', '[bb]', "cc'cc"]).startswith("aa [bb] cc'cc")


# ------------------------------------------------------------------ parse_int_list

def test_parse_int_list_documented_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_single_value():
    assert parse_int_list('7') == [7]


def test_parse_int_list_sorted_output_from_unsorted_ranges():
    assert parse_int_list('5-6,1') == [1, 5, 6]


# ---------------------------------------------------------------- format_int_list

def test_format_int_list_documented_example():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_sorts_input():
    assert format_int_list([15, 1, 3]) == '1,3,15'


def test_format_int_list_collapses_contiguous_range():
    assert format_int_list([1, 2, 3]) == '1-3'


def test_format_int_list_single_value():
    assert format_int_list([5]) == '5'


def test_format_int_list_delim_space_adds_space_after_delim():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15], delim_space=True) == '1, 3, 5-8, 10-11, 15'


def test_format_int_list_custom_delimiters():
    assert format_int_list([1, 3, 5, 6], delim=';', range_delim='..') == '1;3;5..6'


# -------------------------------------------------------- int_ranges_from_int_list

def test_int_ranges_from_int_list_documented_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == ((1, 1), (3, 3), (5, 8), (10, 11), (15, 15))


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty_string():
    assert int_ranges_from_int_list('') == ()


# ----------------------------------------------------------------------- unwrap_text

def test_unwrap_text_documented_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


# ------------------------------------------------------------------- MultiReplace

def test_multi_replace_function_dict_mapping():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


def test_multi_replace_class_dict_mapping():
    s = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert s.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_of_tuples():
    s = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert s.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_order_is_respected():
    s = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert s.sub('foo bar baz') == 'bar bar bar'


def test_multi_replace_regex_keys():
    s = MultiReplace({r'\d+': 'N'}, regex=True)
    assert s.sub('a1b22') == 'aNbN'


def test_multi_replace_regex_with_flags():
    s = MultiReplace({'cat': 'hat'}, regex=True, flags=re.IGNORECASE)
    assert s.sub('CAT') == 'hat'


def test_multi_replace_function_forwards_regex_kwarg():
    assert multi_replace('a1b22', {r'\d+': 'N'}, regex=True) == 'aNbN'


# ------------------------------------------------------------------------ removeprefix

def test_removeprefix_removes_present_prefix():
    assert removeprefix('abc', 'a') == 'bc'


def test_removeprefix_absent_prefix_unchanged():
    assert removeprefix('abc', 'x') == 'abc'


def test_removeprefix_empty_prefix_unchanged():
    assert removeprefix('abc', '') == 'abc'


def test_removeprefix_whole_string_is_prefix():
    assert removeprefix('abc', 'abc') == ''
