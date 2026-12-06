import re
import uuid
import zlib

import pytest

import boltons.strutils as strutils


# ---------------------------------------------------------------------------
# camel2under / under2camel
# ---------------------------------------------------------------------------

def test_camel2under_basic_class_name():
    assert strutils.camel2under('BasicParseTest') == 'basic_parse_test'


def test_camel2under_lower_camel_case():
    assert strutils.camel2under('camelCase') == 'camel_case'


def test_camel2under_acronym_followed_by_word():
    assert strutils.camel2under('HTTPServer') == 'http_server'


def test_camel2under_digit_before_capital():
    assert strutils.camel2under('Version2Final') == 'version2_final'


def test_camel2under_all_caps_has_no_underscores():
    assert strutils.camel2under('ABC') == 'abc'


def test_camel2under_already_snake_case_unchanged():
    assert strutils.camel2under('already_snake') == 'already_snake'


def test_camel2under_empty_string():
    assert strutils.camel2under('') == ''


def test_under2camel_doc_example():
    assert strutils.under2camel('complex_tokenizer') == 'ComplexTokenizer'


def test_under2camel_single_word_is_capitalized():
    assert strutils.under2camel('already') == 'Already'


def test_under2camel_lowercases_rest_of_each_word():
    assert strutils.under2camel('HELLO_world') == 'HelloWorld'


def test_under2camel_double_underscore_becomes_single_underscore():
    assert strutils.under2camel('a__b') == 'A_B'


def test_under2camel_leading_underscore_is_kept():
    assert strutils.under2camel('_private') == '_Private'


# ---------------------------------------------------------------------------
# split_punct_ws / slugify
# ---------------------------------------------------------------------------

def test_split_punct_ws_doc_example():
    assert strutils.split_punct_ws('First post! Hi!!!!~1    ') == [
        'First', 'post', 'Hi', '1']


def test_split_punct_ws_splits_on_hyphen_and_underscore():
    assert strutils.split_punct_ws('a-b_c') == ['a', 'b', 'c']


def test_split_punct_ws_splits_on_tabs_and_newlines():
    assert strutils.split_punct_ws('a\tb\nc') == ['a', 'b', 'c']


def test_split_punct_ws_only_punctuation_gives_empty_list():
    assert strutils.split_punct_ws('!!!') == []


def test_split_punct_ws_empty_string_gives_empty_list():
    assert strutils.split_punct_ws('') == []


def test_split_punct_ws_keeps_non_ascii_letters():
    assert strutils.split_punct_ws('Gödel, Kurt') == ['Gödel', 'Kurt']


def test_slugify_doc_example():
    assert strutils.slugify('First post! Hi!!!!~1    ') == 'first_post_hi_1'


def test_slugify_simple_words():
    assert strutils.slugify('Hello World') == 'hello_world'


def test_slugify_lower_false_keeps_case():
    assert strutils.slugify('Hello World', lower=False) == 'Hello_World'


def test_slugify_custom_delimiter():
    assert strutils.slugify('a b', delim='-') == 'a-b'


def test_slugify_empty_string_returns_empty_string():
    assert strutils.slugify('') == ''


def test_slugify_only_punctuation_returns_delimiter():
    assert strutils.slugify('!!!') == '_'


def test_slugify_only_whitespace_returns_delimiter():
    assert strutils.slugify('   ') == '_'


def test_slugify_ascii_flag_doc_example_returns_bytes():
    assert strutils.slugify("Kurt Gödel's pretty cool.", ascii=True) == \
        b'kurt_goedel_s_pretty_cool'


def test_slugify_non_ascii_kept_without_ascii_flag():
    assert strutils.slugify('Gödel') == 'gödel'


def test_slugify_ascii_flag_on_plain_text_returns_bytes():
    assert strutils.slugify('Hello', ascii=True) == b'hello'


def test_slugify_ascii_flag_deaccents_accented_words():
    assert strutils.slugify('Crème Brûlée', ascii=True) == b'creme_brulee'


# ---------------------------------------------------------------------------
# unit_len / cardinalize / pluralize / singularize / _match_case
# ---------------------------------------------------------------------------

def test_unit_len_doc_example_range():
    assert strutils.unit_len(range(10), 'number') == '10 numbers'


def test_unit_len_doc_example_string():
    assert strutils.unit_len('aeiou', 'vowel') == '5 vowels'


def test_unit_len_empty_uses_no_and_plural():
    assert strutils.unit_len([], 'worry') == 'No worries'


def test_unit_len_default_noun_singular_for_one():
    assert strutils.unit_len([1]) == '1 item'


def test_unit_len_default_noun_plural_for_two():
    assert strutils.unit_len([1, 2]) == '2 items'


def test_unit_len_default_noun_empty():
    assert strutils.unit_len([]) == 'No items'


def test_unit_len_preserves_case_of_noun():
    assert strutils.unit_len(['x', 'y'], 'Wish') == '2 Wishes'


def test_cardinalize_count_one_keeps_singular():
    assert strutils.cardinalize('vowel', 1) == 'vowel'


def test_cardinalize_count_many_pluralizes():
    assert strutils.cardinalize('vowel', 5) == 'vowels'


def test_cardinalize_count_zero_pluralizes():
    assert strutils.cardinalize('vowel', 0) == 'vowels'


def test_cardinalize_doc_example_preserves_case():
    assert strutils.cardinalize('Wish', 3) == 'Wishes'


def test_cardinalize_y_ending_uses_ies():
    assert strutils.cardinalize('enemy', 2) == 'enemies'


def test_pluralize_regular_word():
    assert strutils.pluralize('friend') == 'friends'


