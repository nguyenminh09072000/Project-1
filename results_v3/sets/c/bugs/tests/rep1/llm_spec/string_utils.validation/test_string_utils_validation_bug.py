import uuid

import pytest

from string_utils.errors import InvalidInputError
import string_utils.validation as validation_module
from string_utils.validation import (
    is_string,
    is_full_string,
    is_number,
    is_integer,
    is_decimal,
    is_url,
    is_email,
    is_credit_card,
    is_camel_case,
    is_snake_case,
    is_json,
    is_uuid,
    is_ip_v4,
    is_ip_v6,
    is_ip,
    is_isbn_10,
    is_isbn_13,
    is_isbn,
    is_palindrome,
    is_pangram,
    is_isogram,
    is_slug,
    contains_html,
    words_count,
)


# ---------------------------------------------------------------------------
# __all__ / public API surface
# ---------------------------------------------------------------------------

def test_all_contains_exactly_the_expected_public_api():
    expected = {
        'is_string', 'is_full_string', 'is_number', 'is_integer', 'is_decimal',
        'is_url', 'is_email', 'is_credit_card', 'is_camel_case', 'is_snake_case',
        'is_json', 'is_uuid', 'is_ip_v4', 'is_ip_v6', 'is_ip', 'is_isbn_10',
        'is_isbn_13', 'is_isbn', 'is_palindrome', 'is_pangram', 'is_isogram',
        'is_slug', 'contains_html', 'words_count',
    }
    assert set(validation_module.__all__) == expected


def test_all_has_no_duplicates():
    assert len(validation_module.__all__) == len(set(validation_module.__all__))


@pytest.mark.parametrize('name', validation_module.__all__)
def test_all_names_are_defined_and_callable(name):
    assert callable(getattr(validation_module, name))


# ---------------------------------------------------------------------------
# is_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo', '', ' ', 'üñí'])
def test_is_string_true_for_str(value):
    assert is_string(value) is True


@pytest.mark.parametrize('value', [b'foo', None, 1, 1.5, ['a'], ('a',)])
def test_is_string_false_for_non_str(value):
    assert is_string(value) is False


# ---------------------------------------------------------------------------
# is_full_string
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['hello', 'a', '  a  ', 'x y'])
def test_is_full_string_true_for_non_blank_text(value):
    assert is_full_string(value) is True


@pytest.mark.parametrize('value', [None, '', ' ', '   ', '\t\n', b'foo', 0, ['a']])
def test_is_full_string_false_for_empty_blank_or_non_str(value):
    assert is_full_string(value) is False


# ---------------------------------------------------------------------------
# is_number
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '19.99', '-9.12', '1e3', '+1', '-3.3', '1e5', '0', '.5'])
def test_is_number_true_for_valid_numbers(value):
    assert is_number(value) is True


@pytest.mark.parametrize('value', ['1 2 3', 'abc', '', 'e5', '.', '1.2.3', '--1'])
def test_is_number_false_for_invalid_numbers(value):
    assert is_number(value) is False


@pytest.mark.parametrize('value', [None, 42, 3.14, b'42', ['42']])
def test_is_number_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        is_number(value)


# ---------------------------------------------------------------------------
# is_integer
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42', '-7', '+3', '0', '1e3'])
def test_is_integer_true_for_integers(value):
    assert is_integer(value) is True


@pytest.mark.parametrize('value', ['42.0', '1.5', 'abc', '', '1 2'])
def test_is_integer_false_for_non_integers(value):
    assert is_integer(value) is False


def test_is_integer_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        is_integer(42)


# ---------------------------------------------------------------------------
# is_decimal
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['42.0', '-9.12', '1.5e3', '0.5'])
def test_is_decimal_true_for_decimals(value):
    assert is_decimal(value) is True


@pytest.mark.parametrize('value', ['42', '1e3', 'abc', ''])
def test_is_decimal_false_for_non_decimals(value):
    assert is_decimal(value) is False


def test_is_decimal_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        is_decimal(None)


# ---------------------------------------------------------------------------
# is_url
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['http://www.mysite.com', 'https://mysite.com'])
def test_is_url_true_for_valid_urls(value):
    assert is_url(value) is True


@pytest.mark.parametrize('value', ['.mysite.com', '', '   ', None, 42])
def test_is_url_false_for_invalid_or_non_string(value):
    assert is_url(value) is False


def test_is_url_allowed_scheme_matching_returns_true():
    assert is_url('http://www.mysite.com', allowed_schemes=['http']) is True


