import base64
import string
import zlib

import pytest

import string_utils.manipulation as manipulation
from string_utils.errors import InvalidInputError
from string_utils.manipulation import (
    asciify,
    booleanize,
    camel_case_to_snake,
    compress,
    decompress,
    prettify,
    reverse,
    roman_decode,
    roman_encode,
    shuffle,
    slugify,
    snake_case_to_camel,
    strip_html,
    strip_margin,
)


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_all_exports_expected_public_api():
    assert set(manipulation.__all__) == {
        'camel_case_to_snake',
        'snake_case_to_camel',
        'reverse',
        'shuffle',
        'strip_html',
        'prettify',
        'asciify',
        'slugify',
        'booleanize',
        'strip_margin',
        'compress',
        'decompress',
        'roman_encode',
        'roman_decode',
    }


@pytest.mark.parametrize('name', manipulation.__all__)
def test_all_exports_are_callable(name):
    assert callable(getattr(manipulation, name))


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_returns_reversed_string():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_is_unchanged():
    assert reverse('a') == 'a'


def test_reverse_handles_unicode_characters():
    assert reverse('a\u00f1b') == 'b\u00f1a'


@pytest.mark.parametrize('value', [None, 123, ['a', 'b'], b'abc'])
def test_reverse_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        reverse(value)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_converts_camel_case_string():
    assert camel_case_to_snake('camelCaseString') == 'camel_case_string'


def test_camel_case_to_snake_uses_custom_separator():
    assert camel_case_to_snake('camelCaseString', separator='-') == 'camel-case-string'


def test_camel_case_to_snake_returns_snake_case_input_unchanged():
    assert camel_case_to_snake('snake_case_string') == 'snake_case_string'


def test_camel_case_to_snake_lowercase_word_is_unchanged():
    assert camel_case_to_snake('lowercase') == 'lowercase'


def test_camel_case_to_snake_empty_string_returns_empty_string():
    assert camel_case_to_snake('') == ''


@pytest.mark.parametrize('value', [None, 42, ['camelCase']])
def test_camel_case_to_snake_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(value)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_converts_with_upper_first_by_default():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first_when_requested():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_uses_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_returns_non_snake_input_unchanged():
    assert snake_case_to_camel('ThisIsCamel') == 'ThisIsCamel'


def test_snake_case_to_camel_empty_string_returns_empty_string():
    assert snake_case_to_camel('') == ''


def test_snake_case_to_camel_empty_string_lower_first_returns_empty_string():
    assert snake_case_to_camel('', upper_case_first=False) == ''


@pytest.mark.parametrize('value', [None, 3.14, ['the_snake']])
def test_snake_case_to_camel_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(value)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_preserves_characters_and_length():
    original = 'abcdefghij'
    result = shuffle(original)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_returns_str_type():
    assert isinstance(shuffle('hello'), str)


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


def test_shuffle_delegates_to_random_shuffle(monkeypatch):
    def fake_shuffle(items):
        items.reverse()

    monkeypatch.setattr(manipulation.random, 'shuffle', fake_shuffle)
    assert shuffle('abc') == 'cba'


@pytest.mark.parametrize('value', [None, 1, ['a']])
def test_shuffle_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        shuffle(value)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_its_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keeps_tag_content_when_requested():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_is_unchanged():
    assert strip_html('no markup here') == 'no markup here'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


@pytest.mark.parametrize('value', [None, 1, ['<b>x</b>']])
def test_strip_html_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        strip_html(value)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_capitalizes_first_letter():
    assert prettify('hello') == 'Hello'


def test_prettify_strips_surrounding_spaces():
    assert prettify('   hello   ') == 'Hello'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello   world') == 'Hello world'


def test_prettify_adds_space_after_comma():
    assert prettify('hello,world') == 'Hello, world'


def test_prettify_uppercases_letter_after_dot():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_removes_space_before_percent_sign():
    assert prettify('100 %') == '100%'


