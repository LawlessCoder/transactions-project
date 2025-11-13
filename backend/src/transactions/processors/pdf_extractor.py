import re
import pdfplumber
from pathlib import Path
from typing import Union
from io import BytesIO
from transactions.schemas.pdf_extract_result import PDFExtractResult

class PDFExtractor:
    # Statement Filename pattern. Has two groups: month, year
    PNC_STATEMENT_FILENAME_REGEX = re.compile(
        r"(?P<type>pnc_credit|pnc_spend).*?"  # type at start
        r"(?:_statement_)?"
        r"(?:x(?P<x>\d+).*?(?P<month>[a-z]+)_(?P<year>\d{4})|"  # x#### first, then month_year
        r"(?P<month2>[a-z]+)_(?P<year2>\d{4}).*?x(?P<x2>\d+))",
        re.IGNORECASE
    )

    def extract_all_text(self, pdf_input: Union[str, bytes]) -> PDFExtractResult:
        """
        Accept either a file path (str) or PDF bytes.
        Returns a dictionary with:
            - success: bool
            - text: str (concatenated PDF text)
            - error: str | None
        """
        # Wrap bytes in a BytesIO, else assume path
        pdf_file = BytesIO(pdf_input) if isinstance(pdf_input, bytes) else pdf_input

        result = PDFExtractResult()

        try:
            with pdfplumber.open(pdf_file) as pdf:
                result.text = "\n".join([page.extract_text() or "" for page in pdf.pages])
        except FileNotFoundError:
            result.error = "File not found"
        except pdfplumber.pdfparser.PDFSyntaxError:
            result.error = "Invalid PDF file"
        except Exception as e:
            result.error = f"Unexpected error: {e}"

        return result