def test_is_url_allowed_schemes_any_match_is_enough():
    assert is_url('http://www.mysite.com', allowed_schemes=['ftp', 'http']) is True


def test_is_url_allowed_scheme_not_matching_returns_false():
    assert is_url('http://www.mysite.com', allowed_schemes=['https']) is False


def test_is_url_scheme_check_uses_startswith_of_given_scheme():
    assert is_url('https://mysite.com', allowed_schemes=['ftp']) is False


def test_is_url_empty_allowed_schemes_accepts_any_valid_scheme():
    assert is_url('http://www.mysite.com', allowed_schemes=[]) is True


def test_is_url_invalid_url_stays_false_even_with_allowed_scheme():
    assert is_url('.mysite.com', allowed_schemes=['http']) is False


# ---------------------------------------------------------------------------
# is_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'my.email@the-provider.com',
    'user@example.com',
    '"john doe"@example.com',
    '"john@doe"@example.com',
    'a' * 64 + '@example.com',
])
def test_is_email_true_for_valid_emails(value):
    assert is_email(value) is True


@pytest.mark.parametrize('value', [
    '@gmail.com',
    '.john@example.com',
    'john.@example.com',
    'john..doe@example.com',
    'a@b@c.com',
    'john@@example.com',
    'john doe@example.com',
    '',
    '   ',
    'john@',
])
def test_is_email_false_for_invalid_emails(value):
    assert is_email(value) is False


def test_is_email_local_part_longer_than_64_is_rejected():
    assert is_email('a' * 65 + '@example.com') is False


def test_is_email_domain_longer_than_255_is_rejected():
    assert is_email('user@' + 'a' * 256) is False


@pytest.mark.parametrize('value', [None, 42])
def test_is_email_non_string_returns_false(value):
    assert is_email(value) is False


# ---------------------------------------------------------------------------
# is_credit_card
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('card_type, number', [
    ('VISA', '4111111111111111'),
    ('MASTERCARD', '5555555555554444'),
    ('AMERICAN_EXPRESS', '378282246310005'),
    ('DINERS_CLUB', '30569309025904'),
    ('DISCOVER', '6011111111111117'),
    ('JCB', '3530111333300000'),
])
def test_is_credit_card_matches_its_own_type(card_type, number):
    assert is_credit_card(number, card_type) is True


def test_is_credit_card_any_type_accepts_known_number():
    assert is_credit_card('4111111111111111') is True


def test_is_credit_card_wrong_type_returns_false():
    assert is_credit_card('4111111111111111', 'MASTERCARD') is False


def test_is_credit_card_unknown_number_returns_false_without_type():
    assert is_credit_card('1234567890123456') is False


def test_is_credit_card_unknown_number_returns_false_with_type():
    assert is_credit_card('1234', 'VISA') is False


@pytest.mark.parametrize('value', [None, '', '   ', 4111111111111111])
def test_is_credit_card_empty_or_non_string_returns_false(value):
    assert is_credit_card(value) is False


def test_is_credit_card_invalid_type_raises_key_error():
    with pytest.raises(KeyError):
        is_credit_card('4111111111111111', 'NOT_A_CARD')


# ---------------------------------------------------------------------------
# is_camel_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['MyString', 'myString'])
def test_is_camel_case_true_for_camel_strings(value):
    assert is_camel_case(value) is True


@pytest.mark.parametrize('value', [
    'mystring', 'MYSTRING', 'my_string', 'my string', 'My-String', '123abc', '', None,
])
def test_is_camel_case_false_for_other_strings(value):
    assert is_camel_case(value) is False


# ---------------------------------------------------------------------------
# is_snake_case
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['foo_bar_baz', 'foo_bar', 'foo_bar2', 'foo2_bar'])
def test_is_snake_case_true_with_default_separator(value):
    assert is_snake_case(value) is True


@pytest.mark.parametrize('value', ['foo', 'foo-bar', '1foo_bar', '', '   ', None])
def test_is_snake_case_false_with_default_separator(value):
    assert is_snake_case(value) is False


def test_is_snake_case_dash_separator_accepts_dashed_string():
    assert is_snake_case('foo-bar-baz', '-') is True


def test_is_snake_case_dash_separator_rejects_underscored_string():
    assert is_snake_case('foo_bar', '-') is False


def test_is_snake_case_custom_separator_accepts_matching_string():
    assert is_snake_case('foo.bar', '.') is True


def test_is_snake_case_custom_separator_rejects_other_separator():
    assert is_snake_case('foo_bar', '.') is False


