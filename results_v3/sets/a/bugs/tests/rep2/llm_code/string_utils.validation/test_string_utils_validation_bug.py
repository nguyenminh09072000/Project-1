"""Regression tests for ``string_utils.validation``.

These tests pin the behaviour of the current implementation. Where the code
behaves unexpectedly (for example, ``is_full_string('')`` returns True, or the
``is_number`` guard is inverted), the test asserts that current behaviour and
carries a comment so the pinned value is not mistaken for intended behaviour.
"""

import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError


VISA_NUMBER = '4111111111111111'
MASTERCARD_NUMBER = '5555555555554444'
AMEX_NUMBER = '378282246310005'
DINERS_NUMBER = '30569309025904'
DISCOVER_NUMBER = '6011111111111117'
JCB_NUMBER = '3530111333300000'

UUID_STR = '6f8aa2f9-686c-4ac3-8766-5712354a04cf'
UUID_HEX = '6f8aa2f9686c4ac387665712354a04cf'

ISBN10_VALID = '1506715214'
ISBN13_VALID = '9780312498580'

EXPORTED_NAMES = [
    'is_string',
    'is_full_string',
    'is_number',
    'is_integer',
    'is_decimal',
    'is_url',
    'is_email',
    'is_credit_card',
    'is_camel_case',
    'is_snake_case',
    'is_json',
    'is_uuid',
    'is_ip_v4',
    'is_ip_v6',
    'is_ip',
    'is_isbn_10',
    'is_isbn_13',
    'is_isbn',
    'is_palindrome',
    'is_pangram',
    'is_isogram',
    'is_slug',
    'contains_html',
    'words_count',
]


# ---------------------------------------------------------------- __all__

def test_all_exports_exact_public_names():
    assert validation.__all__ == EXPORTED_NAMES
    assert len(validation.__all__) == 24


@pytest.mark.parametrize('name', EXPORTED_NAMES)
def test_all_names_resolve_to_callables(name):
    assert callable(getattr(validation, name))


# ---------------------------------------------------------------- is_string

def test_is_string_true_for_plain_str():
    assert validation.is_string('foo') is True


def test_is_string_true_for_empty_str():
    assert validation.is_string('') is True


def test_is_string_false_for_bytes():
    assert validation.is_string(b'foo') is False


@pytest.mark.parametrize('obj', [None, 1, 1.5, ['a'], {'a': 1}, ('a',)])
def test_is_string_false_for_non_str(obj):
    assert validation.is_string(obj) is False


def test_is_string_true_for_str_subclass():
    class MyStr(str):
        pass

    assert validation.is_string(MyStr('x')) is True


# ---------------------------------------------------------------- is_full_string

@pytest.mark.parametrize('value', ['hello', '', '   ', '\t'])
def test_is_full_string_returns_true_for_any_str(value):
    # Current behaviour: the `or` short-circuits on is_string(), so every str is True,
    # including '' and whitespace-only strings.
    assert validation.is_full_string(value) is True


@pytest.mark.parametrize('value', [None, 42, ['a']])
def test_is_full_string_raises_attribute_error_for_non_str(value):
    with pytest.raises(AttributeError):
        validation.is_full_string(value)


# ---------------------------------------------------------------- is_number

@pytest.mark.parametrize('value', ['42', '', '1 2 3', '-9.12', '1e3'])
def test_is_number_raises_invalid_input_error_for_any_str(value):
    # The isinstance guard is inverted, so every str is rejected.
    with pytest.raises(InvalidInputError):
        validation.is_number(value)


@pytest.mark.parametrize('value', [42, 1.5, None])
def test_is_number_raises_type_error_for_non_str(value):
    with pytest.raises(TypeError):
        validation.is_number(value)


# ---------------------------------------------------------------- is_integer / is_decimal

