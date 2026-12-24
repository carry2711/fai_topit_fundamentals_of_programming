import math

# Эксперимент A. int и арифметические операторы

x = 17
y = 5

res = x + y
print("x + y =", res, type(res))

res = x - y
print("x - y =", res, type(res))

res = x * y
print("x * y =", res, type(res))

res = x / y
print("x / y =", res, type(res))

res = x // y
print("x // y =", res, type(res))

res = x % y
print("x % y =", res, type(res))

res = x ** y
print("x ** y =", res, type(res))

# Эксперимент B. Большие целые числа

big = 2 ** 1000
print("2 ** 1000 =", big)
print("Тип:", type(big))

# Эксперимент C. float

result = 0.1 + 0.2
print("result =", result)
print("result == 0.3:", result == 0.3)
print("result - 0.3 =", result - 0.3)
print("math.isclose(result, 0.3):", math.isclose(result, 0.3))

# Эксперимент D. bool, complex и явное преобразование типов

res = int("42")
print('int("42") =', res, type(res))

res = float("3.14")
print('float("3.14") =', res, type(res))

res = str(2026)
print("str(2026) =", res, type(res))

res = bool(0)
print("bool(0) =", res, type(res))

res = bool(-1)
print("bool(-1) =", res, type(res))

res = bool("")
print('bool("") =', res, type(res))

res = bool("False")
print('bool("False") =', res, type(res))

num = complex(2, -3)
print("complex(2, -3) =", num, type(num))
print("Действительная часть:", num.real)
print("Мнимая часть:", num.imag)
