from typing import Union, Type, List

from transactions.processors import PDFExtractor, BaseParser
from transactions.schemas import StatementResult, BatchResult

class StatementProcessor:
    def __init__(self):
        self.extractor = PDFExtractor()
        self.parsers: List[Type[BaseParser]] = BaseParser.__subclasses__()

    def identify_parser(self, text: str) -> Type[BaseParser]:
        for parser_cls in self.parsers:
            if parser_cls.matches(text):
                return parser_cls
        raise ValueError("No matching parser found for this statement.")

    def process(self, pdf_input: Union[str, bytes]) -> StatementResult:
        result = StatementResult()

        extraction_result = self.extractor.extract_all_text(pdf_input)
        if extraction_result.error is not None:
            result.error = extraction_result.error
            return result

        try:
            parser = self.identify_parser(extraction_result.text)
        except Exception as e:
            result.error = f"{e}"
            return result
        
        parsing_result = parser.parse(extraction_result.text)
        if parsing_result.error is not None:
            result.error = parsing_result.error
            return result
        
        result.transactions = parsing_result.transactions
        
        summary = parser.summary(result.transactions)
        
        result.bank = summary["bank"]
        result.total_transactions = summary["total_transactions"]
        result.total_amount = summary["total_amount"]

        return result

    def process_batch(self, statements: List[tuple[str, bytes]]) -> BatchResult:
        """
        Accepts a list of (filename, pdf_bytes) tuples.
        Returns BatchResult with all statement summaries.
        """
        results: List[StatementResult] = []
        failed_files: List[str] = []

        for filename, pdf_bytes in statements:
            try:
                result = self.process(pdf_bytes)
                results.append(result)
            except Exception:
                failed_files.append(filename)

        total_transactions = sum(r.total_transactions for r in results)
        total_amount = sum(r.total_amount for r in results)

        return BatchResult(
            statements=results,
            total_transactions=total_transactions,
            total_amount=round(total_amount, 2),
            failed_files=failed_files,
        )