@pytest.mark.parametrize('value', ['42', '42.0', ''])
def test_is_integer_raises_invalid_input_error_for_str(value):
    with pytest.raises(InvalidInputError):
        validation.is_integer(value)


def test_is_integer_raises_type_error_for_int():
    with pytest.raises(TypeError):
        validation.is_integer(42)


@pytest.mark.parametrize('value', ['42.0', '42', ''])
def test_is_decimal_raises_invalid_input_error_for_str(value):
    with pytest.raises(InvalidInputError):
        validation.is_decimal(value)


def test_is_decimal_raises_type_error_for_none():
    with pytest.raises(TypeError):
        validation.is_decimal(None)


# ---------------------------------------------------------------- is_url

def test_is_url_accepts_http_url():
    assert validation.is_url('http://www.mysite.com') is True


def test_is_url_accepts_https_url():
    assert validation.is_url('https://mysite.com') is True


def test_is_url_rejects_leading_dot_host():
    assert validation.is_url('.mysite.com') is False


def test_is_url_allowed_schemes_matching_returns_true():
    assert validation.is_url('http://www.mysite.com', ['http']) is True


def test_is_url_allowed_schemes_not_matching_returns_false():
    assert validation.is_url('http://www.mysite.com', ['ftp']) is False


def test_is_url_allowed_schemes_is_prefix_match():
    # 'https://...'.startswith('http') is True, so an 'https' URL passes ['http'].
    assert validation.is_url('https://mysite.com', ['http']) is True


def test_is_url_empty_allowed_schemes_list_is_ignored():
    assert validation.is_url('http://www.mysite.com', []) is True


def test_is_url_none_allowed_schemes_is_ignored():
    assert validation.is_url('http://www.mysite.com', None) is True


def test_is_url_invalid_url_false_even_when_scheme_allowed():
    assert validation.is_url('.mysite.com', ['http']) is False


def test_is_url_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_url(None)


# ---------------------------------------------------------------- is_email

def test_is_email_accepts_simple_address():
    assert validation.is_email('my.email@the-provider.com') is True


def test_is_email_accepts_quoted_local_part_with_space():
    assert validation.is_email('"john doe"@example.com') is True


def test_is_email_accepts_escaped_space_in_local_part():
    assert validation.is_email('john\\ doe@example.com') is True


def test_is_email_accepts_escaped_at_sign_inside_quotes():
    # Multiple '@' signs: the fallback path replaces the quoted '@' and revalidates.
    assert validation.is_email('"a@b"@example.com') is True


@pytest.mark.parametrize(
    'value',
    [
        '',
        '@gmail.com',
        'a@b@c.com',
        '.user@example.com',
        'user.@example.com',
        'us..er@example.com',
    ],
)
def test_is_email_rejects_invalid_addresses(value):
    assert validation.is_email(value) is False


def test_is_email_rejects_local_part_longer_than_64():
    assert validation.is_email('a' * 65 + '@example.com') is False


def test_is_email_rejects_tail_longer_than_255():
    assert validation.is_email('user@' + 'a' * 256) is False


def test_is_email_rejects_total_length_over_320():
    assert validation.is_email('a' * 200 + '@' + 'b' * 200) is False


def test_is_email_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_email(None)


# ---------------------------------------------------------------- is_credit_card

@pytest.mark.parametrize(
    'number',
    [VISA_NUMBER, MASTERCARD_NUMBER, AMEX_NUMBER, DINERS_NUMBER, DISCOVER_NUMBER, JCB_NUMBER],
)
def test_is_credit_card_any_type_accepts_known_numbers(number):
    assert validation.is_credit_card(number) is True


def test_is_credit_card_any_type_rejects_unknown_number():
    assert validation.is_credit_card('1234') is False


def test_is_credit_card_any_type_rejects_empty_string():
    assert validation.is_credit_card('') is False


def test_is_credit_card_empty_card_type_checks_any_type():
    assert validation.is_credit_card(VISA_NUMBER, '') is True