def test_prettify_spaces_arithmetic_operators():
    assert prettify('1+1') == '1 + 1'


def test_prettify_fixes_saxon_genitive():
    assert prettify("Dave' s dog") == "Dave's dog"


def test_prettify_spaces_around_round_brackets():
    assert prettify('foo(bar )baz') == 'Foo (bar) baz'


def test_prettify_preserves_url_content():
    assert prettify('see http://example.com for more') == 'See http://example.com for more'


def test_prettify_preserves_email_content():
    assert prettify('write to john.doe@example.com now') == 'Write to john.doe@example.com now'


def test_prettify_documented_example():
    source = " unprettified string ,, like this one,will be\"prettified\" .it' s awesome! "
    expected = "Unprettified string, like this one, will be \"prettified\". It's awesome!"
    assert prettify(source) == expected


def test_prettify_empty_string_returns_empty_string():
    assert prettify('') == ''


def test_prettify_whitespace_only_returns_empty_string():
    assert prettify('   ') == ''


@pytest.mark.parametrize('value', [None, 7, ['hello']])
def test_prettify_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        prettify(value)


def test_string_formatter_private_class_rejects_non_string():
    formatter_cls = getattr(manipulation, '__StringFormatter')
    with pytest.raises(InvalidInputError):
        formatter_cls(42)


def test_string_formatter_private_class_formats_string():
    formatter_cls = getattr(manipulation, '__StringFormatter')
    assert formatter_cls('hello').format() == 'Hello'


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_translates_accented_chars():
    assert asciify('caf\u00e9') == 'cafe'


def test_asciify_documented_example():
    source = '\u00e8\u00e9\u00f9\u00fa\u00f2\u00f3\u00e4\u00e5\u00eb\u00fd\u00f1\u00c5\u00c0\u00c1\u00c7\u00cc\u00cd\u00d1\u00d3\u00cb'
    assert asciify(source) == 'eeuuooaaeynAAACIINOE'


def test_asciify_plain_ascii_is_unchanged():
    assert asciify('hello') == 'hello'


def test_asciify_drops_unrepresentable_chars():
    assert asciify('a\u65e5b') == 'ab'


def test_asciify_empty_string_returns_empty_string():
    assert asciify('') == ''


@pytest.mark.parametrize('value', [123, None, ['a']])
def test_asciify_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        asciify(value)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_documented_example():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_transliterates_accents():
    assert slugify('M\u00f6nst\u00e9r M\u00e4gn\u00ebt') == 'monster-magnet'


def test_slugify_uses_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_collapses_repeated_separators():
    assert slugify('a   b') == 'a-b'


def test_slugify_only_punctuation_returns_empty_string():
    assert slugify('!!!') == ''


def test_slugify_empty_string_returns_empty_string():
    assert slugify('') == ''


@pytest.mark.parametrize('value', [123, None, ['Hello']])
def test_slugify_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        slugify(value)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', 'FALSE', '0', 'no', 'n', 'nope', ''])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('value', [True, 1, None])
def test_booleanize_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        booleanize(value)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_tab_indentation():
    assert strip_margin('\tline 1\n\tline 2\n\tline 3') == 'line 1\nline 2\nline 3'


def test_strip_margin_keeps_unindented_lines():
    assert strip_margin('line 1\nline 2') == 'line 1\nline 2'


def test_strip_margin_preserves_trailing_newline():
    assert strip_margin('\ta\n\tb\n') == 'a\nb\n'


def test_strip_margin_empty_string_returns_empty_string():
    assert strip_margin('') == ''


@pytest.mark.parametrize('value', [None, 5, ['a']])
def test_strip_margin_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        strip_margin(value)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('text', ['hello', 'hello world', '\u00fcn\u00efc\u00f6d\u00e9', 'a' * 1000])
def test_compress_decompress_round_trip(text):
    assert decompress(compress(text)) == text


def test_compress_returns_str_type():
    assert isinstance(compress('hello'), str)


