API reference
=============

Sorting
-------

.. automodule:: sorting_benchmark.algorithms
   :members: bubble_sort, selection_sort, insertion_sort, merge_sort, quick_sort, heap_sort, counting_sort, radix_sort, bucket_sort, tim_sort, sort_values

Benchmarking and traces
-----------------------

.. automodule:: sorting_benchmark.benchmark
   :members: BenchmarkResult, SortFrame, benchmark, generate_data, trace_sort, write_csv

The convenience function returns a sorted copy. Named algorithms preserve the original notebook's mutation behavior. The event recorder retains bounded, sampled snapshots of genuine algorithm writes or swaps. Built-in Timsort exposes only before and after.
