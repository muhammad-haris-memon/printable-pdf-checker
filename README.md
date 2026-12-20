# Printable PDF Checker

A small Python command-line tool by Muhammad Haris that checks PDF page
sizes for printable files: it reports a PDF's page count and page sizes,
and flags any page that is not a standard printable page size (either
orientation), so wrong-sized pages are caught before upload.

Standard library only. It reads `/MediaBox` entries directly from the PDF
bytes, including inside FlateDecode-compressed streams. It is a quick
pre-upload sanity check, not a full PDF parser: exotic PDFs may need a
real parser, and the tool says so when it cannot read a page size.

## Usage

```bash
python3 printable_pdf_checker.py my-printable.pdf
python3 printable_pdf_checker.py printable.pdf another.pdf card.pdf
```

Example output:

```
my-printable.pdf
  Pages: 1
  PASS  612 x 792 pt (8.50 x 11.00 in) = US Letter
  RESULT: PASS
```

Exit code is `0` when every page found is a standard printable size, `1` otherwise.

## Tests

```bash
python3 -m unittest discover -v
```

No dependencies beyond Python 3.10+ standard library.

## License

MIT — see `LICENSE`.
