import collections
import re
import sys
import uuid
import zlib

import pytest

import boltons.strutils as strutils


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def linux(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')


@pytest.fixture
def windows(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')


# ---------------------------------------------------------------------------
# __all__
# ---------------------------------------------------------------------------

def test_all_names_are_defined_and_unique():
    names = strutils.__all__
    assert len(names) == len(set(names))
    for name in names:
        assert hasattr(strutils, name), name


# ---------------------------------------------------------------------------
# camel2under / under2camel
# ---------------------------------------------------------------------------

def test_camel2under_basic_camel_case():
    assert strutils.camel2under('BasicParseTest') == 'basic_parse_test'


def test_camel2under_empty_string():
    assert strutils.camel2under('') == ''


def test_camel2under_all_uppercase_has_no_separators():
    assert strutils.camel2under('ABC') == 'abc'


def test_camel2under_leading_capital_not_prefixed():
    assert strutils.camel2under('Foo') == 'foo'


def test_camel2under_acronym_followed_by_word():
    assert strutils.camel2under('parseHTTPResponse') == 'parse_http_response'


def test_camel2under_digit_before_capital_gets_separator():
    assert strutils.camel2under('Version2Update') == 'version2_update'


def test_camel2under_snake_case_unchanged():
    assert strutils.camel2under('already_snake') == 'already_snake'


def test_under2camel_basic():
    assert strutils.under2camel('complex_tokenizer') == 'ComplexTokenizer'


def test_under2camel_single_word():
    assert strutils.under2camel('word') == 'Word'


def test_under2camel_empty_segment_becomes_underscore():
    assert strutils.under2camel('a__b') == 'A_B'


def test_under2camel_lowercases_rest_of_each_word():
    assert strutils.under2camel('HELLO_world') == 'HelloWorld'


# ---------------------------------------------------------------------------
# split_punct_ws / slugify
# ---------------------------------------------------------------------------

def test_split_punct_ws_docstring_example():
    assert strutils.split_punct_ws('First post! Hi!!!!~1    ') == [
        'First', 'post', 'Hi', '1']


def test_split_punct_ws_empty_string():
    assert strutils.split_punct_ws('') == []


def test_split_punct_ws_only_punctuation_and_whitespace():
    assert strutils.split_punct_ws('!?.,  \t') == []


def test_split_punct_ws_underscore_is_a_separator():
    assert strutils.split_punct_ws('under_score') == ['under', 'score']


def test_split_punct_ws_multiple_separators_collapse():
    assert strutils.split_punct_ws('a,b;;c') == ['a', 'b', 'c']


def test_slugify_docstring_example():
    assert strutils.slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_custom_delim():
    assert strutils.slugify('Hello World', delim='-') == 'hello-world'


def test_slugify_lower_false_keeps_case():
    assert strutils.slugify('Hello World', lower=False) == 'Hello_World'


def test_slugify_empty_string_returns_empty():
    assert strutils.slugify('') == ''


def test_slugify_only_punctuation_returns_delim():
    assert strutils.slugify('!!!') == '_'


def test_slugify_default_returns_str():
    assert isinstance(strutils.slugify('Hello'), str)


def test_slugify_ascii_docstring_example_returns_bytes():
    result = strutils.slugify("Kurt G\u00f6del's pretty cool.", ascii=True)
    assert result == b'kurt_goedel_s_pretty_cool'
    assert isinstance(result, bytes)


def test_slugify_ascii_lower_false():
    assert strutils.slugify('\u00dcn\u00fc', ascii=True, lower=False) == b'Uenue'


def test_slugify_ascii_plain_input():
    assert strutils.slugify('Hello World', ascii=True) == b'hello_world'


# ---------------------------------------------------------------------------
# unit_len / cardinalize / pluralize / singularize
# ---------------------------------------------------------------------------

def test_unit_len_single_item_uses_singular():
    assert strutils.unit_len(['x'], 'item') == '1 item'


def test_unit_len_default_noun_single_item():
    assert strutils.unit_len([1]) == '1 item'


def test_unit_len_docstring_plural_example():
    assert strutils.unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_docstring_vowels_example():
    assert strutils.unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_docstring_example():
    assert strutils.unit_len([], 'worry') == 'No worries'


def test_unit_len_empty_uses_plural_noun():
    assert strutils.unit_len('', 'cat') == 'No cats'


def test_cardinalize_singular_count_keeps_noun():
    assert strutils.cardinalize('vowel', 1) == 'vowel'


def test_cardinalize_zero_pluralizes():
    assert strutils.cardinalize('vowel', 0) == 'vowels'


def test_cardinalize_preserves_case_wish_to_wishes():
    assert strutils.cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_box_to_boxes():
    assert strutils.cardinalize('box', 2) == 'boxes'


def test_pluralize_consonant_y_becomes_ies():
    assert strutils.pluralize('enemy') == 'enemies'


def test_pluralize_capitalized_y_becomes_ies():
    assert strutils.pluralize('Enemy') == 'Enemies'


def test_pluralize_city():
    assert strutils.pluralize('city') == 'cities'


def test_pluralize_ch_ending_adds_es():
    assert strutils.pluralize('church') == 'churches'


def test_pluralize_sh_ending_adds_es():
    assert strutils.pluralize('dish') == 'dishes'


def test_pluralize_wish_is_capitalized_correctly():
    assert strutils.pluralize('Wish') == 'Wishes'


def test_pluralize_irregular_child():
    assert strutils.pluralize('child') == 'children'


def test_pluralize_irregular_person():
    assert strutils.pluralize('person') == 'people'


def test_pluralize_irregular_mouse():
    assert strutils.pluralize('mouse') == 'mice'


def test_pluralize_irregular_title_case_man():
    assert strutils.pluralize('Man') == 'Men'


def test_pluralize_irregular_wolf():
    assert strutils.pluralize('wolf') == 'wolves'


def test_pluralize_already_plural_irregular_unchanged():
    assert strutils.pluralize('children') == 'children'


def test_pluralize_invariant_sheep_keeps_case():
    assert strutils.pluralize('Sheep') == 'Sheep'


def test_pluralize_empty_string():
    assert strutils.pluralize('') == ''


def test_pluralize_regular_noun_adds_s():
    assert strutils.pluralize('friend') == 'friends'


def test_pluralize_regular_short_noun_adds_s():
    assert strutils.pluralize('cat') == 'cats'


def test_pluralize_vowel_y_adds_s():
    assert strutils.pluralize('day') == 'days'


def test_singularize_chances_to_chance():
    assert strutils.singularize('chances') == 'chance'


def test_singularize_activities_title_case():
    assert strutils.singularize('Activities') == 'Activity'


def test_singularize_glasses_to_glass():
    assert strutils.singularize('Glasses') == 'Glass'


def test_singularize_feet_all_caps():
    assert strutils.singularize('FEET') == 'FOOT'


def test_singularize_simple_plural():
    assert strutils.singularize('dogs') == 'dog'


def test_singularize_keys_to_key():
    assert strutils.singularize('keys') == 'key'


def test_singularize_boxes_to_box():
    assert strutils.singularize('boxes') == 'box'


def test_singularize_wishes_to_wish():
    assert strutils.singularize('wishes') == 'wish'


def test_singularize_cities_to_city():
    assert strutils.singularize('Cities') == 'City'


def test_singularize_all_caps_plural():
    assert strutils.singularize('DOGS') == 'DOG'


def test_singularize_irregular_children():
    assert strutils.singularize('children') == 'child'


def test_singularize_irregular_title_case_children():
    assert strutils.singularize('Children') == 'Child'


def test_singularize_irregular_people():
    assert strutils.singularize('people') == 'person'


def test_singularize_irregular_mice():
    assert strutils.singularize('mice') == 'mouse'


def test_singularize_irregular_men():
    assert strutils.singularize('men') == 'man'


def test_singularize_invariant_sheep():
    assert strutils.singularize('sheep') == 'sheep'


def test_singularize_invariant_title_case_sheep_preserved():
    assert strutils.singularize('Sheep') == 'Sheep'


def test_singularize_no_trailing_s_unchanged():
    assert strutils.singularize('cat') == 'cat'


def test_singularize_empty_string():
    assert strutils.singularize('') == ''


def test_singularize_whitespace_only_returned_unchanged():
    assert strutils.singularize('  ') == '  '


def test_match_case_empty_master_returns_disciple():
    assert strutils._match_case('', 'Abc') == 'Abc'


def test_match_case_whitespace_master_returns_disciple():
    assert strutils._match_case('   ', 'Abc') == 'Abc'


def test_match_case_lower_master():
    assert strutils._match_case('abc', 'XYZ') == 'xyz'


def test_match_case_upper_master():
    assert strutils._match_case('ABC', 'xyz') == 'XYZ'


def test_match_case_title_master():
    assert strutils._match_case('Abc', 'xyz') == 'Xyz'


def test_match_case_mixed_master_returns_disciple_unchanged():
    assert strutils._match_case('aBc', 'xyz') == 'xyz'


# ---------------------------------------------------------------------------
# ordinalize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('number, expected', [
    (1, '1st'),
    (2, '2nd'),
    (3, '3rd'),
    (4, '4th'),
    (0, '0th'),
    (10, '10th'),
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
])
def test_ordinalize_integers(number, expected):
    assert strutils.ordinalize(number) == expected