def test_pluralize_title_case_preserved():
    assert strutils.pluralize('Friend') == 'Friends'


def test_pluralize_upper_case_preserved():
    assert strutils.pluralize('FRIEND') == 'FRIENDS'


def test_pluralize_consonant_y_becomes_ies():
    assert strutils.pluralize('enemy') == 'enemies'


def test_pluralize_upper_consonant_y_becomes_ies():
    assert strutils.pluralize('ENEMY') == 'ENEMIES'


def test_pluralize_vowel_y_just_adds_s():
    assert strutils.pluralize('day') == 'days'


def test_pluralize_city_becomes_cities():
    assert strutils.pluralize('city') == 'cities'


def test_pluralize_sh_ending_adds_es():
    assert strutils.pluralize('wish') == 'wishes'


def test_pluralize_title_sh_ending_adds_es_title_case():
    assert strutils.pluralize('Wish') == 'Wishes'


def test_pluralize_dish_adds_es():
    assert strutils.pluralize('dish') == 'dishes'


def test_pluralize_church_should_add_es():
    # Intent: words ending in "ch" take "-es".
    assert strutils.pluralize('church') == 'churches'


def test_pluralize_match_should_add_es():
    assert strutils.pluralize('match') == 'matches'


def test_pluralize_glass_should_add_es():
    # Intent: sibilant endings (s, sh, ch) take "-es".
    assert strutils.pluralize('glass') == 'glasses'


def test_pluralize_irregular_child():
    assert strutils.pluralize('child') == 'children'


def test_pluralize_irregular_child_title_case():
    assert strutils.pluralize('Child') == 'Children'


def test_pluralize_irregular_person():
    assert strutils.pluralize('person') == 'people'


def test_pluralize_irregular_mouse():
    assert strutils.pluralize('mouse') == 'mice'


def test_pluralize_irregular_man():
    assert strutils.pluralize('man') == 'men'


def test_pluralize_already_plural_irregular_unchanged():
    assert strutils.pluralize('children') == 'children'


def test_pluralize_uncountable_sheep_unchanged():
    assert strutils.pluralize('sheep') == 'sheep'


def test_pluralize_uncountable_sheep_title_unchanged():
    assert strutils.pluralize('Sheep') == 'Sheep'


def test_pluralize_uncountable_fish_unchanged():
    assert strutils.pluralize('fish') == 'fish'


def test_pluralize_empty_string_returned_as_is():
    assert strutils.pluralize('') == ''


def test_pluralize_whitespace_only_returned_as_is():
    assert strutils.pluralize('  ') == '  '


def test_singularize_chances():
    assert strutils.singularize('chances') == 'chance'


def test_singularize_doc_activities_title_case():
    assert strutils.singularize('Activities') == 'Activity'


def test_singularize_doc_glasses_title_case():
    assert strutils.singularize('Glasses') == 'Glass'


def test_singularize_doc_feet_upper_case():
    assert strutils.singularize('FEET') == 'FOOT'


def test_singularize_simple_s_removed():
    assert strutils.singularize('dogs') == 'dog'


def test_singularize_toys():
    assert strutils.singularize('toys') == 'toy'


def test_singularize_ies_after_consonant_becomes_y():
    assert strutils.singularize('cities') == 'city'


def test_singularize_ies_after_consonant_title_case():
    assert strutils.singularize('Cities') == 'City'


def test_singularize_es_after_double_s():
    assert strutils.singularize('kisses') == 'kiss'


def test_singularize_two_letter_plural_drops_s():
    # Two-letter words drop the final "s" (documented in code comment).
    assert strutils.singularize('as') == 'a'


def test_singularize_wishes_should_become_wish():
    assert strutils.singularize('wishes') == 'wish'


def test_singularize_irregular_children():
    assert strutils.singularize('children') == 'child'


def test_singularize_irregular_children_title_case():
    assert strutils.singularize('Children') == 'Child'


def test_singularize_irregular_children_upper_case():
    assert strutils.singularize('CHILDREN') == 'CHILD'


def test_singularize_irregular_people():
    assert strutils.singularize('people') == 'person'


def test_singularize_irregular_mice():
    assert strutils.singularize('mice') == 'mouse'


def test_singularize_irregular_dice():
    assert strutils.singularize('dice') == 'die'


def test_singularize_singular_irregular_unchanged():
    assert strutils.singularize('child') == 'child'


def test_singularize_uncountable_sheep_unchanged():
    assert strutils.singularize('sheep') == 'sheep'


def test_singularize_word_without_s_unchanged():
    assert strutils.singularize('cat') == 'cat'


def test_singularize_word_without_s_keeps_case():
    assert strutils.singularize('Cat') == 'Cat'


def test_singularize_empty_string_returned_as_is():
    assert strutils.singularize('') == ''


def test_singularize_whitespace_only_returned_as_is():
    assert strutils.singularize('   ') == '   '


def test_match_case_empty_master_returns_disciple_unchanged():
    assert strutils._match_case('', 'Abc') == 'Abc'


def test_match_case_blank_master_returns_disciple_unchanged():
    assert strutils._match_case('   ', 'Abc') == 'Abc'


def test_match_case_lower_master_lowers_disciple():
    assert strutils._match_case('abc', 'XYZ') == 'xyz'


def test_match_case_upper_master_uppers_disciple():
    assert strutils._match_case('ABC', 'xyz') == 'XYZ'


def test_match_case_title_master_titles_disciple():
    assert strutils._match_case('Abc', 'xyz') == 'Xyz'


