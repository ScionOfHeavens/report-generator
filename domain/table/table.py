from __future__ import annotations
import csv
from typing import Any, Callable

from domain.table.series import Series

class Table:
    __columns : dict[str, Series]
    __indecies: list
    __column_names: list[str]

    @property
    def indecies(self):
        return self.__indecies
    @property
    def columns(self):
        return self.__column_names


    def __update_indecies(self):
        for column in self.__column_names:
            self.__columns[column] = Series(self.__columns[column], indecies=self.__indecies, name=column)

    def __validate_column_names(self, new_columns):
        if len(new_columns) != len(self.__column_names):
            raise ValueError(f"Длина новых bvty {len(new_columns)} должна соответствовать длине старых {len(self.__column_names)}")
        if any(index not in self.__column_names for index in new_columns):
            raise ValueError("Не соответствие  индексов")

    def __init__(self, data, *, indecies: list = None, columns: list[str] = None):
        if not isinstance(data, (dict, Table, list)):
            raise ValueError("Несоответствие типу")
        
        if isinstance(data, dict):
            self.__columns = {name: Series(values, name=name) for name, values in data.items()}
            self.__column_names = [name for name, values in data.items()]
            self.__indecies = indecies if indecies is not None else list(range(len(data[self.__column_names[0]])))
        if isinstance(data, list) and isinstance(data[0], Series):
            self.__columns = { serie.name: Series(serie) for serie in data}
            self.__column_names = [ serie.name for serie in data ]
            self.__indecies = data[0].indecies
        if isinstance(data, Table):
            self.__columns = {column: Series(data[column]) for column in data.columns}
            self.__column_names = data.columns
            self.__indecies = data.indecies

        try:
            self.__update_indecies()
        except Exception as e:
            raise ValueError("Индексы таблиц не соответсвуют друг другу")
        if (indecies is not None):
            Series(self.__columns[self.__column_names[0]], indecies=indecies)
            self.__indecies = indecies
            try:
                self.__update_indecies()
            except:
                raise ValueError("Переданные индексы не соовтетсвуют индексам в таблицах")
        if (columns is not None):
            self.__validate_column_names(columns)
            self.__column_names = columns

    def to_dict(self):
        return {self.__columns[column].name:self.__columns[column].values for column in self.__column_names}

    def __getitem__(self, key):
        if not isinstance(key, (str, list)):
            raise ValueError("Несоответствие типу ключа")
        if isinstance(key, str):
            if key not in self.__column_names:
                raise ValueError("Несоответствие типу ключа")
            return self.__columns[key]
        if not isinstance(key[0], str):
            raise ValueError("Несоответствие типу ключа")

        values = list(filter(lambda serie: serie.name in key, self.__columns.values()))
        return Table({serie.name: serie for serie in values}, indecies=self.indecies)

    @staticmethod
    def concat(one: "Table" | list["Table"], other: "Table" = None) -> "Table":
        if isinstance(one, list):
            if len(one) < 2:
                raise ValueError("Не получится конкатенировать меньше 2 таблиц")
            if len(one) > 2:
                other = Table.concat(one[1:])
                one = one[0]
            else:
                other = one[1]
                one = one[0]
            return Table.concat(one, other)
        if not isinstance(one, Table) or not isinstance(other, Table):
            raise ValueError("Должны быть только Table")

        d1 = one.to_dict()
        d2 = other.to_dict()
        if len(d1) != len(d2):
            raise ValueError("Не соответствие количества столбцов таблиц")
        keys = {v for v in list(d1.keys()) + list(d2.keys())}
        if len(keys) != len(d1.keys()):
            raise ValueError("Не соответствие названий столбцов таблиц")

        data = dict()
        for key in keys:
            data[key] = d1[key] + d2[key]
        return Table(data)

    def add_column(self, column: Series):
        if not isinstance(column, Series):
            raise ValueError("Это может быть только Series")
        self.__columns[column.name] = column
        self.__column_names = column.name

    def sort(self, column_names: str | list[str], asceding:bool|list[bool] = True):
        if isinstance(column_names, str):
            column_names = [column_names]
        if not isinstance(column_names, list) or not isinstance(column_names[0], str):
            raise ValueError("Имена столбцов могут быть только строки")
        if any(column_name not in self.__column_names for column_name in column_names):
            raise ValueError("Имена столбцов должны соответсвовать значениям в таблице")
        asceding = [asceding for i in range(len(column_names))] if isinstance(asceding, bool) else asceding
        if len(asceding) != len(column_names):
            raise ValueError("кол-во флагов порядка должно соответсвовать кол-ву именований столбцов")

        new_columns = {name: Series(serie) for name, serie in self.__columns.items()}
        for index, column in enumerate(reversed(column_names)):
            new_columns[column] = new_columns[column].sort(asceding[index])
            indecies = new_columns[column].indecies
            for name in new_columns.keys():
                new_columns[name] = Series(new_columns[name], indecies=indecies)
        return Table(list(new_columns.values()))

    def groupby(self, column_name: str, column_names_and_funcs_to_reduce: dict[str, Callable]):
        column = self.__columns[column_name]
        unique = list(set(column.values))
        new_columns = []
        for name, func in column_names_and_funcs_to_reduce.items():
            new_values = {}
            for value in unique:
                mask = column.apply(lambda v: v == value).values
                new_values[value] = self.__columns[name][mask].reduce(func)
            new_columns.append(Series(new_values, name=name))
        return Table(new_columns, columns=list(column_names_and_funcs_to_reduce.keys()))

    @classmethod
    def from_csv(cls, path: str, *, delimiter: str = ",", encoding: str = "utf-8"):
        """
        Читает CSV-файл и создаёт объект Table.
        Первая строка файла считается названием колонок.
        """
        with open(path, "r", encoding=encoding, newline="") as f:
            reader = csv.reader(f, delimiter=delimiter)
            rows = list(reader)

        if not rows:
            raise ValueError("CSV-файл пуст")

        # Первая строка — названия колонок
        headers = rows[0]

        # Инициализация словаря колонок пустыми списками
        columns_data = {header: [] for header in headers}

        # Заполняем данные
        for row in rows[1:]:
            if len(row) != len(headers):
                raise ValueError("Некорректная строка CSV: несовпадение количества столбцов")

            for header, value in zip(headers, row):
                columns_data[header].append(value)

        # Создаем таблицу
        return cls(columns_data)
