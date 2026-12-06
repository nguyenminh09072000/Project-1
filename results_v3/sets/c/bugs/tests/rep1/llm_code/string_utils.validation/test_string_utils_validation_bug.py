import uuid

import pytest

import string_utils.validation as validation
from string_utils.errors import InvalidInputError


ISBNChecker = getattr(validation, '__ISBNChecker')


# ---------------------------------------------------------------------------
# __all__ / exports
# ---------------------------------------------------------------------------

def test_all_exports_expected_public_names():
    expected = {
        'is_string', 'is_full_string', 'is_number', 'is_integer', 'is_decimal',
        'is_url', 'is_email', 'is_credit_card', 'is_camel_case', 'is_snake_case',
        'is_json', 'is_uuid', 'is_ip_v4', 'is_ip_v6', 'is_ip', 'is_isbn_10',
        'is_isbn_13', 'is_isbn', 'is_palindrome', 'is_pangram', 'is_isogram',
        'is_slug', 'contains_html', 'words_count',
    }
    assert set(validation.__all__) == expected
    assert len(validation.__all__) == 28


def test_all_exports_are_callable_attributes():
    for name in validation.__all__:
        assert callable(getattr(validation, name)), name


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['', 'foo', ' ', '42'])
def test_is_string_true_for_str(value):
    assert validation.is_string(value) is True


@pytest.mark.parametrize('value', [b'foo', 42, None, ['a'], 1.5, ('a',)])
def test_is_string_false_for_non_str(value):
    assert validation.is_string(value) is False


# ---------------------------------------------------------------------------
# is_full_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [None, '', ' ', '\t\n ', 0, b'abc'])
def test_is_full_string_false_for_empty_blank_or_non_str(value):
    assert validation.is_full_string(value) is False


@pytest.mark.parametrize('value', ['a', ' a ', 'hello'])
def test_is_full_string_true_for_non_blank_str(value):
    assert validation.is_full_string(value) is True


# ---------------------------------------------------------------------------
# is_number
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '1e3', '+1', '-3.3'])
def test_is_number_true_for_valid_numbers(value):
    assert validation.is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', '', 'abc'])
def test_is_number_false_for_invalid_strings(value):
    assert validation.is_number(value) is False


@pytest.mark.parametrize('value', [42, None, b'42', 4.2])
def test_is_number_raises_for_non_str(value):
    with pytest.raises(InvalidInputError):
        validation.is_number(value)


# ---------------------------------------------------------------------------
# is_integer
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '-7', '+3', '1e3'])
def test_is_integer_true_for_integers(value):
    assert validation.is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '19.99', 'abc', ''])
def test_is_integer_false_for_non_integers(value):
    assert validation.is_integer(value) is False


def test_is_integer_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.is_integer(None)


# ---------------------------------------------------------------------------
# is_decimal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42.0', '-9.12', '19.99'])
def test_is_decimal_true_for_decimals(value):
    assert validation.is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', 'abc', ''])
def test_is_decimal_false_for_non_decimals(value):
    assert validation.is_decimal(value) is False


def test_is_decimal_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.is_decimal(42)


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true_for_valid_urls(value):
    assert validation.is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', '   ', None, 123])
def test_is_url_false_for_invalid_or_non_str(value):
    assert validation.is_url(value) is False


def test_is_url_scheme_not_in_allowed_list_is_false():
    assert validation.is_url('http://www.mysite.com', ['https']) is False


def test_is_url_scheme_in_allowed_list_is_true():
    assert validation.is_url('http://www.mysite.com', ['http']) is True


def test_is_url_matches_any_allowed_scheme():
    assert validation.is_url('https://mysite.com', ['http', 'https']) is True


def test_is_url_empty_allowed_schemes_accepts_any_scheme():
    assert validation.is_url('http://www.mysite.com', []) is True


def test_is_url_invalid_url_with_allowed_schemes_is_false():
    assert validation.is_url('.mysite.com', ['http']) is False


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'my.email@the-provider.com',
    '"john doe"@example.com',
    'john\\ doe@example.com',
    '"a@b"@example.com',
])
def test_is_email_true_for_valid_emails(value):
    assert validation.is_email(value) is True


@pytest.mark.parametrize('value', [
    '@gmail.com',
    '',
    '   ',
    'noatsign',
    '.a@b.com',
    'a.@b.com',
    'a..b@c.com',
    'a@b@c.com',
])
def test_is_email_false_for_invalid_emails(value):
    assert validation.is_email(value) is False


