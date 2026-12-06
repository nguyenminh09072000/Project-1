import base64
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

def test_all_exports_exact_public_api():
    assert manipulation.__all__ == [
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
    ]


@pytest.mark.parametrize('name', manipulation.__all__)
def test_all_exports_are_callable(name):
    assert callable(getattr(manipulation, name))


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_simple_word():
    assert reverse('hello') == 'olleh'


def test_reverse_two_chars_swaps_them():
    assert reverse('ab') == 'ba'


def test_reverse_single_char_unchanged():
    assert reverse('a') == 'a'


def test_reverse_empty_string_returns_empty():
    assert reverse('') == ''


def test_reverse_preserves_spaces_and_punctuation():
    assert reverse('a b!') == '!b a'


@pytest.mark.parametrize('value', [None, 123, ['a', 'b'], b'ab'])
def test_reverse_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        reverse(value)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_lower_camel():
    assert camel_case_to_snake('camelCase') == 'camel_case'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('camelCase', separator='-') == 'camel-case'


def test_camel_case_to_snake_non_camel_returned_unchanged():
    assert camel_case_to_snake('snake_case_text') == 'snake_case_text'


@pytest.mark.parametrize('value', [None, 42, ['camelCase']])
def test_camel_case_to_snake_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(value)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_documented_example():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_non_snake_returned_unchanged():
    assert snake_case_to_camel('Hello World') == 'Hello World'


@pytest.mark.parametrize('value', [None, 42, ['the_snake']])
def test_snake_case_to_camel_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(value)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_uses_random_shuffle_result(monkeypatch):
    def reverse_in_place(lst):
        lst.reverse()

    monkeypatch.setattr(manipulation.random, 'shuffle', reverse_in_place)
    assert shuffle('abc') == 'cba'


def test_shuffle_result_is_permutation_of_input():
    original = 'hello world'
    result = shuffle(original)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string_returns_empty():
    assert shuffle('') == ''


@pytest.mark.parametrize('value', [None, 7, ['a']])
def test_shuffle_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        shuffle(value)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_preserves_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_unchanged():
    assert strip_html('no markup here') == 'no markup here'


def test_strip_html_empty_string_returns_empty():
    assert strip_html('') == ''


@pytest.mark.parametrize('value', [None, 42, ['<b>x</b>']])
def test_strip_html_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        strip_html(value)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_documented_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(raw) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_strips_surrounding_spaces_and_capitalizes():
    assert prettify('  hello  ') == 'Hello'


def test_prettify_capitalizes_after_sentence_end():
    assert prettify('hello. world') == 'Hello. World'


def test_prettify_percent_sign_attached_to_number():
    assert prettify('100 %') == '100%'


def test_prettify_empty_string_returns_empty():
    assert prettify('') == ''


def test_prettify_email_is_preserved():
    assert prettify('mail me at foo@bar.com') == 'Mail me at foo@bar.com'


@pytest.mark.parametrize('value', [None, 3, ['hello']])
def test_prettify_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        prettify(value)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_unchanged():
    assert asciify('Hello, World 123') == 'Hello, World 123'


def test_asciify_unrepresentable_chars_are_dropped():
    assert asciify('日本') == ''


def test_asciify_empty_string_returns_empty():
    assert asciify('') == ''


@pytest.mark.parametrize('value', [None, 1, ['é']])
def test_asciify_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        asciify(value)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_documented_example():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_transliterates_accents():
    assert slugify('Mönstér Mägnët') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_punctuation_run_becomes_single_separator():
    assert slugify('a!!!b') == 'a-b'


def test_slugify_only_punctuation_returns_empty():
    assert slugify('  --  ') == ''


def test_slugify_empty_string_returns_empty():
    assert slugify('') == ''


@pytest.mark.parametrize('value', [None, 5, ['hello']])
def test_slugify_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        slugify(value)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', 'nope', '', '2'])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('value', [None, 1, True, ['yes']])
def test_booleanize_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        booleanize(value)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_spaces_on_each_line():
    assert strip_margin('    line 1\n    line 2') == 'line 1\nline 2'


def test_strip_margin_removes_leading_tabs():
    assert strip_margin('\t\tfoo\n\tbar') == 'foo\nbar'


def test_strip_margin_line_without_margin_unchanged():
    assert strip_margin('no margin\n  indented') == 'no margin\nindented'


def test_strip_margin_empty_string_returns_empty():
    assert strip_margin('') == ''


