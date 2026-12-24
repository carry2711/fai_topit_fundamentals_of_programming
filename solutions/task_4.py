student = "Анна Смирнова"
course = "Основы программирования на Python"
completed = 7
total = 10

print("Первый символ:", student[0])
print("Последний символ:", student[-1])

name = student[0:4]
surname = student[5:]
print("Имя:", name)
print("Фамилия:", surname)

print("Верхний регистр:", student.upper())
print("Нижний регистр:", student.lower())

initials = student[0] + "." + student[5] + "."
print("Инициалы:", initials)

print("Курс наоборот:", course[::-1])

percent = completed / total * 100
res_percent = "%s — %s: %s/%s (%s%%)" % (student, course, completed, total, percent)
res_format = "{} — {}: {}/{} ({}%)".format(student, course, completed, total, percent)
res_fstring = f"{student} — {course}: {completed}/{total} ({percent}%)"
print("Оператор %:", res_percent)
print("Метод .format():", res_format)
print("f-строка:", res_fstring)

symbol = "Я"
code = ord(symbol)
print("Символ:", symbol)
print("Кодовая позиция:", code)
print("chr(code):", chr(code))
print("Байты UTF-8:", symbol.encode("utf-8"))
print("Длина в байтах:", len(symbol.encode("utf-8")))
print("Длина строки:", len(symbol))

# Строку нельзя изменить по индексу, строка ниже вызывает ошибку
# student[0] = "О"


'''
СРЕЗЫ:
синтаксис: text[start:stop:step]
start - начальный индекс(включительно)
stop - конечный индекс(не включительно)
step - шаг, с которым двигаемся (по умолчанию это 1)

s = 'Hello'
s[1:]  - идем с индекса 1 до конца строки = 'ello'
s[:4]  - идем с самого начала строки и до конечного индекса, но не включая его = 'Hell'
s[2:4] - идем от индекса 2 до 4 не включительно = 'll'
s[::2] - идем от начала строки до конца с шагом 2 (то есть по индексам 0, 2, 4) = 'Hlo'
'''

'''
СПИСКИ:
a = []
a = [1, 2, 3, 4]
id   0  1  2  3
a[1] = 99  #  a = [1, 99, 3, 4]
a.append(8)  # a = [1, 99, 3, 4, 8]

КОРТЕЖИ:
b = ()
b = (1, 2, 3)
главное правило кортежа: неизменяемость, после создания кортежа его 
нельзя модифицировать, попытка изменить элемент вызовет ошибку
b[0] = 99   # ОШИБКА
'''

'''
0 1 2 3 4 5 6 7 8 9 A(10) B(11) C(12) D(13) E(14) F(15) 
D0 = 13 * 16^1 + 0 * 16^0 = 208
AF = 10 * 16^1 + 15 * 16^0 
'''