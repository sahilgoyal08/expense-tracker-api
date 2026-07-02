import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
DATABASE = os.getenv("DATABASE_URL")

def get_db_connection():
    conn = psycopg2.connect(DATABASE)
    return conn

def setup_database():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id SERIAL PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        hash_password TEXT NOT NULL
    )               
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses(
        id SERIAL PRIMARY KEY,
        transaction_type TEXT NOT NULL CHECK (transaction_type IN ('deposit', 'withdraw')),
        description TEXT NOT NULL,
        amount DECIMAL(10, 2) NOT NULL,
        owner_username TEXT NOT NULL REFERENCES users(username)
    )
    """)
    conn.commit()
    conn.close()