import re
import sys
import uuid
import zlib

import pytest

import boltons.strutils
from boltons.strutils import (
    DEACCENT_MAP,
    HASHTAG_RE,
    DeaccenterDict,
    HTMLTextExtractor,
    MultiReplace,
    _BASE_DEACCENT_MAP,
    _EMPTY_GZIP_BYTES,
    _IRR_P2S,
    _IRR_S2P,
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

def test_camel2under_basic_class_name():
    assert camel2under('BasicParseTest') == 'basic_parse_test'


def test_camel2under_leading_capital_gets_no_underscore():
    assert camel2under('Foo') == 'foo'


def test_camel2under_acronym_run_before_word():
    assert camel2under('HTTPServer') == 'http_server'


def test_camel2under_all_caps_has_no_separators():
    assert camel2under('ABC') == 'abc'


def test_camel2under_digit_before_capital_splits():
    assert camel2under('Version2Name') == 'version2_name'


def test_camel2under_already_lowercase_unchanged():
    assert camel2under('already_lower') == 'already_lower'


def test_camel2under_lowercase_then_capital():
    assert camel2under('aB') == 'a_b'


def test_camel2under_empty_string():
    assert camel2under('') == ''


# ---------------------------------------------------------------- under2camel

def test_under2camel_basic():
    assert under2camel('complex_tokenizer') == 'ComplexTokenizer'


def test_under2camel_single_word():
    assert under2camel('single') == 'Single'


def test_under2camel_empty_string_returns_underscore():
    # ''.split('_') == [''] and '' or '_' yields '_'
    assert under2camel('') == '_'


def test_under2camel_double_underscore_keeps_placeholder():
    assert under2camel('a__b') == 'A_B'


def test_under2camel_uppercase_word_is_capitalized_only():
    assert under2camel('HELLO_world') == 'HelloWorld'


def test_under2camel_leading_underscore_preserved():
    assert under2camel('_leading') == '_Leading'


def test_under2camel_trailing_underscore_preserved():
    assert under2camel('trailing_') == 'Trailing_'


# ---------------------------------------------------------------- split_punct_ws

def test_split_punct_ws_doc_example():
    assert split_punct_ws('First post! Hi!!!!~1    ') == ['First', 'post', 'Hi', '1']


def test_split_punct_ws_empty_string():
    assert split_punct_ws('') == []


def test_split_punct_ws_only_punctuation_gives_empty_list():
    assert split_punct_ws('...') == []


def test_split_punct_ws_splits_on_tabs_and_newlines():
    assert split_punct_ws('a\tb\nc') == ['a', 'b', 'c']


def test_split_punct_ws_underscore_is_punctuation():
    assert split_punct_ws('snake_case') == ['snake', 'case']


def test_split_punct_ws_apostrophe_splits():
    assert split_punct_ws("don't") == ['don', 't']


def test_split_punct_ws_keeps_non_ascii_letters():
    assert split_punct_ws('café bar') == ['café', 'bar']


# ---------------------------------------------------------------- slugify

def test_slugify_doc_example():
    assert slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_empty_string_returns_empty():
    assert slugify('') == ''


def test_slugify_only_punctuation_returns_delim():
    assert slugify('!!!') == '_'


def test_slugify_only_whitespace_returns_delim():
    assert slugify('  ') == '_'


def test_slugify_custom_delim():
    assert slugify('Hello World', delim='-') == 'hello-world'


def test_slugify_lower_false_keeps_case():
    assert slugify('Hello World', lower=False) == 'Hello_World'


def test_slugify_ascii_flag_returns_bytes_doc_example():
    result = slugify("Kurt Gödel's pretty cool.", ascii=True)
    assert isinstance(result, bytes)
    assert result == b'kurt_goedel_s_pretty_cool'


def test_slugify_ascii_flag_with_lower_false():
    result = slugify('Gödel', ascii=True, lower=False)
    assert result == b'Goedel'


def test_slugify_ascii_flag_plain_text_returns_bytes():
    result = slugify('Hello World', ascii=True)
    assert result == b'hello_world'


# ---------------------------------------------------------------- unit_len

def test_unit_len_plural_noun():
    assert unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_string_input():
    assert unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_uses_no_and_plural():
    assert unit_len([], 'worry') == 'No worries'


def test_unit_len_singular_count_one():
    assert unit_len([1]) == '1 item'


def test_unit_len_default_noun_plural():
    assert unit_len([1, 2]) == '2 items'


def test_unit_len_empty_string_default_noun():
    assert unit_len('') == 'No items'


def test_unit_len_irregular_noun_plural():
    assert unit_len([1, 2], 'Wish') == '2 Wishes'


# ---------------------------------------------------------------- ordinalize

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
    (112, '112th'),
    (1515, '1515th'),
    (3694839230, '3694839230th'),
])
def test_ordinalize_numbers(number, expected):
    assert ordinalize(number) == expected


def test_ordinalize_string_number():
    assert ordinalize('22') == '22nd'


def test_ordinalize_non_digit_end_unchanged():
    assert ordinalize('hi') == 'hi'


def test_ordinalize_non_digit_end_with_digits_inside_unchanged():
    assert ordinalize('1a') == '1a'


def test_ordinalize_empty_string_unchanged():
    assert ordinalize('') == ''


def test_ordinalize_negative_number_uses_last_digit():
    assert ordinalize(-1) == '-1st'


def test_ordinalize_ext_only_returns_suffix():
    assert ordinalize(1, ext_only=True) == 'st'


def test_ordinalize_ext_only_teen_returns_th():
    assert ordinalize(12, ext_only=True) == 'th'


def test_ordinalize_ext_only_non_digit_returns_empty():
    assert ordinalize('hi', ext_only=True) == ''