def test_match_case_mixed_master_returns_disciple_unchanged():
    assert strutils._match_case('aBc', 'xyz') == 'xyz'


# ---------------------------------------------------------------------------
# find_hashtags
# ---------------------------------------------------------------------------

def test_find_hashtags_doc_example_ignores_url_anchor():
    assert strutils.find_hashtags('#atag http://asite/#ananchor') == ['atag']


def test_find_hashtags_multiple_tags():
    assert strutils.find_hashtags('#a #b') == ['a', 'b']


def test_find_hashtags_no_tags_returns_empty_list():
    assert strutils.find_hashtags('no tags here') == []


def test_find_hashtags_empty_string_returns_empty_list():
    assert strutils.find_hashtags('') == []


def test_find_hashtags_hash_with_no_word_is_ignored():
    assert strutils.find_hashtags('# ') == []


def test_find_hashtags_tag_after_newline():
    assert strutils.find_hashtags('x\n#tag') == ['tag']


def test_find_hashtags_tag_followed_by_punctuation():
    assert strutils.find_hashtags('#tag, next') == ['tag']


def test_find_hashtags_underscore_is_word_character():
    assert strutils.find_hashtags('#foo_bar') == ['foo_bar']


def test_find_hashtags_hash_not_after_whitespace_is_ignored():
    assert strutils.find_hashtags('#hello#world') == ['hello']


def test_find_hashtags_full_width_hash():
    assert strutils.find_hashtags('\uff03tag') == ['tag']


def test_find_hashtags_unicode_tag_body():
    assert strutils.find_hashtags('can\'t get enough #肯德基 woo') == ['肯德基']


# ---------------------------------------------------------------------------
# a10n
# ---------------------------------------------------------------------------

def test_a10n_doc_abbreviation():
    assert strutils.a10n('abbreviation') == 'a10n'


def test_a10n_doc_internationalization():
    assert strutils.a10n('internationalization') == 'i18n'


def test_a10n_empty_string():
    assert strutils.a10n('') == ''


def test_a10n_two_chars_unchanged():
    assert strutils.a10n('ab') == 'ab'


def test_a10n_three_chars_gives_one_middle():
    assert strutils.a10n('abc') == 'a1c'


# ---------------------------------------------------------------------------
# strip_ansi
# ---------------------------------------------------------------------------

def test_strip_ansi_doc_example():
    assert strutils.strip_ansi('\x1b[0m\x1b[1;36mart\x1b[46;34m') == 'art'


def test_strip_ansi_plain_text_unchanged():
    assert strutils.strip_ansi('plain') == 'plain'


def test_strip_ansi_empty_str():
    assert strutils.strip_ansi('') == ''


def test_strip_ansi_color_wrapped_word():
    assert strutils.strip_ansi('\x1b[31mred\x1b[0m') == 'red'


def test_strip_ansi_cursor_control_sequences_removed():
    assert strutils.strip_ansi('a\x1b[2;3Hb') == 'ab'


def test_strip_ansi_two_byte_escape_removed():
    assert strutils.strip_ansi('hello\x1bMworld') == 'helloworld'


def test_strip_ansi_bytes_returns_bytes():
    assert strutils.strip_ansi(b'\x1b[31mred\x1b[0m') == b'red'


def test_strip_ansi_empty_bytes_returns_bytes():
    assert strutils.strip_ansi(b'') == b''


def test_strip_ansi_bytearray_returns_bytearray():
    result = strutils.strip_ansi(bytearray(b'\x1b[1mx'))
    assert result == bytearray(b'x')
    assert type(result) is bytearray


# ---------------------------------------------------------------------------
# asciify / is_ascii / DeaccenterDict / DEACCENT_MAP
# ---------------------------------------------------------------------------

def test_asciify_doc_example():
    assert strutils.asciify('Beyoncé') == b'Beyonce'


def test_asciify_ascii_str_returns_bytes():
    assert strutils.asciify('abc') == b'abc'


def test_asciify_empty_string_returns_empty_bytes():
    assert strutils.asciify('') == b''


def test_asciify_bytes_input_is_returned_as_bytes():
    assert strutils.asciify(b'abc') == b'abc'


def test_asciify_eszett_expands_to_ss():
    assert strutils.asciify('ß') == b'ss'


def test_asciify_ae_ligature_expands():
    assert strutils.asciify('Æ') == b'AE'


def test_asciify_umlaut_uses_base_map():
    assert strutils.asciify('ü') == b'ue'


def test_asciify_smart_quotes_mapped_to_ascii():
    assert strutils.asciify('\u201cquoted\u201d') == b'"quoted"'


def test_asciify_smart_single_quotes_mapped_to_ascii():
    assert strutils.asciify('\u2018x\u2019') == b"'x'"


def test_asciify_decomposable_accent_uses_base_letter():
    assert strutils.asciify('ñ') == b'n'


def test_asciify_diaeresis_without_base_entry_should_deaccent():
    # Intent: basic deaccenting of ï should produce 'i', not drop it.
    assert strutils.asciify('naïve') == b'naive'


def test_asciify_unmappable_char_replaced_by_question_mark():
    assert strutils.asciify('a中b') == b'a?b'


def test_asciify_ignore_drops_unmappable_char():
    assert strutils.asciify('a中b', ignore=True) == b'ab'


def test_is_ascii_doc_false_for_accented():
    assert strutils.is_ascii('Beyoncé') is False


def test_is_ascii_doc_true_for_plain():
    assert strutils.is_ascii('Beyonce') is True


def test_is_ascii_empty_str_is_true():
    assert strutils.is_ascii('') is True


