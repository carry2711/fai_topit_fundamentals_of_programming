"""Модели предметной области: Student, Laboratory, Submission."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Set

from .exceptions import ValidationError


@dataclass
class Student:
    """Студент курса."""
    student_id: str
    full_name: str
    group: str
    registered_at: datetime = field(default_factory=datetime.now)
    active: bool = True

    def __post_init__(self) -> None:
        if not self.student_id or not self.student_id.strip():
            raise ValidationError("Идентификатор студента не может быть пустым")
        if " " in self.student_id:
            raise ValidationError("Идентификатор не должен содержать пробелов")
        if not self.full_name or not self.full_name.strip():
            raise ValidationError("Имя студента не может быть пустым")
        # Нормализуем
        self.student_id = self.student_id.strip()
        self.full_name = self.full_name.strip()
        self.group = self.group.strip()


@dataclass
class Laboratory:
    """Лабораторная работа."""
    lab_id: str
    title: str
    description: str
    max_score: float
    deadline: datetime
    tags: Set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        if not self.lab_id or not self.lab_id.strip():
            raise ValidationError("ID лабораторной работы не может быть пустым")
        if not self.title or not self.title.strip():
            raise ValidationError("Название лабораторной работы не может быть пустым")
        if self.max_score <= 0:
            raise ValidationError("Максимальный результат должен быть положительным")
        self.lab_id = self.lab_id.strip()
        self.title = self.title.strip()
        # Нормализуем теги: убираем пустые и приводим к нижнему регистру
        self.tags = {t.strip().lower() for t in self.tags if t and t.strip()}


@dataclass
class Submission:
    """Попытка сдачи лабораторной работы."""
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    submitted_at: datetime = field(default_factory=datetime.now)
    comment: str = ""
    status: str = "submitted"  # submitted | accepted | rejected

    def __post_init__(self) -> None:
        if self.attempt <= 0:
            raise ValidationError("Номер попытки должен быть положительным")
        if self.score < 0:
            raise ValidationError("Результат не может быть отрицательным")
        # Диапазон проверяется сервисом, когда знает max_score
        if self.status not in ("submitted", "accepted", "rejected"):
            raise ValidationError(f"Неизвестный статус: {self.status}")