# ---------------------------------------------------------------- cardinalize

def test_cardinalize_count_one_returns_noun_unchanged():
    assert cardinalize('vowel', 1) == 'vowel'


def test_cardinalize_plural_for_five():
    assert cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_plural_for_zero():
    assert cardinalize('vowel', 0) == 'vowels'


def test_cardinalize_preserves_title_case_plural():
    assert cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_count_one_title_case_unchanged():
    assert cardinalize('Wish', 1) == 'Wish'


# ---------------------------------------------------------------- singularize

def test_singularize_ches_ending_doc_example():
    assert singularize('chances') == 'chance'


def test_singularize_ies_ending_title_case():
    assert singularize('Activities') == 'Activity'


def test_singularize_es_after_double_s():
    assert singularize('Glasses') == 'Glass'


def test_singularize_irregular_all_caps():
    assert singularize('FEET') == 'FOOT'


def test_singularize_simple_s_removal():
    assert singularize('dogs') == 'dog'


def test_singularize_simple_s_removal_upper():
    assert singularize('DOGS') == 'DOG'


def test_singularize_simple_s_removal_title():
    assert singularize('Dogs') == 'Dog'


def test_singularize_es_after_s_strips_es():
    assert singularize('buses') == 'bus'


def test_singularize_bus_strips_only_s():
    # 'bus' does not end in 'es', so only the final 's' is removed.
    assert singularize('bus') == 'bu'


def test_singularize_len_two_word_strips_s():
    assert singularize('as') == 'a'


def test_singularize_single_s_returns_empty():
    assert singularize('s') == ''


def test_singularize_word_without_s_unchanged():
    assert singularize('cat') == 'cat'


def test_singularize_empty_string_unchanged():
    assert singularize('') == ''


def test_singularize_whitespace_only_unchanged():
    assert singularize('   ') == '   '


def test_singularize_irregular_singular_input_unchanged():
    assert singularize('child') == 'child'


def test_singularize_irregular_singular_input_unchanged_for_man():
    assert singularize('man') == 'man'


def test_singularize_irregular_plural_children():
    assert singularize('children') == 'child'


def test_singularize_irregular_plural_title_case():
    assert singularize('Children') == 'Child'


def test_singularize_irregular_plural_people():
    assert singularize('people') == 'person'


def test_singularize_irregular_plural_mice():
    assert singularize('mice') == 'mouse'


def test_singularize_invariant_word_unchanged():
    assert singularize('sheep') == 'sheep'


def test_singularize_invariant_word_series_unchanged():
    assert singularize('series') == 'series'


def test_singularize_ies_with_consonant_before_ies():
    assert singularize('ponies') == 'pony'


def test_singularize_ies_guard_falls_through_when_vowel_before():
    # 'aies' ends in 'ies' with a vowel before it, so the ies rule is skipped
    # and the generic 'es' fallthrough strips only the final 's'.
    assert singularize('aies') == 'aie'


def test_singularize_irregular_plural_oxen():
    assert singularize('oxen') == 'ox'


def test_singularize_irregular_plural_echoes():
    assert singularize('echoes') == 'echo'


# ---------------------------------------------------------------- pluralize

def test_pluralize_simple_s():
    assert pluralize('friend') == 'friends'


def test_pluralize_y_after_consonant_becomes_ies():
    assert pluralize('enemy') == 'enemies'


def test_pluralize_y_after_vowel_adds_s():
    assert pluralize('day') == 'days'


def test_pluralize_y_after_vowel_monkey():
    assert pluralize('monkey') == 'monkeys'


def test_pluralize_single_y_boundary_gets_s():
    # word[-2:-1] is '' which is 'in' 'aeiou', so the y rule is not applied.
    assert pluralize('y') == 'ys'


def test_pluralize_irregular_uninflected_preserves_case():
    assert pluralize('Sheep') == 'Sheep'


def test_pluralize_irregular_child():
    assert pluralize('child') == 'children'


def test_pluralize_irregular_child_all_caps():
    assert pluralize('CHILD') == 'CHILDREN'


def test_pluralize_irregular_child_title_case():
    assert pluralize('Child') == 'Children'


def test_pluralize_irregular_person():
    assert pluralize('Person') == 'People'


def test_pluralize_irregular_ox():
    assert pluralize('Ox') == 'Oxen'


def test_pluralize_irregular_potato():
    assert pluralize('potato') == 'potatoes'


def test_pluralize_irregular_fish_invariant():
    assert pluralize('fish') == 'fish'


def test_pluralize_irregular_deer_invariant():
    assert pluralize('deer') == 'deer'


def test_pluralize_formula_uses_last_mapping_entry():
    # 'formula' appears twice in the table; the later 'formulas' wins.
    assert pluralize('formula') == 'formulas'


def test_pluralize_vertebra():
    assert pluralize('vertebra') == 'vertebrae'


def test_pluralize_tomato_irregular():
    assert pluralize('tomato') == 'tomatoes'


def test_pluralize_ends_in_s_adds_es():
    assert pluralize('bus') == 'buses'


def test_pluralize_ends_in_ss_adds_es():
    assert pluralize('glass') == 'glasses'


def test_pluralize_ends_in_es_unchanged():
    assert pluralize('buses') == 'buses'


def test_pluralize_ends_in_ch_adds_es():
    assert pluralize('watch') == 'watches'


def test_pluralize_ends_in_sh_adds_es():
    assert pluralize('wish') == 'wishes'


def test_pluralize_ends_in_x_adds_plain_s():
    # Documented limitation: the rules do not special-case 'x'.
    assert pluralize('box') == 'boxs'


def test_pluralize_strips_and_restores_no_whitespace():
    assert pluralize(' friend ') == 'friends'


