"""Основной сервис: Course — объединяет студентов, работы и попытки."""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Dict, Iterable, Iterator, List, Optional, Set, Tuple

from .exceptions import DuplicateError, NotFoundError, ValidationError
from .models import Laboratory, Student, Submission

logger = logging.getLogger(__name__)


class Course:
    """Учебный курс: хранит студентов, работы и попытки сдачи."""

    def __init__(self) -> None:
        self.students: Dict[str, Student] = {}
        self.laboratories: Dict[str, Laboratory] = {}
        self.submissions: List[Submission] = []
        # Счётчик попыток для каждой пары (student_id, lab_id)
        self._attempt_counters: Dict[Tuple[str, str], int] = {}

    # ---------- Студенты ----------
    def register_student(self, student_id: str, full_name: str, group: str) -> Student:
        if student_id in self.students:
            raise DuplicateError(f"Студент {student_id} уже зарегистрирован")
        student = Student(student_id, full_name, group)
        self.students[student_id] = student
        logger.info("Зарегистрирован студент %s", student_id)
        return student

    def get_student(self, student_id: str) -> Student:
        if student_id not in self.students:
            raise NotFoundError(f"Студент {student_id} не найден")
        return self.students[student_id]

    def list_students(self, sort_by: str = "name") -> List[Student]:
        students = list(self.students.values())
        if sort_by == "name":
            students.sort(key=lambda s: s.full_name.lower())
        elif sort_by == "group":
            students.sort(key=lambda s: (s.group, s.full_name.lower()))
        elif sort_by == "id":
            students.sort(key=lambda s: s.student_id)
        return students

    def search_students(self, query: str) -> List[Student]:
        q = query.lower()
        return [
            s for s in self.students.values()
            if q in s.full_name.lower() or q in s.group.lower() or q in s.student_id.lower()
        ]

    def deactivate_student(self, student_id: str) -> None:
        s = self.get_student(student_id)
        s.active = False
        logger.info("Деактивирован студент %s", student_id)

    def activate_student(self, student_id: str) -> None:
        s = self.get_student(student_id)
        s.active = True
        logger.info("Активирован студент %s", student_id)

    # ---------- Лабораторные работы ----------
    def add_laboratory(
        self,
        lab_id: str,
        title: str,
        description: str,
        max_score: float,
        deadline: datetime,
        tags: Set[str],
    ) -> Laboratory:
        if lab_id in self.laboratories:
            raise DuplicateError(f"Лабораторная работа {lab_id} уже существует")
        lab = Laboratory(lab_id, title, description, max_score, deadline, tags)
        self.laboratories[lab_id] = lab
        logger.info("Добавлена лабораторная работа %s", lab_id)
        return lab

    def get_laboratory(self, lab_id: str) -> Laboratory:
        if lab_id not in self.laboratories:
            raise NotFoundError(f"Лабораторная работа {lab_id} не найдена")
        return self.laboratories[lab_id]

    def list_laboratories(self) -> List[Laboratory]:
        return list(self.laboratories.values())

    def search_laboratories(self, query: str) -> List[Laboratory]:
        q = query.lower()
        results = []
        for lab in self.laboratories.values():
            if (q in lab.title.lower()
                    or q in lab.description.lower()
                    or any(q in t for t in lab.tags)):
                results.append(lab)
        return results

    # ---------- Попытки сдачи ----------
    def submit(
        self,
        student_id: str,
        lab_id: str,
        score: float,
        comment: str = "",
    ) -> Submission:
        student = self.get_student(student_id)
        lab = self.get_laboratory(lab_id)
        if score > lab.max_score:
            raise ValidationError(
                f"Результат {score} превышает максимум {lab.max_score}"
            )
        if score < 0:
            raise ValidationError("Результат не может быть отрицательным")

        key = (student_id, lab_id)
        attempt = self._attempt_counters.get(key, 0) + 1
        self._attempt_counters[key] = attempt

        submission = Submission(
            student_id=student_id,
            laboratory_id=lab_id,
            attempt=attempt,
            score=score,
            comment=comment,
        )
        self.submissions.append(submission)
        logger.info("Попытка №%d для %s/%s", attempt, student_id, lab_id)
        return submission

    def accept_submission(self, student_id: str, lab_id: str, attempt: int) -> Submission:
        sub = self._find_submission(student_id, lab_id, attempt)
        sub.status = "accepted"
        logger.info("Принята попытка %d для %s/%s", attempt, student_id, lab_id)
        return sub

    def reject_submission(
        self, student_id: str, lab_id: str, attempt: int, comment: str = ""
    ) -> Submission:
        sub = self._find_submission(student_id, lab_id, attempt)
        sub.status = "rejected"
        if comment:
            sub.comment = comment
        logger.info("Отклонена попытка %d для %s/%s", attempt, student_id, lab_id)
        return sub

    def _find_submission(self, student_id: str, lab_id: str, attempt: int) -> Submission:
        for s in self.submissions:
            if s.student_id == student_id and s.laboratory_id == lab_id and s.attempt == attempt:
                return s
        raise NotFoundError(f"Попытка {attempt} для {student_id}/{lab_id} не найдена")

    def history(self, student_id: str) -> List[Submission]:
        self.get_student(student_id)  # проверка существования
        return [s for s in self.submissions if s.student_id == student_id]

    # ---------- Итераторы и генераторы ----------
    def iter_submissions(self) -> Iterator[Submission]:
        """Итератор по всем попыткам."""
        yield from self.submissions

    def iter_student_submissions(self, student_id: str) -> Iterator[Submission]:
        """Генератор попыток конкретного студента."""
        for s in self.submissions:
            if s.student_id == student_id:
                yield s

    def iter_active_students(self) -> Iterator[Student]:
        for s in self.students.values():
            if s.active:
                yield s

    # ---------- Статистика ----------
    def student_stats(self, student_id: str) -> dict:
        subs = list(self.iter_student_submissions(student_id))
        if not subs:
            return {"count": 0, "best": None, "average": None, "labs_done": 0}
        scores = [s.score for s in subs]
        labs_done = len({s.laboratory_id for s in subs if s.status == "accepted"})
        return {
            "count": len(subs),
            "best": max(scores),
            "average": sum(scores) / len(scores),
            "labs_done": labs_done,
        }

    def group_stats(self) -> Dict[str, dict]:
        groups: Dict[str, List[Student]] = {}
        for s in self.students.values():
            groups.setdefault(s.group, []).append(s)
        result = {}
        for group, members in groups.items():
            scores = []
            for m in members:
                for sub in self.iter_student_submissions(m.student_id):
                    scores.append(sub.score)
            result[group] = {
                "students": len(members),
                "submissions": len(scores),
                "average": sum(scores) / len(scores) if scores else 0.0,
            }
        return result

    def lab_stats(self, lab_id: str) -> dict:
        lab = self.get_laboratory(lab_id)
        subs = [s for s in self.submissions if s.laboratory_id == lab_id]
        if not subs:
            return {"lab": lab.title, "count": 0, "best": None, "average": None}
        scores = [s.score for s in subs]
        return {
            "lab": lab.title,
            "count": len(subs),
            "best": max(scores),
            "average": sum(scores) / len(scores),
        }

    def missing_labs(self, student_id: str) -> List[Laboratory]:
        """Лабораторные, по которым у студента нет принятой попытки."""
        accepted = {
            s.laboratory_id
            for s in self.iter_student_submissions(student_id)
            if s.status == "accepted"
        }
        return [lab for lab in self.laboratories.values() if lab.lab_id not in accepted]

    def top_students(self, n: int = 5) -> List[Tuple[Student, float]]:
        """Рейтинг по лучшему среднему баллу. Учитывает лидеров с одинаковым результатом."""
        ratings: List[Tuple[Student, float]] = []
        for s in self.students.values():
            subs = list(self.iter_student_submissions(s.student_id))
            if not subs:
                continue
            avg = sum(x.score for x in subs) / len(subs)
            ratings.append((s, avg))
        ratings.sort(key=lambda x: x[1], reverse=True)
        if not ratings:
            return []
        # Берём n лучших, но включаем всех с таким же результатом, как у n-го
        threshold = ratings[min(n - 1, len(ratings) - 1)][1]
        return [r for r in ratings if r[1] >= threshold][: max(n, len([r for r in ratings if r[1] == threshold]))]