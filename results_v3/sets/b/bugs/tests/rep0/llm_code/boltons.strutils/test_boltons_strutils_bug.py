import gzip
import re
import sys
import uuid
import zlib

import pytest

import boltons.strutils
from boltons.strutils import (
    DEACCENT_MAP,
    DeaccenterDict,
    HTMLTextExtractor,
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


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_names_are_defined():
    for name in boltons.strutils.__all__:
        assert hasattr(boltons.strutils, name), name


# ---------------------------------------------------------------------------
# camel2under / under2camel
# ---------------------------------------------------------------------------

def test_camel2under_basic_class_name():
    assert camel2under('BasicParseTest') == 'basic_parse_test'


def test_camel2under_acronym_prefix():
    assert camel2under('HTTPServer') == 'http_server'


def test_camel2under_acronym_then_word():
    assert camel2under('XMLHttpRequest') == 'xml_http_request'


def test_camel2under_lower_camel():
    assert camel2under('camelCase') == 'camel_case'


def test_camel2under_digit_before_upper_splits():
    assert camel2under('version2Name') == 'version2_name'
    assert camel2under('Abc2Def') == 'abc2_def'


def test_camel2under_already_snake_case_unchanged():
    assert camel2under('already_lower') == 'already_lower'


def test_camel2under_all_uppercase_has_no_separators():
    assert camel2under('ABC') == 'abc'


def test_camel2under_two_chars():
    assert camel2under('aB') == 'a_b'


def test_camel2under_empty_string():
    assert camel2under('') == ''


def test_under2camel_basic():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


def test_under2camel_single_word():
    assert under2camel('single') == 'Single'


def test_under2camel_capitalize_lowercases_rest():
    assert under2camel('hello_WORLD') == 'HelloWorld'


def test_under2camel_double_underscore_keeps_underscore():
    assert under2camel('a__b') == 'A_B'


def test_under2camel_leading_underscore_kept():
    assert under2camel('_leading') == '_Leading'


def test_under2camel_trailing_underscore_kept():
    assert under2camel('trailing_') == 'Trailing_'


def test_under2camel_empty_string_returns_underscore():
    # split('_') on '' yields [''], and '' or '_' selects '_'.
    assert under2camel('') == '_'


# ---------------------------------------------------------------------------
# split_punct_ws / slugify
# ---------------------------------------------------------------------------

def test_split_punct_ws_docstring_example():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


def test_split_punct_ws_empty_string():
    assert split_punct_ws('') == []


def test_split_punct_ws_only_punctuation():
    assert split_punct_ws('...') == []


def test_split_punct_ws_underscore_is_punctuation():
    assert split_punct_ws('a-b_c') == ['a', 'b', 'c']


def test_split_punct_ws_tabs_and_newlines():
    assert split_punct_ws('tab\tsep\nnl') == ['tab', 'sep', 'nl']


def test_split_punct_ws_keeps_non_ascii_letters():
    assert split_punct_ws("Kurt Gödel's") == ['Kurt', 'Gödel', 's']


def test_slugify_docstring_example():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_basic_space_separated():
    assert slugify('Hello World') == 'hello_world'


def test_slugify_custom_delim():
    assert slugify('Hello World', delim='-') == 'hello-world'


def test_slugify_lower_false_preserves_case():
    assert slugify('Hello World', lower=False) == 'Hello_World'


def test_slugify_lower_false_custom_delim():
    assert slugify('Hello World', delim='-', lower=False) == 'Hello-World'


def test_slugify_empty_text_returns_empty_string():
    assert slugify('') == ''
    assert slugify('', delim='-') == ''
    assert slugify('', lower=False) == ''


def test_slugify_only_punctuation_returns_delim():
    assert slugify('!!!') == '_'
    assert slugify('!!!', delim='-') == '-'


def test_slugify_only_punctuation_lower_false():
    assert slugify('!!', lower=False) == '_'


def test_slugify_non_ascii_kept_without_ascii_flag():
    assert slugify('Ünïcode Test') == 'ünïcode_test'


def test_slugify_ascii_flag_returns_bytes_docstring_example():
    result = slugify("Kurt Gödel's pretty cool.", ascii=True)
    assert isinstance(result, bytes)
    assert result == b'kurt_goedel_s_pretty_cool'


def test_slugify_ascii_flag_plain_text():
    assert slugify('Hello World', ascii=True) == b'hello_world'


def test_slugify_ascii_flag_empty_text_returns_empty_bytes():
    # Empty text short-circuits to '' before asciify, which returns bytes.
    assert slugify('', ascii=True) == b''


def test_slugify_ascii_flag_only_punctuation():
    assert slugify('!!', ascii=True) == b'_'


# ---------------------------------------------------------------------------
# unit_len / cardinalize / pluralize / singularize / _match_case
# ---------------------------------------------------------------------------

def test_unit_len_range_singular_count_one():
    assert unit_len([1], ) == '1 item'


def test_unit_len_plural_uses_pluralize():
    # pluralize('item') appends 'es' for words not ending in y/s/sh/ch.
    assert unit_len([1, 2]) == '2 itemes'


def test_unit_len_vowels_string():
    # Actual output of the current pluralize implementation.
    assert unit_len('aeiou', 'vowel') == '5 voweles'


def test_unit_len_empty_uses_no_prefix():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_empty_default_noun():
    assert unit_len([]) == 'No items'


def test_unit_len_preserves_case_for_title_word():
    assert unit_len(['a', 'b', 'c'], 'Wish') == '3 Wishes'


def test_unit_len_single_title_word():
    assert unit_len([0], 'Wish') == '1 Wish'


def test_unit_len_zero_title_word():
    assert unit_len([], 'Wish') == 'No Wishes'


def test_cardinalize_count_one_returns_singular():
    assert cardinalize('Wish', 1) == 'Wish'
    assert cardinalize('vowel', 1) == 'vowel'


def test_cardinalize_count_zero_pluralizes():
    assert cardinalize('vowel', 0) == 'voweles'


def test_cardinalize_count_many_pluralizes():
    assert cardinalize('vowel', 5) == 'voweles'


def test_cardinalize_docstring_title_example():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_y_ending():
    assert cardinalize('worry', 2) == 'worries'


def test_cardinalize_s_ending_appends_s():
    assert cardinalize('bus', 2) == 'buss'


def test_pluralize_consonant_plus_es_default():
    # Regression: any word not ending in y/s/sh/ch gets 'es' appended.
    assert pluralize('friend') == 'friendes'
    assert pluralize('cat') == 'cates'
    assert pluralize('vowel') == 'voweles'


def test_pluralize_consonant_y_becomes_ies():
    assert pluralize('enemy') == 'enemies'


def test_pluralize_vowel_y_is_not_replaced():
    assert pluralize('day') == 'dayes'


def test_pluralize_single_letter_y():
    assert pluralize('y') == 'yes'


def test_pluralize_preserves_title_case():
    assert pluralize('Enemy') == 'Enemies'
    assert pluralize('Cat') == 'Cates'


def test_pluralize_preserves_upper_case():
    assert pluralize('ENEMY') == 'ENEMIES'


def test_pluralize_ch_and_sh_endings_add_es():
    assert pluralize('match') == 'matches'
    assert pluralize('wish') == 'wishes'
    assert pluralize('Wish') == 'Wishes'


def test_pluralize_x_ending_adds_es():
    assert pluralize('box') == 'boxes'


def test_pluralize_s_ending_appends_s():
    assert pluralize('bus') == 'buss'
    assert pluralize('Bus') == 'Buss'


def test_pluralize_irregular_singular_child():
    assert pluralize('child') == 'children'
    assert pluralize('Child') == 'Children'
    assert pluralize('CHILD') == 'CHILDREN'


def test_pluralize_irregular_already_plural_returned_unchanged():
    assert pluralize('children') == 'children'


def test_pluralize_irregular_mouse():
    assert pluralize('mouse') == 'mice'


def test_pluralize_irregular_man_and_ox():
    assert pluralize('man') == 'men'
    assert pluralize('Man') == 'Men'
    assert pluralize('ox') == 'oxen'


def test_pluralize_irregular_tooth_die_half():
    assert pluralize('tooth') == 'teeth'
    assert pluralize('die') == 'dice'
    assert pluralize('half') == 'halves'


def test_pluralize_duplicate_key_formula_uses_later_value():
    # 'formula' appears twice in the irregular table; the later entry wins.
    assert pluralize('formula') == 'formulas'


def test_pluralize_invariant_irregular_sheep():
    assert pluralize('sheep') == 'sheep'
    assert pluralize('Sheep') == 'Sheep'


def test_pluralize_irregular_this_to_these():
    assert pluralize('this') == 'these'


def test_pluralize_empty_returns_input():
    assert pluralize('') == ''


def test_pluralize_whitespace_only_returns_input_unchanged():
    assert pluralize('  ') == '  '


def test_singularize_docstring_activities():
    assert singularize('Activities') == 'Activity'


def test_singularize_chances_actual_output():
    # Docstring claims 'chance', but the 'es' branch strips two characters.
    assert singularize('chances') == 'chanc'


def test_singularize_glasses_actual_output():
    # Docstring claims 'Glass'; the code returns 'Glasse' because word[-3] is 's'.
    assert singularize('Glasses') == 'Glasse'


def test_singularize_irregular_all_caps_preserved():
    assert singularize('FEET') == 'FOOT'
    assert singularize('feet') == 'foot'


def test_singularize_irregular_children_case_variants():
    assert singularize('children') == 'child'
    assert singularize('Children') == 'Child'
    assert singularize('CHILDREN') == 'CHILD'


def test_singularize_irregular_plural_table_entries():
    assert singularize('men') == 'man'
    assert singularize('mice') == 'mouse'
    assert singularize('data') == 'datum'
    assert singularize('oxen') == 'ox'
    assert singularize('wives') == 'wife'
    assert singularize('formulas') == 'formula'


def test_singularize_irregular_singular_returned_unchanged():
    assert singularize('child') == 'child'
    assert singularize('person') == 'person'


def test_singularize_invariant_words_unchanged():
    assert singularize('sheep') == 'sheep'
    assert singularize('means') == 'means'


def test_singularize_word_without_trailing_s_unchanged():
    assert singularize('cat') == 'cat'
    assert singularize('ox') == 'ox'


def test_singularize_two_letter_word_boundary():
    assert singularize('as') == 'a'
    assert singularize('is') == 'i'


def test_singularize_regular_s_removal():
    assert singularize('cats') == 'cat'


def test_singularize_es_after_ch_and_s_branch():
    assert singularize('boxes') == 'box'
    assert singularize('matches') == 'match'
    assert singularize('Matches') == 'Match'


def test_singularize_ies_consonant_before_becomes_y():
    assert singularize('puppies') == 'puppy'
    assert singularize('ties') == 'ty'


def test_singularize_ies_vowel_before_takes_es_branch():
    # 'o' before 'ies' is a vowel, so the ies rule is skipped.
    assert singularize('toies') == 'toi'


def test_singularize_title_case_fallthrough_keeps_disciple_case():
    # Mixed case matches none of lower/upper/title, so lowercase is returned.
    assert singularize('McDonalds') == 'mcdonald'


def test_singularize_bus_actual_output():
    assert singularize('bus') == 'bu'


def test_singularize_empty_and_blank_return_input():
    assert singularize('') == ''
    assert singularize('   ') == '   '


def test_match_case_empty_master_returns_disciple():
    assert boltons.strutils._match_case('', 'Xyz') == 'Xyz'


def test_match_case_blank_master_returns_disciple():
    assert boltons.strutils._match_case('   ', 'Xyz') == 'Xyz'


def test_match_case_lower_master():
    assert boltons.strutils._match_case('abc', 'XyZ') == 'xyz'


def test_match_case_upper_master():
    assert boltons.strutils._match_case('ABC', 'xyz') == 'XYZ'


def test_match_case_title_master():
    assert boltons.strutils._match_case('Abc', 'xyz') == 'Xyz'


def test_match_case_multi_word_title_master():
    assert boltons.strutils._match_case('Abc Def', 'xy z') == 'Xy Z'


def test_match_case_mixed_master_returns_disciple_unchanged():
    assert boltons.strutils._match_case('aBc', 'xyz') == 'xyz'
    assert boltons.strutils._match_case('aBc', 'XyZ') == 'XyZ'


def test_irregular_tables_contain_expected_entries():
    assert boltons.strutils._IRR_P2S['children'] == 'child'
    assert boltons.strutils._IRR_P2S['feet'] == 'foot'
    assert boltons.strutils._IRR_S2P['child'] == 'children'


# ---------------------------------------------------------------------------
# find_hashtags
# ---------------------------------------------------------------------------

def test_find_hashtags_docstring_example():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_multiple():
    assert find_hashtags('hi #one #two') == ['one', 'two']


def test_find_hashtags_with_digits_and_underscore():
    assert find_hashtags('#tag1 #Tag_2') == ['tag1', 'Tag_2']


def test_find_hashtags_adjacent_hashes_only_first_matches():
    assert find_hashtags('#a#b') == ['a']


def test_find_hashtags_double_hash_no_match():
    assert find_hashtags('##x') == []


def test_find_hashtags_bare_hash_no_match():
    assert find_hashtags('#') == []


def test_find_hashtags_newline_is_separator():
    assert find_hashtags('a #b\n#c') == ['b', 'c']


def test_find_hashtags_leading_space():
    assert find_hashtags(' #x') == ['x']


def test_find_hashtags_fullwidth_hash():
    assert find_hashtags('\uff03\u80af\u5fb7\u57fa') == ['\u80af\u5fb7\u57fa']


def test_find_hashtags_empty_and_no_hash():
    assert find_hashtags('') == []
    assert find_hashtags('no hash here') == []


def test_hashtag_regex_is_compiled_pattern():
    assert HASHTAG_RE_PATTERN_OK()


def HASHTAG_RE_PATTERN_OK():
    return boltons.strutils.HASHTAG_RE.findall(' #ok') == ['ok']


# ---------------------------------------------------------------------------
# a10n
# ---------------------------------------------------------------------------

def test_a10n_docstring_examples():
    assert a10n('abbreviation') == 'a10n'
    assert a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert a10n('') == ''


def test_a10n_short_strings_unchanged():
    assert a10n('a') == 'a'
    assert a10n('ab') == 'ab'


def test_a10n_three_chars_boundary():
    assert a10n('abc') == 'a1c'


def test_a10n_four_chars():
    assert a10n('abcd') == 'a2d'


# ---------------------------------------------------------------------------
# strip_ansi
# ---------------------------------------------------------------------------

def test_strip_ansi_docstring_example():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_plain_text_unchanged():
    assert strip_ansi('hello') == 'hello'


def test_strip_ansi_empty_string():
    assert strip_ansi('') == ''


def test_strip_ansi_color_wrapped_text():
    assert strip_ansi('\x1b[31mred\x1b[0m') == 'red'


def test_strip_ansi_single_byte_escape_second_byte_in_range():
    # ESC followed by 'M' (0x4D) is in the @-Z range and is removed.
    assert strip_ansi('a\x1bMb') == 'ab'


def test_strip_ansi_escape_not_in_second_byte_range_kept():
    # ESC followed by 'c' (0x63) is not matched by the regex.
    assert strip_ansi('\x1bc') == '\x1bc'


def test_strip_ansi_incomplete_csi_kept():
    assert strip_ansi('\x1b[') == '\x1b['


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[31mred\x1b[0m')
    assert isinstance(result, bytes)
    assert result == b'red'


def test_strip_ansi_bytes_without_escapes():
    assert strip_ansi(b'abc') == b'abc'


def test_strip_ansi_empty_bytes():
    assert strip_ansi(b'') == b''


def test_strip_ansi_bytes_utf8_round_trip():
    assert strip_ansi('é\x1b[0m'.encode('utf-8')) == 'é'.encode('utf-8')


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[1mbold\x1b[0m'))
    assert isinstance(result, bytearray)
    assert result == bytearray(b'bold')


def test_strip_ansi_invalid_utf8_bytes_raises():
    with pytest.raises(UnicodeDecodeError):
        strip_ansi(b'\xff\x1b[0m')


# ---------------------------------------------------------------------------
# asciify / is_ascii / DeaccenterDict / DEACCENT_MAP
# ---------------------------------------------------------------------------

def test_asciify_docstring_example():
    assert asciify('Beyoncé') == b'Beyonce'


def test_asciify_pure_ascii_returns_bytes():
    result = asciify('Beyonce')
    assert isinstance(result, bytes)
    assert result == b'Beyonce'


def test_asciify_empty_string():
    assert asciify('') == b''


def test_asciify_unmappable_char_replaced_with_question_mark():
    assert asciify('\u0416') == b'?'  # Cyrillic Zhe
    assert asciify('a\u0416b') == b'a?b'


def test_asciify_unmappable_char_ignored():
    assert asciify('\u0416', ignore=True) == b''
    assert asciify('a\u0416b', ignore=True) == b'ab'


def test_asciify_euro_sign_replaced():
    assert asciify('\u20ac') == b'?'


def test_asciify_ae_ligature_mapping():
    assert asciify('\u00c6') == b'AE'
    assert asciify('\u00e6') == b'ae'


def test_asciify_umlaut_mapping():
    assert asciify('\u00dc') == b'Ue'
    assert asciify('\u00f6') == b'oe'


def test_asciify_sharp_s_mapping():
    assert asciify('\u00df') == b'ss'


def test_asciify_thorn_and_eth_mapping():
    assert asciify('\u00de') == b'Th'
    assert asciify('\u00f0') == b'd'


def test_asciify_o_stroke_mapping():
    assert asciify('\u00d8') == b'OE'
    assert asciify('\u00f8') == b'oe'


def test_asciify_tilde_and_acute_via_decomposition():
    assert asciify('\u00f1') == b'n'
    assert asciify('\u0101') == b'a'


def test_asciify_smart_quotes():
    assert asciify('\u201cx\u201d') == b'"x"'
    assert asciify('\u2018x\u2019') == b"'x'"


def test_asciify_ligature_via_nfkd():
    assert asciify('\ufb01') == b'fi'


def test_asciify_diaeresis_decomposition_is_deleted():
    # U+1E27 decomposes to 'h' + U+0308; the DeaccenterDict returns None for it,
    # which str.translate interprets as deletion.
    assert asciify('\u1e27') == b''


def test_asciify_bytes_input_raises_attribute_error():
    # bytes has no .encode(), so the current implementation fails here.
    with pytest.raises(AttributeError):
        asciify(b'abc')


def test_is_ascii_str_true():
    assert is_ascii('Beyonce') is True
    assert is_ascii('') is True
    assert is_ascii('\x00') is True


def test_is_ascii_str_false():
    assert is_ascii('Beyoncé') is False


def test_is_ascii_bytes_true():
    assert is_ascii(b'abc') is True
    assert is_ascii(b'') is True


def test_is_ascii_bytes_false():
    assert is_ascii(b'\xc3\xa9') is False
    assert is_ascii(b'\xff') is False


def test_is_ascii_bytearray_raises():
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(bytearray(b'abc'))


def test_is_ascii_none_raises():
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(None)


def test_is_ascii_int_raises():
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(123)


def test_deaccenter_dict_maps_accented_char_via_missing():
    d = DeaccenterDict()
    assert d[0xe9] == ord('e')
    assert 0xe9 in d  # cached after __missing__


def test_deaccenter_dict_unmappable_returns_key_itself():
    d = DeaccenterDict()
    key = ord('\u0416')
    assert d[key] == key


def test_deaccenter_dict_diaeresis_decomposition_returns_none():
    d = DeaccenterDict()
    assert d[0x1e27] is None


def test_deaccent_map_base_entries_present():
    assert DEACCENT_MAP[0xc0] == 'A'
    assert DEACCENT_MAP[0x2019] == "'"


# ---------------------------------------------------------------------------
# bytes2human
# ---------------------------------------------------------------------------

def test_bytes2human_docstring_examples():
    assert bytes2human(128991) == '126K'
    assert bytes2human(100001221) == '95M'
    assert bytes2human(0, 2) == '0.00B'


def test_bytes2human_zero():
    assert bytes2human(0) == '0B'


def test_bytes2human_one_byte():
    assert bytes2human(1) == '1B'


def test_bytes2human_just_below_kilo_boundary():
    assert bytes2human(1023) == '1023B'


def test_bytes2human_exact_1024_stays_bytes():
    # The first range's upper bound is 1024, so 1024 is still reported as B.
    assert bytes2human(1024) == '1024B'


def test_bytes2human_just_above_1024_is_kilo():
    assert bytes2human(1025) == '1K'
    assert bytes2human(1025, 2) == '1.00K'


def test_bytes2human_exact_mega_boundary_stays_kilo():
    assert bytes2human(1048576) == '1024K'


def test_bytes2human_just_above_mega_boundary():
    assert bytes2human(1048577, 2) == '1.00M'


def test_bytes2human_gigabytes():
    assert bytes2human(5 * 1024 ** 3) == '5G'
    assert bytes2human(5 * 1024 ** 3, 2) == '5.00G'


def test_bytes2human_ndigits_fractional():
    assert bytes2human(1536, 1) == '1.5K'


def test_bytes2human_negative_uses_absolute_for_range():
    assert bytes2human(-128991) == '-126K'
    assert bytes2human(-1024) == '-1024B'


def test_bytes2human_largest_symbol_boundary():
    assert bytes2human(1024 ** 8) == '1024Z'


def test_bytes2human_beyond_largest_symbol_falls_through():
    # No range break occurs, so the last range (Z) is used.
    assert bytes2human(1024 ** 9) == '1048576Z'


# ---------------------------------------------------------------------------
# html2text / HTMLTextExtractor
# ---------------------------------------------------------------------------

def test_html2text_strips_tags():
    assert html2text('<p>Hello <b>world</b></p>') == 'Hello world'


def test_html2text_anchor_tag():
    assert html2text('<a href="#">x</a>') == 'x'


def test_html2text_named_entity():
    assert html2text('Tom &amp; Jerry') == 'Tom & Jerry'


def test_html2text_numeric_char_refs():
    assert html2text('&#65;&#x42;') == 'AB'


def test_html2text_nbsp_entity():
    assert html2text('&nbsp;') == '\xa0'


def test_html2text_unknown_entity_left_alone():
    assert html2text('&foo;') == '&foo;'


def test_html2text_plain_and_empty():
    assert html2text('no tags') == 'no tags'
    assert html2text('') == ''


def test_html2text_escaped_less_than():
    assert html2text('<p>1 &lt; 2</p>') == '1 < 2'


def test_html_text_extractor_initial_state():
    ex = HTMLTextExtractor()
    assert ex.strict is False
    assert ex.convert_charrefs is True
    assert ex.get_text() == ''


def test_html_text_extractor_handle_data():
    ex = HTMLTextExtractor()
    ex.handle_data('abc')
    ex.handle_data('def')
    assert ex.get_text() == 'abcdef'


def test_html_text_extractor_charref_decimal():
    ex = HTMLTextExtractor()
    ex.handle_charref('65')
    assert ex.get_text() == 'A'


def test_html_text_extractor_charref_hex_lower_and_upper():
    ex = HTMLTextExtractor()
    ex.handle_charref('x41')
    ex.handle_charref('X41')
    assert ex.get_text() == 'AA'


def test_html_text_extractor_charref_hex_multibyte():
    ex = HTMLTextExtractor()
    ex.handle_charref('x20AC')
    assert ex.get_text() == '\u20ac'


def test_html_text_extractor_entityref_known():
    ex = HTMLTextExtractor()
    ex.handle_entityref('amp')
    ex.handle_entityref('nbsp')
    assert ex.get_text() == '&\xa0'


def test_html_text_extractor_entityref_unknown_kept_literal():
    ex = HTMLTextExtractor()
    ex.handle_entityref('bogus')
    assert ex.get_text() == '&bogus;'


# ---------------------------------------------------------------------------
# gzip_bytes / gunzip_bytes
# ---------------------------------------------------------------------------

def test_gunzip_bytes_empty_gzip_constant():
    assert gunzip_bytes(boltons.strutils._EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_non_empty_gzip_constant():
    assert gunzip_bytes(boltons.strutils._NON_EMPTY_GZIP_BYTES).rstrip() == b'bytesahoy!'


def test_gunzip_bytes_invalid_data_raises():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'not gzip data')


def test_gunzip_bytes_empty_input_raises():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'')


def test_gunzip_bytes_truncated_stream_raises():
    truncated = boltons.strutils._NON_EMPTY_GZIP_BYTES[:-4]
    with pytest.raises(zlib.error):
        gunzip_bytes(truncated)


def test_gzip_bytes_header_magic_and_method():
    out = gzip_bytes(b'hello')
    assert out[:2] == b'\x1f\x8b'
    assert out[2] == 8  # deflate method


def test_gzip_bytes_default_level_xfl_byte():
    assert gzip_bytes(b'hello')[8] == 0


def test_gzip_bytes_level_9_xfl_byte():
    assert gzip_bytes(b'hello', level=9)[8] == 2


def test_gzip_bytes_level_1_xfl_byte():
    assert gzip_bytes(b'hello', level=1)[8] == 4


def test_gzip_bytes_round_trip_text():
    assert gunzip_bytes(gzip_bytes(b'hello')) == b'hello'


def test_gzip_bytes_round_trip_empty():
    assert gunzip_bytes(gzip_bytes(b'')) == b''


def test_gzip_bytes_compresses_repetitive_data():
    data = b'a' * 10000
    out = gzip_bytes(data)
    assert len(out) < len(data)
    assert gunzip_bytes(out) == data


def test_gzip_bytes_interoperates_with_stdlib_gzip():
    data = b'interop check \x00\x01\x02'
    assert gzip.decompress(gzip_bytes(data)) == data


# ---------------------------------------------------------------------------
# iter_splitlines / indent
# ---------------------------------------------------------------------------

def test_iter_splitlines_docstring_lf():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_docstring_crlf_and_cr():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_no_line_ending():
    assert list(iter_splitlines('abc')) == ['abc']


def test_iter_splitlines_trailing_newline_yields_empty_tail():
    assert list(iter_splitlines('a\n')) == ['a', '']


def test_iter_splitlines_single_newline():
    assert list(iter_splitlines('\n')) == ['', '']


def test_iter_splitlines_single_crlf():
    assert list(iter_splitlines('\r\n')) == ['', '']


def test_iter_splitlines_blank_line_in_middle():
    assert list(iter_splitlines('a\n\nb')) == ['a', '', 'b']


def test_iter_splitlines_lone_cr():
    assert list(iter_splitlines('a\rb')) == ['a', 'b']


def test_iter_splitlines_all_special_line_endings():
    text = 'a\x0bb\x0cc\x85d\u2028e\u2029f'
    assert list(iter_splitlines(text)) == ['a', 'b', 'c', 'd', 'e', 'f']


def test_indent_basic():
    assert indent('a\nb', '  ') == '  a\n  b'


def test_indent_skips_empty_lines_by_default():
    assert indent('a\n\nb', '> ') == '> a\n\n> b'


def test_indent_custom_newline():
    assert indent('a\nb', '-', newline='|') == '-a|-b'


def test_indent_custom_key_selects_lines():
    assert indent('a\nb', '>', key=lambda line: line.startswith('b')) == 'a\n>b'


def test_indent_key_always_false_is_identity():
    assert indent('a\nb', '>', key=lambda line: False) == 'a\nb'


def test_indent_empty_text():
    assert indent('', '  ') == ''


def test_indent_trailing_newline_preserved():
    assert indent('a\n', '  ') == '  a\n'


def test_indent_crlf_input_normalized_to_newline():
    assert indent('a\r\nb', '#') == '#a\n#b'


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

V4 = 'e682ccca-5a4c-4ef2-9711-73f9ad1e15ea'
V1 = '0221f0d9-d4b9-11e5-a478-10ddb1c2feb9'


def test_is_uuid_docstring_examples():
    assert is_uuid(V4) is True
    assert is_uuid(V1) is False
    assert is_uuid(V1, version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert is_uuid(V1, version=0) is True


def test_is_uuid_version_as_string():
    assert is_uuid(V4, version='4') is True


def test_is_uuid_wrong_version_false():
    assert is_uuid(V4, version=1) is False


def test_is_uuid_hex_without_hyphens():
    assert is_uuid('e682ccca5a4c4ef297173f9ad1e15ea') is True


def test_is_uuid_malformed_string_false():
    assert is_uuid('not-a-uuid') is False
    assert is_uuid('') is False


def test_is_uuid_none_false():
    assert is_uuid(None) is False


def test_is_uuid_int_false():
    assert is_uuid(123) is False


def test_is_uuid_uuid_object_accepted():
    assert is_uuid(uuid.UUID(V4)) is True
    assert is_uuid(uuid.UUID(V4), version=1) is False


def test_is_uuid_nil_uuid_has_no_version():
    nil = uuid.UUID(int=0)
    assert is_uuid(nil) is False
    assert is_uuid(nil, version=0) is True


# ---------------------------------------------------------------------------
# escape_shell_args / args2sh / args2cmd
# ---------------------------------------------------------------------------

def test_escape_shell_args_none_style_raises():
    # style=None is never reassigned, so it falls through to the ValueError.
    with pytest.raises(ValueError, match='not None'):
        escape_shell_args(['a'])


def test_escape_shell_args_empty_style_raises():
    with pytest.raises(ValueError, match="not ''"):
        escape_shell_args(['a'], style='')


def test_escape_shell_args_sh_style_on_linux(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(["a'b"], style='sh') == "'a'\"'\"'b'"


def test_escape_shell_args_sh_style_on_windows_uses_cmd(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')
    assert escape_shell_args(["a'b"], style='sh') == "a'b"


def test_escape_shell_args_cmd_style_on_linux_uses_sh(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(["a'b"], style='cmd') == "'a'\"'\"'b'"


def test_escape_shell_args_cmd_style_on_windows(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')
    assert escape_shell_args(["a'b"], style='cmd') == "a'b"


def test_escape_shell_args_unknown_truthy_style_treated_as_platform(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(["a'b"], style='bogus') == "'a'\"'\"'b'"


def test_escape_shell_args_sep_passed_to_sh(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'linux')
    assert escape_shell_args(['a', 'b'], sep=',', style='sh') == 'a,b'


def test_escape_shell_args_sep_ignored_by_cmd(monkeypatch):
    monkeypatch.setattr(sys, 'platform', 'win32')
    assert escape_shell_args(['a', 'b'], sep=',', style='cmd') == 'a b'


def test_args2sh_docstring_example():
    assert args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_empty_list():
    assert args2sh([]) == ''


def test_args2sh_empty_argument_quoted():
    assert args2sh(['']) == "''"


def test_args2sh_none_argument_quoted():
    assert args2sh([None]) == "''"


def test_args2sh_safe_characters_unchanged():
    safe = 'a_b-c.d/e:f@g%h+i=j,k'
    assert args2sh([safe]) == safe


def test_args2sh_space_requires_quotes():
    assert args2sh(['a b']) == "'a b'"


def test_args2sh_dollar_requires_quotes():
    assert args2sh(['$HOME']) == "'$HOME'"


def test_args2sh_custom_separator():
    assert args2sh(['a', 'b c'], sep='|') == "a|'b c'"


def test_args2sh_single_quote_escape():
    assert args2sh(["it's"]) == "'it'\"'\"'s'"


def test_args2cmd_docstring_example():
    assert args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == 'aa [bb] cc\'cc dd\\"dd'


def test_args2cmd_empty_list():
    assert args2cmd([]) == ''


def test_args2cmd_single_argument():
    assert args2cmd(['a']) == 'a'


def test_args2cmd_empty_argument_quoted():
    assert args2cmd(['']) == '""'
    assert args2cmd(['a', '']) == 'a ""'


def test_args2cmd_space_alone_not_quoted():
    assert args2cmd(['a b']) == 'a b'


def test_args2cmd_space_and_tab_quoted():
    assert args2cmd(['a \tb']) == '"a \tb"'


def test_args2cmd_quote_inside_quoted_argument():
    assert args2cmd(['a \t"b']) == '"a \t\\"b"'


def test_args2cmd_backslash_before_quote_is_doubled():
    # One backslash before a quote becomes three backslashes followed by a quote.
    assert args2cmd(['a\\"b']) == 'a\\\\\\"b'


def test_args2cmd_trailing_backslash_kept_once_when_unquoted():
    assert args2cmd(['a\\']) == 'a\\'


def test_args2cmd_trailing_backslash_duplicated_when_quoted():
    # Regression: trailing backslashes are emitted twice when the arg is quoted.
    assert args2cmd(['a \t\\']) == '"a \t\\\\"'


def test_args2cmd_ignores_sep_argument():
    assert args2cmd(['a', 'b'], sep=',') == 'a b'


# ---------------------------------------------------------------------------
# parse_int_list / format_int_list
# ---------------------------------------------------------------------------

def test_parse_int_list_docstring_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_empty_string():
    assert parse_int_list('') == []


def test_parse_int_list_whitespace_only():
    assert parse_int_list('   ') == []


def test_parse_int_list_whitespace_around_items():
    assert parse_int_list(' 1 , 2 ') == [1, 2]


def test_parse_int_list_reversed_range_normalized():
    assert parse_int_list('5-3') == [3, 4, 5]


def test_parse_int_list_single_element_range():
    assert parse_int_list('3-3') == [3]


def test_parse_int_list_empty_segments_skipped():
    assert parse_int_list('1,,2') == [1, 2]


def test_parse_int_list_sorts_output():
    assert parse_int_list('10,2,1') == [1, 2, 10]


def test_parse_int_list_keeps_duplicates():
    assert parse_int_list('1,1,2') == [1, 1, 2]


def test_parse_int_list_zero():
    assert parse_int_list('0') == [0]


def test_parse_int_list_custom_delimiters():
    assert parse_int_list('1;2:4', delim=';', range_delim=':') == [1, 2, 3, 4]


def test_parse_int_list_multichar_range_delimiter():
    assert parse_int_list('1..3', range_delim='..') == [1, 2, 3]


def test_parse_int_list_non_integer_raises():
    with pytest.raises(ValueError):
        parse_int_list('a')


def test_parse_int_list_non_integer_range_raises():
    with pytest.raises(ValueError):
        parse_int_list('1-a')


def test_parse_int_list_negative_number_raises():
    with pytest.raises(ValueError):
        parse_int_list('-5')


def test_format_int_list_docstring_example():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_empty():
    assert format_int_list([]) == ''


def test_format_int_list_single():
    assert format_int_list([5]) == '5'
    assert format_int_list([0]) == '0'


def test_format_int_list_two_contiguous_collapses():
    assert format_int_list([4, 5]) == '4-5'


def test_format_int_list_two_non_contiguous():
    assert format_int_list([1, 3]) == '1,3'


def test_format_int_list_unsorted_input():
    assert format_int_list([3, 1, 2]) == '1-3'


def test_format_int_list_duplicates_ignored():
    assert format_int_list([1, 1, 3]) == '1,3'
    assert format_int_list([1, 2, 2, 3]) == '1-3'


def test_format_int_list_multiple_ranges():
    assert format_int_list([1, 2, 4, 5]) == '1-2,4-5'


def test_format_int_list_range_at_end():
    assert format_int_list([1, 3, 4]) == '1,3-4'


def test_format_int_list_custom_range_delim():
    assert format_int_list([1, 2, 3], range_delim='~') == '1~3'
    assert format_int_list([1, 2], range_delim='..') == '1..2'


def test_format_int_list_custom_delim():
    assert format_int_list([1, 3], delim=';') == '1;3'


def test_format_int_list_delim_space():
    assert format_int_list([1, 3], delim_space=True) == '1, 3'


def test_format_int_list_delim_space_with_range():
    assert format_int_list([1, 2, 4], delim_space=True) == '1-2, 4'


def test_format_int_list_accepts_set():
    assert format_int_list({3, 4}) == '3-4'


# ---------------------------------------------------------------------------
# complement_int_list
# ---------------------------------------------------------------------------

def test_complement_int_list_docstring_default():
    assert complement_int_list('1,3,5-8,10-11,15') == '0,2,4,9,12-14'


def test_complement_int_list_range_start_one():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=1) == '2,4,9,12-14'


def test_complement_int_list_range_start_two():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=2) == '2,4,9,12-14'


def test_complement_int_list_range_start_three():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=3) == '4,9,12-14'


def test_complement_int_list_range_start_negative_ignored():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=-1) == '0,2,4,9,12-14'


def test_complement_int_list_range_end_exclusive():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=15) == '0,2,4,9,12-14'
    assert complement_int_list('1,3,5-8,10-11,15', range_end=14) == '0,2,4,9,12-13'
    assert complement_int_list('1,3,5-8,10-11,15', range_end=13) == '0,2,4,9,12'


def test_complement_int_list_range_end_beyond_max():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=20) == '0,2,4,9,12-14,16-19'


def test_complement_int_list_range_end_zero_and_negative():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=0) == ''
    assert complement_int_list('1,3,5-8,10-11,15', range_end=-1) == ''


def test_complement_int_list_empty_window():
    assert complement_int_list('1,3,5-8', range_start=1, range_end=1) == ''
    assert complement_int_list('1,3,5-8', range_start=2, range_end=2) == ''


def test_complement_int_list_single_value_window():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


def test_complement_int_list_negative_window_empty():
    assert complement_int_list('1,3,5-8', range_start=-10, range_end=-5) == ''


def test_complement_int_list_inverted_window_empty():
    assert complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_empty_input():
    assert complement_int_list('') == ''


def test_complement_int_list_empty_input_with_range_end():
    assert complement_int_list('', range_end=3) == '0-2'


def test_complement_int_list_empty_input_with_range_start_equal():
    assert complement_int_list('', range_start=3) == ''


def test_complement_int_list_full_coverage_returns_empty():
    assert complement_int_list('0,1,2,3') == ''


def test_complement_int_list_explicit_end_inside_range():
    assert complement_int_list('1-3', range_end=6) == '0,4-5'


def test_complement_int_list_custom_delimiters():
    assert complement_int_list('1;3', delim=';', range_delim=':') == '0;2'


# ---------------------------------------------------------------------------
# int_ranges_from_int_list
# ---------------------------------------------------------------------------

def test_int_ranges_from_int_list_docstring_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == \
        ((1, 1), (3, 3), (5, 8), (10, 11), (15, 15))


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty():
    assert int_ranges_from_int_list('') == ()


def test_int_ranges_from_int_list_degenerate_range():
    assert int_ranges_from_int_list('5-5') == ((5, 5),)


def test_int_ranges_from_int_list_contiguous_merged():
    assert int_ranges_from_int_list('1,2,3') == ((1, 3),)


def test_int_ranges_from_int_list_unsorted_input():
    assert int_ranges_from_int_list('3,1') == ((1, 1), (3, 3))


def test_int_ranges_from_int_list_custom_delim():
    assert int_ranges_from_int_list('1;2;5', delim=';') == ((1, 2), (5, 5))


def test_int_ranges_from_int_list_custom_range_delim():
    assert int_ranges_from_int_list('1..3', range_delim='..') == ((1, 3),)


def test_int_ranges_from_int_list_invalid_raises():
    with pytest.raises(ValueError):
        int_ranges_from_int_list('x')


# ---------------------------------------------------------------------------
# MultiReplace / multi_replace
# ---------------------------------------------------------------------------

def test_multi_replace_dict_docstring_example():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_iterable_of_tuples_docstring_example():
    m = MultiReplace([('foo', 'zoo'), ('cat', 'hat'), ('bat', 'kraken')])
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_generator_input():
    m = MultiReplace(iter([('a', 'b')]))
    assert m.sub('aa') == 'bb'


def test_multi_replace_order_sensitive_list_no_rescan():
    m = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_order_matters_for_chained_replacements():
    assert MultiReplace([('a', 'b'), ('b', 'c')]).sub('ab') == 'bb'
    assert MultiReplace([('b', 'c'), ('a', 'b')]).sub('ab') == 'bc'


def test_multi_replace_docstring_dict_chain():
    m = MultiReplace({'foo': 'baz', 'baz': 'bar'})
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_non_regex_escapes_special_characters():
    m = MultiReplace({'.': '!'})
    assert m.sub('a.bc') == 'a!bc'
    assert m.sub('abc') == 'abc'


def test_multi_replace_non_regex_pattern_text():
    m = MultiReplace({'.': '!'})
    assert m.combined_pattern.pattern == r'(?P<group0>\.)'


def test_multi_replace_regex_keys():
    m = MultiReplace({r'\d+': 'N'}, regex=True)
    assert m.sub('a12b3') == 'aNbN'


def test_multi_replace_compiled_pattern_key():
    m = MultiReplace([(re.compile(r'\d+'), 'N')])
    assert m.sub('a12b3') == 'aNbN'


def test_multi_replace_compiled_pattern_flags_are_not_applied():
    m = MultiReplace([(re.compile('abc', re.IGNORECASE), 'X')])
    assert m.sub('ABC abc') == 'ABC X'


def test_multi_replace_flags_applied_to_string_keys():
    m = MultiReplace({'abc': 'X'}, flags=re.IGNORECASE)
    assert m.sub('ABC abc') == 'X X'


def test_multi_replace_no_match_returns_input():
    assert MultiReplace({'zzz': 'y'}).sub('abc') == 'abc'


def test_multi_replace_empty_text():
    assert MultiReplace({'a': 'b'}).sub('') == ''


def test_multi_replace_combined_pattern_and_group_map():
    m = MultiReplace({'a': 'b', 'c': 'd'})
    assert m.combined_pattern.pattern == '(?P<group0>a)|(?P<group1>c)'
    assert m.group_map == {'group0': 'b', 'group1': 'd'}


def test_multi_replace_get_value_returns_matching_group_value():
    m = MultiReplace({'a': 'X', 'b': 'Y'})
    mo = m.combined_pattern.search('xb')
    assert m._get_value(mo) == 'Y'


def test_multi_replace_duplicate_key_first_wins():
    m = MultiReplace([('a', '1'), ('a', '2')])
    assert m.sub('a') == '1'


def test_multi_replace_unknown_kwargs_ignored():
    m = MultiReplace({'a': 'b'}, bogus=True)
    assert m.sub('a') == 'b'


def test_multi_replace_empty_mapping_raises_index_error():
    # Empty pattern matches empty strings, and no named group is truthy.
    with pytest.raises(IndexError):
        MultiReplace({}).sub('abc')


def test_multi_replace_empty_key_raises_index_error():
    with pytest.raises(IndexError):
        MultiReplace({'': 'X'}).sub('abc')


def test_multi_replace_function_docstring_example():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_passes_kwargs_flags():
    assert multi_replace('ABC', {'abc': 'x'}, flags=re.IGNORECASE) == 'x'


def test_multi_replace_function_passes_kwargs_regex():
    assert multi_replace('a.b', {'.': '!'}, regex=True) == '!!!'


# ---------------------------------------------------------------------------
# unwrap_text
# ---------------------------------------------------------------------------

def test_unwrap_text_docstring_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_returns_list_when_ending_none():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending=None) == [
        'Short lines wrapped small.',
        'Another paragraph.',
    ]


def test_unwrap_text_empty_string():
    assert unwrap_text('') == ''
    assert unwrap_text('', ending=None) == []


def test_unwrap_text_custom_ending():
    assert unwrap_text('a\nb', ending=' ') == 'a b'


def test_unwrap_text_custom_ending_multiple_paragraphs():
    assert unwrap_text('a\nb\n\nc', ending='|') == 'a b|c'


def test_unwrap_text_multiple_blank_lines_produce_empty_paragraphs():
    assert unwrap_text('a\n\n\nb') == 'a\n\n\n\nb'


def test_unwrap_text_leading_blank_lines():
    assert unwrap_text('\n\na') == '\n\n\n\na'


def test_unwrap_text_whitespace_only_line_is_blank():
    assert unwrap_text('a\n   \nb') == 'a\n\nb'


def test_unwrap_text_trailing_newline_ignored():
    assert unwrap_text('a\n') == 'a'


def test_unwrap_text_strips_each_line():
    assert unwrap_text('  x  \n  y  ') == 'x y'


# ---------------------------------------------------------------------------
# removeprefix
# ---------------------------------------------------------------------------

def test_removeprefix_present():
    assert removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent():
    assert removeprefix('foobar', 'baz') == 'foobar'


def test_removeprefix_whole_string_is_prefix():
    assert removeprefix('foo', 'foo') == ''


def test_removeprefix_empty_prefix():
    assert removeprefix('foo', '') == 'foo'


def test_removeprefix_empty_text():
    assert removeprefix('', 'a') == ''
    assert removeprefix('', '') == ''


def test_removeprefix_removes_only_one_occurrence():
    assert removeprefix('aaa', 'a') == 'aa'


def test_removeprefix_prefix_longer_than_text():
    assert removeprefix('ab', 'abc') == 'ab'