def test_ordinalize_string_input():
    assert strutils.ordinalize('3') == '3rd'


def test_ordinalize_string_two_digits():
    assert strutils.ordinalize('21') == '21st'


def test_ordinalize_non_digit_ending_unchanged():
    assert strutils.ordinalize('hi') == 'hi'


def test_ordinalize_empty_string():
    assert strutils.ordinalize('') == ''


def test_ordinalize_ext_only_returns_suffix():
    assert strutils.ordinalize(2, ext_only=True) == 'nd'


def test_ordinalize_ext_only_teen_returns_th():
    assert strutils.ordinalize(11, ext_only=True) == 'th'


def test_ordinalize_ext_only_non_digit_returns_empty():
    assert strutils.ordinalize('hi', ext_only=True) == ''


# ---------------------------------------------------------------------------
# find_hashtags
# ---------------------------------------------------------------------------

def test_find_hashtags_docstring_example():
    assert strutils.find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_multiple():
    assert strutils.find_hashtags('#one #two') == ['one', 'two']


def test_find_hashtags_fullwidth_hashmark():
    assert strutils.find_hashtags('\uff03tag') == ['tag']


def test_find_hashtags_unicode_word():
    assert strutils.find_hashtags('woo #\u80af\u5fb7\u57fa woo') == ['\u80af\u5fb7\u57fa']


