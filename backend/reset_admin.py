from getpass import getpass

from database import customers_collection
from auth import hash_password

email = "rahul@gmail.com"

customer = customers_collection.find_one({"email": email})

if not customer:
    print("Customer not found!")
else:
    new_password = getpass("Enter new admin password: ")
    confirm_password = getpass("Confirm new password: ")

    if len(new_password) < 8:
        print("Password must be at least 8 characters.")
    elif new_password != confirm_password:
        print("Passwords do not match!")
    else:
        customers_collection.update_one(
            {"email": email},
            {
                "$set": {
                    "password": hash_password(new_password),
                    "role": "ADMIN"
                }
            }
        )

        print("Admin password updated successfully!")
