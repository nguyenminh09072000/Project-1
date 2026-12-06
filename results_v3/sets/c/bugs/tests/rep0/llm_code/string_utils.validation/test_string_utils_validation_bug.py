import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError


# ---------------------------------------------------------------------------
# Module surface
# ---------------------------------------------------------------------------

def test_module_all_exact_public_api_list():
    assert validation.__all__ == [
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


def test_module_all_names_resolve_to_callables():
    for name in validation.__all__:
        assert callable(getattr(validation, name)), name


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

def test_is_string_true_for_str_values():
    assert validation.is_string('foo') is True
    assert validation.is_string('') is True
    assert validation.is_string('   ') is True


@pytest.mark.parametrize('value', [b'foo', None, 1, 1.5, ['a'], {'a': 1}, ('a',)])
def test_is_string_false_for_non_str(value):
    assert validation.is_string(value) is False


# ---------------------------------------------------------------------------
# is_full_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['', ' ', '\t\n ', None, 123, b'abc'])
def test_is_full_string_false_cases(value):
    assert validation.is_full_string(value) is False


@pytest.mark.parametrize('value', ['hello', ' a ', 'x'])
def test_is_full_string_true_cases(value):
    assert validation.is_full_string(value) is True


# ---------------------------------------------------------------------------
# is_number
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '+1', '-2', '-3.3', '19.99', '1e3', '1e5'])
def test_is_number_valid(value):
    assert validation.is_number(value) is True


@pytest.mark.parametrize('value', ['', 'abc', '1 2 3'])
def test_is_number_invalid(value):
    assert validation.is_number(value) is False


@pytest.mark.parametrize('value', [None, 42, 3.5, b'42', ['4']])
def test_is_number_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        validation.is_number(value)


# ---------------------------------------------------------------------------
# is_integer / is_decimal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '-7', '+1', '1e3'])
def test_is_integer_true(value):
    # scientific notation without a dot is accepted as an integer by the implementation
    assert validation.is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '-9.12', 'abc', ''])
def test_is_integer_false(value):
    assert validation.is_integer(value) is False


def test_is_integer_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.is_integer(42)


@pytest.mark.parametrize('value', ['42.0', '-9.12'])
def test_is_decimal_true(value):
    assert validation.is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e3', 'abc', ''])
def test_is_decimal_false(value):
    assert validation.is_decimal(value) is False


def test_is_decimal_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.is_decimal(None)


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_valid_without_scheme_filter(value):
    assert validation.is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', '   ', None, 123])
def test_is_url_invalid_inputs(value):
    assert validation.is_url(value) is False


def test_is_url_empty_scheme_list_behaves_like_none():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=[]) is True


def test_is_url_allowed_scheme_match():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=['http']) is True


def test_is_url_allowed_scheme_mismatch():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=['ftp']) is False


def test_is_url_allowed_scheme_prefix_match_accepts_https_for_http():
    # implementation uses startswith(), so 'https://...' also matches the scheme 'http'
    assert validation.is_url('https://mysite.com', allowed_schemes=['http']) is True


def test_is_url_allowed_scheme_any_of_list():
    assert validation.is_url('http://www.mysite.com', allowed_schemes=['ftp', 'http']) is True


def test_is_url_invalid_url_with_scheme_filter_is_false():
    assert validation.is_url('.mysite.com', allowed_schemes=['http']) is False


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'my.email@the-provider.com',
    'john@example.com',
    'john\\ doe@example.com',
    '"john doe"@example.com',
    'a' * 64 + '@example.com',
    'a' * 251 + '.com' if False else 'x@' + 'a' * 251 + '.com',
])
def test_is_email_valid(value):
    assert validation.is_email(value) is True


@pytest.mark.parametrize('value', [
    '@gmail.com',
    '.john@example.com',
    'john.@example.com',
    'john..doe@example.com',
    'a' * 65 + '@example.com',
    'x@' + 'a' * 256,
    'a b@example.com',
    'a@b@example.com',
    '',
    ' ',
    '.',
])
def test_is_email_invalid(value):
    assert validation.is_email(value) is False


def test_is_email_overlong_whitespace_string_rejected_by_length_precheck():
    assert validation.is_email(' ' * 321) is False


def test_is_email_escaped_at_sign_inside_quotes_is_accepted():
    # multiple '@' signs, but the extra one is inside quotes: borderline valid branch
    assert validation.is_email('"a@b"@example.com') is True


@pytest.mark.parametrize('value', [None, 123])
def test_is_email_non_string_raises_type_error(value):
    # len() is evaluated on non-strings in the precheck and raises TypeError
    with pytest.raises(TypeError):
        validation.is_email(value)


