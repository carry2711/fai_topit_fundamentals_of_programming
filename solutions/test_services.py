import pytest
from datetime import datetime

from course_tracker.course import Course


def _make_course() -> Course:
    c = Course()
    c.register_student("s1", "Иван Иванов", "P1")
    c.register_student("s2", "Пётр Петров", "P1")
    c.add_laboratory("l1", "Лаб 1", "desc", 100, datetime(2026, 10, 1), {"python"})
    c.add_laboratory("l2", "Лаб 2", "desc", 50, datetime(2026, 11, 1), {"sql"})
    return c


def test_register_and_get_student():
    c = _make_course()
    s = c.get_student("s1")
    assert s.full_name == "Иван Иванов"


def test_submit_and_best_score():
    c = _make_course()
    c.submit("s1", "l1", 70)
    c.submit("s1", "l1", 85)
    stats = c.student_stats("s1")
    assert stats["count"] == 2
    assert stats["best"] == 85
    assert stats["average"] == pytest.approx(77.5)


def test_accept_and_missing_labs():
    c = _make_course()
    sub = c.submit("s1", "l1", 90)
    c.accept_submission("s1", "l1", sub.attempt)
    missing = c.missing_labs("s1")
    assert {m.lab_id for m in missing} == {"l2"}


def test_top_students():
    c = _make_course()
    c.submit("s1", "l1", 90)
    c.submit("s2", "l1", 70)
    top = c.top_students(5)
    assert top[0][0].student_id == "s1"
    assert top[0][1] == pytest.approx(90)


def test_search_students_case_insensitive():
    c = _make_course()
    found = c.search_students("иван")
    assert len(found) == 1
    assert found[0].student_id == "s1"


def test_iterator_is_independent():
    c = _make_course()
    c.submit("s1", "l1", 50)
    c.submit("s1", "l1", 60)
    it1 = list(c.iter_submissions())
    it2 = list(c.iter_submissions())
    assert it1 == it2
    assert len(it1) == 2


def test_group_stats():
    c = _make_course()
    c.submit("s1", "l1", 80)
    c.submit("s2", "l1", 60)
    gs = c.group_stats()
    assert "P1" in gs
    assert gs["P1"]["students"] == 2
    assert gs["P1"]["average"] == pytest.approx(70)