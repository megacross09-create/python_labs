from typing import Any, Iterable


class Node:
    def __init__(self, value: Any, next: "Node | None" = None):
        self.value = value
        self.next = next


def ll_from_list(values: Iterable[Any]) -> Node | None:
    """Собирает односвязный список из обычного списка за O(n)."""
    head: Node | None = None
    tail: Node | None = None

    for val in values:
        node = Node(val)
        if head is None:
            head = node
            tail = node
        else:
            tail.next = node
            tail = node

    return head


def ll_to_list(head: Node | None) -> list[Any]:
    """Преобразует связный список в обычный list. O(n)."""
    result = []
    cur = head
    while cur is not None:
        result.append(cur.value)
        cur = cur.next
    return result


def ll_length(head: Node | None) -> int:
    """Считает количество узлов проходом от головы. O(n)."""
    count = 0
    cur = head
    while cur is not None:
        count += 1
        cur = cur.next
    return count


def ll_prepend(head: Node | None, value: Any) -> Node:
    """Вставляет элемент в начало списка за O(1). Возвращает новую голову."""
    return Node(value, head)


def ll_append(head: Node | None, value: Any) -> Node:
    """Добавляет элемент в конец списка за O(n). Возвращает голову."""
    new_node = Node(value)
    if head is None:
        return new_node

    cur = head
    while cur.next is not None:
        cur = cur.next
    cur.next = new_node
    return head


def ll_insert(head: Node | None, idx: int, value: Any) -> Node:
    """Вставляет элемент по индексу idx из диапазона [0, len]. O(n)."""
    if idx < 0:
        raise IndexError(f"Индекс вне диапазона: {idx}")

    if idx == 0:
        return Node(value, head)

    cur = head
    pos = 0
    while cur is not None and pos < idx - 1:
        cur = cur.next
        pos += 1

    if cur is None:
        raise IndexError(f"Индекс вне диапазона: {idx}")

    cur.next = Node(value, cur.next)
    return head


def ll_remove(head: Node | None, value: Any) -> Node | None:
    """Удаляет первое вхождение value. Если его нет — ValueError. O(n)."""
    if head is None:
        raise ValueError(f"Значение {value!r} не найдено в списке")

    if head.value == value:
        return head.next

    prev = head
    cur = head.next
    while cur is not None:
        if cur.value == value:
            prev.next = cur.next
            return head
        prev = cur
        cur = cur.next

    raise ValueError(f"Значение {value!r} не найдено в списке")


def ll_reverse(head: Node | None) -> Node | None:
    """Разворачивает список на месте тремя ссылками prev / cur / nxt. O(n)."""
    prev: Node | None = None
    cur = head

    while cur is not None:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt

    return prev


def ll_repr(head: Node | None) -> str:
    """Возвращает строку вида '[1] -> [2] -> [3] -> None' (или 'None')."""
    parts = []
    cur = head
    while cur is not None:
        parts.append(f"[{cur.value}]")
        cur = cur.next
    parts.append("None")
    return " -> ".join(parts)


if __name__ == "__main__":
    head = ll_from_list([1, 2, 3])
    print("Исходный:", ll_repr(head))
    head = ll_prepend(head, 0)
    head = ll_append(head, 4)
    head = ll_insert(head, 2, 99)
    print("После prepend/append/insert:", ll_repr(head), "| длина:", ll_length(head))

    head = ll_remove(head, 99)
    print("После remove(99):", ll_repr(head))

    head = ll_reverse(head)
    print("После ll_reverse:", ll_repr(head), "| to_list:", ll_to_list(head))