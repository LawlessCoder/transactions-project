from enum import Enum

class Source(str, Enum):
    PNC = "PNC"
    PNC_CREDIT = "PNC credit"
    PNC_DEBIT = "PNC debit"
    FIDELITY_CREDIT = "Fidelity credit"
    BOA_CREDIT = "BOA credit"
    UNKNOWN = "unknown"