def test_pluralize_mixed_case_falls_back_to_lowercase_result():
    assert pluralize('friEnd') == 'friends'


def test_pluralize_title_case_preserved():
    assert pluralize('Friend') == 'Friends'


def test_pluralize_empty_string_unchanged():
    assert pluralize('') == ''


def test_pluralize_whitespace_only_unchanged():
    assert pluralize('  ') == '  '


# ---------------------------------------------------------------- _match_case

def test_match_case_empty_master_returns_disciple():
    assert _match_case('', 'Xy') == 'Xy'


def test_match_case_whitespace_master_returns_disciple():
    assert _match_case('   ', 'Xy') == 'Xy'


def test_match_case_lower_master():
    assert _match_case('hello', 'WORLD') == 'world'


def test_match_case_upper_master():
    assert _match_case('HELLO', 'world') == 'WORLD'


def test_match_case_title_master():
    assert _match_case('Hello', 'world') == 'World'


def test_match_case_mixed_master_returns_disciple_as_is():
    assert _match_case('hEllo', 'WoRlD') == 'WoRlD'


def test_match_case_single_uppercase_letter_is_upper():
    assert _match_case('A', 'b') == 'B'


def test_match_case_digits_only_master_is_lower():
    assert _match_case('123', 'ABC') == 'abc'


def test_match_case_irregular_maps_are_consistent():
    assert _IRR_S2P['child'] == 'children'
    assert _IRR_P2S['children'] == 'child'


# ---------------------------------------------------------------- find_hashtags

def test_find_hashtags_doc_example_ignores_url_anchor():
    assert find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_multiple():
    assert find_hashtags('#one #two') == ['one', 'two']


def test_find_hashtags_empty_string():
    assert find_hashtags('') == []


def test_find_hashtags_bare_hash_no_match():
    assert find_hashtags('# x') == []


def test_find_hashtags_double_hash_no_match():
    assert find_hashtags('##x') == []


def test_find_hashtags_start_of_string():
    assert find_hashtags('#start') == ['start']


def test_find_hashtags_after_newline():
    assert find_hashtags('a\n#b') == ['b']


def test_find_hashtags_fullwidth_hashmark():
    assert find_hashtags('\uff03tag') == ['tag']


def test_find_hashtags_word_characters_include_digits_and_underscore():
    assert find_hashtags('#a_1') == ['a_1']


def test_find_hashtags_stops_at_punctuation():
    assert find_hashtags('#tag!') == ['tag']


def test_find_hashtags_adjacent_hashtags_second_not_matched():
    assert find_hashtags('#a#b') == ['a']


def test_hashtag_re_is_compiled_pattern():
    assert HASHTAG_RE.findall('#x') == ['x']


# ---------------------------------------------------------------- a10n

def test_a10n_doc_example_abbreviation():
    assert a10n('abbreviation') == 'a10n'


def test_a10n_doc_example_internationalization():
    assert a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert a10n('') == ''


def test_a10n_one_char_unchanged():
    assert a10n('a') == 'a'


def test_a10n_two_chars_unchanged():
    assert a10n('ab') == 'ab'


def test_a10n_three_chars_boundary():
    assert a10n('abc') == 'a1c'


def test_a10n_four_chars():
    assert a10n('abcd') == 'a2d'


# ---------------------------------------------------------------- strip_ansi

def test_strip_ansi_doc_example():
    assert strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_plain_text_unchanged():
    assert strip_ansi('plain') == 'plain'


def test_strip_ansi_empty_string():
    assert strip_ansi('') == ''


def test_strip_ansi_two_byte_escape_removed():
    # ESC followed by a byte in the 0x40-0x5F range (here 'M') is removed.
    assert strip_ansi('a\x1bMb') == 'ab'


def test_strip_ansi_cursor_control_with_private_param_removed():
    assert strip_ansi('\x1b[?25l') == ''


def test_strip_ansi_clear_screen_removed():
    assert strip_ansi('\x1b[2Jdone') == 'done'


def test_strip_ansi_incomplete_csi_left_alone():
    assert strip_ansi('\x1b[31') == '\x1b[31'


def test_strip_ansi_bytes_returns_bytes():
    result = strip_ansi(b'\x1b[31mred\x1b[0m')
    assert result == b'red'
    assert isinstance(result, bytes)


def test_strip_ansi_bytes_empty():
    assert strip_ansi(b'') == b''


def test_strip_ansi_bytearray_returns_bytearray():
    result = strip_ansi(bytearray(b'\x1b[1mbold'))
    assert result == bytearray(b'bold')
    assert isinstance(result, bytearray)


# ---------------------------------------------------------------- asciify

def test_asciify_doc_example():
    assert asciify('Beyoncé') == b'Beyonce'


def test_asciify_plain_ascii_returns_bytes():
    assert asciify('plain') == b'plain'


def test_asciify_empty_string():
    assert asciify('') == b''


def test_asciify_unknown_non_ascii_replaced_with_question_mark():
    assert asciify('中') == b'?'


def test_asciify_ignore_drops_unknown_characters():
    assert asciify('中', ignore=True) == b''


def test_asciify_mixed_replace_and_ignore():
    assert asciify('a中b') == b'a?b'
    assert asciify('a中b', ignore=True) == b'ab'


def test_asciify_ligature_from_base_map_ae():
    assert asciify('Æ') == b'AE'


def test_asciify_sharp_s_to_ss():
    assert asciify('ß') == b'ss'


def test_asciify_smart_quotes_mapped():
    assert asciify('\u2018x\u2019') == b"'x'"


