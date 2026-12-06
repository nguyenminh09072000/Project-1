import gzip
import re
import sys
import uuid
import zlib

import pytest

from boltons.strutils import (
    DEACCENT_MAP,
    HASHTAG_RE,
    _EMPTY_GZIP_BYTES,
    _IRR_P2S,
    _NON_EMPTY_GZIP_BYTES,
    DeaccenterDict,
    HTMLTextExtractor,
    MultiReplace,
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

def test_camel2under_pascal_case_splits_words():
    assert camel2under('BasicParseTest') == 'basic_parse_test'


def test_camel2under_lower_camel_case():
    assert camel2under('camelCase') == 'camel_case'


def test_camel2under_acronym_run_followed_by_word():
    assert camel2under('HTTPServer') == 'http_server'


def test_camel2under_digit_before_uppercase_splits():
    assert camel2under('Version2Update') == 'version2_update'


def test_camel2under_no_uppercase_unchanged():
    assert camel2under('lower') == 'lower'


def test_camel2under_empty_string():
    assert camel2under('') == ''


# ---------------------------------------------------------------- under2camel

def test_under2camel_basic():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


def test_under2camel_single_word():
    assert under2camel('single') == 'Single'


def test_under2camel_uppercase_segment_is_lowered_then_capitalized():
    assert under2camel('foo_BAR') == 'FooBar'


# ------------------------------------------------------------------- slugify

def test_slugify_doc_example():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_empty_string_returns_empty():
    assert slugify('') == ''


def test_slugify_only_punctuation_returns_delim():
    assert slugify('!!!') == '_'


def test_slugify_whitespace_only_returns_delim():
    assert slugify('   ') == '_'


def test_slugify_custom_delim():
    assert slugify('Hello World', delim='-') == 'hello-world'


def test_slugify_lower_false_keeps_case():
    assert slugify('Hello World', lower=False) == 'Hello_World'


def test_slugify_ascii_flag_returns_bytes_slug():
    assert slugify("Kurt G\u00f6del's pretty cool.", ascii=True) == \
        b'kurt_goedel_s_pretty_cool'


def test_slugify_ascii_without_lower_keeps_case():
    assert slugify("Kurt G\u00f6del", ascii=True, lower=False) == b'Kurt_Goedel'


# ----------------------------------------------------------- split_punct_ws

def test_split_punct_ws_doc_example():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


def test_split_punct_ws_empty_string():
    assert split_punct_ws('') == []


def test_split_punct_ws_only_separators():
    assert split_punct_ws('***') == []


def test_split_punct_ws_underscore_and_dot_are_separators():
    assert split_punct_ws('a-b_c.d') == ['a', 'b', 'c', 'd']


def test_split_punct_ws_keeps_non_ascii_letters():
    assert split_punct_ws('caf\u00e9 au lait') == ['caf\u00e9', 'au', 'lait']


# ------------------------------------------------------------------ unit_len

def test_unit_len_plural_noun():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_string_input():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_gives_no_plural():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_single_item_is_singular():
    assert unit_len([1], 'item') == '1 item'


def test_unit_len_default_noun_plural():
    assert unit_len([1, 2]) == '2 items'


def test_unit_len_default_noun_empty():
    assert unit_len([]) == 'No items'


# --------------------------------------------------------------- ordinalize

@pytest.mark.parametrize('number, expected', [
    (1, '1st'),
    (2, '2nd'),
    (3, '3rd'),
    (4, '4th'),
    (0, '0th'),
    (14, '14th'),
    (21, '21st'),
    (22, '22nd'),
    (23, '23rd'),
    (1000, '1000th'),
    (1515, '1515th'),
    (111, '111th'),
    (3694839230, '3694839230th'),
    ('1', '1st'),
])
def test_ordinalize_numbers(number, expected):
    assert ordinalize(number) == expected


@pytest.mark.parametrize('number, expected', [
    (11, '11th'),
    (12, '12th'),
    (13, '13th'),
    (112, '112th'),
    (101, '101st'),
])
def test_ordinalize_teens_and_hundreds_use_intended_suffix(number, expected):
    assert ordinalize(number) == expected


def test_ordinalize_non_digit_string_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_empty_string_unchanged():
    assert ordinalize('') == ''


def test_ordinalize_trailing_letter_unchanged():
    assert ordinalize('12a') == '12a'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'
    assert ordinalize(2, ext_only=True) == 'nd'
    assert ordinalize(3694839230, ext_only=True) == 'th'


def test_ordinalize_ext_only_teen_returns_th():
    assert ordinalize(11, ext_only=True) == 'th'


def test_ordinalize_ext_only_non_digit_returns_empty():
    assert ordinalize('hi', ext_only=True) == ''


# -------------------------------------------------------------- cardinalize

def test_cardinalize_count_one_keeps_singular():
    assert cardinalize('vowel', 1) == 'vowel'


def test_cardinalize_count_zero_pluralizes():
    assert cardinalize('vowel', 0) == 'vowels'


def test_cardinalize_count_many_pluralizes():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_preserves_case_for_sh_ending():
    assert cardinalize('Wish', 3) == 'Wishes'


# ------------------------------------------------------------- singularize

@pytest.mark.parametrize('plural, singular', [
    ('chances', 'chance'),
    ('Activities', 'Activity'),
    ('Glasses', 'Glass'),
    ('cats', 'cat'),
    ('Enemies', 'Enemy'),
    ('children', 'child'),
    ('CHILDREN', 'CHILD'),
    ('wolves', 'wolf'),
    ('Mice', 'Mouse'),
    ('men', 'man'),
    ('FEET', 'FOOT'),
])
def test_singularize_plural_forms(plural, singular):
    assert singularize(plural) == singular


@pytest.mark.parametrize('word', ['cat', 'sheep', 'deer', 'mouse', 'fish', ''])
def test_singularize_already_singular_unchanged(word):
    assert singularize(word) == word


# ---------------------------------------------------------------- pluralize

@pytest.mark.parametrize('singular, plural', [
    ('friend', 'friends'),
    ('enemy', 'enemies'),
    ('day', 'days'),
    ('city', 'cities'),
    ('child', 'children'),
    ('person', 'people'),
    ('man', 'men'),
    ('foot', 'feet'),
    ('mouse', 'mice'),
    ('dish', 'dishes'),
    ('wish', 'wishes'),
    ('Friend', 'Friends'),
    ('FRIEND', 'FRIENDS'),
    ('Enemy', 'Enemies'),
    ('Child', 'Children'),
    ('CHILD', 'CHILDREN'),
])
def test_pluralize_common_forms(singular, plural):
    assert pluralize(singular) == plural


@pytest.mark.parametrize('word', ['Sheep', 'sheep', 'mice', 'fish'])
def test_pluralize_invariant_or_already_plural_unchanged(word):
    assert pluralize(word) == word


def test_pluralize_empty_string():
    assert pluralize('') == ''


def test_pluralize_church_ends_in_ch_gets_es():
    assert pluralize('church') == 'churches'


def test_pluralize_match_ends_in_ch_gets_es():
    assert pluralize('match') == 'matches'


# ------------------------------------------------------------- _match_case

def test_match_case_empty_master_returns_disciple():
    assert _match_case('', 'x') == 'x'


def test_match_case_whitespace_master_returns_disciple():
    assert _match_case('   ', 'X') == 'X'


def test_match_case_lower_master():
    assert _match_case('abc', 'XYZ') == 'xyz'


def test_match_case_upper_master():
    assert _match_case('ABC', 'xyz') == 'XYZ'


def test_match_case_title_master():
    assert _match_case('Abc', 'xyz') == 'Xyz'


def test_match_case_mixed_master_returns_disciple_unchanged():
    assert _match_case('aBc', 'xyz') == 'xyz'


def test_match_case_digits_treated_as_lower():
    assert _match_case('123', 'ABC') == 'abc'


# -------------------------------------------------------- DeaccenterDict

def test_deaccenter_dict_decomposes_accented_letter():
    assert DeaccenterDict()[ord('\u00e9')] == ord('e')


def test_deaccenter_dict_uses_explicit_entry():
    assert DeaccenterDict({0xe9: 'X'})[0xe9] == 'X'


def test_deaccenter_dict_unmapped_char_returns_key():
    assert DeaccenterDict()[0x4e2d] == 0x4e2d


def test_deaccenter_dict_caches_result():
    d = DeaccenterDict()
    d[ord('\u00e9')]
    assert ord('\u00e9') in d


def test_deaccenter_dict_diaeresis_maps_to_base_letter():
    assert DeaccenterDict()[ord('\u00eb')] == ord('e')


def test_deaccent_map_base_entries():
    assert DEACCENT_MAP[0xe9] == 'e'
    assert DEACCENT_MAP[0xf6] == 'oe'
    assert DEACCENT_MAP[0xdf] == 'ss'


# ---------------------------------------------------------------- asciify

def test_asciify_ascii_returns_bytes():
    assert asciify('abc') == b'abc'


def test_asciify_empty_string():
    assert asciify('') == b''


def test_asciify_deaccents_latin_letter():
    result = asciify('Beyonc\u00e9')
    assert result == b'Beyonce'
    assert isinstance(result, bytes)


def test_asciify_sharp_s_expands():
    assert asciify('Stra\u00dfe') == b'Strasse'


def test_asciify_ae_ligature_expands():
    assert asciify('\u00c6sir') == b'AEsir'


def test_asciify_smart_quotes_become_ascii_quotes():
    assert asciify('\u2018hi\u2019') == b"'hi'"
    assert asciify('\u201chi\u201d') == b'"hi"'


def test_asciify_compat_ligature_via_nfkd():
    assert asciify('\ufb01') == b'fi'


def test_asciify_unmappable_char_replaced_with_question_mark():
    assert asciify('\u4e2d') == b'?'


def test_asciify_mixed_unmappable_replaced():
    assert asciify('a\u00e9\u4e2d') == b'ae?'


def test_asciify_ignore_drops_unmappable_chars():
    assert asciify('a\u00e9\u4e2d', ignore=True) == b'ae'


def test_asciify_ignore_all_unmappable_gives_empty():
    assert asciify('\u4e2d', ignore=True) == b''


def test_asciify_diaeresis_keeps_base_letter():
    assert asciify('\u00ebx') == b'ex'


def test_asciify_bytes_input_returned_as_bytes():
    assert asciify(b'abc') == b'abc'


# ---------------------------------------------------------------- is_ascii

def test_is_ascii_str_true():
    assert is_ascii('Beyonce') is True


def test_is_ascii_str_false():
    assert is_ascii('Beyonc\u00e9') is False


def test_is_ascii_empty_str_true():
    assert is_ascii('') is True


def test_is_ascii_bytes_true():
    assert is_ascii(b'abc') is True


def test_is_ascii_bytes_false():
    assert is_ascii(b'\xff') is False


def test_is_ascii_empty_bytes_true():
    assert is_ascii(b'') is True


@pytest.mark.parametrize('bad', [1, None, ['a']])
def test_is_ascii_non_text_raises_value_error(bad):
    with pytest.raises(ValueError):
        is_ascii(bad)


# ---------------------------------------------------------------- is_uuid

def test_is_uuid_v4_string_default_version():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_v1_string_fails_default_version():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_v1_string_matches_version_1():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_uuid_object_accepted():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')) is True


def test_is_uuid_uuid_object_version_mismatch():
    assert is_uuid(uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea'), version=5) is False


def test_is_uuid_hex_without_dashes():
    assert is_uuid('e682ccca5a4c4ef297113f9ad1e15ea') is True


def test_is_uuid_invalid_string_false():
    assert is_uuid('not-a-uuid') is False


def test_is_uuid_none_false():
    assert is_uuid(None) is False


def test_is_uuid_integer_false():
    assert is_uuid(123) is False


# ------------------------------------------------------------- bytes2human

def test_bytes2human_zero():
    assert bytes2human(0) == '0B'


def test_bytes2human_zero_with_digits():
    assert bytes2human(0, 2) == '0.00B'


def test_bytes2human_below_one_k():
    assert bytes2human(1023) == '1023B'


def test_bytes2human_bytes_with_digits():
    assert bytes2human(1, 2) == '1.00B'


def test_bytes2human_kilobytes_doc_example():
    assert bytes2human(128991) == '126K'


def test_bytes2human_megabytes_doc_example():
    assert bytes2human(100001221) == '95M'


def test_bytes2human_three_megabytes():
    assert bytes2human(3 * 1024 ** 2) == '3M'


def test_bytes2human_gigabytes_with_digits():
    assert bytes2human(5 * 1024 ** 3, 1) == '5.0G'


def test_bytes2human_fractional_with_digits():
    assert bytes2human(1536, 1) == '1.5K'


def test_bytes2human_exact_power_uses_next_unit():
    assert bytes2human(1024) == '1K'


def test_bytes2human_negative_value():
    assert bytes2human(-128991) == '-126K'


# ------------------------------------------------------------ strip_ansi

def test_strip_ansi_doc_example():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_plain_text_unchanged():
    assert strip_ansi('plain') == 'plain'


def test_strip_ansi_empty_str():
    assert strip_ansi('') == ''


def test_strip_ansi_parameterized_csi():
    assert strip_ansi('x\x1b[38;5;196my\x1b[0mz') == 'xyz'


def test_strip_ansi_private_mode_sequence():
    assert strip_ansi('a\x1b[?25lb') == 'ab'


def test_strip_ansi_two_byte_escape():
    assert strip_ansi('a\x1bMb') == 'ab'


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[31mred\x1b[0m')
    assert result == b'red'
    assert isinstance(result, bytes)


def test_strip_ansi_bytes_without_escapes_returns_bytes():
    assert strip_ansi(b'red') == b'red'


def test_strip_ansi_empty_bytes():
    assert strip_ansi(b'') == b''


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[31mred\x1b[0m'))
    assert result == bytearray(b'red')
    assert isinstance(result, bytearray)


def test_strip_ansi_bytes_non_ascii_roundtrip():
    data = 'caf\u00e9\x1b[0m'.encode('utf-8')
    assert strip_ansi(data) == 'caf\u00e9'.encode('utf-8')


def test_strip_ansi_invalid_utf8_bytes_raise():
    with pytest.raises(UnicodeDecodeError):
        strip_ansi(b'\xff')


def test_strip_ansi_non_text_raises_type_error():
    with pytest.raises(TypeError):
        strip_ansi(123)


# ------------------------------------------------------------- html2text

def test_html2text_doc_example_with_entities_and_charrefs():
    assert html2text('<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>') == \
        'Test &(\u0394\u03b7\u03bc\u03ce)'


def test_html2text_strips_tags():
    assert html2text('<p>Hello <b>world</b></p>') == 'Hello world'


def test_html2text_plain_text_unchanged():
    assert html2text('plain text') == 'plain text'


def test_html2text_empty_string():
    assert html2text('') == ''


def test_html2text_named_entity_nbsp():
    assert html2text('a&nbsp;b') == 'a\xa0b'


def test_html2text_decimal_charref():
    assert html2text('&#65;') == 'A'


def test_html2text_hex_charref():
    assert html2text('&#x41;') == 'A'


def test_html_text_extractor_handle_data_appends():
    e = HTMLTextExtractor()
    e.handle_data('hi')
    assert e.get_text() == 'hi'


def test_html_text_extractor_fresh_instance_is_empty():
    assert HTMLTextExtractor().get_text() == ''


def test_html_text_extractor_charref_decimal():
    e = HTMLTextExtractor()
    e.handle_charref('65')
    assert e.get_text() == 'A'


def test_html_text_extractor_charref_hex_lower():
    e = HTMLTextExtractor()
    e.handle_charref('x41')
    assert e.get_text() == 'A'


def test_html_text_extractor_charref_hex_upper():
    e = HTMLTextExtractor()
    e.handle_charref('X41')
    assert e.get_text() == 'A'


def test_html_text_extractor_known_entity():
    e = HTMLTextExtractor()
    e.handle_entityref('amp')
    assert e.get_text() == '&'


def test_html_text_extractor_unknown_entity_kept_literal():
    e = HTMLTextExtractor()
    e.handle_entityref('bogus')
    assert e.get_text() == '&bogus;'


# ------------------------------------------------------------ gzip helpers

def test_gunzip_bytes_empty_gzip_payload():
    assert gunzip_bytes(_EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_non_empty_gzip_payload():
    assert gunzip_bytes(_NON_EMPTY_GZIP_BYTES).rstrip() == b'bytesahoy!'


@pytest.mark.parametrize('data', [b'hello world', b'', b'x' * 1000])
def test_gzip_roundtrip(data):
    assert gunzip_bytes(gzip_bytes(data)) == data


def test_gzip_bytes_output_has_gzip_magic():
    assert gzip_bytes(b'abc').startswith(b'\x1f\x8b')


def test_gzip_bytes_compresses_repetitive_data():
    assert len(gzip_bytes(b'a' * 10000)) < 10000


@pytest.mark.parametrize('level', [1, 9])
def test_gzip_bytes_levels_roundtrip(level):
    data = b'compress me ' * 50
    assert gzip.decompress(gzip_bytes(data, level=level)) == data


def test_gunzip_bytes_invalid_data_raises():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'not gzip data')


def test_gunzip_bytes_empty_input_raises():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'')


# --------------------------------------------------------- iter_splitlines

def test_iter_splitlines_empty_string():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_no_line_endings():
    assert list(iter_splitlines('abc')) == ['abc']


def test_iter_splitlines_doc_example_lf():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_doc_example_mixed_endings():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_blank_line_in_middle():
    assert list(iter_splitlines('a\n\nb')) == ['a', '', 'b']


def test_iter_splitlines_trailing_newline_yields_empty_tail():
    assert list(iter_splitlines('a\n')) == ['a', '']


def test_iter_splitlines_carriage_return_only():
    assert list(iter_splitlines('a\rb')) == ['a', 'b']


def test_iter_splitlines_vertical_tab_and_form_feed():
    assert list(iter_splitlines('a\x0bb')) == ['a', 'b']
    assert list(iter_splitlines('a\x0cb')) == ['a', 'b']


def test_iter_splitlines_nel_and_unicode_separators():
    assert list(iter_splitlines('a\x85b')) == ['a', 'b']
    assert list(iter_splitlines('a\u2028b')) == ['a', 'b']
    assert list(iter_splitlines('a\u2029b')) == ['a', 'b']


def test_iter_splitlines_is_lazy_iterator():
    gen = iter_splitlines('a\nb')
    assert next(gen) == 'a'
    assert list(gen) == ['b']


# ------------------------------------------------------------------ indent

def test_indent_basic():
    assert indent('a\nb', '  ') == '  a\n  b'


def test_indent_skips_empty_lines_by_default():
    assert indent('a\n\nb', '>') == '>a\n\n>b'


def test_indent_custom_newline():
    assert indent('a\nb', '-', newline='\r\n') == '-a\r\n-b'


def test_indent_custom_key():
    assert indent('a\nb', '#', key=lambda line: line != 'a') == 'a\n#b'


def test_indent_empty_text():
    assert indent('', '>') == ''


def test_indent_trailing_newline_preserved():
    assert indent('a\n', '>') == '>a\n'


def test_indent_whitespace_only_line_is_indented():
    assert indent('  \nx', '>') == '>  \n>x'


# ------------------------------------------------------ escape_shell_args

def test_escape_shell_args_explicit_sh_style():
    assert escape_shell_args(['a b', 'c'], style='sh') == "'a b' c"


def test_escape_shell_args_explicit_cmd_style():
    assert escape_shell_args(['a b', 'c'], style='cmd') == '"a b" c'


def test_escape_shell_args_default_style_on_windows(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')
    assert escape_shell_args(['a b']) == '"a b"'


def test_escape_shell_args_default_style_on_posix(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(['a b']) == "'a b'"


def test_escape_shell_args_custom_sep_sh():
    assert escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a,b'


def test_escape_shell_args_custom_sep_cmd():
    assert escape_shell_args(['a', 'b'], sep=',', style='cmd') == 'a,b'


def test_escape_shell_args_invalid_style_raises():
    with pytest.raises(ValueError):
        escape_shell_args(['a'], style='zsh')


# ----------------------------------------------------------------- args2sh

def test_args2sh_doc_example():
    assert args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_empty_argument_quoted():
    assert args2sh(['']) == "''"


def test_args2sh_mixed_empty_argument():
    assert args2sh(['a', '']) == "a ''"


def test_args2sh_empty_list():
    assert args2sh([]) == ''


def test_args2sh_space_quoted():
    assert args2sh(['a b']) == "'a b'"


def test_args2sh_single_quote_escaped():
    assert args2sh(["it's"]) == "'it'\"'\"'s'"


def test_args2sh_dollar_quoted():
    assert args2sh(['$HOME']) == "'$HOME'"


def test_args2sh_backslash_quoted():
    assert args2sh(['a\\b']) == "'a\\b'"


def test_args2sh_safe_chars_unquoted():
    assert args2sh(['safe-Arg_1.2/x:y@z%+=,']) == 'safe-Arg_1.2/x:y@z%+=,'


def test_args2sh_custom_sep():
    assert args2sh(['a', 'b'], sep=', ') == 'a, b'


# ----------------------------------------------------------------- args2cmd

def test_args2cmd_doc_example():
    assert args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == 'aa [bb] cc\'cc dd\\"dd'


def test_args2cmd_empty_argument_quoted():
    assert args2cmd(['']) == '""'


def test_args2cmd_mixed_empty_argument():
    assert args2cmd(['a', '']) == 'a ""'


def test_args2cmd_empty_list():
    assert args2cmd([]) == ''


def test_args2cmd_space_quoted():
    assert args2cmd(['a b']) == '"a b"'


def test_args2cmd_tab_quoted():
    assert args2cmd(['a\tb']) == '"a\tb"'


def test_args2cmd_backslash_not_quoted_literal():
    assert args2cmd(['a\\b']) == 'a\\b'


def test_args2cmd_trailing_backslash_unquoted():
    assert args2cmd(['a\\']) == 'a\\'


def test_args2cmd_trailing_backslash_before_closing_quote_doubled():
    assert args2cmd(['a b\\']) == '"a b\\\\"'


def test_args2cmd_quote_escaped():
    assert args2cmd(['a"b']) == 'a\\"b'


def test_args2cmd_backslashes_before_quote_doubled():
    assert args2cmd(['a\\"b']) == 'a\\\\\\"b'


def test_args2cmd_multiple_args_joined_with_space():
    assert args2cmd(['a b', 'c']) == '"a b" c'


def test_args2cmd_custom_sep_is_honored():
    assert args2cmd(['a', 'b'], sep=',') == 'a,b'


# --------------------------------------------------------------- parse_int_list

def test_parse_int_list_doc_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_empty_string():
    assert parse_int_list('') == []


def test_parse_int_list_whitespace_only():
    assert parse_int_list('   ') == []


def test_parse_int_list_single_value():
    assert parse_int_list('7') == [7]


def test_parse_int_list_degenerate_range():
    assert parse_int_list('4-4') == [4]


def test_parse_int_list_reversed_range_is_normalized():
    assert parse_int_list('8-5') == [5, 6, 7, 8]


def test_parse_int_list_empty_segments_skipped():
    assert parse_int_list('1,,2') == [1, 2]


def test_parse_int_list_sorts_output():
    assert parse_int_list('3,1,2') == [1, 2, 3]


def test_parse_int_list_whitespace_around_items():
    assert parse_int_list(' 1 , 2 ') == [1, 2]


def test_parse_int_list_custom_delim():
    assert parse_int_list('1;2-3', delim=';') == [1, 2, 3]


def test_parse_int_list_custom_range_delim():
    assert parse_int_list('1:3', range_delim=':') == [1, 2, 3]


def test_parse_int_list_non_integer_raises():
    with pytest.raises(ValueError):
        parse_int_list('a')


def test_parse_int_list_bad_range_bound_raises():
    with pytest.raises(ValueError):
        parse_int_list('1-x')


# --------------------------------------------------------------- format_int_list

def test_format_int_list_doc_example():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_empty():
    assert format_int_list([]) == ''


def test_format_int_list_single_value():
    assert format_int_list([7]) == '7'


def test_format_int_list_contiguous_run():
    assert format_int_list([1, 2, 3]) == '1-3'


def test_format_int_list_two_contiguous_values():
    assert format_int_list([1, 2]) == '1-2'


def test_format_int_list_two_non_contiguous_values():
    assert format_int_list([1, 3]) == '1,3'


def test_format_int_list_duplicates_ignored():
    assert format_int_list([1, 1, 2]) == '1-2'


def test_format_int_list_sorts_input():
    assert format_int_list([5, 1, 3]) == '1,3,5'


def test_format_int_list_pair_then_single():
    assert format_int_list([1, 2, 4]) == '1-2,4'


def test_format_int_list_delim_space():
    assert format_int_list([1, 2, 4], delim_space=True) == '1-2, 4'


def test_format_int_list_custom_delim():
    assert format_int_list([1, 3, 5], delim=';') == '1;3;5'


def test_format_int_list_custom_range_delim():
    assert format_int_list([1, 2, 3], range_delim=':') == '1:3'


def test_format_int_list_zero_to_nine():
    assert format_int_list(list(range(10))) == '0-9'


# ------------------------------------------------------ complement_int_list

def test_complement_int_list_doc_default_start():
    assert complement_int_list('1,3,5-8,10-11,15') == '0,2,4,9,12-14'


def test_complement_int_list_explicit_start_zero():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=0) == '0,2,4,9,12-14'


def test_complement_int_list_start_one_excludes_below_start():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=1) == '2,4,9,12-14'


def test_complement_int_list_start_two():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=2) == '2,4,9,12-14'


def test_complement_int_list_start_three():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=3) == '4,9,12-14'


def test_complement_int_list_end_fifteen():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=15) == '0,2,4,9,12-14'


def test_complement_int_list_end_fourteen_exclusive():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=14) == '0,2,4,9,12-13'


def test_complement_int_list_end_thirteen_exclusive():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=13) == '0,2,4,9,12'


