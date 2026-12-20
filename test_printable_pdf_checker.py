import unittest

from printable_pdf_checker import classify, page_count, page_sizes

LETTER_PDF = b"""%PDF-1.3
1 0 obj << /Type /Pages /Kids [2 0 R] /Count 1 >> endobj
2 0 obj << /Type /Page /Parent 1 0 R /MediaBox [0 0 612 792] >> endobj
%%EOF
"""

A4_LANDSCAPE_PDF = b"""%PDF-1.4
1 0 obj << /Type /Page /MediaBox [0 0 841.89 595.28] >> endobj
%%EOF
"""

CARD_PDF = b"""%PDF-1.4
1 0 obj << /Type /Page /MediaBox [0 0 360 504] >> endobj
%%EOF
"""


class TestClassify(unittest.TestCase):
    def test_letter_portrait_and_landscape(self):
        self.assertEqual(classify(612, 792), "US Letter")
        self.assertEqual(classify(792, 612), "US Letter")

    def test_a4(self):
        self.assertEqual(classify(595.28, 841.89), "A4")

    def test_other_size_is_none(self):
        self.assertIsNone(classify(360, 504))  # 5x7 inch card


class TestParsing(unittest.TestCase):
    def test_letter_pdf(self):
        self.assertEqual(page_count(LETTER_PDF), 1)
        self.assertEqual(page_sizes(LETTER_PDF), [(612.0, 792.0)])

    def test_a4_landscape_pdf(self):
        (w, h), = page_sizes(A4_LANDSCAPE_PDF)
        self.assertEqual(classify(w, h), "A4")

    def test_card_pdf_flagged(self):
        (w, h), = page_sizes(CARD_PDF)
        self.assertIsNone(classify(w, h))


if __name__ == "__main__":
    unittest.main()
