import re
import sys
import uuid
import zlib

import pytest

import boltons.strutils  # noqa: F401  (full dotted import of the module under test)
from boltons.strutils import (
    DEACCENT_MAP,
    DeaccenterDict,
    HTMLTextExtractor,
    MultiReplace,
    _EMPTY_GZIP_BYTES,
    _NON_EMPTY_GZIP_BYTES,
    _match_case,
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


def test_camel2under_acronym_runs_are_grouped():
    assert camel2under('getHTTPResponseCode') == 'get_http_response_code'
    assert camel2under('HTTPServer') == 'http_server'


def test_camel2under_all_caps_lowercases_without_underscores():
    assert camel2under('ABC') == 'abc'


def test_camel2under_digit_before_capital_splits():
    assert camel2under('abc2Def') == 'abc2_def'


def test_camel2under_empty_and_already_snake():
    assert camel2under('') == ''
    assert camel2under('already_snake') == 'already_snake'


# ---------------------------------------------------------------- under2camel

def test_under2camel_documented_example():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


def test_under2camel_multiple_segments_and_single_word():
    assert under2camel('a_b_c') == 'ABC'
    assert under2camel('single') == 'Single'


def test_under2camel_double_underscore_keeps_underscore_for_empty_segment():
    assert under2camel('a__b') == 'A_B'


# ---------------------------------------------------------------- slugify

def test_slugify_documented_example():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_ascii_flag_returns_bytes_documented():
    assert slugify("Kurt Gödel's pretty cool.", ascii=True) == b'kurt_goedel_s_pretty_cool'


def test_slugify_custom_delimiter():
    assert slugify('Hello World', delim='-') == 'hello-world'


def test_slugify_lower_false_preserves_case():
    assert slugify('Hello World', lower=False) == 'Hello_World'


def test_slugify_ascii_without_lower_keeps_case_as_bytes():
    assert slugify('Gödel', ascii=True, lower=False) == b'Goedel'


def test_slugify_empty_string_returns_empty():
    assert slugify('') == ''


def test_slugify_all_punctuation_returns_delimiter():
    assert slugify('!!!') == '_'


# ---------------------------------------------------------------- split_punct_ws

def test_split_punct_ws_documented_example():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


def test_split_punct_ws_empty_and_only_punctuation():
    assert split_punct_ws('') == []
    assert split_punct_ws('...') == []


def test_split_punct_ws_splits_on_underscore_and_hyphen():
    assert split_punct_ws('a-b_c.d') == ['a', 'b', 'c', 'd']


# ---------------------------------------------------------------- unit_len / cardinalize

def test_unit_len_singular_count_one():
    assert unit_len(range(1), 'item') == '1 item'


def test_unit_len_plural_documented_example():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_documented_number_example():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_empty_reports_no_units():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_two_items_with_y_noun():
    assert unit_len('ab', 'worry') == '2 worries'


def test_cardinalize_count_one_returns_singular():
    assert cardinalize('item', 1) == 'item'


def test_cardinalize_plural_preserves_title_case():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_zero_uses_plural_form():
    assert cardinalize('Wish', 0) == 'Wishes'


def test_cardinalize_plural_of_box():
    assert cardinalize('box', 2) == 'boxes'


# ---------------------------------------------------------------- ordinalize

@pytest.mark.parametrize('number, expected', [
    (1, '1st'),
    (2, '2nd'),
    (3, '3rd'),
    (4, '4th'),
    (0, '0th'),
    (11, '11th'),
    (12, '12th'),
    (13, '13th'),
    (21, '21st'),
    (22, '22nd'),
    (23, '23rd'),
    (101, '101st'),
    (111, '111th'),
    (1515, '1515th'),
    (3694839230, '3694839230th'),
    ('7', '7th'),
])
def test_ordinalize_numeric_suffixes(number, expected):
    assert ordinalize(number) == expected


def test_ordinalize_non_digit_string_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_empty_string_unchanged():
    assert ordinalize('') == ''


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'
    assert ordinalize(22, ext_only=True) == 'nd'
    assert ordinalize(12, ext_only=True) == 'th'


def test_ordinalize_ext_only_non_digit_returns_empty():
    assert ordinalize('hi', ext_only=True) == ''


# ---------------------------------------------------------------- singularize / pluralize

def test_singularize_documented_ies_example():
    assert singularize('Activities') == 'Activity'


def test_singularize_documented_irregular_upper_case():
    assert singularize('FEET') == 'FOOT'


def test_singularize_documented_es_example():
    assert singularize('chances') == 'chance'


def test_singularize_documented_glasses_example():
    assert singularize('Glasses') == 'Glass'


def test_singularize_ses_ending_removes_only_s():
    assert singularize('classes') == 'class'


def test_singularize_ies_after_consonant_gives_y():
    assert singularize('Activities') == 'Activity'


def test_singularize_ies_after_vowel_removes_es():
    assert singularize('cookies') == 'cookie'


def test_singularize_es_after_x_removes_es():
    assert singularize('boxes') == 'box'


def test_singularize_regular_plural_removes_s():
    assert singularize('dogs') == 'dog'
    assert singularize('FACTS') == 'FACT'


def test_singularize_irregular_plural_children_title_case():
    assert singularize('children') == 'child'
    assert singularize('Children') == 'Child'


def test_singularize_irregular_mice_and_people():
    assert singularize('mice') == 'mouse'
    assert singularize('people') == 'person'


def test_singularize_oxen():
    assert singularize('oxen') == 'ox'


def test_singularize_already_singular_irregular_returned_unchanged():
    assert singularize('child') == 'child'
    assert singularize('Sheep') == 'Sheep'


def test_singularize_word_without_trailing_s_returned_unchanged():
    assert singularize('cat') == 'cat'


def test_singularize_two_letter_word_drops_last_letter():
    assert singularize('as') == 'a'


def test_singularize_empty_and_blank_return_original():
    assert singularize('') == ''
    assert singularize('   ') == '   '


def test_pluralize_documented_enemy():
    assert pluralize('enemy') == 'enemies'


def test_pluralize_documented_sheep_unchanged():
    assert pluralize('Sheep') == 'Sheep'


def test_pluralize_documented_friend():
    assert pluralize('friend') == 'friends'


def test_pluralize_regular_consonant_noun_adds_s():
    assert pluralize('cat') == 'cats'


def test_pluralize_vowel_y_noun_adds_s():
    assert pluralize('day') == 'days'


def test_pluralize_consonant_y_becomes_ies_preserving_case():
    assert pluralize('Activity') == 'Activities'
    assert pluralize('city') == 'cities'


def test_pluralize_sibilant_endings_add_es():
    assert pluralize('box') == 'boxes'
    assert pluralize('church') == 'churches'
    assert pluralize('dish') == 'dishes'


def test_pluralize_irregular_child_title_and_upper_case():
    assert pluralize('child') == 'children'
    assert pluralize('Child') == 'Children'
    assert pluralize('CHILD') == 'CHILDREN'


def test_pluralize_irregular_foot_upper_case():
    assert pluralize('FOOT') == 'FEET'


def test_pluralize_already_plural_irregular_unchanged():
    assert pluralize('children') == 'children'


def test_pluralize_empty_returns_original():
    assert pluralize('') == ''


# ---------------------------------------------------------------- _match_case

def test_match_case_lower_master_lowers_disciple():
    assert _match_case('hello', 'WORLD') == 'world'


def test_match_case_upper_master_uppers_disciple():
    assert _match_case('HELLO', 'world') == 'WORLD'


def test_match_case_title_master_titles_disciple():
    assert _match_case('Hello', 'world') == 'World'
    assert _match_case('Hello World', 'foo bar') == 'Foo Bar'


def test_match_case_mixed_master_returns_disciple_unchanged():
    assert _match_case('iPhone', 'foo') == 'foo'


def test_match_case_blank_master_returns_disciple():
    assert _match_case('', 'x') == 'x'
    assert _match_case('   ', 'x') == 'x'


# ---------------------------------------------------------------- is_ascii

@pytest.mark.parametrize('text, expected', [
    ('Beyonce', True),
    ('Beyoncé', False),
    ('', True),
    ('\x7f', True),
    ('\x80', False),
])
def test_is_ascii_str(text, expected):
    assert is_ascii(text) is expected


@pytest.mark.parametrize('text, expected', [
    (b'abc', True),
    (b'', True),
    (b'\xff', False),
])
def test_is_ascii_bytes(text, expected):
    assert is_ascii(text) is expected


@pytest.mark.parametrize('bad', [None, 123, ['a']])
def test_is_ascii_non_text_raises_value_error(bad):
    with pytest.raises(ValueError):
        is_ascii(bad)


# ---------------------------------------------------------------- asciify

def test_asciify_documented_example():
    assert asciify('Beyoncé') == b'Beyonce'


def test_asciify_ascii_input_passes_through():
    assert asciify('abc') == b'abc'
    assert asciify('') == b''


def test_asciify_deaccents_latin_ligatures_and_letters():
    assert asciify('Æsir') == b'AEsir'
    assert asciify('straße') == b'strasse'
    assert asciify('Ø') == b'OE'
    assert asciify('Þ') == b'Th'


def test_asciify_smart_quotes_map_to_ascii_quotes():
    assert asciify('\u201chello\u201d') == b'"hello"'
    assert asciify('\u2018x\u2019') == b"'x'"


def test_asciify_combining_macron_strips_to_base_letter():
    assert asciify('\u0100') == b'A'
    assert asciify('\u0101') == b'a'


def test_asciify_compatibility_superscript_normalizes_to_digit():
    assert asciify('\u00b2') == b'2'


def test_asciify_unmappable_char_replaced_with_question_mark():
    assert asciify('\u20ac') == b'?'
    assert asciify('\u0416') == b'?'


def test_asciify_ignore_drops_unmappable_chars():
    assert asciify('\u20ac', ignore=True) == b''
    assert asciify('Beyonc\u00e9\u20ac', ignore=True) == b'Beyonce'


def test_asciify_diaeresis_capital_e_should_map_to_e():
    # Basic deaccenting should turn Ë into E; the diaeresis branch in
    # DeaccenterDict currently maps it to None (deleted).
    assert asciify('\u00cb') == b'E'


# ---------------------------------------------------------------- DeaccenterDict / DEACCENT_MAP

def test_deaccent_map_is_deaccenter_dict_with_base_entries():
    assert isinstance(DEACCENT_MAP, DeaccenterDict)
    assert DEACCENT_MAP[0xe9] == 'e'
    assert DEACCENT_MAP[0xdf] == 'ss'


def test_deaccenter_dict_returns_existing_value_without_missing():
    assert DeaccenterDict({0xe9: 'e'})[0xe9] == 'e'


def test_deaccenter_dict_missing_decomposable_returns_base_ordinal():
    assert DeaccenterDict()[ord('\u0101')] == ord('A')


def test_deaccenter_dict_caches_missing_lookup():
    d = DeaccenterDict()
    d[ord('\u0101')]
    assert ord('\u0101') in d


def test_deaccenter_dict_non_decomposable_returns_key_itself():
    assert DeaccenterDict()[ord('\u20ac')] == ord('\u20ac')


def test_deaccenter_dict_compat_decomposition_returns_key_itself():
    assert DeaccenterDict()[ord('\u00b2')] == ord('\u00b2')


# ---------------------------------------------------------------- find_hashtags

def test_find_hashtags_documented_example_ignores_url_anchor():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_multiple_tags():
    assert find_hashtags('#one #two') == ['one', 'two']


def test_find_hashtags_underscore_and_punctuation():
    assert find_hashtags('#tag_1, #tag2!') == ['tag_1', 'tag2']


def test_find_hashtags_newline_counts_as_boundary():
    assert find_hashtags('line\n#tag') == ['tag']


def test_find_hashtags_no_match_inside_word_or_adjacent_hash():
    assert find_hashtags('x#notag') == []
    assert find_hashtags('#a#b') == ['a']


def test_find_hashtags_empty_and_no_tags():
    assert find_hashtags('') == []
    assert find_hashtags('no tags here') == []
    assert find_hashtags('# alone') == []


def test_find_hashtags_fullwidth_hashmark_with_cjk():
    assert find_hashtags('\uff03\u80af\u5fb7\u57fa') == ['\u80af\u5fb7\u57fa']


# ---------------------------------------------------------------- a10n

@pytest.mark.parametrize('word, expected', [
    ('abbreviation', 'a10n'),
    ('internationalization', 'i18n'),
    ('', ''),
    ('a', 'a'),
    ('ab', 'ab'),
    ('abc', 'a1c'),
    ('abcd', 'a2d'),
])
def test_a10n_cases(word, expected):
    assert a10n(word) == expected


# ---------------------------------------------------------------- strip_ansi

def test_strip_ansi_documented_example():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_plain_text_unchanged():
    assert strip_ansi('plain') == 'plain'
    assert strip_ansi('') == ''


def test_strip_ansi_color_wrapped_text():
    assert strip_ansi('\x1b[31mred\x1b[0m') == 'red'


def test_strip_ansi_private_mode_csi_sequence():
    assert strip_ansi('\x1b[?25l') == ''


def test_strip_ansi_empty_csi_parameters():
    assert strip_ansi('\x1b[1;38;5;196mX\x1b[m') == 'X'


def test_strip_ansi_two_byte_escape_sequence():
    assert strip_ansi('a\x1bMb') == 'ab'


def test_strip_ansi_preserves_unicode_text():
    assert strip_ansi('\x1b[31m\u65e5\u672c\x1b[0m') == '\u65e5\u672c'


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[31mred\x1b[0m')
    assert isinstance(result, bytes)
    assert result == b'red'


def test_strip_ansi_bytes_without_escapes_returns_bytes():
    assert strip_ansi(b'plain') == b'plain'


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[31mred\x1b[0m'))
    assert isinstance(result, bytearray)
    assert result == bytearray(b'red')


# ---------------------------------------------------------------- bytes2human

def test_bytes2human_documented_kilobytes():
    assert bytes2human(128991) == '126K'


def test_bytes2human_documented_megabytes():
    assert bytes2human(100001221) == '95M'


def test_bytes2human_documented_zero_with_digits():
    assert bytes2human(0, 2) == '0.00B'


def test_bytes2human_zero_default_digits():
    assert bytes2human(0) == '0B'


def test_bytes2human_below_kilobyte_uses_bytes_unit():
    assert bytes2human(1023) == '1023B'


def test_bytes2human_just_above_kilobyte():
    assert bytes2human(1025) == '1K'


def test_bytes2human_fractional_with_one_digit():
    assert bytes2human(1536, 1) == '1.5K'


def test_bytes2human_two_digits_rounds_correctly():
    assert bytes2human(128991, 2) == '125.97K'


def test_bytes2human_gigabytes_with_two_digits():
    assert bytes2human(1500 * 1024 ** 2, 2) == '1.46G'


def test_bytes2human_negative_uses_absolute_unit():
    assert bytes2human(-128991) == '-126K'
    assert bytes2human(-1536, 1) == '-1.5K'


def test_bytes2human_exact_mebibyte_uses_m_unit():
    assert bytes2human(1024 ** 2) == '1M'


def test_bytes2human_exact_kibibyte_uses_k_unit():
    assert bytes2human(1024) == '1K'


# ---------------------------------------------------------------- HTML

def test_html2text_strips_tags():
    assert html2text('<p>Hello <b>world</b></p>') == 'Hello world'


def test_html2text_empty_and_plain():
    assert html2text('') == ''
    assert html2text('plain text') == 'plain text'


def test_html2text_named_entities():
    assert html2text('&amp;') == '&'
    assert html2text('&lt;b&gt;') == '<b>'
    assert html2text('a&nbsp;b') == 'a\xa0b'


def test_html2text_documented_example_with_charrefs():
    html = '<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>'
    assert html2text(html) == 'Test &(\u0394\u03b7\u03bc\u03ce)'


def test_html_text_extractor_decimal_charref():
    ext = HTMLTextExtractor()
    ext.handle_charref('65')
    assert ext.get_text() == 'A'


def test_html_text_extractor_hex_charref_lower_and_upper_x():
    ext = HTMLTextExtractor()
    ext.handle_charref('x41')
    ext.handle_charref('X41')
    assert ext.get_text() == 'AA'


def test_html_text_extractor_known_entity():
    ext = HTMLTextExtractor()
    ext.handle_entityref('amp')
    ext.handle_entityref('nbsp')
    assert ext.get_text() == '&\xa0'


def test_html_text_extractor_unknown_entity_kept_literally():
    ext = HTMLTextExtractor()
    ext.handle_entityref('bogus')
    assert ext.get_text() == '&bogus;'


def test_html_text_extractor_handle_data_accumulates():
    ext = HTMLTextExtractor()
    ext.handle_data('ab')
    ext.handle_data('cd')
    assert ext.get_text() == 'abcd'
    assert HTMLTextExtractor().get_text() == ''


# ---------------------------------------------------------------- gzip

def test_gunzip_bytes_documented_empty_payload():
    assert gunzip_bytes(_EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_documented_non_empty_payload():
    assert gunzip_bytes(_NON_EMPTY_GZIP_BYTES).rstrip() == b'bytesahoy!'


def test_gunzip_bytes_invalid_data_raises_zlib_error():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'not gzip data')


def test_gzip_bytes_output_has_gzip_magic():
    assert gzip_bytes(b'x')[:2] == b'\x1f\x8b'


def test_gzip_bytes_returns_bytes():
    assert isinstance(gzip_bytes(b'abc'), bytes)


def test_gzip_bytes_repetitive_data_compresses_well():
    assert len(gzip_bytes(b'a' * 10000)) < 100


@pytest.mark.parametrize('level', [1, 6, 9])
def test_gzip_gunzip_round_trip_at_levels(level):
    data = b'hello gzip world ' * 20
    assert gunzip_bytes(gzip_bytes(data, level)) == data


def test_gzip_gunzip_round_trip_empty():
    assert gunzip_bytes(gzip_bytes(b'')) == b''


def test_gzip_bytes_invalid_level_raises_value_error():
    with pytest.raises(ValueError):
        gzip_bytes(b'x', level=10)


# ---------------------------------------------------------------- iter_splitlines / indent

def test_iter_splitlines_documented_newlines():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_documented_mixed_endings():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_yields_nothing():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_no_newline_single_line():
    assert list(iter_splitlines('abc')) == ['abc']


def test_iter_splitlines_simple_two_lines():
    assert list(iter_splitlines('a\nb')) == ['a', 'b']


def test_iter_splitlines_crlf_is_single_break():
    assert list(iter_splitlines('a\r\nb')) == ['a', 'b']


def test_iter_splitlines_blank_line_in_middle():
    assert list(iter_splitlines('a\n\nb')) == ['a', '', 'b']


def test_iter_splitlines_trailing_newline_yields_empty_tail():
    assert list(iter_splitlines('a\n')) == ['a', '']


def test_iter_splitlines_lone_newline():
    assert list(iter_splitlines('\n')) == ['', '']


def test_iter_splitlines_vertical_tab_form_feed_nel_and_separators():
    text = 'a\x0bb\x0cc\x85d\u2028e\u2029f'
    assert list(iter_splitlines(text)) == ['a', 'b', 'c', 'd', 'e', 'f']


def test_iter_splitlines_returns_iterator():
    it = iter_splitlines('a\nb')
    assert iter(it) is it


def test_indent_prefixes_non_empty_lines():
    assert indent('hi\nbye', '  ') == '  hi\n  bye'


def test_indent_leaves_empty_lines_alone_by_default():
    assert indent('hi\n\nbye', '> ') == '> hi\n\n> bye'


def test_indent_custom_newline():
    assert indent('a\nb', '-', newline='|') == '-a|-b'


def test_indent_custom_key_filters_lines():
    assert indent('a\nb', '  ', key=lambda s: s.startswith('x')) == 'a\nb'


def test_indent_key_always_true_indents_every_line():
    assert indent('a\nb', '>', key=lambda s: True) == '>a\n>b'


def test_indent_empty_text():
    assert indent('', '  ') == ''


def test_indent_trailing_newline_preserved():
    assert indent('hi\n', '> ') == '> hi\n'


# ---------------------------------------------------------------- is_uuid

def test_is_uuid_documented_version_four_string():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_documented_version_one_string_fails_default_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_documented_version_one_string_with_version_one():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_accepts_uuid_objects():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True
    assert is_uuid(uuid.UUID('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9')) is False


def test_is_uuid_invalid_string_returns_false():
    assert is_uuid('not-a-uuid') is False
    assert is_uuid('') is False


def test_is_uuid_non_string_types_return_false():
    assert is_uuid(None) is False
    assert is_uuid(123) is False


# ---------------------------------------------------------------- args2sh

def test_args2sh_documented_example():
    assert args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_empty_list():
    assert args2sh([]) == ''


def test_args2sh_empty_argument_quoted():
    assert args2sh(['']) == "''"


def test_args2sh_safe_characters_not_quoted():
    assert args2sh(['a=b', 'x/y.z', '@h%+:,']) == 'a=b x/y.z @h%+:,'


def test_args2sh_space_requires_quotes():
    assert args2sh(['a b']) == "'a b'"


def test_args2sh_dollar_requires_quotes():
    assert args2sh(['$HOME']) == "'$HOME'"


def test_args2sh_single_quote_escaped_with_double_quotes():
    assert args2sh(["it's"]) == "'it'\"'\"'s'"


def test_args2sh_custom_separator():
    assert args2sh(['a', 'b'], sep=',') == 'a,b'


# ---------------------------------------------------------------- args2cmd

def test_args2cmd_documented_example():
    assert args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == 'aa [bb] cc\'cc dd\\"dd'


def test_args2cmd_empty_list():
    assert args2cmd([]) == ''


def test_args2cmd_empty_argument_quoted():
    assert args2cmd(['']) == '""'
    assert args2cmd(['a', '']) == 'a ""'


def test_args2cmd_embedded_double_quote_is_backslashed():
    assert args2cmd(['a"b']) == 'a\\"b'


def test_args2cmd_backslash_not_before_quote_unchanged():
    assert args2cmd(['a\\b']) == 'a\\b'


def test_args2cmd_trailing_backslash_unquoted_unchanged():
    assert args2cmd(['a\\']) == 'a\\'


def test_args2cmd_backslash_before_quote_is_doubled_then_escaped():
    assert args2cmd(['a\\"b']) == 'a\\\\\\"b'


def test_args2cmd_space_and_tab_argument_is_quoted():
    assert args2cmd(['a b\tc']) == '"a b\tc"'


def test_args2cmd_space_alone_should_be_quoted():
    assert args2cmd(['a b']) == '"a b"'


def test_args2cmd_tab_alone_should_be_quoted():
    assert args2cmd(['a\tb']) == '"a\tb"'


def test_args2cmd_plain_arguments_joined_by_space():
    assert args2cmd(['ab', 'cd']) == 'ab cd'


def test_args2cmd_custom_separator_should_be_used():
    assert args2cmd(['a', 'b'], sep=',') == 'a,b'


# ---------------------------------------------------------------- escape_shell_args

def test_escape_shell_args_explicit_sh_style():
    assert escape_shell_args(['a b', "it's"], style='sh') == "'a b' 'it'\"'\"'s'"


def test_escape_shell_args_explicit_sh_style_custom_separator():
    assert escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a,b'


def test_escape_shell_args_explicit_cmd_style():
    assert escape_shell_args(['a"b'], style='cmd') == 'a\\"b'


def test_escape_shell_args_default_style_picks_platform_format():
    args = ['a b', 'c']
    expected = args2cmd(args) if sys.platform == 'win32' else args2sh(args)
    assert escape_shell_args(args) == expected


def test_escape_shell_args_unknown_style_raises_value_error():
    with pytest.raises(ValueError, match='style expected one of'):
        escape_shell_args(['a'], style='bogus')


# ---------------------------------------------------------------- parse_int_list

def test_parse_int_list_documented_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_empty_string():
    assert parse_int_list('') == []


def test_parse_int_list_single_value_and_degenerate_range():
    assert parse_int_list('5') == [5]
    assert parse_int_list('5-5') == [5]


def test_parse_int_list_reversed_range_is_normalized():
    assert parse_int_list('8-5') == [5, 6, 7, 8]


def test_parse_int_list_empty_segments_skipped():
    assert parse_int_list('1,,2,') == [1, 2]


def test_parse_int_list_whitespace_tolerated_and_sorted():
    assert parse_int_list(' 1 , 3 ') == [1, 3]
    assert parse_int_list('3,1,2') == [1, 2, 3]


def test_parse_int_list_custom_delimiters():
    assert parse_int_list('1;2:4', delim=';', range_delim=':') == [1, 2, 3, 4]


def test_parse_int_list_invalid_token_raises_value_error():
    with pytest.raises(ValueError):
        parse_int_list('a')
    with pytest.raises(ValueError):
        parse_int_list('1,x')


# ---------------------------------------------------------------- format_int_list

def test_format_int_list_documented_example():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_empty():
    assert format_int_list([]) == ''


def test_format_int_list_single_value():
    assert format_int_list([7]) == '7'


def test_format_int_list_two_contiguous_values_form_range():
    assert format_int_list([1, 2]) == '1-2'


def test_format_int_list_contiguous_then_single():
    assert format_int_list([1, 2, 4]) == '1-2,4'


def test_format_int_list_unsorted_input_is_sorted():
    assert format_int_list([5, 1, 2, 3]) == '1-3,5'


def test_format_int_list_repeated_values_collapsed():
    assert format_int_list([1, 1, 2]) == '1-2'
    assert format_int_list([1, 2, 2, 3]) == '1-3'


def test_format_int_list_zero_start_range():
    assert format_int_list([0, 1, 2]) == '0-2'


def test_format_int_list_delim_space_adds_space_after_delimiter():
    assert format_int_list([1, 2, 4], delim_space=True) == '1-2, 4'


def test_format_int_list_custom_delimiters():
    assert format_int_list([1, 2, 3, 5], delim=';', range_delim=':') == '1:3;5'


# ---------------------------------------------------------------- complement_int_list

def test_complement_int_list_documented_default():
    assert complement_int_list('1,3,5-8,10-11,15') == '0,2,4,9,12-14'


def test_complement_int_list_documented_range_start_one():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=1) == '2,4,9,12-14'


def test_complement_int_list_documented_range_start_three():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=3) == '4,9,12-14'


def test_complement_int_list_documented_range_end_fourteen_exclusive():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=14) == '0,2,4,9,12-13'


def test_complement_int_list_documented_range_end_twenty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=20) == '0,2,4,9,12-14,16-19'


def test_complement_int_list_documented_range_end_zero_and_negative():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=0) == ''
    assert complement_int_list('1,3,5-8,10-11,15', range_end=-1) == ''


