
import os
import certifi
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")

client = MongoClient(
    MONGO_URL,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=5000
)

db = client["BankingDB"]

customers_collection = db["customers"]
accounts_collection = db["accounts"]
transactions_collection = db["transactions"]
audit_logs_collection = db["audit_logs"]

def test_connection():
    try:
        client.admin.command("ping")
        print("MongoDB Connected Successfully!")
    except Exception as e:
        print("MongoDB Connection Failed:", e)
accounts_collection.create_index(
    "account_number",
    unique=True
)