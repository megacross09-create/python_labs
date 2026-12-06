import argparse
import sys

from src.lab08.models import format_student, make_student
from src.lab09.group import (
    add_student,
    find_students,
    list_students,
    remove_student,
    update_student,
)

DEFAULT_DB = "data/lab09/students.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CLI для работы с CSV-хранилищем студентов (ЛР9)"
    )
    parser.add_argument(
        "--db",
        default=DEFAULT_DB,
        help=f"Путь к CSV-файлу (по умолчанию {DEFAULT_DB})",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # podkommanda dobnyt' (addd)
    p_add = subparsers.add_parser("add", help="Добавить студента")
    p_add.add_argument("--fio", required=True, help="ФИО студента")
    p_add.add_argument("--birthdate", required=True, help="Дата рождения YYYY-MM-DD")
    p_add.add_argument("--group", required=True, help="Учебная группа")
    p_add.add_argument("--gpa", required=True, type=float, help="Средний балл (0..5)")

    # podkommanda list
    p_list = subparsers.add_parser("list", help="Вывести список студентов")
    p_list.add_argument(
        "--sort",
        choices=["fio", "gpa"],
        default=None,
        help="Сортировка по fio или gpa",
    )

    # podkommanda poiska (find)
    p_find = subparsers.add_parser("find", help="Найти студентов по подстроке в ФИО")
    p_find.add_argument("--q", required=True, help="Подстрока для поиска")

    # podkommanda udaleniya (remove)
    p_remove = subparsers.add_parser("remove", help="Удалить студента по ФИО")
    p_remove.add_argument("--fio", required=True, help="Точное ФИО студента")

    # podkommanda izmeneiya (update)
    p_update = subparsers.add_parser("update", help="Обновить поля студента")
    p_update.add_argument("--fio", required=True, help="Точное ФИО студента")
    p_update.add_argument("--gpa", type=float, default=None, help="Новый средний балл")
    p_update.add_argument("--group", default=None, help="Новая группа")
    p_update.add_argument("--birthdate", default=None, help="Новая дата YYYY-MM-DD")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            student = make_student(
                fio=args.fio,
                birthdate=args.birthdate,
                group=args.group,
                gpa=args.gpa,
            )
            add_student(args.db, student)
            print(f"Добавлен: {format_student(student)}")

        elif args.command == "list":
            students = list_students(args.db, sort_by=args.sort)
            if not students:
                print("Список студентов пуст.")
            for student in students:
                print(format_student(student))

        elif args.command == "find":
            students = find_students(args.db, args.q)
            if not students:
                print("Ничего не найдено.")
            for student in students:
                print(format_student(student))

        elif args.command == "remove":
            removed = remove_student(args.db, args.fio)
            print(f"Удалено записей: {removed}")

        elif args.command == "update":
            fields = {}
            if args.gpa is not None:
                fields["gpa"] = args.gpa
            if args.group is not None:
                fields["group"] = args.group
            if args.birthdate is not None:
                fields["birthdate"] = args.birthdate

            if not fields:
                print(
                    "Ошибка: укажите хотя бы одно поле для обновления (--gpa, --group или --birthdate).",
                    file=sys.stderr,
                )
                return 1

            updated = update_student(args.db, args.fio, **fields)
            if updated:
                print(f"Запись '{args.fio}' обновлена.")
            else:
                print(f"Студент '{args.fio}' не найден.")

    except (ValueError, KeyError, OSError) as err:
        print(f"Ошибка: {err}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())