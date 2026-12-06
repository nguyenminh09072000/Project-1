import base64
import string
import zlib

import pytest

import string_utils.manipulation as manipulation
from string_utils.errors import InvalidInputError


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_returns_chars_in_reverse_order():
    assert manipulation.reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert manipulation.reverse('') == ''


def test_reverse_single_char_is_unchanged():
    assert manipulation.reverse('a') == 'a'


def test_reverse_palindrome_is_unchanged():
    assert manipulation.reverse('racecar') == 'racecar'


def test_reverse_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.reverse(123)


def test_reverse_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.reverse(None)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_documented_example():
    assert manipulation.camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_uses_custom_separator():
    assert manipulation.camel_case_to_snake('ThisIsACamelStringTest', separator='-') == 'this-is-a-camel-string-test'


def test_camel_case_to_snake_returns_non_camel_input_unchanged():
    assert manipulation.camel_case_to_snake('hello_world') == 'hello_world'


def test_camel_case_to_snake_returns_string_with_spaces_unchanged():
    assert manipulation.camel_case_to_snake('hello world') == 'hello world'


def test_camel_case_to_snake_empty_string_returns_empty_string():
    assert manipulation.camel_case_to_snake('') == ''


def test_camel_case_to_snake_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.camel_case_to_snake(None)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_documented_example():
    assert manipulation.snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first_letter_when_upper_case_first_false():
    assert manipulation.snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_uses_custom_separator():
    assert manipulation.snake_case_to_camel('the-snake-is', separator='-') == 'TheSnakeIs'


def test_snake_case_to_camel_returns_non_snake_input_unchanged():
    assert manipulation.snake_case_to_camel('TheSnake') == 'TheSnake'


def test_snake_case_to_camel_empty_string_returns_empty_string():
    assert manipulation.snake_case_to_camel('') == ''


def test_snake_case_to_camel_empty_string_with_lower_first_returns_empty_string():
    assert manipulation.snake_case_to_camel('', upper_case_first=False) == ''


def test_snake_case_to_camel_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.snake_case_to_camel(42)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_preserves_length_and_characters():
    original = 'hello world'
    result = manipulation.shuffle(original)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string_returns_empty_string():
    assert manipulation.shuffle('') == ''


def test_shuffle_delegates_to_random_shuffle_on_list_of_chars(monkeypatch):
    received = []

    def fake_shuffle(items):
        received.append(list(items))
        items.reverse()

    monkeypatch.setattr(manipulation.random, 'shuffle', fake_shuffle)

    assert manipulation.shuffle('abc') == 'cba'
    assert received == [['a', 'b', 'c']]


def test_shuffle_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.shuffle(['a', 'b'])


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_its_content_by_default():
    assert manipulation.strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keeps_tag_content_when_requested():
    assert manipulation.strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_unchanged():
    assert manipulation.strip_html('no markup here') == 'no markup here'


def test_strip_html_empty_string_returns_empty_string():
    assert manipulation.strip_html('') == ''


def test_strip_html_keep_tag_content_removes_standalone_tag():
    assert manipulation.strip_html('<br>line', keep_tag_content=True) == 'line'


def test_strip_html_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.strip_html(None)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_documented_example():
    raw = " unprettified string ,, like this one,will be\"prettified\" .it' s awesome! "
    expected = "Unprettified string, like this one, will be \"prettified\". It's awesome!"
    assert manipulation.prettify(raw) == expected


def test_prettify_capitalizes_first_letter_and_strips_edges():
    assert manipulation.prettify('  hello world  ') == 'Hello world'


def test_prettify_empty_string_returns_empty_string():
    assert manipulation.prettify('') == ''


def test_prettify_removes_space_before_percent_sign_after_number():
    assert manipulation.prettify('100 %') == '100%'


def test_prettify_preserves_url_verbatim():
    assert manipulation.prettify('see https://example.com/Path?q=1 now') == 'See https://example.com/Path?q=1 now'


def test_prettify_preserves_email_verbatim():
    assert manipulation.prettify('contact John.Doe@Example.com now') == 'Contact John.Doe@Example.com now'


