"""Иерархия исключений приложения."""


class CourseTrackerError(Exception):
    """Базовое исключение приложения."""


class ValidationError(CourseTrackerError):
    """Нарушение инвариантов объекта."""


class NotFoundError(CourseTrackerError):
    """Объект не найден."""


class DuplicateError(CourseTrackerError):
    """Объект с таким ID уже существует."""


class StorageError(CourseTrackerError):
    """Ошибка при работе с хранилищем."""