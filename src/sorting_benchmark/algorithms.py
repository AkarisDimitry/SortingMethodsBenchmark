"""The original ten sorting methods with optional execution event callbacks."""

from collections import Counter
from math import isfinite, isqrt
from operator import index


def bubble_sort(arr, emit=None):
    """In-place adjacent swaps with early exit."""
    end = len(arr) - 1
    while end > 0:
        last_swap = 0
        for j in range(end):
            if arr[j + 1] < arr[j]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                last_swap = j
                if emit:
                    emit(arr, (j, j + 1))
        end = last_swap
    return arr


def selection_sort(arr, emit=None):
    """In-place selection of the minimum remaining element."""
    for i in range(len(arr) - 1):
        minimum = i
        for j in range(i + 1, len(arr)):
            if arr[j] < arr[minimum]:
                minimum = j
        if minimum != i:
            arr[i], arr[minimum] = arr[minimum], arr[i]
            if emit:
                emit(arr, (i, minimum))
    return arr


def insertion_sort(arr, emit=None):
    """Stable in-place insertion into the sorted prefix."""
    for i in range(1, len(arr)):
        value = arr[i]
        j = i
        while j > 0 and value < arr[j - 1]:
            arr[j] = arr[j - 1]
            j -= 1
        arr[j] = value
        if emit and j != i:
            emit(arr, (j, i))
    return arr


def merge_sort(arr, emit=None):
    """Stable bottom-up merge sort with one auxiliary buffer."""
    values = list(arr)
    buffer = values.copy()
    size = len(values)
    width = 1
    while width < size:
        for start in range(0, size, 2 * width):
            middle, end = min(start + width, size), min(start + 2 * width, size)
            if middle == end or not values[middle] < values[middle - 1]:
                continue
            left, right = start, middle
            for target in range(start, end):
                if right == end or (left < middle and not values[right] < values[left]):
                    buffer[target] = values[left]
                    left += 1
                else:
                    buffer[target] = values[right]
                    right += 1
            values[start:end] = buffer[start:end]
            if emit:
                emit(values, (start, end - 1))
        width *= 2
    return values


def quick_sort(arr, emit=None):
    """Iterative three-way quicksort with median-of-three pivots."""
    values = list(arr)
    pending = [(0, len(values) - 1)]
    while pending:
        low, high = pending.pop()
        while low < high:
            pivot = sorted((values[low], values[(low + high) // 2], values[high]))[1]
            left, i, right = low, low, high
            while i <= right:
                if values[i] < pivot:
                    values[left], values[i] = values[i], values[left]
                    if emit and left != i:
                        emit(values, (left, i))
                    left += 1
                    i += 1
                elif pivot < values[i]:
                    values[right], values[i] = values[i], values[right]
                    if emit and right != i:
                        emit(values, (right, i))
                    right -= 1
                else:
                    i += 1
            # Recurse into the smaller region via iteration; retain the larger.
            if left - low < high - right:
                if right + 1 < high:
                    pending.append((right + 1, high))
                high = left - 1
            else:
                if low < left - 1:
                    pending.append((low, left - 1))
                low = right + 1
    return values


def _sift_down(arr, end, root, emit):
    while (child := 2 * root + 1) < end:
        if child + 1 < end and arr[child] < arr[child + 1]:
            child += 1
        if not arr[root] < arr[child]:
            break
        arr[root], arr[child] = arr[child], arr[root]
        if emit:
            emit(arr, (root, child))
        root = child


def heap_sort(arr, emit=None):
    """In-place heapsort with iterative sift-down."""
    for root in range(len(arr) // 2 - 1, -1, -1):
        _sift_down(arr, len(arr), root, emit)
    for end in range(len(arr) - 1, 0, -1):
        arr[0], arr[end] = arr[end], arr[0]
        if emit:
            emit(arr, (0, end))
        _sift_down(arr, end, 0, emit)
    return arr


def counting_sort(arr, emit=None):
    """Integer counting sort with a sparse histogram for very wide ranges."""
    if len(arr) == 0:
        return arr
    values = [index(value) for value in arr]
    minimum, maximum = min(values), max(values)
    span = maximum - minimum + 1
    if span > max(4096, 8 * len(values)):
        counts = sorted(Counter(values).items())
    else:
        dense = [0] * span
        for value in values:
            dense[value - minimum] += 1
        counts = ((i + minimum, count) for i, count in enumerate(dense) if count)
    position = 0
    for value, count in counts:
        arr[position : position + count] = [value] * count
        if emit:
            emit(arr, (position, position + count - 1))
        position += count
    return arr


def radix_sort(arr, emit=None):
    """Stable byte-wise LSD radix sort for signed Python integers."""
    if len(arr) == 0:
        return arr
    values = [index(value) for value in arr]
    minimum = min(values)
    maximum = max(values) - minimum
    shift = 0
    output = [0] * len(values)
    while maximum >> shift:
        counts = [0] * 256
        for value in values:
            counts[((value - minimum) >> shift) & 255] += 1
        position = 0
        for digit, count in enumerate(counts):
            counts[digit] = position
            position += count
        for value in values:
            digit = ((value - minimum) >> shift) & 255
            output[counts[digit]] = value
            counts[digit] += 1
        values, output = output, values
        if emit:
            emit(values, ())
        shift += 8
    arr[:] = values
    return arr


def bucket_sort(arr, emit=None):
    """Distribute finite numeric keys into adaptive buckets, then sort each."""
    values = list(arr)
    if not values:
        return values
    minimum, maximum = min(values), max(values)
    if minimum == maximum:
        try:
            index(minimum)
        except TypeError:
            if not isfinite(minimum):
                raise ValueError("Bucket sort requires finite numeric values")
        return values
    count = max(1, isqrt(len(values)))
    buckets = [[] for _ in range(count)]
    try:
        low, high = index(minimum), index(maximum)
        integer_values = [index(value) for value in values]
    except TypeError:
        if not all(isfinite(value) for value in values):
            raise ValueError("Bucket sort requires finite numeric values")
        scale = max(abs(minimum), abs(maximum), 1.0)
        low, high = minimum / scale, maximum / scale
        for value in values:
            bucket = min(count - 1, int(count * (value / scale - low) / (high - low)))
            buckets[bucket].append(value)
    else:
        for value in integer_values:
            buckets[(value - low) * count // (high - low + 1)].append(value)
    result = [value for bucket in buckets for value in bucket]
    if emit:
        emit(result, ())
    start = 0
    for bucket in buckets:
        end = start + len(bucket)
        if bucket:
            result[start:end] = sorted(bucket)
            if emit:
                emit(result, (start, end - 1))
        start = end
    return result


def tim_sort(arr, emit=None):
    """Python's stable adaptive built-in sort; internal events are unavailable."""
    result = sorted(arr)
    if emit:
        emit(result, ())
    return result


ALGORITHMS = {
    "bubble": bubble_sort,
    "selection": selection_sort,
    "insertion": insertion_sort,
    "merge": merge_sort,
    "quick": quick_sort,
    "heap": heap_sort,
    "counting": counting_sort,
    "radix": radix_sort,
    "bucket": bucket_sort,
    "tim": tim_sort,
}


def sort_values(values, algorithm="tim"):
    """Return a sorted copy through any named algorithm."""
    return ALGORITHMS[algorithm](list(values))