def test_is_ascii_bytes_ascii_true():
    assert strutils.is_ascii(b'abc') is True


def test_is_ascii_bytes_non_ascii_false():
    assert strutils.is_ascii(b'\xff') is False


def test_is_ascii_utf8_bytes_false():
    assert strutils.is_ascii('é'.encode('utf-8')) is False


def test_is_ascii_int_raises_value_error():
    with pytest.raises(ValueError):
        strutils.is_ascii(123)


def test_is_ascii_none_raises_value_error():
    with pytest.raises(ValueError):
        strutils.is_ascii(None)


def test_deaccenter_dict_missing_decomposes_accent():
    d = strutils.DeaccenterDict()
    assert d[ord('é')] == ord('e')


def test_deaccenter_dict_missing_plain_char_maps_to_itself():
    d = strutils.DeaccenterDict()
    assert d[ord('A')] == ord('A')


def test_deaccenter_dict_caches_missing_lookup():
    d = strutils.DeaccenterDict()
    d[ord('ñ')]
    assert ord('ñ') in d
    assert d[ord('ñ')] == ord('n')


def test_deaccenter_dict_present_key_not_recomputed():
    d = strutils.DeaccenterDict({0xe9: 'X'})
    assert d[0xe9] == 'X'


def test_deaccent_map_is_deaccenter_dict():
    assert isinstance(strutils.DEACCENT_MAP, strutils.DeaccenterDict)


def test_deaccent_map_base_entry_is_string():
    assert strutils.DEACCENT_MAP[0xe9] == 'e'


def test_deaccent_map_decomposition_fallback_value():
    assert strutils.DEACCENT_MAP[ord('ñ')] == ord('n')


# ---------------------------------------------------------------------------
# bytes2human
# ---------------------------------------------------------------------------

def test_bytes2human_doc_kilobytes():
    assert strutils.bytes2human(128991) == '126K'


def test_bytes2human_doc_megabytes():
    assert strutils.bytes2human(100001221) == '95M'


def test_bytes2human_doc_zero_with_digits():
    assert strutils.bytes2human(0, 2) == '0.00B'


def test_bytes2human_zero_default_digits():
    assert strutils.bytes2human(0) == '0B'


def test_bytes2human_one_byte():
    assert strutils.bytes2human(1) == '1B'


def test_bytes2human_below_one_kib():
    assert strutils.bytes2human(1023) == '1023B'


def test_bytes2human_just_above_one_kib_is_kilobytes():
    assert strutils.bytes2human(1025) == '1K'


def test_bytes2human_two_kib():
    assert strutils.bytes2human(2048) == '2K'


def test_bytes2human_two_kib_two_digits():
    assert strutils.bytes2human(2048, 2) == '2.00K'


def test_bytes2human_three_mib_one_digit():
    assert strutils.bytes2human(3 * 1024 ** 2, 1) == '3.0M'


def test_bytes2human_five_gib():
    assert strutils.bytes2human(5 * 1024 ** 3) == '5G'


def test_bytes2human_negative_uses_absolute_unit():
    assert strutils.bytes2human(-128991) == '-126K'


def test_bytes2human_ndigits_one_kilobytes():
    assert strutils.bytes2human(128991, 1) == '126.0K'


def test_bytes2human_ndigits_two_megabytes():
    assert strutils.bytes2human(100001221, 2) == '95.37M'


# ---------------------------------------------------------------------------
# html2text / HTMLTextExtractor
# ---------------------------------------------------------------------------

def test_html2text_strips_tags():
    assert strutils.html2text('<p>Hello <b>world</b></p>') == 'Hello world'


def test_html2text_plain_text_unchanged():
    assert strutils.html2text('plain') == 'plain'


def test_html2text_empty_string():
    assert strutils.html2text('') == ''


def test_html2text_self_closing_tag_removed():
    assert strutils.html2text('a<br/>b') == 'ab'


def test_html2text_named_entity_decoded():
    assert strutils.html2text('a &amp; b') == 'a & b'


def test_html2text_nbsp_entity_decoded():
    assert strutils.html2text('a&nbsp;b') == 'a\xa0b'


def test_html2text_doc_example_with_char_refs():
    html = '<a href="#">Test &amp;<em>(\u0394&#x03b7;&#956;&#x03CE;)</em></a>'
    assert strutils.html2text(html) == 'Test &(\u0394\u03b7\u03bc\u03ce)'


def test_html_text_extractor_initial_state():
    e = strutils.HTMLTextExtractor()
    assert e.get_text() == ''
    assert e.strict is False
    assert e.convert_charrefs is True
    assert e.result == []


def test_html_text_extractor_handle_charref_hex_lowercase_x():
    e = strutils.HTMLTextExtractor()
    e.handle_charref('x41')
    assert e.get_text() == 'A'


def test_html_text_extractor_handle_charref_hex_uppercase_x():
    e = strutils.HTMLTextExtractor()
    e.handle_charref('X41')
    assert e.get_text() == 'A'


def test_html_text_extractor_handle_charref_decimal():
    e = strutils.HTMLTextExtractor()
    e.handle_charref('65')
    assert e.get_text() == 'A'


def test_html_text_extractor_handle_entityref_known():
    e = strutils.HTMLTextExtractor()
    e.handle_entityref('amp')
    assert e.get_text() == '&'


def test_html_text_extractor_handle_entityref_nbsp():
    e = strutils.HTMLTextExtractor()
    e.handle_entityref('nbsp')
    assert e.get_text() == '\xa0'


def test_html_text_extractor_handle_entityref_unknown_kept_literal():
    e = strutils.HTMLTextExtractor()
    e.handle_entityref('bogus')
    assert e.get_text() == '&bogus;'


