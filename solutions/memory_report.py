"""
Итоговая утилита memory_report.py.
Собирает измерения памяти и выводит единый отчёт.
Логика измерения и форматирование РАЗДЕЛЕНЫ.
"""
import sys
import tracemalloc


def measure_scenario(name, factory):
    """
    Измеряет память для сценария, заданного фабрикой.
    Возвращает словарь с результатами.
    """
    tracemalloc.start()
    obj = factory()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "name": name,
        "count": len(obj),
        "obj_size": sys.getsizeof(obj),
        "current_kb": current / 1024,
        "peak_kb": peak / 1024,
    }


def collect_results():
    """Собирает результаты всех сценариев в структуру данных."""
    scenarios = [
        ("list(range(10_000))",    lambda: list(range(10_000))),
        ("list(range(100_000))",   lambda: list(range(100_000))),
        ("range(10_000)",          lambda: range(10_000)),
        ("range(100_000)",         lambda: range(100_000)),
    ]
    return [measure_scenario(name, factory) for name, factory in scenarios]


def format_report(results):
    """Форматирует результаты в печатный отчёт."""
    lines = []
    lines.append("=" * 70)
    lines.append("ИТОГОВЫЙ ОТЧЁТ ПО ПОТРЕБЛЕНИЮ ПАМЯТИ")
    lines.append("=" * 70)

    header = f"{'Сценарий':<25} {'Элементов':>10} {'Объект, Б':>10} {'Тек., КБ':>10} {'Пик, КБ':>10}"
    lines.append(header)
    lines.append("-" * 70)

    for r in results:
        line = (
            f"{r['name']:<25} "
            f"{r['count']:>10} "
            f"{r['obj_size']:>10} "
            f"{r['current_kb']:>10.2f} "
            f"{r['peak_kb']:>10.2f}"
        )
        lines.append(line)

    lines.append("-" * 70)

    # Отношение пиков для пар сценариев
    list_small = next(r for r in results if r["name"] == "list(range(10_000))")
    range_small = next(r for r in results if r["name"] == "range(10_000)")
    list_big = next(r for r in results if r["name"] == "list(range(100_000))")
    range_big = next(r for r in results if r["name"] == "range(100_000)")

    # Защита от деления на ноль
    if range_small["peak_kb"] > 0:
        ratio_small = list_small["peak_kb"] / range_small["peak_kb"]
        lines.append(f"Отношение пиков (list/range) для 10 000  : {ratio_small:.1f}")
    else:
        lines.append(f"Отношение пиков (list/range) для 10 000  : ∞ (range потребляет ~0 КБ)")

    if range_big["peak_kb"] > 0:
        ratio_big = list_big["peak_kb"] / range_big["peak_kb"]
        lines.append(f"Отношение пиков (list/range) для 100 000 : {ratio_big:.1f}")
    else:
        lines.append(f"Отношение пиков (list/range) для 100 000 : ∞ (range потребляет ~0 КБ)")

    lines.append("=" * 70)

    return "\n".join(lines)


def main():
    results = collect_results()
    report = format_report(results)
    print(report)


if __name__ == "__main__":
    main()