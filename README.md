# Printable PDF Checker

A small Python command-line tool by Muhammad Haris for printable sellers:
it reports a PDF's page count and page sizes, and flags any page that is
not **US Letter** or **A4** (either orientation) — the two sizes printable
buyers expect.

Standard library only. It reads `/MediaBox` entries directly from the PDF
bytes, including inside FlateDecode-compressed streams. It is a quick
pre-upload sanity check, not a full PDF parser: exotic PDFs may need a
real parser, and the tool says so when it cannot read a page size.

## Usage

```bash
python3 printable_pdf_checker.py my-printable.pdf
python3 printable_pdf_checker.py letter.pdf a4.pdf card.pdf
```

Example output:

```
my-printable.pdf
  Pages: 1
  PASS  612 x 792 pt (8.50 x 11.00 in) = US Letter
  RESULT: PASS

invitation-5x7.pdf
  Pages: 1
  FAIL  360 x 504 pt (5.00 x 7.00 in) is not US Letter or A4
  RESULT: FAIL
```

Exit code is `0` when every page found is Letter or A4, `1` otherwise.

## Tests

```bash
python3 -m unittest discover -v
```

No dependencies beyond Python 3.10+ standard library.

## License

MIT — see `LICENSE`.
