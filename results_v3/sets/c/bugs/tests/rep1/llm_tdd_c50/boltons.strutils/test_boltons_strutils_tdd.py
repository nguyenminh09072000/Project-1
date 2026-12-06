import collections.abc
import gzip
import uuid

import pytest

from boltons.strutils import (
    a10n,
    args2cmd,
    args2sh,
    asciify,
    bytes2human,
    camel2under,
    cardinalize,
    complement_int_list,
    format_int_list,
    gunzip_bytes,
    gzip_bytes,
    html2text,
    indent,
    int_ranges_from_int_list,
    is_ascii,
    is_uuid,
    iter_splitlines,
    MultiReplace,
    multi_replace,
    ordinalize,
    parse_int_list,
    pluralize,
    find_hashtags,
    singularize,
    slugify,
    split_punct_ws,
    strip_ansi,
    under2camel,
    unit_len,
    unwrap_text,
)


# camel2under

def test_camel2under_basic_camel_case():
    assert camel2under('BasicParseTest') == 'basic_parse_test'


# under2camel

def test_under2camel_basic_underscored():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


# slugify

def test_slugify_default_delimiter_and_punctuation_stripped():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_custom_delimiter():
    assert slugify('First post!', delim='-') == 'first-post'


def test_slugify_ascii_flag_returns_bytes():
    assert slugify("Kurt Gödel's pretty cool.", ascii=True) == b'kurt_goedel_s_pretty_cool'


# split_punct_ws

def test_split_punct_ws_splits_on_punctuation_and_whitespace():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


# unit_len

def test_unit_len_pluralizes_for_count_greater_than_one():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_string_iterable():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_gives_no_plural():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_default_noun_is_item():
    assert unit_len(range(3)) == '3 items'


# ordinalize

def test_ordinalize_first():
    assert ordinalize(1) == '1st'


def test_ordinalize_large_number():
    assert ordinalize(3694839230) == '3694839230th'


def test_ordinalize_non_numeric_string_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_fifteen_hundred_fifteen():
    assert ordinalize(1515) == '1515th'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'


# cardinalize

def test_cardinalize_plural_for_count_not_one():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_preserves_case_of_y_to_ies():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_singular_for_count_one():
    assert cardinalize('vowel', 1) == 'vowel'


# singularize

@pytest.mark.parametrize(
    'plural, expected',
    [
        ('chances', 'chance'),
        ('Activities', 'Activity'),
        ('Glasses', 'Glass'),
        ('FEET', 'FOOT'),
    ],
)
def test_singularize_documented_examples(plural, expected):
    assert singularize(plural) == expected


# pluralize

@pytest.mark.parametrize(
    'singular, expected',
    [
        ('friend', 'friends'),
        ('enemy', 'enemies'),
        ('Sheep', 'Sheep'),
    ],
)
def test_pluralize_documented_examples(singular, expected):
    assert pluralize(singular) == expected


# find_hashtags

def test_find_hashtags_ignores_url_anchor():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


# a10n

def test_a10n_short_word_unchanged():
    assert a10n('abbreviation') == 'a10n'


def test_a10n_internationalization():
    assert a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert a10n('') == ''


# strip_ansi

