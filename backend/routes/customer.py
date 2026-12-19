
from fastapi import APIRouter, HTTPException
from database import customers_collection
from models.customer import CustomerCreate, CustomerUpdate
from bson import ObjectId

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.post("/")
def add_customer(customer: CustomerCreate):

    customer_data = customer.model_dump()

    result = customers_collection.insert_one(customer_data)

    return {
        "message": "Customer added successfully",
        "customer_id": str(result.inserted_id)
    }


@router.get("/")
def get_customers():

    customers = list(customers_collection.find())

    for customer in customers:
        customer["_id"] = str(customer["_id"])

    return customers


@router.put("/{customer_id}")
def update_customer(customer_id: str, customer: CustomerUpdate):
    if not ObjectId.is_valid(customer_id):
        raise HTTPException(status_code=400, detail="Invalid Customer ID")

    update_data = customer.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(status_code=400, detail="No data provided")

    result = customers_collection.update_one(
        {"_id": ObjectId(customer_id)},
        {"$set": update_data},
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Customer not found")

    return {"message": "Customer updated successfully"}


@router.get("/search")
def search_customer(keyword: str):
    customers = list(
        customers_collection.find(
            {
                "$or": [
                    {"name": {"$regex": keyword, "$options": "i"}},
                    {"phone": {"$regex": keyword}},
                ]
            }
        )
    )
    for customer in customers:
        customer["_id"] = str(customer["_id"])
    return customers

@router.delete("/{customer_id}")
def delete_customer(customer_id: str):

    if not ObjectId.is_valid(customer_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid Customer ID"
        )

    result = customers_collection.delete_one({
        "_id": ObjectId(customer_id)
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return {
        "message": "Customer deleted successfully"
    }
