import pytest

from string_utils.validation import is_email


# Line 242 runs only when split('@') raises ValueError (2+ "@" signs) AND
# ESCAPED_AT_SIGN finds an "@" inside a quoted local part. The function then
# replaces that "@" with "a" and recurses on the rewritten address.


def test_is_email_escaped_at_inside_quotes_recurses_and_returns_true():
    # '"a@b"@example.com' has 3 tokens after split('@') -> ValueError.
    # The "@" inside the quotes is substituted with "a", giving '"aab"@example.com',
    # which is a valid address with a quoted local part.
    assert is_email('"a@b"@example.com') is True


def test_is_escaped_at_recursion_result_false_when_rewritten_address_invalid():
    # After substitution the address becomes '"aab"@exa mple.com', which has a
    # space in the domain, so the recursive call must return False.
    assert is_email('"a@b"@exa mple.com') is False


def test_is_email_escaped_at_recursion_returns_false_for_invalid_domain_only():
    # Same substitution path, but the rewritten quoted local part is valid and the
    # tail is an invalid domain (no TLD dot), so the recursive result is False.
    assert is_email('"x@y"@localhost!') is False
