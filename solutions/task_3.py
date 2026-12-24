import sys
import weakref

print("=" * 55)
print("ЧАСТЬ 1. Изменение счётчика ссылок")
print("=" * 55)

data = [1, 2, 3]
print("После создания:", sys.getrefcount(data))

alias = data
print("После создания alias:", sys.getrefcount(data))

container = [data]
print("После помещения в контейнер:", sys.getrefcount(data))

del alias
print("После del alias:", sys.getrefcount(data))

container.clear()
print("После очистки контейнера:", sys.getrefcount(data))

print("\nВывод: каждое имя или элемент контейнера добавляет +1.")
print("sys.getrefcount() всегда завышает на 1 (временная ссылка-аргумент).")
print("del удаляет имя, а объект исчезает только при счётчике = 0.")


print("\n" + "=" * 55)
print("ЧАСТЬ 2. Слабая ссылка")
print("=" * 55)


class Record:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Record({self.name!r})"


record = Record("alpha")
weak_record = weakref.ref(record)

print("До del record:", weak_record())
del record
print("После del record:", weak_record())
print("\nВывод: слабая ссылка не продлевает жизнь объекту.")
print("После удаления последней сильной ссылки она возвращает None.")


print("\n" + "=" * 55)
print("ПРАКТИЧЕСКАЯ ЗАДАЧА. Слабый реестр")
print("=" * 55)

registry = weakref.WeakValueDictionary()

r1 = Record("one")          # сильная ссылка
r2 = Record("two")          # сильная ссылка
temp = Record("three")      # временная сильная ссылка

registry["r1"] = r1
registry["r2"] = r2
registry["r3"] = temp

print("Реестр сразу после регистрации:", dict(registry))

del temp
print("После del temp:", dict(registry))
print("  => r3 исчез: осталась только слабая ссылка.")

del r2
print("После del r2:", dict(registry))
print("  => r2 исчез, r1 остался (есть сильная ссылка).")

print(f"\nr1 всё ещё жив: {r1}")
print("ИТОГ: реестр не управляет временем жизни объектов, а лишь автоматически очищается, когда объект умер.")