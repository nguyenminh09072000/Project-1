import base64
import binascii
import random
import string
import zlib

import pytest

import string_utils.manipulation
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

manip = string_utils.manipulation


# ---------------------------------------------------------------------------
# module surface
# ---------------------------------------------------------------------------

def test_module_exports_expected_public_api():
    assert len(manip.__all__) == 14
    assert set(manip.__all__) == {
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


# ---------------------------------------------------------------------------
# reverse
# ---------------------------------------------------------------------------

def test_reverse_returns_chars_in_reverse_order():
    assert reverse('hello') == 'olleh'


def test_reverse_empty_string_returns_empty_string():
    assert reverse('') == ''


def test_reverse_single_char_is_unchanged():
    assert reverse('a') == 'a'


def test_reverse_preserves_whitespace_and_punctuation():
    assert reverse('a b!') == '!b a'


@pytest.mark.parametrize('value', [None, 123, b'abc', ['a']])
def test_reverse_rejects_non_string(value):
    with pytest.raises(InvalidInputError):
        reverse(value)


# ---------------------------------------------------------------------------
# camel_case_to_snake
# ---------------------------------------------------------------------------

def test_camel_case_to_snake_returns_snake_input_unchanged():
    assert camel_case_to_snake('snake_case_string') == 'snake_case_string'


def test_camel_case_to_snake_returns_empty_string_unchanged():
    assert camel_case_to_snake('') == ''


def test_camel_case_to_snake_returns_input_with_spaces_unchanged():
    assert camel_case_to_snake('hello world') == 'hello world'


def test_camel_case_to_snake_applies_replace_regex_then_lowercases():
    # The conversion is CAMEL_CASE_REPLACE_RE.sub(lambda m: None, s).lower(); pin that exact composition.
    s = 'camelCaseString'
    expected = manip.CAMEL_CASE_REPLACE_RE.sub(lambda m: None, s).lower()
    assert camel_case_to_snake(s) == expected


def test_camel_case_to_snake_separator_argument_is_currently_ignored():
    # The replacement lambda returns None and never uses the separator.
    assert camel_case_to_snake('camelCaseString', separator='-') == camel_case_to_snake('camelCaseString')


def test_camel_case_to_snake_rejects_non_string():
    with pytest.raises(InvalidInputError):
        camel_case_to_snake(None)


# ---------------------------------------------------------------------------
# snake_case_to_camel
# ---------------------------------------------------------------------------

def test_snake_case_to_camel_returns_snake_input_unchanged():
    # Current code returns early when the input IS snake case (docstring suggests conversion; code does not).
    assert snake_case_to_camel('the_snake_is_green') == 'the_snake_is_green'


def test_snake_case_to_camel_returns_snake_input_unchanged_when_upper_case_first_false():
    assert snake_case_to_camel('the_snake_is_green', upper_case_first=False) == 'the_snake_is_green'


def test_snake_case_to_camel_title_cases_non_snake_single_token():
    # 'TheSnake' is not snake case; str.title() lowercases the rest of the token.
    assert snake_case_to_camel('TheSnake') == 'Thesnake'


def test_snake_case_to_camel_joins_title_cased_tokens():
    assert snake_case_to_camel('The_Snake') == 'TheSnake'


def test_snake_case_to_camel_skips_empty_tokens():
    assert snake_case_to_camel('The__Snake') == 'TheSnake'


def test_snake_case_to_camel_lowercases_first_token_when_upper_case_first_false():
    assert snake_case_to_camel('The_Snake', upper_case_first=False) == 'theSnake'


def test_snake_case_to_camel_custom_separator():
    assert snake_case_to_camel('The-Snake', separator='-') == 'TheSnake'


def test_snake_case_to_camel_empty_string_returns_empty_string():
    assert snake_case_to_camel('') == ''


def test_snake_case_to_camel_empty_string_without_upper_first_raises_index_error():
    # tokens is empty, so tokens[0] lookup fails
    with pytest.raises(IndexError):
        snake_case_to_camel('', upper_case_first=False)


def test_snake_case_to_camel_rejects_non_string():
    with pytest.raises(InvalidInputError):
        snake_case_to_camel(None)


# ---------------------------------------------------------------------------
# shuffle
# ---------------------------------------------------------------------------

def test_shuffle_delegates_to_random_shuffle_on_char_list(monkeypatch):
    calls = []

    def fake_shuffle(items):
        calls.append(list(items))
        items.reverse()

    monkeypatch.setattr(random, 'shuffle', fake_shuffle)

    assert shuffle('abc') == 'cba'
    assert calls == [['a', 'b', 'c']]


def test_shuffle_empty_string_returns_empty_string():
    assert shuffle('') == ''


@pytest.mark.parametrize('text', ['hello world', 'aaabbb', 'x', 'h\u00e9llo'])
def test_shuffle_keeps_same_characters_and_length(text):
    result = shuffle(text)
    assert len(result) == len(text)
    assert sorted(result) == sorted(text)


def test_shuffle_rejects_non_string():
    with pytest.raises(InvalidInputError):
        shuffle(None)


# ---------------------------------------------------------------------------
# strip_html
# ---------------------------------------------------------------------------

def test_strip_html_removes_tag_and_its_content_by_default():
    assert strip_html('test: <a href="foo/bar">click here</a>') == 'test: '


def test_strip_html_keep_tag_content_true_preserves_inner_text():
    assert strip_html('test: <a href="foo/bar">click here</a>', keep_tag_content=True) == 'test: click here'


def test_strip_html_keep_tag_content_false_equals_default():
    s = 'test: <a href="foo/bar">click here</a>'
    assert strip_html(s, keep_tag_content=False) == strip_html(s)


def test_strip_html_plain_text_is_unchanged():
    assert strip_html('plain text') == 'plain text'


def test_strip_html_empty_string_returns_empty_string():
    assert strip_html('') == ''


def test_strip_html_rejects_non_string():
    with pytest.raises(InvalidInputError):
        strip_html(None)


# ---------------------------------------------------------------------------
# prettify
# ---------------------------------------------------------------------------

def test_prettify_documented_example():
    raw = " unprettified string ,, like this one,will be\"prettified\" .it' s awesome! "
    expected = "Unprettified string, like this one, will be \"prettified\". It's awesome!"
    assert prettify(raw) == expected


def test_prettify_keeps_email_address_intact_and_restores_placeholders():
    result = prettify('write to john.doe@example.com today')
    assert result.count('john.doe@example.com') == 1
    assert '$' not in result


def test_prettify_rejects_non_string():
    with pytest.raises(InvalidInputError):
        prettify(None)


# ---------------------------------------------------------------------------
# asciify
# ---------------------------------------------------------------------------

# NOTE: the current implementation has the guard inverted (`if is_string(...)`),
# so every real string is rejected and the ascii conversion branch is unreachable.

@pytest.mark.parametrize('text', ['abc', '', '\u00e9\u00e0'])
def test_asciify_rejects_any_string_due_to_inverted_guard(text):
    with pytest.raises(InvalidInputError):
        asciify(text)


@pytest.mark.parametrize('value', [None, 123, b'abc'])
def test_asciify_non_string_fails_inside_unicodedata_normalize(value):
    with pytest.raises(TypeError):
        asciify(value)


# ---------------------------------------------------------------------------
# slugify
# ---------------------------------------------------------------------------

# NOTE: same inverted guard as asciify(); valid strings raise InvalidInputError.

@pytest.mark.parametrize('text', ['Top 10 Reasons To Love Dogs!!!', 'Mönstér Mägnët', ''])
def test_slugify_rejects_any_string_due_to_inverted_guard(text):
    with pytest.raises(InvalidInputError):
        slugify(text)


@pytest.mark.parametrize('value', [None, 123])
def test_slugify_non_string_fails_on_lower_attribute(value):
    with pytest.raises(AttributeError):
        slugify(value)


# ---------------------------------------------------------------------------
# booleanize
# ---------------------------------------------------------------------------

# NOTE: the return expression is `not in (...)`, so the positive tokens yield False
# and everything else yields True. This pins the current (inverted) behavior.

@pytest.mark.parametrize('text', ['true', '1', 'yes', 'y', 'TRUE', 'Yes', 'Y'])
def test_booleanize_positive_tokens_return_false(text):
    assert booleanize(text) is False


@pytest.mark.parametrize('text', ['false', '0', 'no', 'n', '', 'nope', ' true'])
def test_booleanize_other_strings_return_true(text):
    assert booleanize(text) is True


@pytest.mark.parametrize('value', [None, 1, True, b'yes'])
def test_booleanize_rejects_non_string(value):
    with pytest.raises(InvalidInputError):
        booleanize(value)


# ---------------------------------------------------------------------------
# strip_margin
# ---------------------------------------------------------------------------

def test_strip_margin_removes_leading_tab_indentation_per_line():
    assert strip_margin('\tline 1\n\tline 2') == 'line 1\nline 2'


def test_strip_margin_without_margins_is_unchanged():
    assert strip_margin('no margin here') == 'no margin here'


def test_strip_margin_preserves_newlines_only_input():
    assert strip_margin('\n\n') == '\n\n'


def test_strip_margin_empty_string_returns_empty_string():
    assert strip_margin('') == ''


def test_strip_margin_rejects_non_string():
    with pytest.raises(InvalidInputError):
        strip_margin(None)


# ---------------------------------------------------------------------------
# compress / decompress
# ---------------------------------------------------------------------------

def _expected_compress(text, encoding='utf-8', level=9):
    return base64.urlsafe_b64encode(zlib.compress(text.encode(encoding), level)).decode(encoding)


def test_compress_matches_zlib_and_base64_pipeline():
    assert compress('hello world') == _expected_compress('hello world')


def test_compress_default_level_is_nine():
    assert compress('hello world') == compress('hello world', compression_level=9)


@pytest.mark.parametrize('level', list(range(10)))
def test_compress_each_level_matches_pipeline_and_round_trips(level):
    text = 'the quick brown fox ' * 5
    out = compress(text, compression_level=level)
    assert out == _expected_compress(text, level=level)
    assert decompress(out) == text


def test_compress_output_uses_only_urlsafe_base64_characters():
    allowed = set(string.ascii_letters + string.digits + '-_=')
    out = compress('\u00ff\u00fe\u00fd' * 40)
    assert set(out) <= allowed


def test_compress_repetitive_input_shrinks_substantially():
    assert len(compress('a' * 1000)) < 100


def test_compress_docstring_example_shrinks_string_and_round_trips():
    original = ' '.join(['word n{}'.format(n) for n in range(20)])
    assert len(original) == 169
    compressed = compress(original)
    assert len(compressed) < len(original)
    assert decompress(compressed) == original


def test_compress_non_ascii_utf8_round_trip():
    text = 'h\u00e9llo \u4e16\u754c'
    assert decompress(compress(text)) == text


def test_compress_latin1_encoding_round_trip():
    text = '\u00e9t\u00e9'
    out = compress(text, encoding='latin-1')
    assert out == _expected_compress(text, encoding='latin-1')
    assert decompress(out, encoding='latin-1') == text


def test_decompress_with_wrong_encoding_reinterprets_bytes():
    # utf-8 bytes of 'é' are C3 A9, which latin-1 reads as two characters.
    out = compress('h\u00e9llo')
    assert decompress(out, encoding='latin-1') == 'h\u00c3\u00a9llo'


@pytest.mark.parametrize('level', [-1, 10, 9.5, '5', None])
def test_compress_invalid_compression_level_raises_value_error(level):
    with pytest.raises(ValueError, match='Invalid compression_level'):
        compress('abc', compression_level=level)


def test_compress_input_validation_runs_before_level_validation():
    with pytest.raises(InvalidInputError):
        compress(None, compression_level=99)
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        compress('', compression_level=99)


def test_compress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        compress('')


@pytest.mark.parametrize('value', [None, b'abc', 123])
def test_compress_rejects_non_string_input(value):
    with pytest.raises(InvalidInputError):
        compress(value)


def test_compress_invalid_encoding_type_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        compress('abc', encoding=None)


def test_compress_unencodable_char_for_ascii_raises_unicode_encode_error():
    with pytest.raises(UnicodeEncodeError):
        compress('\u00e9', encoding='ascii')


def test_decompress_empty_string_raises_value_error():
    with pytest.raises(ValueError, match='Input string cannot be empty'):
        decompress('')


@pytest.mark.parametrize('value', [None, b'abc', 123])
def test_decompress_rejects_non_string_input(value):
    with pytest.raises(InvalidInputError):
        decompress(value)


def test_decompress_invalid_encoding_type_raises_value_error():
    with pytest.raises(ValueError, match='Invalid encoding'):
        decompress('abc', encoding=None)


def test_decompress_bad_base64_padding_raises_binascii_error():
    with pytest.raises(binascii.Error):
        decompress('abc')


def test_decompress_non_alphabet_only_input_raises_zlib_error():
    # non-alphabet characters are discarded, leaving empty bytes
    with pytest.raises(zlib.error):
        decompress('!!!')


def test_decompress_valid_base64_but_not_zlib_raises_zlib_error():
    encoded = base64.urlsafe_b64encode(b'hello').decode('utf-8')
    with pytest.raises(zlib.error):
        decompress(encoded)


def test_decompress_non_utf8_payload_raises_unicode_decode_error():
    encoded = base64.urlsafe_b64encode(zlib.compress(b'\xff')).decode('utf-8')
    with pytest.raises(UnicodeDecodeError):
        decompress(encoded)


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
        (6, 'VI'),
        (8, 'VIII'),
        (9, 'IX'),
        (10, 'X'),
        (14, 'XIV'),
        (37, 'XXXVII'),
        (40, 'XL'),
        (44, 'XLIV'),
        (49, 'XLIX'),
        (58, 'LVIII'),
        (90, 'XC'),
        (99, 'XCIX'),
        (400, 'CD'),
        (444, 'CDXLIV'),
        (500, 'D'),
        (900, 'CM'),
        (1000, 'M'),
        (1994, 'MCMXCIV'),
        (2020, 'MMXX'),
        (3888, 'MMMDCCCLXXXVIII'),
        (3999, 'MMMCMXCIX'),
    ],
)
def test_roman_encode_int_values(number, expected):
    assert roman_encode(number) == expected


