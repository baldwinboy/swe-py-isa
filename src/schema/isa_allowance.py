import datetime as dt
import enum
from decimal import Decimal
from typing import List

from pydantic import BaseModel, Field


class AccountType(enum.Enum):
    ISA = enum.auto()
    Flexible_ISA = enum.auto()
    Lifetime_ISA = enum.auto()


class Transaction(BaseModel):
    transaction_date: dt.date
    amount: Decimal


class Client(BaseModel):
    id: int
    accounts: List["Account"] = Field(default_factory=list)
    aps_transfers: List[Transaction] = Field(default_factory=list)


class Account(BaseModel):
    id: int
    account_type: AccountType
    transactions: List[Transaction] = Field(default_factory=list)
