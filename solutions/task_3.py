"""Задание 3. Генераторы и ленивый конвейер."""
from __future__ import annotations
from collections import deque
from typing import Iterable, Any


def read_measurements(lines: Iterable[str]) -> Iterable[float]:
    """Преобразует непустые строки в вещественные числа."""
    for line in lines:
        if line.strip():
            yield float(line)


def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterable[float]:
    """Пропускает только значения из закрытого диапазона."""
    for v in values:
        if minimum <= v <= maximum:
            yield v


def moving_average(values: Iterable[float], window_size: int) -> Iterable[float]:
    """Выдает скользящее среднее для заданного размера окна."""
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным.")

    window = deque(maxlen=window_size)
    for v in values:
        window.append(v)
        if len(window) == window_size:
            yield sum(window) / window_size


def take(n: int, iterable: Iterable[Any]) -> Iterable[Any]:
    """Возвращает первые n элементов."""
    for i, item in enumerate(iterable):
        if i >= n: break
        yield item


def drop(n: int, iterable: Iterable[Any]) -> Iterable[Any]:
    """Пропускает первые n элементов."""
    for i, item in enumerate(iterable):
        if i >= n:
            yield item


def batch(iterable: Iterable[Any], size: int) -> Iterable[list[Any]]:
    """Группирует элементы в пакеты заданного размера."""
    current_batch = []
    for item in iterable:
        current_batch.append(item)
        if len(current_batch) == size:
            yield current_batch
            current_batch = []
    if current_batch:
        yield current_batch


if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    # Конвейер
    pipeline = moving_average(
        filter_range(
            read_measurements(raw_lines),
            10.0, 15.0
        ),
        2
    )

    print("Первые два:", next(pipeline), next(pipeline))
    print("Остальные:", list(pipeline))
    print("Повторный обход исчерпанного:", list(pipeline))  # Пусто

    # Включения
    print("\nВключения:")
    print([x ** 2 for x in range(1, 21) if x % 2 == 0])
    print({len(s) for s in raw_lines if s.strip()})
    print({x: x ** 2 for x in range(1, 11)})

    gen_expr = sum(x ** 2 for x in range(100000))
    print(f"Сумма квадратов: {gen_expr}")

    # Практическое расширение
    print("\nBatch & Take:")
    nums = (x * 1.5 for x in range(10))
    for b in batch(take(7, nums), 3):
        print(b)