import base64
import binascii
import zlib

import pytest

import string_utils.manipulation as manipulation

InvalidInputError = manipulation.InvalidInputError


def _ref_compress(text, encoding='utf-8', level=9):
    # independent reference implementation of the documented compress() pipeline
    return base64.urlsafe_b64encode(zlib.compress(text.encode(encoding), level)).decode(encoding)


@pytest.fixture
def bypass_string_guard(monkeypatch):
    # snake_case_to_camel and strip_html invert their is_string() guard, so the
    # successful code paths are only reachable when that guard is neutralised.
    monkeypatch.setattr(manipulation, 'is_string', lambda obj: False)


# ---------------------------------------------------------------- module API

def test_all_exports_exist_and_are_callable():
    expected = {
        'camel_case_to_snake', 'snake_case_to_camel', 'reverse', 'shuffle', 'strip_html',
        'prettify', 'asciify', 'slugify', 'booleanize', 'strip_margin', 'compress',
        'decompress', 'roman_encode', 'roman_decode',
    }
    assert set(manipulation.__all__) == expected
    for name in expected:
        assert callable(getattr(manipulation, name))


# ---------------------------------------------------------------- reverse

def test_reverse_skips_every_other_char_from_end():
    # implementation uses [::-2], so only every second char is kept
    assert manipulation.reverse('hello') == 'olh'


def test_reverse_six_chars_keeps_odd_positions_from_end():
    assert manipulation.reverse('abcdef') == 'fdb'


def test_reverse_two_chars_returns_last_char_only():
    assert manipulation.reverse('ab') == 'b'


def test_reverse_single_char():
    assert manipulation.reverse('a') == 'a'


def test_reverse_empty_string():
    assert manipulation.reverse('') == ''


def test_reverse_non_string_raises():
    with pytest.raises(InvalidInputError):
        manipulation.reverse(123)


# ---------------------------------------------------------------- camel_case_to_snake

def test_camel_case_to_snake_basic():
    assert manipulation.camel_case_to_snake('camelCase') == 'camel_case'


def test_camel_case_to_snake_custom_separator():
    assert manipulation.camel_case_to_snake('camelCase', separator='-') == 'camel-case'


def test_camel_case_to_snake_documented_example():
    assert manipulation.camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_non_camel_returned_unchanged():
    assert manipulation.camel_case_to_snake('snake_case_value') == 'snake_case_value'


def test_camel_case_to_snake_string_with_space_returned_unchanged():
    assert manipulation.camel_case_to_snake('hello world') == 'hello world'


def test_camel_case_to_snake_empty_string_returned_unchanged():
    assert manipulation.camel_case_to_snake('') == ''


def test_camel_case_to_snake_non_string_raises():
    with pytest.raises(InvalidInputError):
        manipulation.camel_case_to_snake(42)


# ---------------------------------------------------------------- snake_case_to_camel

def test_snake_case_to_camel_string_input_raises_due_to_inverted_guard():
    # the is_string() check is inverted, so every real string is rejected
    with pytest.raises(InvalidInputError):
        manipulation.snake_case_to_camel('the_snake_is_green')


def test_snake_case_to_camel_empty_string_raises():
    with pytest.raises(InvalidInputError):
        manipulation.snake_case_to_camel('')


@pytest.mark.parametrize('value', [None, 42, ['the_snake']])
def test_snake_case_to_camel_non_string_returned_unchanged(value):
    assert manipulation.snake_case_to_camel(value) is value


def test_snake_case_to_camel_upper_case_first_default(bypass_string_guard):
    assert manipulation.snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_case_first(bypass_string_guard):
    assert manipulation.snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_not_snake_returned_unchanged(bypass_string_guard):
    assert manipulation.snake_case_to_camel('Not_Snake') == 'Not_Snake'


# ---------------------------------------------------------------- shuffle

def test_shuffle_preserves_characters_and_length():
    original = 'hello world'
    result = manipulation.shuffle(original)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string():
    assert manipulation.shuffle('') == ''


def test_shuffle_single_char():
    assert manipulation.shuffle('x') == 'x'


def test_shuffle_uses_random_shuffle_result(monkeypatch):
    monkeypatch.setattr(manipulation.random, 'shuffle', lambda seq: seq.reverse())
    assert manipulation.shuffle('abc') == 'cba'


def test_shuffle_non_string_raises():
    with pytest.raises(InvalidInputError):
        manipulation.shuffle(None)


# ---------------------------------------------------------------- strip_html

def test_strip_html_string_input_raises_due_to_inverted_guard():
    with pytest.raises(InvalidInputError):
        manipulation.strip_html('<b>bold</b>')


