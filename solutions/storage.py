"""Сохранение и загрузка состояния курса в JSON и CSV."""

from __future__ import annotations

import csv
import json
import logging
import os
import tempfile
from datetime import datetime
from typing import List, Tuple

from .course import Course
from .exceptions import StorageError
from .models import Laboratory, Student, Submission

logger = logging.getLogger(__name__)

DATE_FMT = "%Y-%m-%d %H:%M:%S"
DATE_ONLY_FMT = "%Y-%m-%d"


def _dump_course(course: Course) -> dict:
    return {
        "students": [
            {
                "student_id": s.student_id,
                "full_name": s.full_name,
                "group": s.group,
                "registered_at": s.registered_at.strftime(DATE_FMT),
                "active": s.active,
            }
            for s in course.students.values()
        ],
        "laboratories": [
            {
                "lab_id": l.lab_id,
                "title": l.title,
                "description": l.description,
                "max_score": l.max_score,
                "deadline": l.deadline.strftime(DATE_ONLY_FMT),
                "tags": sorted(l.tags),
            }
            for l in course.laboratories.values()
        ],
        "submissions": [
            {
                "student_id": s.student_id,
                "laboratory_id": s.laboratory_id,
                "attempt": s.attempt,
                "score": s.score,
                "submitted_at": s.submitted_at.strftime(DATE_FMT),
                "comment": s.comment,
                "status": s.status,
            }
            for s in course.submissions
        ],
        "attempt_counters": {
            f"{k[0]}|{k[1]}": v for k, v in course._attempt_counters.items()
        },
    }


def _load_course(data: dict) -> Course:
    course = Course()
    for s in data.get("students", []):
        course.students[s["student_id"]] = Student(
            student_id=s["student_id"],
            full_name=s["full_name"],
            group=s["group"],
            registered_at=datetime.strptime(s["registered_at"], DATE_FMT),
            active=s.get("active", True),
        )
    for l in data.get("laboratories", []):
        course.laboratories[l["lab_id"]] = Laboratory(
            lab_id=l["lab_id"],
            title=l["title"],
            description=l.get("description", ""),
            max_score=float(l["max_score"]),
            deadline=datetime.strptime(l["deadline"], DATE_ONLY_FMT),
            tags=set(l.get("tags", [])),
        )
    for s in data.get("submissions", []):
        course.submissions.append(
            Submission(
                student_id=s["student_id"],
                laboratory_id=s["laboratory_id"],
                attempt=int(s["attempt"]),
                score=float(s["score"]),
                submitted_at=datetime.strptime(s["submitted_at"], DATE_FMT),
                comment=s.get("comment", ""),
                status=s.get("status", "submitted"),
            )
        )
    for key, val in data.get("attempt_counters", {}).items():
        sid, lid = key.split("|", 1)
        course._attempt_counters[(sid, lid)] = int(val)
    return course


def save_json(course: Course, path: str) -> None:
    """Атомарное сохранение: пишем во временный файл, затем переименовываем."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    data = _dump_course(course)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path) or ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
        logger.info("Состояние сохранено в %s", path)
    except Exception as e:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise StorageError(f"Не удалось сохранить: {e}") from e


def load_json(path: str) -> Course:
    if not os.path.exists(path):
        logger.info("Файл %s не найден, создаём пустой курс", path)
        return Course()
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return _load_course(data)


# ---------- CSV импорт/экспорт ----------
def import_students_csv(course: Course, path: str) -> Tuple[int, int, List[str]]:
    """Импорт студентов из CSV. Возвращает (принято, отклонено, причины)."""
    accepted = rejected = 0
    errors: List[str] = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            try:
                course.register_student(
                    row["student_id"].strip(),
                    row["full_name"].strip(),
                    row["group"].strip(),
                )
                accepted += 1
            except Exception as e:
                rejected += 1
                errors.append(f"строка {i}: {e}")
    return accepted, rejected, errors


def import_submissions_csv(course: Course, path: str) -> Tuple[int, int, List[str]]:
    accepted = rejected = 0
    errors: List[str] = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):
            try:
                course.submit(
                    student_id=row["student_id"].strip(),
                    lab_id=row["laboratory_id"].strip(),
                    score=float(row["score"]),
                    comment=row.get("comment", ""),
                )
                accepted += 1
            except Exception as e:
                rejected += 1
                errors.append(f"строка {i}: {e}")
    return accepted, rejected, errors


def export_students_csv(course: Course, path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["student_id", "full_name", "group", "registered_at", "active"])
        for s in course.students.values():
            writer.writerow([
                s.student_id, s.full_name, s.group,
                s.registered_at.strftime(DATE_FMT), s.active,
            ])


def export_submissions_csv(course: Course, path: str) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "student_id", "laboratory_id", "attempt", "score",
            "submitted_at", "comment", "status",
        ])
        for s in course.submissions:
            writer.writerow([
                s.student_id, s.laboratory_id, s.attempt, s.score,
                s.submitted_at.strftime(DATE_FMT), s.comment, s.status,
            ])