"""Deterministic input workloads, median timings and bounded execution traces."""

import csv
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from .algorithms import ALGORITHMS


@dataclass(frozen=True)
class BenchmarkResult:
    algorithm: str
    scenario: str
    size: int
    repeats: int
    median_ns: int
    minimum_ns: int
    maximum_ns: int


@dataclass(frozen=True)
class SortFrame:
    values: tuple
    active: tuple[int, ...]
    event: int


SCENARIOS = ("random", "sorted", "reverse", "nearly_sorted", "few_unique")


def generate_data(size, scenario="random", seed=42):
    """Generate one reproducible integer workload."""
    if size < 0 or scenario not in SCENARIOS:
        raise ValueError("Invalid size or scenario")
    rng = random.Random(seed)
    values = [rng.randrange(-size, size + 1) for _ in range(size)]
    if scenario == "few_unique":
        return [rng.randrange(-4, 5) for _ in range(size)]
    if scenario != "random":
        values.sort(reverse=scenario == "reverse")
    if scenario == "nearly_sorted" and size:
        for _ in range(max(1, size // 20)):
            a, b = rng.randrange(size), rng.randrange(size)
            values[a], values[b] = values[b], values[a]
    return values


def benchmark(sizes=(128, 512, 2048), scenarios=SCENARIOS, algorithms=None, repeats=3, seed=42):
    """Measure sorting time excluding input generation, copies and validation."""
    if repeats < 1:
        raise ValueError("repeats must be positive")
    sizes = tuple(sizes)
    algorithms = tuple(ALGORITHMS) if algorithms is None else tuple(algorithms)
    rng = random.Random(seed)
    results = []
    for scenario in scenarios:
        for size in sizes:
            dataset = generate_data(size, scenario, seed)
            expected = sorted(dataset)
            timings = {name: [] for name in algorithms}
            for _ in range(repeats):
                order = list(algorithms)
                rng.shuffle(order)
                for name in order:
                    data = dataset.copy()
                    start = perf_counter_ns()
                    result = ALGORITHMS[name](data)
                    elapsed = perf_counter_ns() - start
                    if result != expected:
                        raise RuntimeError(f"{name} returned an incorrect result")
                    timings[name].append(elapsed)
            for name, samples in timings.items():
                results.append(
                    BenchmarkResult(
                        name,
                        scenario,
                        size,
                        repeats,
                        int(median(samples)),
                        min(samples),
                        max(samples),
                    )
                )
    return results


def write_csv(results, path):
    """Export the measured results as a machine-readable CSV."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=list(BenchmarkResult.__dataclass_fields__), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(asdict(result) for result in results)


def trace_sort(values, algorithm="quick", max_frames=90):
    """Record actual emitted changes with bounded retained snapshots."""
    if max_frames < 3:
        raise ValueError("max_frames must be at least three")
    data = list(values)
    frames = [SortFrame(tuple(data), (), 0)]
    event, stride = 0, 1

    def record(current, active):
        nonlocal event, stride, frames
        event += 1
        if event % stride == 0:
            frames.append(SortFrame(tuple(current), tuple(active), event))
            if len(frames) >= max_frames:
                frames = frames[::2]
                stride *= 2

    result = ALGORITHMS[algorithm](data, emit=record)
    final = SortFrame(tuple(result), (), event)
    if frames[-1] != final:
        frames.append(final)
    return frames
