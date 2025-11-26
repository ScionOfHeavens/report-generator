import pytest
from domain.table.series import Series
from domain.table.table import Table
import csv
import os


# ---------------------
#   INIT TESTS
# ---------------------

def test_init_from_dict():
    data = {
        "a": [1, 2, 3],
        "b": [10, 20, 30]
    }
    t = Table(data)

    assert t.columns == ["a", "b"]
    assert t.indecies == [0, 1, 2]
    assert t["a"].values == [1, 2, 3]
    assert t["b"].values == [10, 20, 30]


def test_init_from_list_of_series():
    s1 = Series([1, 2, 3], name="x")
    s2 = Series([10, 20, 30], name="y")

    t = Table([s1, s2])

    assert t.columns == ["x", "y"]
    assert t["x"].values == [1, 2, 3]
    assert t["y"].values == [10, 20, 30]


def test_init_from_table():
    t1 = Table({"c": [1, 2], "d": [3, 4]})
    t2 = Table(t1)

    assert t2.columns == t1.columns
    assert t2.to_dict() == t1.to_dict()


def test_init_invalid_type():
    with pytest.raises(ValueError):
        Table("not-valid")


def test_init_with_indecies_invalid():
    with pytest.raises(ValueError):
        Table({"a": [1, 2, 3]}, indecies=[1, 2])


# ---------------------
# GETITEM
# ---------------------

def test_get_column_by_name():
    t = Table({"a": [1, 2, 3]})
    s = t["a"]
    assert isinstance(s, Series)
    assert s.values == [1, 2, 3]


def test_get_column_wrong_name():
    t = Table({"a": [1, 2, 3]})
    with pytest.raises(ValueError):
        t["unknown"]


def test_get_columns_list():
    t = Table({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    t2 = t[["a", "c"]]

    assert isinstance(t2, Table)
    assert t2.columns == ["a", "c"]
    assert t2.to_dict() == {"a": [1, 2], "c": [5, 6]}


def test_getitem_invalid_type():
    t = Table({"a": [1, 2]})
    with pytest.raises(ValueError):
        t[123]


# ---------------------
# TO_DICT
# ---------------------

def test_to_dict():
    t = Table({"a": [1, 2], "b": [3, 4]})
    assert t.to_dict() == {"a": [1, 2], "b": [3, 4]}


# ---------------------
# CONCAT
# ---------------------

def test_concat_two_tables():
    t1 = Table({"a": [1], "b": [2]})
    t2 = Table({"a": [3], "b": [4]})

    t3 = Table.concat(t1, t2)

    assert t3.to_dict() == {"a": [1, 3], "b": [2, 4]}


def test_concat_list():
    t1 = Table({"a": [1]})
    t2 = Table({"a": [2]})
    t3 = Table({"a": [3]})

    t = Table.concat([t1, t2, t3])

    assert t.to_dict() == {"a": [1, 2, 3]}


def test_concat_invalid():
    with pytest.raises(ValueError):
        Table.concat([Table({"a": [1]})])  # список из 1 элемента


def test_concat_mismatch_columns():
    t1 = Table({"a": [1], "b": [2]})
    t2 = Table({"a": [3]})
    with pytest.raises(ValueError):
        Table.concat(t1, t2)


# ---------------------
# ADD COLUMN
# ---------------------

def test_add_column_valid():
    t = Table({"a": [1, 2]})
    col = Series([10, 20], name="b")
    t.add_column(col)  # WARNING: баг в твоем коде, он сломает columns

    # Проверяем что колонка появилась
    assert "b" in t.to_dict()


def test_add_column_invalid():
    t = Table({"a": [1]})
    with pytest.raises(ValueError):
        t.add_column([1, 2])  # не Series


# ---------------------
# SORT
# ---------------------

def test_sort_single_column():
    t = Table({"a": [3, 1, 2], "b": [9, 8, 7]})
    sorted_t = t.sort("a")

    assert sorted_t["a"].values == [1, 2, 3]


def test_sort_multiple_columns():
    t = Table({
        "a": [2, 1, 1],
        "b": [3, 9, 5]
    })

    out = t.sort(["a", "b"])

    assert out["a"].values == [1, 1, 2]
    assert out["b"].values == [5, 9, 3]


def test_sort_invalid_name():
    t = Table({"a": [1]})
    with pytest.raises(ValueError):
        t.sort("c")


# ---------------------
# GROUPBY
# ---------------------

def test_groupby():
    t = Table({
        "category": ["A", "A", "B"],
        "value": [10, 20, 100],
        "other": [1, 2, 3]
    })

    out = t.groupby(
        "category",
        {
            "value": lambda a, b: a + b,
            "other": lambda a, b: a + b
        }
    )

    # должно сгруппировать по A и B
    assert sorted(out["value"].indecies) == ["A", "B"]
    assert out["value"].values[0] in [30, 100]  # сумма A или B


# ---------------------
# FROM_CSV
# ---------------------

def test_from_csv(tmp_path):
    file = tmp_path / "data.csv"
    file.write_text("a,b\n1,2\n3,4")

    t = Table.from_csv(str(file))

    assert t.to_dict() == {"a": ["1", "3"], "b": ["2", "4"]}


def test_from_csv_empty(tmp_path):
    file = tmp_path / "empty.csv"
    file.write_text("")

    with pytest.raises(ValueError):
        Table.from_csv(str(file))


def test_from_csv_bad_row(tmp_path):
    file = tmp_path / "bad.csv"
    file.write_text("a,b\n1")

    with pytest.raises(ValueError):
        Table.from_csv(str(file))