def test_complement_int_list_documented_narrow_window():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'
    assert complement_int_list('1,3,5-8', range_start=2, range_end=2) == ''


def test_complement_int_list_documented_inverted_window_is_empty():
    assert complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_documented_empty_input():
    assert complement_int_list('') == ''


def test_complement_int_list_empty_input_with_range_start_gives_empty():
    assert complement_int_list('', range_start=5) == ''


def test_complement_int_list_empty_input_with_range_end():
    assert complement_int_list('', range_end=3) == '0-2'


def test_complement_int_list_custom_delimiter_used_in_output():
    assert complement_int_list('1;3', delim=';') == '0;2'


# ---------------------------------------------------------------- int_ranges_from_int_list

def test_int_ranges_from_int_list_documented_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1), (3, 3), (5, 8), (10, 11), (15, 15))


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty():
    assert int_ranges_from_int_list('') == ()


def test_int_ranges_from_int_list_degenerate_and_reversed_range():
    assert int_ranges_from_int_list('5-5') == ((5, 5),)
    assert int_ranges_from_int_list('8-5') == ((5, 8),)


def test_int_ranges_from_int_list_overlapping_values_merge():
    assert int_ranges_from_int_list('1-3,2') == ((1, 3),)


def test_int_ranges_from_int_list_custom_delimiters():
    assert int_ranges_from_int_list('1:3;5', delim=';', range_delim=':') == ((1, 3), (5, 5))


