"""Анализ потребления памяти."""

from __future__ import annotations

import sys
import tracemalloc
from typing import Iterable

from .course import Course


def ensure_tracing() -> None:
    if not tracemalloc.is_tracing():
        tracemalloc.start()


def memory_report(course: Course) -> dict:
    ensure_tracing()
    current, peak = tracemalloc.get_traced_memory()
    return {
        "students": len(course.students),
        "laboratories": len(course.laboratories),
        "submissions": len(course.submissions),
        "students_dict_size": sys.getsizeof(course.students),
        "submissions_list_size": sys.getsizeof(course.submissions),
        "current_kb": current / 1024,
        "peak_kb": peak / 1024,
    }


def compare_list_vs_generator(course: Course) -> dict:
    """Сравниваем память при построении отчёта списком и генератором."""
    ensure_tracing()

    tracemalloc.reset_peak()
    as_list = [s for s in course.iter_submissions()]
    list_current, list_peak = tracemalloc.get_traced_memory()

    tracemalloc.reset_peak()
    gen = course.iter_submissions()
    # «проходим» генератор, но не сохраняем
    _ = sum(1 for _ in gen)
    gen_current, gen_peak = tracemalloc.get_traced_memory()

    return {
        "list_peak_kb": list_peak / 1024,
        "generator_peak_kb": gen_peak / 1024,
        "list_items": len(as_list),
    }