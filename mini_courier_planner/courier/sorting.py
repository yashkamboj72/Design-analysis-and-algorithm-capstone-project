"""Phase 2a: Parcel prioritisation.

Merge Sort is the primary algorithm: O(n log n) in best/avg/worst case, STABLE
(equal keys keep their input order) and independent of input order.
Quick Sort and Insertion Sort are included only for the runtime comparison.
"""


def urgency_key(p):
    """Earliest deadline first; ties -> higher priority first; then id."""
    return (p.deadline, -p.priority, p.pid)


def merge_sort(items, key=urgency_key):
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out


def quick_sort(items, key=urgency_key):
    """Quick sort (middle pivot, 3-way partition). Avg O(n log n), worst O(n^2)."""
    if len(items) <= 1:
        return list(items)
    pivot = key(items[len(items) // 2])
    less = [x for x in items if key(x) < pivot]
    equal = [x for x in items if key(x) == pivot]
    more = [x for x in items if key(x) > pivot]
    return quick_sort(less, key) + equal + quick_sort(more, key)


def insertion_sort(items, key=urgency_key):
    """O(n^2) worst/avg; shown as the 'simple' baseline."""
    a = list(items)
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and key(a[j]) > key(cur):
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = cur
    return a