def test_is_email_local_part_longer_than_64_is_false():
    assert validation.is_email('a' * 65 + '@x.com') is False


def test_is_email_tail_longer_than_255_is_false():
    assert validation.is_email('a@' + 'b' * 252 + '.com') is False


@pytest.mark.parametrize('value', [None, 123])
def test_is_email_non_str_raises_type_error(value):
    # current behaviour: the pre-check calls len() on non-strings
    with pytest.raises(TypeError):
        validation.is_email(value)


# ---------------------------------------------------------------------------
# is_credit_card
# ---------------------------------------------------------------------------

def test_is_credit_card_visa_with_matching_type_is_true():
    assert validation.is_credit_card('4111111111111111', 'VISA') is True


def test_is_credit_card_mastercard_with_matching_type_is_true():
    assert validation.is_credit_card('5555555555554444', 'MASTERCARD') is True


def test_is_credit_card_amex_with_matching_type_is_true():
    assert validation.is_credit_card('378282246310005', 'AMERICAN_EXPRESS') is True


def test_is_credit_card_visa_number_against_mastercard_is_false():
    assert validation.is_credit_card('4111111111111111', 'MASTERCARD') is False


def test_is_credit_card_non_matching_string_with_type_is_false():
    assert validation.is_credit_card('abc', 'VISA') is False


def test_is_credit_card_unknown_card_type_raises_key_error():
    with pytest.raises(KeyError) as excinfo:
        validation.is_credit_card('4111111111111111', 'NOPE')
    assert 'Invalid card type "NOPE"' in str(excinfo.value)


def test_is_credit_card_empty_input_with_unknown_type_returns_false_first():
    # the full-string check happens before the card type check
    assert validation.is_credit_card('', 'NOPE') is False


@pytest.mark.parametrize('value', [None, ''])
def test_is_credit_card_empty_or_non_str_is_false(value):
    assert validation.is_credit_card(value) is False


def test_is_credit_card_any_type_non_empty_string_returns_true():
    # current behaviour: without card_type the loop never returns False,
    # so any non-empty string is reported as a credit card
    assert validation.is_credit_card('abc') is True


def test_is_credit_card_empty_card_type_behaves_like_no_type():
    assert validation.is_credit_card('abc', '') is True


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------

def test_is_camel_case_true_for_camel_string():
    assert validation.is_camel_case('MyString') is True


@pytest.mark.parametrize('value', ['mystring', 'My String', '', None])
def test_is_camel_case_false_for_other_strings(value):
    assert validation.is_camel_case(value) is False


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo_bar_baz', 'foo_bar'])
def test_is_snake_case_true_for_underscore_separated(value):
    assert validation.is_snake_case(value) is True


@pytest.mark.parametrize('value', ['foo', 'foo-bar', '', None])
def test_is_snake_case_false_for_default_separator(value):
    assert validation.is_snake_case(value) is False


def test_is_snake_case_dash_separator_true():
    assert validation.is_snake_case('foo-bar-baz', '-') is True


def test_is_snake_case_dash_separator_rejects_underscore():
    assert validation.is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_true():
    assert validation.is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_rejects_other_separator():
    assert validation.is_snake_case('foo_bar', '.') is False


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    '{"name": "Peter"}',
    '[1, 2, 3]',
    '{}',
    '[]',
    '{"a": {"b": [1]}}',
])
def test_is_json_true_for_objects_and_arrays(value):
    assert validation.is_json(value) is True


@pytest.mark.parametrize('value', [
    '{nope}',
    '',
    None,
    '"string"',
    '123',
    '[1, 2',
    '{"a": 1}}',
])
def test_is_json_false_for_invalid_or_non_container(value):
    assert validation.is_json(value) is False


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

def test_is_uuid_true_for_canonical_form():
    assert validation.is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04cf') is True


def test_is_uuid_hex_form_rejected_by_default():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf') is False


def test_is_uuid_hex_form_accepted_with_allow_hex():
    assert validation.is_uuid('6f8aa2f9686c4ac387665712354a04cf', allow_hex=True) is True


def test_is_uuid_accepts_uuid_object():
    value = uuid.UUID('6f8aa2f9-686c-4ac3-8766-5712354a04cf')
    assert validation.is_uuid(value) is True


@pytest.mark.parametrize('value', ['', None, 'not-a-uuid'])
def test_is_uuid_false_for_invalid_input(value):
    assert validation.is_uuid(value) is False


# ---------------------------------------------------------------------------
# is_ip_v4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255', '1.1.1.255'])
def test_is_ip_v4_true_for_valid_addresses(value):
    assert validation.is_ip_v4(value) is True


