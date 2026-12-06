import collections.abc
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


# ---------- camel2under / under2camel ----------

def test_camel2under_basic_camel_case():
    assert camel2under('BasicParseTest') == 'basic_parse_test'


def test_under2camel_basic_underscored():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


# ---------- slugify ----------

def test_slugify_strips_punctuation_and_whitespace():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_ascii_flag_returns_ascii_bytes():
    assert slugify("Kurt Gödel's pretty cool.", ascii=True) == b'kurt_goedel_s_pretty_cool'


def test_slugify_custom_delim():
    assert slugify('First post! Hi!', delim='-') == 'first-post-hi'


# ---------- split_punct_ws ----------

def test_split_punct_ws_splits_on_punctuation_and_whitespace():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


# ---------- unit_len ----------

def test_unit_len_plural_for_range():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_plural_for_string():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_gives_no_plural():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_default_noun_singular():
    assert unit_len([1]) == '1 item'


def test_unit_len_default_noun_plural():
    assert unit_len([1, 2]) == '2 items'


# ---------- ordinalize ----------

def test_ordinalize_first():
    assert ordinalize(1) == '1st'


def test_ordinalize_large_number():
    assert ordinalize(3694839230) == '3694839230th'


def test_ordinalize_non_digit_string_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_fifteen_hundred_fifteen():
    assert ordinalize(1515) == '1515th'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'


# ---------- cardinalize ----------

def test_cardinalize_plural_for_count_five():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_es_plural():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_count_one_stays_singular():
    assert cardinalize('vowel', 1) == 'vowel'


# ---------- singularize / pluralize ----------

@pytest.mark.parametrize('word, expected', [
    ('chances', 'chance'),
    ('Activities', 'Activity'),
    ('Glasses', 'Glass'),
    ('FEET', 'FOOT'),
])
def test_singularize_documented_examples(word, expected):
    assert singularize(word) == expected


@pytest.mark.parametrize('word, expected', [
    ('friend', 'friends'),
    ('enemy', 'enemies'),
    ('Sheep', 'Sheep'),
])
def test_pluralize_documented_examples(word, expected):
    assert pluralize(word) == expected


# ---------- find_hashtags ----------

def test_find_hashtags_ignores_url_anchor():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_unicode_hashtag():
    assert find_hashtags('#café') == ['café']


# ---------- a10n ----------

def test_a10n_abbreviation():
    assert a10n('abbreviation') == 'a10n'


def test_a10n_internationalization():
    assert a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert a10n('') == ''


# ---------- strip_ansi ----------

