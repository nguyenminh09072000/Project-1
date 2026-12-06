"""Tests that kill surviving mutants in singularize / pluralize and the
irregular-word tables of boltons.strutils.

Skipped as equivalent (behaviour identical to the original):
  - mutant 68: word[:+1] equals word[:-1] for two-character words.
  - mutant 77 and mutant 108: the 'XX...XX' substrings can never match
    because the word has already been lowercased.
"""

import pytest

from boltons.strutils import (
    _IRR_P2S,
    _IRR_S2P,
    pluralize,
    singularize,
)


# ---------------------------------------------------------------- irregular table entries

IRREGULAR_PAIRS = [
    ('addendum', 'addenda'),
    ('alga', 'algae'),
    ('alumna', 'alumnae'),
    ('alumnus', 'alumni'),
    ('analysis', 'analyses'),
    ('antenna', 'antennae'),
]


@pytest.mark.parametrize('singular, plural', IRREGULAR_PAIRS)
def test_irregular_table_entries_exact(singular, plural):
    # Kills mutants 133-144: each table entry is renamed to an XX-marked
    # string in one of the two dictionaries.
    assert _IRR_S2P[singular] == plural
    assert _IRR_P2S[plural] == singular


@pytest.mark.parametrize('singular, plural', IRREGULAR_PAIRS)
def test_pluralize_uses_irregular_table(singular, plural):
    assert pluralize(singular) == plural


@pytest.mark.parametrize('singular, plural', IRREGULAR_PAIRS)
def test_singularize_uses_irregular_table(singular, plural):
    assert singularize(plural) == singular


# ---------------------------------------------------------------- singularize: irregular singular ending in 's' (mutant 61)

@pytest.mark.parametrize('word', [
    'corpus', 'genus', 'analysis', 'alumnus', 'octopus',
    'crisis', 'axis', 'basis', 'oasis', 'thesis', 'synopsis',
])
def test_singularize_irregular_singular_ending_in_s_is_unchanged(word):
    # These words are keys of the S->P table. The original returns them
    # unchanged; a mutant that skips that early return would strip the
    # trailing 's' via the generic rules.
    assert singularize(word) == word


def test_singularize_irregular_singular_capitalised_is_unchanged():
    assert singularize('Corpus') == 'Corpus'


# ---------------------------------------------------------------- singularize: two-character and length-3 words (mutants 67, 225-equivalent paths)

def test_singularize_two_char_plural_strips_last_char():
    # Mutant 67 (len == 3 instead of len == 2) makes this fall through to
    # the 'es' check, where word[-3] raises IndexError.
    assert singularize('es') == 'e'


def test_singularize_length_three_word_ending_es_with_s_before():
    # Original: endswith('es') and word[-3] == 's' -> word[:-2] == 's'.
    # Mutant 67 takes the len == 3 branch instead and returns 'se'.
    assert singularize('ses') == 's'


# ---------------------------------------------------------------- singularize: 'ies' rule with vowel before 'ies' (mutants 72, 73)

def test_singularize_ies_with_vowel_before_is_not_y_form():
    # word[-4] is 'a' (a vowel), so the 'ies' -> 'y' rule must not apply.
    # Original: falls through to the generic rule -> 'bcdefgaie'.
    # Mutant 72 (word[+4:-3]) and mutant 73 (word[-5:-3]) both evaluate
    # the vowel check on a multi-character slice that is not a substring
    # of 'aeiou', so they wrongly produce 'bcdefgay'.
    assert singularize('bcdefgaies') == 'bcdefgaie'


# ---------------------------------------------------------------- pluralize: 'y' rule with vowel before 'y' (mutant 103)

def test_pluralize_y_after_vowel_just_adds_s():
    # word[-2] is 'e' (a vowel), so 'alley' -> 'alleys', not 'alleies'.
    # Mutant 103 (word[+2:-1]) makes the vowel check see 'lle', which is
    # not in 'aeiou', so it wrongly applies the 'ies' rule.
    assert pluralize('alley') == 'alleys'