def test_find_hashtags_underscore_included():
    assert strutils.find_hashtags('x #snake_case') == ['snake_case']


def test_find_hashtags_after_newline():
    assert strutils.find_hashtags('a\n#b') == ['b']


def test_find_hashtags_no_hashtags():
    assert strutils.find_hashtags('hello world') == []


def test_find_hashtags_empty_string():
    assert strutils.find_hashtags('') == []


def test_find_hashtags_hash_inside_word_ignored():
    assert strutils.find_hashtags('a#b') == []


def test_find_hashtags_double_hash_ignored():
    assert strutils.find_hashtags('##double') == []


def test_find_hashtags_lone_hash_ignored():
    assert strutils.find_hashtags('# ') == []


# ---------------------------------------------------------------------------
# a10n
# ---------------------------------------------------------------------------

def test_a10n_docstring_examples():
    assert strutils.a10n('abbreviation') == 'a10n'
    assert strutils.a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert strutils.a10n('') == ''


def test_a10n_two_chars_unchanged():
    assert strutils.a10n('ab') == 'ab'


def test_a10n_three_chars_middle_count_one():
    assert strutils.a10n('abc') == 'a1c'


def test_a10n_four_chars():
    assert strutils.a10n('abcd') == 'a2d'


# ---------------------------------------------------------------------------
# strip_ansi
# ---------------------------------------------------------------------------

def test_strip_ansi_docstring_example():
    assert strutils.strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_plain_text_unchanged():
    assert strutils.strip_ansi('plain') == 'plain'


def test_strip_ansi_empty_string():
    assert strutils.strip_ansi('') == ''


def test_strip_ansi_private_mode_csi_sequence():
    assert strutils.strip_ansi('\x1b[?25l') == ''


def test_strip_ansi_two_byte_escape_sequence():
    assert strutils.strip_ansi('a\x1bMb') == 'ab'


def test_strip_ansi_lone_escape_not_followed_by_valid_byte_kept():
    assert strutils.strip_ansi('\x1bx') == '\x1bx'


def test_strip_ansi_bytes_returns_bytes():
    result = strutils.strip_ansi(b'\x1b[31mred\x1b[0m')
    assert result == b'red'
    assert isinstance(result, bytes)


def test_strip_ansi_bytearray_returns_bytearray():
    result = strutils.strip_ansi(bytearray(b'\x1b[1mx\x1b[0m'))
    assert result == bytearray(b'x')
    assert isinstance(result, bytearray)


# ---------------------------------------------------------------------------
# asciify / is_ascii / DeaccenterDict
# ---------------------------------------------------------------------------

def test_asciify_ascii_input_returns_bytes():
    assert strutils.asciify('abc') == b'abc'


def test_asciify_docstring_example():
    assert strutils.asciify('Beyonc\u00e9') == b'Beyonce'


def test_asciify_empty_string():
    assert strutils.asciify('') == b''


def test_asciify_sharp_s_expands():
    assert strutils.asciify('Stra\u00dfe') == b'Strasse'


def test_asciify_ae_ligature_expands():
    assert strutils.asciify('\u00c6') == b'AE'


def test_asciify_smart_quotes_become_ascii_quotes():
    assert strutils.asciify('\u2018hi\u2019') == b"'hi'"


def test_asciify_compat_ligature_normalized():
    assert strutils.asciify('\ufb01') == b'fi'


def test_asciify_unmappable_replaced_with_question_mark():
    assert strutils.asciify('\u4e2d') == b'?'


def test_asciify_unmappable_ignored_when_ignore_true():
    assert strutils.asciify('\u4e2d', ignore=True) == b''


def test_asciify_mixed_unmappable_ignored():
    assert strutils.asciify('a\u4e2db', ignore=True) == b'ab'


def test_asciify_mixed_unmappable_replaced():
    assert strutils.asciify('a\u4e2db') == b'a?b'


def test_asciify_bytes_input_returns_bytes():
    assert strutils.asciify(b'abc') == b'abc'


def test_is_ascii_plain_str_true():
    assert strutils.is_ascii('Beyonce') is True