def test_strip_ansi_str_documented_example():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_bytes_returns_bytes():
    assert strip_ansi(b'\x1b[0m\x1b[1;36mart\x1b[46;34m') == b'art'


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[0m\x1b[1;36mart\x1b[46;34m'))
    assert isinstance(result, bytearray)
    assert result == bytearray(b'art')


# ---------- asciify / is_ascii ----------

def test_asciify_deaccents_to_bytes():
    assert asciify('Beyoncé') == b'Beyonce'


def test_asciify_returns_bytes_type():
    assert isinstance(asciify('Beyoncé'), bytes)


def test_is_ascii_false_for_accented():
    assert is_ascii('Beyoncé') is False


def test_is_ascii_true_for_plain():
    assert is_ascii('Beyonce') is True


def test_is_ascii_accepts_bytes():
    assert is_ascii(b'Beyonce') is True


def test_is_ascii_non_text_raises_value_error():
    with pytest.raises(ValueError):
        is_ascii(123)


# ---------- bytes2human ----------

def test_bytes2human_kilobytes():
    assert bytes2human(128991) == '126K'


def test_bytes2human_megabytes():
    assert bytes2human(100001221) == '95M'


def test_bytes2human_ndigits_zero_bytes():
    assert bytes2human(0, 2) == '0.00B'


# ---------- html2text ----------

def test_html2text_documented_example():
    r = html2text('<a href="#">Test &amp;<em>(\u0394\u03b7\u03bc\u03ce)</em></a>')
    assert r == 'Test &(\u0394\u03b7\u03bc\u03ce)'


def test_html2text_strips_simple_tags():
    assert html2text('<b>hi</b>') == 'hi'


# ---------- gzip_bytes / gunzip_bytes ----------

def test_gzip_bytes_documented_length():
    assert len(gzip_bytes(b'a' * 10000)) == 46


def test_gunzip_bytes_roundtrip():
    assert gunzip_bytes(gzip_bytes(b'bytesahoy!')) == b'bytesahoy!'


def test_gunzip_bytes_roundtrip_empty():
    assert gunzip_bytes(gzip_bytes(b'')) == b''


# ---------- iter_splitlines ----------

def test_iter_splitlines_unix_newlines():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_mixed_line_endings():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_returns_iterator():
    assert isinstance(iter_splitlines('a\nb'), collections.abc.Iterator)


# ---------- indent ----------

def test_indent_skips_empty_lines_by_default():
    assert indent('a\n\nb', '  ') == '  a\n\n  b'


def test_indent_key_true_indents_empty_lines():
    assert indent('a\n\nb', '>', key=lambda _: True) == '>a\n>\n>b'


# ---------- is_uuid ----------

def test_is_uuid_valid_v4_string():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_v1_string_fails_default_version():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_v1_string_matches_version_one():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_accepts_uuid_object():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


def test_is_uuid_rejects_non_uuid_string():
    assert is_uuid('not-a-uuid') is False


# ---------- args2sh / args2cmd / escape_shell_args ----------

def test_args2sh_documented_example():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert args2sh(args) == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_plain_argument_unescaped():
    assert args2sh(['aa']) == 'aa'


def test_args2sh_custom_sep():
    assert args2sh(['aa', 'bb'], sep=',') == 'aa,bb'


def test_args2cmd_documented_example():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert args2cmd(args) == 'aa [bb] cc\'cc dd\\"dd'


def test_escape_shell_args_sh_style_matches_args2sh():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert escape_shell_args(args, style='sh') == args2sh(args)


def test_escape_shell_args_cmd_style_matches_args2cmd():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert escape_shell_args(args, style='cmd') == args2cmd(args)


# ---------- parse_int_list / format_int_list ----------

def test_parse_int_list_documented_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_custom_delim():
    assert parse_int_list('1;3-4', delim=';') == [1, 3, 4]


def test_format_int_list_documented_example():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_single_value():
    assert format_int_list([4]) == '4'


def test_format_int_list_delim_space():
    assert format_int_list([1, 3, 5, 6, 7, 8], delim_space=True) == '1, 3, 5-8'


# ---------- complement_int_list ----------

def test_complement_int_list_default_range():
    assert complement_int_list('1,3,5-8,10-11,15') == '0,2,4,9,12-14'


def test_complement_int_list_range_start_one():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=1) == '2,4,9,12-14'


def test_complement_int_list_range_end_exclusive():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=14) == '0,2,4,9,12-13'


def test_complement_int_list_range_end_beyond_max():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=20) == '0,2,4,9,12-14,16-19'


def test_complement_int_list_range_end_zero_is_empty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=0) == ''


def test_complement_int_list_single_value_window():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


def test_complement_int_list_empty_window_is_empty():
    assert complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_empty_input_is_empty():
    assert complement_int_list('') == ''


# ---------- int_ranges_from_int_list ----------

def test_int_ranges_from_int_list_documented_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1), (3, 3), (5, 8), (10, 11), (15, 15)
    )


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty():
    assert int_ranges_from_int_list('') == ()


# ---------- MultiReplace / multi_replace ----------

def test_multi_replace_dict_usage():
    s = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert s.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_usage_preserves_order():
    s = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert s.sub('foo bar baz') == 'bar bar bar'


def test_multi_replace_regex_mode():
    s = MultiReplace({r'\d+': 'N'}, regex=True)
    assert s.sub('a1b22') == 'aNbN'


def test_multi_replace_shortcut_function():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


# ---------- unwrap_text ----------

def test_unwrap_text_documented_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_ending_none_returns_list():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending=None) == [
        'Short lines wrapped small.',
        'Another paragraph.',
    ]


# ---------- removeprefix ----------

def test_removeprefix_present_prefix_removed():
    assert removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_prefix_unchanged():
    assert removeprefix('foobar', 'baz') == 'foobar'


def test_removeprefix_empty_prefix_unchanged():
    assert removeprefix('foobar', '') == 'foobar'
