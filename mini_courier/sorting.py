"""Phase 2a - Parcel prioritisation using sorting algorithms.

Sort order: earliest deadline first; ties broken by higher priority first.
Merge Sort is the algorithm used by the planner because it is
  * O(n log n) in best, average AND worst case,
  * stable (equal parcels keep their original order).
Quick Sort and Insertion Sort are included for the Phase-4 comparison.
"""


def parcel_key(p):
    """Sorting key: (deadline ascending, priority descending)."""
    return (p.deadline_hr, -p.priority)


def merge_sort(items, key=parcel_key):
    """Stable merge sort. Time O(n log n), extra space O(n)."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):      # <= keeps the sort stable
            merged.append(left[i]); i += 1
        else:
            merged.append(right[j]); j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(items, key=parcel_key):
    """Quick sort with 3-way partitioning (handles many equal keys well).
    Average O(n log n), worst O(n^2), not stable."""
    if len(items) <= 1:
        return list(items)
    pivot = key(items[len(items) // 2])
    less = [x for x in items if key(x) < pivot]
    equal = [x for x in items if key(x) == pivot]
    greater = [x for x in items if key(x) > pivot]
    return quick_sort(less, key) + equal + quick_sort(greater, key)


def insertion_sort(items, key=parcel_key):
    """Insertion sort. O(n^2) worst/average, O(n) best, stable, in place."""
    arr = list(items)
    for i in range(1, len(arr)):
        current = arr[i]
        j = i - 1
        while j >= 0 and key(arr[j]) > key(current):
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = current
    return arr