@pytest.mark.parametrize('text, expected', [('37', 'XXXVII'), ('2020', 'MMXX'), ('1', 'I'), ('3999', 'MMMCMXCIX')])
def test_roman_encode_string_values(text, expected):
    assert roman_encode(text) == expected


@pytest.mark.parametrize('number', [0, 4000])
def test_roman_encode_out_of_range_raises_value_error(number):
    with pytest.raises(ValueError, match='Input must be >= 1 and <= 3999'):
        roman_encode(number)


def test_roman_encode_negative_number_raises_value_error():
    with pytest.raises(ValueError):
        roman_encode(-1)


@pytest.mark.parametrize('value', ['abc', '', None, True, 3.5])
def test_roman_encode_invalid_input_raises_value_error(value):
    with pytest.raises(ValueError):
        roman_encode(value)


def test_roman_encode_invalid_type_message():
    with pytest.raises(ValueError, match='Invalid input, only strings or integers are allowed'):
        roman_encode('abc')


# private digit encoder, reached through the name-mangled class
_RN = manip.__RomanNumbers


@pytest.mark.parametrize(
    'index, value, expected',
    [
        (0, 0, ''),
        (0, 1, 'I'),
        (0, 3, 'III'),
        (0, 4, 'IV'),
        (0, 5, 'V'),
        (0, 8, 'VIII'),
        (0, 9, 'IX'),
        (1, 9, 'XC'),
        (2, 4, 'CD'),
        (2, 9, 'CM'),
        (3, 3, 'MMM'),
    ],
)
def test_roman_private_encode_digit(index, value, expected):
    assert _RN._RomanNumbers__encode_digit(index, value) == expected


