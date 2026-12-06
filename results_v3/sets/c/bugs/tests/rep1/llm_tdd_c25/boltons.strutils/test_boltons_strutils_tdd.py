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

ANSI_TEXT = '\x1b[0m\x1b[1;36mart\x1b[46;34m'
SHELL_ARGS = ['aa', '[bb]', "cc'cc", 'dd"dd']


# camel2under / under2camel

def test_camel2under_basic_camel_case():
    assert camel2under('BasicParseTest') == 'basic_parse_test'


def test_under2camel_basic_snake_case():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


# slugify

def test_slugify_removes_punctuation_and_whitespace():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_ascii_flag_returns_bytes_slug():
    assert slugify("Kurt Gödel's pretty cool.", ascii=True) == b'kurt_goedel_s_pretty_cool'


def test_slugify_custom_delim_is_used():
    assert slugify('First post', delim='-') == 'first-post'


def test_slugify_lowercases_by_default():
    assert slugify('ABC') == 'abc'


# split_punct_ws

def test_split_punct_ws_splits_on_punctuation_and_whitespace():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


# unit_len

def test_unit_len_pluralizes_with_count():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_string_input():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_iterable():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_default_unit_noun_is_item():
    assert unit_len([1, 2]) == '2 items'


# ordinalize

def test_ordinalize_first():
    assert ordinalize(1) == '1st'


def test_ordinalize_second_and_third_and_fourth():
    assert ordinalize(2) == '2nd'
    assert ordinalize(3) == '3rd'
    assert ordinalize(4) == '4th'


def test_ordinalize_large_number():
    assert ordinalize(3694839230) == '3694839230th'


def test_ordinalize_1515():
    assert ordinalize(1515) == '1515th'


def test_ordinalize_non_digit_string_returned_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'
    assert ordinalize(1515, ext_only=True) == 'th'


# cardinalize

def test_cardinalize_pluralizes_when_count_not_one():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_irregular_plural_from_doc():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_singular_when_count_is_one():
    assert cardinalize('vowel', 1) == 'vowel'


# singularize / pluralize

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

def test_a10n_abbreviation():
    assert a10n('abbreviation') == 'a10n'


def test_a10n_internationalization():
    assert a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert a10n('') == ''


# strip_ansi

def test_strip_ansi_removes_escape_codes_from_str():
    assert strip_ansi(ANSI_TEXT) == 'art'


def test_strip_ansi_bytes_returns_bytes():
    assert strip_ansi(ANSI_TEXT.encode('ascii')) == b'art'


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(ANSI_TEXT.encode('ascii')))
    assert isinstance(result, bytearray)
    assert result == bytearray(b'art')


def test_strip_ansi_plain_text_unchanged():
    assert strip_ansi('plain') == 'plain'


# asciify

def test_asciify_deaccents_to_bytes():
    assert asciify('Beyoncé') == b'Beyonce'


# is_ascii

def test_is_ascii_false_for_accented_text():
    assert is_ascii('Beyoncé') is False


def test_is_ascii_true_for_ascii_text():
    assert is_ascii('Beyonce') is True


def test_is_ascii_accepts_bytes():
    assert is_ascii(b'Beyonce') is True


def test_is_ascii_non_text_raises_value_error():
    with pytest.raises(ValueError):
        is_ascii(123)


# bytes2human

def test_bytes2human_kilobytes_default_digits():
    assert bytes2human(128991) == '126K'


def test_bytes2human_megabytes_default_digits():
    assert bytes2human(100001221) == '95M'


def test_bytes2human_zero_with_two_digits():
    assert bytes2human(0, 2) == '0.00B'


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


def test_complement_int_list_single_value_range():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


@pytest.mark.parametrize(
    'start, end',
    [(1, 1), (2, 2), (-10, -5), (20, 10)],
)
def test_complement_int_list_empty_windows(start, end):
    assert complement_int_list('1,3,5-8', range_start=start, range_end=end) == ''


def test_complement_int_list_empty_input():
    assert complement_int_list('') == ''


# html2text

def test_html2text_strips_tags_and_decodes_entities():
    html = '<a href="#">Test &amp;<em>(Δ&#x03b7;&#956;&#x03CE;)</em></a>'
    assert html2text(html) == 'Test &(Δημώ)'