# ---------------------------------------------------------------------------
# is_credit_card
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['', '   ', None, 12345])
def test_is_credit_card_empty_or_non_string_false(value):
    assert validation.is_credit_card(value) is False


def test_is_credit_card_without_type_accepts_any_full_string():
    # implementation always returns True at the end of the no-type loop
    assert validation.is_credit_card('4111111111111111') is True
    assert validation.is_credit_card('abc') is True


def test_is_credit_card_visa_match():
    assert validation.is_credit_card('4111111111111111', card_type='VISA') is True


def test_is_credit_card_mastercard_match():
    assert validation.is_credit_card('5105105105105100', card_type='MASTERCARD') is True


def test_is_credit_card_visa_rejects_mastercard_number():
    assert validation.is_credit_card('5105105105105100', card_type='VISA') is False


def test_is_credit_card_mastercard_rejects_visa_number():
    assert validation.is_credit_card('4111111111111111', card_type='MASTERCARD') is False


def test_is_credit_card_typed_rejects_garbage():
    assert validation.is_credit_card('abc', card_type='VISA') is False


def test_is_credit_card_invalid_card_type_raises_key_error():
    with pytest.raises(KeyError, match='Invalid card type "FOO"'):
        validation.is_credit_card('4111111111111111', card_type='FOO')


def test_is_credit_card_card_type_is_case_sensitive():
    with pytest.raises(KeyError):
        validation.is_credit_card('4111111111111111', card_type='visa')


def test_is_credit_card_invalid_card_type_not_checked_for_empty_input():
    # the full-string precheck returns before the card type is validated
    assert validation.is_credit_card('', card_type='FOO') is False
    assert validation.is_credit_card(None, card_type='FOO') is False


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------

def test_is_camel_case_true():
    assert validation.is_camel_case('MyString') is True


@pytest.mark.parametrize('value', ['mystring', 'My String', '', None, 123])
def test_is_camel_case_false(value):
    assert validation.is_camel_case(value) is False


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo_bar_baz', 'foo_bar'])
def test_is_snake_case_default_separator_true(value):
    assert validation.is_snake_case(value) is True


@pytest.mark.parametrize('value', ['foo', 'foo-bar', '', None, 123])
def test_is_snake_case_default_separator_false(value):
    assert validation.is_snake_case(value) is False


def test_is_snake_case_dash_separator_true():
    assert validation.is_snake_case('foo-bar-baz', separator='-') is True


def test_is_snake_case_dash_separator_rejects_underscore():
    assert validation.is_snake_case('foo_bar', separator='-') is False


def test_is_snake_case_custom_separator_true():
    assert validation.is_snake_case('foo.bar', separator='.') is True


def test_is_snake_case_custom_separator_rejects_other_separator():
    assert validation.is_snake_case('foo_bar', separator='.') is False


def test_is_snake_case_custom_separator_requires_separator():
    assert validation.is_snake_case('foo', separator='.') is False


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['{"name": "Peter"}', '[1, 2, 3]'])
def test_is_json_valid(value):
    assert validation.is_json(value) is True


@pytest.mark.parametrize('value', [
    '{nope}',
    '{"a": }',
    '[1, 2',
    '"abc"',
    '123',
    'null',
    '',
    '   ',
    None,
    123,
])
def test_is_json_invalid(value):
    assert validation.is_json(value) is False


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

def test_is_uuid_hyphenated_valid():
    assert validation.is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_accepts_uuid_object():
    obj = uuid.UUID('6f8aa2f9-686c-4ac3-8766-5712354a04cf')
    assert validation.is_uuid(obj) is True


def test_is_uuid_hex_rejected_by_default():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_hex_allowed_when_requested():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_hyphenated_allowed_with_allow_hex():
    assert validation.is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf', allow_hex=True) is True


@pytest.mark.parametrize('value', ['not-a-uuid', '', None, 123])
def test_is_uuid_invalid(value):
    assert validation.is_uuid(value) is False


def test_is_uuid_short_hex_rejected_with_allow_hex():
    assert validation.is_uuid('6f8aa2f9686c4ac38766571235', allow_hex=True) is False


# ---------------------------------------------------------------------------
# is_ip_v4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '255.200.100.75',
    '0.0.0.0',
    '255.255.255.255',
    '1.2.3.4',
])
def test_is_ip_v4_valid(value):
    assert validation.is_ip_v4(value) is True


