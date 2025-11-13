from dataclasses import dataclass
from typing import Optional

@dataclass
class PDFExtractResult:
    text: str = ""
    error: Optional[Exception] = None
