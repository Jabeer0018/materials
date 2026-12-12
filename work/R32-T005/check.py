"""Verification runner for R32-T005 (python-bitwise-operators/src/stegano/cli.py)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REQUIRED_TESTS = frozenset(
    {
        "test_dataclass_direct_construction_and_independence",
        "test_smallest_decode_fixture",
        "test_ordinary_encode_fixture",
        "test_erase_mode_fixture",
        "test_explicit_argv_overrides_sys_argv_and_preserves_input",
        "test_repeatability_and_no_state_leakage",
        "test_invalid_inputs_exit_codes_and_exceptions",
    }
)


class _TrackingResult(unittest.TextTestResult):
    """Track passed and skipped test method names."""

    def __init__(
        self, stream: object, descriptions: bool, verbosity: int
    ) -> None:
        super().__init__(stream, descriptions, verbosity)
        self.passed_names: set[str] = set()
        self.skipped_names: set[str] = set()

    def addSuccess(self, test: unittest.TestCase) -> None:
        super().addSuccess(test)
        self.passed_names.add(getattr(test, "_testMethodName", ""))

    def addSkip(self, test: unittest.TestCase, reason: str) -> None:
        super().addSkip(test, reason)
        self.skipped_names.add(getattr(test, "_testMethodName", ""))


def main() -> int:
    """Discover and execute the repository-native stegano.cli tests."""
    repo_root = Path(__file__).resolve().parents[2]
    target_dir = repo_root / "python-bitwise-operators" / "src" / "stegano"
    test_file = target_dir / "test_cli.py"

    if not test_file.is_file():
        print(
            f"ERROR: Missing repository-native test file: {test_file}",
            file=sys.stderr,
        )
        return 1

    if str(target_dir) not in sys.path:
        sys.path.insert(0, str(target_dir))

    try:
        import test_cli  # noqa: F401
    except Exception as exc:
        print(
            f"ERROR: Failed to import test_cli ({exc}).\n"
            "Setup commands:\n"
            "  python3 -m venv $HOME/.venvs/r32_t005\n"
            "  source $HOME/.venvs/r32_t005/bin/activate\n"
            "  python -m pip install ruff==0.14.1",
            file=sys.stderr,
        )
        return 1

    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=str(target_dir),
        pattern="test_cli.py",
        top_level_dir=str(target_dir),
    )

    if suite.countTestCases() == 0:
        print("ERROR: Zero tests discovered in test_cli.py.", file=sys.stderr)
        return 1

    runner = unittest.TextTestRunner(verbosity=2, resultclass=_TrackingResult)
    result = runner.run(suite)
    assert isinstance(result, _TrackingResult)

    if result.testsRun == 0:
        print("ERROR: Zero tests were executed.", file=sys.stderr)
        return 1

    if len(result.skipped) == result.testsRun:
        print("ERROR: All executed tests were skipped.", file=sys.stderr)
        return 1

    if not result.wasSuccessful():
        return 1

    missing_required = REQUIRED_TESTS - result.passed_names
    skipped_required = REQUIRED_TESTS & result.skipped_names
    if missing_required or skipped_required:
        print(
            f"ERROR: Required tests not executed/passed: "
            f"missing={sorted(missing_required)}, skipped={sorted(skipped_required)}.",
            file=sys.stderr,
        )
        return 1

    print(
        f"PASS: Executed {result.testsRun} unittest method(s) "
        f"(passed={len(result.passed_names)}, skipped={len(result.skipped_names)})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