# ---------------------------------------------------------------- MultiReplace / multi_replace

def test_multi_replace_dict_documented_example():
    sub = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert sub.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_of_tuples_documented_example():
    sub = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert sub.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_is_single_pass_documented_dict_order_example():
    sub = MultiReplace({'foo': 'baz', 'baz': 'bar'})
    assert sub.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_list_order_documented_single_pass():
    sub = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert sub.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_earlier_pattern_wins_on_overlap():
    assert MultiReplace([('ab', 'X'), ('a', 'Y')]).sub('abab') == 'XX'


def test_multi_replace_reversed_order_changes_overlap_result():
    assert MultiReplace([('a', 'Y'), ('ab', 'X')]).sub('abab') == 'YbYb'


def test_multi_replace_regex_true_treats_keys_as_patterns():
    assert MultiReplace([(r'\d+', '#')], regex=True).sub('a12b3') == 'a#b#'


def test_multi_replace_default_treats_keys_literally():
    assert MultiReplace([(r'\d+', '#')]).sub('a12b3') == 'a12b3'


def test_multi_replace_compiled_pattern_used_as_regex():
    assert MultiReplace([(re.compile(r'\d+'), '#')]).sub('a12b3') == 'a#b#'


def test_multi_replace_mixed_string_and_compiled_keys():
    sub = MultiReplace([('cat', 'dog'), (re.compile(r'\d+'), 'N')])
    assert sub.sub('cat 42') == 'dog N'


