from collections import deque
from typing import Any


def stack_push(st: list, item: Any) -> None:
    """Добавляет элемент на вершину стека. O(1) амортизированно."""
    st.append(item)


def stack_pop(st: list) -> Any:
    """Снимает и возвращает верхний элемент стека. O(1)."""
    if not st:
        raise IndexError("Нельзя снять элемент: стек пуст")
    return st.pop()


def stack_peek(st: list) -> Any | None:
    """Возвращает верхний элемент стека без удаления (None, если пуст). O(1)."""
    if not st:
        return None
    return st[-1]


def stack_is_empty(st: list) -> bool:
    """Возвращает True, если стек пуст. O(1)."""
    return len(st) == 0


def queue_enqueue(q: deque, item: Any) -> None:
    """Добавляет элемент в конец очереди. O(1)."""
    q.append(item)


def queue_dequeue(q: deque) -> Any:
    """Забирает и возвращает элемент из начала очереди. O(1)."""
    if not q:
        raise IndexError("Нельзя извлечь элемент: очередь пуста")
    return q.popleft()


def queue_peek(q: deque) -> Any | None:
    """Возвращает первый элемент очереди без удаления (None, если пуста). O(1)."""
    if not q:
        return None
    return q[0]


def queue_is_empty(q: deque) -> bool:
    """Возвращает True, если очередь пуста. O(1)."""
    return len(q) == 0


def is_balanced(s: str) -> bool:
    """Проверяет правильность скобок (), [], {} одним проходом со стеком. O(n)."""
    pairs = {")": "(", "]": "[", "}": "{"}
    opening = set(pairs.values())
    st: list[str] = []

    for ch in s:
        if ch in opening:
            stack_push(st, ch)
        elif ch in pairs:
            if stack_is_empty(st) or stack_pop(st) != pairs[ch]:
                return False

    return stack_is_empty(st)


if __name__ == "__main__":
    st: list[int] = []
    stack_push(st, 10)
    stack_push(st, 20)
    print("Стек:", st, "| peek:", stack_peek(st), "| pop:", stack_pop(st))

    q: deque[str] = deque()
    queue_enqueue(q, "first")
    queue_enqueue(q, "second")
    print("Очередь:", list(q), "| peek:", queue_peek(q), "| dequeue:", queue_dequeue(q))

    for sample in ("([]{})", "([)]", "((", "", "f(x) = [a + {b}]"):
        print(f"is_balanced({sample!r}) -> {is_balanced(sample)}")