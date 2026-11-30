from collections import OrderedDict

import pytest

from toolz.dicttoolz import dissoc


class RecordingDict(dict):
    """dict subclass that counts calls to update() so the chosen path is observable."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update_calls = 0

    def update(self, *args, **kwargs):
        self.update_calls += 1
        super().update(*args, **kwargs)


def _ten_items():
    return {i: i for i in range(10)}


def test_dissoc_update_path_single_missing_key_is_skipped():
    d = _ten_items()
    result = dissoc(d, 'missing', factory=RecordingDict)
    assert isinstance(result, RecordingDict)
    assert result.update_calls == 1
    assert result == _ten_items()


def test_dissoc_update_path_missing_key_before_present_key_continues_loop():
    d = _ten_items()
    result = dissoc(d, 'missing', 3, factory=RecordingDict)
    assert result.update_calls == 1
    assert 3 not in result
    assert result == {i: i for i in range(10) if i != 3}


def test_dissoc_update_path_missing_key_after_present_key_is_skipped():
    d = _ten_items()
    result = dissoc(d, 3, 'missing', factory=RecordingDict)
    assert result.update_calls == 1
    assert result == {i: i for i in range(10) if i != 3}


def test_dissoc_update_path_several_missing_keys_leave_dict_unchanged():
    d = _ten_items()
    result = dissoc(d, 'a', 'b', factory=RecordingDict)
    assert result.update_calls == 1
    assert result == _ten_items()


def test_dissoc_update_path_missing_integer_keys_interleaved_with_present_keys():
    d = _ten_items()
    result = dissoc(d, 100, 1, 200, 7, factory=RecordingDict)
    assert result.update_calls == 1
    assert result == {i: i for i in range(10) if i not in (1, 7)}


def test_dissoc_update_path_missing_keys_do_not_mutate_input():
    d = _ten_items()
    dissoc(d, 'missing', 'other', 4)
    assert d == _ten_items()


def test_dissoc_update_path_missing_key_default_factory_result_equals_copy():
    d = _ten_items()
    result = dissoc(d, 'missing')
    assert result == d
    assert result is not d


def test_dissoc_update_path_missing_key_with_ordered_factory_keeps_order():
    d = OrderedDict((k, k) for k in range(10))
    result = dissoc(d, 'missing', 4, factory=OrderedDict)
    assert isinstance(result, OrderedDict)
    assert list(result.keys()) == [0, 1, 2, 3, 5, 6, 7, 8, 9]
