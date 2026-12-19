
from fastapi import APIRouter, Depends, HTTPException
from audit import log_action
from pymongo.errors import DuplicateKeyError
from bson import ObjectId
from bson.errors import InvalidId
from bson.decimal128 import Decimal128
from datetime import datetime, timedelta, timezone
from models.account import DepositRequest
from models.account import WithdrawalRequest
import secrets

from database import customers_collection, accounts_collection
from models.account import AccountCreate
from database import (
    customers_collection,
    accounts_collection,
    transactions_collection
)
from routes.auth import get_current_admin, get_current_customer

router = APIRouter(
    prefix="/accounts",
    tags=["Bank Accounts"]
)


def get_owned_account(account_number: str, customer: dict):

    customer_id = customer["_id"]

    account = accounts_collection.find_one({
        "account_number": account_number,
        "customer_id": {
            "$in": [
                str(customer_id),
                customer_id
            ]
        }
    })

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Bank account not found"
        )

    return account


@router.post("/create")
def create_account(account: AccountCreate):

    # Step 1: Convert customer ID
    try:
        customer_id = ObjectId(account.customer_id)
    except InvalidId:
        raise HTTPException(400, "Invalid customer ID")

    # Step 2: Find customer
    customer = customers_collection.find_one({
        "_id": customer_id
    })

    if not customer:
        raise HTTPException(404, "Customer not found")

    # Step 3: Generate account number
    account_number = str(
        secrets.randbelow(9000000000) + 1000000000
    )

    # Step 4: Prepare account data
    account_data = {
        "account_number": account_number,
        "customer_id": customer_id,
        "customer_name": customer["name"],
        "account_type": account.account_type,
        "opening_balance": Decimal128(
            str(account.opening_balance)
        ),
        "balance": Decimal128(
            str(account.opening_balance)
        ),
        "status": "ACTIVE",
        "created_at": datetime.now(timezone.utc)
    }

    # Step 5: Insert account
    try:
        result = accounts_collection.insert_one(account_data)

    except DuplicateKeyError:
        raise HTTPException(
            409,
            "Account number conflict. Try again."
        )

    # Step 6: Response
    return {
        "message": "Bank account created successfully",
        "account_id": str(result.inserted_id),
        "account_number": account_number,
        "customer_name": customer["name"],
        "opening_balance": str(account.opening_balance),
        "status": "ACTIVE"
    }

@router.get("/")
def get_all_accounts(
    current_admin: dict = Depends(get_current_admin)
):

    accounts = list(accounts_collection.find())

    result = []

    for account in accounts:
        result.append({
            "account_id": str(account["_id"]),
            "account_number": account["account_number"],
            "customer_name": account["customer_name"],
            "account_type": account["account_type"],
            "balance": str(account["balance"].to_decimal()),
            "status": account["status"]
        })

    return {
        "total_accounts": len(result),
        "accounts": result
    }

@router.get("/{account_number}")
def get_account_by_number(
    account_number: str,
    current_customer: dict = Depends(get_current_customer)
):

    account = get_owned_account(account_number, current_customer)

    return {
        "account_id": str(account["_id"]),
        "account_number": account["account_number"],
        "customer_name": account["customer_name"],
        "account_type": account["account_type"],
        "balance": str(account["balance"].to_decimal()),
        "status": account["status"]
    }


@router.get("/balance/{account_number}")
def get_balance(
    account_number: str,
    current_customer: dict = Depends(get_current_customer)
):
    account = get_owned_account(
        account_number,
        current_customer
    )

    return {
        "account_number": account["account_number"],
        "customer_name": account["customer_name"],
        "balance": str(account["balance"].to_decimal())
    }


from pymongo import ReturnDocument
from bson.decimal128 import Decimal128


