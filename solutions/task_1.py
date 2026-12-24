import copy

print("=" * 50)
print("ЭКСПЕРИМЕНТ A. Неизменяемый объект (int)")
print("=" * 50)

a = 10
b = a
print(f"До изменения: a={a}, b={b} | id(a)={id(a)}, id(b)={id(b)}")

a += 1
print(f"После a += 1: a={a}, b={b} | id(a)={id(a)}, id(b)={id(b)}")
print("Вывод: b не изменилось, так как число 10 неизменяемо. a += 1 создало новый объект 11.\n")


print("=" * 50)
print("ЭКСПЕРИМЕНТ B. Изменяемый объект (list)")
print("=" * 50)

first = [10, 20]
second = first
print(f"До изменения: first={first}, second={second}")
print(f"first is second -> {first is second}")

second.append(30)
print(f"После append(30): first={first}, second={second} (изменились оба)\n")

# Переназначение
second = [10, 20, 30]
print(f"После переназначения second = [10, 20, 30]:")
print(f"first={first}, second={second}")
print(f"first == second -> {first == second} (содержимое одинаковое)")
print(f"first is second -> {first is second} (объекты разные)")

second.append(40)
print(f"После second.append(40): first={first}, second={second}")
print("Вывод: first не изменился, так как second теперь ссылается на другой объект.\n")


print("=" * 50)
print("ПРАКТИЧЕСКАЯ ЗАДАЧА. Конфигурации проекта")
print("=" * 50)

# 1. Нежелательное совместное изменение (поверхностное копирование/присваивание)
config1 = {
    "name": "Test",
    "users": ["Alice"],
    "params": [["--verbose"]]
}
config2 = config1  # Просто еще одно имя для того же объекта

print("\n[До изменений]")
print(f"config1: {config1}")
print(f"config2: {config2}")

config2["name"] = "Prod"
config2["users"].append("Bob")
config2["params"][0].append("--log")

print("\n[После изменений config2]")
print(f"config1: {config1} <- НЕЖЕЛАТЕЛЬНО: тоже изменилась!")
print(f"config2: {config2}")


# 2. Независимая конфигурация (глубокое копирование)
config_base = {
    "name": "Test",
    "users": ["Alice"],
    "params": [["--verbose"]]
}
config_indep = copy.deepcopy(config_base)

print("\n[До изменений независимой копии]")
print(f"config_base: {config_base}")
print(f"config_indep: {config_indep}")

config_indep["name"] = "Independent"
config_indep["users"].append("Charlie")
config_indep["params"][0].append("--timeout")

print("\n[После изменений config_indep]")
print(f"config_base: {config_base} <- УСПЕХ: осталась прежней!")
print(f"config_indep: {config_indep}")

# Проверка независимости
assert config_base["name"] == "Test", "Имя изменилось!"
assert config_base["users"] == ["Alice"], "Список пользователей изменился!"
assert config_base["params"] == [["--verbose"]], "Параметры изменились!"
print("\nВсе assert пройдены. Объекты полностью независимы.")