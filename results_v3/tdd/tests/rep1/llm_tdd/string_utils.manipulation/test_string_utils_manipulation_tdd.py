import pytest

from string_utils.manipulation import (
    reverse,
    camel_case_to_snake,
    snake_case_to_camel,
    shuffle,
    strip_html,
    prettify,
    asciify,
    slugify,
    booleanize,
    strip_margin,
    compress,
    decompress,
    roman_encode,
    roman_decode,
)


# ---------------------------------------------------------------- reverse

def test_reverse_documented_example():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_returns_same_char():
    assert reverse('a') == 'a'


def test_reverse_twice_returns_original():
    assert reverse(reverse('abc def')) == 'abc def'


# ------------------------------------------------------ camel_case_to_snake

def test_camel_case_to_snake_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('ThisIsACamelStringTest', separator='-') == \
        'this-is-a-camel-case-string-test'


# ------------------------------------------------------ snake_case_to_camel

def test_snake_case_to_camel_documented_example():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_upper_case_first_false():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


# ----------------------------------------------------------------- shuffle

def test_shuffle_preserves_characters_and_length():
    original = 'hello world'
    result = shuffle(original)
    assert isinstance(result, str)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


def test_shuffle_single_char_returns_same_char():
    assert shuffle('x') == 'x'


# ---------------------------------------------------------------- strip_html

def test_strip_html_removes_tag_and_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_true_preserves_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == \
        'test: click here'


def test_strip_html_plain_text_unchanged():
    assert strip_html('no markup here') == 'no markup here'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


# ------------------------------------------------------------------ prettify

def test_prettify_documented_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(raw) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_removes_leading_and_trailing_spaces():
    assert prettify('  hello world  ') == 'Hello world'


def test_prettify_capitalises_first_letter():
    assert prettify('hello') == 'Hello'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello    world') == 'Hello world'


def test_prettify_capitalises_after_sentence_end():
    assert prettify('hi. there! ok? yes') == 'Hi. There! Ok? Yes'


def test_prettify_arithmetic_operator_spacing():
    assert prettify('1+2') == '1 + 2'


def test_prettify_percentage_sign_attached_to_number():
    assert prettify('100 %') == '100%'


def test_prettify_saxon_genitive():
    assert prettify("Dave' s dog") == "Dave's dog"


# ------------------------------------------------------------------- asciify

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_unchanged():
    assert asciify('Hello, World 123') == 'Hello, World 123'


def test_asciify_empty_string_returns_empty_string():
    assert asciify('') == ''


# ------------------------------------------------------------------- slugify

def test_slugify_documented_punctuation_example():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_documented_accent_example():
    assert slugify('Mönstér Mägnët') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Top 10 Reasons', separator='_') == 'top_10_reasons'


# ---------------------------------------------------------------- booleanize

@pytest.mark.parametrize('value', ['true', '1', 'yes', 'y'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['TRUE', 'Yes', 'Y', 'True'])
def test_booleanize_is_case_insensitive(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['nope', 'false', '0', 'no', 'n'])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


def test_booleanize_empty_string_returns_false():
    assert booleanize('') is False


# --------------------------------------------------------------- strip_margin

def test_strip_margin_removes_left_indentation():
    raw = '\n                line 1\n                line 2\n                line 3\n'
    result = strip_margin(raw)
    assert isinstance(result, str)
    lines = result.splitlines()
    assert [line.strip() for line in lines if line.strip()] == ['line 1', 'line 2', 'line 3']
    for line in lines:
        assert not line.startswith(' ')


def test_strip_margin_text_without_indentation_unchanged():
    assert strip_margin('line 1\nline 2') == 'line 1\nline 2'


# -------------------------------------------------------- compress/decompress

def test_compress_decompress_round_trip_documented_text():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert decompress(compress(original)) == original


def test_compress_repetitive_text_is_shorter_than_input():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    compressed = compress(original)
    assert isinstance(compressed, str)
    assert len(compressed) < len(original)


@pytest.mark.parametrize('level', [0, 1, 9])
def test_compress_round_trip_for_compression_levels(level):
    original = 'the quick brown fox jumps over the lazy dog ' * 3
    assert decompress(compress(original, compression_level=level)) == original


def test_compress_decompress_round_trip_with_explicit_encoding():
    original = 'héllo wörld'
    assert decompress(compress(original, encoding='utf-8'), encoding='utf-8') == original


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


# ------------------------------------------------------------ roman_encode

def test_roman_encode_documented_integer_example():
    assert roman_encode(37) == 'XXXVIII'


def test_roman_encode_documented_string_example():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_lower_boundary():
    assert roman_encode(1) == 'I'


def test_roman_encode_subtractive_notation():
    assert roman_encode(4) == 'IV'


def test_roman_encode_upper_boundary():
    assert roman_encode(3999) == 'MMMCMXCIX'


# ------------------------------------------------------------ roman_decode

def test_roman_decode_documented_example():
    assert roman_decode('VII') == 7


def test_roman_decode_year_example():
    assert roman_decode('MMXX') == 2020


def test_roman_decode_upper_boundary():
    assert roman_decode('MMMCMXCIX') == 3999


@pytest.mark.parametrize('number', [1, 4, 37, 999, 2020, 3999])
def test_roman_decode_inverts_roman_encode(number):
    assert roman_decode(roman_encode(number)) == number