def test_html2text_plain_tag_removed():
    assert html2text('<p>hi</p>') == 'hi'


# gzip / gunzip round trips

def test_gzip_bytes_repetitive_input_length():
    assert len(gzip_bytes(b'a' * 10000)) == 46


def test_gzip_gunzip_round_trip():
    assert gunzip_bytes(gzip_bytes(b'bytesahoy!')) == b'bytesahoy!'


def test_gzip_gunzip_round_trip_empty():
    assert gunzip_bytes(gzip_bytes(b'')) == b''


def test_gzip_gunzip_round_trip_with_level():
    assert gunzip_bytes(gzip_bytes(b'hello', level=9)) == b'hello'


# unwrap_text

def test_unwrap_text_documented_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_custom_ending():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending='|') == 'Short lines wrapped small.|Another paragraph.'


# iter_splitlines

def test_iter_splitlines_newline_endings():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_mixed_endings():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_returns_iterator():
    it = iter_splitlines('a\nb')
    assert iter(it) is it


# indent

def test_indent_prepends_margin_to_each_line():
    assert indent('hi\nthere', '  ') == '  hi\n  there'


def test_indent_skips_empty_lines():
    assert indent('a\n\nb', '> ') == '> a\n\n> b'


def test_indent_custom_newline_used_for_rejoin():
    assert indent('a\nb', '> ', newline='\r\n') == '> a\r\n> b'


# is_uuid

def test_is_uuid_valid_v4_string_default_version():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_wrong_version_string_default_version():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_wrong_version_matches_when_version_given():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_uuid_object():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


def test_is_uuid_invalid_string():
    assert is_uuid('not-a-uuid') is False


# args2sh / args2cmd / escape_shell_args

def test_args2sh_documented_example():
    assert args2sh(SHELL_ARGS) == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_custom_sep():
    assert args2sh(['a', 'b'], sep=',') == 'a,b'


def test_args2sh_plain_argument_unquoted():
    assert args2sh(['aa']) == 'aa'


def test_args2cmd_documented_example():
    assert args2cmd(SHELL_ARGS) == 'aa [bb] cc\'cc dd\\"dd'


def test_escape_shell_args_sh_style_matches_args2sh():
    assert escape_shell_args(SHELL_ARGS, style='sh') == args2sh(SHELL_ARGS)


def test_escape_shell_args_cmd_style_matches_args2cmd():
    assert escape_shell_args(SHELL_ARGS, style='cmd') == args2cmd(SHELL_ARGS)


def test_escape_shell_args_custom_sep():
    assert escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a,b'


# format_int_list / parse_int_list / int_ranges_from_int_list

def test_format_int_list_documented_example():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_delim_space():
    assert format_int_list([1, 3], delim_space=True) == '1, 3'


def test_parse_int_list_documented_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_int_ranges_from_int_list_documented_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1), (3, 3), (5, 8), (10, 11), (15, 15)
    )


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty():
    assert int_ranges_from_int_list('') == ()


# multi_replace / MultiReplace

SENTENCE = 'The foo bar cat ate a bat'
SENTENCE_RESULT = 'The zoo bar hat ate a kraken'


def test_multi_replace_shortcut_documented_example():
    result = multi_replace(SENTENCE, {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert result == SENTENCE_RESULT


def test_multi_replace_class_dict_usage():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub(SENTENCE) == SENTENCE_RESULT


def test_multi_replace_class_iterable_usage():
    m = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub(SENTENCE) == SENTENCE_RESULT


def test_multi_replace_iterable_order_is_respected():
    m = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'bar bar bar'


def test_multi_replace_regex_keys():
    m = MultiReplace({r'\d+': 'N'}, regex=True)
    assert m.sub('a1b22') == 'aNbN'


def test_multi_replace_shortcut_regex_kwarg():
    assert multi_replace('a1b22', {r'\d+': 'N'}, regex=True) == 'aNbN'


# removeprefix

def test_removeprefix_present():
    assert removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_returns_text_unchanged():
    assert removeprefix('bar', 'foo') == 'bar'


def test_removeprefix_empty_prefix_returns_text_unchanged():
    assert removeprefix('foo', '') == 'foo'