@pytest.mark.parametrize('value', ['nope', '255.200.100.999', '256.0.0.0', '1.2.3', '', None, 123])
def test_is_ip_v4_false_for_invalid_input(value):
    assert validation.is_ip_v4(value) is False


# ---------------------------------------------------------------------------
# is_ip_v6
# ---------------------------------------------------------------------------

def test_is_ip_v6_true_for_full_address():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_false_for_invalid_character():
    assert validation.is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:?') is False


@pytest.mark.parametrize('value', ['', None, 42])
def test_is_ip_v6_false_for_empty_or_non_str(value):
    assert validation.is_ip_v6(value) is False


# ---------------------------------------------------------------------------
# is_ip
# ---------------------------------------------------------------------------

def test_is_ip_true_for_v4():
    assert validation.is_ip('255.200.100.75') is True


def test_is_ip_true_for_v6():
    assert validation.is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', ['1.2.3', '', None])
def test_is_ip_false_for_invalid_input(value):
    assert validation.is_ip(value) is False


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['LOL', 'otto', 'abba', 'a'])
def test_is_palindrome_true_for_palindromes(value):
    assert validation.is_palindrome(value) is True


@pytest.mark.parametrize('value', ['Lol', 'ROTFL', 'ab', 'abca'])
def test_is_palindrome_false_for_non_palindromes(value):
    assert validation.is_palindrome(value) is False


def test_is_palindrome_case_sensitive_by_default():
    assert validation.is_palindrome('Lol') is False


def test_is_palindrome_ignore_case_true():
    assert validation.is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_spaces_matter_by_default():
    assert validation.is_palindrome('ab a') is False


def test_is_palindrome_ignore_spaces_true():
    assert validation.is_palindrome('ab a', ignore_spaces=True) is True


@pytest.mark.parametrize('value', ['', '   ', None, 123])
def test_is_palindrome_non_full_string_returns_true(value):
    # current behaviour: anything that is not a full string is reported as palindrome
    assert validation.is_palindrome(value) is True


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

def test_is_pangram_returns_false_for_real_pangram():
    # current behaviour (suspicious): the full-string check is inverted,
    # so any non-empty string returns False
    assert validation.is_pangram('The quick brown fox jumps over the lazy dog') is False


def test_is_pangram_returns_false_for_alphabet_string():
    assert validation.is_pangram('abcdefghijklmnopqrstuvwxyz') is False


def test_is_pangram_returns_false_for_non_pangram():
    assert validation.is_pangram('hello world') is False


@pytest.mark.parametrize('value', ['', '   '])
def test_is_pangram_empty_or_blank_returns_false(value):
    assert validation.is_pangram(value) is False


@pytest.mark.parametrize('value', [None, 123])
def test_is_pangram_non_str_raises_type_error(value):
    with pytest.raises(TypeError):
        validation.is_pangram(value)


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['dermatoglyphics', 'abc', 'Aa'])
def test_is_isogram_true_for_isograms(value):
    assert validation.is_isogram(value) is True


@pytest.mark.parametrize('value', ['hello', 'aa', '', None])
def test_is_isogram_false_for_non_isograms_or_empty(value):
    assert validation.is_isogram(value) is False


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['my-blog-post-title', 'a', 'post-2'])
def test_is_slug_true_for_default_separator(value):
    assert validation.is_slug(value) is True


def test_is_slug_true_with_underscore_separator():
    assert validation.is_slug('my_blog', '_') is True


def test_is_slug_rejects_wrong_separator():
    assert validation.is_slug('my-blog', '_') is False


@pytest.mark.parametrize('value', ['My blog post title', 'my-blog-', '-my-blog', '', None])
def test_is_slug_false_for_invalid_slugs(value):
    assert validation.is_slug(value) is False


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------

def test_contains_html_true_for_tag():
    assert validation.contains_html('my string is <strong>bold</strong>') is True


def test_contains_html_false_for_plain_text():
    assert validation.contains_html('my string is not bold') is False


def test_contains_html_false_for_empty_string():
    assert validation.contains_html('') is False


def test_contains_html_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.contains_html(None)


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

def test_words_count_simple_sentence():
    assert validation.words_count('hello world') == 2


def test_words_count_punctuation_separates_words():
    assert validation.words_count('one,two,three.stop') == 4


def test_words_count_punctuation_only_is_zero():
    assert validation.words_count('! @ # % ... []') == 0


def test_words_count_empty_string_is_zero():
    assert validation.words_count('') == 0