def test_multi_replace_flags_applied_to_pattern():
    assert MultiReplace([('hello', 'bye')], flags=re.IGNORECASE).sub('Hello HELLO') == 'bye bye'


def test_multi_replace_special_characters_escaped_by_default():
    assert MultiReplace({'.': '!'}).sub('a.b ab') == 'a!b ab'


def test_multi_replace_empty_replacement_value():
    assert MultiReplace({'a': ''}).sub('banana') == 'bnn'


def test_multi_replace_no_match_and_empty_text():
    sub = MultiReplace({'x': 'y'})
    assert sub.sub('abc') == 'abc'
    assert sub.sub('') == ''


def test_multi_replace_empty_map_leaves_text_unchanged():
    assert MultiReplace({}).sub('abc') == 'abc'


def test_multi_replace_function_documented_example():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_forwards_kwargs():
    assert multi_replace('a1b', [(r'\d', '#')], regex=True) == 'a#b'


# ---------------------------------------------------------------- unwrap_text

def test_unwrap_text_documented_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_joins_single_paragraph_lines_with_space():
    assert unwrap_text('line one\nline two') == 'line one line two'


def test_unwrap_text_custom_ending_between_paragraphs():
    assert unwrap_text('a\n\nb', ending='\n') == 'a\nb'


def test_unwrap_text_ending_none_returns_list_of_paragraphs():
    assert unwrap_text('a\nb\n\nc', ending=None) == ['a b', 'c']


def test_unwrap_text_empty_input():
    assert unwrap_text('') == ''
    assert unwrap_text('', ending=None) == []


def test_unwrap_text_strips_whitespace_around_lines():
    assert unwrap_text('a  \n   b  ', ending=' ') == 'a b'


# ---------------------------------------------------------------- removeprefix

def test_removeprefix_removes_present_prefix():
    assert removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_prefix_returns_text():
    assert removeprefix('foobar', 'baz') == 'foobar'


def test_removeprefix_whole_string_is_prefix():
    assert removeprefix('foo', 'foo') == ''


def test_removeprefix_empty_prefix_returns_text():
    assert removeprefix('foo', '') == 'foo'


def test_removeprefix_removes_only_once():
    assert removeprefix('aaa', 'a') == 'aa'


def test_removeprefix_empty_text():
    assert removeprefix('', 'a') == ''


def test_removeprefix_is_case_sensitive():
    assert removeprefix('Foo', 'foo') == 'Foo'
