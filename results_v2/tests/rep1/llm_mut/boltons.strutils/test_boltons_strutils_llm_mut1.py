import pytest

from boltons.strutils import pluralize, singularize


# ---------------------------------------------------------------- singularize guard
# Mutant 61: 'if not word and word in _IRR_S2P' lets irregular singular-form
# inputs fall through to the suffix rules.

def test_singularize_irregular_singular_ending_in_s_is_returned_unchanged():
    # 'corpus' is an S2P key; original returns it unchanged, a mutated guard
    # would strip the 's' to give 'corpu'.
    assert singularize('corpus') == 'corpus'


def test_singularize_irregular_singular_syllabus_unchanged():
    assert singularize('syllabus') == 'syllabus'


# ---------------------------------------------------------------- singularize len==2 branch
# Mutant 67: 'elif len(word) == 2' changed to '== 3'.

def test_singularize_two_letter_es_takes_len_two_branch():
    # Original returns word[:-1]; mutant evaluates word[-3] and raises IndexError.
    assert singularize('es') == 'e'


def test_singularize_three_letter_word_starting_with_s_before_es():
    # 'ses' ends in 'es' with 's' at index 0; the 'es' rule strips two chars.
    assert singularize('ses') == 's'


# ---------------------------------------------------------------- singularize ies guard
# Mutant 73: word[-4:-3] changed to word[-5:-3] (two-character slice).

def test_singularize_ies_with_vowel_before_ies_is_not_converted():
    # 'xaies': char before 'ies' is 'a' (vowel), so the ies rule is skipped and
    # the 'es' fallback gives 'xaie'. The mutant sees 'xa' (not a substring of
    # 'aeiou') and wrongly produces 'xay'.
    assert singularize('xaies') == 'xaie'


# ---------------------------------------------------------------- pluralize ch rule
# Mutant 119: word.endswith('ch') changed to endswith('XXchXX').

def test_pluralize_church_adds_es_for_ch_ending():
    assert pluralize('church') == 'churches'


def test_pluralize_bench_adds_es_for_ch_ending():
    assert pluralize('bench') == 'benches'


# ---------------------------------------------------------------- irregular table keys/values
# Mutants 133-145: each entry in _IRR_S2P has its key or value corrupted.
# Each test checks both directions so either corruption is caught.

def test_irregular_addendum_key_pluralize():
    # Mutant 133 changes the key; pluralize then falls back to 'addendums'.
    assert pluralize('addendum') == 'addenda'


def test_irregular_addendum_value_pluralize():
    # Mutant 134 changes the value to 'XXaddendaXX'.
    assert pluralize('addendum') == 'addenda'


def test_irregular_addenda_singularize():
    # Covers the reverse-index side of the 'addendum' entry.
    assert singularize('addenda') == 'addendum'


def test_irregular_alga_key_pluralize():
    assert pluralize('alga') == 'algae'


def test_irregular_algae_singularize():
    assert singularize('algae') == 'alga'


def test_irregular_alumna_key_pluralize():
    assert pluralize('alumna') == 'alumnae'


def test_irregular_alumnae_singularize():
    assert singularize('alumnae') == 'alumna'


def test_irregular_alumnus_key_pluralize():
    assert pluralize('alumnus') == 'alumni'


def test_irregular_alumni_singularize():
    assert singularize('alumni') == 'alumnus'


def test_irregular_analysis_key_pluralize():
    assert pluralize('analysis') == 'analyses'


def test_irregular_analyses_singularize():
    assert singularize('analyses') == 'analysis'


def test_irregular_antenna_key_pluralize():
    assert pluralize('antenna') == 'antennae'


def test_irregular_antennae_singularize():
    assert singularize('antennae') == 'antenna'


def test_irregular_appendix_key_pluralize():
    assert pluralize('appendix') == 'appendices'


def test_irregular_appendices_singularize():
    assert singularize('appendices') == 'appendix'
