import gzip
import re
import uuid

import pytest

import boltons.strutils as strutils


# ---------------------------------------------------------------- camel2under / under2camel

def test_camel2under_basic_camel_case():
    assert strutils.camel2under('BasicParseTest') == 'basic_parse_test'


def test_under2camel_basic_underscored():
    assert strutils.under2camel('complex_tokenizer') == 'ComplexTokenizer'


# ---------------------------------------------------------------- slugify

def test_slugify_strips_punctuation_and_whitespace():
    assert strutils.slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_custom_delimiter():
    assert strutils.slugify('First post!', delim='-') == 'first-post'


def test_slugify_ascii_flag_returns_ascii_bytes():
    result = strutils.slugify("Kurt Gödel's pretty cool.", ascii=True)
    assert result == b'kurt_goedel_s_pretty_cool'


# ---------------------------------------------------------------- split_punct_ws

def test_split_punct_ws_splits_on_punctuation_and_whitespace():
    assert strutils.split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


# ---------------------------------------------------------------- unit_len

def test_unit_len_plural_for_many_items():
    assert strutils.unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_string_input():
    assert strutils.unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_iterable_uses_no_form():
    assert strutils.unit_len([], 'worry') == 'No worries'


def test_unit_len_default_noun_is_item():
    assert strutils.unit_len([1, 2]) == '2 items'


# ---------------------------------------------------------------- ordinalize

def test_ordinalize_first():
    assert strutils.ordinalize(1) == '1st'


def test_ordinalize_large_number():
    assert strutils.ordinalize(3694839230) == '3694839230th'


def test_ordinalize_non_numeric_string_unchanged():
    assert strutils.ordinalize('hi') == 'hi'


def test_ordinalize_fifteen_hundred_fifteen():
    assert strutils.ordinalize(1515) == '1515th'


def test_ordinalize_accepts_numeric_string():
    assert strutils.ordinalize('3') == '3rd'


def test_ordinalize_ext_only_returns_suffix():
    assert strutils.ordinalize(1, ext_only=True) == 'st'


def test_ordinalize_ext_only_for_teen_like_number():
    assert strutils.ordinalize(1515, ext_only=True) == 'th'


# ---------------------------------------------------------------- cardinalize

def test_cardinalize_plural_for_count_other_than_one():
    assert strutils.cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_preserves_case_and_es_ending():
    assert strutils.cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_singular_for_count_one():
    assert strutils.cardinalize('vowel', 1) == 'vowel'


# ---------------------------------------------------------------- singularize / pluralize

@pytest.mark.parametrize(
    'word, expected',
    [
        ('chances', 'chance'),
        ('Activities', 'Activity'),
        ('Glasses', 'Glass'),
        ('FEET', 'FOOT'),
    ],
)
def test_singularize_documented_examples(word, expected):
    assert strutils.singularize(word) == expected


@pytest.mark.parametrize(
    'word, expected',
    [
        ('friend', 'friends'),
        ('enemy', 'enemies'),
        ('Sheep', 'Sheep'),
    ],
)
def test_pluralize_documented_examples(word, expected):
    assert strutils.pluralize(word) == expected


# ---------------------------------------------------------------- find_hashtags

def test_find_hashtags_ignores_url_anchor():
    assert strutils.find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_full_width_hashmark():
    assert strutils.find_hashtags('\uff03tag') == ['tag']


def test_find_hashtags_unicode_hashtags():
    assert strutils.find_hashtags('#café and #tea') == ['café', 'tea']


# ---------------------------------------------------------------- a10n

def test_a10n_short_word_unchanged_form():
    assert strutils.a10n('abbreviation') == 'a10n'


def test_a10n_internationalization():
    assert strutils.a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert strutils.a10n('') == ''


# ---------------------------------------------------------------- strip_ansi

def test_strip_ansi_str_documented_example():
    text = '\x1b[0m\x1b[1;36mart\x1b[46;34m'
    assert strutils.strip_ansi(text) == 'art'


def test_strip_ansi_bytes_returns_bytes():
    data = b'\x1b[0m\x1b[1;36mart\x1b[46;34m'
    result = strutils.strip_ansi(data)
    assert isinstance(result, bytes)
    assert result == b'art'


def test_strip_ansi_bytearray_returns_bytearray():
    data = bytearray(b'\x1b[0m\x1b[1;36mart\x1b[46;34m')
    result = strutils.strip_ansi(data)
    assert isinstance(result, bytearray)
    assert result == bytearray(b'art')


def test_strip_ansi_plain_text_unchanged():
    assert strutils.strip_ansi('plain') == 'plain'


