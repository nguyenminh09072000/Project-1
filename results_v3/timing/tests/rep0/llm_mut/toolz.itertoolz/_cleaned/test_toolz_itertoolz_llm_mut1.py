"""Additional tests that kill surviving mutants in toolz.itertoolz.

Mutants intentionally not targeted, because they are behaviourally equivalent
to the original code:

* line 735 (``len(seq) % n`` -> ``len(seq) / n``): a float slice index raises
  TypeError, which the existing ``except TypeError`` fallback catches. The
  binary search returns the same index, so the output is unchanged.
* line 741 (``lo, hi = 0, n`` -> ``1, n``): ``prev[0]`` is always a real item
  (a group only exists if at least one source element was produced), so the
  first pad index is always >= 1 and the search returns the same index.
* line 956 / line 961 (``items[0]`` -> ``items[1]`` in ``diff``): for tuples of
  length N, ``items.count(x) == N`` holds exactly when every element equals x,
  so testing against ``items[0]`` or ``items[1]`` gives the same result.
"""

import threading

import pytest

from toolz.itertoolz import diff, merge_sorted, no_pad, partition_all, topk


class _Tagged:
    """Items that compare by ``value`` but remain distinguishable by ``tag``."""

    def __init__(self, value, tag):
        self.value = value
        self.tag = tag

    def __eq__(self, other):
        return self.value == other.value

    def __lt__(self, other):
        return self.value < other.value

    def __le__(self, other):
        return self.value <= other.value


def _tags(items):
    return [item.tag for item in items]


def _run_with_timeout(func, timeout=5.0):
    """Run ``func`` in a daemon thread and fail if it does not finish in time."""
    box = {}

    def target():
        box['value'] = func()

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(timeout)
    assert not thread.is_alive(), 'function did not terminate (possible infinite loop)'
    return box['value']


# ---------------------------------------------------------------------------
# merge_sorted: ties must prefer the first sequence (strict '<' comparison)
# ---------------------------------------------------------------------------

def test_merge_sorted_tie_between_single_items_prefers_first_sequence():
    # Equal values: the first sequence's item must come out first.
    result = list(merge_sorted([_Tagged(1, 'a')], [_Tagged(1, 'b')]))
    assert _tags(result) == ['a', 'b']


def test_merge_sorted_tie_inside_inner_loop_keeps_pending_first_item_first():
    # The second sequence's 2 ties with the pending first-sequence 2.
    result = list(merge_sorted([_Tagged(2, 'a')], [_Tagged(1, 'b'), _Tagged(2, 'c')]))
    assert _tags(result) == ['b', 'a', 'c']


def test_merge_sorted_key_tie_inside_inner_loop_keeps_pending_first_item_first():
    result = list(
        merge_sorted(
            [(2, 'a')],
            [(1, 'b'), (2, 'c')],
            key=lambda t: t[0],
        )
    )
    assert result == [(1, 'b'), (2, 'a'), (2, 'c')]


# ---------------------------------------------------------------------------
# module constant
# ---------------------------------------------------------------------------

def test_no_pad_sentinel_value_is_pinned():
    assert no_pad == '__no__pad__'


# ---------------------------------------------------------------------------
# partition_all: iterator-based binary search must halve the range correctly
# ---------------------------------------------------------------------------

def test_partition_all_iterator_binary_search_midpoint_halving_terminates_correctly():
    # With n=9 and only two real items, a mid computed as (lo + hi) // 3
    # never converges, so the computation runs in a worker thread with a
    # timeout to keep the suite from hanging.
    result = _run_with_timeout(lambda: list(partition_all(9, iter([0, 1]))))
    assert result == [(0, 1)]


# ---------------------------------------------------------------------------
# diff: exact error message for too few sequences
# ---------------------------------------------------------------------------

def test_diff_too_few_sequences_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        list(diff())
    assert str(excinfo.value) == 'Too few sequences given (min 2 required)'


# ---------------------------------------------------------------------------
# topk: a non-callable key must be converted to an index getter
# ---------------------------------------------------------------------------

def test_topk_non_callable_key_selects_by_index_not_natural_order():
    # Natural ordering would pick (5, 1); index-1 ordering picks (1, 9).
    assert topk(1, [(5, 1), (1, 9)], key=1) == ((1, 9),)


def test_topk_non_callable_key_selects_by_index_for_multiple_results():
    assert topk(2, [(5, 1), (1, 9)], key=1) == ((1, 9), (5, 1))
