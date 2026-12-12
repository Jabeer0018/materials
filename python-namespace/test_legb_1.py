"""Independent tests for python-namespace/legb_1.py (outer).

Source-line preconditions (python-namespace/legb_1.py):
- Line 1: ``x = "global"`` (module-level global state).
- Line 4: ``def outer():`` (zero-argument function).
- Lines 5-6: nested function performing dynamic global lookup of ``x`` and ``print(x)``.
- Line 8: nested function invocation.
- Line 11: module-level ``outer()`` invocation.

Note: ``outer()`` takes no explicit parameters; alternate values of ``x`` are
controlled ambient-state fixtures patched on the loaded module, not arguments.
"""

from __future__ import annotations

import importlib.util
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

LEGB_PATH = Path(__file__).resolve().with_name("legb_1.py")


def _load_fresh_legb() -> tuple[ModuleType, str]:
    """Load a fresh legb_1 module instance while capturing import-time stdout."""
    spec = importlib.util.spec_from_file_location("legb_1_isolated", LEGB_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    buf = io.StringIO()
    with redirect_stdout(buf):
        spec.loader.exec_module(module)
    return module, buf.getvalue()


class TestLegb1Outer(unittest.TestCase):
    """Verify module-level execution, dynamic global lookup, and state preservation."""

    def test_module_execution_stdout(self) -> None:
        """Verify importing legb_1.py prints 'global\\n'."""
        module, import_stdout = _load_fresh_legb()
        self.assertEqual(import_stdout, "global\n")
        self.assertEqual(module.x, "global")

    def test_smallest_invocation_empty_x(self) -> None:
        """Verify outer() with controlled x='' prints '\\n' and returns None."""
        module, _ = _load_fresh_legb()
        buf = io.StringIO()
        with patch.object(module, "x", ""), redirect_stdout(buf):
            ret = module.outer()
            self.assertEqual(module.x, "")
        self.assertEqual(buf.getvalue(), "\n")
        self.assertIsNone(ret)
        self.assertEqual(module.x, "global")

    def test_ordinary_invocation_default_x(self) -> None:
        """Verify outer() with default x='global' prints 'global\\n' and returns None."""
        module, _ = _load_fresh_legb()
        buf = io.StringIO()
        with redirect_stdout(buf):
            ret = module.outer()
        self.assertEqual(buf.getvalue(), "global\n")
        self.assertIsNone(ret)
        self.assertEqual(module.x, "global")

    def test_dynamic_global_lookup(self) -> None:
        """Verify outer() resolves patched module.x='ordinary' dynamically."""
        module, _ = _load_fresh_legb()
        buf = io.StringIO()
        with patch.object(module, "x", "ordinary"), redirect_stdout(buf):
            ret = module.outer()
            self.assertEqual(module.x, "ordinary")
        self.assertEqual(buf.getvalue(), "ordinary\n")
        self.assertIsNone(ret)
        self.assertEqual(module.x, "global")

    def test_repeated_calls_and_state_restoration(self) -> None:
        """Verify two consecutive outer() calls print 'global\\nglobal\\n' and return None."""
        module, _ = _load_fresh_legb()
        buf = io.StringIO()
        with redirect_stdout(buf):
            ret1 = module.outer()
            ret2 = module.outer()
        self.assertEqual(buf.getvalue(), "global\nglobal\n")
        self.assertIsNone(ret1)
        self.assertIsNone(ret2)
        self.assertEqual(module.x, "global")


if __name__ == "__main__":
    unittest.main()