def test_prettify_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.prettify(None)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_documented_example():
    assert manipulation.asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_plain_ascii_unchanged():
    assert manipulation.asciify('hello') == 'hello'


def test_asciify_empty_string_returns_empty_string():
    assert manipulation.asciify('') == ''


def test_asciify_drops_unrepresentable_chars():
    assert manipulation.asciify('a€b') == 'ab'


def test_asciify_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.asciify(123)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_documented_example_with_punctuation():
    assert manipulation.slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_transliterates_accented_chars():
    assert manipulation.slugify('Mönstér Mägnët') == 'monster-magnet'


def test_slugify_uses_custom_separator():
    assert manipulation.slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_collapses_repeated_spaces_into_single_separator():
    assert manipulation.slugify('a   b') == 'a-b'


def test_slugify_strips_surrounding_whitespace():
    assert manipulation.slugify('  Hello  ') == 'hello'


def test_slugify_empty_string_returns_empty_string():
    assert manipulation.slugify('') == ''


def test_slugify_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.slugify(None)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values_return_true(value):
    assert manipulation.booleanize(value) is True


@pytest.mark.parametrize('value', ['false', 'FALSE', '0', 'no', 'n', 'nope', ''])
def test_booleanize_other_values_return_false(value):
    assert manipulation.booleanize(value) is False


def test_booleanize_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.booleanize(1)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_on_each_line():
    assert manipulation.strip_margin('    a\n    b') == 'a\nb'


def test_strip_margin_removes_leading_tabs_and_spaces():
    assert manipulation.strip_margin('  a\n\tb') == 'a\nb'


def test_strip_margin_keeps_empty_lines():
    assert manipulation.strip_margin('a\n\n  b') == 'a\n\nb'


def test_strip_margin_text_without_margin_unchanged():
    assert manipulation.strip_margin('no margin') == 'no margin'


def test_strip_margin_empty_string_returns_empty_string():
    assert manipulation.strip_margin('') == ''


def test_strip_margin_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.strip_margin(None)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

URL_SAFE_CHARS = set(string.ascii_letters + string.digits + '-_=')


def _expected_compress(text, level=9, encoding='utf-8'):
    return base64.urlsafe_b64encode(zlib.compress(text.encode(encoding), level)).decode(encoding)


def test_compress_matches_zlib_and_urlsafe_base64():
    assert manipulation.compress('hello world') == _expected_compress('hello world')


def test_compress_round_trip_ascii():
    assert manipulation.decompress(manipulation.compress('hello world')) == 'hello world'


def test_compress_round_trip_unicode():
    text = 'héllo wörld ✓ 日本語'
    assert manipulation.decompress(manipulation.compress(text)) == text


def test_compress_output_uses_only_url_safe_characters():
    compressed = manipulation.compress('some text with / and + characters ??')
    assert set(compressed) <= URL_SAFE_CHARS


def test_compress_reduces_length_of_repetitive_input():
    original = 'a' * 1000
    assert len(manipulation.compress(original)) < len(original)


@pytest.mark.parametrize('level', list(range(10)))
def test_compress_every_level_round_trips(level):
    text = 'the quick brown fox jumps over the lazy dog ' * 5
    compressed = manipulation.compress(text, compression_level=level)
    assert compressed == _expected_compress(text, level)
    assert manipulation.decompress(compressed) == text


def test_compress_default_level_is_nine():
    assert manipulation.compress('abc') == manipulation.compress('abc', compression_level=9)


def test_compress_and_decompress_with_latin1_encoding():
    text = 'café'
    compressed = manipulation.compress(text, encoding='latin-1')
    assert compressed == _expected_compress(text, 9, 'latin-1')
    assert manipulation.decompress(compressed, encoding='latin-1') == text


def test_decompress_known_value():
    known = base64.urlsafe_b64encode(zlib.compress(b'hi')).decode('utf-8')
    assert manipulation.decompress(known) == 'hi'


def test_compress_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.compress(123)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        manipulation.compress('')


def test_compress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        manipulation.compress('abc', encoding=5)