def test_complement_int_list_end_beyond_max():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=20) == '0,2,4,9,12-14,16-19'


def test_complement_int_list_end_zero_empty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=0) == ''


def test_complement_int_list_negative_start_clamped():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=-1) == '0,2,4,9,12-14'


def test_complement_int_list_negative_end_empty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=-1) == ''


def test_complement_int_list_equal_bounds_empty():
    assert complement_int_list('1,3,5-8', range_start=1, range_end=1) == ''


def test_complement_int_list_single_value_window():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


def test_complement_int_list_both_negative_empty():
    assert complement_int_list('1,3,5-8', range_start=-10, range_end=-5) == ''


def test_complement_int_list_start_after_end_empty():
    assert complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_empty_input_empty():
    assert complement_int_list('') == ''


def test_complement_int_list_single_value_default_end():
    assert complement_int_list('5') == '0-4'


def test_complement_int_list_custom_delim():
    assert complement_int_list('1;3', delim=';', range_end=5) == '0,2,4'


# -------------------------------------------------- int_ranges_from_int_list

def test_int_ranges_from_int_list_doc_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == \
        ((1, 1), (3, 3), (5, 8), (10, 11), (15, 15))


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty():
    assert int_ranges_from_int_list('') == ()


def test_int_ranges_from_int_list_single_range():
    assert int_ranges_from_int_list('5-8') == ((5, 8),)