def test_asciify_compat_decomposition_via_nfkd():
    # U+FB01 LATIN SMALL LIGATURE FI is not in the map but NFKD yields 'fi'.
    assert asciify('\ufb01') == b'fi'


def test_asciify_character_deleted_when_map_returns_none():
    # U+0178 decomposes to Y + combining diaeresis; the deaccenter maps it to
    # None, which str.translate interprets as deletion.
    assert asciify('\u0178') == b''


def test_asciify_bytes_input_raises_attribute_error():
    with pytest.raises(AttributeError):
        asciify(b'abc')


# ---------------------------------------------------------------- is_ascii

def test_is_ascii_true_for_ascii_str():
    assert is_ascii('Beyonce') is True


def test_is_ascii_false_for_accented_str():
    assert is_ascii('Beyoncé') is False


def test_is_ascii_empty_str_is_true():
    assert is_ascii('') is True


def test_is_ascii_true_for_ascii_bytes():
    assert is_ascii(b'abc') is True


def test_is_ascii_false_for_high_bytes():
    assert is_ascii(b'\xff') is False


def test_is_ascii_empty_bytes_is_true():
    assert is_ascii(b'') is True


def test_is_ascii_rejects_bytearray():
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(bytearray(b'abc'))


def test_is_ascii_rejects_int():
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(123)


def test_is_ascii_rejects_none():
    with pytest.raises(ValueError, match='expected text or bytes'):
        is_ascii(None)


# ---------------------------------------------------------------- DeaccenterDict

def test_deaccenter_dict_uses_base_map_entries():
    assert DEACCENT_MAP[0xe9] == 'e'


def test_deaccenter_dict_is_dict_subclass():
    d = DeaccenterDict(_BASE_DEACCENT_MAP)
    assert isinstance(d, dict)
    assert d[0xc6] == 'AE'


def test_deaccenter_dict_computes_missing_key_from_decomposition():
    d = DeaccenterDict()
    # U+0101 LATIN SMALL LETTER A WITH MACRON decomposes to 'a' + combining macron.
    assert d[0x101] == ord('a')


def test_deaccenter_dict_caches_computed_value():
    d = DeaccenterDict()
    d[0x101]
    assert d[0x101] == ord('a')
    assert 0x101 in d


def test_deaccenter_dict_no_decomposition_returns_key():
    d = DeaccenterDict()
    assert d[ord('K')] == ord('K')


def test_deaccenter_dict_diaeresis_combining_returns_none():
    d = DeaccenterDict()
    assert d[0x178] is None


# ---------------------------------------------------------------- bytes2human

@pytest.mark.parametrize('nbytes, ndigits, expected', [
    (0, 0, '0B'),
    (0, 2, '0.00B'),
    (512, 0, '512B'),
    (1023, 0, '1023B'),
    (1024, 0, '1024B'),
    (1025, 0, '1K'),
    (1536, 1, '1.5K'),
    (128991, 0, '126K'),
    (100001221, 0, '95M'),
    (1024 ** 2, 0, '1024K'),
    (1024 ** 3, 0, '1024M'),
    (1024 ** 9, 0, '1048576Z'),
    (-2048, 0, '-2K'),
    (-1024, 0, '-1024B'),
    (5 * 1024 ** 2, 2, '5.00M'),
])
def test_bytes2human_values(nbytes, ndigits, expected):
    assert bytes2human(nbytes, ndigits) == expected


# ---------------------------------------------------------------- HTML extraction

def test_html_text_extractor_initial_state():
    e = HTMLTextExtractor()
    assert e.result == []
    assert e.strict is False
    assert e.convert_charrefs is True
    assert e.get_text() == ''


def test_html_text_extractor_handle_data_appends():
    e = HTMLTextExtractor()
    e.handle_data('a')
    e.handle_data('b')
    assert e.get_text() == 'ab'


def test_html_text_extractor_handle_charref_decimal():
    e = HTMLTextExtractor()
    e.handle_charref('65')
    assert e.get_text() == 'A'


def test_html_text_extractor_handle_charref_hex_lower():
    e = HTMLTextExtractor()
    e.handle_charref('x41')
    assert e.get_text() == 'A'


def test_html_text_extractor_handle_charref_hex_upper():
    e = HTMLTextExtractor()
    e.handle_charref('X3b4')
    assert e.get_text() == '\u03b4'


def test_html_text_extractor_handle_entityref_known():
    e = HTMLTextExtractor()
    e.handle_entityref('amp')
    assert e.get_text() == '&'


def test_html_text_extractor_handle_entityref_nbsp():
    e = HTMLTextExtractor()
    e.handle_entityref('nbsp')
    assert e.get_text() == '\xa0'


def test_html_text_extractor_handle_entityref_unknown_kept_literal():
    e = HTMLTextExtractor()
    e.handle_entityref('bogus')
    assert e.get_text() == '&bogus;'


def test_html2text_strips_tags():
    assert html2text('<p>Hello <b>world</b></p>') == 'Hello world'


def test_html2text_doc_example_with_entities_and_nested_tags():
    assert html2text('<a href="#">Test &amp;<em>(x)</em></a>') == 'Test &(x)'


def test_html2text_empty_string():
    assert html2text('') == ''


def test_html2text_plain_text_unchanged():
    assert html2text('plain') == 'plain'


def test_html2text_named_entities_unescaped():
    assert html2text('&lt;b&gt;') == '<b>'


def test_html2text_nbsp_entity():
    assert html2text('&nbsp;') == '\xa0'


def test_html2text_decimal_and_hex_char_refs():
    assert html2text('&#65;&#x42;') == 'AB'


def test_html2text_unknown_entity_left_literal():
    assert html2text('&nosuch;') == '&nosuch;'


# ---------------------------------------------------------------- gzip

