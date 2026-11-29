import json
from pathlib import Path

from src.lab08.models import student_from_dict, student_to_dict


def students_to_json(students: list[dict], path: str | Path) -> None:
    '''
    Сохраняет список записей студентов в JSON-файл.
    '''
    if not isinstance(students, (list, tuple)):
        raise ValueError("Ожидался список записей студентов")

    data = []
    for i, student in enumerate(students, start=1):
        try:
            data.append(student_to_dict(student))
        except ValueError as err:
            raise ValueError(f"Ошибка в записи №{i}: {err}") from err

    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def students_from_json(path: str | Path) -> list[dict]:
    '''
    Читает и валидирует список студентов из JSON-файла (политика strict).
    '''
    file_path = Path(path)

    try:
        with file_path.open("r", encoding="utf-8") as f:
            raw_data = json.load(f)
    except json.JSONDecodeError as err:
        raise ValueError(f"Некорректный JSON в файле '{file_path}': {err}") from err

    if not isinstance(raw_data, list):
        raise ValueError("Корневой элемент JSON должен быть списком")

    students = []
    for i, item in enumerate(raw_data, start=1):
        try:
            students.append(student_from_dict(item))
        except ValueError as err:
            raise ValueError(f"Ошибка в записи №{i}: {err}") from err

    return students


if __name__ == "__main__":
    from src.lab08.models import format_student, make_student

    input_path = Path("data/lab08/students_input.json")
    output_path = Path("data/lab08/students_output.json")
    bad_path = Path("data/lab08/students_bad.json")

    print("=== 1. Корректные записи туда-обратно ===")
    students = students_from_json(input_path)
    students_to_json(students, output_path)
    reloaded = students_from_json(output_path)
    assert reloaded == students
    for s in reloaded:
        print(format_student(s))
    print(f"OK: сохранено в {output_path}, после обратного чтения записи совпали.\n")

    print("=== 2. Запись с неверной датой (students_bad.json) ===")
    try:
        students_from_json(bad_path)
    except ValueError as err:
        print(f"ValueError: {err}\n")

    print("=== 3. Запись с gpa = 7 ===")
    try:
        make_student("Кузнецова Мария Игоревна", "2007-06-12", "БИВТ-26-4", 7)
    except ValueError as err:
        print(f"ValueError: {err}")