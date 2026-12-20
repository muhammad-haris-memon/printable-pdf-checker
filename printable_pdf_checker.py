#!/usr/bin/env python3
"""Report a PDF's page count and page sizes; flag non-Letter/A4 pages.

Standard library only. The checker reads the PDF bytes directly and looks
for /MediaBox entries (including inside FlateDecode-compressed streams,
which covers object streams in many generated PDFs). It is a quick
pre-upload sanity check for printable sellers, not a full PDF parser:
pages that inherit their MediaBox from a parent Pages node may be
reported from that parent box, and exotic PDFs may need a real parser.

Usage:
    python3 printable_pdf_checker.py file.pdf [more.pdf ...]

Exit code 0 = every page found is US Letter or A4 (either orientation),
1 = at least one page is another size or no page size could be read.
"""

from __future__ import annotations

import re
import sys
import zlib

# Page sizes in PDF points (1 pt = 1/72 inch), tolerance for rounding.
SIZES = {
    "US Letter": (612.0, 792.0),
    "A4": (595.28, 841.89),
}
TOLERANCE_PT = 3.0

MEDIABOX_RE = re.compile(
    rb"/MediaBox\s*\[\s*([\d.+-]+)\s+([\d.+-]+)\s+([\d.+-]+)\s+([\d.+-]+)\s*\]"
)
PAGE_RE = re.compile(rb"/Type\s*/Page(?![a-zA-Z])")
COUNT_RE = re.compile(rb"/Count\s+(\d+)")
STREAM_RE = re.compile(rb"stream\r?\n(.*?)endstream", re.DOTALL)


def _all_searchable_bytes(data: bytes) -> bytes:
    """Raw bytes plus any zlib-decompressible streams appended."""
    chunks = [data]
    for match in STREAM_RE.finditer(data):
        try:
            chunks.append(zlib.decompress(match.group(1).strip(b"\r\n")))
        except zlib.error:
            continue
    return b"\n".join(chunks)


def page_sizes(data: bytes) -> list[tuple[float, float]]:
    """Return (width_pt, height_pt) for each distinct MediaBox found."""
    searchable = _all_searchable_bytes(data)
    sizes = []
    for x0, y0, x1, y1 in MEDIABOX_RE.findall(searchable):
        width = abs(float(x1) - float(x0))
        height = abs(float(y1) - float(y0))
        if width and height:
            sizes.append((width, height))
    return sizes


def page_count(data: bytes) -> int | None:
    searchable = _all_searchable_bytes(data)
    pages = len(PAGE_RE.findall(searchable))
    if pages:
        return pages
    counts = [int(c) for c in COUNT_RE.findall(searchable)]
    return max(counts) if counts else None


def classify(width: float, height: float) -> str | None:
    """Name the paper size, or None if it is not Letter/A4."""
    for name, (w, h) in SIZES.items():
        for pw, ph in ((w, h), (h, w)):  # portrait or landscape
            if abs(width - pw) <= TOLERANCE_PT and abs(height - ph) <= TOLERANCE_PT:
                return name
    return None


def check_pdf(path: str) -> bool:
    with open(path, "rb") as fh:
        data = fh.read()
    if not data.startswith(b"%PDF"):
        print(f"{path}: not a PDF file")
        return False

    count = page_count(data)
    sizes = page_sizes(data)
    print(f"{path}")
    print(f"  Pages: {count if count is not None else 'unknown'}")
    if not sizes:
        print("  FAIL  No page size (MediaBox) could be read.")
        return False

    ok = True
    # Collapse repeated identical sizes (e.g. every page the same).
    unique = sorted(set((round(w, 1), round(h, 1)) for w, h in sizes))
    for width, height in unique:
        name = classify(width, height)
        inches = f"{width / 72:.2f} x {height / 72:.2f} in"
        if name:
            print(f"  PASS  {width:.0f} x {height:.0f} pt ({inches}) = {name}")
        else:
            print(f"  FAIL  {width:.0f} x {height:.0f} pt ({inches}) is not US Letter or A4")
            ok = False
    print("  RESULT:", "PASS" if ok else "FAIL")
    return ok


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    results = [check_pdf(path) for path in argv]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
