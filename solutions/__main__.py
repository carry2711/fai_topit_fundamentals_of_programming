"""Точка входа: python -m course_tracker"""

from .cli import CLI
from .logging_setup import setup_logging


def main() -> None:
    setup_logging()
    CLI().run()


if __name__ == "__main__":
    main()