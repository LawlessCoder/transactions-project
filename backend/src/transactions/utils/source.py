from enum import Enum

class Source(str, Enum):
    PNC = "PNC"
    PNC_CREDIT = "PNC credit"
    PNC_DEBIT = "PNC debit"
    FIDELITY = "Fidelity"
    FIDELITY_CREDIT = "Fidelity credit"
    BOA = "Bank of America"
    BOA_CREDIT = "BOA credit"
    UNKNOWN = "unknown"