def test_int_ranges_from_int_list_pair_and_single():
    assert int_ranges_from_int_list('1-2,4') == ((1, 2), (4, 4))


def test_int_ranges_from_int_list_unsorted_input_sorted():
    assert int_ranges_from_int_list('3,1') == ((1, 1), (3, 3))


def test_int_ranges_from_int_list_custom_delim():
    assert int_ranges_from_int_list('1;5', delim=';') == ((1, 1), (5, 5))


# ----------------------------------------------------------------- MultiReplace

def test_multi_replace_dict_mapping_doc_example():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_list_of_tuples_in_order():
    m = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_single_pass_no_chained_substitution():
    m = MultiReplace({'foo': 'baz', 'baz': 'bar'})
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_first_alternative_wins_at_position():
    m = MultiReplace([('ab', 'X'), ('b', 'Y')])
    assert m.sub('ab') == 'X'


def test_multi_replace_group_map_preserves_order():
    m = MultiReplace([('a', 'zoo'), ('b', 'hat')])
    assert m.group_map == {'group0': 'zoo', 'group1': 'hat'}


def test_multi_replace_no_match_returns_text():
    assert MultiReplace([('zzz', 'y')]).sub('abc') == 'abc'


def test_multi_replace_empty_input_text():
    assert MultiReplace({'a': 'b'}).sub('') == ''


