# R32-T007 — Executable Documentation & Verification for `python-qr-code/scripts/basic_qrcode.py`

> **Note:** `work/` contains coursework artifacts and must **not** be included in any later upstream PR.

## Contract & Source-Line References

- Original lines 1, 3, 4 (post-docstring lines 17, 19, 20):
  - Line 17: `import segno`
  - Line 19: `qrcode = segno.make_qr("Hello, World")`
  - Line 20: `qrcode.save("basic_qrcode.png")`
- Top-level script with no public function parameters; writes `basic_qrcode.png` to the current working directory.

## Independent QR Calculations & Decisive State Transition

- **Smallest fixture:** `""` (valid in `segno.make_qr("")`, Version 1 -> `21 x 21` matrix, 4-module quiet zone -> `29 x 29` PNG at scale 1).
- **Ordinary fixture:** `"Hello, World"` (12 ASCII bytes -> Version 1, `21 x 21` matrix, 4-module quiet zone -> `29 x 29` PNG at scale 1).
- **State transition:** Text (`str`) -> `segno.QRCode` matrix (`21 x 21`) -> PNG byte stream (`\x89PNG\r\n\x1a\n` + IHDR `29 x 29`).

## Environment & Commands

```sh
python3 -m venv $HOME/.venvs/r32_t007
source $HOME/.venvs/r32_t007/bin/activate
python -m pip install segno==1.6.6
# Optional lint/format tooling:
python -m pip install ruff==0.14.1
python3 work/R32-T007/check.py
python3 -m unittest discover -s python-qr-code/scripts -p "test_basic_qrcode.py" -v
```

## Limitations

- `.github/workflows/dircheck.py` flags `work/` because `work/` is a coursework directory outside upstream PR scope.
