import pytest

from toolz.itertoolz import diff, merge_sorted, no_pad, partition_all, topk


class Tagged:
    """Items that compare by ``v`` only but remain distinguishable by ``tag``.

    Equal-valued items let a test observe whether a merge takes the left or the
    right item on a tie, which is where ``<`` and ``<=`` differ.
    """

    def __init__(self, v, tag):
        self.v = v
        self.tag = tag

    def __lt__(self, other):
        return self.v < other.v

    def __le__(self, other):
        return self.v <= other.v


class EqAlways:
    def __eq__(self, other):
        return True

    __hash__ = object.__hash__


class EqNever:
    def __eq__(self, other):
        return False

    __hash__ = object.__hash__


class LyingLen:
    """Reports a length that disagrees with the number of items it yields."""

    def __init__(self, items, reported_len):
        self._items = list(items)
        self._len = reported_len

    def __iter__(self):
        return iter(self._items)

    def __len__(self):
        return self._len


# ---------------------------------------- merge_sorted tie-breaking (<, not <=)

def test_merge_sorted_tie_takes_left_item_first_binary():
    # On a tie, the original code keeps the item from the earlier sequence first.
    result = merge_sorted([Tagged(1, 'a')], [Tagged(1, 'b')])
    assert [t.tag for t in result] == ['a', 'b']


def test_merge_sorted_tie_inner_loop_keeps_left_item_first_binary():
    # The second item from seq2 ties with the pending left item; the original
    # yields the left item before it.
    result = merge_sorted([Tagged(5, 'A')], [Tagged(3, 'B'), Tagged(5, 'C')])
    assert [t.tag for t in result] == ['B', 'A', 'C']


def test_merge_sorted_tie_inner_loop_keeps_left_item_first_key():
    result = merge_sorted([Tagged(5, 'A')], [Tagged(3, 'B'), Tagged(5, 'C')],
                          key=lambda t: t.v)
    assert [t.tag for t in result] == ['B', 'A', 'C']


# ------------------------------------------------ partition_all no_pad sentinel

def test_no_pad_sentinel_value_is_pinned():
    assert no_pad == '__no__pad__'


# --------------------------------------- partition_all remainder from len(seq)

def test_partition_all_remainder_uses_reported_len_modulo():
    # len() reports 4, so 4 % 2 == 0 and the final partial chunk is sliced to ().
    seq = LyingLen([1, 2, 3], reported_len=4)
    assert list(partition_all(2, seq)) == [(1, 2), ()]


# ---------------------------------------------------- diff error message

def test_diff_too_few_sequences_error_message_is_exact():
    with pytest.raises(TypeError) as excinfo:
        list(diff((1, 2)))
    assert str(excinfo.value) == 'Too few sequences given (min 2 required)'


# ------------------------------------------ diff comparison uses items[0] (no key)

def test_diff_without_key_compares_against_first_item():
    # count(items[0]) == 1 for (a, b), so the pair is reported. Comparing against
    # items[1] would instead find a == b and suppress it.
    a = EqAlways()
    b = EqNever()
    result = list(diff([a], [b]))
    assert len(result) == 1
    assert result[0][0] is a
    assert result[0][1] is b


# -------------------------------------------- diff comparison uses vals[0] (key)

def test_diff_with_key_compares_against_first_mapped_value():
    a = EqAlways()
    b = EqNever()
    result = list(diff([a], [b], key=lambda x: x))
    assert len(result) == 1
    assert result[0][0] is a
    assert result[0][1] is b


# ------------------------------------------------------ topk non-callable key

def test_topk_non_callable_key_is_applied_not_dropped():
    # With key=1 the ordering is by the second field ('z' > 'm' > 'a').
    # Dropping the key would order by the first field instead.
    result = topk(2, [(1, 'z'), (2, 'a'), (3, 'm')], key=1)
    assert result == ((1, 'z'), (3, 'm'))