def test_html_text_extractor_handle_data_appends():
    e = strutils.HTMLTextExtractor()
    e.handle_data('abc')
    e.handle_data('def')
    assert e.get_text() == 'abcdef'


# ---------------------------------------------------------------------------
# gzip_bytes / gunzip_bytes
# ---------------------------------------------------------------------------

def test_gunzip_bytes_empty_gzip_payload():
    assert strutils.gunzip_bytes(strutils._EMPTY_GZIP_BYTES) == b''


def test_gunzip_bytes_non_empty_gzip_payload():
    result = strutils.gunzip_bytes(strutils._NON_EMPTY_GZIP_BYTES)
    assert result.rstrip() == b'bytesahoy!'


def test_gunzip_bytes_invalid_data_raises_zlib_error():
    with pytest.raises(zlib.error):
        strutils.gunzip_bytes(b'not gzip data')


def test_gzip_bytes_round_trip():
    data = b'hello world' * 10
    assert strutils.gunzip_bytes(strutils.gzip_bytes(data)) == data


def test_gzip_bytes_round_trip_empty():
    assert strutils.gunzip_bytes(strutils.gzip_bytes(b'')) == b''


def test_gzip_bytes_round_trip_low_level():
    data = b'abc' * 100
    assert strutils.gunzip_bytes(strutils.gzip_bytes(data, level=1)) == data


def test_gzip_bytes_round_trip_high_level():
    data = b'xyz' * 100
    assert strutils.gunzip_bytes(strutils.gzip_bytes(data, level=9)) == data


def test_gzip_bytes_doc_length_of_repeated_bytes():
    assert len(strutils.gzip_bytes(b'a' * 10000)) == 46


# ---------------------------------------------------------------------------
# iter_splitlines
# ---------------------------------------------------------------------------

def test_iter_splitlines_doc_newlines():
    assert list(strutils.iter_splitlines('\nhi\nbye\n')) == ['', 'hi', 'bye', '']


def test_iter_splitlines_doc_crlf_and_cr():
    assert list(strutils.iter_splitlines('\r\nhi\rbye\r\n')) == [
        '', 'hi', 'bye', '']


def test_iter_splitlines_empty_string_yields_nothing():
    assert list(strutils.iter_splitlines('')) == []


def test_iter_splitlines_no_newline_yields_whole_text():
    assert list(strutils.iter_splitlines('hi')) == ['hi']


def test_iter_splitlines_trailing_newline_yields_empty_last():
    assert list(strutils.iter_splitlines('a\n')) == ['a', '']


def test_iter_splitlines_middle_blank_line_kept():
    assert list(strutils.iter_splitlines('a\n\nb')) == ['a', '', 'b']


def test_iter_splitlines_crlf_is_single_separator():
    assert list(strutils.iter_splitlines('a\r\nb')) == ['a', 'b']


@pytest.mark.parametrize('sep', ['\x0b', '\f', '\x85', '\u2028', '\u2029'])
def test_iter_splitlines_other_line_separators(sep):
    assert list(strutils.iter_splitlines('a' + sep + 'b')) == ['a', 'b']


def test_iter_splitlines_tab_is_not_a_separator():
    assert list(strutils.iter_splitlines('a\tb')) == ['a\tb']


def test_iter_splitlines_is_lazy_iterator():
    it = strutils.iter_splitlines('a\nb')
    assert next(it) == 'a'
    assert next(it) == 'b'


# ---------------------------------------------------------------------------
# indent
# ---------------------------------------------------------------------------

def test_indent_adds_margin_to_each_line():
    assert strutils.indent('hi\nbye', '  ') == '  hi\n  bye'


def test_indent_skips_empty_lines_by_default():
    assert strutils.indent('a\n\nb', '> ') == '> a\n\n> b'


def test_indent_trailing_newline_preserved_without_margin():
    assert strutils.indent('a\nb\n', '-') == '-a\n-b\n'


def test_indent_empty_text():
    assert strutils.indent('', '  ') == ''


def test_indent_custom_newline():
    assert strutils.indent('a\nb', '  ', newline='\r\n') == '  a\r\n  b'


def test_indent_custom_key_indents_empty_lines():
    assert strutils.indent('a\n\nb', '#', key=lambda s: True) == '#a\n#\n#b'


def test_indent_custom_key_selective():
    assert strutils.indent('xa\nb', '>', key=lambda l: l.startswith('x')) == \
        '>xa\nb'


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

UUID4 = 'e682ccca-5a4c-4ef2-9711-73f9ad1e15ea'
UUID1 = '0221f0d9-d4b9-11e5-a478-10ddb1c2feb9'


def test_is_uuid_doc_version4_string():
    assert strutils.is_uuid(UUID4) is True


def test_is_uuid_doc_version1_string_fails_default_version():
    assert strutils.is_uuid(UUID1) is False


def test_is_uuid_doc_version1_string_with_version_1():
    assert strutils.is_uuid(UUID1, version=1) is True


def test_is_uuid_version_zero_skips_version_check():
    assert strutils.is_uuid(UUID1, version=0) is True


def test_is_uuid_version_given_as_string():
    assert strutils.is_uuid(UUID4, version='4') is True


def test_is_uuid_uuid_object_accepted():
    assert strutils.is_uuid(uuid.UUID(UUID4)) is True


def test_is_uuid_uuid_object_wrong_version_rejected():
    assert strutils.is_uuid(uuid.UUID(UUID1)) is False


