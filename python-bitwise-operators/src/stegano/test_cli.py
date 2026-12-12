"""Independent tests for stegano.cli.CommandLineArguments, parse_args, and path_factory.

Source-line preconditions (python-bitwise-operators/src/stegano/cli.py):
- Lines 11-22: CommandLineArguments dataclass (bitmap, encode, decode, erase).
- Lines 25-41: parse_args(argv=None) -> CommandLineArguments.
- Lines 44-55: path_factory(argument) -> pathlib.Path.
"""

from __future__ import annotations

import argparse
import io
import pathlib
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

SRC_DIR = pathlib.Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import cli  # noqa: E402
from cli import CommandLineArguments, parse_args, path_factory  # noqa: E402


def _run_parse_with_temp_files(
    argv_tail: list[str],
) -> tuple[CommandLineArguments, pathlib.Path, pathlib.Path]:
    """Run parse_args() in an isolated TemporaryDirectory and return (parsed, img, msg)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = pathlib.Path(tmp)
        img_path = tmp_path / "image.bmp"
        msg_path = tmp_path / "message.txt"
        img_path.write_bytes(b"BM")
        msg_path.write_text("secret", encoding="utf-8")

        resolved_argv = ["prog"]
        for item in argv_tail:
            if item == "image.bmp":
                resolved_argv.append(str(img_path))
            elif item == "message.txt":
                resolved_argv.append(str(msg_path))
            else:
                resolved_argv.append(item)
        resolved_snapshot = list(resolved_argv)

        original_argv = sys.argv
        with patch.object(sys, "argv", resolved_argv):
            result = parse_args()
        if sys.argv is not original_argv:
            raise AssertionError("sys.argv was not restored")
        if resolved_argv != resolved_snapshot:
            raise AssertionError(
                "Actual argv list passed to parser was mutated"
            )
        return result, img_path, msg_path


class TestCommandLineArguments(unittest.TestCase):
    """Verify CommandLineArguments, parse_args(), and path_factory()."""

    def test_dataclass_direct_construction_and_independence(self) -> None:
        """Verify CommandLineArguments stores fields and mutating one does not affect another."""
        a = CommandLineArguments(
            bitmap=pathlib.Path("image.bmp"),
            encode=None,
            decode=True,
            erase=False,
        )
        b = CommandLineArguments(
            bitmap=pathlib.Path("image.bmp"),
            encode=None,
            decode=True,
            erase=False,
        )
        self.assertEqual(a, b)
        self.assertIsNot(a, b)
        a.decode = False
        self.assertIs(b.decode, True)

    def test_smallest_decode_fixture(self) -> None:
        """Verify ['image.bmp', '-d'] produces exact expected Path and bool fields."""
        parsed, img_path, _ = _run_parse_with_temp_files(["image.bmp", "-d"])
        self.assertEqual(parsed.bitmap, img_path)
        self.assertIsNone(parsed.encode)
        self.assertIs(parsed.decode, True)
        self.assertIs(parsed.erase, False)

    def test_ordinary_encode_fixture(self) -> None:
        """Verify ['image.bmp', '-e', 'message.txt'] produces exact expected Path fields."""
        parsed, img_path, msg_path = _run_parse_with_temp_files(
            ["image.bmp", "-e", "message.txt"]
        )
        self.assertEqual(parsed.bitmap, img_path)
        self.assertEqual(parsed.encode, msg_path)
        self.assertIs(parsed.decode, False)
        self.assertIs(parsed.erase, False)

    def test_erase_mode_fixture(self) -> None:
        """Verify ['image.bmp', '-x'] sets erase=True and exact bitmap Path."""
        parsed, img_path, _ = _run_parse_with_temp_files(["image.bmp", "-x"])
        self.assertEqual(parsed.bitmap, img_path)
        self.assertIsNone(parsed.encode)
        self.assertIs(parsed.decode, False)
        self.assertIs(parsed.erase, True)

    def test_explicit_argv_overrides_sys_argv_and_preserves_input(
        self,
    ) -> None:
        """Verify parse_args(explicit_argv) ignores conflicting sys.argv and preserves list."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            img_path = tmp_path / "image.bmp"
            msg_path = tmp_path / "message.txt"
            img_path.write_bytes(b"BM")
            msg_path.write_text("secret", encoding="utf-8")

            explicit_argv = [str(img_path), "-e", str(msg_path)]
            explicit_snapshot = list(explicit_argv)
            conflicting_sys_argv = ["prog", str(img_path), "-d"]

            with patch.object(sys, "argv", conflicting_sys_argv):
                parsed = parse_args(explicit_argv)
                self.assertIsInstance(parsed, CommandLineArguments)
                self.assertEqual(parsed.bitmap, img_path)
                self.assertEqual(parsed.encode, msg_path)
                self.assertIs(parsed.decode, False)
                self.assertIs(parsed.erase, False)
                self.assertEqual(explicit_argv, explicit_snapshot)

                # Backward compatibility: parse_args() with no args uses sys.argv
                fallback = parse_args()
                self.assertEqual(fallback.bitmap, img_path)
                self.assertIsNone(fallback.encode)
                self.assertIs(fallback.decode, True)
                self.assertIs(fallback.erase, False)

    def test_repeatability_and_no_state_leakage(self) -> None:
        """Run smallest twice, ordinary once, then smallest again in fresh state."""
        r1, img1, _ = _run_parse_with_temp_files(["image.bmp", "-d"])
        r2, img2, _ = _run_parse_with_temp_files(["image.bmp", "-d"])
        r_ord, img_o, msg_o = _run_parse_with_temp_files(
            ["image.bmp", "-e", "message.txt"]
        )
        r3, img3, _ = _run_parse_with_temp_files(["image.bmp", "-d"])

        for r, img in ((r1, img1), (r2, img2), (r3, img3)):
            self.assertEqual(r.bitmap, img)
            self.assertIsNone(r.encode)
            self.assertIs(r.decode, True)
            self.assertIs(r.erase, False)

        self.assertIsNot(r1, r2)
        self.assertIsNot(r2, r3)
        r1.decode = False
        self.assertIs(r2.decode, True)
        self.assertEqual(r_ord.bitmap, img_o)
        self.assertEqual(r_ord.encode, msg_o)
        self.assertIs(r_ord.decode, False)

    def test_invalid_inputs_exit_codes_and_exceptions(self) -> None:
        """Verify missing mode, conflicting modes, and invalid paths fail cleanly."""
        stderr_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            img = tmp_path / "image.bmp"
            img.write_bytes(b"BM")

            with (
                patch.object(sys, "argv", ["prog", str(img)]),
                redirect_stderr(stderr_buf),
            ):
                with self.assertRaises(SystemExit) as ctx_missing:
                    parse_args()
                self.assertEqual(ctx_missing.exception.code, 2)

            with (
                patch.object(sys, "argv", ["prog", str(img), "-d", "-x"]),
                redirect_stderr(stderr_buf),
            ):
                with self.assertRaises(SystemExit) as ctx_conflict:
                    parse_args()
                self.assertEqual(ctx_conflict.exception.code, 2)

            with self.assertRaises(argparse.ArgumentTypeError):
                path_factory(str(tmp_path / "missing.bmp"))

            with self.assertRaises(argparse.ArgumentTypeError):
                path_factory(str(tmp_path))

        self.assertTrue(hasattr(cli, "CommandLineArguments"))


if __name__ == "__main__":
    unittest.main()
