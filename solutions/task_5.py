import sys
import tracemalloc


print("=" * 60)
print("ЧАСТЬ 1. Размер отдельных объектов")
print("=" * 60)

empty_list = []
list_10 = list(range(10))
tuple_10 = tuple(range(10))
string_10 = "0123456789"
integer = 42
none_obj = None

objects = [
    ("пустой список", empty_list),
    ("список из 10 целых", list_10),
    ("кортеж из 10 целых", tuple_10),
    ("строка из 10 символов", string_10),
    ("целое число 42", integer),
    ("None", none_obj),
]

for name, obj in objects:
    print(f"  {name:25s} -> {sys.getsizeof(obj):5d} байт")

print("""
ОБЪЯСНЕНИЕ:
  - Размер контейнера (списка/кортежа) НЕ включает размер объектов,
    на которые он ссылается. Контейнер хранит лишь МАССИВ УКАЗАТЕЛЕЙ
    (в 64-битной системе 8 байт на элемент).
  - Поэтому размер списка из 10 элементов ≈ 56 + 10*8 = 136 байт,
    но сами числа 0..9 в этот размер не входят.
""")


print("=" * 60)
print("ЧАСТЬ 2. Рост списка")
print("=" * 60)

growing = []
last_size = sys.getsizeof(growing)
print(f"  len={len(growing):3d}  size={last_size}")

for i in range(100):
    growing.append(i)
    current_size = sys.getsizeof(growing)
    if current_size != last_size:
        print(f"  len={len(growing):3d}  size={current_size}  (+{current_size - last_size})")
        last_size = current_size

print("""
ОБЪЯСНЕНИЕ:
  - Размер списка НЕ увеличивается после каждого append().
  - Список резервирует место С ЗАПАСОМ (over-allocation), чтобы
    операция append() работала в среднем за O(1), а не пересоздавала
    массив в памяти при каждом добавлении.
  - Длина списка (len) — это число РЕАЛЬНЫХ элементов.
  - Объём выделенной памяти (getsizeof) — это размер массива указателей,
    который может быть больше длины.
""")


print("=" * 60)
print("ЧАСТЬ 3. Измерение через tracemalloc")
print("=" * 60)


def measure_scenario(label, factory):
    tracemalloc.start()
    obj = factory()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"\n  Сценарий: {label}")
    print(f"    Число элементов : {len(obj)}")
    print(f"    Размер объекта  : {sys.getsizeof(obj)} байт")
    print(f"    Текущая память  : {current / 1024:.2f} КБ")
    print(f"    Пиковая память  : {peak / 1024:.2f} КБ")
    return current, peak


curr_list, peak_list = measure_scenario(
    "list(range(100_000))",
    lambda: list(range(100_000))
)
curr_range, peak_range = measure_scenario(
    "range(100_000)",
    lambda: range(100_000)
)

ratio = peak_list / peak_range if peak_range > 0 else float("inf")
print(f"\n  Отношение пиковой памяти (list / range): {ratio:.1f}")

print("""
ВЫВОД:
  - list(range(N)) МАТЕРИАЛИЗУЕТ все N объектов в памяти:
    создаётся список и N целых чисел.
  - range(N) — ЛЕНИВЫЙ объект, он хранит только правило
    (start, stop, step) и почти не занимает памяти.
  - Для больших объёмов данных предпочтительнее использовать
    генераторы и итераторы, а не материализованные списки.
""")