@pytest.mark.parametrize(
    'card_type, number',
    [
        ('VISA', VISA_NUMBER),
        ('MASTERCARD', MASTERCARD_NUMBER),
        ('AMERICAN_EXPRESS', AMEX_NUMBER),
        ('DINERS_CLUB', DINERS_NUMBER),
        ('DISCOVER', DISCOVER_NUMBER),
        ('JCB', JCB_NUMBER),
    ],
)
def test_is_credit_card_with_matching_type_returns_false(card_type, number):
    # Current behaviour: the typed branch returns `match(...) is None`, so a
    # matching number yields False.
    assert validation.is_credit_card(number, card_type) is False


def test_is_credit_card_with_mismatched_type_returns_true():
    # Same inverted check: a non-matching number yields True for the typed branch.
    assert validation.is_credit_card(VISA_NUMBER, 'MASTERCARD') is True


def test_is_credit_card_typed_check_of_non_number_returns_true():
    assert validation.is_credit_card('abc', 'VISA') is True


def test_is_credit_card_typed_check_of_empty_string_returns_true():
    # '' passes is_full_string() and does not match VISA, so the inverted check gives True.
    assert validation.is_credit_card('', 'VISA') is True


def test_is_credit_card_unknown_type_raises_key_error():
    with pytest.raises(KeyError, match='Invalid card type'):
        validation.is_credit_card(VISA_NUMBER, 'BOGUS')


def test_is_credit_card_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_credit_card(None)


# ---------------------------------------------------------------- is_camel_case

def test_is_camel_case_accepts_pascal_case():
    assert validation.is_camel_case('MyString') is True


@pytest.mark.parametrize('value', ['mystring', 'MYSTRING', '1MyString', 'My_String', 'My String'])
def test_is_camel_case_rejects_invalid(value):
    assert validation.is_camel_case(value) is False


def test_is_camel_case_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_camel_case(None)


# ---------------------------------------------------------------- is_snake_case

def test_is_snake_case_default_separator_accepts_underscores():
    assert validation.is_snake_case('foo_bar_baz') is True


def test_is_snake_case_default_separator_rejects_single_word():
    assert validation.is_snake_case('foo') is False


def test_is_snake_case_default_separator_rejects_dash():
    assert validation.is_snake_case('foo-bar') is False


def test_is_snake_case_dash_separator_accepts_dashes():
    assert validation.is_snake_case('foo-bar', '-') is True


def test_is_snake_case_dash_separator_rejects_underscores():
    assert validation.is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_accepts_matching_sign():
    assert validation.is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_rejects_other_sign():
    assert validation.is_snake_case('foo_bar', '.') is False


def test_is_snake_case_custom_separator_is_case_insensitive():
    assert validation.is_snake_case('Foo.Bar', '.') is True


def test_is_snake_case_custom_separator_prefix_match_quirk():
    # The generic template has no end anchor, so a valid prefix is enough.
    assert validation.is_snake_case('foo.bar_baz', '.') is True


def test_is_snake_case_empty_string_is_false():
    assert validation.is_snake_case('') is False


def test_is_snake_case_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_snake_case(None)


# ---------------------------------------------------------------- is_json

@pytest.mark.parametrize(
    'value',
    ['{"name": "Peter"}', '[1, 2, 3]', '{}', '[]'],
)
def test_is_json_accepts_object_and_array(value):
    assert validation.is_json(value) is True


@pytest.mark.parametrize(
    'value',
    ['{nope}', '42', '"text"', '{"a": 1', '   ', ''],
)
def test_is_json_rejects_invalid_or_non_container(value):
    assert validation.is_json(value) is False


def test_is_json_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_json(None)


# ---------------------------------------------------------------- is_uuid

def test_is_uuid_accepts_dashed_uuid():
    assert validation.is_uuid(UUID_STR) is True