@pytest.mark.parametrize('value', [None, 0, ['a']])
def test_strip_margin_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        strip_margin(value)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

def test_compress_output_matches_zlib_base64_pipeline():
    expected = base64.urlsafe_b64encode(zlib.compress(b'hello', 9)).decode('utf-8')
    assert compress('hello') == expected


def test_compress_output_is_url_safe():
    out = compress('?>?>~~~///+++ some text with symbols ???')
    assert '+' not in out
    assert '/' not in out


def test_decompress_round_trip_default_encoding():
    original = 'the quick brown fox ' * 5
    assert decompress(compress(original)) == original


def test_decompress_documented_style_repetitive_input_round_trip():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    compressed = compress(original)
    assert len(compressed) < len(original)
    assert decompress(compressed) == original


def test_compress_decompress_custom_encoding_round_trip():
    original = 'héllo wörld'
    compressed = compress(original, encoding='latin-1')
    assert decompress(compressed, encoding='latin-1') == original


@pytest.mark.parametrize('level', list(range(10)))
def test_compress_all_valid_levels_round_trip(level):
    original = 'level test ' * 10
    assert decompress(compress(original, compression_level=level)) == original


@pytest.mark.parametrize('level', [-1, 10, '5', 1.0, None])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError):
        compress('hello', compression_level=level)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


def test_compress_invalid_encoding_type_raises_value_error():
    with pytest.raises(ValueError):
        compress('hello', encoding=None)


@pytest.mark.parametrize('value', [None, 12, ['hello']])
def test_compress_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        compress(value)


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        decompress('')


def test_decompress_invalid_encoding_type_raises_value_error():
    with pytest.raises(ValueError):
        decompress(compress('hello'), encoding=None)


def test_decompress_non_zlib_payload_raises_zlib_error():
    payload = base64.urlsafe_b64encode(b'this is not zlib data').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(payload)


@pytest.mark.parametrize('value', [None, 12, ['abc']])
def test_decompress_non_string_raises_invalid_input(value):
    with pytest.raises(InvalidInputError):
        decompress(value)


# ---------------------------------------------------------------------------
# roman_encode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('number, expected', [
    (1, 'I'),
    (2, 'II'),
    (3, 'III'),
    (4, 'IV'),
    (5, 'V'),
    (6, 'VI'),
    (8, 'VIII'),
    (9, 'IX'),
    (10, 'X'),
    (14, 'XIV'),
    (40, 'XL'),
    (49, 'XLIX'),
    (50, 'L'),
    (90, 'XC'),
    (400, 'CD'),
    (500, 'D'),
    (888, 'DCCCLXXXVIII'),
    (900, 'CM'),
    (1000, 'M'),
    (1994, 'MCMXCIV'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_integer_values(number, expected):
    assert roman_encode(number) == expected


def test_roman_encode_documented_integer_example():
    assert roman_encode(37) == 'XXXVII'


def test_roman_encode_documented_string_example():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_string_input_with_digit_zero_in_tens():
    assert roman_encode('101') == 'CI'


@pytest.mark.parametrize('value', [0, -1, 4000, '0', '4000', '-5'])
def test_roman_encode_out_of_range_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


@pytest.mark.parametrize('value', ['', 'abc', '3.5', 3.5, None])
def test_roman_encode_invalid_input_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('numeral, expected', [
    ('I', 1),
    ('V', 5),
    ('X', 10),
    ('L', 50),
    ('C', 100),
    ('D', 500),
    ('M', 1000),
])
def test_roman_decode_single_symbols(numeral, expected):
    assert roman_decode(numeral) == expected


def test_roman_decode_lowercase_is_accepted():
    assert roman_decode('x') == 10


def test_roman_decode_subtractive_pair_iv():
    assert roman_decode('IV') == 4


def test_roman_decode_additive_pair_ii():
    assert roman_decode('II') == 2


def test_roman_decode_documented_example():
    assert roman_decode('VII') == 7


def test_roman_decode_complex_numeral():
    assert roman_decode('MCMXCIV') == 1994


def test_roman_decode_round_trip_with_encode():
    for number in (1, 9, 14, 40, 88, 444, 1999, 3999):
        assert roman_decode(roman_encode(number)) == number


@pytest.mark.parametrize('value', ['', None, 5])
def test_roman_decode_empty_or_non_string_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)


@pytest.mark.parametrize('value', ['Z', 'ABC'])
def test_roman_decode_invalid_token_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)
