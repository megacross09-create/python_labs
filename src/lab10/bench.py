import csv
import timeit
from collections import deque
from pathlib import Path

from src.lab10.linked_list import ll_prepend

OUT_CSV = Path("data/lab10/bench.csv")
SIZES = (10_000, 100_000)


def bench_queue(n: int) -> tuple[float, float]:
    """Сравнивает n вызовов list.pop(0) и deque.popleft()."""
    lst = list(range(n))
    dq = deque(range(n))

    t_list = timeit.timeit(lambda: lst.pop(0), number=n)
    t_deque = timeit.timeit(lambda: dq.popleft(), number=n)
    return t_list, t_deque


def bench_prepend(n: int) -> tuple[float, float]:
    """Сравнивает n вставок в начало: list.insert(0, x) против ll_prepend."""
    def run_list() -> None:
        lst = []
        for i in range(n):
            lst.insert(0, i)

    def run_ll() -> None:
        head = None
        for i in range(n):
            head = ll_prepend(head, i)

    t_list = timeit.timeit(run_list, number=1)
    t_ll = timeit.timeit(run_ll, number=1)
    return t_list, t_ll


def save_bench_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    header = ["операция", "n", "list (с)", "deque/ll (с)", "во сколько раз"]
    rows: list[list[str]] = []

    for n in SIZES:
        t_list, t_deque = bench_queue(n)
        ratio = t_list / t_deque if t_deque > 0 else float("inf")
        rows.append([
            "queue: pop(0) vs popleft()",
            str(n),
            f"{t_list:.6f}",
            f"{t_deque:.6f}",
            f"{ratio:.1f}x",
        ])

    for n in SIZES:
        t_list, t_ll = bench_prepend(n)
        ratio = t_list / t_ll if t_ll > 0 else float("inf")
        rows.append([
            "prepend: insert(0) vs ll_prepend",
            str(n),
            f"{t_list:.6f}",
            f"{t_ll:.6f}",
            f"{ratio:.1f}x",
        ])

    fmt = "{:<34} {:>8} {:>12} {:>14} {:>15}"
    print(fmt.format(*header))
    print("-" * 87)
    for row in rows:
        print(fmt.format(*row))

    save_bench_csv(OUT_CSV, header, rows)
    print(f"\nТаблица сохранена в {OUT_CSV}")


if __name__ == "__main__":
    main()