# ---------------------------------------------------------------------------
# is_json
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['{"name": "Peter"}', '[1, 2, 3]', '{}', '[]'])
def test_is_json_true_for_json_objects_and_arrays(value):
    assert is_json(value) is True


@pytest.mark.parametrize('value', [
    '{nope}', '[1, 2', '"string"', '123', 'null', 'true', '', '   ', None, 42,
])
def test_is_json_false_for_invalid_or_non_container_json(value):
    assert is_json(value) is False


# ---------------------------------------------------------------------------
# is_uuid
# ---------------------------------------------------------------------------

UUID_TEXT = '6f8aa2f9-686c-4ac3-8766-5712354a04cf'
UUID_HEX = '6f8aa2f9686c4ac387665712354a04cf'


def test_is_uuid_true_for_hyphenated_uuid():
    assert is_uuid(UUID_TEXT) is True


def test_is_uuid_false_for_hex_by_default():
    assert is_uuid(UUID_HEX) is False


def test_is_uuid_true_for_hex_when_allowed():
    assert is_uuid(UUID_HEX, allow_hex=True) is True


def test_is_uuid_true_for_hyphenated_when_hex_allowed():
    assert is_uuid(UUID_TEXT, allow_hex=True) is True


def test_is_uuid_false_for_wrong_hyphen_layout():
    assert is_uuid('6f8aa2f9-686c-4ac3-8766-5712354a04c') is False


@pytest.mark.parametrize('value', ['not-a-uuid', '', None])
def test_is_uuid_false_for_invalid_input(value):
    assert is_uuid(value) is False


def test_is_uuid_accepts_uuid_object_via_str_cast():
    assert is_uuid(uuid.UUID(UUID_TEXT)) is True


def test_is_uuid_hex_object_rejected_by_default_but_accepted_when_allowed():
    obj = uuid.UUID(hex=UUID_HEX)
    assert is_uuid(obj) is True
    assert is_uuid(UUID_HEX) is False


# ---------------------------------------------------------------------------
# is_ip_v4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['255.200.100.75', '0.0.0.0', '255.255.255.255', '1.2.3.4'])
def test_is_ip_v4_true_for_valid_addresses(value):
    assert is_ip_v4(value) is True


@pytest.mark.parametrize('value', [
    'nope', '255.200.100.999', '256.0.0.1', '1.2.3', '1.2.3.4.5', '', '   ', None,
])
def test_is_ip_v4_false_for_invalid_addresses(value):
    assert is_ip_v4(value) is False


# ---------------------------------------------------------------------------
# is_ip_v6
# ---------------------------------------------------------------------------

def test_is_ip_v6_true_for_full_address():
    assert is_ip_v6('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


def test_is_ip_v6_true_for_compressed_loopback():
    assert is_ip_v6('::1') is True


@pytest.mark.parametrize('value', [
    '2001:db8:85a3:0000:0000:8a2e:370:?',
    '1:2:3',
    'not:an:ip',
    '192.168.0.1',
    '',
    None,
])
def test_is_ip_v6_false_for_invalid_addresses(value):
    assert is_ip_v6(value) is False


# ---------------------------------------------------------------------------
# is_ip
# ---------------------------------------------------------------------------

def test_is_ip_true_for_ipv4():
    assert is_ip('255.200.100.75') is True


def test_is_ip_true_for_ipv6():
    assert is_ip('2001:db8:85a3:0000:0000:8a2e:370:7334') is True


@pytest.mark.parametrize('value', ['1.2.3', 'nope', '', None])
def test_is_ip_false_for_non_ip(value):
    assert is_ip(value) is False


# ---------------------------------------------------------------------------
# is_palindrome
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['LOL', 'racecar', 'abba', 'a'])
def test_is_palindrome_true_for_palindromes(value):
    assert is_palindrome(value) is True


@pytest.mark.parametrize('value', ['ab', 'ROTFL', 'Lol'])
def test_is_palindrome_false_for_non_palindromes(value):
    assert is_palindrome(value) is False


def test_is_palindrome_case_sensitive_by_default():
    assert is_palindrome('Lol') is False


def test_is_palindrome_ignore_case_matches_mixed_case():
    assert is_palindrome('Lol', ignore_case=True) is True


def test_is_palindrome_ignore_case_still_rejects_non_palindrome():
    assert is_palindrome('ROTFL', ignore_case=True) is False


def test_is_palindrome_spaces_matter_by_default():
    assert is_palindrome('never odd or even') is False


