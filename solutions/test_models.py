import pytest
from datetime import datetime

from course_tracker.exceptions import ValidationError
from course_tracker.models import Laboratory, Student, Submission


def test_student_is_created():
    s = Student("s001", "Анна Смирнова", "P3120")
    assert s.student_id == "s001"
    assert s.full_name == "Анна Смирнова"
    assert s.group == "P3120"
    assert s.active is True


def test_student_rejects_empty_id():
    with pytest.raises(ValidationError):
        Student("", "Имя", "G1")


def test_student_rejects_id_with_space():
    with pytest.raises(ValidationError):
        Student("s 001", "Имя", "G1")


def test_student_rejects_empty_name():
    with pytest.raises(ValidationError):
        Student("s001", "", "G1")


def test_duplicate_id_detected_by_course():
    from course_tracker.course import Course
    from course_tracker.exceptions import DuplicateError
    c = Course()
    c.register_student("s001", "A", "G1")
    with pytest.raises(DuplicateError):
        c.register_student("s001", "B", "G1")


def test_laboratory_is_created():
    lab = Laboratory(
        lab_id="lab_01",
        title="Базовые типы",
        description="desc",
        max_score=100,
        deadline=datetime(2026, 10, 15),
        tags={"python", "Types"},
    )
    assert lab.lab_id == "lab_01"
    assert lab.max_score == 100
    # теги нормализованы
    assert "python" in lab.tags
    assert "types" in lab.tags


def test_laboratory_rejects_empty_title():
    with pytest.raises(ValidationError):
        Laboratory("l1", "", "d", 10, datetime(2026, 1, 1), set())


def test_laboratory_rejects_non_positive_max():
    with pytest.raises(ValidationError):
        Laboratory("l1", "t", "d", 0, datetime(2026, 1, 1), set())


def test_submission_rejects_too_large_score_via_course():
    from course_tracker.course import Course
    c = Course()
    c.register_student("s1", "A", "G")
    c.add_laboratory("l1", "T", "d", 100, datetime(2026, 1, 1), set())
    with pytest.raises(ValidationError):
        c.submit("s1", "l1", 101)


def test_submission_rejects_negative_score():
    with pytest.raises(ValidationError):
        Submission("s1", "l1", 1, -5)


def test_submission_rejects_non_positive_attempt():
    with pytest.raises(ValidationError):
        Submission("s1", "l1", 0, 10)