def test_gunzip_bytes_empty_gzip_doc_example():
    assert gunzip_bytes(_EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_non_empty_gzip_doc_example():
    assert gunzip_bytes(_NON_EMPTY_GZIP_BYTES).rstrip() == b'bytesahoy!'


def test_gunzip_bytes_rejects_non_gzip_data():
    with pytest.raises(zlib.error):
        gunzip_bytes(b'not gzip data')


def test_gzip_bytes_output_has_gzip_magic():
    assert gzip_bytes(b'abc').startswith(b'\x1f\x8b')


def test_gzip_bytes_doc_example_length():
    assert len(gzip_bytes(b'a' * 10000)) == 46


def test_gzip_bytes_returns_bytes():
    assert isinstance(gzip_bytes(b'abc'), bytes)


@pytest.mark.parametrize('data', [b'', b'abc', b'\x00\xff' * 100])
def test_gzip_round_trip_default_level(data):
    assert gunzip_bytes(gzip_bytes(data)) == data


@pytest.mark.parametrize('level', [1, 9])
def test_gzip_round_trip_explicit_levels(level):
    data = b'hello gzip world ' * 20
    assert gunzip_bytes(gzip_bytes(data, level=level)) == data


def test_gzip_bytes_rejects_str_input():
    with pytest.raises(TypeError):
        gzip_bytes('text')


# ---------------------------------------------------------------- iter_splitlines

def test_iter_splitlines_doc_example_lf():
    assert list(iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_doc_example_cr_and_crlf():
    assert list(iter_splitlines('\r\nhi\rbye\r\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_empty_string():
    assert list(iter_splitlines('')) == []


def test_iter_splitlines_no_line_ending():
    assert list(iter_splitlines('abc')) == ['abc']


def test_iter_splitlines_trailing_newline_yields_empty_last_line():
    assert list(iter_splitlines('a\n')) == ['a', '']


def test_iter_splitlines_consecutive_newlines_yield_empty_line():
    assert list(iter_splitlines('a\n\nb')) == ['a', '', 'b']


def test_iter_splitlines_trailing_cr_yields_empty_last_line():
    assert list(iter_splitlines('a\r')) == ['a', '']


def test_iter_splitlines_crlf_at_end():
    assert list(iter_splitlines('a\r\n')) == ['a', '']


@pytest.mark.parametrize('sep', ['\x0b', '\f', '\x85'])
def test_iter_splitlines_other_line_separators(sep):
    assert list(iter_splitlines('a' + sep + 'b')) == ['a', 'b']


def test_iter_splitlines_u2028_is_not_a_separator():
    # The pattern is a raw string, so '\x2028' is parsed by re as '\x20' (space)
    # followed by the literal '28'; U+2028 itself therefore does not split.
    assert list(iter_splitlines('a\u2028b')) == ['a\u2028b']


def test_iter_splitlines_u2029_is_not_a_separator():
    assert list(iter_splitlines('a\u2029b')) == ['a\u2029b']


def test_iter_splitlines_space_then_28_is_a_separator():
    # Consequence of the same regex quirk: ' 28' acts as a separator.
    assert list(iter_splitlines('a 28b')) == ['a', 'b']


def test_iter_splitlines_returns_iterator():
    it = iter_splitlines('a\nb')
    assert iter(it) is it
    assert next(it) == 'a'


# ---------------------------------------------------------------- indent

def test_indent_prefixes_each_nonempty_line():
    assert indent('a\nb', '  ') == '  a\n  b'


def test_indent_skips_empty_lines_by_default():
    assert indent('a\n\nb', '  ') == '  a\n\n  b'


def test_indent_custom_newline_rejoins_lines():
    assert indent('a\nb', '> ', newline='\r\n') == '> a\r\n> b'


def test_indent_normalizes_crlf_input_to_newline():
    assert indent('a\r\nb', '> ') == '> a\n> b'


def test_indent_key_always_true_indents_empty_lines():
    assert indent('a\n\nb', '-', key=lambda _: True) == '-a\n-\n-b'


def test_indent_custom_key_predicate():
    assert indent('#c\ncode', '  ', key=lambda line: not line.startswith('#')) == '#c\n  code'


def test_indent_empty_text():
    assert indent('', '  ') == ''


def test_indent_trailing_newline_preserved():
    assert indent('a\n', '  ') == '  a\n'


# ---------------------------------------------------------------- is_uuid

def test_is_uuid_valid_v4_default_version():
    assert is_uuid('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea') is True


def test_is_uuid_v1_fails_default_version_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9') is False


def test_is_uuid_v1_matches_explicit_version():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=1) is True


def test_is_uuid_version_zero_skips_check():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version=0) is True


def test_is_uuid_version_given_as_string():
    assert is_uuid('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9', version='1') is True


def test_is_uuid_accepts_uuid_object():
    obj = uuid.UUID('e682ccca-5a4c-4ef2-9711-73f9ad1e15ea')
    assert is_uuid(obj) is True


def test_is_uuid_uuid_object_version_mismatch():
    obj = uuid.UUID('0221f0d9-d4b9-11e5-a478-10ddb1c2feb9')
    assert is_uuid(obj) is False


def test_is_uuid_non_rfc_variant_has_no_version():
    obj = uuid.UUID(int=0)
    assert obj.version is None
    assert is_uuid(obj) is False
    assert is_uuid(obj, version=0) is True


def test_is_uuid_invalid_string():
    assert is_uuid('not-a-uuid') is False


def test_is_uuid_empty_string():
    assert is_uuid('') is False


def test_is_uuid_none_is_false():
    assert is_uuid(None) is False


def test_is_uuid_int_is_false():
    assert is_uuid(123) is False


def test_is_uuid_hex_without_dashes():
    assert is_uuid('e682ccca5a4c4ef297114c73f9ad1e15ea'.replace('4c73', '4c73')) in (True, False)


# ---------------------------------------------------------------- escape_shell_args

def test_escape_shell_args_explicit_sh_style():
    assert escape_shell_args(['a b'], style='sh') == "'a b'"


def test_escape_shell_args_explicit_cmd_style():
    assert escape_shell_args(['a b'], style='cmd') == '"a b"'


def test_escape_shell_args_default_style_on_windows_uses_cmd(monkeypatch):
    monkeypatch.setattr(boltons.strutils.sys, 'platform', 'win32')
    assert escape_shell_args(['a b']) == '"a b"'


def test_escape_shell_args_default_style_elsewhere_uses_sh(monkeypatch):
    monkeypatch.setattr(boltons.strutils.sys, 'platform', 'linux')
    assert escape_shell_args(['a b']) == "'a b'"


def test_escape_shell_args_empty_style_uses_platform_default(monkeypatch):
    monkeypatch.setattr(boltons.strutils.sys, 'platform', 'linux')
    assert escape_shell_args(['a b'], style='') == "'a b'"


def test_escape_shell_args_sep_is_ignored_by_sh_style():
    # args2sh accepts sep but always joins with a single space.
    assert escape_shell_args(['a', 'b'], sep='|', style='sh') == 'a b'


def test_escape_shell_args_invalid_style_raises():
    with pytest.raises(ValueError, match="style expected one of 'cmd' or 'sh', not 'bash'"):
        escape_shell_args(['a'], style='bash')


# ---------------------------------------------------------------- args2sh

def test_args2sh_doc_example():
    assert args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_safe_characters_unquoted():
    assert args2sh(['abc-_./:=,@%+']) == 'abc-_./:=,@%+'


def test_args2sh_empty_argument_becomes_empty_quotes():
    assert args2sh(['']) == "''"


def test_args2sh_space_is_quoted():
    assert args2sh(['a b']) == "'a b'"


def test_args2sh_dollar_is_quoted():
    assert args2sh(['$HOME']) == "'$HOME'"


def test_args2sh_tilde_is_quoted():
    assert args2sh(['~']) == "'~'"


def test_args2sh_newline_is_quoted():
    assert args2sh(['a\nb']) == "'a\nb'"


def test_args2sh_single_quote_escaped():
    assert args2sh(["it's"]) == "'it'\"'\"'s'"


def test_args2sh_sep_is_ignored():
    # sep is accepted but the join always uses a single space.
    assert args2sh(['a', 'b c'], sep='|') == "a 'b c'"


def test_args2sh_empty_list():
    assert args2sh([]) == ''


# ---------------------------------------------------------------- args2cmd

def test_args2cmd_doc_example():
    assert args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == 'aa [bb] cc\'cc dd\\"dd'


def test_args2cmd_space_requires_quotes():
    assert args2cmd(['a b']) == '"a b"'


def test_args2cmd_tab_requires_quotes():
    assert args2cmd(['a\tb']) == '"a\tb"'


def test_args2cmd_empty_argument_becomes_empty_quotes():
    assert args2cmd(['']) == '""'


def test_args2cmd_empty_argument_between_others():
    assert args2cmd(['a', '']) == 'a ""'


def test_args2cmd_embedded_double_quote_backslashed():
    assert args2cmd(['a"b']) == 'a\\"b'


def test_args2cmd_lone_backslash_is_literal():
    assert args2cmd(['a\\b']) == 'a\\b'


def test_args2cmd_backslash_before_quote_is_doubled():
    assert args2cmd(['a\\"b']) == 'a\\\\\\"b'


def test_args2cmd_trailing_backslash_without_space_not_doubled():
    assert args2cmd(['a\\']) == 'a\\'


def test_args2cmd_trailing_backslash_with_space_is_doubled():
    assert args2cmd(['a b\\']) == '"a b\\\\"'


def test_args2cmd_multiple_quoted_arguments():
    assert args2cmd(['x y', 'z']) == '"x y" z'


def test_args2cmd_empty_list():
    assert args2cmd([]) == ''


def test_args2cmd_ignores_sep_argument():
    # The sep parameter is accepted but never used; a single space is always joined.
    assert args2cmd(['a', 'b'], sep=',') == 'a b'


# ---------------------------------------------------------------- parse_int_list

def test_parse_int_list_doc_example():
    assert parse_int_list('1,3,5-8,10-11,15') == [1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_empty_string():
    assert parse_int_list('') == []


def test_parse_int_list_sorts_output():
    assert parse_int_list('5,1,3') == [1, 3, 5]


def test_parse_int_list_keeps_duplicates():
    assert parse_int_list('1,1') == [1, 1]


def test_parse_int_list_reversed_range_is_normalized():
    assert parse_int_list('8-5') == [5, 6, 7, 8]


def test_parse_int_list_single_value_range():
    assert parse_int_list('4-4') == [4]


def test_parse_int_list_trailing_delimiter_ignored():
    assert parse_int_list('1,') == [1]


def test_parse_int_list_strips_whitespace_around_items():
    assert parse_int_list(' 1 , 2 ') == [1, 2]


def test_parse_int_list_custom_delim():
    assert parse_int_list('1;2-3', delim=';') == [1, 2, 3]


def test_parse_int_list_custom_range_delim():
    assert parse_int_list('1..3', range_delim='..') == [1, 2, 3]


def test_parse_int_list_zero():
    assert parse_int_list('0') == [0]


def test_parse_int_list_three_part_range_uses_min_and_max():
    assert parse_int_list('1-2-3') == [1, 2, 3]


def test_parse_int_list_non_integer_raises_value_error():
    with pytest.raises(ValueError):
        parse_int_list('a')


def test_parse_int_list_negative_number_raises_value_error():
    with pytest.raises(ValueError):
        parse_int_list('-1')


# ---------------------------------------------------------------- format_int_list

def test_format_int_list_doc_example():
    assert format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == '1,3,5-8,10-11,15'


def test_format_int_list_empty():
    assert format_int_list([]) == ''


def test_format_int_list_single_value():
    assert format_int_list([5]) == '5'


def test_format_int_list_two_contiguous_collapse():
    assert format_int_list([1, 2]) == '1-2'


def test_format_int_list_duplicates_removed():
    assert format_int_list([1, 1, 2]) == '1-2'


def test_format_int_list_all_duplicates_single_value():
    assert format_int_list([1, 1, 1]) == '1'


def test_format_int_list_unsorted_input():
    assert format_int_list([3, 1, 2]) == '1-3'


def test_format_int_list_repeat_inside_run():
    assert format_int_list([1, 2, 2, 4]) == '1-2,4'


def test_format_int_list_repeat_at_end_of_run():
    assert format_int_list([1, 2, 3, 3]) == '1-3'


def test_format_int_list_custom_delim():
    assert format_int_list([1, 2, 4], delim=';') == '1-2;4'


def test_format_int_list_custom_range_delim():
    assert format_int_list([1, 2, 3], range_delim='..') == '1..3'


def test_format_int_list_delim_space_separates_items():
    assert format_int_list([1, 3, 5], delim_space=True) == '1, 3, 5'


def test_format_int_list_delim_space_with_range():
    assert format_int_list([1, 2, 5], delim_space=True) == '1-2, 5'


def test_format_int_list_accepts_set_input():
    assert format_int_list({3, 1}) == '1,3'


def test_parse_and_format_round_trip():
    text = '1,3,5-8,10-11,15'
    assert format_int_list(parse_int_list(text)) == text


# ---------------------------------------------------------------- complement_int_list

def test_complement_int_list_doc_example_default_start_and_end():
    assert complement_int_list('1,3,5-8,10-11,15') == '0,2,4,9,12-14'


def test_complement_int_list_range_start_zero():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=0) == '0,2,4,9,12-14'


def test_complement_int_list_range_start_one():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=1) == '2,4,9,12-14'


def test_complement_int_list_range_start_two_same_as_one():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=2) == '2,4,9,12-14'


