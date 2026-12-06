import string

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

def test_reverse_returns_chars_in_reverse_order():
    assert reverse('hello') == 'olleh'


def test_reverse_two_chars_swaps_them():
    assert reverse('ab') == 'ba'


def test_reverse_single_char_is_unchanged():
    assert reverse('a') == 'a'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_handles_unicode_chars():
    assert reverse('a\u00e9\u65e5') == '\u65e5\u00e9a'


def test_reverse_twice_is_identity():
    assert reverse(reverse('hello world')) == 'hello world'


@pytest.mark.parametrize('value', [None, 1, ['a', 'b'], b'ab'])
def test_reverse_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        reverse(value)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_documented_example():
    assert camel_case_to_snake('ThisIsACamelStringTest') == 'this_is_a_camel_case_string_test'


def test_camel_case_to_snake_custom_separator():
    assert camel_case_to_snake('ThisIsATest', separator='-') == 'this-is-a-test'


def test_camel_case_to_snake_already_snake_case_is_returned_unchanged():
    assert camel_case_to_snake('already_snake') == 'already_snake'


def test_camel_case_to_snake_lowercase_word_is_unchanged():
    assert camel_case_to_snake('word') == 'word'


def test_camel_case_to_snake_empty_string_returns_empty_string():
    assert camel_case_to_snake('') == ''


@pytest.mark.parametrize('value', [None, 1, ['ThisIsCamel'], b'ThisIsCamel'])
def test_camel_case_to_snake_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(value)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_documented_example():
    assert snake_case_to_camel('the_snake_is_green') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_lower_first_letter_when_requested():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'theSnakeIsGreen'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('the-snake-is-green', separator='-') == 'TheSnakeIsGreen'


def test_snake_case_to_camel_not_snake_case_is_returned_unchanged():
    assert snake_case_to_camel('TheSnake') == 'TheSnake'


def test_snake_case_to_camel_empty_string_is_returned_unchanged():
    assert snake_case_to_camel('') == ''


@pytest.mark.parametrize('value', [None, 1, ['the_snake'], b'the_snake'])
def test_snake_case_to_camel_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(value)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_uses_random_shuffle_in_place(monkeypatch):
    monkeypatch.setattr(manipulation.random, 'shuffle', lambda seq: seq.reverse())
    assert shuffle('abcd') == 'dcba'


def test_shuffle_identity_shuffle_returns_same_string(monkeypatch):
    monkeypatch.setattr(manipulation.random, 'shuffle', lambda seq: None)
    assert shuffle('hello') == 'hello'


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


def test_shuffle_preserves_multiset_of_chars():
    original = 'hello world'
    result = shuffle(original)
    assert isinstance(result, str)
    assert len(result) == len(original)
    assert sorted(result) == sorted(original)


@pytest.mark.parametrize('value', [None, 1, ['a', 'b'], b'ab'])
def test_shuffle_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        shuffle(value)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_its_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_preserves_inner_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_plain_text_is_unchanged():
    assert strip_html('plain text') == 'plain text'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


@pytest.mark.parametrize('value', [None, 1, ['<b>x</b>']])
def test_strip_html_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        strip_html(value)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_documented_example():
    raw = ' unprettified string ,, like this one,will be"prettified" .it\' s awesome! '
    assert prettify(raw) == 'Unprettified string, like this one, will be "prettified". It\'s awesome!'


def test_prettify_empty_string_returns_empty_string():
    assert prettify('') == ''


def test_prettify_capitalizes_first_letter():
    assert prettify('hello world') == 'Hello world'


def test_prettify_strips_surrounding_spaces():
    assert prettify('   hi   ') == 'Hi'


def test_prettify_collapses_multiple_spaces():
    assert prettify('hello    world') == 'Hello world'


def test_prettify_capitalizes_after_sentence_terminators():
    assert prettify('hi! how are you? fine.') == 'Hi! How are you? Fine.'


def test_prettify_removes_duplicate_commas():
    assert prettify('hello,,world') == 'Hello, world'


def test_prettify_preserves_email_address():
    assert prettify('contact john.doe@example.com now') == 'Contact john.doe@example.com now'


