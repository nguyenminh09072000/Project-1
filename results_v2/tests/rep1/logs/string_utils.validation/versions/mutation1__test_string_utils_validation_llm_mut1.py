"""
Additional regression tests aimed at mutants that survived the first suite.

Equivalent mutants (no observable behaviour change, so no test can kill them):
  - mutant 17 and mutant 29: `product -= ...` gives -S, and (-S) % m == 0 iff S % m == 0,
    so the ISBN checksum result is unchanged for both m = 10 and m = 11.
  - mutant 56: a 321-character input can never pass the later head/tail checks
    (head <= 64 plus '@' plus tail <= 255 is at most 320), so the result is still False.
  - mutant 57 and mutant 66: EMAIL_RE already rejects a local part that starts or ends
    with '.', so removing the explicit guard does not change the result.
  - mutant 67: EMAIL_RE already rejects consecutive dots in the local part.
  - mutant 151: replacing spaces with 'XXXX' only adds 'X' to the character set, which
    cannot change whether all lowercase ascii letters are present.
"""

import pytest

import string_utils.validation as validation_module
from string_utils.validation import (
    is_email,
    is_isbn,
    is_isbn_13,
    is_snake_case,
    is_credit_card,
)


# A valid 320-character address: 64-char local part, '@', and a 255-char domain whose
# labels are all at most 63 characters long.
TAIL_255 = ('b' * 63 + '.') + ('b' * 63 + '.') + ('b' * 63 + '.') + ('c' * 59) + '.com'
HEAD_64 = 'a' * 64


def _checker(value, *args):
    # Access the private helper by attribute name (no name mangling outside a class body).
    return getattr(validation_module, '__ISBNChecker')(value, *args)


# ---------------------------------------------------------------- __ISBNChecker default normalize (mutant 0)

def test_isbn_checker_default_normalize_strips_hyphens():
    assert _checker('978-0312498580').input_string == '9780312498580'


def test_isbn_checker_default_normalize_strips_all_hyphens():
    assert _checker('1-5-0-6-7-1-5-2-1-4').input_string == '1506715214'


# ---------------------------------------------------------------- ISBN-13 checksum accumulation (mutant 16)

def test_is_isbn_13_checksum_with_nonzero_last_digit_is_true():
    # 978-0-306-40615-7 is a valid ISBN-13 whose weighted sum is 100 with a nonzero last term
    assert is_isbn_13('9780306406157') is True


def test_is_isbn_13_hyphenated_with_nonzero_last_digit_is_true():
    assert is_isbn_13('978-0306406157') is True


def test_is_isbn_nonzero_last_digit_is_true():
    assert is_isbn('9780306406157') is True


def test_isbn_checker_is_isbn_13_accumulates_all_digits():
    assert _checker('9780306406157').is_isbn_13() is True


# ---------------------------------------------------------------- is_email length boundaries (mutants 55, 64)

def test_is_email_total_length_exactly_320_is_accepted():
    value = HEAD_64 + '@' + TAIL_255
    assert len(value) == 320
    assert is_email(value) is True


def test_is_email_tail_exactly_255_is_accepted():
    assert len(TAIL_255) == 255
    assert is_email('a@' + TAIL_255) is True


# ---------------------------------------------------------------- is_email escaped space removal (mutant 72)

def test_is_email_escaped_space_before_dot_is_not_rewritten():
    # removing the escaped space leaves '.a' which is not a valid local part
    assert is_email('\\ .a@example.com') is False


# ---------------------------------------------------------------- is_email quoted head detection (mutants 76, 78)

def test_is_email_head_with_only_leading_quote_is_not_unquoted():
    assert is_email('"abc@example.com') is False


def test_is_email_quoted_head_with_space_before_dot_is_rejected():
    # spaces are removed inside the quotes before stripping them, giving '.a' which is invalid
    assert is_email('". a"@example.com') is False


# ---------------------------------------------------------------- is_email quoted head slicing (mutants 79, 81)

def test_is_email_single_char_quoted_head_is_accepted():
    # slicing [2:-1] or [1:-2] would empty the head and make this fail
    assert is_email('"a"@example.com') is True


# ---------------------------------------------------------------- is_email recursive escaped @ replacement (mutant 88)

def test_is_email_escaped_at_inside_quotes_respects_head_length():
    # the '@' inside the quotes is replaced by 'a' (same length) before recursing, so the
    # quoted head is 64 characters and is accepted; replacing it with 'XXaXX' would
    # lengthen the head beyond 64 and reject it
    value = '"' + 'a' * 31 + '@' + 'b' * 30 + '"' + '@example.com'
    assert is_email(value) is True


# ---------------------------------------------------------------- credit card error message (mutant 94)

def test_is_credit_card_unknown_type_message_is_exact():
    with pytest.raises(KeyError) as exc:
        is_credit_card('4111111111111111', 'NOPE')
    expected = 'Invalid card type "NOPE". Valid types are: ' + ', '.join(
        validation_module.CREDIT_CARDS.keys()
    )
    assert exc.value.args[0] == expected


# ---------------------------------------------------------------- is_snake_case regex map keys (mutants 102, 103)

def test_is_snake_case_default_separator_rejects_trailing_space_junk():
    # the anchored snake case regex rejects trailing content
    assert is_snake_case('foo_bar baz') is False


def test_is_snake_case_default_separator_rejects_trailing_punctuation():
    assert is_snake_case('foo_bar!') is False


def test_is_snake_case_dash_separator_rejects_trailing_space_junk():
    assert is_snake_case('foo-bar baz', '-') is False


def test_is_snake_case_dash_separator_rejects_trailing_punctuation():
    assert is_snake_case('foo-bar!', '-') is False