def test_is_ascii_accented_str_false():
    assert strutils.is_ascii('Beyonc\u00e9') is False


def test_is_ascii_empty_str_true():
    assert strutils.is_ascii('') is True


def test_is_ascii_bytes_true():
    assert strutils.is_ascii(b'abc') is True


def test_is_ascii_empty_bytes_true():
    assert strutils.is_ascii(b'') is True


def test_is_ascii_high_byte_bytes_false():
    assert strutils.is_ascii(b'\xff') is False


def test_is_ascii_int_raises_value_error():
    with pytest.raises(ValueError):
        strutils.is_ascii(123)


def test_is_ascii_none_raises_value_error():
    with pytest.raises(ValueError):
        strutils.is_ascii(None)


def test_deaccenter_dict_decomposes_unknown_accent():
    d = strutils.DeaccenterDict()
    assert d[0x144] == ord('n')


def test_deaccenter_dict_caches_result():
    d = strutils.DeaccenterDict()
    d[0x144]
    assert 0x144 in d
    assert d[0x144] == ord('n')


def test_deaccenter_dict_unmappable_returns_key():
    d = strutils.DeaccenterDict()
    assert d[0x4e2d] == 0x4e2d


def test_deaccenter_dict_preset_value_returned():
    d = strutils.DeaccenterDict({0xe9: 'E'})
    assert d[0xe9] == 'E'


# ---------------------------------------------------------------------------
# bytes2human
# ---------------------------------------------------------------------------

def test_bytes2human_docstring_kilobytes():
    assert strutils.bytes2human(128991) == '126K'


def test_bytes2human_docstring_megabytes():
    assert strutils.bytes2human(100001221) == '95M'


def test_bytes2human_docstring_zero_with_digits():
    assert strutils.bytes2human(0, 2) == '0.00B'


def test_bytes2human_zero_default_digits():
    assert strutils.bytes2human(0) == '0B'


def test_bytes2human_bytes_range_below_1024():
    assert strutils.bytes2human(1023) == '1023B'


def test_bytes2human_just_above_1024_uses_kilo():
    assert strutils.bytes2human(1025, 2) == '1.00K'


def test_bytes2human_exact_kilobytes():
    assert strutils.bytes2human(2048) == '2K'


def test_bytes2human_fractional_kilobytes_with_digit():
    assert strutils.bytes2human(1536, 1) == '1.5K'


def test_bytes2human_megabytes_exact():
    assert strutils.bytes2human(3 * 1024 ** 2) == '3M'


def test_bytes2human_negative_uses_absolute_for_unit():
    assert strutils.bytes2human(-2048, 1) == '-2.0K'


# ---------------------------------------------------------------------------
# HTMLTextExtractor / html2text
# ---------------------------------------------------------------------------

def test_html_text_extractor_initial_state():
    ext = strutils.HTMLTextExtractor()
    assert ext.strict is False
    assert ext.convert_charrefs is True
    assert ext.result == []
    assert ext.get_text() == ''


def test_html_text_extractor_handle_data_appends():
    ext = strutils.HTMLTextExtractor()
    ext.handle_data('a')
    ext.handle_data('b')
    assert ext.get_text() == 'ab'


def test_html_text_extractor_decimal_charref():
    ext = strutils.HTMLTextExtractor()
    ext.handle_charref('65')
    assert ext.get_text() == 'A'


def test_html_text_extractor_hex_charref_lowercase_x():
    ext = strutils.HTMLTextExtractor()
    ext.handle_charref('x41')
    assert ext.get_text() == 'A'


def test_html_text_extractor_hex_charref_uppercase_x():
    ext = strutils.HTMLTextExtractor()
    ext.handle_charref('X41')
    assert ext.get_text() == 'A'


def test_html_text_extractor_known_entity():
    ext = strutils.HTMLTextExtractor()
    ext.handle_entityref('amp')
    assert ext.get_text() == '&'


def test_html_text_extractor_copy_entity():
    ext = strutils.HTMLTextExtractor()
    ext.handle_entityref('copy')
    assert ext.get_text() == '\u00a9'


def test_html_text_extractor_unknown_entity_kept_verbatim():
    ext = strutils.HTMLTextExtractor()
    ext.handle_entityref('nosuch')
    assert ext.get_text() == '&nosuch;'


def test_html2text_docstring_example():
    html = ('<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>')
    assert strutils.html2text(html) == 'Test &(\u0394\u03b7\u03bc\u03ce)'


def test_html2text_strips_tags():
    assert strutils.html2text('<p>Hello <b>World</b></p>') == 'Hello World'


def test_html2text_plain_text():
    assert strutils.html2text('plain text') == 'plain text'


def test_html2text_empty_string():
    assert strutils.html2text('') == ''


def test_html2text_amp_entity():
    assert strutils.html2text('a &amp; b') == 'a & b'


def test_html2text_escaped_angle_brackets():
    assert strutils.html2text('&lt;tag&gt;') == '<tag>'