def test_prettify_preserves_url():
    assert prettify('see https://example.com/page now') == 'See https://example.com/page now'


def test_prettify_removes_space_before_percent_sign():
    assert prettify('100 %') == '100%'


def test_prettify_spaces_around_quoted_text():
    assert prettify('foo" bar"baz') == 'Foo "bar" baz'


def test_prettify_spaces_around_bracketed_text():
    assert prettify('foo(bar )baz') == 'Foo (bar) baz'


def test_prettify_fixes_saxon_genitive():
    assert prettify("Dave' s dog") == "Dave's dog"


@pytest.mark.parametrize('value', [None, 1, ['hello']])
def test_prettify_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        prettify(value)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

def test_asciify_documented_example():
    assert asciify('\u00e8\u00e9\u00f9\u00fa\u00f2\u00f3\u00e4\u00e5\u00eb\u00fd\u00f1\u00c5\u00c0\u00c1\u00c7\u00cc\u00cd\u00d1\u00d3\u00cb') == 'eeuuooaaeynAAACIINOE'


def test_asciify_ascii_string_is_unchanged():
    assert asciify('hello') == 'hello'


def test_asciify_empty_string_returns_empty_string():
    assert asciify('') == ''


def test_asciify_drops_unrepresentable_chars():
    assert asciify('\u65e5\u672c') == ''


def test_asciify_expands_compatibility_ligature():
    assert asciify('\ufb01') == 'fi'


@pytest.mark.parametrize('value', [None, 1, ['a']])
def test_asciify_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        asciify(value)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

def test_slugify_documented_example_with_punctuation():
    assert slugify('Top 10 Reasons To Love Dogs!!!') == 'top-10-reasons-to-love-dogs'


def test_slugify_documented_example_with_accents():
    assert slugify('M\u00f6nst\u00e9r M\u00e4gn\u00ebt') == 'monster-magnet'


def test_slugify_custom_separator():
    assert slugify('Hello World', separator='_') == 'hello_world'


def test_slugify_collapses_multiple_spaces_into_single_separator():
    assert slugify('Hello    World') == 'hello-world'


def test_slugify_strips_surrounding_spaces():
    assert slugify('  Hi  ') == 'hi'


def test_slugify_only_punctuation_returns_empty_string():
    assert slugify('!!!') == ''


def test_slugify_empty_string_returns_empty_string():
    assert slugify('') == ''


@pytest.mark.parametrize('value', [None, 1, ['hello']])
def test_slugify_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        slugify(value)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['true', 'TRUE', 'True', '1', 'yes', 'YES', 'y', 'Y'])
def test_booleanize_positive_values_return_true(value):
    assert booleanize(value) is True


@pytest.mark.parametrize('value', ['false', '0', 'no', 'n', 'nope', '', 'truthy'])
def test_booleanize_other_values_return_false(value):
    assert booleanize(value) is False


@pytest.mark.parametrize('value', [None, 1, True, ['true']])
def test_booleanize_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        booleanize(value)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_tabs_on_each_line():
    assert strip_margin('\tline 1\n\tline 2\n\tline 3\n') == 'line 1\nline 2\nline 3\n'


def test_strip_margin_removes_multiple_leading_tabs():
    assert strip_margin('\t\ta\n\tb') == 'a\nb'


def test_strip_margin_line_without_margin_is_unchanged():
    assert strip_margin('a\nb') == 'a\nb'


def test_strip_margin_preserves_trailing_newline():
    assert strip_margin('x\n') == 'x\n'


def test_strip_margin_empty_string_returns_empty_string():
    assert strip_margin('') == ''


@pytest.mark.parametrize('value', [None, 1, ['\tx']])
def test_strip_margin_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        strip_margin(value)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

_URLSAFE_B64_CHARS = set(string.ascii_letters + string.digits + '-_=')


def test_compress_decompress_roundtrip_simple_string():
    assert decompress(compress('hello')) == 'hello'


def test_compress_decompress_roundtrip_unicode_string():
    text = 'caf\u00e9 \u65e5\u672c \u00e0\u00e8\u00ec'
    assert decompress(compress(text)) == text


def test_compress_decompress_roundtrip_documented_example():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(original) == 169
    compressed = compress(original)
    assert decompress(compressed) == original


