"""Independent regression tests for python-dict-attribute/demo.py (DemoClass).

Source-line preconditions (python-dict-attribute/demo.py):
- Original lines 1-2 (final lines 1, 9): ``class DemoClass:`` and ``class_attr = "This is a class attribute"``.
- Original lines 4-5 (final lines 11-12): ``def __init__(self):`` and ``self.instance_attr = "This is an instance attribute"``.
- Original lines 7-8 (final lines 14-15): ``def method(self):`` returning ``"This is a method"``.
- Original lines 11-13 (final lines 18-20): ``print(DemoClass.__dict__)``, ``demo_object = DemoClass()``, ``print(demo_object.__dict__)``.
"""

from __future__ import annotations

import importlib.util
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import ModuleType

DEMO_PATH = Path(__file__).resolve().with_name("demo.py")


def _load_fresh_demo(
    module_name: str = "demo_isolated",
) -> tuple[ModuleType, str]:
    """Load a fresh demo.py module instance while capturing import-time stdout."""
    spec = importlib.util.spec_from_file_location(module_name, DEMO_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    buf = io.StringIO()
    with redirect_stdout(buf):
        spec.loader.exec_module(module)
    return module, buf.getvalue()


class TestDemoClass(unittest.TestCase):
    """Verify DemoClass attributes, method return, namespace placement, and isolation."""

    def test_smallest_fixture_attributes_and_vars(self) -> None:
        """Verify DemoClass() initializes class_attr, instance_attr, and vars(instance)."""
        mod, _ = _load_fresh_demo()
        inst = mod.DemoClass()
        self.assertEqual(inst.class_attr, "This is a class attribute")
        self.assertEqual(inst.instance_attr, "This is an instance attribute")
        self.assertEqual(
            vars(inst), {"instance_attr": "This is an instance attribute"}
        )

    def test_ordinary_method_return_and_state_preservation(self) -> None:
        """Verify DemoClass().method() returns 'This is a method' (str) without mutating state."""
        mod, _ = _load_fresh_demo()
        inst = mod.DemoClass()
        before_vars = dict(vars(inst))
        before_class_vars = dict(vars(mod.DemoClass))

        result = inst.method()

        self.assertIs(type(result), str)
        self.assertEqual(result, "This is a method")
        self.assertEqual(vars(inst), before_vars)
        self.assertEqual(dict(vars(mod.DemoClass)), before_class_vars)

    def test_repeated_fresh_instances_method_call(self) -> None:
        """Verify fresh equivalent DemoClass instances return identical method() results."""
        mod, _ = _load_fresh_demo()
        r1 = mod.DemoClass().method()
        r2 = mod.DemoClass().method()
        self.assertEqual(r1, "This is a method")
        self.assertEqual(r2, "This is a method")

    def test_instance_isolation_and_method_return(self) -> None:
        """Verify mutating one instance's instance_attr does not affect another or method()."""
        mod, _ = _load_fresh_demo()
        a = mod.DemoClass()
        b = mod.DemoClass()

        a.instance_attr = "Modified"
        self.assertEqual(b.instance_attr, "This is an instance attribute")
        self.assertEqual(a.method(), "This is a method")
        self.assertEqual(b.method(), "This is a method")

    def test_class_and_instance_namespace_placement(self) -> None:
        """Verify class_attr/method live on DemoClass.__dict__ and instance_attr on vars(inst)."""
        mod, _ = _load_fresh_demo()
        inst = mod.DemoClass()

        class_dict = mod.DemoClass.__dict__
        inst_dict = vars(inst)

        self.assertIn("class_attr", class_dict)
        self.assertEqual(class_dict["class_attr"], "This is a class attribute")
        self.assertIn("method", class_dict)
        self.assertNotIn("instance_attr", class_dict)

        self.assertEqual(list(inst_dict.keys()), ["instance_attr"])
        self.assertEqual(
            inst_dict["instance_attr"], "This is an instance attribute"
        )
        self.assertNotIn("class_attr", inst_dict)

    def test_import_time_stdout_dict_printing(self) -> None:
        """Verify import-time stdout prints DemoClass.__dict__ then demo_object.__dict__."""
        _, stdout = _load_fresh_demo()
        lines = stdout.splitlines()
        self.assertEqual(len(lines), 2)
        self.assertIn("'class_attr': 'This is a class attribute'", lines[0])
        self.assertIn("'method':", lines[0])
        self.assertEqual(
            lines[1], "{'instance_attr': 'This is an instance attribute'}"
        )


if __name__ == "__main__":
    unittest.main()
