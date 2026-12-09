"""Задание 2. Собственный итератор."""
from __future__ import annotations


class StepRangeIterator:
    """Итератор для StepRange, хранит состояние обхода."""

    def __init__(self, start: int, stop: int, step: int):
        self._current = start
        self._stop = stop
        self._step = step

    def __iter__(self) -> StepRangeIterator:
        return self

    def __next__(self) -> int:
        if self._step > 0 and self._current >= self._stop:
            raise StopIteration
        if self._step < 0 and self._current <= self._stop:
            raise StopIteration

        value = self._current
        self._current += self._step
        return value


class StepRange:
    """Последовательность целых чисел с произвольным шагом."""

    def __init__(self, start: int, stop: int, step: int):
        if step == 0:
            raise ValueError("Шаг (step) не может быть равен нулю.")
        self._start = start
        self._stop = stop
        self._step = step

    def __iter__(self) -> StepRangeIterator:
        """Создает новый независимый итератор."""
        return StepRangeIterator(self._start, self._stop, self._step)

    def __len__(self) -> int:
        """Вычисляет длину без перебора."""
        if self._step > 0:
            if self._start >= self._stop: return 0
            return (self._stop - self._start - 1) // self._step + 1
        else:
            if self._start <= self._stop: return 0
            return (self._start - self._stop - 1) // (-self._step) + 1

    def __contains__(self, item: int) -> bool:
        """Проверка принадлежности вычислением."""
        if (item - self._start) % self._step != 0:
            return False
        if self._step > 0:
            return self._start <= item < self._stop
        return self._stop < item <= self._start

    def __repr__(self) -> str:
        return f"StepRange({self._start}, {self._stop}, {self._step})"


if __name__ == "__main__":
    # Базовые проверки
    print(list(StepRange(0, 5, 1)))  # [0, 1, 2, 3, 4]
    print(list(StepRange(5, 0, -1)))  # [5, 4, 3, 2, 1]
    print(list(StepRange(0, 0, 1)))  # []
    print(list(StepRange(0, 5, -1)))  # []

    # Независимые итераторы
    r = StepRange(2, 11, 3)
    it1, it2 = iter(r), iter(r)
    print(next(it1))  # 2
    print(next(it2))  # 2 (ит2 не зависит от и1)
    print(next(it1))  # 5

    # Расширение
    r2 = StepRange(0, 100, 2)
    print(f"Len: {len(r2)}")
    print(f"50 in r2: {50 in r2}")
    print(f"51 in r2: {51 in r2}")
    print(repr(r2))