def test_is_uuid_hex_without_dashes():
    assert strutils.is_uuid('0221f0d9d4b911e5a47810ddb1c2feb9', version=1) is True


def test_is_uuid_invalid_string_returns_false():
    assert strutils.is_uuid('not-a-uuid') is False


def test_is_uuid_empty_string_returns_false():
    assert strutils.is_uuid('') is False


def test_is_uuid_none_returns_false():
    assert strutils.is_uuid(None) is False


def test_is_uuid_integer_returns_false():
    assert strutils.is_uuid(123) is False


# ---------------------------------------------------------------------------
# args2sh / args2cmd / escape_shell_args
# ---------------------------------------------------------------------------

def test_args2sh_doc_example():
    assert strutils.args2sh(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        "aa '[bb]' 'cc'\"'\"'cc' 'dd\"dd'"


def test_args2sh_safe_chars_unquoted():
    assert strutils.args2sh(['a/b_c-d.e@f:g,h+i=j%k']) == 'a/b_c-d.e@f:g,h+i=j%k'


def test_args2sh_space_is_quoted():
    assert strutils.args2sh(['a b']) == "'a b'"


def test_args2sh_empty_arg_becomes_empty_quotes():
    assert strutils.args2sh(['']) == "''"


def test_args2sh_dollar_is_quoted():
    assert strutils.args2sh(['$HOME']) == "'$HOME'"


def test_args2sh_single_quote_escaped():
    assert strutils.args2sh(["it's"]) == "'it'\"'\"'s'"


def test_args2sh_empty_list():
    assert strutils.args2sh([]) == ''


def test_args2sh_separator_should_be_honored():
    assert strutils.args2sh(['a', 'b'], sep=',') == 'a,b'


def test_args2cmd_doc_example():
    assert strutils.args2cmd(['aa', '[bb]', "cc'cc", 'dd"dd']) == \
        'aa [bb] cc\'cc dd\\"dd'


def test_args2cmd_space_arg_quoted():
    assert strutils.args2cmd(['a b']) == '"a b"'


def test_args2cmd_tab_arg_quoted():
    assert strutils.args2cmd(['a\tb']) == '"a\tb"'


def test_args2cmd_empty_arg_quoted():
    assert strutils.args2cmd(['']) == '""'


def test_args2cmd_empty_arg_among_others():
    assert strutils.args2cmd(['a', '']) == 'a ""'


def test_args2cmd_quoted_arg_with_embedded_quotes():
    assert strutils.args2cmd(['say "hi"']) == '"say \\"hi\\""'


def test_args2cmd_backslashes_before_quote_are_doubled():
    assert strutils.args2cmd(['a\\"b']) == 'a\\\\\\"b'


def test_args2cmd_trailing_backslash_in_quoted_arg_is_doubled():
    assert strutils.args2cmd(['a b\\']) == '"a b\\\\"'


def test_args2cmd_trailing_backslash_unquoted_is_literal():
    assert strutils.args2cmd(['a\\', 'b']) == 'a\\ b'


def test_args2cmd_multiple_args_joined_by_space():
    assert strutils.args2cmd(['a b', 'c']) == '"a b" c'


def test_args2cmd_empty_list():
    assert strutils.args2cmd([]) == ''


def test_args2cmd_separator_should_be_honored():
    assert strutils.args2cmd(['a', 'b'], sep=',') == 'a,b'


def test_escape_shell_args_explicit_sh_style():
    assert strutils.escape_shell_args(['a b'], style='sh') == "'a b'"


def test_escape_shell_args_explicit_cmd_style():
    assert strutils.escape_shell_args(['a b'], style='cmd') == '"a b"'


def test_escape_shell_args_default_style_on_posix(monkeypatch):
    monkeypatch.setattr(strutils.sys, 'platform', 'linux')
    assert strutils.escape_shell_args(['a b']) == "'a b'"


def test_escape_shell_args_default_style_on_windows(monkeypatch):
    monkeypatch.setattr(strutils.sys, 'platform', 'win32')
    assert strutils.escape_shell_args(['a b']) == '"a b"'


def test_escape_shell_args_invalid_style_raises():
    with pytest.raises(ValueError):
        strutils.escape_shell_args(['a'], style='bogus')


def test_escape_shell_args_style_is_case_sensitive():
    with pytest.raises(ValueError):
        strutils.escape_shell_args(['a'], style='SH')


def test_escape_shell_args_empty_list_sh():
    assert strutils.escape_shell_args([], style='sh') == ''


def test_escape_shell_args_separator_honored_for_sh():
    assert strutils.escape_shell_args(['a', 'b'], sep='|', style='sh') == 'a|b'


def test_escape_shell_args_separator_honored_for_cmd():
    assert strutils.escape_shell_args(['a', 'b'], sep=',', style='cmd') == 'a,b'


# ---------------------------------------------------------------------------
# parse_int_list
# ---------------------------------------------------------------------------

def test_parse_int_list_doc_example():
    assert strutils.parse_int_list('1,3,5-8,10-11,15') == [
        1, 3, 5, 6, 7, 8, 10, 11, 15]


def test_parse_int_list_single_int():
    assert strutils.parse_int_list('4') == [4]


def test_parse_int_list_empty_string():
    assert strutils.parse_int_list('') == []


def test_parse_int_list_skips_empty_items():
    assert strutils.parse_int_list('1,,2') == [1, 2]


def test_parse_int_list_sorts_output():
    assert strutils.parse_int_list('3,1,2') == [1, 2, 3]


def test_parse_int_list_reversed_range_is_normalized():
    assert strutils.parse_int_list('5-3') == [3, 4, 5]


def test_parse_int_list_single_element_range():
    assert strutils.parse_int_list('1-1') == [1]


def test_parse_int_list_custom_delimiters():
    assert strutils.parse_int_list('1;2:4', delim=';', range_delim=':') == [
        1, 2, 3, 4]


def test_parse_int_list_strips_outer_whitespace():
    assert strutils.parse_int_list('  1,2  ') == [1, 2]


def test_parse_int_list_non_integer_raises_value_error():
    with pytest.raises(ValueError):
        strutils.parse_int_list('a')


def test_parse_int_list_bad_range_raises_value_error():
    with pytest.raises(ValueError):
        strutils.parse_int_list('1-x')


# ---------------------------------------------------------------------------
# format_int_list
# ---------------------------------------------------------------------------

def test_format_int_list_empty_list():
    assert strutils.format_int_list([]) == ''


def test_format_int_list_single_value():
    assert strutils.format_int_list([7]) == '7'


def test_format_int_list_contiguous_pair_is_range():
    assert strutils.format_int_list([1, 2]) == '1-2'


def test_format_int_list_contiguous_triple_is_range():
    assert strutils.format_int_list([1, 2, 3]) == '1-3'


def test_format_int_list_range_then_single():
    assert strutils.format_int_list([1, 2, 4]) == '1-2,4'


def test_format_int_list_range_then_later_range():
    assert strutils.format_int_list([1, 2, 3, 5, 6]) == '1-3,5-6'


def test_format_int_list_single_then_range():
    assert strutils.format_int_list([5, 6, 8]) == '5-6,8'


def test_format_int_list_unsorted_input_is_sorted():
    assert strutils.format_int_list([4, 1, 2]) == '1-2,4'


def test_format_int_list_custom_delimiters():
    assert strutils.format_int_list([1, 2, 4], delim=';', range_delim=':') == \
        '1:2;4'


def test_format_int_list_delim_space():
    assert strutils.format_int_list([1, 2, 4], delim_space=True) == '1-2, 4'


def test_format_int_list_two_non_contiguous_values_should_be_separate():
    assert strutils.format_int_list([1, 3]) == '1,3'


def test_format_int_list_doc_example_mixed_values():
    assert strutils.format_int_list([1, 3, 5, 6, 7, 8, 10, 11, 15]) == \
        '1,3,5-8,10-11,15'


def test_format_int_list_repeated_value_collapses_to_single():
    assert strutils.format_int_list([1, 1]) == '1'


# ---------------------------------------------------------------------------
# complement_int_list
# ---------------------------------------------------------------------------

def test_complement_int_list_empty_input_returns_empty():
    assert strutils.complement_int_list('') == ''


def test_complement_int_list_doc_default_range():
    assert strutils.complement_int_list('1,3,5-8,10-11,15') == '0,2,4,9,12-14'


def test_complement_int_list_doc_range_start_one():
    assert strutils.complement_int_list('1,3,5-8,10-11,15', range_start=1) == \
        '2,4,9,12-14'


def test_complement_int_list_doc_range_start_three():
    assert strutils.complement_int_list('1,3,5-8,10-11,15', range_start=3) == \
        '4,9,12-14'


def test_complement_int_list_doc_range_end_thirteen():
    assert strutils.complement_int_list('1,3,5-8,10-11,15', range_end=13) == \
        '0,2,4,9,12'


def test_complement_int_list_doc_range_end_twenty():
    assert strutils.complement_int_list('1,3,5-8,10-11,15', range_end=20) == \
        '0,2,4,9,12-14,16-19'


def test_complement_int_list_range_end_zero_is_empty():
    assert strutils.complement_int_list('1,3,5-8,10-11,15', range_end=0) == ''


def test_complement_int_list_range_start_equal_range_end_is_empty():
    assert strutils.complement_int_list('1,3,5-8', range_start=2,
                                        range_end=2) == ''


def test_complement_int_list_single_value_window():
    assert strutils.complement_int_list('1,3,5-8', range_start=2,
                                        range_end=3) == '2'


def test_complement_int_list_start_after_end_is_empty():
    assert strutils.complement_int_list('1,3,5-8', range_start=20,
                                        range_end=10) == ''


# ---------------------------------------------------------------------------
# int_ranges_from_int_list
# ---------------------------------------------------------------------------

def test_int_ranges_from_int_list_single_value():
    assert strutils.int_ranges_from_int_list('1') == ((1, 1),)


def test_int_ranges_from_int_list_empty_string():
    assert strutils.int_ranges_from_int_list('') == ()


def test_int_ranges_from_int_list_range_only():
    assert strutils.int_ranges_from_int_list('5-7') == ((5, 7),)


def test_int_ranges_from_int_list_range_and_single():
    assert strutils.int_ranges_from_int_list('1-3,5') == ((1, 3), (5, 5))


def test_int_ranges_from_int_list_contiguous_then_single():
    assert strutils.int_ranges_from_int_list('1,2,4') == ((1, 2), (4, 4))


def test_int_ranges_from_int_list_custom_delimiters():
    assert strutils.int_ranges_from_int_list('1;2:3;5', delim=';',
                                             range_delim=':') == ((1, 3), (5, 5))


def test_int_ranges_from_int_list_doc_example():
    assert strutils.int_ranges_from_int_list('1,3,5-8,10-11,15') == (
        (1, 1), (3, 3), (5, 8), (10, 11), (15, 15))


# ---------------------------------------------------------------------------
# MultiReplace / multi_replace
# ---------------------------------------------------------------------------

def test_multi_replace_dict_mapping_replaces_all_keys():
    m = strutils.MultiReplace({'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'})
    assert m.sub('The foo bar cat ate a bat') == 'The zoo bar hat ate a kraken'


def test_multi_replace_no_match_returns_text_unchanged():
    assert strutils.MultiReplace({'a': 'b'}).sub('xyz') == 'xyz'


def test_multi_replace_empty_text():
    assert strutils.MultiReplace({'a': 'b'}).sub('') == ''


def test_multi_replace_iterable_of_tuples_single_pass():
    m = strutils.MultiReplace([('foo', 'baz'), ('baz', 'bar')])
    assert m.sub('foo bar baz') == 'baz bar bar'


def test_multi_replace_earlier_pattern_wins_at_same_position():
    m = strutils.MultiReplace([('a', '1'), ('ab', '2')])
    assert m.sub('ab') == '1b'


def test_multi_replace_literal_keys_are_escaped_by_default():
    m = strutils.MultiReplace([('a.c', 'X')])
    assert m.sub('abc a.c') == 'abc X'


def test_multi_replace_regex_true_uses_pattern():
    m = strutils.MultiReplace([(r'\d+', 'N')], regex=True)
    assert m.sub('a12b3') == 'aNbN'


def test_multi_replace_regex_false_treats_backslash_literally():
    m = strutils.MultiReplace([(r'\d+', 'N')])
    assert m.sub('a12b') == 'a12b'
    assert m.sub(r'a\d+b') == 'aNb'


def test_multi_replace_compiled_pattern_key():
    m = strutils.MultiReplace([(re.compile(r'\d+'), 'N')])
    assert m.sub('a12b') == 'aNb'


def test_multi_replace_flags_apply_to_pattern():
    m = strutils.MultiReplace([('abc', 'X')], flags=re.IGNORECASE)
    assert m.sub('ABC abc') == 'X X'


def test_multi_replace_unknown_kwargs_are_ignored():
    m = strutils.MultiReplace({'a': 'b'}, unused=1)
    assert m.sub('aa') == 'bb'


def test_multi_replace_init_builds_group_map():
    m = strutils.MultiReplace({'x': 'y'})
    assert m.group_map == {'group0': 'y'}


def test_multi_replace_get_value_returns_mapped_replacement():
    m = strutils.MultiReplace({'x': 'y'})
    match = m.combined_pattern.search('axb')
    assert m._get_value(match) == 'y'


def test_multi_replace_empty_mapping_returns_text_unchanged():
    assert strutils.MultiReplace({}).sub('abc') == 'abc'


def test_multi_replace_regex_matching_empty_string_is_replaced():
    m = strutils.MultiReplace([('x*', '-')], regex=True)
    assert m.sub('ab') == '-a-b-'


def test_multi_replace_function_basic():
    assert strutils.multi_replace(
        'The foo bar cat ate a bat',
        {'foo': 'zoo', 'cat': 'hat', 'bat': 'kraken'}
    ) == 'The zoo bar hat ate a kraken'


def test_multi_replace_function_passes_kwargs_through():
    assert strutils.multi_replace('a12', [(r'\d', 'X')], regex=True) == 'aXX'


# ---------------------------------------------------------------------------
# unwrap_text
# ---------------------------------------------------------------------------

def test_unwrap_text_doc_example():
    text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    assert strutils.unwrap_text(text) == \
        'Short lines wrapped small.\n\nAnother paragraph.'


def test_unwrap_text_list_output_when_ending_none():
    assert strutils.unwrap_text('a\nb\n\nc\nd', ending=None) == ['a b', 'c d']


def test_unwrap_text_custom_ending():
    assert strutils.unwrap_text('a\nb\n\nc\nd', ending='\n') == 'a b\nc d'


def test_unwrap_text_empty_string():
    assert strutils.unwrap_text('') == ''


def test_unwrap_text_empty_string_list_output():
    assert strutils.unwrap_text('', ending=None) == []


def test_unwrap_text_strips_surrounding_whitespace():
    assert strutils.unwrap_text('  a  \n  b  ') == 'a b'


def test_unwrap_text_trailing_blank_line_adds_no_paragraph():
    assert strutils.unwrap_text('a\n\n', ending=None) == ['a']


def test_unwrap_text_trailing_newlines_with_single_paragraph():
    assert strutils.unwrap_text('a\nb\n\n') == 'a b'


def test_unwrap_text_whitespace_only_line_is_paragraph_break():
    assert strutils.unwrap_text('a\n   \nb', ending=None) == ['a', 'b']


# ---------------------------------------------------------------------------
# removeprefix
# ---------------------------------------------------------------------------

def test_removeprefix_present_prefix_removed():
    assert strutils.removeprefix('foobar', 'foo') == 'bar'


def test_removeprefix_absent_prefix_unchanged():
    assert strutils.removeprefix('foobar', 'baz') == 'foobar'


def test_removeprefix_empty_prefix_unchanged():
    assert strutils.removeprefix('foo', '') == 'foo'


def test_removeprefix_whole_text_is_prefix():
    assert strutils.removeprefix('foo', 'foo') == ''


def test_removeprefix_empty_text():
    assert strutils.removeprefix('', 'a') == ''


def test_removeprefix_suffix_is_not_removed():
    assert strutils.removeprefix('foobar', 'bar') == 'foobar'


def test_removeprefix_is_case_sensitive():
    assert strutils.removeprefix('Foo', 'foo') == 'Foo'


# ---------------------------------------------------------------------------
# module-level exports
# ---------------------------------------------------------------------------

def test_all_exports_resolve_to_attributes():
    for name in strutils.__all__:
        assert hasattr(strutils, name), name
