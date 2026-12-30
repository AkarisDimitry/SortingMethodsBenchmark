Development
===========

Verification
------------

.. code-block:: bash

   pip install -e ".[dev,docs,examples]"
   pytest
   ruff check src tests examples
   sphinx-build -W -b html docs/source docs/_build/html

Tests cover empty and singleton input, duplicates, negative keys, large sparse integers, adversarial quicksort, trace endpoints, CSV export and reference equality. Benchmarks validate every result against Python's sorted output.

Complexity
----------

Bubble, selection and insertion have quadratic worst-case complexity. Merge and heap are O(n log n), quick is average O(n log n) with a quadratic worst case, and Timsort is adaptive. Dense counting is O(n + k), sparse counting additionally sorts distinct keys, and radix is proportional to the number of digit passes. Bucket performance depends on input distribution.
