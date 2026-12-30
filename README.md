# Sorting Methods Benchmark

Ten sorting algorithms, reproducible performance experiments, and actual execution traces. The project separates algorithm implementations, benchmark workloads, machine-readable results, visualization tools and the original educational notebook.

[Documentation](https://akarisdimitry.github.io/SortingMethodsBenchmark/) · [Gallery](https://akarisdimitry.github.io/SortingMethodsBenchmark/gallery.html) · [Notebook](SortingMethodsBenchmark.ipynb)

![Actual execution events for ten sorting methods](examples/results/sorting_steps.gif)

## Installation

```bash
pip install git+https://github.com/AkarisDimitry/SortingMethodsBenchmark.git
sorting-benchmark --sizes 64 256 1024 --repeats 3 --output benchmark.csv
```

## API

```python
from sorting_benchmark import generate_data, sort_values, benchmark, trace_sort

values = generate_data(32, scenario="few_unique", seed=42)
assert sort_values(values, "quick") == sorted(values)
results = benchmark(sizes=(64, 256, 1024), repeats=3)
frames = trace_sort(values, "heap", max_frames=30)
```

| Algorithm | Time complexity | Implementation |
| --- | --- | --- |
| Bubble | O(n²), best O(n) | Early exit, last-swap boundary |
| Selection | O(n²) | Minimum search |
| Insertion | O(n²), best O(n) | Stable prefix insertion |
| Merge | O(n log n) | Stable, reusable buffer |
| Quick | Average O(n log n), worst O(n²) | Median-of-three, three-way partition, iterative stack |
| Heap | O(n log n) | Iterative sift-down |
| Counting | O(n + k) for dense range | Adaptive sparse histogram for wide inputs |
| Radix | O(d(n + 256)) | Stable byte-wise signed integer sorting |
| Bucket | Distribution-dependent | Adaptive bucket count and local sorting |
| Timsort | Adaptive O(n log n), best O(n) | Python's built-in sort |

The uniform API returns a sorted copy. Counting and radix accept integer keys; bucket sorting accepts finite numbers. Named functions retain the original notebook's mutation conventions.

## Benchmarks

![Validated median timings](examples/results/benchmark.png)

The example uses 64, 256, 1,024 and 2,048 values across random, sorted, reverse, nearly sorted and duplicate-heavy scenarios. Every sort receives an identical input copy, algorithms are run in shuffled order, and the benchmark records median/minimum/maximum nanoseconds across three repetitions. Input generation, copying, and validation occur outside the timed interval. The CSV contains 200 measured configurations.

The execution animation uses actual states emitted by the algorithms. Each panel's normalized event progress is independent of elapsed performance. Built-in Timsort exposes its initial and final states.

## Development

```bash
pip install -e ".[dev,docs,examples]"
pytest
ruff check src tests examples
python examples/render_gallery.py
sphinx-build -W -b html docs/source docs/_build/html
```

72 local checks cover reference equality, edge cases, integer ranges, quicksort robustness, real trace boundaries and CSV output. Distributed under the [MIT license](LICENSE).
