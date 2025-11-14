import re
from datetime import datetime
from typing import List

from transactions.processors import BaseParser
from transactions.utils import Source
from transactions.schemas import TransactionSchema, TransactionsObtained
from transactions.utils import compute_tx_hash

class FidelityParser(BaseParser):
    BANK_NAME = "Fidelity"

    TRANSACTION_REGEX = re.compile(
        r"^\d{2}\/\d{2}\s+(?P<date>\d{2}\/\d{2})\s+\d{4}\s+(?P<description>.+?)\s+\$(?P<amount>-?\d+\.\d{2})$",
        re.MULTILINE
    )

    STATEMENT_HEADER = re.compile(
        r"^(?P<month>[A-Za-z]+)(?P<year>\d{4})\b"
    )

    @classmethod
    def parse(cls, text: str) -> TransactionsObtained:
        result = cls.obtain_transactions(text)
        if result.transactions and result.error is None:
            positive_transactions = [transaction for transaction in result.transactions if transaction.amount >= 0]
            for transaction in positive_transactions:
                transaction.tx_hash = compute_tx_hash(transaction, result.header)
                transaction.source = Source.FIDELITY
            result.transactions = positive_transactions
        return result
    
    @staticmethod
    def matches(text: str) -> bool:
        return "Elan Financial Services" in text

    @classmethod
    def obtain_transactions(cls, text: str) -> TransactionsObtained:
        result = TransactionsObtained()
        
        regex_matches = cls.TRANSACTION_REGEX.finditer(text)
        if regex_matches in [None, []]:
            result.transactions = []  
        else:
            year, header = cls._obtain_statement_year(text[:25])
            if year is None:
                result.error = "Issue finding statement year."
                return result
            
            result.header = header

            for match in regex_matches:
                transaction_data = match.groupdict()
                month_day_string = transaction_data["date"]

                date_string = f"{month_day_string}/{year}"

                transaction_date = datetime.strptime(date_string, "%m/%d/%Y").date()

                amount_str = transaction_data["amount"].replace(",", "")
                
                transaction = TransactionSchema(
                    date=transaction_date,
                    description=match.group("description").strip(),
                    amount=float(amount_str),
                )
                result.transactions.append(transaction)

        return result

    @classmethod
    def _obtain_statement_year(cls, text: str) -> str | None:
        header = cls.STATEMENT_HEADER.search(text)
        if not header:
            return None
        year = header.groupdict()["year"]
        return year, header
