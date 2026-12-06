import pytest

import string_utils.validation
from string_utils.errors import InvalidInputError
from string_utils.validation import (
    is_email,
    is_credit_card,
    is_isbn_13,
    is_snake_case,
)

ISBN_CHECKER = getattr(string_utils.validation, '__ISBNChecker')

# Mutants intentionally NOT targeted (behaviour identical to the original):
#   - ISBN-13 / ISBN-10 `product -=` (mutants 17, 29): -S % m == 0 iff S % m == 0.
#   - is_email `len > 321` (mutant 56): any string of length 321 is rejected by the
#     head/tail length limits (head <= 64, tail <= 255 leaves at most 319 chars).
#   - is_palindrome-style pangram SPACES_RE replacement (mutant 151): 'X' or ''
#     does not change whether all lowercase ascii letters are present.
# Mutant 88 (ESCAPED_AT_SIGN replacement) could not be reliably targeted without
# the _regex source, so it is left untested rather than guessed at.


# ISBN checker: default normalize argument (mutant 0)

def test_isbn_checker_default_normalize_strips_hyphens():
    checker = ISBN_CHECKER('978-0')
    assert checker.input_string == '9780'


# ISBN-13 checksum accumulation (mutant 16)

def test_is_isbn_13_rejects_when_only_last_digit_contributes_to_sum():
    # Weighted sum of '9780312498570' is 117, so the check digit is invalid.
    # A mutant that overwrites `product` instead of accumulating would see
    # only the last digit (0) and wrongly report a valid ISBN.
    assert is_isbn_13('9780312498570') is False


def test_isbn_checker_isbn13_weighted_sum_is_cumulative():
    checker = ISBN_CHECKER('9780312498570', True)
    assert checker.is_isbn_13() is False


# is_email length boundary (mutant 55)

def test_is_email_total_length_exactly_320_is_accepted():
    email = 'a' * 64 + '@' + 'b' * 251 + '.com'
    assert len(email) == 320
    assert is_email(email) is True


# is_email quoted local part fallback (mutants 72, 76, 78, 79, 81)

def test_is_email_escaped_space_before_quoted_local_part_is_removed():
    # Escaped space is stripped before the quote check; replacing it with
    # letters would leave an unquoted '"' in the local part.
    assert is_email('\\ "a"@example.com') is True


def test_is_email_head_starting_with_quote_only_is_not_unquoted():
    # Only a leading quote: no quote stripping, so the local part is invalid.
    assert is_email('"ab@example.com') is False


def test_is_email_head_ending_with_quote_only_is_not_unquoted():
    assert is_email('ab"@example.com') is False


def test_is_email_quoted_space_only_local_part_is_rejected():
    # Spaces inside quotes are removed, leaving an empty local part.
    # Replacing spaces with letters would wrongly yield a valid address.
    assert is_email('" "@example.com') is False


def test_is_email_single_char_quoted_local_part_is_accepted():
    # Stripping exactly one character from each side keeps 'a'.
    assert is_email('"a"@example.com') is True


# is_credit_card unknown type error message (mutants 93, 94)

def test_is_credit_card_unknown_type_message_has_exact_prefix():
    with pytest.raises(KeyError) as exc_info:
        is_credit_card('4111111111111111', 'NOPE')
    message = exc_info.value.args[0]
    prefix = 'Invalid card type "NOPE". Valid types are: '
    assert message.startswith(prefix)


def test_is_credit_card_unknown_type_message_lists_exact_types():
    with pytest.raises(KeyError) as exc_info:
        is_credit_card('4111111111111111', 'NOPE')
    message = exc_info.value.args[0]
    listed = message[len('Invalid card type "NOPE". Valid types are: '):].split(', ')
    assert len(listed) == 6
    assert set(listed) == {
        'VISA', 'MASTERCARD', 'AMERICAN_EXPRESS', 'DINERS_CLUB', 'DISCOVER', 'JCB',
    }


def test_is_credit_card_unknown_type_message_has_no_stray_markers():
    with pytest.raises(KeyError) as exc_info:
        is_credit_card('4111111111111111', 'NOPE')
    assert 'XX' not in exc_info.value.args[0]


# is_snake_case dispatch and anchoring (mutants 102, 103)

def test_is_snake_case_underscore_rejects_trailing_invalid_character():
    assert is_snake_case('foo_bar!') is False


def test_is_snake_case_dash_rejects_trailing_invalid_character():
    assert is_snake_case('foo-bar!', '-') is False
