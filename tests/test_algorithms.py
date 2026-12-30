import pytest

from sorting_benchmark import ALGORITHMS, benchmark, generate_data, sort_values, trace_sort


@pytest.mark.parametrize("algorithm", ALGORITHMS)
@pytest.mark.parametrize(
    "values",
    [[], [3], [2, 2, 2], [6, -3, 1, -3, 0], list(range(40, -40, -1)), [10**30, -(10**30), 0]],
)
def test_sorting(algorithm, values):
    source = values.copy()
    assert sort_values(source, algorithm) == sorted(values)
    assert source == values


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_real_trace(algorithm):
    values = generate_data(45, seed=21)
    frames = trace_sort(values, algorithm, max_frames=12)
    assert frames[0].values == tuple(values)
    assert frames[-1].values == tuple(sorted(values))
    assert len(frames) <= 12
    assert all(len(frame.values) == len(values) for frame in frames)
    assert all(a.event <= b.event for a, b in zip(frames, frames[1:]))


def test_quick_sort_adversarial_and_benchmark(tmp_path):
    values = list(range(10000))
    assert sort_values(values, "quick") == values
    assert sort_values([1] * 10000, "quick") == [1] * 10000
    results = benchmark((20,), ("random", "reverse"), repeats=2)
    assert len(results) == 2 * len(ALGORITHMS)
    assert all(r.minimum_ns <= r.median_ns <= r.maximum_ns for r in results)


def test_bucket_numeric_ranges_and_csv(tmp_path):
    from sorting_benchmark import write_csv

    values = [0.01, -0.01, 0.0, 0.01, 1.75, -3.25]
    assert sort_values(values, "bucket") == sorted(values)
    frames = trace_sort(values, "bucket")
    assert all(sorted(frame.values) == sorted(values) for frame in frames)
    results = benchmark((12,), ("random",), algorithms=("quick",), repeats=2)
    output = tmp_path / "measurements.csv"
    write_csv(results, output)
    assert "median_ns" in output.read_text()