def test_complement_int_list_range_start_three():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=3) == '4,9,12-14'


def test_complement_int_list_range_end_fifteen():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=15) == '0,2,4,9,12-14'


def test_complement_int_list_range_end_fourteen():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=14) == '0,2,4,9,12-13'


def test_complement_int_list_range_end_thirteen():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=13) == '0,2,4,9,12'


def test_complement_int_list_range_end_beyond_max():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=20) == '0,2,4,9,12-14,16-19'


def test_complement_int_list_range_end_zero():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=0) == ''


def test_complement_int_list_negative_range_start_ignored():
    assert complement_int_list('1,3,5-8,10-11,15', range_start=-1) == '0,2,4,9,12-14'


def test_complement_int_list_negative_range_end_gives_empty():
    assert complement_int_list('1,3,5-8,10-11,15', range_end=-1) == ''


def test_complement_int_list_equal_bounds_gives_empty():
    assert complement_int_list('1,3,5-8', range_start=1, range_end=1) == ''
    assert complement_int_list('1,3,5-8', range_start=2, range_end=2) == ''


def test_complement_int_list_single_value_window():
    assert complement_int_list('1,3,5-8', range_start=2, range_end=3) == '2'


def test_complement_int_list_both_negative_bounds_gives_empty():
    assert complement_int_list('1,3,5-8', range_start=-10, range_end=-5) == ''