@pytest.mark.parametrize('level', [10, -1, '9', 9.0, None])
def test_compress_invalid_level_raises_value_error(level):
    with pytest.raises(ValueError):
        manipulation.compress('abc', compression_level=level)


def test_decompress_non_string_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        manipulation.decompress(b'bytes are not accepted')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        manipulation.decompress('')


def test_decompress_non_string_encoding_raises_value_error():
    with pytest.raises(ValueError):
        manipulation.decompress('abc', encoding=None)


def test_decompress_non_zlib_payload_raises_zlib_error():
    not_zlib = base64.urlsafe_b64encode(b'definitely not zlib data').decode('utf-8')
    with pytest.raises(zlib.error):
        manipulation.decompress(not_zlib)


# ---------------------------------------------------------------------------
# roman_encode / roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('number, expected', [
    (1, 'I'),
    (3, 'III'),
    (4, 'IV'),
    (5, 'V'),
    (8, 'VIII'),
    (9, 'IX'),
    (10, 'X'),
    (14, 'XIV'),
    (37, 'XXXVII'),
    (38, 'XXXVIII'),
    (40, 'XL'),
    (49, 'XLIX'),
    (90, 'XC'),
    (400, 'CD'),
    (900, 'CM'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_known_values(number, expected):
    assert manipulation.roman_encode(number) == expected


def test_roman_encode_accepts_numeric_string():
    assert manipulation.roman_encode('2020') == 'MMXX'


@pytest.mark.parametrize('bad', [0, 4000, -1, 'abc', '', '3.5', 3.5])
def test_roman_encode_invalid_input_raises_value_error(bad):
    with pytest.raises(ValueError):
        manipulation.roman_encode(bad)


@pytest.mark.parametrize('roman, expected', [
    ('I', 1),
    ('IV', 4),
    ('IX', 9),
    ('XIV', 14),
    ('XLIX', 49),
    ('MMXX', 2020),
    ('MCMXCIV', 1994),
    ('MMMCMXCIX', 3999),
])
def test_roman_decode_known_values(roman, expected):
    assert manipulation.roman_decode(roman) == expected


def test_roman_decode_is_case_insensitive():
    assert manipulation.roman_decode('vii') == 7


def test_roman_decode_round_trips_full_range():
    for number in range(1, 4000):
        assert manipulation.roman_decode(manipulation.roman_encode(number)) == number


@pytest.mark.parametrize('bad', ['', None, 5, 'ABC'])
def test_roman_decode_invalid_input_raises_value_error(bad):
    with pytest.raises(ValueError):
        manipulation.roman_decode(bad)


# ---------------------------------------------------------------------------
# private roman helpers (real logic)
# ---------------------------------------------------------------------------

def test_roman_private_index_for_sign_maps_each_level():
    roman_cls = getattr(manipulation, '__RomanNumbers')
    index_for_sign = getattr(roman_cls, '_RomanNumbers__index_for_sign')
    assert index_for_sign('I') == 0
    assert index_for_sign('X') == 1
    assert index_for_sign('C') == 2
    assert index_for_sign('M') == 3


def test_roman_private_index_for_sign_rejects_unknown_sign():
    roman_cls = getattr(manipulation, '__RomanNumbers')
    index_for_sign = getattr(roman_cls, '_RomanNumbers__index_for_sign')
    with pytest.raises(ValueError):
        index_for_sign('Z')


@pytest.mark.parametrize('index, value, expected', [
    (0, 0, ''),
    (0, 1, 'I'),
    (0, 3, 'III'),
    (0, 4, 'IV'),
    (0, 5, 'V'),
    (0, 8, 'VIII'),
    (0, 9, 'IX'),
    (1, 9, 'XC'),
    (2, 6, 'DC'),
    (3, 3, 'MMM'),
])
def test_roman_private_encode_digit(index, value, expected):
    roman_cls = getattr(manipulation, '__RomanNumbers')
    encode_digit = getattr(roman_cls, '_RomanNumbers__encode_digit')
    assert encode_digit(index, value) == expected
