"""Independent tests for arcade-platformer/arcade_platformer/__init__.py.

Source-line preconditions (arcade-platformer/arcade_platformer/__init__.py):
- Line 1 (post-docstring line 8): ``__version__ = "0.1.0"``
- No public functions, explicit inputs, or source-level failure branches exist;
  missing-attribute behaviour is standard Python module attribute lookup.
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path
from types import ModuleType

INIT_PATH = Path(__file__).resolve().with_name("__init__.py")


def _load_fresh_init(
    module_name: str = "arcade_platformer_init_isolated",
) -> ModuleType:
    """Load a fresh isolated __init__.py module instance without importing game modules."""
    spec = importlib.util.spec_from_file_location(module_name, INIT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestArcadePlatformerInit(unittest.TestCase):
    """Verify __version__ export, missing-attribute behaviour, recovery, and isolation."""

    def test_smallest_and_ordinary_version_export(self) -> None:
        """Verify module initializes without arguments and exports __version__ == '0.1.0'."""
        mod = _load_fresh_init()
        self.assertIs(type(mod.__version__), str)
        self.assertEqual(mod.__version__, "0.1.0")

    def test_absent_result_and_recovery(self) -> None:
        """Verify caller-supplied getattr fallback, AttributeError, and clean recovery."""
        mod = _load_fresh_init()
        keys_before = set(vars(mod).keys())

        # Absent-result case: fallback None is supplied by the caller, not __init__.py
        self.assertIsNone(getattr(mod, "nonexistent_attribute", None))

        # Standard Python module missing-attribute exception
        with self.assertRaises(AttributeError):
            _ = mod.nonexistent_attribute

        # Recovery: __version__ and namespace remain intact
        self.assertEqual(mod.__version__, "0.1.0")
        self.assertEqual(set(vars(mod).keys()), keys_before)

    def test_fresh_module_instances_are_isolated(self) -> None:
        """Verify fresh module instances do not share mutable namespace state."""
        mod1 = _load_fresh_init("isolated_init_1")
        mod2 = _load_fresh_init("isolated_init_2")

        self.assertIsNot(mod1, mod2)
        mod1.__version__ = "9.9.9"
        self.assertEqual(mod2.__version__, "0.1.0")


if __name__ == "__main__":
    unittest.main()