@pytest.mark.parametrize('value', [
    '255.200.100.999',
    '255.255.255.256',
    '256.0.0.1',
    'nope',
    '1.2.3',
    '1.2.3.4.5',
    '',
    None,
    123,
])
def test_is_ip_v4_invalid(value):
    assert validation.is_ip_v4(value) is False


# ---------------------------------------------------------------------------
# is_ip_v6
# ---------------------------------------------------------------------------

def test_is_ip_v6_valid():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', [
    '2001:db8:85a3:0000:0000:8a2e:370:?',
    'nope',
    '255.200.100.75',
    '',
    None,
])
def test_is_ip_v6_invalid(value):
    assert validation.is_ip_v6(value) is False


# ---------------------------------------------------------------------------
# is_ip
# ---------------------------------------------------------------------------

def test_is_ip_accepts_v4():
    assert validation.is_ip('255.200.100.75') is True


def test_is_ip_accepts_v6():
    assert validation.is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', ['1.2.3', 'nope', '', None])
def test_is_ip_rejects_others(value):
    assert validation.is_ip(value) is False


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['LOL', 'racecar', 'a', 'Aa'.lower()])
def test_is_palindrome_true_default(value):
    assert validation.is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab'])
def test_is_palindrome_false_default(value):
    assert validation.is_palindrome(value) is False


def test_is_palindrome_ignore_case_true():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_mixed_pair():
    assert validation.is_palindrome('Aa', ignore_case=True) is True


def test_is_palindrome_ignore_case_still_false_for_different_letters():
    assert validation.is_palindrome('ROTFL', ignore_case=True) is False


def test_is_palindrome_spaces_matter_by_default():
    assert validation.is_palindrome('no lemon no melon') is False


def test_is_palindrome_ignore_spaces_true():
    assert validation.is_palindrome('no lemon no melon', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_famous_phrase_default_false():
    phrase = 'i topi non avevano nipoti'
    assert validation.is_palindrome(phrase) is False
    assert validation.is_palindrome(phrase, ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_trims_inner_spaces_only_when_requested():
    assert validation.is_palindrome(' a  ', ignore_spaces=True) is True
    assert validation.is_palindrome(' a  ') is True  # trivially symmetric after strip-free check


@pytest.mark.parametrize('value', ['', '   ', None, 123])
def test_is_palindrome_non_full_string_returns_true(value):
    # implementation short-circuits to True for non-full strings
    assert validation.is_palindrome(value) is True


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

def test_is_pangram_classic_pangram_returns_false_due_to_inverted_check():
    # implementation returns False for every full string
    assert validation.is_pangram('The quick brown fox jumps over the lazy dog') is False


def test_is_pangram_alphabet_returns_false():
    assert validation.is_pangram('abcdefghijklmnopqrstuvwxyz') is False


@pytest.mark.parametrize('value', ['', '   '])
def test_is_pangram_empty_or_blank_is_false(value):
    assert validation.is_pangram(value) is False


def test_is_pangram_none_raises_type_error():
    with pytest.raises(TypeError):
        validation.is_pangram(None)


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['dermatoglyphics', 'a', 'Aa', 'a b'])
def test_is_isogram_true(value):
    assert validation.is_isogram(value) is True


@pytest.mark.parametrize('value', ['hello', 'aa', '', '   ', None, 123])
def test_is_isogram_false(value):
    assert validation.is_isogram(value) is False


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['my-blog-post-title', 'a', 'a1-b2'])
def test_is_slug_valid_default_separator(value):
    assert validation.is_slug(value) is True


@pytest.mark.parametrize('value', [
    'My blog post title',
    'MY-BLOG',
    '-my-blog',
    'my-blog-',
    'my--blog',
    'my_blog',
    '',
    '   ',
    None,
])
def test_is_slug_invalid_default_separator(value):
    assert validation.is_slug(value) is False


def test_is_slug_custom_separator_valid():
    assert validation.is_slug('my_blog', separator='_') is True


def test_is_slug_custom_separator_rejects_default_dash():
    assert validation.is_slug('my-blog', separator='_') is False


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------

def test_contains_html_detects_tags():
    assert validation.contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_detects_self_closing_tag():
    assert validation.contains_html('<br/>') is True


@pytest.mark.parametrize('value', ['my string is not bold', ''])
def test_contains_html_no_tags(value):
    assert validation.contains_html(value) is False


@pytest.mark.parametrize('value', [None, 123, b'<b>bold</b>'])
def test_contains_html_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        validation.contains_html(value)


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value, expected', [
    ('hello world', 2),
    ('one,two,three.stop', 4),
    ('hello', 1),
    ('42 apples', 2),
    ('hello   world', 2),
    ('! @ # % ... []', 0),
    ('', 0),
    ('   ', 0),
])
def test_words_count_values(value, expected):
    assert validation.words_count(value) == expected


