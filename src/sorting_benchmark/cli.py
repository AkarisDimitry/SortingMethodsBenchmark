"""Benchmark command line."""

import argparse

from .algorithms import ALGORITHMS
from .benchmark import SCENARIOS, benchmark, write_csv


def main(argv=None):
    parser = argparse.ArgumentParser(description="Benchmark comparable sorting algorithms.")
    parser.add_argument("--sizes", nargs="+", type=int, default=[128, 512, 2048])
    parser.add_argument("--scenarios", nargs="+", choices=SCENARIOS, default=list(SCENARIOS))
    parser.add_argument(
        "--algorithms", nargs="+", choices=list(ALGORITHMS), default=list(ALGORITHMS)
    )
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="benchmark.csv")
    args = parser.parse_args(argv)
    try:
        results = benchmark(args.sizes, args.scenarios, args.algorithms, args.repeats, args.seed)
        write_csv(results, args.output)
    except ValueError as error:
        parser.exit(1, f"sorting-benchmark: {error}\n")
    print(f"Saved {len(results)} validated benchmark measurements to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
