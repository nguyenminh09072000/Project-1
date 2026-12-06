import pytest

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


# reverse

def test_reverse_documented_example():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_returns_same_char():
    assert reverse('a') == 'a'


def test_reverse_preserves_spaces_and_punctuation_positions():
    assert reverse('ab c!') == '!c ba'


def test_reverse_returns_str_type():
    assert isinstance(reverse('abc'), str)


# camel_case_to_snake

def test_camel_case_to_snake_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('ThisIsACamelStringTest', separator='-') == 'this-is-a-camel-case-string-test'


def test_camel_case_to_snake_returns_str_type():
    assert isinstance(camel_case_to_snake('ThisIsACamelStringTest'), str)


# snake_case_to_camel

def test_snake_case_to_camel_documented_example():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_default_uppercases_first_letter():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=True) == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lowercase_first_letter_when_disabled():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_custom_separator_lowercase_first():
    assert snake_case_to_camel('the-snake-is-green', upper_case_first=False, separator='-') == 'theSnakeIsGreen'


# shuffle

def test_shuffle_keeps_same_characters():
    original = 'hello world'
    assert sorted(shuffle(original)) == sorted(original)


def test_shuffle_keeps_same_length():
    original = 'hello world'
    assert len(shuffle(original)) == len(original)


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


def test_shuffle_single_char_returns_same_char():
    assert shuffle('x') == 'x'


def test_shuffle_returns_str_type():
    assert isinstance(shuffle('hello world'), str)


# strip_html

def test_strip_html_documented_example_removes_tag_content():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_true_preserves_content():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_keep_tag_content_false_is_default_behaviour():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=False) == 'test: '


def test_strip_html_string_without_html_is_unchanged():
    assert strip_html('no tags here') == 'no tags here'


# prettify

def test_prettify_documented_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    expected = 'Unprettified string, like this one, will be "prettified". It\'s awesome!'
    assert prettify(raw) == expected


def test_prettify_removes_leading_and_trailing_spaces():
    assert prettify('  hello world  ') == 'Hello world'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello    world') == 'Hello world'


def test_prettify_uppercases_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_uppercases_letter_after_dot():
    assert prettify('hello world.it is fine') == 'Hello world. It is fine'


def test_prettify_percentage_sign_not_preceded_by_space_after_number():
    assert prettify('100 %') == '100%'


def test_prettify_saxon_genitive_apostrophe_fixed():
    assert prettify("Dave' s dog") == "Dave's dog"


# asciify

def test_asciify_documented_example():
    assert asciify('èéùúòóäåëýñÅÀÁÇÌÍÑÓË') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_input_is_unchanged():
    assert asciify('abc XYZ 123') == 'abc XYZ 123'


def test_asciify_returns_str_type():
    assert isinstance(asciify('ó'), str)


# slugify

def test_slugify_documented_example_punctuation_and_case():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_documented_example_non_ascii():
    assert slugify('Mönstér Mägnët') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Top 10 Reasons', separator='_') == 'top_10_reasons'


def test_slugify_output_has_no_spaces():
    assert ' ' not in slugify('Top 10 Reasons To Love Dogs!!!')


def test_slugify_output_is_lowercase():
    result = slugify('Top 10 Reasons To Love Dogs!!!')
    assert result == result.lower()


# booleanize

@pytest.mark.parametrize('value', ['true', '1', 'yes', 'y'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['TRUE', 'Yes', 'Y', 'True'])
def test_booleanize_is_case_insensitive_for_positive_values(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['nope', 'false', '0', 'no', ''])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


# strip_margin

def test_strip_margin_documented_example():
    raw = '\n    line 1\n    line 2\n    line 3\n'
    expected = '\nline 1\nline 2\nline 3\n'
    assert strip_margin(raw) == expected


def test_strip_margin_string_without_margin_is_unchanged():
    assert strip_margin('line 1\nline 2') == 'line 1\nline 2'


# compress / decompress

def test_compress_returns_str_type():
    assert isinstance(compress('hello world'), str)


def test_compress_round_trip_restores_original():
    original = 'hello world'
    assert decompress(compress(original)) == original


def test_compress_round_trip_documented_example_text():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert decompress(compress(original)) == original


def test_compress_repetitive_text_is_shorter_than_original():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(compress(original)) < len(original)


def test_compress_round_trip_with_compression_level_zero():
    original = 'hello world hello world'
    assert decompress(compress(original, compression_level=0)) == original


def test_compress_round_trip_with_explicit_encoding():
    original = 'hello world'
    assert decompress(compress(original, encoding='utf-8'), encoding='utf-8') == original


def test_compress_round_trip_non_ascii_text():
    original = 'Mönstér Mägnët'
    assert decompress(compress(original)) == original


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


# roman_encode

def test_roman_encode_documented_example_integer():
    assert roman_encode(37) == 'XXXVIII'


def test_roman_encode_documented_example_string():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_string_and_integer_give_same_result():
    assert roman_encode('37') == roman_encode(37)


def test_roman_encode_lower_boundary_one():
    assert roman_encode(1) == 'I'


def test_roman_encode_subtractive_notation():
    assert roman_encode(4) == 'IV'


def test_roman_encode_upper_boundary_3999():
    assert roman_encode(3999) == 'MMMCMXCIX'


def test_roman_encode_returns_str_type():
    assert isinstance(roman_encode(37), str)


# roman_decode

def test_roman_decode_documented_example():
    assert roman_decode('VII') == 7


def test_roman_decode_documented_year_example():
    assert roman_decode('MMXX') == 2020


def test_roman_decode_upper_boundary_3999():
    assert roman_decode('MMMCMXCIX') == 3999


def test_roman_decode_returns_int_type():
    assert isinstance(roman_decode('VII'), int)


@pytest.mark.parametrize('number', [1, 4, 9, 37, 1994, 2020, 3999])
def test_roman_decode_inverts_roman_encode(number):
    assert roman_decode(roman_encode(number)) == number
