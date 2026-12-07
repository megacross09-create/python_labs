import csv
from pathlib import Path
import os

from src.lab08.models import STUDENT_FIELDS, student_from_dict, student_to_dict

HEADER = STUDENT_FIELDS

def ensure_storage(path: str | Path) -> None:
    """Создаёт CSV-файл с заголовком и недостающие папки, если файла ещё нет."""
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    if not file_path.exists():
        with file_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=HEADER)
            writer.writeheader()


def load_students(path: str | Path) -> list[dict]:
    """Читает и валидирует все записи студентов из CSV-файла."""
    ensure_storage(path)
    file_path = Path(path)

    students = []
    with file_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            raise ValueError("В CSV-файле отсутствует строка-заголовок")

        if tuple(reader.fieldnames) != HEADER:
            raise ValueError(
                f"Неверный заголовок CSV: ожидалось {list(HEADER)}, получено {reader.fieldnames}"
            )

        for line_num, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"Строка {line_num}: в CSV есть лишние колонки")

            raw_gpa = row.get("gpa")
            if raw_gpa is None or not raw_gpa.strip():
                raise ValueError(f"Строка {line_num}: не указано значение 'gpa'")

            try:
                row["gpa"] = float(raw_gpa.strip())
            except ValueError as err:
                raise ValueError(
                    f"Строка {line_num}: некорректное число в поле 'gpa': {raw_gpa!r}"
                ) from err

            try:
                student = student_from_dict(row)
            except ValueError as err:
                raise ValueError(f"Строка {line_num}: {err}") from err

            students.append(student)

    return students


def save_students(path: str | Path, students: list[dict]) -> None:
    """Проверяет список студентов и безопасно перезаписывает CSV-файл."""
    clean_rows = []
    for i, student in enumerate(students, start=1):
        try:
            clean_rows.append(student_to_dict(student))
        except ValueError as err:
            raise ValueError(f"Ошибка в записи №{i}: {err}") from err

    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = file_path.with_suffix(file_path.suffix + ".tmp")

    with tmp_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(clean_rows)

    os.replace(tmp_path, file_path)


def add_student(path: str | Path, student: dict) -> None:
    """Валидирует запись и дописывает студента в конец CSV-файла."""
    clean_student = student_to_dict(student)
    students = load_students(path)
    students.append(clean_student)
    save_students(path, students)


def list_students(path: str | Path, sort_by: str | None = None) -> list[dict]:
    """Возвращает список студентов с необязательной сортировкой по 'fio' или 'gpa'."""
    students = load_students(path)

    if sort_by is None:
        return students

    if sort_by == "fio":
        return sorted(
            students,
            key=lambda s: s["fio"].casefold().replace("ё", "е"),
        )

    if sort_by == "gpa":
        return sorted(students, key=lambda s: s["gpa"], reverse=True)

    raise ValueError(
        f"Неизвестное поле сортировки: {sort_by!r}. Допустимы: None, 'fio', 'gpa'"
    )


def find_students(path: str | Path, substr: str) -> list[dict]:
    """Ищет всех студентов, у которых substr входит в ФИО без учёта регистра."""
    students = load_students(path)
    query = substr.casefold()

    result = []
    for student in students:
        if query in student["fio"].casefold():
            result.append(student)

    return result


def remove_student(path: str | Path, fio: str) -> int:
    """Удаляет все записи с точным совпадением ФИО и возвращает число удалённых."""
    students = load_students(path)
    target = fio.strip()

    kept = []
    removed_count = 0
    for student in students:
        if student["fio"] == target:
            removed_count += 1
        else:
            kept.append(student)

    if removed_count > 0:
        save_students(path, kept)

    return removed_count


def update_student(path: str | Path, fio: str, **fields) -> bool:
    """Обновляет поля первой найденной записи с указанным ФИО."""
    for key in fields:
        if key not in HEADER:
            raise KeyError(f"Неизвестное поле студента: {key!r}")

    students = load_students(path)
    target = fio.strip()

    for i, student in enumerate(students):
        if student["fio"] == target:
            updated = dict(student)
            updated.update(fields)
            students[i] = student_to_dict(updated)
            save_students(path, students)
            return True

    return False