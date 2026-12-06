import uuid

import pytest

from boltons.strutils import (
    MultiReplace,
    a10n,
    args2cmd,
    args2sh,
    asciify,
    bytes2human,
    cardinalize,
    camel2under,
    complement_int_list,
    find_hashtags,
    format_int_list,
    gunzip_bytes,
    gzip_bytes,
    indent,
    int_ranges_from_int_list,
    is_ascii,
    is_uuid,
    iter_splitlines,
    multi_replace,
    ordinalize,
    parse_int_list,
    pluralize,
    singularize,
    slugify,
    split_punct_ws,
    strip_ansi,
    under2camel,
    unit_len,
    unwrap_text,
)


# ---------------------------------------------------------------- camel2under / under2camel

def test_camel2under_basic_camel_case():
    assert camel2under('BasicParseTest') == 'basic_parse_test'


def test_under2camel_basic_underscored():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


# ---------------------------------------------------------------- slugify

def test_slugify_default_delim_and_punctuation_removed():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_ascii_flag_returns_ascii_bytes():
    assert slugify("Kurt Gödel's pretty cool.", ascii=True) == b'kurt_goedel_s_pretty_cool'


def test_slugify_custom_delim_is_used():
    assert slugify('First post! Hi!!!!~1    ', delim='-') == 'first-post-hi-1'


# ---------------------------------------------------------------- split_punct_ws

def test_split_punct_ws_splits_on_punctuation_and_whitespace():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


# ---------------------------------------------------------------- unit_len

def test_unit_len_custom_noun_pluralized_from_range():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_string_input_counts_characters():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_iterable_uses_no_prefix():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_default_noun_singular_for_one():
    assert unit_len([1]) == '1 item'


def test_unit_len_default_noun_plural_for_two():
    assert unit_len([1, 2]) == '2 items'


# ---------------------------------------------------------------- ordinalize

def test_ordinalize_first():
    assert ordinalize(1) == '1st'


def test_ordinalize_large_number_uses_th():
    assert ordinalize(3694839230) == '3694839230th'


def test_ordinalize_non_digit_string_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_1515_uses_th():
    assert ordinalize(1515) == '1515th'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'


# ---------------------------------------------------------------- cardinalize

def test_cardinalize_count_five_pluralizes():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_preserves_case_of_noun():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_count_one_stays_singular():
    assert cardinalize('vowel', 1) == 'vowel'


# ---------------------------------------------------------------- singularize / pluralize

@pytest.mark.parametrize(
    'plural, singular',
    [
        ('chances', 'chance'),
        ('Activities', 'Activity'),
        ('Glasses', 'Glass'),
        ('FEET', 'FOOT'),
    ],
)
def test_singularize_documented_examples(plural, singular):
    assert singularize(plural) == singular


@pytest.mark.parametrize(
    'singular, plural',
    [
        ('friend', 'friends'),
        ('enemy', 'enemies'),
        ('Sheep', 'Sheep'),
    ],
)
def test_pluralize_documented_examples(singular, plural):
    assert pluralize(singular) == plural


# ---------------------------------------------------------------- find_hashtags

def test_find_hashtags_ignores_url_anchor():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_no_hashtags_returns_empty_list():
    assert find_hashtags('no tags here') == []


# ---------------------------------------------------------------- a10n

def test_a10n_short_word_unchanged_pattern():
    assert a10n('abbreviation') == 'a10n'


def test_a10n_internationalization():
    assert a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert a10n('') == ''


# ---------------------------------------------------------------- strip_ansi