# ---------------------------------------------------------------- asciify / is_ascii

def test_asciify_deaccents_to_bytes():
    assert strutils.asciify('Beyoncé') == b'Beyonce'


def test_asciify_returns_bytes_type():
    assert isinstance(strutils.asciify('Beyoncé'), bytes)


def test_is_ascii_false_for_accented_text():
    assert strutils.is_ascii('Beyoncé') is False


def test_is_ascii_true_for_plain_text():
    assert strutils.is_ascii('Beyonce') is True


def test_is_ascii_accepts_bytes():
    assert strutils.is_ascii(b'Beyonce') is True


def test_is_ascii_raises_value_error_for_non_text():
    with pytest.raises(ValueError):
        strutils.is_ascii(123)


# ---------------------------------------------------------------- bytes2human

def test_bytes2human_kilobytes_default_digits():
    assert strutils.bytes2human(128991) == '126K'


def test_bytes2human_megabytes_default_digits():
    assert strutils.bytes2human(100001221) == '95M'


def test_bytes2human_zero_with_two_digits():
    assert strutils.bytes2human(0, 2) == '0.00B'


# ---------------------------------------------------------------- html2text

def test_html2text_strips_tags_and_decodes_entities():
    html = '<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>'
    assert strutils.html2text(html) == 'Test &(\u0394\u03b7\u03bc\u03ce)'


def test_html2text_plain_tags_removed():
    assert strutils.html2text('<b>bold</b> text') == 'bold text'


# ---------------------------------------------------------------- gzip_bytes / gunzip_bytes

def test_gzip_bytes_documented_compressed_length():
    assert len(strutils.gzip_bytes(b'a' * 10000)) == 46


def test_gunzip_bytes_roundtrip_non_empty():
    assert strutils.gunzip_bytes(strutils.gzip_bytes(b'bytesahoy!')) == b'bytesahoy!'


def test_gunzip_bytes_roundtrip_empty():
    assert strutils.gunzip_bytes(strutils.gzip_bytes(b'')) == b''


def test_gunzip_bytes_reads_standard_gzip_output():
    assert strutils.gunzip_bytes(gzip.compress(b'hello')) == b'hello'


# ---------------------------------------------------------------- iter_splitlines

