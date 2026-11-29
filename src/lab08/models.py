from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def _parse_iso_date(value: object, field: str) -> date:
    if not isinstance(value, str):
        raise ValueError(
            f"Поле '{field}' должно быть строкой формата YYYY-MM-DD, получено: {value!r}"
        )
    if len(value) != 10 or value[4] != "-" or value[7] != "-":
        raise ValueError(
            f"Поле '{field}' должно соответствовать формату YYYY-MM-DD, получено: {value!r}"
        )
    try:
        return date.fromisoformat(value)
    except ValueError as err:
        raise ValueError(
            f"Некорректная или несуществующая дата в поле '{field}': {value!r}"
        ) from err


def _resolve_today(today: date | str | None) -> date:
    if today is None:
        return date.today()
    if type(today) is date:
        return today
    if isinstance(today, str):
        return _parse_iso_date(today, "today")
    raise ValueError(
        f"Параметр 'today' должен быть объектом date или строкой YYYY-MM-DD, получено: {today!r}"
    )


def _check_keys(d: dict) -> None:
    keys = set(d.keys())
    expected = set(STUDENT_FIELDS)
    if keys == expected:
        return

    missing = sorted(expected - keys)
    extra = sorted(keys - expected)
    parts = []
    if missing:
        parts.append(f"отсутствуют {missing}")
    if extra:
        parts.append(f"лишние {extra}")
    raise ValueError(f"Неверный набор ключей: {', '.join(parts)}")


def validate_student(rec: dict, *, today: date | str | None = None) -> None:
    '''
    Проверяет словарь студента на состав ключей и корректность значений.
    '''
    if not isinstance(rec, dict):
        raise ValueError(f"Запись студента должна быть словарём, получено: {type(rec).__name__}")

    _check_keys(rec)

    for field in ("fio", "group"):
        val = rec[field]
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Поле '{field}' должно быть непустой строкой, получено: {val!r}")

    born = _parse_iso_date(rec["birthdate"], "birthdate")
    ref_date = _resolve_today(today)
    if born > ref_date:
        raise ValueError(f"Дата рождения {born} позже текущей даты {ref_date}")

    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError(f"Поле 'gpa' должно быть числом (int или float), получено: {gpa!r}")

    # Прямая проверка диапазона отсекает и NaN (сравнения с NaN всегда False)
    if not (0 <= gpa <= 5):
        raise ValueError(f"Поле 'gpa' должно быть в диапазоне 0..5, получено: {gpa!r}")


def make_student(fio: str, birthdate: str, group: str, gpa: float | int) -> dict:
    '''
    Создаёт и валидирует запись студента.
    '''
    rec = {
        "fio": fio.strip() if isinstance(fio, str) else fio,
        "birthdate": birthdate,
        "group": group.strip() if isinstance(group, str) else group,
        "gpa": gpa,
    }
    validate_student(rec)
    rec["gpa"] = float(rec["gpa"])
    return rec


def student_age(rec: dict, today: date | str | None = None) -> int:
    '''
    Возвращает число полных лет студента на дату today (по умолчанию — сегодня).
    '''
    ref_date = _resolve_today(today)
    validate_student(rec, today=ref_date)
    born = date.fromisoformat(rec["birthdate"])
    had_birthday = (ref_date.month, ref_date.day) >= (born.month, born.day)
    return ref_date.year - born.year - (0 if had_birthday else 1)


def _age_word(age: int) -> str:
    if 11 <= age % 100 <= 14:
        return "лет"
    if age % 10 == 1:
        return "год"
    if age % 10 in (2, 3, 4):
        return "года"
    return "лет"


def format_student(rec: dict) -> str:
    '''
    Форматирует запись в строку вида 'Иванов И.И. (БИВТ-26-4), 18 лет, GPA 4.50'.
    '''
    validate_student(rec)
    parts = rec["fio"].strip().split()
    if len(parts) >= 2:
        initials = "".join(f"{p[0].upper()}." for p in parts[1:])
        short_fio = f"{parts[0].capitalize()} {initials}"
    else:
        short_fio = parts[0].capitalize()

    age = student_age(rec)
    return f"{short_fio} ({rec['group'].strip().upper()}), {age} {_age_word(age)}, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    '''
    Возвращает валидную копию записи для сериализации.
    '''
    validate_student(rec)
    return {
        "fio": rec["fio"].strip(),
        "birthdate": rec["birthdate"],
        "group": rec["group"].strip(),
        "gpa": float(rec["gpa"]),
    }


def student_from_dict(d: dict) -> dict:
    '''
    Десериализует словарь в проверенную запись студента.
    '''
    if not isinstance(d, dict):
        raise ValueError(f"Входные данные должны быть словарём, получено: {type(d).__name__}")

    _check_keys(d)
    return make_student(
        fio=d["fio"],
        birthdate=d["birthdate"],
        group=d["group"],
        gpa=d["gpa"],
    )