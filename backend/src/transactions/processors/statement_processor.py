from typing import Union

from transactions.processors import PDFExtractor, BaseParser

class StatementProcessor:
    def __init__(self):
        self.extractor = PDFExtractor()
        self.parsers = [parser_cls() for parser_cls in BaseParser.__subclasses__()]

    def identify_parser(self, text: str) -> BaseParser:
        for parser_cls in self.parsers:
            if parser_cls.matches(text):
                return parser_cls
        raise ValueError("No matching parser found for this statement.")

    def process(self, pdf_input: Union[str, bytes]):
        text = self.extractor.extract_all_text(pdf_input)
        parser = self.identify_parser(text)
        transactions = parser.parse(text)
        return transactions