def test_iter_splitlines_unix_newlines():
    assert list(strutils.iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_mixed_carriage_returns():
    assert list(strutils.iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string_yields_nothing():
    assert list(strutils.iter_splitlines('')) == []


def test_iter_splitlines_returns_lazy_iterator():
    lines = strutils.iter_splitlines('\nhi\n')
    assert next(lines) == ''
    assert next(lines) == 'hi'


# ---------------------------------------------------------------- is_uuid

def test_is_uuid_valid_v4_string():
    assert strutils.is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_v1_string_fails_default_version_four():
    assert strutils.is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_v1_string_passes_with_version_one():
    assert strutils.is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert strutils.is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_accepts_uuid_object():
    assert strutils.is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


def test_is_uuid_uuid_object_version_mismatch():
    assert strutils.is_uuid(uuid.UUID('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9')) is False


def test_is_uuid_invalid_string_is_false():
    assert strutils.is_uuid('not-a-uuid') is False


# ---------------------------------------------------------------- args2sh / args2cmd / escape_shell_args

def test_args2sh_documented_example():
    result = strutils.args2sh(['aa', '[bb]', "cc'cc", 'dd"dd'])
    assert result == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_plain_args_not_quoted():
    assert strutils.args2sh(['aa', 'bb']) == 'aa bb'


def test_args2sh_custom_separator():
    assert strutils.args2sh(['aa', 'bb'], sep=',') == 'aa,bb'


def test_args2cmd_plain_and_bracketed_args():
    assert strutils.args2cmd(['aa', '[bb]', "cc'cc"]) == "aa [bb] cc'cc"


def test_args2cmd_custom_separator():
    assert strutils.args2cmd(['aa', 'bb'], sep=',') == 'aa,bb'


def test_escape_shell_args_sh_style_matches_args2sh():
    args = ['aa', '[bb]']
    assert strutils.escape_shell_args(args, style='sh') == strutils.args2sh(args)


def test_escape_shell_args_cmd_style_matches_args2cmd():
    args = ['aa', '[bb]']
    assert strutils.escape_shell_args(args, style='cmd') == strutils.args2cmd(args)


# ---------------------------------------------------------------- parse_int_list

def test_parse_int_list_documented_example():
    assert strutils.parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_custom_delimiters():
    assert strutils.parse_int_list('1;3:5', delim=';', range_delim=':') == [1, 3, 5]


def test_parse_int_list_returns_sorted_list():
    assert strutils.parse_int_list('15,1') == [1, 15]


# ---------------------------------------------------------------- format_int_list

def test_format_int_list_documented_example():
    assert strutils.format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_delim_space_adds_space_after_delimiter():
    assert strutils.format_int_list([1, 3, 5, 6], delim_space=True) == '1, 3, 5-6'


def test_format_int_list_sorts_input():
    assert strutils.format_int_list([3, 1]) == '1,3'


def test_format_int_list_custom_range_delim():
    assert strutils.format_int_list([5, 6, 7], range_delim=':') == '5:7'


def test_format_int_list_roundtrip_with_parse():
    text = '1,3,5-8,10-11,15'
    assert strutils.format_int_list(strutils.parse_int_list(text)) == text


# ---------------------------------------------------------------- complement_int_list

@pytest.mark.parametrize(
    'args, kwargs, expected',
    [
        (('1,3,5-8,10-11,15',), {}, '0,2,4,9,12-14'),
        (('1,3,5-8,10-11,15',), {'range_start': 0}, '0,2,4,9,12-14'),
        (('1,3,5-8,10-11,15',), {'range_start': 1}, '2,4,9,12-14'),
        (('1,3,5-8,10-11,15',), {'range_start': 2}, '2,4,9,12-14'),
        (('1,3,5-8,10-11,15',), {'range_start': 3}, '4,9,12-14'),
        (('1,3,5-8,10-11,15',), {'range_end': 15}, '0,2,4,9,12-14'),
        (('1,3,5-8,10-11,15',), {'range_end': 14}, '0,2,4,9,12-13'),
        (('1,3,5-8,10-11,15',), {'range_end': 13}, '0,2,4,9,12'),
        (('1,3,5-8,10-11,15',), {'range_end': 20}, '0,2,4,9,12-14,16-19'),
        (('1,3,5-8,10-11,15',), {'range_end': 0}, ''),
        (('1,3,5-8,10-11,15',), {'range_start': -1}, '0,2,4,9,12-14'),
        (('1,3,5-8,10-11,15',), {'range_end': -1}, ''),
        (('1,3,5-8',), {'range_start': 1, 'range_end': 1}, ''),
        (('1,3,5-8',), {'range_start': 2, 'range_end': 2}, ''),
        (('1,3,5-8',), {'range_start': 2, 'range_end': 3}, '2'),
        (('1,3,5-8',), {'range_start': -10, 'range_end': -5}, ''),
        (('1,3,5-8',), {'range_start': 20, 'range_end': 10}, ''),
        (('',), {}, ''),
    ],
)
def test_complement_int_list_documented_examples(args, kwargs, expected):
    assert strutils.complement_int_list(*args, **kwargs) == expected


# ---------------------------------------------------------------- int_ranges_from_int_list

def test_int_ranges_from_int_list_documented_example():
    assert strutils.int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1), (3, 3), (5, 8), (10, 11), (15, 15),
    )


def test_int_ranges_from_int_list_single_value():
    assert strutils.int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty_string():
    assert strutils.int_ranges_from_int_list('') == ()


# ---------------------------------------------------------------- MultiReplace / multi_replace

def test_multi_replace_class_dict_mapping():
    m = strutils.MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_class_iterable_of_tuples():
    m = strutils.MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_class_regex_keys():
    m = strutils.MultiReplace({r'\d+': 'N'}, regex=True)
    assert m.sub('a1b22') == 'aNbN'


def test_multi_replace_class_regex_flags():
    m = strutils.MultiReplace({'foo': 'x'}, regex=True, flags=re.IGNORECASE)
    assert m.sub('FOO') == 'x'


def test_multi_replace_function_documented_example():
    result = strutils.multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_passes_kwargs_through():
    result = strutils.multi_replace('a1b22', {r'\d+': 'N'}, regex=True)
    assert result == 'aNbN'


# ---------------------------------------------------------------- unwrap_text

def test_unwrap_text_documented_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert strutils.unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_ending_none_returns_list():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert strutils.unwrap_text(text, ending=None) == [
        'Short lines wrapped small.',
        'Another paragraph.',
    ]


def test_unwrap_text_custom_ending():
    text = "one\ntwo\n\nthree"
    assert strutils.unwrap_text(text, ending=' | ') == 'one two | three'


# ---------------------------------------------------------------- removeprefix

def test_removeprefix_removes_present_prefix():
    assert strutils.removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_prefix_unchanged():
    assert strutils.removeprefix('foobar', 'baz') == 'foobar'


def test_removeprefix_whole_string_is_prefix():
    assert strutils.removeprefix('foo', 'foo') == ''
