from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from bson.decimal128 import Decimal128
from decimal import Decimal
from datetime import datetime, timezone
from pymongo import ReturnDocument

from database import (
    customers_collection,
    accounts_collection,
    transactions_collection
)
from models.account import DepositRequest
from routes.auth import get_current_admin
from auth import hash_password
from audit import log_action

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


class AdminWithdrawalRequest(BaseModel):
    account_number: str
    amount: Decimal = Field(
        gt=0,
        le=1000000000
    )


class CreateCustomerRequest(BaseModel):
    name: str = Field(min_length=2)
    email: str
    phone: str = Field(min_length=10, max_length=10)
    address: str
    password: str = Field(min_length=8)


@router.post("/customers", status_code=201)
def create_customer(
    data: CreateCustomerRequest,
    admin: dict = Depends(get_current_admin)
):
    email = data.email.strip().lower()

    existing_customer = customers_collection.find_one({
        "email": email
    })

    if existing_customer:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    customer_data = {
        "name": data.name.strip(),
        "email": email,
        "phone": data.phone,
        "address": data.address.strip(),
        "password": hash_password(data.password),
        "role": "CUSTOMER",
        "created_at": datetime.now(timezone.utc)
    }

    result = customers_collection.insert_one(customer_data)

    log_action(
        user_id=str(admin["_id"]),
        role="ADMIN",
        action="CREATE_CUSTOMER",
        description=f"Admin created customer: {email}"
    )

    return {
        "message": "Customer created successfully",
        "customer_id": str(result.inserted_id),
        "name": customer_data["name"],
        "email": email,
        "role": "CUSTOMER"
    }


@router.get("/customers")
def get_all_customers(
    admin: dict = Depends(get_current_admin)
):
    customers = list(
        customers_collection.find(
            {},
            {"password": 0}
        )
    )

    for customer in customers:
        customer["_id"] = str(customer["_id"])

    return customers


@router.get("/accounts")
def get_all_accounts(
    admin: dict = Depends(get_current_admin)
):
    accounts = list(accounts_collection.find())

    for account in accounts:
        account["_id"] = str(account["_id"])
        account["customer_id"] = str(account["customer_id"])

        for field in ("opening_balance", "balance"):
            value = account.get(field)
            if isinstance(value, Decimal128):
                account[field] = str(value.to_decimal())

    return accounts


@router.post("/deposit/{account_number}")
def admin_deposit_money(
    account_number: str,
    deposit: DepositRequest,
    admin: dict = Depends(get_current_admin)
):
    account = accounts_collection.find_one({
        "account_number": account_number
    })

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Bank account not found"
        )

    if account.get("status") != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Bank account is not active"
        )

    deposit_amount = Decimal128(str(deposit.amount))

    updated_account = accounts_collection.find_one_and_update(
        {
            "_id": account["_id"],
            "status": "ACTIVE"
        },
        {
            "$inc": {
                "balance": deposit_amount
            }
        },
        return_document=ReturnDocument.AFTER
    )

    if not updated_account:
        raise HTTPException(
            status_code=400,
            detail="Account update failed"
        )

    transactions_collection.insert_one({
        "account_number": updated_account["account_number"],
        "customer_id": updated_account["customer_id"],
        "customer_name": updated_account["customer_name"],
        "transaction_type": "DEPOSIT",
        "amount": deposit_amount,
        "balance_after": updated_account["balance"],
        "created_at": datetime.now(timezone.utc)
    })

    log_action(
        user_id=str(admin["_id"]),
        role="ADMIN",
        action="ADMIN_DEPOSIT",
        description=(
            f"Admin deposited {deposit.amount} "
            f"into account {account_number}"
        )
    )

    return {
        "message": "Admin deposit successful",
        "account_number": updated_account["account_number"],
        "customer_name": updated_account["customer_name"],
        "deposit_amount": str(deposit.amount),
        "new_balance": str(
            updated_account["balance"].to_decimal()
        )
    }


