import re
from datetime import datetime
from typing import List

from transactions.processors.base_parser import BaseParser
from transactions.schemas import TransactionSchema
from transactions.utils import Source

class PNCParser(BaseParser):
    BANK_NAME = "pnc"

    # Pattern to extract the statement period from page 1
    STATEMENT_HEADER_REGEX = re.compile(
        r"Account number ending in...\d{4}\nStatement period: (\d{2}\/\d{2}\/\d{2}) - (\d{2}\/\d{2}\/\d{2})\n"
    )

    TOTAL_PURCHASES_REGEX = re.compile(
        r"Purchases \$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)"
    )

    # Pattern for transactions. 3 groups: date, description, amount
    TRANSACTION_REGEX = re.compile(
        r"(?P<date>\d{2}\/\d{2} ){2}(?P<description>.*?)\s+\$(?P<amount>\d{1,3}(?:,\d{3})*(?:\.\d{2})?-?)"
    )

    # Map short months to full names
    MONTH_MAP = {
        "jan": "january", "feb": "february", "mar": "march", "apr": "april", "may": "may",
        "jun": "june", "jul": "july", "aug": "august", "sep": "september", "oct": "october",
        "nov": "november", "dec": "december"
    }    

    @classmethod
    def parse(cls, text: str, source: Source = None) -> List[TransactionSchema]:
        transactions = cls.obtain_transactions(text)
        if transactions:
            positive_transactions = [transaction for transaction in transactions if transaction.amount >= 0]
            for transaction in positive_transactions:
                transaction.source = Source.PNC
            transactions = positive_transactions

        #TODO: implement source identification (pnc credit vs debit for example)
        #TODO: implement way of handling refunds vs payments (ex. if description is payment exclude negative otherwise include negative)
        return transactions
    
    @staticmethod
    def matches(text: str) -> bool:
        return "pnc.com" in text[:500].lower()
    
    @classmethod
    def _obtain_statement_range(cls, text: str) -> str:
        match = cls.STATEMENT_HEADER_REGEX.search(text)
        if not match:
            return "", ""
        starting_date = match.groups()[0]
        dt = datetime.strptime(starting_date, "%m/%d/%y")
        starting_date = dt.strftime("%m/%d/%Y").strip()

        end_date = match.groups()[1]
        dt = datetime.strptime(end_date, "%m/%d/%y")
        end_date = dt.strftime("%m/%d/%Y").strip()

        return starting_date, end_date

    @classmethod
    def obtain_transactions(cls, text: str) -> List[TransactionSchema] | None:
        transactions = []

        matches = cls.TRANSACTION_REGEX.finditer(text)
        for match in matches:
            transaction_data = match.groupdict()

            mmdd = transaction_data["date"].strip()
            starting_date, _ = cls._obtain_statement_range(text)
            year = starting_date[-4:]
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
            transactions.append(transaction)
        return transactions
    
    @classmethod
    def obtain_purchases(cls, text: str) -> float | None:
        match = cls.TOTAL_PURCHASES_REGEX.search(text)
        if not match:
            return None
        purchases_str = match.groups()[0]
        purchases_clean_str = purchases_str.replace(",", "").strip()
        purchases_float = float(purchases_clean_str)
        return purchases_float
    