def test_multi_replace_literal_keys_are_escaped():
    m = MultiReplace([('.', 'X')])
    assert m.sub('a.b') == 'aXb'
    assert m.sub('abc') == 'abc'


def test_multi_replace_plus_key_is_literal():
    assert MultiReplace([('a+', 'X')]).sub('a+ aa') == 'X aa'


def test_multi_replace_regex_string_keys():
    m = MultiReplace([(r'\d+', '#')], regex=True)
    assert m.sub('a1 22') == 'a# #'


def test_multi_replace_compiled_pattern_key():
    m = MultiReplace([(re.compile(r'\d+'), 'N')])
    assert m.sub('a12b3') == 'aNbN'


def test_multi_replace_flags_applied():
    m = MultiReplace([('abc', 'x')], flags=re.IGNORECASE)
    assert m.sub('ABC abc') == 'x x'


def test_multi_replace_get_value_returns_mapped_value():
    m = MultiReplace([('a', 'X')])
    match = m.combined_pattern.search('a')
    assert m._get_value(match) == 'X'


def test_multi_replace_empty_mapping_returns_text_unchanged():
    assert MultiReplace({}).sub('abc') == 'abc'


# ------------------------------------------------------------------ multi_replace

def test_multi_replace_function_doc_example():
    assert multi_replace('The foo bar cat ate a bat',
                         {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'}) == \
        'The zoo bar hat ate a kraken'


def test_multi_replace_function_literal_dot():
    assert multi_replace('x.y', [('.', '!')]) == 'x!y'


def test_multi_replace_function_regex_dot():
    assert multi_replace('x.y', [('.', '!')], regex=True) == '!!!'


def test_multi_replace_function_flags_kwarg():
    assert multi_replace('ABC', [('abc', 'x')], flags=re.IGNORECASE) == 'x'


# ------------------------------------------------------------------ unwrap_text

def test_unwrap_text_doc_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_ending_none_returns_list():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending=None) == \
        ['Short lines wrapped small.', 'Another paragraph.']


def test_unwrap_text_custom_ending():
    assert unwrap_text('a\nb\n\nc', ending='\n') == 'a b\nc'


def test_unwrap_text_empty_string():
    assert unwrap_text('') == ''


def test_unwrap_text_empty_string_list_form():
    assert unwrap_text('', ending=None) == []


def test_unwrap_text_trailing_blank_lines_not_added():
    assert unwrap_text('a\nb\n\n') == 'a b'


def test_unwrap_text_whitespace_line_is_paragraph_break():
    assert unwrap_text('a\n   \nb') == 'a\n\nb'


def test_unwrap_text_strips_each_line():
    assert unwrap_text('  a  \n  b  ') == 'a b'


def test_unwrap_text_single_line():
    assert unwrap_text('hello world') == 'hello world'


# ------------------------------------------------------------------ removeprefix

def test_removeprefix_removes_present_prefix():
    assert removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_prefix_unchanged():
    assert removeprefix('foobar', 'baz') == 'foobar'


def test_removeprefix_empty_prefix_unchanged():
    assert removeprefix('foobar', '') == 'foobar'


def test_removeprefix_prefix_equals_text_gives_empty():
    assert removeprefix('foo', 'foo') == ''


def test_removeprefix_longer_prefix_unchanged():
    assert removeprefix('foo', 'foobar') == 'foo'


def test_removeprefix_is_case_sensitive():
    assert removeprefix('Foo', 'foo') == 'Foo'


def test_removeprefix_only_strips_leading_occurrence():
    assert removeprefix('foofoo', 'foo') == 'foo'


# ------------------------------------------------------------------ hashtags

def test_hashtag_re_is_compiled_pattern():
    assert HASHTAG_RE.pattern.startswith('(?:^|\\s)')


def test_find_hashtags_doc_example():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_empty_string():
    assert find_hashtags('') == []


def test_find_hashtags_multiple_separated_by_space():
    assert find_hashtags('#a #b') == ['a', 'b']


def test_find_hashtags_newline_separator():
    assert find_hashtags('x #one\n#two') == ['one', 'two']


def test_find_hashtags_no_match_inside_word():
    assert find_hashtags('a#b') == []


def test_find_hashtags_no_match_after_comma():
    assert find_hashtags('#tag1,#tag2') == ['tag1']


def test_find_hashtags_double_hash_not_matched():
    assert find_hashtags('##a') == []


def test_find_hashtags_fullwidth_hash():
    assert find_hashtags('\uff03tag') == ['tag']


def test_find_hashtags_unicode_word_characters():
    assert find_hashtags('#\u80af\u5fb7\u57fa') == ['\u80af\u5fb7\u57fa']


def test_find_hashtags_digits_and_underscores():
    assert find_hashtags('#foo_1') == ['foo_1']


def test_find_hashtags_trailing_punctuation_excluded():
    assert find_hashtags('#tag!') == ['tag']


# ------------------------------------------------------------------ a10n

def test_a10n_doc_example_abbreviation():
    assert a10n('abbreviation') == 'a10n'


def test_a10n_doc_example_internationalization():
    assert a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert a10n('') == ''


def test_a10n_length_two_unchanged():
    assert a10n('ab') == 'ab'


def test_a10n_length_one_unchanged():
    assert a10n('a') == 'a'


def test_a10n_length_three_gives_one_middle():
    assert a10n('abc') == 'a1c'
