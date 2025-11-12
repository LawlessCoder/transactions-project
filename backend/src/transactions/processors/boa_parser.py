import re
from typing import List
from datetime import datetime

from transactions.processors import BaseParser
from transactions.utils import Source
from transactions.schemas import TransactionSchema

class BOAParser(BaseParser):
    BANK_NAME = Source.BOA

    TRANSACTION_REGEX = re.compile(
        r"^(?P<date>\d{2}\/\d{2}\/\d{2})\s+(?P<description>.+?)\s+(?P<amount>\d+\.\d{2})$",
        re.MULTILINE
    )

    @classmethod
    def parse(cls, text: str, source: Source = None) -> List[TransactionSchema]:
        if text == "" or text is None:
            print("empty text")
            return []
        
        transactions = cls.obtain_transactions(text)
        if transactions:
            positive_transactions = [transaction for transaction in transactions if transaction.amount >= 0]
            for transaction in positive_transactions:
                transaction.source = Source.BOA
            transactions = positive_transactions
            
        return transactions

    @staticmethod
    def matches(text: str) -> bool:
        return "Bank of America Corporation" in text[-50:]

    @classmethod
    def obtain_transactions(cls, text: str) -> List[TransactionSchema] | None:
        regex_matches = cls.TRANSACTION_REGEX.finditer(text)
        if regex_matches in [None, []]:
            return []
        else:
            transactions = []
            for match in regex_matches:
                transaction_data = match.groupdict()
                date_string = transaction_data["date"]

                transaction_date = datetime.strptime(date_string, "%m/%d/%y").date()

                amount_str = transaction_data["amount"].replace(",", "")
                
                transaction = TransactionSchema(
                    date=transaction_date,
                    description=match.group("description").strip(),
                    amount=float(amount_str),
                )
                transactions.append(transaction)
            return transactions