def test_is_uuid_rejects_hex_by_default():
    assert validation.is_uuid(UUID_HEX) is False


def test_is_uuid_allow_hex_accepts_hex():
    assert validation.is_uuid(UUID_HEX, allow_hex=True) is True


def test_is_uuid_allow_hex_still_accepts_dashed():
    assert validation.is_uuid(UUID_STR, allow_hex=True) is True


def test_is_uuid_accepts_uuid_object():
    assert validation.is_uuid(uuid.UUID(UUID_STR)) is True


def test_is_uuid_rejects_truncated_hex_with_allow_hex():
    assert validation.is_uuid(UUID_HEX[:-1], allow_hex=True) is False


def test_is_uuid_rejects_truncated_dashed():
    assert validation.is_uuid(UUID_STR[:-1]) is False


@pytest.mark.parametrize('value', ['', 'not-a-uuid', None, 123])
def test_is_uuid_rejects_non_uuid_values(value):
    # Non-str values are cast with str(); None becomes 'None' and 123 becomes '123'.
    assert validation.is_uuid(value) is False


# ---------------------------------------------------------------- is_ip_v4

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255'])
def test_is_ip_v4_accepts_valid_addresses(value):
    assert validation.is_ip_v4(value) is True


@pytest.mark.parametrize('value', ['255.200.100.999', '256.1.1.1', 'nope', '1.2.3', ''])
def test_is_ip_v4_rejects_invalid_addresses(value):
    assert validation.is_ip_v4(value) is False


def test_is_ip_v4_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_ip_v4(None)


# ---------------------------------------------------------------- is_ip_v6

def test_is_ip_v6_accepts_valid_address():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize(
    'value',
    ['2001:db8:85a3:0000:0000:8a2e:370:?', 'nope', ''],
)
def test_is_ip_v6_returns_true_for_any_non_empty_check_quirk(value):
    # Current behaviour: `is_full_string(x) or ...` is True for every str.
    assert validation.is_ip_v6(value) is True


def test_is_ip_v6_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_ip_v6(None)


# ---------------------------------------------------------------- is_ip

def test_is_ip_accepts_v4_address():
    assert validation.is_ip('255.200.100.75') is True


def test_is_ip_accepts_v6_address():
    assert validation.is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', ['1.2.3', '', 'nope'])
def test_is_ip_returns_true_for_any_str_quirk(value):
    # Current behaviour: is_ip_v6() short-circuits to True for every str.
    assert validation.is_ip(value) is True


def test_is_ip_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_ip(None)


# ---------------------------------------------------------------- ISBN checker helper

def _checker_cls():
    return getattr(validation, '__ISBNChecker')


def test_isbn_checker_normalize_strips_hyphens():
    assert _checker_cls()('150-6715214').input_string == '1506715214'


def test_isbn_checker_no_normalize_keeps_hyphens():
    assert _checker_cls()('150-6715214', normalize=False).input_string == '150-6715214'


def test_isbn_checker_rejects_non_string():
    with pytest.raises(InvalidInputError):
        _checker_cls()(123)


def test_isbn_checker_is_isbn_10_true_for_valid():
    assert _checker_cls()(ISBN10_VALID).is_isbn_10() is True


def test_isbn_checker_is_isbn_10_false_for_bad_checksum():
    assert _checker_cls()('1506715215').is_isbn_10() is False


def test_isbn_checker_is_isbn_10_false_for_wrong_length():
    assert _checker_cls()('123456789').is_isbn_10() is False


def test_isbn_checker_is_isbn_10_false_for_x_check_digit():
    # int('X') raises ValueError, which is caught and turned into False.
    assert _checker_cls()('150671521X').is_isbn_10() is False


def test_isbn_checker_is_isbn_13_true_for_valid():
    assert _checker_cls()(ISBN13_VALID).is_isbn_13() is True


