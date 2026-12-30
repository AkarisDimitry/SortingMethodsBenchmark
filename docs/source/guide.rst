User guide
==========

Installation
------------

.. code-block:: bash

   pip install git+https://github.com/AkarisDimitry/SortingMethodsBenchmark.git
   sorting-benchmark --sizes 64 256 1024 --repeats 3 --output benchmark.csv

The original notebook is retained as an English study and plotting interface. The core package requires only the Python standard library.

Choosing an algorithm
---------------------

The reference implementations cover bubble, selection, insertion, merge, quick, heap, counting, radix, bucket and Python's built-in Timsort. Counting and radix require integer keys. Other comparison algorithms operate on mutually comparable values; bucket sorting expects finite numeric keys.

All benchmarked algorithms receive copies of the same seeded input. Input generation, copying and correctness checks are outside the measured interval.
