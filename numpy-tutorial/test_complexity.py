"""Independent correctness tests for NumPy array summation (np.sum).

Linked tutorial operation:
- Notebook: numpy-tutorial/maclaurin.ipynb, code cell defining ``e_x``,
  expression ``np.sum((x**n) / fac(n))``.
- Target documentation: numpy-tutorial/README.md (original lines 1-21;
  final complexity section added at lines 23-25).
- Tested environment: Python 3.14.5, numpy==2.5.4.
"""

from __future__ import annotations

import random
import unittest

import numpy as np

SEED = 32009


class TestNumpySumComplexity(unittest.TestCase):
    """Verify np.sum correctness, dtype, and input preservation on int64 arrays."""

    def test_explicit_int64_fixtures(self) -> None:
        """Verify exact scalar results, np.int64 dtype, and unchanged inputs."""
        fixtures: tuple[tuple[list[int], int], ...] = (
            ([], 0),
            ([5], 5),
            ([2, 4, 6, 8], 20),
            ([-3, 0, 7], 4),
        )
        for values, expected in fixtures:
            with self.subTest(values=values):
                arr = np.array(values, dtype=np.int64)
                snapshot = arr.copy()
                result = np.sum(arr)
                self.assertEqual(int(result), expected)
                self.assertIsInstance(result, np.int64)
                self.assertTrue(np.array_equal(arr, snapshot))

    def test_generated_int64_against_builtin_sum(self) -> None:
        """Compare np.sum against Python built-in sum over bounded int64 values."""
        rng = random.Random(SEED)
        for size in (0, 1, 17, 1024):
            with self.subTest(size=size):
                py_values = [rng.randint(-1000, 1000) for _ in range(size)]
                expected = sum(py_values)
                arr = np.array(py_values, dtype=np.int64)
                snapshot = arr.copy()
                result = np.sum(arr)
                self.assertEqual(int(result), expected)
                self.assertIsInstance(result, np.int64)
                self.assertTrue(np.array_equal(arr, snapshot))


if __name__ == "__main__":
    unittest.main()
