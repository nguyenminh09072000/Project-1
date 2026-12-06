import re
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
    MultiReplace,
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


# ---------------------------------------------------------------- slugify
def test_slugify_default_delimiter_and_strips_punctuation():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_custom_delimiter():
    assert slugify('First post! Hi!!!!~1    ', delim='-') == 'first-post-hi-1'


def test_slugify_ascii_flag_produces_ascii_slug():
    result = slugify("Kurt Gödel's pretty cool.", ascii=True)
    text = result.decode('ascii') if isinstance(result, bytes) else result
    assert text == 'kurt_goedel_s_pretty_cool'


# ---------------------------------------------------------------- split_punct_ws
def test_split_punct_ws_splits_on_punctuation_and_whitespace():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


# ---------------------------------------------------------------- unit_len
def test_unit_len_pluralizes_for_multiple_items():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_counts_string_length():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_iterable_reads_no_worries():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_default_noun_is_item():
    assert unit_len([1, 2]) == '2 items'


# ---------------------------------------------------------------- ordinalize
@pytest.mark.parametrize(
    'number, expected',
    [
        (1, '1st'),
        (2, '2nd'),
        (3, '3rd'),
        (4, '4th'),
        (1515, '1515th'),
        (3694839230, '3694839230th'),
    ],
)
def test_ordinalize_integers(number, expected):
    assert ordinalize(number) == expected


def test_ordinalize_string_number():
    assert ordinalize('1') == '1st'


def test_ordinalize_non_digit_string_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'


# ---------------------------------------------------------------- cardinalize
def test_cardinalize_pluralizes_when_count_not_one():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_preserves_case_and_pluralizes_with_es():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_singular_when_count_is_one():
    assert cardinalize('vowel', 1) == 'vowel'


def test_cardinalize_plural_when_count_is_zero():
    assert cardinalize('vowel', 0) == 'vowels'


# ---------------------------------------------------------------- singularize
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


# ---------------------------------------------------------------- pluralize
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
    assert find_hashtags('nothing to see here') == []


def test_find_hashtags_supports_fullwidth_hashmark():
    assert find_hashtags('\uff03tag') == ['tag']


def test_find_hashtags_supports_unicode_hashtag():
    assert find_hashtags('#caf\u00e9') == ['caf\u00e9']


# ---------------------------------------------------------------- a10n
@pytest.mark.parametrize(
    'word, expected',
    [
        ('abbreviation', 'a10n'),
        ('internationalization', 'i18n'),
        ('', ''),
    ],
)
def test_a10n_documented_examples(word, expected):
    assert a10n(word) == expected


