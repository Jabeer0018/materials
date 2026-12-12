# R32-T005 — `CommandLineArguments`, `parse_args`, and `path_factory` Verification

> **Note:** `work/` contains coursework artifacts and must **not** be included in any later upstream PR.

## Setup & Install Commands

```sh
python3 -m venv $HOME/.venvs/r32_t005
source $HOME/.venvs/r32_t005/bin/activate
python -m pip install ruff==0.14.1  # optional lint/format tooling; cli.py uses stdlib only
python3 work/R32-T005/check.py
```

## Source-Line Preconditions (`python-bitwise-operators/src/stegano/cli.py`)

- Lines 11–22: `CommandLineArguments` mutable dataclass stores `bitmap: pathlib.Path`, `encode: Optional[pathlib.Path]`, `decode: bool`, `erase: bool` (no CLI or filesystem I/O).
- Lines 25–41: `parse_args(argv: Optional[Sequence[str]] = None) -> CommandLineArguments` parses `bitmap` and mutually exclusive `--encode`/`-e`, `--decode`/`-d`, `--erase`/`-x`; calls `parser.error(...)` (`SystemExit(2)`) if no mode is given.
- Lines 44–55: `path_factory(argument: str) -> pathlib.Path` validates `path.exists()` and `path.is_file()`, raising `argparse.ArgumentTypeError` on failure.

## Independent Fixtures & Dependency Isolation

- Smallest fixture: `["image.bmp", "-d"]` -> `bitmap=Path("image.bmp"), encode=None, decode=True, erase=False`.
- Ordinary fixture: `["image.bmp", "-e", "message.txt"]` -> `bitmap=Path("image.bmp"), encode=Path("message.txt"), decode=False, erase=False`.
- Isolation: Tests use `tempfile.TemporaryDirectory()` for real temporary files, `unittest.mock.patch.object(sys, "argv", ...)` with restoration verified, and `contextlib.redirect_stderr` for `argparse` error tests.

## Limitations

- `.github/workflows/dircheck.py` flags `work/` because `work/` is a coursework directory outside upstream PR scope.