def test_is_palindrome_ignore_spaces_accepts_spaced_palindrome():
    assert is_palindrome('never odd or even', ignore_spaces=True) is True


def test_is_palindrome_ignore_spaces_and_case_combined():
    assert is_palindrome('Never Odd Or Even', ignore_spaces=True, ignore_case=True) is True


def test_is_palindrome_italian_sentence_with_ignore_spaces():
    assert is_palindrome('i topi non avevano nipoti', ignore_spaces=True) is True


def test_is_palindrome_italian_sentence_without_ignore_spaces_is_false():
    assert is_palindrome('i topi non avevano nipoti') is False


def test_is_palindrome_empty_string_returns_true():
    assert is_palindrome('') is True


# ---------------------------------------------------------------------------
# is_pangram
# ---------------------------------------------------------------------------

def test_is_pangram_true_for_classic_pangram():
    assert is_pangram('The quick brown fox jumps over the lazy dog') is True


def test_is_pangram_true_for_full_alphabet():
    assert is_pangram('abcdefghijklmnopqrstuvwxyz') is True


def test_is_pangram_false_when_one_letter_missing():
    assert is_pangram('the quick brown fox jumps over the lazy do') is False


def test_is_pangram_false_for_hello_world():
    assert is_pangram('hello world') is False


def test_is_pangram_false_for_empty_string():
    assert is_pangram('') is False


def test_is_pangram_false_for_non_string():
    assert is_pangram(None) is False


# ---------------------------------------------------------------------------
# is_isogram
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['dermatoglyphics', 'abc', 'a'])
def test_is_isogram_true_for_letters_without_repeats(value):
    assert is_isogram(value) is True


@pytest.mark.parametrize('value', ['hello', 'aba', '', None])
def test_is_isogram_false_for_repeats_or_empty_or_non_string(value):
    assert is_isogram(value) is False


# ---------------------------------------------------------------------------
# is_slug
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', ['my-blog-post-title', 'a', 'abc', 'post-2'])
def test_is_slug_true_for_default_separator_slugs(value):
    assert is_slug(value) is True


@pytest.mark.parametrize('value', [
    'My blog post title', '-abc', 'abc-', 'my blog', 'my_blog', 'MY-BLOG', '', None,
])
def test_is_slug_false_for_non_slugs(value):
    assert is_slug(value) is False


def test_is_slug_custom_separator_accepts_matching_slug():
    assert is_slug('my_blog_post', '_') is True


def test_is_slug_custom_separator_rejects_default_hyphen():
    assert is_slug('my-blog', '_') is False


# ---------------------------------------------------------------------------
# contains_html
# ---------------------------------------------------------------------------

@pytest.mark.parametrize('value', [
    'my string is <strong>bold</strong>',
    '<p>hello</p>',
    '</strong>',
    '<br>',
])
def test_contains_html_true_when_tag_present(value):
    assert contains_html(value) is True


@pytest.mark.parametrize('value', ['my string is not bold', '', 'x > y'])
def test_contains_html_false_when_no_tag(value):
    assert contains_html(value) is False


@pytest.mark.parametrize('value', [None, 123, b'<b>bold</b>'])
def test_contains_html_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        contains_html(value)


# ---------------------------------------------------------------------------
# words_count
# ---------------------------------------------------------------------------

def test_words_count_two_words_separated_by_space():
    assert words_count('hello world') == 2


def test_words_count_punctuation_separates_words():
    assert words_count('one,two,three.stop') == 4


def test_words_count_symbols_only_is_zero():
    assert words_count('! @ # % ... []') == 0


def test_words_count_empty_string_is_zero():
    assert words_count('') == 0


def test_words_count_single_word():
    assert words_count('hello') == 1


def test_words_count_ignores_extra_whitespace():
    assert words_count('  spaced   out  ') == 2


def test_words_count_letters_and_digits_form_words():
    assert words_count('abc123 def') == 2


@pytest.mark.parametrize('value', [None, 123, b'hello world'])
def test_words_count_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        words_count(value)


# ---------------------------------------------------------------------------
# private helper: __ISBNChecker
# ---------------------------------------------------------------------------

def _checker_cls():
    return getattr(validation_module, '__ISBNChecker')


def test_isbn_checker_normalizes_hyphens_by_default():
    checker = _checker_cls()('978-0312498580')
    assert checker.input_string == '9780312498580'


def test_isbn_checker_keeps_hyphens_when_normalize_false():
    checker = _checker_cls()('978-0312498580', False)
    assert checker.input_string == '978-0312498580'


