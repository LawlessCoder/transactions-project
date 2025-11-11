import re
import pdfplumber
from pathlib import Path
from typing import Union
from io import BytesIO

class PDFExtractor:
    # Statement Filename pattern. Has two groups: month, year
    PNC_STATEMENT_FILENAME_REGEX = re.compile(
        r"(?P<type>pnc_credit|pnc_spend).*?"  # type at start
        r"(?:_statement_)?"
        r"(?:x(?P<x>\d+).*?(?P<month>[a-z]+)_(?P<year>\d{4})|"  # x#### first, then month_year
        r"(?P<month2>[a-z]+)_(?P<year2>\d{4}).*?x(?P<x2>\d+))",
        re.IGNORECASE
    )

    def extract_all_text(self, pdf_input: Union[str, bytes]) -> str:
        """
        Accept either a file path (str) or PDF bytes.
        Returns all text concatenated from the PDF.
        """
        # If bytes, wrap in a BytesIO
        if isinstance(pdf_input, bytes):
            pdf_file = BytesIO(pdf_input)
        else:
            pdf_file = pdf_input  # assume it's a path

        text = ""
        with pdfplumber.open(pdf_file) as pdf:
            text = "\n".join([page.extract_text() or "" for page in pdf.pages])
        return text