@router.post("/deposit/{account_number}")
def deposit_money(
    account_number: str,
    deposit: DepositRequest,
    current_customer: dict = Depends(get_current_customer)
):

    # 1. Find owned bank account
    account = get_owned_account(
        account_number,
        current_customer
    )

    if account["status"] != "ACTIVE":
        raise HTTPException(
            status_code=404,
            detail="Active bank account not found"
        )

    # 2. Convert deposit amount
    deposit_amount = Decimal128(str(deposit.amount))

    # 3. Update balance atomically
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
            status_code=404,
            detail="Account is no longer active"
        )

    transactions_collection.insert_one({
        "account_number": updated_account["account_number"],
        "customer_id": updated_account["customer_id"],
        "customer_name": updated_account["customer_name"],
        "transaction_type": "DEPOSIT",
        "amount": Decimal128(str(deposit.amount)),
        "balance_after": updated_account["balance"],
        "created_at": datetime.now(timezone.utc)
    })

    log_action(
        user_id=str(current_customer["_id"]),
        role=current_customer.get("role", "CUSTOMER"),
        action="DEPOSIT",
        description=f"Money deposited successfully. Amount: {deposit.amount}"
    )

    # 4. Return updated balance
    return {
        "message": "Money deposited successfully",
        "account_number": updated_account["account_number"],
        "customer_name": updated_account["customer_name"],
        "deposit_amount": str(deposit.amount),
        "new_balance": str(
            updated_account["balance"].to_decimal()
        )
    }

@router.post("/withdraw")
def withdraw_money(
    withdrawal: WithdrawalRequest,
    current_customer: dict = Depends(get_current_customer)
):

    # 1. Verify account ownership
    account = get_owned_account(
        withdrawal.account_number,
        current_customer
    )

    withdrawal_amount = Decimal128(
        str(withdrawal.amount)
    )

    # 2. Update balance only if sufficient
    updated_account = accounts_collection.find_one_and_update(
        {
            "_id": account["_id"],
            "status": "ACTIVE",
            "balance": {"$gte": withdrawal_amount}
        },
        {
            "$inc": {
                "balance": Decimal128(
                    str(-withdrawal.amount)
                )
            }
        },
        return_document=ReturnDocument.AFTER
    )

    if not updated_account:
        raise HTTPException(
            status_code=400,
            detail="Insufficient balance or account inactive"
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

    return {
        "message": "Money withdrawn successfully",
        "account_number": updated_account["account_number"],
        "withdrawal_amount": str(withdrawal.amount),
        "remaining_balance": str(
            updated_account["balance"].to_decimal()
        )
    }

@router.get("/transactions/{account_number}")
def get_transaction_history(
    account_number: str,
    current_customer: dict = Depends(get_current_customer)
):
    get_owned_account(account_number, current_customer)

    transactions = list(
        transactions_collection.find({
            "account_number": account_number
        }).sort("created_at", -1)
    )

    result = []

    for transaction in transactions:
        result.append({
            "transaction_id": str(transaction["_id"]),
            "account_number": transaction["account_number"],
            "customer_name": transaction["customer_name"],
            "transaction_type": transaction["transaction_type"],
            "amount": str(transaction["amount"].to_decimal()),
            "balance_after": str(
                transaction["balance_after"].to_decimal()
            ),
            "created_at": transaction["created_at"].isoformat()
        })

    return {
        "account_number": account_number,
        "total_transactions": len(result),
        "transactions": result
    }

@router.get("/statement/{account_number}")
def get_account_statement(
    account_number: str,
    start_date: str,
    end_date: str,
    current_customer: dict = Depends(get_current_customer)
):
    account = get_owned_account(account_number, current_customer)

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        if start > end:
            raise HTTPException(
                status_code=400,
                detail="Start date cannot be greater than end date"
            )

        start = start.replace(tzinfo=timezone.utc)
        end = (end + timedelta(days=1)).replace(
            tzinfo=timezone.utc
        )

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Date format must be YYYY-MM-DD"
        )

    transactions = list(
        transactions_collection.find({
            "account_number": account_number,
            "created_at": {
                "$gte": start,
                "$lt": end
            }
        }).sort("created_at", 1)
    )

    total_credit = 0
    total_debit = 0
    statement = []

    for transaction in transactions:
        amount = float(
            transaction["amount"].to_decimal()
            if isinstance(transaction["amount"], Decimal128)
            else transaction["amount"]
        )

        if transaction["transaction_type"] == "DEPOSIT":
            total_credit += amount
        elif transaction["transaction_type"] == "WITHDRAWAL":
            total_debit += amount

        statement.append({
            "transaction_id": str(transaction["_id"]),
            "transaction_type": transaction["transaction_type"],
            "amount": amount,
            "balance_after": str(transaction["balance_after"]),
            "transaction_date": transaction["created_at"].isoformat()
        })

    return {
        "account_number": account_number,
        "customer_name": account["customer_name"],
        "start_date": start_date,
        "end_date": end_date,
        "total_transactions": len(statement),
        "total_credit": round(total_credit, 2),
        "total_debit": round(total_debit, 2),
        "net_movement": round(total_credit - total_debit, 2),
        "transactions": statement
    }