# ---------------------------------------------------------------- strip_ansi
def test_strip_ansi_str_removes_escape_codes():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[0m\x1b[1;36mart\x1b[46;34m')
    assert isinstance(result, bytes)
    assert result == b'art'


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[0m\x1b[1;36mart\x1b[46;34m'))
    assert isinstance(result, bytearray)
    assert result == bytearray(b'art')


# ---------------------------------------------------------------- asciify
def test_asciify_deaccents_to_ascii_bytes():
    result = asciify('Beyonc\u00e9')
    assert isinstance(result, bytes)
    assert result == b'Beyonce'


# ---------------------------------------------------------------- is_ascii
def test_is_ascii_false_for_accented_text():
    assert is_ascii('Beyonc\u00e9') is False


def test_is_ascii_true_for_plain_text():
    assert is_ascii('Beyonce') is True


def test_is_ascii_accepts_ascii_bytes():
    assert is_ascii(b'Beyonce') is True


def test_is_ascii_rejects_non_ascii_bytes():
    assert is_ascii('Beyonc\u00e9'.encode('utf-8')) is False


def test_is_ascii_non_text_raises_value_error():
    with pytest.raises(ValueError):
        is_ascii(123)


# ---------------------------------------------------------------- bytes2human
@pytest.mark.parametrize(
    'nbytes, ndigits, expected',
    [
        (128991, 0, '126K'),
        (100001221, 0, '95M'),
        (0, 2, '0.00B'),
    ],
)
def test_bytes2human_documented_examples(nbytes, ndigits, expected):
    assert bytes2human(nbytes, ndigits) == expected


# ---------------------------------------------------------------- html2text
def test_html2text_documented_example():
    result = html2text(
        '<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>'
    )
    assert result == 'Test &(\u0394\u03b7\u03bc\u03ce)'


def test_html2text_strips_tags():
    assert html2text('<b>bold</b> text') == 'bold text'


# ---------------------------------------------------------------- gzip / gunzip
def test_gzip_bytes_documented_compressed_length():
    assert len(gzip_bytes(b'a' * 10000)) == 46


def test_gunzip_bytes_roundtrip():
    assert gunzip_bytes(gzip_bytes(b'bytesahoy!')) == b'bytesahoy!'


def test_gunzip_bytes_roundtrip_empty():
    assert gunzip_bytes(gzip_bytes(b'')) == b''


@pytest.mark.parametrize('level', range(1, 10))
def test_gzip_bytes_roundtrip_each_level(level):
    data = b'hello gzip level test ' * 20
    assert gunzip_bytes(gzip_bytes(data, level=level)) == data


# ---------------------------------------------------------------- iter_splitlines
def test_iter_splitlines_unix_line_endings():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_mixed_line_endings():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_returns_iterator():
    result = iter_splitlines('a\nb')
    assert hasattr(result, '__next__')


# ---------------------------------------------------------------- indent
def test_indent_prefixes_each_non_empty_line():
    assert indent('hi\nbye', '  ') == '  hi\n  bye'


def test_indent_skips_empty_lines_by_default():
    assert indent('hi\n\nbye', '  ') == '  hi\n\n  bye'


def test_indent_custom_newline_used_for_rejoin():
    assert indent('a\nb', '> ', newline='\r\n') == '> a\r\n> b'


def test_indent_custom_key_indents_empty_lines():
    assert indent('a\n\nb', '-', key=lambda line: True) == '-a\n-\n-b'


# ---------------------------------------------------------------- is_uuid
def test_is_uuid_valid_v4_string():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_v1_string_fails_default_v4_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_v1_string_passes_when_version_1():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_accepts_uuid_object():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


def test_is_uuid_rejects_non_uuid_string():
    assert is_uuid('not-a-uuid') is False


# ---------------------------------------------------------------- args2sh / args2cmd / escape_shell_args
ARGS = ['aa', '[bb]', "cc'cc", 'dd"dd']


def test_args2sh_documented_example():
    assert args2sh(ARGS) == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_plain_argument_not_quoted():
    assert args2sh(['aa']) == 'aa'


def test_args2sh_custom_separator():
    assert args2sh(['aa', 'bb'], sep=', ') == 'aa, bb'


def test_args2cmd_documented_example():
    assert args2cmd(ARGS) == "aa [bb] cc'cc dd\\\"dd"


def test_escape_shell_args_sh_style_matches_args2sh():
    assert escape_shell_args(ARGS, style='sh') == args2sh(ARGS)


def test_escape_shell_args_cmd_style_matches_args2cmd():
    assert escape_shell_args(ARGS, style='cmd') == args2cmd(ARGS)


# ---------------------------------------------------------------- parse_int_list
def test_parse_int_list_documented_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_returns_sorted():
    assert parse_int_list('15,1') == [1, 15]


def test_parse_int_list_custom_delimiters():
    assert parse_int_list('1;3:5', delim=';', range_delim=':') == [1, 3, 4, 5]


# ---------------------------------------------------------------- format_int_list
def test_format_int_list_documented_example():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_sorts_input():
    assert format_int_list([3, 1, 2]) == '1-3'


def test_format_int_list_single_value():
    assert format_int_list([1]) == '1'


def test_format_int_list_custom_range_delimiter():
    assert format_int_list([5, 6, 7], range_delim=':') == '5:7'


def test_format_int_list_delim_space():
    assert format_int_list([1, 3, 5, 6], delim_space=True) == '1, 3, 5-6'


# ---------------------------------------------------------------- complement_int_list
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


@pytest.mark.parametrize(
    'range_string, kwargs, expected',
    [
        ('1,3,5-8', {'range_start': 1, 'range_end': 1}, ''),
        ('1,3,5-8', {'range_start': 2, 'range_end': 2}, ''),
        ('1,3,5-8', {'range_start': 2, 'range_end': 3}, '2'),
        ('1,3,5-8', {'range_start': -10, 'range_end': -5}, ''),
        ('1,3,5-8', {'range_start': 20, 'range_end': 10}, ''),
        ('', {}, ''),
    ],
)
def test_complement_int_list_edge_cases(range_string, kwargs, expected):
    assert complement_int_list(range_string, **kwargs) == expected


# ---------------------------------------------------------------- int_ranges_from_int_list
def test_int_ranges_from_int_list_documented_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1),
        (3, 3),
        (5, 8),
        (10, 11),
        (15, 15),
    )


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty_string():
    assert int_ranges_from_int_list('') == ()


# ---------------------------------------------------------------- MultiReplace / multi_replace
def test_multi_replace_dict_documented_example():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_documented_example():
    m = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_default_is_literal_not_regex():
    m = MultiReplace({'.': 'x'})
    assert m.sub('a.b') == 'axb'


def test_multi_replace_regex_keys():
    m = MultiReplace({r'\d+': 'N'}, regex=True)
    assert m.sub('a1 b22') == 'aN bN'


def test_multi_replace_regex_flags_passed_to_engine():
    m = MultiReplace({'hello': 'bye'}, regex=True, flags=re.IGNORECASE)
    assert m.sub('HELLO') == 'bye'


def test_multi_replace_function_documented_example():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_forwards_kwargs():
    assert multi_replace('2 cats', {r'\d': 'N'}, regex=True) == 'N cats'


# ---------------------------------------------------------------- unwrap_text
def test_unwrap_text_documented_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_ending_none_returns_list():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending=None) == [
        'Short lines wrapped small.',
        'Another paragraph.',
    ]


def test_unwrap_text_custom_ending():
    assert unwrap_text('a\nb\n\nc', ending='|') == 'a b|c'


# ---------------------------------------------------------------- removeprefix
def test_removeprefix_removes_present_prefix():
    assert removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_prefix_returns_text_unchanged():
    assert removeprefix('foobar', 'baz') == 'foobar'


def test_removeprefix_whole_string_prefix_returns_empty():
    assert removeprefix('foo', 'foo') == ''