# ---------------------------------------------------------------------------
# roman_decode
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    'text, expected',
    [
        ('I', 1),
        ('V', 5),
        ('X', 10),
        ('L', 50),
        ('C', 100),
        ('D', 500),
        ('M', 1000),
        ('IV', 4),
        ('IX', 9),
        ('XL', 40),
        ('XC', 90),
        ('CD', 400),
        ('CM', 900),
        ('VII', 7),
        ('XLII', 42),
        ('XXXVII', 37),
        ('MMXX', 2020),
        ('MCMXCIV', 1994),
        ('MMMCMXCIX', 3999),
        ('IIII', 4),
        ('VX', 5),
    ],
)
def test_roman_decode_values(text, expected):
    result = roman_decode(text)
    assert result == expected
    assert isinstance(result, int)


def test_roman_decode_is_case_insensitive():
    assert roman_decode('mcmxciv') == 1994


def test_roman_decode_invalid_token_raises_value_error():
    with pytest.raises(ValueError, match='Invalid token found: "B"'):
        roman_decode('ABC')


@pytest.mark.parametrize('value', ['', '   ', None, 123])
def test_roman_decode_empty_or_non_string_raises_value_error(value):
    with pytest.raises(ValueError, match='Input must be a non empty string'):
        roman_decode(value)


def test_roman_encode_decode_round_trip_for_every_valid_value():
    for n in range(1, 4000):
        assert roman_decode(roman_encode(n)) == n


# private sign lookup, reached through the name-mangled class
def test_roman_private_index_for_sign():
    assert _RN._RomanNumbers__index_for_sign('I') == 0
    assert _RN._RomanNumbers__index_for_sign('L') == 1
    assert _RN._RomanNumbers__index_for_sign('D') == 2
    assert _RN._RomanNumbers__index_for_sign('M') == 3
    with pytest.raises(ValueError, match='Invalid token found'):
        _RN._RomanNumbers__index_for_sign('Z')
