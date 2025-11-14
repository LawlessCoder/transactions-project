import re
from datetime import datetime
from typing import List

from transactions.processors import BaseParser
from transactions.schemas import TransactionSchema, TransactionsObtained
from transactions.utils import Source

class PNCParser(BaseParser):
    BANK_NAME = Source.PNC

    # Pattern to extract the statement period from page 1
    STATEMENT_HEADER_REGEX = re.compile(
        r"Statement period: (\d{2}\/\d{2}\/\d{2}) - (\d{2}\/\d{2}\/\d{2})\n"
    )

    TOTAL_PURCHASES_REGEX = re.compile(
        r"Purchases \$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)"
    )

    # Pattern for transactions. 3 groups: date, description, amount
    TRANSACTION_REGEX = re.compile(
        r"(?P<date>\d{2}\/\d{2} ){2}(?P<description>.*?)\s+\$(?P<amount>\d{1,3}(?:,\d{3})*(?:\.\d{2})?-?)"
    )

    @classmethod
    def parse(cls, text: str) -> TransactionsObtained:
        from transactions.utils import compute_tx_hash

        result = cls.obtain_transactions(text)
        if result.transactions and result.error is None:
            positive_transactions = [transaction for transaction in result.transactions if transaction.amount >= 0]
            for transaction in positive_transactions:
                transaction.tx_hash = compute_tx_hash(transaction, result.header)
                transaction.source = Source.PNC
            result.transactions = positive_transactions

        #TODO: implement source identification (pnc credit vs debit for example)
        #TODO: implement way of handling refunds vs payments (ex. if description is payment exclude negative otherwise include negative)
        return result
    
    @staticmethod
    def matches(text: str) -> bool:
        return "pnc.com" in text[:500].lower()
    
    @classmethod
    def _obtain_statement_range(cls, text: str) -> str:
        header = cls.STATEMENT_HEADER_REGEX.search(text)
        if not header:
            return "", ""
        starting_date = header.groups()[0]
        dt = datetime.strptime(starting_date, "%m/%d/%y")
        starting_date = dt.strftime("%m/%d/%Y").strip()

        end_date = header.groups()[1]
        dt = datetime.strptime(end_date, "%m/%d/%y")
        end_date = dt.strftime("%m/%d/%Y").strip()

        return starting_date, end_date, header

    @classmethod
    def obtain_transactions(cls, text: str) -> TransactionsObtained:
        result = TransactionsObtained()

        regex_matches = cls.TRANSACTION_REGEX.finditer(text)
        starting_date, _, header = cls._obtain_statement_range(text)
        if starting_date == "":
            result.error = "No starting date found in statement."
            return result
        
        year = starting_date[-4:]
        if year is None:
            result.error = "Issue finding statement year."
            return result
        
        result.header = header
        
        for match in regex_matches:
            transaction_data = match.groupdict()

            mmdd = transaction_data["date"].strip()
            date_string = f"{mmdd}/{year}"

            transaction_date = datetime.strptime(date_string, "%m/%d/%Y").date()

            amount_str = transaction_data["amount"].replace(",", "")
            is_negative = amount_str.endswith("-")
            if is_negative:
                amount_str = amount_str[:-1]  # remove trailing minus
                        
            transaction = TransactionSchema(
                date=transaction_date,
                description=match.group("description").strip(),
                amount=float(amount_str) * (-1 if is_negative else 1),
            )
            result.transactions.append(transaction)
        return result
    
    @classmethod
    def obtain_purchases(cls, text: str) -> float | None:
        match = cls.TOTAL_PURCHASES_REGEX.search(text)
        if not match:
            return None
        purchases_str = match.groups()[0]
        purchases_clean_str = purchases_str.replace(",", "").strip()
        purchases_float = float(purchases_clean_str)
        return purchases_float
    