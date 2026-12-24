# Прогноз до запуска:
# a == b -> True, потому что значения одинаковые
# a is b -> True, потому что b = a не создает новый объект
# a == c -> True, потому что int("1000") дает то же число 1000
# a is c -> False, потому что c получен отдельным вычислением

a = 1000
b = a #  не как  b = 1000, а b = адресу ячейки a
c = int("1000")

print("Типы:", type(a), type(b), type(c))
print("Идентификаторы:", id(a), id(b), id(c))
print("a == b:", a == b)
print("a is b:", a is b)    # id(x) = id(y)
print("a == c:", a == c)
print("a is c:", a is c)

# Пункт 3. Теперь c обозначает None
c = None
print("c is None:", c is None)

# Пункт 4. Отдельный фрагмент со строками
first = "python"
second = "py" + "thon"
print("first:", first)
print("second:", second)
print("first == second:", first == second)
print("first is second:", first is second)
print("id(first), id(second):", id(first), id(second))