def test_isbn_checker_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        _checker_cls()(1234567890)


def test_isbn_checker_isbn13_direct_valid():
    assert _checker_cls()('9780312498580').is_isbn_13() is True


def test_isbn_checker_isbn10_direct_valid():
    assert _checker_cls()('1506715214').is_isbn_10() is True


def test_isbn_checker_isbn13_wrong_length_is_false():
    assert _checker_cls()('978031249858').is_isbn_13() is False


def test_isbn_checker_isbn10_wrong_length_is_false():
    assert _checker_cls()('150671521').is_isbn_10() is False


def test_isbn_checker_isbn13_non_digit_is_false():
    assert _checker_cls()('978031249858X').is_isbn_13() is False


def test_isbn_checker_isbn10_non_digit_is_false():
    assert _checker_cls()('abcdefghij').is_isbn_10() is False


# ---------------------------------------------------------------------------
# is_isbn_10
# ---------------------------------------------------------------------------

def test_is_isbn_10_valid_digits_only():
    assert is_isbn_10('1506715214') is True


def test_is_isbn_10_hyphens_ignored_by_default():
    assert is_isbn_10('150-6715214') is True


def test_is_isbn_10_many_hyphens_ignored_by_default():
    assert is_isbn_10('1-5-0-6-7-1-5-2-1-4') is True


def test_is_isbn_10_hyphens_rejected_when_not_normalized():
    assert is_isbn_10('150-6715214', normalize=False) is False


def test_is_isbn_10_digits_accepted_when_not_normalized():
    assert is_isbn_10('1506715214', normalize=False) is True


def test_is_isbn_10_wrong_check_digit_is_false():
    assert is_isbn_10('1506715215') is False


def test_is_isbn_10_accepts_x_check_digit():
    assert is_isbn_10('080442957X') is True


@pytest.mark.parametrize('value', ['150671521', '15067152144', '', 'abcdefghij'])
def test_is_isbn_10_invalid_length_or_chars_is_false(value):
    assert is_isbn_10(value) is False


@pytest.mark.parametrize('value', [None, 1506715214])
def test_is_isbn_10_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        is_isbn_10(value)


# ---------------------------------------------------------------------------
# is_isbn_13
# ---------------------------------------------------------------------------

def test_is_isbn_13_valid_digits_only():
    assert is_isbn_13('9780312498580') is True


def test_is_isbn_13_hyphens_ignored_by_default():
    assert is_isbn_13('978-0312498580') is True


def test_is_isbn_13_hyphens_rejected_when_not_normalized():
    assert is_isbn_13('978-0312498580', normalize=False) is False


def test_is_isbn_13_digits_accepted_when_not_normalized():
    assert is_isbn_13('9780312498580', normalize=False) is True


def test_is_isbn_13_wrong_check_digit_is_false():
    assert is_isbn_13('9780312498581') is False


@pytest.mark.parametrize('value', ['978031249858', '97803124985801', '', '978031249858X', 'abcdefghijklm'])
def test_is_isbn_13_invalid_length_or_chars_is_false(value):
    assert is_isbn_13(value) is False


@pytest.mark.parametrize('value', [None, 9780312498580])
def test_is_isbn_13_raises_for_non_string(value):
    with pytest.raises(InvalidInputError):
        is_isbn_13(value)


# ---------------------------------------------------------------------------
# is_isbn (10 or 13)
# ---------------------------------------------------------------------------

def test_is_isbn_accepts_valid_isbn_13():
    assert is_isbn('9780312498580') is True


def test_is_isbn_accepts_valid_isbn_10():
    assert is_isbn('1506715214') is True


def test_is_isbn_accepts_hyphenated_isbn_13_by_default():
    assert is_isbn('978-0312498580') is True


def test_is_isbn_accepts_hyphenated_isbn_10_by_default():
    assert is_isbn('150-6715214') is True


def test_is_isbn_rejects_hyphenated_when_not_normalized():
    assert is_isbn('978-0312498580', normalize=False) is False


def test_is_isbn_rejects_wrong_isbn_13_checksum():
    assert is_isbn('9780312498581') is False


def test_is_isbn_rejects_wrong_isbn_10_checksum():
    assert is_isbn('1506715215') is False


@pytest.mark.parametrize('value', ['', 'abcdefghij', '12345'])
def test_is_isbn_rejects_garbage(value):
    assert is_isbn(value) is False


def test_is_isbn_raises_for_non_string():
    with pytest.raises(InvalidInputError):
        is_isbn(None)
