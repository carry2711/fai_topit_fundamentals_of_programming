"""Задание 4. Модель предметной области."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterator


@dataclass
class Submission:
    """Сдача лабораторной работы."""
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self):
        if not self.student_id or not self.laboratory_id:
            raise ValueError("Идентификаторы не могут быть пустыми.")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным.")
        if not (0 <= self.score <= 100):
            raise ValueError("Результат должен быть от 0 до 100.")

    def __lt__(self, other: Submission) -> bool:
        """Сортировка по номеру попытки, затем по результату."""
        if not isinstance(other, Submission):
            return NotImplemented
        if self.attempt != other.attempt:
            return self.attempt < other.attempt
        return self.score < other.score


class Student:
    """Студент курса."""

    def __init__(self, student_id: str, name: str):
        self._validate_id(student_id)
        self.student_id = student_id
        self.name = name
        self._submissions: list[Submission] = []

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> Student:
        """Альтернативный конструктор."""
        return cls(student_id, full_name)

    @staticmethod
    def _validate_id(student_id: str) -> None:
        if not isinstance(student_id, str) or not student_id.strip():
            raise ValueError("Некорректный идентификатор студента.")

    def add_submission(self, submission: Submission) -> None:
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Защищает внутренний список от изменений снаружи."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        if not self._submissions:
            return 0.0
        return sum(s.score for s in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float:
        scores = [s.score for s in self._submissions if s.laboratory_id == laboratory_id]
        return max(scores) if scores else 0.0

    def __len__(self) -> int:
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        return iter(self._submissions)

    def __str__(self) -> str:
        return f"Student: {self.name} ({self.student_id})"

    def __repr__(self) -> str:
        return f"Student(id='{self.student_id}', name='{self.name}')"


class Course:
    """Учебный курс."""

    def __init__(self, course_id: str):
        self.course_id = course_id
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student | None:
        return self._students.get(student_id)

    def submit(self, student_id: str, submission: Submission) -> None:
        """Добавляет работу студенту курса."""
        student = self.get_student(student_id)
        if student is None:   #  ВАЖНО: сравниваем именно с None
            raise ValueError(f"Студент с ID '{student_id}' не найден.")
        student.add_submission(submission)

    def top_students(self, limit: int = 3) -> list[Student]:
        return sorted(self._students.values(), key=lambda s: s.average_score, reverse=True)[:limit]

    def __contains__(self, student_id: str) -> bool:
        return student_id in self._students

    def __len__(self) -> int:
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        return iter(self._students.values())


if __name__ == "__main__":
    # Создаем курс
    course = Course("Python-101")

    # Создаем студентов
    s1 = Student.from_full_name("S1", "Alice")
    s2 = Student.from_full_name("S2", "Bob")

    # Добавляем студентов в курс
    course.add_student(s1)
    course.add_student(s2)

    print(f"Студентов в курсе: {len(course)}")

    # Сдаем работы
    course.submit("S1", Submission(student_id="S1", laboratory_id="L1", attempt=1, score=80))
    course.submit("S1", Submission(student_id="S1", laboratory_id="L1", attempt=2, score=95))
    course.submit("S2", Submission(student_id="S2", laboratory_id="L1", attempt=1, score=70))

    print(f"S1 в курсе: {'S1' in course}")
    print(f"Топ студентов: {[s.name for s in course.top_students(2)]}")

    # Сравнение по содержимому
    sub1 = Submission("S1", "L1", 1, 80)
    sub2 = Submission("S1", "L1", 1, 80)
    print(f"sub1 == sub2: {sub1 == sub2}")

    # Сортировка работ
    sorted_subs = sorted(s1.submissions)
    print(f"Отсортированные работы S1: {sorted_subs}")