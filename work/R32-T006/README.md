# R32-T006 — Readability Refactoring & Verification for `python-namespace/legb_1.py` (`outer`)

> **Note:** `work/` contains coursework artifacts and must **not** be included in any later upstream PR.

## Contract & Ambient-State Fixtures

- `outer()` takes no explicit arguments, performs dynamic global lookup of `x` via its nested helper, prints `x` to `stdout`, and returns `None`.
- Alternate values of `x` (`""`, `"ordinary"`) are controlled ambient-state fixtures patched onto the isolated module instance (`patch.object(module, "x", ...)`), not new public parameters.

## Source-Line References & Refactor Justification

Original and final line numbers in `python-namespace/legb_1.py` are identical:
- Line 1: `x = "global"`
- Line 4: `def outer():`
- Lines 5–6: `def print_resolved_x():` (renamed from `inner`) -> `print(x)`
- Line 8: `print_resolved_x()` (renamed from `inner()`)
- Line 11: `outer()`

Renaming `inner` to `print_resolved_x` clarifies its responsibility while preserving nested scope, dynamic global lookup, return value, and module-level execution.

## Environment & Commands

```sh
python3 -m venv $HOME/.venvs/r32_t006
source $HOME/.venvs/r32_t006/bin/activate
python -m pip install ruff==0.14.1  # optional lint tooling; legb_1.py uses stdlib only
python3 work/R32-T006/check.py
python3 -m unittest discover -s python-namespace -p "test_legb_1.py" -v
```

## Limitations

- `.github/workflows/dircheck.py` flags `work/` because `work/` is a coursework directory outside upstream PR scope.
