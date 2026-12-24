import gc

print("=" * 60)
print("ЧАСТЬ 1. Цикл из двух списков")
print("=" * 60)

# Создаём два списка и делаем циклическую ссылку
first = []
second = []

first.append(second)
second.append(first)

print(f"first ссылается на second: {first[0] is second}")
print(f"second ссылается на first: {second[0] is first}")

# Смотрим состояние сборщика мусора
print("\nСостояние автоматического сборщика мусора:")
print(f"  gc.isenabled()     = {gc.isenabled()}")
print(f"  gc.get_threshold() = {gc.get_threshold()}")
print(f"  gc.get_stats()     = {gc.get_stats()}")

# Запоминаем идентификаторы
id_first = id(first)
id_second = id(second)
print(f"\nЗапомнили id(first)={id_first}, id(second)={id_second}")

# Удаляем внешние имена
del first, second

# Ручной запуск сборщика
collected = gc.collect()
print(f"\nПосле del first, second и gc.collect():")
print(f"  gc.collect() вернул: {collected} (число собранных объектов)")

print("""
ОБЪЯСНЕНИЕ:
  - Одного подсчёта ссылок НЕДОСТАТОЧНО: у каждого из списков счётчик
    ссылок никогда не станет 0, потому что они ссылаются друг на друга.
  - Циклический сборщик мусора находит такие 'островки' недостижимых
    объектов (до которых нельзя добраться от корней программы) и удаляет их.
  - Поколения нужны для оптимизации: большинство объектов живут очень
    недолго, поэтому GC чаще проверяет 'молодые' объекты (поколение 0)
    и реже — 'старые' (поколения 1 и 2). Это ускоряет работу сборщика.
""")


print("=" * 60)
print("ЧАСТЬ 2. Дополнительный эксперимент с отключённым GC")
print("=" * 60)

# Отключаем автоматический сборщик
gc.disable()
print("Автоматический GC отключён.")

# Создаём несколько циклических структур
cycles = []
for _ in range(5):
    a = []
    b = []
    a.append(b)
    b.append(a)
    cycles.append(a)

print("Создали 5 циклических структур.")
del cycles
print("Удалили внешние ссылки.")

# Ручной запуск сборщика
collected_manual = gc.collect()
print(f"Ручной gc.collect() собрал: {collected_manual} объектов.")

# Восстанавливаем автоматический сборщик
gc.enable()
print("Автоматический GC восстановлен (gc.enable()).")


print("\n" + "=" * 60)
print("ПРАКТИЧЕСКАЯ ЗАДАЧА. Модель графа")
print("=" * 60)

# Считаем объекты до создания графа
before = len(gc.get_objects())

# Создаём узлы графа
A = {"name": "A"}
B = {"name": "B"}
C = {"name": "C"}
D = {"name": "D"}  # независимый узел

# Создаём цикл: A -> B -> C -> A
A["next"] = B
B["next"] = C
C["next"] = A

print("Создан граф:")
print("  A -> B -> C -> A  (цикл)")
print("  D                 (независимый)")
print(f"  id(A)={id(A)}, id(B)={id(B)}, id(C)={id(C)}, id(D)={id(D)}")

# Удаляем внешние имена циклических узлов
del A, B, C

# Ручная сборка
collected_graph = gc.collect()
print(f"\nПосле del A, B, C и gc.collect():")
print(f"  Собрано объектов: {collected_graph}")
print(f"  D по-прежнему доступен: {D}")

# Считаем объекты после сборки
after = len(gc.get_objects())
print(f"\nОбъектов в памяти до графа: {before}")
print(f"Объектов в памяти после сборки: {after}")
print(f"Разница: {after - before}")

print("\nВЫВОД: циклический GC корректно удалил недостижимый цикл A-B-C, при этом независимый узел D остался доступен.")