def test_strip_ansi_removes_escape_codes_from_str():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_bytes_returns_bytes():
    assert strip_ansi(b'\x1b[0m\x1b[1;36mart\x1b[46;34m') == b'art'


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[0m\x1b[1;36mart\x1b[46;34m'))
    assert isinstance(result, bytearray)
    assert result == bytearray(b'art')


def test_strip_ansi_plain_text_unchanged():
    assert strip_ansi('plain') == 'plain'


# ---------------------------------------------------------------- asciify / is_ascii

def test_asciify_deaccents_to_bytes():
    result = asciify('Beyoncé')
    assert isinstance(result, bytes)
    assert result == b'Beyonce'


def test_is_ascii_accented_text_is_false():
    assert is_ascii('Beyoncé') is False


def test_is_ascii_plain_text_is_true():
    assert is_ascii('Beyonce') is True


def test_is_ascii_bytes_input_is_true():
    assert is_ascii(b'Beyonce') is True


def test_is_ascii_non_text_raises_value_error():
    with pytest.raises(ValueError):
        is_ascii(42)


# ---------------------------------------------------------------- bytes2human

def test_bytes2human_kilobytes_default_digits():
    assert bytes2human(128991) == '126K'


def test_bytes2human_megabytes_default_digits():
    assert bytes2human(100001221) == '95M'


def test_bytes2human_zero_with_two_digits():
    assert bytes2human(0, 2) == '0.00B'


# ---------------------------------------------------------------- format / parse / int ranges

def test_format_int_list_collapses_ranges():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_parse_int_list_expands_ranges():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_int_ranges_from_int_list_mixed():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1), (3, 3), (5, 8), (10, 11), (15, 15),
    )


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty_string():
    assert int_ranges_from_int_list('') == ()


# ---------------------------------------------------------------- complement_int_list

def test_complement_int_list_default_start_and_end():
    assert complement_int_list('1,3,5-8,10-11,15') == '0,2,4,9,12-14'


def test_complement_int_list_range_start_one():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=1) == '2,4,9,12-14'


def test_complement_int_list_range_start_three():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=3) == '4,9,12-14'


def test_complement_int_list_range_end_fourteen_excludes_end():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=14) == '0,2,4,9,12-13'


def test_complement_int_list_range_end_twenty_extends():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=20) == '0,2,4,9,12-14,16-19'


def test_complement_int_list_range_end_zero_empty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=0) == ''


def test_complement_int_list_range_end_negative_empty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=-1) == ''


def test_complement_int_list_start_equals_end_empty():
    assert complement_int_list('1,3,5-8', range_start=1, range_end=1) == ''


def test_complement_int_list_single_value_gap():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


def test_complement_int_list_start_after_end_empty():
    assert complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_empty_input_empty():
    assert complement_int_list('') == ''


# ---------------------------------------------------------------- html2text

def test_html2text_strips_tags_and_entities():
    html = '<a href="#">Test &amp;<em>(\u0394\u03b7\u03bc\u03ce)</em></a>'
    assert html2text(html) == 'Test &(\u0394\u03b7\u03bc\u03ce)'


# ---------------------------------------------------------------- gzip

def test_gzip_bytes_returns_bytes():
    assert isinstance(gzip_bytes(b'hello'), bytes)


def test_gzip_gunzip_round_trip():
    assert gunzip_bytes(gzip_bytes(b'hello world')) == b'hello world'


def test_gzip_bytes_repetitive_input_known_length():
    assert len(gzip_bytes(b'a' * 10000)) == 46


# ---------------------------------------------------------------- iter_splitlines

def test_iter_splitlines_newlines():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_mixed_line_endings():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string():
    assert list(iter_splitlines('')) == []


# ---------------------------------------------------------------- unwrap_text

def test_unwrap_text_default_ending_joins_paragraphs():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_custom_ending():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending='\n') == 'Short lines wrapped small.\nAnother paragraph.'


# ---------------------------------------------------------------- indent

def test_indent_skips_empty_lines_by_default():
    assert indent('a\n\nb', '  ') == '  a\n\n  b'


def test_indent_custom_newline_rejoins_lines():
    assert indent('a\nb', '> ', newline='\r\n') == '> a\r\n> b'


# ---------------------------------------------------------------- is_uuid

def test_is_uuid_valid_v4_string():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_v1_string_fails_default_version():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_v1_string_passes_version_one():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_uuid_object_v4():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


# ---------------------------------------------------------------- args2sh / args2cmd

def test_args2sh_documented_example():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert args2sh(args) == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2cmd_documented_example():
    args = ['aa', '[bb]', "cc'cc", 'dd"dd']
    assert args2cmd(args) == 'aa [bb] cc\'cc dd\\"dd'


# ---------------------------------------------------------------- MultiReplace / multi_replace

def test_multi_replace_shortcut_dict_example():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


def test_multi_replace_class_dict_example():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_class_iterable_example():
    m = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_regex_keys():
    m = MultiReplace({r'\d+': 'N'}, regex=True)
    assert m.sub('a12b3') == 'aNbN'