def test_compress_output_uses_urlsafe_alphabet():
    allowed = set(string.ascii_letters + string.digits + '-_=')
    assert set(compress('some text to compress ' * 20)) <= allowed


def test_compress_matches_zlib_and_base64_pipeline():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello', 9)).decode('utf-8')
    assert compress('hello') == expected


def test_compress_honours_compression_level():
    data = 'a' * 500
    expected = base64.urlsafe_b64encode(zlib.compress(data.encode('utf-8'), 0)).decode('utf-8')
    assert compress(data, compression_level=0) == expected


@pytest.mark.parametrize('level', [0, 9])
def test_compress_boundary_levels_round_trip(level):
    text = 'boundary level test'
    assert decompress(compress(text, compression_level=level)) == text


def test_compress_custom_encoding_round_trip():
    text = 'h\u00e9llo'
    compressed = compress(text, encoding='latin-1')
    assert decompress(compressed, encoding='latin-1') == text


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        compress('')


@pytest.mark.parametrize('level', [-1, 10, '9', 9.0, None])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError):
        compress('abc', compression_level=level)


def test_compress_invalid_encoding_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        compress('abc', encoding=None)


@pytest.mark.parametrize('value', [123, None, b'abc'])
def test_compress_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        compress(value)


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='cannot be empty'):
        decompress('')


def test_decompress_invalid_encoding_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        decompress(compress('abc'), encoding=None)


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'not compressed').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(payload)


@pytest.mark.parametrize('value', [123, None])
def test_decompress_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        decompress(value)


# ---------------------------------------------------------------------------
# roman_encode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'number, expected',
    [
        (1, 'I'),
        (2, 'II'),
        (3, 'III'),
        (4, 'IV'),
        (5, 'V'),
        (8, 'VIII'),
        (9, 'IX'),
        (10, 'X'),
        (14, 'XIV'),
        (37, 'XXXVII'),
        (40, 'XL'),
        (58, 'LVIII'),
        (90, 'XC'),
        (400, 'CD'),
        (500, 'D'),
        (800, 'DCCC'),
        (900, 'CM'),
        (1000, 'M'),
        (1994, 'MCMXCIV'),
        (2020, 'MMXX'),
        (3999, 'MMMCMXCIX'),
    ],
)
def test_roman_encode_integer_inputs(number, expected):
    assert roman_encode(number) == expected


@pytest.mark.parametrize('text, expected', [('1', 'I'), ('2020', 'MMXX'), ('3999', 'MMMCMXCIX')])
def test_roman_encode_string_inputs(text, expected):
    assert roman_encode(text) == expected


@pytest.mark.parametrize('number', [0, -1, 4000, '0', '4000'])
def test_roman_encode_out_of_range_raises_value_error(number):
    with pytest.raises(ValueError):
        roman_encode(number)


@pytest.mark.parametrize('text', ['abc', '', '1.5'])
def test_roman_encode_invalid_input_raises_value_error(text):
    with pytest.raises(ValueError):
        roman_encode(text)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'text, expected',
    [
        ('I', 1),
        ('IV', 4),
        ('VII', 7),
        ('IX', 9),
        ('XIV', 14),
        ('XL', 40),
        ('XC', 90),
        ('CD', 400),
        ('CM', 900),
        ('MMXX', 2020),
        ('MCMXCIV', 1994),
        ('MMMCMXCIX', 3999),
        ('mmxx', 2020),
        ('vii', 7),
    ],
)
def test_roman_decode_known_values(text, expected):
    assert roman_decode(text) == expected


def test_roman_decode_round_trip_full_range():
    for number in range(1, 4000):
        assert roman_decode(roman_encode(number)) == number


@pytest.mark.parametrize('text', ['', 'ABC', 'XQ'])
def test_roman_decode_invalid_token_or_empty_raises_value_error(text):
    with pytest.raises(ValueError):
        roman_decode(text)


@pytest.mark.parametrize('value', [None, 7])
def test_roman_decode_non_string_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)
