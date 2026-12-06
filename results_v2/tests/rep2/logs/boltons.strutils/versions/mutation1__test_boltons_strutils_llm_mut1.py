"""Additional regression tests for boltons.strutils aimed at surviving
mutants in singularize, pluralize and the irregular-noun tables.

Each test asserts the exact value produced by the original code, so
that the listed mutations change the result.
"""

import pytest

from boltons.strutils import pluralize, singularize


# ------------------------------------------- mutant 61: `not word or` -> `and`

@pytest.mark.parametrize('word', ['analysis', 'basis', 'axis'])
def test_singularize_irregular_singular_key_returned_unchanged(word):
    # These words are keys in the singular->plural table and end in 's'.
    # The original returns them as-is; the mutant falls through and
    # chops the trailing 's'.
    assert singularize(word) == word


# ------------------------------------- mutant 67: `len(word) == 2` -> `== 3`

def test_singularize_three_letter_es_word_uses_generic_es_rule():
    # Length 3 ending in 'es' with 's' before it: the original strips 'es'
    # via the generic branch, the mutant strips only the last character.
    assert singularize('ses') == 's'


def test_singularize_three_letter_es_word_keeps_title_case():
    assert singularize('Ses') == 'S'


# ----------------------------- mutant 72: word[-4:-3] -> word[+4:-3] (slice)
# ----------------------------- mutant 73: word[-4:-3] -> word[-5:-3] (slice)

def test_singularize_ies_with_vowel_before_ies_uses_else_branch():
    # Character before 'ies' is a vowel, so the '-ies' -> '-y' rule must
    # not apply. Two-character slices starting one further left would
    # wrongly treat the context as non-vowel.
    assert singularize('abcdxoies') == 'abcdxoie'


# ------------------------ mutant 103: word[-2:-1] -> word[+2:-1] (slice)

def test_pluralize_y_after_vowel_adds_s_not_ies():
    # 'turkey': character before 'y' is a vowel, so plain '+s' applies.
    # The mutant slices word[2:-1] == 'rke', which is not a vowel, and
    # produces 'turkies'.
    assert pluralize('turkey') == 'turkeys'


def test_pluralize_y_after_consonant_uses_ies():
    # 'sky': the mutant slice word[2:-1] is empty, which yields 'skys'.
    assert pluralize('sky') == 'skies'


# ---------------- mutants 133-146: entries in the irregular-noun tables
# Each mutant renames either a key (singular) or a value (plural) of one
# irregular pair, so both directions of the pair must be checked.

@pytest.mark.parametrize('singular, plural', [
    ('addendum', 'addenda'),   # mutants 133, 134
    ('alga', 'algae'),         # mutants 135, 136
    ('alumna', 'alumnae'),     # mutants 137, 138
    ('analysis', 'analyses'),  # mutants 141, 142
    ('antenna', 'antennae'),   # mutants 143, 144
    ('appendix', 'appendices'),  # mutants 145, 146
])
def test_irregular_pair_pluralize_direction(singular, plural):
    assert pluralize(singular) == plural


@pytest.mark.parametrize('singular, plural', [
    ('addendum', 'addenda'),
    ('alga', 'algae'),
    ('alumna', 'alumnae'),
    ('analysis', 'analyses'),
    ('antenna', 'antennae'),
    ('appendix', 'appendices'),
])
def test_irregular_pair_singularize_direction(singular, plural):
    assert singularize(plural) == singular
