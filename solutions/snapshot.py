"""Снимки состояния и механизм undo."""

from __future__ import annotations

import copy
import logging
from typing import List

from .course import Course

logger = logging.getLogger(__name__)


class SnapshotManager:
    """Хранит снимки состояния и поддерживает undo."""

    def __init__(self) -> None:
        self._snapshots: List[Course] = []

    def create(self, course: Course) -> None:
        """Сохраняем глубокую копию текущего состояния."""
        self._snapshots.append(copy.deepcopy(course))
        logger.debug("Создан снимок, всего: %d", len(self._snapshots))

    def restore(self, course: Course) -> bool:
        """Восстанавливает последний снимок. Возвращает True, если получилось."""
        if not self._snapshots:
            return False
        snapshot = self._snapshots.pop()
        # Копируем содержимое снимка в текущий курс
        course.students = snapshot.students
        course.laboratories = snapshot.laboratories
        course.submissions = snapshot.submissions
        course._attempt_counters = snapshot._attempt_counters
        logger.info("Восстановлен снимок, осталось: %d", len(self._snapshots))
        return True

    def undo(self, course: Course) -> bool:
        """Откат последнего изменения (то же, что restore последнего снимка)."""
        return self.restore(course)

    @property
    def count(self) -> int:
        return len(self._snapshots)