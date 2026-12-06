import pytest

from boltons.strutils import pluralize, singularize


# ---------------------------------------------------------------------------
# Irregular pairs whose table entries are mutated (mutants 133-146).
# Each pair must hold in both directions; a mutated key or value breaks one
# direction (pluralize looks up _IRR_S2P, singularize looks up _IRR_P2S).
# ---------------------------------------------------------------------------

IRREGULAR_PAIRS = [
    ("addendum", "addenda"),
    ("alga", "algae"),
    ("alumna", "alumnae"),
    ("alumnus", "alumni"),
    ("analysis", "analyses"),
    ("antenna", "antennae"),
    ("appendix", "appendices"),
]


@pytest.mark.parametrize("singular, plural", IRREGULAR_PAIRS)
def test_pluralize_irregular_pair(singular, plural):
    assert pluralize(singular) == plural


@pytest.mark.parametrize("singular, plural", IRREGULAR_PAIRS)
def test_singularize_irregular_pair(singular, plural):
    assert singularize(plural) == singular


@pytest.mark.parametrize("singular, plural", [
    ("Addendum", "Addenda"),
    ("ALGA", "ALGAE"),
    ("Alumnus", "Alumni"),
    ("ANALYSIS", "ANALYSES"),
])
def test_irregular_pair_preserves_case(singular, plural):
    assert pluralize(singular) == plural
    assert singularize(plural) == singular


# ---------------------------------------------------------------------------
# singularize: an irregular *singular* that ends in 's' (mutant 61).
# The original returns it unchanged because it is a key of _IRR_S2P; the
# mutant instead applies the trailing-s rule and strips the 's'.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("word, expected", [
    ("axis", "axis"),
    ("Axis", "Axis"),
    ("analysis", "analysis"),
    ("ANALYSIS", "ANALYSIS"),
])
def test_singularize_irregular_singular_ending_in_s_is_unchanged(word, expected):
    assert singularize(word) == expected


# ---------------------------------------------------------------------------
# singularize: 'es' rule guarded by len(word) == 2 (mutant 67).
# With a three-letter word such as 'ses', the original takes the
# word[-3] == 's' branch and returns 's'; the mutant strips one character.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("word, expected", [
    ("ses", "s"),
    ("Ses", "S"),
    ("SES", "S"),
])
def test_singularize_three_letter_es_word(word, expected):
    assert singularize(word) == expected


# ---------------------------------------------------------------------------
# pluralize: 'y' preceded by a consonant (mutant 103).
# The original inspects word[-2:-1]; the mutant inspects word[2:-1], which is
# empty for three-letter words, so the 'ies' rule is skipped.
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("word, expected", [
    ("pry", "pries"),
    ("ply", "plies"),
    ("Pry", "Pries"),
])
def test_pluralize_three_letter_consonant_y_word(word, expected):
    assert pluralize(word) == expected


# Skipped (equivalent mutants):
#   mutant 68: word[:+1] equals word[:-1] for two-character words, the only
#              input that reaches that branch.
#   mutant 77: word[-4:-3] is never 'X' because the word is lower-cased, so
#              'XXaeiouXX' and 'aeiou' give identical membership results.
#   mutant 108: same reasoning as mutant 77 for word[-2:-1].
