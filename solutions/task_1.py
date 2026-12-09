"""Задание 1. Протокол итерации."""
def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    iterator = iter(iterable)
    result = []
    while True:
        try:
            result.append(next(iterator))
        except StopIteration:
            break
    return result


def my_enumerate(iterable, start=0):
    """Упрощенный аналог enumerate."""
    iterator = iter(iterable)
    index = start
    while True:
        try:
            yield index, next(iterator)
            index += 1
        except StopIteration:
            break


def my_zip(first, second):
    """Упрощенный аналог zip."""
    it1, it2 = iter(first), iter(second)
    while True:
        try:
            yield next(it1), next(it2)
        except StopIteration:
            break


if __name__ == "__main__":
    # Исследование протокола
    values = [10, 20, 30]
    iterator = iter(values)

    print(f"iterator is values: {iterator is values}")
    print(f"iter(iterator) is iterator: {iter(iterator) is iterator}")
    print(next(iterator))
    print(next(iterator))
    print(next(iterator))

    # print(next(iterator))  # Вызовет StopIteration, поэтому закомментировано

    # Проверка consume
    print("\n--- consume ---")
    print(consume([1, 2, 3]))
    print(consume((4, 5)))
    print(consume("abc"))
    print(consume(range(2)))

    # Повторный обход
    lst = [10, 20]
    print("Список:", consume(lst), consume(lst))  # Работает дважды

    it = iter(lst)
    next(it)
    print("Итератор после 1 шага:", consume(it))  # Остался 1 элемент
    print("Итератор повторно:", consume(it))  # Пусто, исчерпан

    # Проверка my_enumerate и my_zip
    print("\n--- my_enumerate ---")
    print(list(my_enumerate(["a", "b"], 1)))

    print("\n--- my_zip ---")
    print(list(my_zip([1, 2, 3], ["x", "y"])))