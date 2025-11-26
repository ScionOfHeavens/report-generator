from domain.table.series import Series
import pytest
from typing import Any
  # <-- исправь путь, если файл называется иначе


def test_init_from_list_default_indices():
    s = Series([10, 20, 30], name="nums")
    assert s.name == "nums"
    assert s.indecies == list(range(3))
    assert s.values == [10, 20, 30]
    assert s.count == 3


def test_init_from_list_with_indices():
    s = Series([10, 20, 30], indecies=[100, 200, 300])
    assert s.indecies == [100, 200, 300]
    assert s.values == [10, 20, 30]


def test_init_from_dict():
    s = Series({1: "a", 2: "b"}, name="letters")
    assert s.indecies == [1, 2]
    assert s.values == ["a", "b"]


def test_init_from_another_series():
    s1 = Series([1, 2, 3], name="orig")
    s2 = Series(s1)
    assert s2.name == "orig"
    assert s2.indecies == s1.indecies
    assert s2.values == s1.values


def test_init_invalid_type():
    with pytest.raises(ValueError):
        Series("not-a-list-or-dict")  


def test_init_invalid_indices_length():
    with pytest.raises(ValueError):
        Series([1, 2, 3], indecies=[1, 2])


def test_getitem_single():
    s = Series([10, 20, 30])
    assert s[1] == 20


def test_getitem_by_list_of_indices():
    s = Series([10, 20, 30], indecies=[5, 6, 7])
    s2 = s[[5, 7]]
    assert s2.indecies == [5, 7]
    assert s2.values == [10, 30]


def test_getitem_by_bool_mask():
    s = Series([10, 20, 30])
    s2 = s[[True, False, True]]
    assert s2.values == [10, 30]


def test_getitem_bool_mask_invalid_length():
    s = Series([10, 20, 30])
    with pytest.raises(ValueError):
        _ = s[[True, False]]


def test_to_dict():
    s = Series([10, 20], indecies=["a", "b"])
    assert s.to_dict() == {"a": 10, "b": 20}


def test_astype():
    s = Series(["1", "2", "3"])
    s2 = s.astype(int)
    assert s2.values == [1, 2, 3]


def test_apply():
    s = Series([1, 2, 3])
    s2 = s.apply(lambda x: x * 2)
    assert s2.values == [2, 4, 6]


def test_reduce_lambda():
    s = Series([1, 2, 3, 4])
    result = s.reduce(lambda a, b: a + b)
    assert result == 10


def test_reduce_named_mean():
    s = Series([1, 2, 3])
    assert s.reduce("mean") == 2


def test_reduce_invalid_name():
    s = Series([1, 2, 3])
    with pytest.raises(ValueError):
        s.reduce("unknown")


def test_sort_ascending():
    s = Series({"a": 3, "b": 1, "c": 2})
    s2 = s.sort(asceding=True)
    assert s2.indecies == ["b", "c", "a"]
    assert s2.values == [1, 2, 3]


def test_sort_descending():
    s = Series({"a": 3, "b": 1, "c": 2})
    s2 = s.sort(asceding=False)
    assert s2.indecies == ["a", "c", "b"]
    assert s2.values == [3, 2, 1]


def test_mean():
    s = Series([1, 2, 3])
    assert s.mean() == 2