def test_compress_returns_shorter_string_for_repetitive_input():
    original = 'a' * 1000
    compressed = compress(original)
    assert isinstance(compressed, str)
    assert len(compressed) < 100


def test_compress_output_uses_urlsafe_alphabet():
    compressed = compress('The quick brown fox jumps over the lazy dog ' * 10)
    assert set(compressed) <= _URLSAFE_B64_CHARS
    assert '+' not in compressed
    assert '/' not in compressed


@pytest.mark.parametrize('level', [0, 1, 9])
def test_compress_valid_levels_roundtrip(level):
    text = 'repeat repeat repeat repeat'
    assert decompress(compress(text, compression_level=level)) == text


def test_compress_ascii_encoding_roundtrip():
    assert decompress(compress('plain ascii', encoding='ascii'), encoding='ascii') == 'plain ascii'


def test_compress_latin1_encoding_roundtrip():
    text = 'h\u00e9llo'
    assert decompress(compress(text, encoding='latin-1'), encoding='latin-1') == text


@pytest.mark.parametrize('level', [-1, 10, '9', 9.0, None])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError):
        compress('hello', compression_level=level)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        compress('')


def test_compress_none_encoding_raises_value_error():
    with pytest.raises(ValueError):
        compress('hello', encoding=None)


@pytest.mark.parametrize('value', [None, 1, b'bytes'])
def test_compress_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        compress(value)


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        decompress('')


def test_decompress_none_encoding_raises_value_error():
    with pytest.raises(ValueError):
        decompress(compress('hello'), encoding=None)


def test_decompress_invalid_base64_raises_value_error():
    # 'abc' is not valid base64 padding, binascii.Error is a ValueError subclass
    with pytest.raises(ValueError):
        decompress('abc')


@pytest.mark.parametrize('value', [None, 1, b'abc'])
def test_decompress_non_string_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        decompress(value)


# ---------------------------------------------------------------------------
# roman_encode
# ---------------------------------------------------------------------------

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
    (90, 'XC'),
    (100, 'C'),
    (400, 'CD'),
    (444, 'CDXLIV'),
    (500, 'D'),
    (900, 'CM'),
    (1000, 'M'),
    (1994, 'MCMXCIV'),
    (2020, 'MMXX'),
    (3888, 'MMMDCCCLXXXVIII'),
    (3999, 'MMMCMXCIX'),
])
def test_roman_encode_known_values(number, expected):
    assert roman_encode(number) == expected


def test_roman_encode_accepts_numeric_string():
    assert roman_encode('2020') == 'MMXX'


def test_roman_encode_string_and_int_agree():
    assert roman_encode('1994') == roman_encode(1994) == 'MCMXCIV'


@pytest.mark.parametrize('value', [0, -1, 4000, '0', '4000', 'abc', '', '12.5'])
def test_roman_encode_out_of_range_or_invalid_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

def test_roman_decode_single_unit_sign():
    assert roman_decode('I') == 1


def test_roman_decode_single_thousand_sign():
    assert roman_decode('M') == 1000


def test_roman_decode_additive_sequence():
    assert roman_decode('VII') == 7


def test_roman_decode_subtractive_pair():
    assert roman_decode('IX') == 9


def test_roman_decode_subtractive_iv():
    assert roman_decode('IV') == 4


def test_roman_decode_mixed_numeral():
    assert roman_decode('MCMXCIV') == 1994


def test_roman_decode_maximum_value():
    assert roman_decode('MMMCMXCIX') == 3999


def test_roman_decode_is_case_insensitive():
    assert roman_decode('mcmxciv') == 1994


@pytest.mark.parametrize('number', [1, 4, 9, 14, 40, 90, 400, 900, 1994, 2020, 3999])
def test_roman_decode_inverts_roman_encode(number):
    assert roman_decode(roman_encode(number)) == number


@pytest.mark.parametrize('value', ['', '   ', None, 42])
def test_roman_decode_empty_or_non_string_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)


@pytest.mark.parametrize('value', ['ABC', 'XIZ', 'hello'])
def test_roman_decode_invalid_token_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_decode(value)