def test_isbn_checker_is_isbn_13_false_for_bad_checksum():
    assert _checker_cls()('9780312498581').is_isbn_13() is False


def test_isbn_checker_is_isbn_13_false_for_wrong_length():
    assert _checker_cls()(ISBN10_VALID).is_isbn_13() is False


def test_isbn_checker_is_isbn_13_false_for_non_digit():
    assert _checker_cls()('978031249858X').is_isbn_13() is False


# ---------------------------------------------------------------- is_isbn_10

def test_is_isbn_10_accepts_valid():
    assert validation.is_isbn_10(ISBN10_VALID) is True


def test_is_isbn_10_accepts_hyphenated_by_default():
    assert validation.is_isbn_10('150-6715214') is True


def test_is_isbn_10_rejects_hyphenated_without_normalize():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_rejects_bad_checksum():
    assert validation.is_isbn_10('1506715215') is False


def test_is_isbn_10_rejects_x_check_digit():
    assert validation.is_isbn_10('150671521X') is False


def test_is_isbn_10_rejects_thirteen_digits():
    assert validation.is_isbn_10(ISBN13_VALID) is False


def test_is_isbn_10_rejects_empty():
    assert validation.is_isbn_10('') is False


def test_is_isbn_10_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(None)


# ---------------------------------------------------------------- is_isbn_13

def test_is_isbn_13_accepts_valid():
    assert validation.is_isbn_13(ISBN13_VALID) is True


def test_is_isbn_13_accepts_hyphenated_by_default():
    assert validation.is_isbn_13('978-0312498580') is True


def test_is_isbn_13_rejects_hyphenated_without_normalize():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_rejects_bad_checksum():
    assert validation.is_isbn_13('9780312498581') is False


def test_is_isbn_13_rejects_ten_digits():
    assert validation.is_isbn_13(ISBN10_VALID) is False


def test_is_isbn_13_rejects_non_digit():
    assert validation.is_isbn_13('978031249858X') is False


def test_is_isbn_13_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(None)


# ---------------------------------------------------------------- is_isbn

def test_is_isbn_accepts_isbn_13():
    assert validation.is_isbn(ISBN13_VALID) is True


def test_is_isbn_accepts_isbn_10():
    assert validation.is_isbn(ISBN10_VALID) is True


def test_is_isbn_accepts_hyphenated_isbn_10():
    assert validation.is_isbn('150-6715214') is True


def test_is_isbn_rejects_bad_checksum():
    assert validation.is_isbn('1506715215') is False


def test_is_isbn_rejects_empty():
    assert validation.is_isbn('') is False


def test_is_isbn_none_raises_invalid_input_error():
    with pytest.raises(InvalidInputError):
        validation.is_isbn(None)


# ---------------------------------------------------------------- is_palindrome

@pytest.mark.parametrize('value', ['LOL', 'a', 'racecar'])
def test_is_palindrome_accepts_palindromes(value):
    assert validation.is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab'])
def test_is_palindrome_rejects_non_palindromes(value):
    assert validation.is_palindrome(value) is False


def test_is_palindrome_ignore_case_accepts_mixed_case():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_still_rejects_non_palindrome():
    assert validation.is_palindrome('ROTFL', ignore_case=True) is False


def test_is_palindrome_spaces_matter_by_default():
    assert validation.is_palindrome('never odd or even') is False


