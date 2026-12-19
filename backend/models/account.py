
from pydantic import BaseModel, Field
from typing import Literal
from decimal import Decimal


class AccountCreate(BaseModel):
    customer_id: str
    account_type: Literal["SAVINGS"] = "SAVINGS"
    opening_balance: Decimal = Field(
        ge=0,
        le=1000000000
    )


class AccountResponse(BaseModel):
    message: str
    account_id: str
    account_number: str
    customer_name: str
    opening_balance: Decimal
    status: str

class DepositRequest(BaseModel):
    account_number: str
    amount: Decimal = Field(
        gt=0,
        le=1000000000
    )

class WithdrawalRequest(BaseModel):
    account_number: str
    amount: Decimal = Field(
        gt=0,
        le=1000000000
    )
