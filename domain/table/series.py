from __future__ import annotations
from typing import Any, Iterable, Callable
from functools import reduce

class Series[I,V]:
    __name: str
    __values: dict[I, V]
    __indecies: list[I]

    @property
    def name(self):
        return self.__name

    @property
    def indecies(self):
        return list(self.__indecies)

    @property
    def values(self) -> list[V]:
        return [self.__values[index] for index in self.indecies]

    @property
    def count(self):
        return len(self.__indecies)

    def __validate_indecies(self, new_indecies: list):
        if len(new_indecies) != len(self.__indecies):
            raise ValueError(f"Длина новых индексов {len(new_indecies)} должна соответствовать длине старых {len(self.__indecies)}")
        if any(index not in self.__indecies for index in new_indecies):
            raise ValueError("Не соответствие  индексов")

    def __init__(self, data: list[V] | dict[I,V] | Series, *, name: str=None, indecies: list[I]=None):
        if not isinstance(data, (list, dict, Series)):
            raise ValueError("Передан не подходящий тип")
        if isinstance(data, list):
            self.__name = name
            self.__indecies = indecies if indecies is not None and len(indecies) == len(data) else range(len(data))
            self.__values = dict(zip(self.__indecies, data))
        if isinstance(data, dict):
            self.__name = name
            self.__indecies = list(data.keys())
            self.__values = data
        if isinstance(data, Series):
            self.__name = data.name
            self.__indecies = data.indecies
            self.__values = dict(zip(data.indecies, data.values))

        if indecies is not None:
            self.__validate_indecies(indecies)
            self.__indecies = indecies

    def __getitem__(self, key: I | list[I]) -> V | Series:
        if not isinstance(key, list):
            return self.values[key]
        if isinstance(key[0], bool):
            if len(key) != len(self.indecies):
                raise ValueError("Кол-во bool значений должно соответсвовать кол-ву параметров")
            return Series({ self.__indecies[i]: self.__values[self.__indecies[i]]
                           for i in range(len(key)) if key[i] },
                          name=self.name)
        return Series({k: self.__values[k] for k in key}, name=self.name, indecies=key)

    def to_dict(self):
        return self.__values
    
    def astype(self, type):
        values = {index: type(value) for index, value in self.__values.items()}
        return Series(values, name=self.name, indecies=self.indecies)

    def apply(self, func: Callable[[V], Any]) -> Series:
        return Series({index: func(self.__values[index]) 
                       for index in self.indecies}, name=self.name)

    def reduce(self, func: Callable[[V, V], Any] | str) -> Any:
        if isinstance(func, str):
            return self.execute_named_func(func)
        return reduce(func, self.values)

    def sort(self, asceding=True) -> Series:
        indecies = sorted(self.__indecies, key=lambda index: self.__values[index], reverse=not asceding)
        return Series(self.__values, name=self.name, indecies=indecies)
    
    def mean(self):
        return sum(self.values) / len(self.values)

    def execute_named_func(self, func_name: str):
        match func_name:
            case "mean":
                return self.mean()
            case _:
                raise ValueError("No such func")