def test_is_palindrome_ignore_spaces_accepts_spaced_palindrome():
    assert validation.is_palindrome('never odd or even', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_together():
    assert validation.is_palindrome('Never Odd Or Even', ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_empty_string_is_true():
    # '' passes is_full_string() and the loop body never runs.
    assert validation.is_palindrome('') is True


def test_is_palindrome_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_palindrome(None)


# ---------------------------------------------------------------- is_pangram

def test_is_pangram_accepts_lowercase_pangram():
    assert validation.is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_rejects_non_pangram():
    assert validation.is_pangram('hello world') is False


def test_is_pangram_is_case_sensitive():
    # Current behaviour: only lowercase letters are checked against the set.
    assert validation.is_pangram('THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG') is False


def test_is_pangram_missing_one_letter_is_false():
    assert validation.is_pangram('The quick brown fo jumps over the lazy dog') is False


def test_is_pangram_empty_string_is_false():
    assert validation.is_pangram('') is False


def test_is_pangram_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_pangram(None)


# ---------------------------------------------------------------- is_isogram

def test_is_isogram_accepts_isogram():
    assert validation.is_isogram('dermatoglyphics') is True


def test_is_isogram_rejects_repeated_letters():
    assert validation.is_isogram('hello') is False


def test_is_isogram_is_case_sensitive():
    assert validation.is_isogram('Aa') is True


def test_is_isogram_empty_string_is_true():
    assert validation.is_isogram('') is True


def test_is_isogram_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_isogram(None)


# ---------------------------------------------------------------- is_slug

@pytest.mark.parametrize('value', ['my-blog-post-title', 'a', 'abc123'])
def test_is_slug_accepts_default_slugs(value):
    assert validation.is_slug(value) is True


@pytest.mark.parametrize('value', ['My blog post title', 'a-', '-a', '', 'my_blog'])
def test_is_slug_rejects_invalid_default_slugs(value):
    assert validation.is_slug(value) is False


def test_is_slug_custom_underscore_separator_accepts():
    assert validation.is_slug('my_blog', '_') is True


def test_is_slug_custom_underscore_separator_rejects_dash():
    assert validation.is_slug('my-blog', '_') is False


def test_is_slug_regex_special_separator_is_escaped():
    assert validation.is_slug('my.blog', '.') is True


def test_is_slug_regex_special_separator_rejects_other_sign():
    assert validation.is_slug('my-blog', '.') is False


def test_is_slug_none_raises_attribute_error():
    with pytest.raises(AttributeError):
        validation.is_slug(None)


# ---------------------------------------------------------------- contains_html

def test_contains_html_detects_tag():
    assert validation.contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_detects_anchor_tag():
    assert validation.contains_html('<a href="x">link</a>') is True


def test_contains_html_plain_text_is_false():
    assert validation.contains_html('my string is not bold') is False


def test_contains_html_empty_string_is_false():
    assert validation.contains_html('') is False


@pytest.mark.parametrize('value', [None, 123, b'<b>x</b>'])
def test_contains_html_non_str_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        validation.contains_html(value)


# ---------------------------------------------------------------- words_count

def test_words_count_space_separated():
    assert validation.words_count('hello world') == 2


def test_words_count_punctuation_separated():
    assert validation.words_count('one,two,three.stop') == 4


def test_words_count_punctuation_only_is_zero():
    assert validation.words_count('! @ # % ... []') == 0


def test_words_count_empty_string_is_zero():
    assert validation.words_count('') == 0


def test_words_count_whitespace_only_is_zero():
    assert validation.words_count('   ') == 0


def test_words_count_counts_numbers_as_words():
    assert validation.words_count('42 apples') == 2


@pytest.mark.parametrize('value', [None, 123, ['hello']])
def test_words_count_non_str_raises_invalid_input_error(value):
    with pytest.raises(InvalidInputError):
        validation.words_count(value)


# ---------------------------------------------------------------- guard consistency

@pytest.mark.parametrize(
    'func_name',
    [
        'is_full_string',
        'is_url',
        'is_email',
        'is_credit_card',
        'is_camel_case',
        'is_snake_case',
        'is_json',
        'is_ip_v4',
        'is_ip_v6',
        'is_ip',
        'is_palindrome',
        'is_pangram',
        'is_isogram',
        'is_slug',
    ],
)
def test_is_full_string_guarded_functions_raise_on_none(func_name):
    with pytest.raises(AttributeError):
        getattr(validation, func_name)(None)