def test_html2text_numeric_charrefs():
    assert strutils.html2text('&#65;&#x42;') == 'AB'


def test_html2text_nbsp_entity():
    assert strutils.html2text('a&nbsp;b') == 'a\xa0b'


# ---------------------------------------------------------------------------
# gzip helpers
# ---------------------------------------------------------------------------

def test_gunzip_bytes_empty_gzip_constant():
    assert strutils.gunzip_bytes(strutils._EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_non_empty_gzip_constant():
    result = strutils.gunzip_bytes(strutils._NON_EMPTY_GZIP_BYTES)
    assert result.rstrip() == b'bytesahoy!'


def test_gunzip_bytes_invalid_data_raises_zlib_error():
    with pytest.raises(zlib.error):
        strutils.gunzip_bytes(b'not gzip data')


def test_gzip_bytes_roundtrip():
    data = b'hello world'
    assert strutils.gunzip_bytes(strutils.gzip_bytes(data)) == data


def test_gzip_bytes_roundtrip_empty():
    assert strutils.gunzip_bytes(strutils.gzip_bytes(b'')) == b''


def test_gzip_bytes_has_gzip_magic_header():
    assert strutils.gzip_bytes(b'abc')[:2] == b'\x1f\x8b'


def test_gzip_bytes_docstring_compressed_length():
    assert len(strutils.gzip_bytes(b'a' * 10000)) == 46


def test_gzip_bytes_level_9_sets_best_compression_flag():
    assert strutils.gzip_bytes(b'x' * 100, level=9)[8] == 2


def test_gzip_bytes_level_1_sets_fastest_flag():
    assert strutils.gzip_bytes(b'x' * 100, level=1)[8] == 4


# ---------------------------------------------------------------------------
# iter_splitlines / indent
# ---------------------------------------------------------------------------

def test_iter_splitlines_docstring_newlines():
    assert list(strutils.iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_docstring_crlf_and_cr():
    assert list(strutils.iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string():
    assert list(strutils.iter_splitlines('')) == []


def test_iter_splitlines_no_line_ending():
    assert list(strutils.iter_splitlines('abc')) == ['abc']


def test_iter_splitlines_crlf_in_middle():
    assert list(strutils.iter_splitlines('a\r\nb')) == ['a', 'b']


def test_iter_splitlines_consecutive_newlines_yield_empty_line():
    assert list(strutils.iter_splitlines('a\n\nb')) == ['a', '', 'b']


def test_iter_splitlines_vertical_tab_and_formfeed():
    assert list(strutils.iter_splitlines('a\x0bb\x0cc')) == ['a', 'b', 'c']


def test_iter_splitlines_unicode_separators():
    assert list(strutils.iter_splitlines('a\x85b\u2028c\u2029d')) == [
        'a', 'b', 'c', 'd']


def test_iter_splitlines_returns_iterator():
    it = strutils.iter_splitlines('a')
    assert iter(it) is it


def test_indent_skips_empty_lines_by_default():
    assert strutils.indent('hi\n\nbye', '  ') == '  hi\n\n  bye'


def test_indent_custom_newline():
    assert strutils.indent('a\nb', '>', newline='|') == '>a|>b'


def test_indent_key_always_true_indents_empty_lines():
    assert strutils.indent('a\n\nb', '-', key=lambda _: True) == '-a\n-\n-b'


def test_indent_key_filters_lines():
    assert strutils.indent('a\nb', '-', key=lambda line: line != 'a') == 'a\n-b'


def test_indent_empty_text():
    assert strutils.indent('', '  ') == ''


def test_indent_trailing_newline_preserved():
    assert strutils.indent('a\n', '  ') == '  a\n'


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

V4 = 'e682ccca-5a4c-4ef2-9711-73f9ad1e15ea'
V1 = '0221f0d9-d4b9-11e5-a478-10ddb1c2feb9'


def test_is_uuid_docstring_v4_true():
    assert strutils.is_uuid(V4) is True


def test_is_uuid_docstring_v1_false_by_default():
    assert strutils.is_uuid(V1) is False


def test_is_uuid_docstring_v1_true_with_version_1():
    assert strutils.is_uuid(V1, version=1) is True


def test_is_uuid_version_zero_skips_check():
    assert strutils.is_uuid(V1, version=0) is True


def test_is_uuid_version_as_string():
    assert strutils.is_uuid(V1, version='1') is True


def test_is_uuid_hex_without_dashes():
    assert strutils.is_uuid('e682ccca5a4c4ef2971173f9ad1e15ea') is True


def test_is_uuid_uuid_object_version_match():
    assert strutils.is_uuid(uuid.UUID(V4)) is True


def test_is_uuid_uuid_object_version_mismatch():
    assert strutils.is_uuid(uuid.UUID(V1), version=4) is False


def test_is_uuid_invalid_string_returns_false():
    assert strutils.is_uuid('not-a-uuid') is False


def test_is_uuid_empty_string_returns_false():
    assert strutils.is_uuid('') is False


def test_is_uuid_none_returns_false():
    assert strutils.is_uuid(None) is False


def test_is_uuid_int_returns_false():
    assert strutils.is_uuid(123) is False


# ---------------------------------------------------------------------------
# args2sh / args2cmd / escape_shell_args
# ---------------------------------------------------------------------------

def test_args2sh_docstring_example():
    assert strutils.args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_safe_args_unquoted():
    assert strutils.args2sh(['safe-arg_1.txt', 'a/b']) == 'safe-arg_1.txt a/b'


def test_args2sh_space_quoted():
    assert strutils.args2sh(['b c']) == "'b c'"


def test_args2sh_dollar_quoted():
    assert strutils.args2sh(['$HOME']) == "'$HOME'"


def test_args2sh_empty_arg_becomes_empty_quotes():
    assert strutils.args2sh(['a', '']) == "a ''"


def test_args2sh_single_quote_escaped():
    assert strutils.args2sh(["it's"]) == "'it'\"'\"'s'"


def test_args2sh_empty_list():
    assert strutils.args2sh([]) == ''


def test_args2sh_sep_is_used_between_args():
    assert strutils.args2sh(['a', 'b'], sep=',') == 'a,b'


def test_args2cmd_docstring_example():
    assert strutils.args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        "aa [bb] cc'cc dd\\\"dd"


def test_args2cmd_space_and_tab_quoted():
    assert strutils.args2cmd(['a \tb']) == '"a \tb"'


def test_args2cmd_space_only_quoted():
    assert strutils.args2cmd(['a b']) == '"a b"'


def test_args2cmd_empty_arg_quoted():
    assert strutils.args2cmd(['']) == '""'


def test_args2cmd_backslash_not_before_quote_literal():
    assert strutils.args2cmd(['a\\b']) == 'a\\b'


def test_args2cmd_backslashes_before_quote_doubled():
    assert strutils.args2cmd(['a\\"b']) == r'a\\\"b'


def test_args2cmd_embedded_quote_escaped():
    assert strutils.args2cmd(['a"b']) == r'a\"b'


def test_args2cmd_empty_list():
    assert strutils.args2cmd([]) == ''


def test_args2cmd_separates_with_space():
    assert strutils.args2cmd(['a', 'b']) == 'a b'


def test_args2cmd_sep_is_used_between_args():
    assert strutils.args2cmd(['a', 'b'], sep=',') == 'a,b'


def test_escape_shell_args_none_style_on_linux_uses_sh(linux):
    assert strutils.escape_shell_args(['a', 'b c']) == "a 'b c'"


def test_escape_shell_args_none_style_on_windows_uses_cmd(windows):
    assert strutils.escape_shell_args(['a', 'b']) == 'a b'


def test_escape_shell_args_explicit_sh_style(linux):
    assert strutils.escape_shell_args(['a', 'b c'], style='sh') == "a 'b c'"


def test_escape_shell_args_explicit_cmd_style_uses_cmd_rules(linux):
    assert strutils.escape_shell_args(['a"b'], style='cmd') == r'a\"b'


def test_escape_shell_args_sep_passed_through(linux):
    assert strutils.escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a,b'


def test_escape_shell_args_invalid_style_raises(linux):
    with pytest.raises(ValueError):
        strutils.escape_shell_args(['a'], style='bogus')


# ---------------------------------------------------------------------------
# parse_int_list / format_int_list
# ---------------------------------------------------------------------------

def test_parse_int_list_docstring_example():
    assert strutils.parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_single_value():
    assert strutils.parse_int_list('7') == [7]


def test_parse_int_list_zero():
    assert strutils.parse_int_list('0') == [0]


def test_parse_int_list_reversed_range_is_normalized():
    assert strutils.parse_int_list('8-5') == [5, 6, 7, 8]


def test_parse_int_list_single_element_range():
    assert strutils.parse_int_list('4-4') == [4]


def test_parse_int_list_empty_string():
    assert strutils.parse_int_list('') == []


def test_parse_int_list_whitespace_only():
    assert strutils.parse_int_list('   ') == []


def test_parse_int_list_trailing_delimiter_ignored():
    assert strutils.parse_int_list('1,2,') == [1, 2]


def test_parse_int_list_output_is_sorted():
    assert strutils.parse_int_list('9,2,5') == [2, 5, 9]


def test_parse_int_list_custom_delims():
    assert strutils.parse_int_list('1;2:4', delim=';', range_delim=':') == [1, 2, 3, 4]


def test_parse_int_list_invalid_integer_raises():
    with pytest.raises(ValueError):
        strutils.parse_int_list('a')


def test_parse_int_list_invalid_range_raises():
    with pytest.raises(ValueError):
        strutils.parse_int_list('1-x')


def test_format_int_list_docstring_example():
    assert strutils.format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_empty():
    assert strutils.format_int_list([]) == ''


def test_format_int_list_single_value():
    assert strutils.format_int_list([5]) == '5'


def test_format_int_list_two_contiguous_values_form_range():
    assert strutils.format_int_list([1, 2]) == '1-2'


def test_format_int_list_two_non_contiguous_values():
    assert strutils.format_int_list([1, 3]) == '1,3'


def test_format_int_list_unsorted_input_is_sorted():
    assert strutils.format_int_list([3, 1, 2]) == '1-3'


def test_format_int_list_set_input():
    assert strutils.format_int_list({3, 1, 2}) == '1-3'


def test_format_int_list_duplicates_collapsed():
    assert strutils.format_int_list([1, 1, 2, 2, 3]) == '1-3'


def test_format_int_list_run_then_single():
    assert strutils.format_int_list([1, 2, 4]) == '1-2,4'


def test_format_int_list_single_then_run():
    assert strutils.format_int_list([5, 6, 10]) == '5-6,10'


def test_format_int_list_run_then_run():
    assert strutils.format_int_list([1, 2, 3, 4, 10, 11]) == '1-4,10-11'


def test_format_int_list_custom_delims():
    assert strutils.format_int_list([1, 2, 3, 5], delim=';', range_delim='..') == '1..3;5'


def test_format_int_list_delim_space():
    assert strutils.format_int_list([1, 3], delim_space=True) == '1, 3'


def test_format_int_list_delim_space_single_range_has_no_space():
    assert strutils.format_int_list([1, 2, 3], delim_space=True) == '1-3'


# ---------------------------------------------------------------------------
# complement_int_list
# ---------------------------------------------------------------------------

BASE = '1,3,5-8,10-11,15'


def test_complement_int_list_docstring_default():
    assert strutils.complement_int_list(BASE) == '0,2,4,9,12-14'


def test_complement_int_list_range_start_zero():
    assert strutils.complement_int_list(BASE, range_start=0) == '0,2,4,9,12-14'


def test_complement_int_list_range_start_one():
    assert strutils.complement_int_list(BASE, range_start=1) == '2,4,9,12-14'


def test_complement_int_list_range_start_two():
    assert strutils.complement_int_list(BASE, range_start=2) == '2,4,9,12-14'


def test_complement_int_list_range_start_three():
    assert strutils.complement_int_list(BASE, range_start=3) == '4,9,12-14'


def test_complement_int_list_range_end_exclusive_15():
    assert strutils.complement_int_list(BASE, range_end=15) == '0,2,4,9,12-14'


def test_complement_int_list_range_end_14():
    assert strutils.complement_int_list(BASE, range_end=14) == '0,2,4,9,12-13'


def test_complement_int_list_range_end_13():
    assert strutils.complement_int_list(BASE, range_end=13) == '0,2,4,9,12'


def test_complement_int_list_range_end_beyond_max():
    assert strutils.complement_int_list(BASE, range_end=20) == '0,2,4,9,12-14,16-19'


def test_complement_int_list_range_end_zero_empty():
    assert strutils.complement_int_list(BASE, range_end=0) == ''


def test_complement_int_list_negative_start_treated_as_zero():
    assert strutils.complement_int_list(BASE, range_start=-1) == '0,2,4,9,12-14'


def test_complement_int_list_negative_end_empty():
    assert strutils.complement_int_list(BASE, range_end=-1) == ''


def test_complement_int_list_start_equals_end_empty():
    assert strutils.complement_int_list('1,3,5-8', range_start=1, range_end=1) == ''


def test_complement_int_list_single_value_window():
    assert strutils.complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


def test_complement_int_list_window_below_zero_empty():
    assert strutils.complement_int_list('1,3,5-8', range_start=-10, range_end=-5) == ''


def test_complement_int_list_start_after_end_empty():
    assert strutils.complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_empty_input_empty_output():
    assert strutils.complement_int_list('') == ''


def test_complement_int_list_empty_input_with_end():
    assert strutils.complement_int_list('', range_end=5) == '0-4'


def test_complement_int_list_custom_delim_in_output():
    assert strutils.complement_int_list('1;3', delim=';', range_end=5) == '0;2;4'


# ---------------------------------------------------------------------------
# int_ranges_from_int_list
# ---------------------------------------------------------------------------

def test_int_ranges_from_int_list_docstring_example():
    assert strutils.int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1), (3, 3), (5, 8), (10, 11), (15, 15))


def test_int_ranges_from_int_list_single_value():
    assert strutils.int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty_string():
    assert strutils.int_ranges_from_int_list('') == ()


def test_int_ranges_from_int_list_reversed_range():
    assert strutils.int_ranges_from_int_list('8-5') == ((5, 8),)


def test_int_ranges_from_int_list_custom_delim():
    assert strutils.int_ranges_from_int_list('1;3-4', delim=';') == ((1, 1), (3, 4))


def test_int_ranges_from_int_list_custom_range_delim():
    assert strutils.int_ranges_from_int_list('1:3', range_delim=':') == ((1, 3),)


# ---------------------------------------------------------------------------
# MultiReplace / multi_replace
# ---------------------------------------------------------------------------

def test_multi_replace_dict_docstring_example():
    s = strutils.MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert s.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_of_tuples():
    s = strutils.MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert s.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_single_pass_no_chaining_list_order():
    s = strutils.MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert s.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_dict_non_overlapping_matches():
    s = strutils.MultiReplace({'foo': 'baz', 'baz': 'bar'})
    assert s.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_list_order_decides_prefix_priority():
    s = strutils.MultiReplace([('a', '1'), ('ab', '2')])
    assert s.sub('ab') == '1b'


def test_multi_replace_no_match_returns_input():
    s = strutils.MultiReplace({'x': 'y'})
    assert s.sub('abc') == 'abc'


def test_multi_replace_empty_text():
    s = strutils.MultiReplace({'x': 'y'})
    assert s.sub('') == ''


def test_multi_replace_string_keys_are_escaped_by_default():
    s = strutils.MultiReplace([('a.c', 'X')])
    assert s.sub('abc a.c') == 'abc X'


def test_multi_replace_regex_string_keys_when_enabled():
    s = strutils.MultiReplace([('a.c', 'X')], regex=True)
    assert s.sub('abc a.c') == 'X X'


def test_multi_replace_regex_string_pattern():
    s = strutils.MultiReplace([(r'\d+', '#')], regex=True)
    assert s.sub('a12b3') == 'a#b#'


def test_multi_replace_compiled_pattern_used_without_regex_flag():
    s = strutils.MultiReplace([(re.compile(r'\d+'), '#')])
    assert s.sub('a12b3') == 'a#b#'


def test_multi_replace_compiled_and_string_mixed():
    s = strutils.MultiReplace([(re.compile('x'), 'Y'), ('z', 'W')])
    assert s.sub('xz') == 'YW'


def test_multi_replace_flags_ignorecase():
    s = strutils.MultiReplace([('foo', 'x')], flags=re.IGNORECASE)
    assert s.sub('FOO Foo') == 'x x'


def test_multi_replace_empty_replacement_value_removes_match():
    s = strutils.MultiReplace({'a': ''})
    assert s.sub('banana') == 'bnn'


def test_multi_replace_accepts_ordered_dict():
    od = collections.OrderedDict([('foo', 'zoo'), ('cat', 'hat')])
    s = strutils.MultiReplace(od)
    assert s.sub('foo cat') == 'zoo hat'


def test_multi_replace_empty_map_returns_text_unchanged():
    s = strutils.MultiReplace({})
    assert s.sub('abc') == 'abc'


def test_multi_replace_function_docstring_example():
    assert strutils.multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'}) == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_passes_kwargs_through():
    assert strutils.multi_replace('a.c abc', [('.', '-')], regex=True) == '-------'


def test_multi_replace_function_flags_kwarg():
    assert strutils.multi_replace('FOO foo', [('foo', 'x')], flags=re.IGNORECASE) == 'x x'


# ---------------------------------------------------------------------------
# unwrap_text
# ---------------------------------------------------------------------------

def test_unwrap_text_docstring_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert strutils.unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_ending_none_returns_list():
    assert strutils.unwrap_text('a\nb\n\nc', ending=None) == ['a b', 'c']


def test_unwrap_text_custom_ending():
    assert strutils.unwrap_text('a\nb\n\nc', ending=' | ') == 'a b | c'


def test_unwrap_text_empty_string():
    assert strutils.unwrap_text('') == ''


def test_unwrap_text_empty_string_ending_none():
    assert strutils.unwrap_text('', ending=None) == []


def test_unwrap_text_single_line():
    assert strutils.unwrap_text('hello') == 'hello'


def test_unwrap_text_whitespace_only_line_is_paragraph_break():
    assert strutils.unwrap_text('a\n   \nb') == 'a\n\nb'


def test_unwrap_text_strips_leading_and_trailing_whitespace_of_lines():
    assert strutils.unwrap_text('  leading\n  spaces  ') == 'leading spaces'


def test_unwrap_text_internal_spacing_preserved():
    assert strutils.unwrap_text('a   b') == 'a   b'


# ---------------------------------------------------------------------------
# removeprefix
# ---------------------------------------------------------------------------

def test_removeprefix_present_prefix_removed():
    assert strutils.removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_prefix_unchanged():
    assert strutils.removeprefix('foobar', 'baz') == 'foobar'


def test_removeprefix_empty_prefix_unchanged():
    assert strutils.removeprefix('foo', '') == 'foo'


def test_removeprefix_whole_string_is_prefix():
    assert strutils.removeprefix('foo', 'foo') == ''


def test_removeprefix_prefix_longer_than_text_unchanged():
    assert strutils.removeprefix('foo', 'foobar') == 'foo'


def test_removeprefix_empty_text():
    assert strutils.removeprefix('', 'x') == ''


def test_removeprefix_is_case_sensitive():
    assert strutils.removeprefix('Foobar', 'foo') == 'Foobar'