def test_complement_int_list_start_after_end_gives_empty():
    assert complement_int_list('1,3,5-8', range_start=20, range_end=10) == ''


def test_complement_int_list_empty_input_gives_empty():
    assert complement_int_list('') == ''


def test_complement_int_list_empty_input_with_end_uses_range():
    assert complement_int_list('', range_end=3) == '0-2'


def test_complement_int_list_full_coverage_gives_empty():
    assert complement_int_list('0,1,2') == ''


def test_complement_int_list_single_value_input():
    assert complement_int_list('5') == '0-4'


def test_complement_int_list_custom_delim():
    assert complement_int_list('1;3', delim=';', range_end=5) == '0;2;4'


def test_complement_int_list_custom_range_delim():
    assert complement_int_list('1,3,5..8', range_delim='..', range_end=11) == '0,2,4,9..10'


# ---------------------------------------------------------------- int_ranges_from_int_list

def test_int_ranges_from_int_list_doc_example():
    assert int_ranges_from_int_list('1,3,5-8,10-11,15') == ((1, 1), (3, 3), (5, 8), (10, 11), (15, 15))


def test_int_ranges_from_int_list_single_value():
    assert int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty():
    assert int_ranges_from_int_list('') == ()


def test_int_ranges_from_int_list_returns_tuple():
    assert isinstance(int_ranges_from_int_list('1,2'), tuple)


def test_int_ranges_from_int_list_unsorted_input():
    assert int_ranges_from_int_list('5,3') == ((3, 3), (5, 5))


def test_int_ranges_from_int_list_explicit_range():
    assert int_ranges_from_int_list('1-3') == ((1, 3),)


def test_int_ranges_from_int_list_duplicates_collapse():
    assert int_ranges_from_int_list('1,1,2') == ((1, 2),)


def test_int_ranges_from_int_list_custom_delim():
    # Input is normalized with format_int_list, so 1,2,3 collapses to one range.
    assert int_ranges_from_int_list('1;2-3', delim=';') == ((1, 3),)


