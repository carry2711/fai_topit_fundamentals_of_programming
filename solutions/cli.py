"""Интерактивный консольный интерфейс."""

from __future__ import annotations

import logging
import shlex
from datetime import datetime
from typing import Callable, Dict, List

from .course import Course
from .exceptions import CourseTrackerError
from .memory import compare_list_vs_generator, ensure_tracing, memory_report
from .snapshot import SnapshotManager
from .storage import (
    export_students_csv,
    export_submissions_csv,
    import_students_csv,
    import_submissions_csv,
    load_json,
    save_json,
)

logger = logging.getLogger(__name__)

STATE_FILE = "data/state.json"


def _parse_date(s: str) -> datetime:
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError(f"Неверный формат даты: {s}")


class CLI:
    def __init__(self, state_file: str = STATE_FILE) -> None:
        self.state_file = state_file
        self.course = load_json(state_file)
        self.snapshots = SnapshotManager()
        self.running = True
        self.commands: Dict[str, Callable[[List[str]], None]] = {
            "help": self._cmd_help,
            "exit": self._cmd_exit,
            "student": self._cmd_student,
            "lab": self._cmd_lab,
            "submit": self._cmd_submit,
            "submission": self._cmd_submission,
            "history": self._cmd_history,
            "report": self._cmd_report,
            "top": self._cmd_top,
            "import": self._cmd_import,
            "export": self._cmd_export,
            "save": self._cmd_save,
            "snapshot": self._cmd_snapshot,
            "undo": self._cmd_undo,
            "memory": self._cmd_memory,
        }

    # ---------- Вспомогательные ----------
    def _save_snapshot(self) -> None:
        """Перед любой изменяющей операцией сохраняем снимок."""
        self.snapshots.create(self.course)

    def _save_state(self) -> None:
        save_json(self.course, self.state_file)
        print("Данные сохранены.")

    # ---------- Команды ----------
    def _cmd_help(self, args: List[str]) -> None:
        print(
            "Доступные команды:\n"
            "  help                                   — эта справка\n"
            "  exit                                   — сохранить и выйти\n"
            "  student add <id> <name> <group>        — зарегистрировать студента\n"
            "  student list [--by name|group|id]      — список студентов\n"
            "  student show <id>                      — показать студента\n"
            "  student deactivate <id>                — деактивировать\n"
            "  student activate <id>                  — активировать\n"
            "  student search <query>                 — поиск студентов\n"
            "  lab add <id> <title> <max> <deadline> [tags] — добавить работу\n"
            "  lab list                               — список работ\n"
            "  lab show <id>                          — показать работу\n"
            "  lab search <query>                     — поиск работ\n"
            "  submit <sid> <lid> <score> [comment]   — сохранить попытку\n"
            "  submission accept <sid> <lid> <n>      — принять попытку\n"
            "  submission reject <sid> <lid> <n> [c]  — отклонить попытку\n"
            "  history <sid>                          — история студента\n"
            "  report student <sid>                   — отчёт по студенту\n"
            "  report group                           — отчёт по группам\n"
            "  report lab <lid>                       — отчёт по работе\n"
            "  report missing <sid>                   — несданные работы\n"
            "  top [N]                                — рейтинг N студентов\n"
            "  import students <file>                 — импорт студентов CSV\n"
            "  import submissions <file>              — импорт попыток CSV\n"
            "  export json <file>                     — экспорт в JSON\n"
            "  export csv <file>                      — экспорт в CSV\n"
            "  save                                   — сохранить состояние\n"
            "  snapshot create                        — сделать снимок\n"
            "  snapshot restore                       — восстановить снимок\n"
            "  undo                                   — отменить последнее\n"
            "  memory [profile]                       — анализ памяти\n"
        )

    def _cmd_exit(self, args: List[str]) -> None:
        self._save_state()
        print("Работа завершена.")
        self.running = False

    def _cmd_student(self, args: List[str]) -> None:
        if not args:
            print("Используйте: student add|list|show|deactivate|activate|search")
            return
        sub = args[0]
        rest = args[1:]
        if sub == "add":
            if len(rest) < 3:
                print("Используйте: student add <id> <name> <group>")
                return
            sid, name, group = rest[0], rest[1], rest[2]
            self._save_snapshot()
            try:
                self.course.register_student(sid, name, group)
                print(f"Студент {sid} добавлен.")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        elif sub == "list":
            sort_by = "name"
            if "--by" in rest and len(rest) >= 2:
                sort_by = rest[rest.index("--by") + 1]
            for s in self.course.list_students(sort_by):
                status = "" if s.active else " [неактивен]"
                print(f"  {s.student_id}\t{s.full_name}\t{s.group}{status}")
        elif sub == "show":
            if not rest:
                print("Используйте: student show <id>")
                return
            try:
                s = self.course.get_student(rest[0])
                print(f"ID: {s.student_id}")
                print(f"Имя: {s.full_name}")
                print(f"Группа: {s.group}")
                print(f"Дата регистрации: {s.registered_at:%Y-%m-%d}")
                print(f"Активен: {'да' if s.active else 'нет'}")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        elif sub == "deactivate":
            if not rest:
                return
            self._save_snapshot()
            try:
                self.course.deactivate_student(rest[0])
                print(f"Студент {rest[0]} деактивирован.")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        elif sub == "activate":
            if not rest:
                return
            self._save_snapshot()
            try:
                self.course.activate_student(rest[0])
                print(f"Студент {rest[0]} активирован.")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        elif sub == "search":
            if not rest:
                return
            found = self.course.search_students(" ".join(rest))
            if not found:
                print("Ничего не найдено.")
            for s in found:
                print(f"  {s.student_id}\t{s.full_name}\t{s.group}")
        else:
            print("Неизвестная подкоманда student:", sub)

    def _cmd_lab(self, args: List[str]) -> None:
        if not args:
            print("Используйте: lab add|list|show|search")
            return
        sub = args[0]
        rest = args[1:]
        if sub == "add":
            # lab add <id> <title> <max> <deadline> [tags]
            if len(rest) < 4:
                print("Используйте: lab add <id> <title> <max> <deadline> [tags]")
                return
            lid, title, max_s, deadline_s = rest[0], rest[1], rest[2], rest[3]
            tags: set = set()
            if len(rest) >= 5:
                tags = {t.strip() for t in rest[4].split(",") if t.strip()}
            try:
                self._save_snapshot()
                self.course.add_laboratory(
                    lab_id=lid,
                    title=title,
                    description=title,
                    max_score=float(max_s),
                    deadline=_parse_date(deadline_s),
                    tags=tags,
                )
                print(f"Лабораторная работа {lid} добавлена.")
            except (CourseTrackerError, ValueError) as e:
                print(f"Ошибка: {e}")
        elif sub == "list":
            for l in self.course.list_laboratories():
                tags = ",".join(sorted(l.tags)) if l.tags else "-"
                print(f"  {l.lab_id}\t{l.title}\t{l.max_score}\t{l.deadline:%Y-%m-%d}\t[{tags}]")
        elif sub == "show":
            if not rest:
                return
            try:
                l = self.course.get_laboratory(rest[0])
                print(f"ID: {l.lab_id}")
                print(f"Название: {l.title}")
                print(f"Описание: {l.description}")
                print(f"Макс. балл: {l.max_score}")
                print(f"Дедлайн: {l.deadline:%Y-%m-%d}")
                print(f"Теги: {', '.join(sorted(l.tags)) or '-'}")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        elif sub == "search":
            if not rest:
                return
            found = self.course.search_laboratories(" ".join(rest))
            if not found:
                print("Ничего не найдено.")
            for l in found:
                print(f"  {l.lab_id}\t{l.title}")
        else:
            print("Неизвестная подкоманда lab:", sub)

    def _cmd_submit(self, args: List[str]) -> None:
        # submit <sid> <lid> <score> [comment]
        if len(args) < 3:
            print("Используйте: submit <sid> <lid> <score> [comment]")
            return
        sid, lid, score_s = args[0], args[1], args[2]
        comment = " ".join(args[3:]) if len(args) > 3 else ""
        try:
            self._save_snapshot()
            sub = self.course.submit(sid, lid, float(score_s), comment)
            print(f"Сохранена попытка № {sub.attempt}.")
        except CourseTrackerError as e:
            print(f"Ошибка: {e}")

    def _cmd_submission(self, args: List[str]) -> None:
        if not args:
            return
        sub = args[0]
        rest = args[1:]
        if sub == "accept":
            if len(rest) < 3:
                return
            try:
                self._save_snapshot()
                self.course.accept_submission(rest[0], rest[1], int(rest[2]))
                print("Попытка принята.")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        elif sub == "reject":
            if len(rest) < 3:
                return
            comment = " ".join(rest[3:]) if len(rest) > 3 else ""
            try:
                self._save_snapshot()
                self.course.reject_submission(rest[0], rest[1], int(rest[2]), comment)
                print("Попытка отклонена.")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")

    def _cmd_history(self, args: List[str]) -> None:
        if not args:
            return
        try:
            subs = self.course.history(args[0])
            if not subs:
                print("Попыток нет.")
                return
            for s in subs:
                print(
                    f"  #{s.attempt}\t{s.laboratory_id}\t{s.score}\t"
                    f"{s.submitted_at:%Y-%m-%d %H:%M}\t{s.status}\t{s.comment}"
                )
        except CourseTrackerError as e:
            print(f"Ошибка: {e}")

    def _cmd_report(self, args: List[str]) -> None:
        if not args:
            return
        kind = args[0]
        rest = args[1:]
        if kind == "student":
            if not rest:
                return
            try:
                s = self.course.get_student(rest[0])
                stats = self.course.student_stats(rest[0])
                total_labs = len(self.course.laboratories)
                print(s.full_name)
                print(f"Выполнено работ: {stats['labs_done']}/{total_labs}")
                print(f"Всего попыток: {stats['count']}")
                if stats["best"] is not None:
                    print(f"Лучший результат: {stats['best']:.2f}")
                    print(f"Средний результат: {stats['average']:.2f}")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        elif kind == "group":
            for group, st in self.course.group_stats().items():
                print(f"  {group}: студентов={st['students']}, "
                      f"попыток={st['submissions']}, средний={st['average']:.2f}")
        elif kind == "lab":
            if not rest:
                return
            try:
                st = self.course.lab_stats(rest[0])
                print(f"Лабораторная: {st['lab']}")
                print(f"Попыток: {st['count']}")
                if st["best"] is not None:
                    print(f"Лучший: {st['best']:.2f}")
                    print(f"Средний: {st['average']:.2f}")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        elif kind == "missing":
            if not rest:
                return
            try:
                missing = self.course.missing_labs(rest[0])
                if not missing:
                    print("Все работы сданы!")
                    return
                for l in missing:
                    print(f"  {l.lab_id}\t{l.title}")
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
        else:
            print("Неизвестный тип отчёта:", kind)

    def _cmd_top(self, args: List[str]) -> None:
        n = 5
        if args:
            try:
                n = int(args[0])
            except ValueError:
                print("N должно быть числом")
                return
        top = self.course.top_students(n)
        if not top:
            print("Рейтинг пуст.")
            return
        for i, (s, avg) in enumerate(top, start=1):
            print(f"  {i}. {s.full_name} ({s.group}) — {avg:.2f}")

    def _cmd_import(self, args: List[str]) -> None:
        if len(args) < 2:
            return
        kind, path = args[0], args[1]
        self._save_snapshot()
        try:
            if kind == "students":
                a, r, errs = import_students_csv(self.course, path)
            elif kind == "submissions":
                a, r, errs = import_submissions_csv(self.course, path)
            else:
                print("Неизвестный тип импорта:", kind)
                return
            print(f"Принято: {a}, отклонено: {r}")
            for e in errs[:10]:
                print(f"  • {e}")
            if len(errs) > 10:
                print(f"  … и ещё {len(errs) - 10} ошибок")
        except OSError as e:
            print(f"Ошибка файла: {e}")

    def _cmd_export(self, args: List[str]) -> None:
        if len(args) < 2:
            return
        kind, path = args[0], args[1]
        try:
            if kind == "json":
                save_json(self.course, path)
                print(f"Экспортировано в JSON: {path}")
            elif kind == "csv":
                export_students_csv(self.course, path + ".students.csv")
                export_submissions_csv(self.course, path + ".submissions.csv")
                print(f"Экспортировано в CSV: {path}.students.csv, {path}.submissions.csv")
            else:
                print("Неизвестный формат:", kind)
        except OSError as e:
            print(f"Ошибка: {e}")

    def _cmd_save(self, args: List[str]) -> None:
        self._save_state()

    def _cmd_snapshot(self, args: List[str]) -> None:
        if not args:
            return
        if args[0] == "create":
            self.snapshots.create(self.course)
            print(f"Снимок создан (всего: {self.snapshots.count}).")
        elif args[0] == "restore":
            if self.snapshots.restore(self.course):
                print("Снимок восстановлен.")
            else:
                print("Нет снимков для восстановления.")

    def _cmd_undo(self, args: List[str]) -> None:
        if self.snapshots.undo(self.course):
            print("Последнее изменение отменено.")
        else:
            print("Нечего отменять.")

    def _cmd_memory(self, args: List[str]) -> None:
        ensure_tracing()
        rep = memory_report(self.course)
        print(f"Студенты: {rep['students']}")
        print(f"Работы: {rep['laboratories']}")
        print(f"Попытки: {rep['submissions']}")
        print(f"Размер dict студентов: {rep['students_dict_size']} байт")
        print(f"Размер list попыток: {rep['submissions_list_size']} байт")
        print(f"Текущая память: {rep['current_kb']:.2f} КБ")
        print(f"Пиковая память: {rep['peak_kb']:.2f} КБ")
        if args and args[0] == "profile":
            cmp = compare_list_vs_generator(self.course)
            print(f"Список (пик): {cmp['list_peak_kb']:.2f} КБ")
            print(f"Генератор (пик): {cmp['generator_peak_kb']:.2f} КБ")

    # ---------- Главный цикл ----------
    def run(self) -> None:
        print("CourseTracker 1.0")
        print("Введите help для просмотра команд.\n")
        while self.running:
            try:
                raw = input("course-tracker> ")
            except (EOFError, KeyboardInterrupt):
                print()
                break
            raw = raw.strip()
            if not raw:
                continue
            try:
                parts = shlex.split(raw)
            except ValueError as e:
                print(f"Ошибка разбора: {e}")
                continue
            if not parts:
                continue
            cmd, *rest = parts
            handler = self.commands.get(cmd)
            if handler is None:
                print(f"Неизвестная команда: {cmd}. Введите help.")
                continue
            try:
                handler(rest)
            except CourseTrackerError as e:
                print(f"Ошибка: {e}")
            except Exception as e:
                logger.exception("Необработанная ошибка")
                print(f"Внутренняя ошибка: {e}")