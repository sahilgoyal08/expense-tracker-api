from fastapi import APIRouter
from fastapi.security import OAuth2PasswordBearer
from database.database import get_db_connection
from fastapi import HTTPException, status, Depends
import jwt
from security import ALGORITHM, SECRET_KEY
from models.schemas import Information, Transaction
from psycopg2.extras import RealDictCursor

router = APIRouter(tags=["Manage Expense"], prefix="/manage")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
)

def get_current_user(token :str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        return username
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise credentials_exception
    
@router.get("/info", response_model=Information)
def get_information(current_user: str = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    cursor.execute("SELECT * FROM expenses WHERE owner_username= %s", (current_user, ))
    information=cursor.fetchall()
    conn.close()
    return information

@router.post("/trans", response_model=Transaction, status_code=status.HTTP_202_ACCEPTED)
def define_expense(transaction :Transaction, current_user: str = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute(
        "INSERT INTO expenses (amount, transaction_type, description, owner_username) VALUES (%s, %s, %s, %s) RETURNING *",
        (transaction.amount, transaction.transaction_type, transaction.description, current_user) # We inject the bouncer's username here!
    )
    new_transaction = cursor.fetchone()
    conn.commit()
    conn.close()
    return new_transaction

@router.get("/balance")
def get_balance(current_user: str = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute(
        "SELECT transaction_type, amount FROM expenses WHERE owner_username = %s", 
        (current_user,)
    )
    expenses = cursor.fetchall()
    conn.close()
    total_balance = 0.0
    for expense in expenses:
        if expense["transaction_type"]=="withdraw" : 
            total_balance-=float(expense["amount"])
        else:
            total_balance+=float(expense["amount"])
    return {"current balance": total_balance}