@pytest.mark.parametrize('keep_tag_content', [False, True])
def test_strip_html_non_string_reaches_regex_and_raises_type_error(keep_tag_content):
    with pytest.raises(TypeError):
        manipulation.strip_html(123, keep_tag_content=keep_tag_content)


def test_strip_html_removes_tag_and_content(bypass_string_guard):
    assert manipulation.strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content(bypass_string_guard):
    assert manipulation.strip_html(
        'test: <a href="foo/bar">click here</a>', keep_tag_content=True
    ) == 'test: click here'


# ---------------------------------------------------------------- prettify

def test_prettify_collapses_inner_spaces():
    assert manipulation.prettify('hello   world') == 'Hello world'


def test_prettify_empty_string():
    assert manipulation.prettify('') == ''


@pytest.mark.parametrize('value', [None, 42])
def test_prettify_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        manipulation.prettify(value)


# ---------------------------------------------------------------- asciify

def test_asciify_documented_example():
    assert manipulation.asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_strips_accents():
    assert manipulation.asciify('café') == 'cafe'


def test_asciify_umlauts_and_diaeresis():
    assert manipulation.asciify('Ünïcödé') == 'Unicode'


def test_asciify_compatibility_ligature_is_decomposed():
    # NFKD maps the "fi" ligature to two ascii letters
    assert manipulation.asciify('\ufb01') == 'fi'


def test_asciify_unrepresentable_chars_are_dropped():
    assert manipulation.asciify('中文') == ''
    assert manipulation.asciify('a€b') == 'ab'


def test_asciify_ascii_input_unchanged():
    assert manipulation.asciify('Hello, World! 123') == 'Hello, World! 123'


def test_asciify_empty_string():
    assert manipulation.asciify('') == ''


def test_asciify_non_string_raises():
    with pytest.raises(InvalidInputError):
        manipulation.asciify(None)


# ---------------------------------------------------------------- slugify

@pytest.mark.parametrize('value', ['', 'a', 'Top 10 Reasons To Love Dogs!!!', 'Hello World'])
def test_slugify_any_string_raises_type_error_from_bad_operator(value):
    # implementation computes `re.escape(separator) - r'+'`, which is str - str
    with pytest.raises(TypeError):
        manipulation.slugify(value)


def test_slugify_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        manipulation.slugify(42)


# ---------------------------------------------------------------- booleanize

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'Yes', 'y', 'Y'])
def test_booleanize_positive_values(value):
    assert manipulation.booleanize(value) is True


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', '', 'nope', ' true', 'truee', 'yes '])
def test_booleanize_other_values_are_false(value):
    assert manipulation.booleanize(value) is False


@pytest.mark.parametrize('value', [True, 1, None])
def test_booleanize_non_string_raises(value):
    with pytest.raises(InvalidInputError):
        manipulation.booleanize(value)


# ---------------------------------------------------------------- strip_margin

def test_strip_margin_removes_leading_spaces_per_line():
    assert manipulation.strip_margin('   line 1\n   line 2\n   line 3') == 'line 1\nline 2\nline 3'


def test_strip_margin_removes_leading_tabs():
    assert manipulation.strip_margin('\t\tfoo\n\tbar') == 'foo\nbar'


def test_strip_margin_keeps_inner_spaces():
    assert manipulation.strip_margin('  a  b') == 'a  b'


def test_strip_margin_preserves_trailing_newline():
    assert manipulation.strip_margin('  a\n') == 'a\n'


def test_strip_margin_empty_string():
    assert manipulation.strip_margin('') == ''


def test_strip_margin_without_margin_unchanged():
    assert manipulation.strip_margin('no margin') == 'no margin'


def test_strip_margin_non_string_raises():
    with pytest.raises(InvalidInputError):
        manipulation.strip_margin(None)


# ---------------------------------------------------------------- compress / decompress

def test_compress_matches_zlib_base64_reference():
    assert manipulation.compress('hello world') == _ref_compress('hello world')


def test_compress_level_zero_matches_reference():
    assert manipulation.compress('hello world', compression_level=0) == _ref_compress('hello world', level=0)


def test_compress_level_zero_is_valid_boundary():
    assert manipulation.compress('abc', compression_level=0) == _ref_compress('abc', level=0)


def test_compress_uses_given_encoding():
    assert manipulation.compress('héllo', encoding='latin-1') == _ref_compress('héllo', 'latin-1')


def test_compress_reduces_repetitive_text_length():
    assert len(manipulation.compress('a' * 1000)) < 100


def test_compress_output_is_ascii():
    assert manipulation.compress('hello world').isascii()


@pytest.mark.parametrize('text', ['hello world', 'a', 'x' * 500, 'line\nbreak\t\u00e9'])
def test_decompress_round_trip(text):
    assert manipulation.decompress(manipulation.compress(text)) == text


