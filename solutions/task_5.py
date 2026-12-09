"""Задание 5. Расширяемый журнал учебного курса."""
from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Iterator, Callable, Any


# --- Иерархия событий ---
class CourseEvent(ABC):
    """Абстрактный базовый класс для событий курса."""

    def __init__(self, student_id: str, timestamp: datetime | None = None):
        self.student_id = student_id
        self.timestamp = timestamp or datetime.now()

    @abstractmethod
    def describe(self) -> str:
        pass


class SubmissionEvent(CourseEvent):
    def __init__(self, student_id: str, lab_id: str, score: float, **kwargs):
        super().__init__(student_id, **kwargs)
        self.lab_id = lab_id
        self.score = score

    def describe(self) -> str:
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.student_id} сдал {self.lab_id} на {self.score} баллов."


class AttendanceEvent(CourseEvent):
    def __init__(self, student_id: str, present: bool, **kwargs):
        super().__init__(student_id, **kwargs)
        self.present = present

    def describe(self) -> str:
        status = "присутствовал" if self.present else "отсутствовал"
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.student_id} {status} на занятии."


class CommentEvent(CourseEvent):
    def __init__(self, student_id: str, text: str, **kwargs):
        super().__init__(student_id, **kwargs)
        self.text = text

    def describe(self) -> str:
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] Комментарий для {self.student_id}: {self.text}"


class DeadlineEvent(CourseEvent):
    """Расширение: новый тип события."""

    def __init__(self, student_id: str, lab_id: str, **kwargs):
        super().__init__(student_id, **kwargs)
        self.lab_id = lab_id

    def describe(self) -> str:
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] Дедлайн {self.lab_id} для {self.student_id}."


# --- Журнал ---
class CourseJournal:
    """Журнал событий курса."""

    def __init__(self):
        self._events: list[CourseEvent] = []

    def add_event(self, event: CourseEvent):
        self._events.append(event)

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        return iter(self._events)

    def __getitem__(self, index):
        return self._events[index]

    def __str__(self) -> str:
        return f"Журнал событий ({len(self)} записей)"

    def __repr__(self) -> str:
        return f"CourseJournal(events_count={len(self)})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Генератор событий для конкретного студента."""
        for event in self._events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type) -> Iterator[CourseEvent]:
        """Генератор событий определенного типа."""
        for event in self._events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, Any]:
        """Агрегированные данные без раскрытия внутреннего списка."""
        return {
            "total_events": len(self),
            "unique_students": len({e.student_id for e in self._events})
        }


# --- Полиморфная обработка ---
def render_timeline(events: Iterable[CourseEvent]) -> str:
    """Формирует временную шкалу, опираясь на общий интерфейс (describe)."""
    return "\n".join(event.describe() for event in events)


# --- Пользовательский протокол (ScoreView) ---
class ScoreView:
    """Лениво обходит только результаты событий сдачи. Поддерживает повторный обход."""

    def __init__(self, journal: CourseJournal):
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.score


# --- Практическое расширение (FilteredJournalView) ---
class FilteredJournalView:
    """Ленивое представление журнала с фильтрацией."""

    def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]):
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        """Повторный обход возможен, так как мы каждый раз идем по исходному журналу."""
        for event in self._journal:
            if self._predicate(event):
                yield event


if __name__ == "__main__":
    journal = CourseJournal()

    # Добавляем события
    journal.add_event(SubmissionEvent("S1", "Lab1", 85))
    journal.add_event(AttendanceEvent("S1", True))
    journal.add_event(CommentEvent("S2", "Отличная работа!"))
    journal.add_event(SubmissionEvent("S1", "Lab1", 95))  # Вторая попытка
    journal.add_event(AttendanceEvent("S2", False))
    journal.add_event(DeadlineEvent("S1", "Lab2"))  # Расширение

    print(journal)
    print("Срез журнала:", journal[1:3])
    print("Сводка:", journal.summary())

    print("\n--- Временная шкала ---")
    print(render_timeline(journal))

    print("\n--- События студента S1 ---")
    for e in journal.events_for_student("S1"):
        print(e.describe())

    print("\n--- ScoreView ---")
    scores = ScoreView(journal)
    print("Оценки (1-й обход):", list(scores))
    print("Оценки (2-й обход):", list(scores))  # Повторный обход работает!

    print("\n--- FilteredJournalView ---")
    # Фильтрация через lambda
    view_lambda = FilteredJournalView(journal, lambda e: e.student_id == "S2")
    print("События S2 (lambda):", [e.describe() for e in view_lambda])


    # Фильтрация через именованную функцию
    def is_attendance(e: CourseEvent) -> bool:
        return isinstance(e, AttendanceEvent)


    view_func = FilteredJournalView(journal, is_attendance)
    print("Посещения (func, 1-й обход):", [e.describe() for e in view_func])
    print("Посещения (func, 2-й обход):", [e.describe() for e in view_func])