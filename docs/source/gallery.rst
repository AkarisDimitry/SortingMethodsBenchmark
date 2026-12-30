Examples and gallery
====================

Execution events
----------------

.. figure:: ../../examples/results/sorting_steps.gif
   :alt: Ten pastel bar panels animated using recorded sorting events
   :width: 100%

   The ten methods run on the same shuffled 48 integer keys. Each panel follows recorded state changes with bounded sampling and highlights active writes. Normalized playback progress differs from measured execution time.

Performance by distribution
---------------------------

.. figure:: ../../examples/results/benchmark.png
   :alt: Median timing plots for random, sorted, reverse, nearly sorted and duplicate-heavy inputs
   :width: 100%

   The 200 benchmark rows cover ten algorithms, five distributions and four sizes, with three validated runs per configuration. Timings vary by hardware and interpreter.

.. code-block:: bash

   pip install -e ".[examples]"
   python examples/render_gallery.py
