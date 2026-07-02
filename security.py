import bcrypt, jwt, os
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv(override=True)
SECRET_KEY=os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
print(f"DEBUG: My SECRET_KEY is: {SECRET_KEY}")

def get_password_hash(password : str):
    pwd_bytes= password.encode('utf-8')
    hash_bytes=bcrypt.hashpw(pwd_bytes, bcrypt.gensalt())
    return hash_bytes.decode('utf-8')

def verify_password(password: str, hashed_password: str):
    pwd_bytes=password.encode('utf-8')
    hash_bytes=hashed_password.encode('utf-8')
    return bcrypt.checkpw(pwd_bytes, hash_bytes)

def token_generator(data: dict):
    payload= data.copy()
    expire= datetime.utcnow()  + timedelta(hours=1)
    payload.update({"exp": expire})
    token= jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return token
