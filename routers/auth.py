from security import verify_password, get_password_hash, token_generator
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, HTTPException, status, Depends
from database.database import get_db_connection
from models.schemas import UserCreate, UserResponse, Token
from psycopg2.extras import RealDictCursor
from psycopg2.errors import UniqueViolation

router = APIRouter(tags=["Authentication"])

@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def getting_credentials(user : UserCreate):
    hashed_password = get_password_hash(user.password)
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try: 
        cursor.execute(
            "INSERT INTO users (username, hash_password) VALUES (%s, %s) RETURNING id, username",
                (user.username, hashed_password)
            )
        new_user = cursor.fetchone()
        conn.commit()
        return new_user
    except UniqueViolation: 
        conn.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="That username is already taken."
        )
    finally: 
        conn.close()

@router.post("/login", response_model=Token)
def verifying_credentials(form_data: OAuth2PasswordRequestForm =  Depends()):
    conn  = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    cursor.execute("SELECT * FROM  users WHERE username = %s", (form_data.username,))
    user = cursor.fetchone()
    conn.close()
    if not user or not verify_password(form_data.password, user["hash_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    else:
        token_str = token_generator(data = {"sub": user["username"]})
    return {"access_token": token_str, "token_type": "bearer"}