def test_strip_ansi_removes_escape_codes_from_str():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[1;36mart\x1b[0m')
    assert result == b'art'
    assert isinstance(result, bytes)


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[1;36mart\x1b[0m'))
    assert result == bytearray(b'art')
    assert isinstance(result, bytearray)


# asciify

def test_asciify_deaccents_to_ascii_bytes():
    assert asciify('Beyoncé') == b'Beyonce'


def test_asciify_returns_bytes_type():
    assert isinstance(asciify('Beyoncé'), bytes)


# is_ascii

def test_is_ascii_false_for_accented_text():
    assert is_ascii('Beyoncé') is False


def test_is_ascii_true_for_plain_text():
    assert is_ascii('Beyonce') is True


def test_is_ascii_accepts_bytestring():
    assert is_ascii(b'Beyonce') is True


def test_is_ascii_non_text_raises_value_error():
    with pytest.raises(ValueError):
        is_ascii(12345)


# bytes2human

def test_bytes2human_kilobytes_default_digits():
    assert bytes2human(128991) == '126K'


def test_bytes2human_megabytes_default_digits():
    assert bytes2human(100001221) == '95M'


def test_bytes2human_zero_with_two_digits():
    assert bytes2human(0, 2) == '0.00B'


# parse_int_list

def test_parse_int_list_expands_ranges():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


# format_int_list

def test_format_int_list_collapses_ranges():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_delim_space_adds_space_after_delim():
    assert format_int_list([1, 3, 5, 6], delim_space=True) == '1, 3, 5-6'


def test_format_int_list_custom_range_delim():
    assert format_int_list([1, 2, 3], range_delim='..') == '1..3'


# int_ranges_from_int_list

def test_int_ranges_from_int_list_documented_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1), (3, 3), (5, 8), (10, 11), (15, 15)
    )


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty_string():
    assert int_ranges_from_int_list('') == ()


# complement_int_list

@pytest.mark.parametrize(
    'kwargs, expected',
    [
        ({}, '0,2,4,9,12-14'),
        ({'range_start': 0}, '0,2,4,9,12-14'),
        ({'range_start': 1}, '2,4,9,12-14'),
        ({'range_start': 2}, '2,4,9,12-14'),
        ({'range_start': 3}, '4,9,12-14'),
        ({'range_end': 15}, '0,2,4,9,12-14'),
        ({'range_end': 14}, '0,2,4,9,12-13'),
        ({'range_end': 13}, '0,2,4,9,12'),
        ({'range_end': 20}, '0,2,4,9,12-14,16-19'),
        ({'range_end': 0}, ''),
        ({'range_start': -1}, '0,2,4,9,12-14'),
        ({'range_end': -1}, ''),
    ],
)
def test_complement_int_list_documented_examples(kwargs, expected):
    assert complement_int_list('1,3,5-8,10-11,15', **kwargs) == expected


def test_complement_int_list_range_end_equals_range_start_is_empty():
    assert complement_int_list('1,3,5-8', range_start=1, range_end=1) == ''
    assert complement_int_list('1,3,5-8', range_start=2, range_end=2) == ''


def test_complement_int_list_single_value_in_window():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


def test_complement_int_list_negative_window_is_empty():
    assert complement_int_list('1,3,5-8', range_start=-10, range_end=-5) == ''


def test_complement_int_list_start_after_end_is_empty():
    assert complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_empty_input():
    assert complement_int_list('') == ''


# html2text

def test_html2text_strips_tags_and_decodes_entities():
    result = html2text(
        '<a href="#">Test &amp;<em>(Δ&#x03b7;&#956;&#x03CE;)</em></a>'
    )
    assert result == 'Test &(Δημώ)'


# gunzip_bytes / gzip_bytes

def test_gunzip_bytes_empty_gzip_stream():
    assert gunzip_bytes(gzip.compress(b'')) == b''


def test_gunzip_bytes_non_empty_gzip_stream():
    assert gunzip_bytes(gzip.compress(b'bytesahoy!')) == b'bytesahoy!'


def test_gzip_bytes_round_trip():
    payload = b'a' * 10000
    assert gunzip_bytes(gzip_bytes(payload)) == payload


def test_gzip_bytes_compresses_repetitive_input_to_documented_length():
    assert len(gzip_bytes(b'a' * 10000)) == 46


# iter_splitlines

def test_iter_splitlines_unix_line_endings():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_mixed_line_endings():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string_yields_nothing():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_returns_iterator():
    assert isinstance(iter_splitlines('a\nb'), collections.abc.Iterator)


# indent

def test_indent_skips_empty_lines_by_default():
    assert indent('a\n\nb', '  ') == '  a\n\n  b'


def test_indent_custom_newline_is_used_for_rejoining():
    assert indent('a\nb', '> ', newline='\r\n') == '> a\r\n> b'


def test_indent_custom_key_indents_empty_lines():
    assert indent('a\n\nb', '  ', key=lambda line: True) == '  a\n  \n  b'


# is_uuid

def test_is_uuid_valid_version_4_string_default_version():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_version_1_string_fails_default_version_4_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_version_1_string_passes_when_version_1_requested():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_accepts_uuid_object():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


# args2sh

def test_args2sh_documented_example():
    assert args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == (
        "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"
    )


def test_args2sh_plain_argument_not_quoted():
    assert args2sh(['aa']) == 'aa'


def test_args2sh_argument_with_space_is_quoted():
    assert args2sh(['a b']) == "'a b'"


def test_args2sh_custom_separator():
    assert args2sh(['a', 'b'], sep=',') == 'a,b'


# args2cmd

def test_args2cmd_single_quote_is_not_special():
    assert args2cmd(['aa', '[bb]', "cc'cc"]) == "aa [bb] cc'cc"


def test_args2cmd_double_quote_is_backslash_escaped():
    assert args2cmd(['a"b']) == 'a\\"b'


def test_args2cmd_custom_separator():
    assert args2cmd(['a', 'b'], sep=',') == 'a,b'


# MultiReplace

def test_multi_replace_class_dict_usage():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_class_iterable_order_is_respected():
    m = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'bar bar bar'


def test_multi_replace_class_regex_keys():
    m = MultiReplace({r'\d+': 'N'}, regex=True)
    assert m.sub('a1 b22') == 'aN bN'


# multi_replace

def test_multi_replace_function_shortcut():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


# unwrap_text

def test_unwrap_text_default_ending_joins_paragraphs():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_ending_none_returns_list():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending=None) == [
        'Short lines wrapped small.',
        'Another paragraph.',
    ]
