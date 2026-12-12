"""Generate a basic QR code PNG for ``"Hello, World"`` using ``segno``.

Worked example (Version 1, 21x21 matrix, 4-module quiet zone -> 29x29 at scale 1):

    >>> import io, struct, segno
    >>> qr = segno.make_qr("Hello, World")
    >>> (qr.version, len(qr.matrix), qr.symbol_size(scale=1))
    (1, 21, (29, 29))
    >>> buf = io.BytesIO()
    >>> qr.save(buf, kind="png", scale=1)
    >>> data = buf.getvalue()
    >>> (data.startswith(b"\\x89PNG\\r\\n\\x1a\\n"), struct.unpack(">II", data[16:24]))
    (True, (29, 29))
"""

import segno

qrcode = segno.make_qr("Hello, World")
qrcode.save("basic_qrcode.png")
