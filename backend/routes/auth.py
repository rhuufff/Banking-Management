
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from bson import ObjectId
import jwt
from pydantic import BaseModel, Field
from datetime import datetime, timezone

from database import customers_collection
from audit import log_action
from auth import (
    ALGORITHM,
    SECRET_KEY,
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


# Registration request
class RegisterRequest(BaseModel):
    name: str
    email: str
    phone: str
    address: str
    password: str = Field(min_length=8)


# Login request
class LoginRequest(BaseModel):
    email: str
    password: str


# REGISTER API
@router.post("/register")
def register_customer(data: RegisterRequest):

    existing_customer = customers_collection.find_one({
        "email": data.email
    })

    if existing_customer:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    customer_data = {
        "name": data.name,
        "email": data.email,
        "phone": data.phone,
        "address": data.address,
        "password": hash_password(data.password),
        "role": "CUSTOMER",
        "created_at": datetime.now(timezone.utc)
    }

    result = customers_collection.insert_one(customer_data)

    return {
        "message": "Customer registered successfully",
        "customer_id": str(result.inserted_id)
    }


# LOGIN API
@router.post("/login")
def login_customer(data: LoginRequest):

    customer = customers_collection.find_one({
        "email": data.email
    })

    if not customer:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
        data.password,
        customer["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    role = customer.get("role", "CUSTOMER")
    token = create_access_token(
        str(customer["_id"]),
        role
    )

    log_action(
        user_id=str(customer["_id"]),
        role=role,
        action="LOGIN",
        description="User logged in successfully"
    )

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer"
    }


security = HTTPBearer()


def get_current_customer(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        customer_id = payload.get("sub")

        if not customer_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        if not ObjectId.is_valid(customer_id):
            raise HTTPException(
                status_code=401,
                detail="Invalid customer ID"
            )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    customer = customers_collection.find_one({
        "_id": ObjectId(customer_id)
    })

    if not customer:
        raise HTTPException(
            status_code=401,
            detail="Customer not found"
        )

    return customer


# Check customer role
def require_role(required_role: str):

    def role_checker(
        current_customer: dict = Depends(get_current_customer)
    ):
        actual_role = current_customer.get(
            "role", "CUSTOMER"
        )

        if actual_role != required_role:
            raise HTTPException(
                status_code=403,
                detail="You don't have permission to access this resource"
            )

        return current_customer

    return role_checker


def get_current_admin(
    current_customer: dict = Depends(get_current_customer)
):
    if current_customer.get("role") != "ADMIN":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_customer


# PROTECTED PROFILE API
@router.get("/me")
def get_my_profile(
    current_customer: dict = Depends(get_current_customer)
):
    return {
        "customer_id": str(current_customer["_id"]),
        "name": current_customer["name"],
        "email": current_customer["email"],
        "phone": current_customer["phone"],
        "address": current_customer["address"]
    }