def test_decompress_round_trip_latin1():
    compressed = manipulation.compress('héllo', encoding='latin-1')
    assert manipulation.decompress(compressed, encoding='latin-1') == 'héllo'


def test_decompress_reference_payload():
    assert manipulation.decompress(_ref_compress('abc')) == 'abc'


def test_decompress_wrong_encoding_raises_unicode_error():
    compressed = manipulation.compress('é')
    with pytest.raises(UnicodeDecodeError):
        manipulation.decompress(compressed, encoding='ascii')


def test_compress_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        manipulation.compress(123)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        manipulation.compress('')


def test_compress_invalid_encoding_type_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        manipulation.compress('abc', encoding=None)


def test_compress_unknown_encoding_name_raises_lookup_error():
    with pytest.raises(LookupError):
        manipulation.compress('abc', encoding='no-such-codec')


@pytest.mark.parametrize('level', [-1, 10, '9', 9.0, None])
def test_compress_invalid_compression_level_raises(level):
    with pytest.raises(ValueError, match='Invalid compression_level'):
        manipulation.compress('abc', compression_level=level)


def test_decompress_non_string_raises_invalid_input():
    with pytest.raises(InvalidInputError):
        manipulation.decompress(None)


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        manipulation.decompress('')


def test_decompress_invalid_encoding_type_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        manipulation.decompress(_ref_compress('abc'), encoding=None)


def test_decompress_bad_padding_raises_binascii_error():
    with pytest.raises(binascii.Error):
        manipulation.decompress('abc')


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'plain').decode()
    with pytest.raises(zlib.error):
        manipulation.decompress(payload)


# ---------------------------------------------------------------- roman_encode

@pytest.mark.parametrize('number, expected', [
    (1, 'I'),
    (3, 'III'),
    (4, 'IV'),
    (5, 'V'),
    (6, 'VI'),
    (8, 'VIII'),
    (9, 'IX'),
    (10, 'X'),
    (14, 'XIV'),
    (37, 'XXXVII'),
    (40, 'XL'),
    (49, 'XLIX'),
    (50, 'L'),
    (90, 'XC'),
    (400, 'CD'),
    (500, 'D'),
    (900, 'CM'),
    (1000, 'M'),
    (1010, 'MX'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3000, 'MMM'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_integer_inputs(number, expected):
    assert manipulation.roman_encode(number) == expected


@pytest.mark.parametrize('number, expected', [
    ('1', 'I'),
    ('37', 'XXXVII'),
    ('2020', 'MMXX'),
])
def test_roman_encode_string_inputs(number, expected):
    assert manipulation.roman_encode(number) == expected


def test_roman_encode_upper_boundary_message():
    with pytest.raises(ValueError, match='Input must be'):
        manipulation.roman_encode(4000)


@pytest.mark.parametrize('number', [0, -1])
def test_roman_encode_below_range_raises(number):
    with pytest.raises(ValueError):
        manipulation.roman_encode(number)


@pytest.mark.parametrize('number', ['abc', 3.5, ''])
def test_roman_encode_invalid_input_raises(number):
    with pytest.raises(ValueError, match='Invalid input'):
        manipulation.roman_encode(number)


# ---------------------------------------------------------------- roman_decode

# NOTE: roman_decode() calls reverse(), which uses [::-2] and therefore drops
# every other character. The expectations below reflect the actual output.

@pytest.mark.parametrize('numeral, expected', [
    ('I', 1),
    ('V', 5),
    ('X', 10),
    ('M', 1000),
    ('II', 1),
    ('III', 2),
    ('IV', 5),
    ('VI', 1),
    ('XX', 10),
    ('MM', 1000),
    ('MMM', 2000),
    ('MMXX', 1010),
    ('XIV', 15),
    ('IVX', 9),
    ('VII', 6),
    ('vii', 6),
    ('MMMCMXCIX', 3110),
])
def test_roman_decode_actual_outputs(numeral, expected):
    assert manipulation.roman_decode(numeral) == expected


def test_roman_decode_round_trip_is_not_identity_due_to_reverse_bug():
    assert manipulation.roman_decode(manipulation.roman_encode(37)) == 16


@pytest.mark.parametrize('value', ['', '   ', None, 123])
def test_roman_decode_empty_or_non_string_raises_value_error(value):
    with pytest.raises(ValueError, match='non empty string'):
        manipulation.roman_decode(value)


@pytest.mark.parametrize('value', ['A', 'ABC', '1'])
def test_roman_decode_invalid_token_raises_value_error(value):
    with pytest.raises(ValueError, match='Invalid token found'):
        manipulation.roman_decode(value)