@router.post("/withdraw")
def admin_withdraw_money(
    data: AdminWithdrawalRequest,
    admin: dict = Depends(get_current_admin)
):
    account = accounts_collection.find_one({
        "account_number": data.account_number
    })

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Bank account not found"
        )

    if account.get("status") != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Bank account is not active"
        )

    withdrawal_amount = Decimal128(str(data.amount))

    updated_account = accounts_collection.find_one_and_update(
        {
            "_id": account["_id"],
            "status": "ACTIVE",
            "balance": {"$gte": withdrawal_amount}
        },
        {
            "$inc": {
                "balance": Decimal128(str(-data.amount))
            }
        },
        return_document=ReturnDocument.AFTER
    )

    if not updated_account:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance or account update failed"
        )

    transactions_collection.insert_one({
        "account_number": updated_account["account_number"],
        "customer_id": updated_account["customer_id"],
        "customer_name": updated_account["customer_name"],
        "transaction_type": "WITHDRAWAL",
        "amount": withdrawal_amount,
        "balance_after": updated_account["balance"],
        "created_at": datetime.now(timezone.utc)
    })

    log_action(
        user_id=str(admin["_id"]),
        role="ADMIN",
        action="ADMIN_WITHDRAWAL",
        description=(
            f"Admin withdrew {data.amount} "
            f"from account {data.account_number}"
        )
    )

    return {
        "message": "Withdrawal successful",
        "account_number": updated_account["account_number"],
        "customer_name": updated_account["customer_name"],
        "withdrawal_amount": str(data.amount),
        "new_balance": str(
            updated_account["balance"].to_decimal()
        )
    }


@router.get("/transactions")
def get_all_transactions(
    admin: dict = Depends(get_current_admin)
):
    transactions = list(
        transactions_collection.find().sort(
            "created_at", -1
        )
    )

    for transaction in transactions:
        transaction["_id"] = str(transaction["_id"])

        if "customer_id" in transaction:
            transaction["customer_id"] = str(
                transaction["customer_id"]
            )

        for field in ("amount", "balance_after"):
            value = transaction.get(field)

            if isinstance(value, Decimal128):
                transaction[field] = str(
                    value.to_decimal()
                )

        if transaction.get("created_at"):
            transaction["created_at"] = (
                transaction["created_at"].isoformat()
            )

    return transactions


@router.get("/dashboard/stats")
def get_dashboard_stats(
    admin: dict = Depends(get_current_admin)
):
    total_customers = customers_collection.count_documents({})
    total_accounts = accounts_collection.count_documents({})

    accounts = accounts_collection.find({}, {"balance": 1})
    total_balance = Decimal("0")

    for account in accounts:
        balance = account.get("balance", 0)

        if isinstance(balance, Decimal128):
            balance = balance.to_decimal()
        else:
            balance = Decimal(str(balance))

        total_balance += balance

    transactions = transactions_collection.find(
        {},
        {"amount": 1, "transaction_type": 1}
    )

    total_deposits = Decimal("0")
    total_withdrawals = Decimal("0")
    total_transactions = 0
    deposit_count = 0
    withdrawal_count = 0

    for transaction in transactions:
        total_transactions += 1
        amount = transaction.get("amount", 0)

        if isinstance(amount, Decimal128):
            amount = amount.to_decimal()
        else:
            amount = Decimal(str(amount))

        transaction_type = transaction.get("transaction_type")

        if transaction_type == "DEPOSIT":
            total_deposits += amount
            deposit_count += 1
        elif transaction_type == "WITHDRAWAL":
            total_withdrawals += amount
            withdrawal_count += 1

    return {
        "total_customers": total_customers,
        "total_accounts": total_accounts,
        "total_balance": str(total_balance),
        "total_deposits": str(total_deposits),
        "total_withdrawals": str(total_withdrawals),
        "total_transactions": total_transactions,
        "deposit_count": deposit_count,
        "withdrawal_count": withdrawal_count
    }
