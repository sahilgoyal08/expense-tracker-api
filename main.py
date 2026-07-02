from fastapi import FastAPI
from database.database import setup_database
from routers import expense, auth

app = FastAPI()
setup_database()
app.include_router(auth.router)
app.include_router(expense.router)

@app.get("/")
def root():
    return "The API is online"