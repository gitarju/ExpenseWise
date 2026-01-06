from dataclasses import dataclass
from datetime import date

@dataclass
class Transaction:
    id: int
    amount: float
    category: str
    date: date
    description: str
    type: str # 'INCOME' or 'EXPENSE'
