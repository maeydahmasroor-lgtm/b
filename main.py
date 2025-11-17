from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List

app = FastAPI()

# In-memory "database"
users = [
    {"name": "alice", "pin": "1111", "balance": 5000},
    {"name": "bob", "pin": "2222", "balance": 3000},
    {"name": "charlie", "pin": "3333", "balance": 10000},
    {"name": "david", "pin": "4444", "balance": 1500},
]

# Pydantic models for request bodies
class User(BaseModel):
    name: str
    pin: str
    balance: float

class AuthenticateRequest(BaseModel):
    name: str
    pin: str

class TransferRequest(BaseModel):
    sender_name: str
    sender_pin: str
    receiver_name: str
    amount: float

@app.post("/add_user")
def add_user(user: User):
    """Adds a new user to the system."""
    for existing_user in users:
        if existing_user["name"] == user.name:
            raise HTTPException(status_code=400, detail="User with this name already exists.")
    
    users.append(user.dict())
    return {"message": "User added successfully", "user": user.name}

@app.post("/authenticate")
def authenticate(req: AuthenticateRequest):
    """Authenticates a user."""
    for user in users:
        if user["name"] == req.name and user["pin"] == req.pin:
            return {"message": "Authentication successful"}
    
    raise HTTPException(status_code=401, detail="Invalid name or pin")

@app.post("/transfer")
def transfer(req: TransferRequest):
    """Transfers money from one user to another."""
    sender = None
    receiver = None

    # Find sender and receiver
    for user in users:
        if user["name"] == req.sender_name:
            sender = user
        if user["name"] == req.receiver_name:
            receiver = user

    # Check if users exist
    if not sender:
        raise HTTPException(status_code=404, detail="Sender not found.")
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver not found.")

    # Authenticate sender
    if sender["pin"] != req.sender_pin:
        raise HTTPException(status_code=401, detail="Invalid pin for sender.")

    # Check for sufficient balance
    if sender["balance"] < req.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance.")
    
    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="Transfer amount must be positive.")

    # Perform the transfer
    sender["balance"] -= req.amount
    receiver["balance"] += req.amount

    return {
        "message": "Transfer successful",
        "sender_new_balance": sender["balance"],
        "receiver_new_balance": receiver["balance"]
    }

@app.get("/users")
def get_users():
    """Returns all users (for debugging purposes)."""
    return users
