"""Информационная карточка вычислительного эксперимента.

Программа запрашивает данные эксперимента, считает общую длительность запусков,
комплексный коэффициент и квадрат его модуля, после чего печатает карточку.
"""

author = input("Имя исследователя: ")
name = input("Название эксперимента: ")
runs = int(input("Количество выполненных запусков: "))
run_time = float(input("Длительность одного запуска в секундах: "))
real = float(input("Действительная часть коэффициента: "))
imag = float(input("Мнимая часть коэффициента: "))

total_sec = runs * run_time
total_min = total_sec / 60
coef = complex(real, imag)
mod_sq = real ** 2 + imag ** 2
has_runs = bool(runs)

print("========================================")
print(f"ЭКСПЕРИМЕНТ: {name}")
print(f"Исследователь: {author}")
print(f"Запуски: {runs}")
print(f"Общее время: {total_sec:.2f} с ({total_min:.2f} мин)")
print(f"Коэффициент: {coef}")
print(f"Квадрат модуля: {mod_sq:.2f}")
print(f"Есть выполненные запуски: {has_runs}")
print("========================================")

print(f"Типы введенных значений: {type(author)}, {type(name)}, {type(runs)}, "
      f"{type(run_time)}, {type(real)}, {type(imag)}")
