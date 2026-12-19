
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.admin import router as admin_router
from routes.auth import router as auth_router
from routes.customer import router as customer_router
from routes.account import router as account_router

app = FastAPI(
    title="Banking Management System",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Customer API
app.include_router(customer_router)

# Register Account API
app.include_router(account_router)

# Register Authentication API
app.include_router(auth_router)

# Register Admin API
app.include_router(admin_router)


@app.get("/")
def home():
    return {
        "message": "Banking Management API is running"
    }
