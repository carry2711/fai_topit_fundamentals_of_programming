import copy

# Исходная структура — список списков
original = [
    ["Python", 5],
    ["Algorithms", 4],
]

# Три способа "скопировать" список
alias = original              # просто ещё одно имя (ссылка на тот же объект)
shallow = original.copy()     # поверхностная копия (новый внешний список, вложенные — те же)
deep = copy.deepcopy(original) # глубокая копия (полностью независимая структура)

# Функция для вывода состояния всех четырёх структур
def print_state(label):
    print(f"\n--- {label} ---")
    # Выводим содержимое и id каждого внешнего списка
    for name, obj in [("original", original), ("alias", alias),
                      ("shallow", shallow), ("deep", deep)]:
        print(f"  {name:8s} = {obj}   id={id(obj)}")

    # Сравниваем id вложенных списков [0] — покажут, общие ли они
    print("  ID вложенных списков [0]:")
    print(f"    original[0] = {id(original[0])}")
    print(f"    alias[0]    = {id(alias[0])}")
    print(f"    shallow[0]  = {id(shallow[0])}")
    print(f"    deep[0]     = {id(deep[0])}")

    # Сравниваем id конкретных значений (оценок)
    print("  ID объектов с первой оценкой [0][1]:")
    print(f"    original[0][1] = {id(original[0][1])} (значение {original[0][1]})")
    print(f"    shallow[0][1]  = {id(shallow[0][1])} (значение {shallow[0][1]})")
    print(f"    deep[0][1]     = {id(deep[0][1])} (значение {deep[0][1]})")

# Смотрим начальное состояние
print_state("Начальное состояние")

# Изменение 1: добавляем элемент во ВНЕШНИЙ список
original.append(["Databases", 5])
# alias увидит (тот же объект), shallow и deep — нет (у них свои внешние списки)
print_state("После original.append(['Databases', 5])")

# Изменение 2: меняем ВЛОЖЕННЫЙ объект
original[0][1] = 3
# alias и shallow увидят (вложенный список у shallow общий с original), deep — нет
print_state("После original[0][1] = 3")

# Итоговая таблица сравнения трёх способов
print("\n" + "=" * 50)
print("ТАБЛИЦА НАБЛЮДЕНИЙ")
print("=" * 50)
print("""
| Операция            | Новый внешний объект | Новые вложенные объекты | Изменения независимы |
|---------------------|----------------------|-------------------------|----------------------|
| Присваивание        | НЕТ                  | НЕТ                     | НЕТ                  |
| Поверхностная копия | ДА                   | НЕТ                     | ЧАСТИЧНО             |
| Глубокая копия      | ДА                   | ДА                      | ДА                   |
""")

# ===== Часть 2: классическая ловушка с матрицами =====
print("\n" + "=" * 50)
print("ЧАСТЬ 2. Ошибочное создание матрицы")
print("=" * 50)

# НЕПРАВИЛЬНО: умножение списка создаёт N ссылок на ОДИН объект
wrong_matrix = [[0] * 3] * 3
print(f"wrong_matrix = [[0] * 3] * 3")
print(f"  До изменения: {wrong_matrix}")
print(f"  ID строк: {[id(row) for row in wrong_matrix]}")  # все id одинаковые!

wrong_matrix[0][0] = 1  # меняем только первую строку
print(f"  После wrong_matrix[0][0] = 1: {wrong_matrix}")
print("  => Все строки изменились, т.к. это один объект")

# ПРАВИЛЬНО: генератор создаёт НОВЫЙ список на каждой итерации
correct_matrix = [[0] * 3 for _ in range(3)]
print(f"\ncorrect_matrix = [[0] * 3 for _ in range(3)]")
print(f"  До изменения: {correct_matrix}")
print(f"  ID строк: {[id(row) for row in correct_matrix]}")  # id разные!

correct_matrix[0][0] = 1  # меняем только первую строку
print(f"  После correct_matrix[0][0] = 1: {correct_matrix}")
print("  => Изменилась только первая строка")

# Итоговое объяснение
print("\nОБЪЯСНЕНИЕ:")
print("  [X] * N создаёт N ссылок на ОДИН объект X.")
print("  В wrong_matrix все строки — ссылки на один список.")
print("  В correct_matrix генератор создаёт НОВЫЙ объект [0]*3 каждый раз.")