def test_words_count_whitespace_only_is_zero():
    assert validation.words_count('   ') == 0


def test_words_count_multiple_spaces_between_words():
    assert validation.words_count('hello   world') == 2


def test_words_count_returns_int():
    assert isinstance(validation.words_count('a b'), int)


def test_words_count_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.words_count(None)


# ---------------------------------------------------------------------------
# private __ISBNChecker
# ---------------------------------------------------------------------------

def test_isbn_checker_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        ISBNChecker(None)


def test_isbn_checker_normalize_removes_hyphens():
    assert ISBNChecker('a-b-c', True).input_string == 'abc'


def test_isbn_checker_no_normalize_keeps_hyphens():
    assert ISBNChecker('a-b-c', False).input_string == 'a-b-c'


def test_isbn_checker_isbn13_length_mismatch_is_false():
    assert ISBNChecker('1506715214').is_isbn_13() is False


def test_isbn_checker_isbn10_length_mismatch_is_false():
    assert ISBNChecker('9780312498580').is_isbn_10() is False


# ---------------------------------------------------------------------------
# is_isbn_10
# ---------------------------------------------------------------------------

def test_is_isbn_10_valid_digits():
    assert validation.is_isbn_10('1506715214') is True


def test_is_isbn_10_valid_with_hyphens_normalized():
    assert validation.is_isbn_10('150-6715214') is True


def test_is_isbn_10_second_valid_example():
    assert validation.is_isbn_10('0306406152') is True


def test_is_isbn_10_hyphens_rejected_without_normalize():
    assert validation.is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_bad_check_digit_is_false():
    assert validation.is_isbn_10('1506715215') is False


def test_is_isbn_10_second_bad_check_digit_is_false():
    assert validation.is_isbn_10('0306406153') is False


def test_is_isbn_10_x_check_character_is_rejected():
    # current behaviour: 'X' is not accepted as a check digit
    assert validation.is_isbn_10('150671521X') is False


def test_is_isbn_10_non_digit_characters_are_false():
    assert validation.is_isbn_10('abcdefghij') is False


def test_is_isbn_10_wrong_length_is_false():
    assert validation.is_isbn_10('') is False


def test_is_isbn_10_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_10(None)


# ---------------------------------------------------------------------------
# is_isbn_13
# ---------------------------------------------------------------------------

def test_is_isbn_13_valid_digits():
    assert validation.is_isbn_13('9780312498580') is True


def test_is_isbn_13_valid_with_hyphens_normalized():
    assert validation.is_isbn_13('978-0312498580') is True


def test_is_isbn_13_valid_multiple_hyphens_normalized():
    assert validation.is_isbn_13('978-0-306-40615-7') is True


def test_is_isbn_13_second_valid_example():
    assert validation.is_isbn_13('9780306406157') is True


def test_is_isbn_13_hyphens_rejected_without_normalize():
    assert validation.is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_bad_check_digit_is_false():
    assert validation.is_isbn_13('9780312498581') is False


def test_is_isbn_13_second_bad_check_digit_is_false():
    assert validation.is_isbn_13('9780306406158') is False


def test_is_isbn_13_non_digit_characters_are_false():
    assert validation.is_isbn_13('abcdefghijklm') is False


def test_is_isbn_13_wrong_length_is_false():
    assert validation.is_isbn_13('') is False


def test_is_isbn_13_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.is_isbn_13(None)


# ---------------------------------------------------------------------------
# is_isbn
# ---------------------------------------------------------------------------

def test_is_isbn_accepts_valid_isbn13():
    assert validation.is_isbn('9780312498580') is True


def test_is_isbn_accepts_valid_isbn10():
    assert validation.is_isbn('1506715214') is True


def test_is_isbn_accepts_hyphenated_isbn10():
    assert validation.is_isbn('150-6715214') is True


def test_is_isbn_accepts_hyphenated_isbn13():
    assert validation.is_isbn('978-0312498580') is True


def test_is_isbn_hyphenated_rejected_without_normalize():
    assert validation.is_isbn('150-6715214', normalize=False) is False


def test_is_isbn_digits_accepted_without_normalize():
    assert validation.is_isbn('1506715214', normalize=False) is True


def test_is_isbn_invalid_check_digits_are_false():
    assert validation.is_isbn('1506715215') is False
    assert validation.is_isbn('9780312498581') is False


def test_is_isbn_short_string_is_false():
    assert validation.is_isbn('123') is False


def test_is_isbn_raises_for_non_str():
    with pytest.raises(InvalidInputError):
        validation.is_isbn(None)