@pytest.mark.parametrize('value', [None, 123, ['a b']])
def test_words_count_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        validation.words_count(value)


# ---------------------------------------------------------------------------
# ISBN checker (private helper) and public ISBN functions
# ---------------------------------------------------------------------------

def test_isbn_checker_normalize_strips_hyphens():
    checker = validation.__ISBNChecker('150-6715214')
    assert checker.input_string == '1506715214'


def test_isbn_checker_no_normalize_keeps_hyphens():
    checker = validation.__ISBNChecker('150-6715214', False)
    assert checker.input_string == '150-6715214'


@pytest.mark.parametrize('value', [None, 1234567890, b'1506715214'])
def test_isbn_checker_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        validation.__ISBNChecker(value)


def test_isbn_checker_isbn13_wrong_length_returns_false():
    assert validation.__ISBNChecker('1506715214').is_isbn_13() is False


def test_isbn_checker_isbn10_wrong_length_returns_false():
    assert validation.__ISBNChecker('9780312498580').is_isbn_10() is False


def test_isbn_checker_isbn13_non_digit_returns_false():
    assert validation.__ISBNChecker('abcdefghijklm', False).is_isbn_13() is False


def test_isbn_checker_isbn10_non_digit_returns_false():
    assert validation.__ISBNChecker('abcdefghij', False).is_isbn_10() is False


# is_isbn_10

def test_is_isbn_10_valid_plain():
    assert validation.is_isbn_10('1506715214') is True


def test_is_isbn_10_valid_classic_hyphenated():
    assert validation.is_isbn_10('0-306-40615-2') is True


def test_is_isbn_10_hyphens_normalized_by_default():
    assert validation.is_isbn_10('150-6715214') is True


def test_is_isbn_10_hyphens_rejected_without_normalize():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_bad_checksum():
    assert validation.is_isbn_10('1506715215') is False
    assert validation.is_isbn_10('0-306-40615-3') is False


def test_is_isbn_10_x_check_digit_is_rejected_by_implementation():
    # int('X') raises ValueError, which the implementation swallows -> False
    assert validation.is_isbn_10('043942089X') is False


def test_is_isbn_10_non_digit_characters_false():
    assert validation.is_isbn_10('abcdefghij') is False


def test_is_isbn_10_wrong_length_false():
    assert validation.is_isbn_10('123456789') is False
    assert validation.is_isbn_10('12345678901') is False


def test_is_isbn_10_empty_false():
    assert validation.is_isbn_10('') is False


@pytest.mark.parametrize('value', [None, 1506715214])
def test_is_isbn_10_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(value)


# is_isbn_13

def test_is_isbn_13_valid_plain():
    assert validation.is_isbn_13('9780312498580') is True


def test_is_isbn_13_valid_classic_hyphenated():
    assert validation.is_isbn_13('978-0-306-40615-7') is True


def test_is_isbn_13_hyphens_normalized_by_default():
    assert validation.is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphens_rejected_without_normalize():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_bad_checksum():
    assert validation.is_isbn_13('9780312498581') is False
    assert validation.is_isbn_13('9780306406158') is False


def test_is_isbn_13_non_digit_characters_false():
    assert validation.is_isbn_13('978031249858X') is False


def test_is_isbn_13_wrong_length_false():
    assert validation.is_isbn_13('978031249858') is False


@pytest.mark.parametrize('value', [None, 9780312498580])
def test_is_isbn_13_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(value)


# is_isbn

def test_is_isbn_accepts_isbn13():
    assert validation.is_isbn('9780312498580') is True


def test_is_isbn_accepts_isbn10():
    assert validation.is_isbn('1506715214') is True


def test_is_isbn_normalizes_hyphens_by_default():
    assert validation.is_isbn('978-0312498580') is True
    assert validation.is_isbn('150-6715214') is True


def test_is_isbn_hyphens_rejected_without_normalize():
    assert validation.is_isbn('978-0312498580', normalize=False) is False
    assert validation.is_isbn('150-6715214', normalize=False) is False


def test_is_isbn_invalid_both_forms():
    assert validation.is_isbn('1234567890') is False
    assert validation.is_isbn('9780312498581') is False


def test_is_isbn_x_check_digit_rejected():
    assert validation.is_isbn('043942089X') is False


@pytest.mark.parametrize('value', [None, 1506715214])
def test_is_isbn_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        validation.is_isbn(value)
