from pydantic import BaseModel

class UserResponse(BaseModel):
    id: int
    username: str

class UserCreate(BaseModel):
    username: str
    password: str

# What the user SENDS us when creating a new expense
class Transaction(BaseModel):
    description: str
    transaction_type: str
    amount: float
    # owner_username is removed because our JWT token provides it securely!

# What the user SEES when they fetch their expenses
class Information(BaseModel):
    id: int
    description: str
    transaction_type: str # Notice I mapped this to your actual DB column name
    amount: float
    owner_username: str

class Token(BaseModel):
    access_token: str
    token_type: str # Fixed from access_type