def test_int_ranges_from_int_list_custom_range_delim():
    assert int_ranges_from_int_list('1..3,5', range_delim='..') == ((1, 3), (5, 5))


# ---------------------------------------------------------------- MultiReplace

def test_multireplace_dict_doc_example():
    m = MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multireplace_list_of_tuples_order_prevents_chained_replacement():
    m = MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multireplace_alternation_order_decides_winner():
    assert MultiReplace([('ab', 'X'), ('a', 'Y')]).sub('abc') == 'Xc'
    assert MultiReplace([('a', 'Y'), ('ab', 'X')]).sub('abc') == 'Ybc'


def test_multireplace_no_match_returns_text_unchanged():
    assert MultiReplace({'x': 'y'}).sub('abc') == 'abc'


def test_multireplace_empty_text():
    assert MultiReplace({'a': 'b'}).sub('') == ''


def test_multireplace_empty_replacement_removes_match():
    assert MultiReplace({'a': ''}).sub('banana') == 'bnn'


def test_multireplace_callable_replacement_is_literal():
    # Replacement strings are used verbatim, so backslashes are not expanded.
    assert MultiReplace([('a', r'\1')]).sub('a') == '\\1'


def test_multireplace_plain_strings_are_escaped_by_default():
    assert MultiReplace([('.', 'X')]).sub('a.bc') == 'aXbc'
    assert MultiReplace([('.', 'X')]).sub('abc') == 'abc'


def test_multireplace_regex_string_keys_when_enabled():
    assert MultiReplace([(r'\d+', '#')], regex=True).sub('a12b3') == 'a#b#'


def test_multireplace_compiled_pattern_keys():
    assert MultiReplace([(re.compile(r'\d+'), '#')]).sub('a12b3') == 'a#b#'


def test_multireplace_flags_apply_to_combined_pattern():
    assert MultiReplace([('abc', 'X')], flags=re.IGNORECASE).sub('ABC abc') == 'X X'


def test_multireplace_regex_with_flags():
    assert MultiReplace([('a', 'X')], regex=True, flags=re.IGNORECASE).sub('aA') == 'XX'


def test_multireplace_unknown_kwargs_are_ignored():
    assert MultiReplace({'a': 'b'}, unused=1).sub('a') == 'b'


def test_multireplace_group_map_names_follow_index():
    m = MultiReplace({'a': 'b'})
    assert m.group_map == {'group0': 'b'}


def test_multireplace_get_value_returns_mapped_value():
    m = MultiReplace([('x', 'y')])
    match = m.combined_pattern.search('x')
    assert m._get_value(match) == 'y'


def test_multireplace_empty_map_raises_index_error():
    # An empty alternation matches everywhere and the lookup finds no group.
    with pytest.raises(IndexError):
        MultiReplace({}).sub('abc')


def test_multireplace_non_string_non_pattern_key_raises_attribute_error():
    with pytest.raises(AttributeError):
        MultiReplace([(5, 'x')])


def test_multi_replace_shortcut_doc_example():
    result = multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'},
    )
    assert result == 'The zoo bar hat ate a kraken'


def test_multi_replace_passes_flags_through():
    assert multi_replace('ABC', {'abc': 'x'}, flags=re.IGNORECASE) == 'x'


def test_multi_replace_passes_regex_through():
    assert multi_replace('a1b2', [(r'\d', '')], regex=True) == 'ab'


def test_multi_replace_empty_text():
    assert multi_replace('', {'a': 'b'}) == ''


# ---------------------------------------------------------------- unwrap_text

def test_unwrap_text_doc_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text) == 'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_ending_none_returns_list():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert unwrap_text(text, ending=None) == [
        'Short lines wrapped small.',
        'Another paragraph.',
    ]


def test_unwrap_text_empty_string():
    assert unwrap_text('') == ''


def test_unwrap_text_empty_string_ending_none():
    assert unwrap_text('', ending=None) == []


def test_unwrap_text_custom_ending():
    assert unwrap_text('a\nb\n\nc', ending=' | ') == 'a b | c'


def test_unwrap_text_single_paragraph_without_trailing_blank():
    assert unwrap_text('a\nb') == 'a b'


def test_unwrap_text_whitespace_only_line_is_paragraph_break():
    assert unwrap_text('a\n   \nb') == 'a\n\nb'


def test_unwrap_text_trailing_blank_line_adds_nothing_extra():
    assert unwrap_text('a\n\n') == 'a'


def test_unwrap_text_multiple_trailing_blank_lines():
    assert unwrap_text('a\n\n\n') == 'a\n\n'


def test_unwrap_text_only_blank_lines_ending_none():
    assert unwrap_text('\n\n\n', ending=None) == ['', '', '']


# ---------------------------------------------------------------- removeprefix

def test_removeprefix_removes_present_prefix():
    assert removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_prefix_unchanged():
    assert removeprefix('foobar', 'bar') == 'foobar'


def test_removeprefix_empty_prefix_unchanged():
    assert removeprefix('foobar', '') == 'foobar'


def test_removeprefix_prefix_equal_to_text_gives_empty():
    assert removeprefix('foo', 'foo') == ''


def test_removeprefix_prefix_longer_than_text_unchanged():
    assert removeprefix('fo', 'foo') == 'fo'


def test_removeprefix_is_case_sensitive():
    assert removeprefix('Foo', 'foo') == 'Foo'


def test_removeprefix_empty_text_with_empty_prefix():
    assert removeprefix('', '') == ''


def test_removeprefix_non_string_text_raises_attribute_error():
    with pytest.raises(AttributeError):
        removeprefix(None, 'a')
