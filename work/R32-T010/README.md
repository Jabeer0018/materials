# R32-T010 — Mutation-Resistant Regression Testing for `python-dict-attribute/demo.py` (`DemoClass`)

> **Note:** `work/` contains coursework artifacts and must **not** be included in any later upstream PR.

## Source Contract & Line References

- Original lines 1–2 (post-docstring lines 1, 9): `class DemoClass:` and `class_attr = "This is a class attribute"`.
- Original lines 4–5 (post-docstring lines 11–12): `def __init__(self):` and `self.instance_attr = "This is an instance attribute"`.
- Original lines 7–8 (post-docstring lines 14–15): `def method(self):` returning `"This is a method"`.
- Original lines 11–13 (post-docstring lines 18–20): `print(DemoClass.__dict__)`, `demo_object = DemoClass()`, `print(demo_object.__dict__)`.

## Protected Condition & Minimal Mutation Counterexample

- `DemoClass.method()` must return `"This is a method"`, not `self.instance_attr` (`"This is an instance attribute"`).
- One-line diff: `-        return "This is a method"` / `+        return self.instance_attr`.
- Minimal counterexample: `DemoClass().method()` -> expected `"This is a method"`, mutant returned `"This is an instance attribute"`.

## Environment & Commands

```sh
python3 -m venv $HOME/.venvs/r32_t010
source $HOME/.venvs/r32_t010/bin/activate
python -m pip install ruff==0.14.1  # optional lint tooling; demo.py uses stdlib only
python3 work/R32-T010/check.py
python3 -m unittest discover -s python-dict-attribute -p "test_demo.py" -v
```

## Limitations

- `.github/workflows/dircheck.py` flags `work/` because `work/` is a coursework directory outside upstream PR scope.
