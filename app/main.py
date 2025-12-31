# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from databases import Database 
from sqlalchemy import Table, Column, Integer, String, MetaData
from passlib.context import CryptContext

# 1️⃣ Database connection
DATABASE_URL = "postgresql://postgres:Shaza1621.@localhost:5432/Fastapi"
database = Database(DATABASE_URL) 

# 2️⃣ FastAPI app
app = FastAPI()
#pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 3️⃣ SQLAlchemy table definition
metadata = MetaData()
users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("username", String, nullable=False),
    Column("email", String, nullable=False, unique=True),
    Column("password", String, nullable=False),
)

# 4️⃣ Pydantic models
class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# 5️⃣ Lifespan events
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await database.connect()
    yield
    # Shutdown
    await database.disconnect()

app = FastAPI(lifespan=lifespan)

# 6️⃣ Routes
@app.post("/register")
async def register_user(user: UserRegister):
    print(user.password)
    #hashed_password = pwd_context.hash(user.password)

    # Check if email exists
    query = users.select().where(users.c.email == user.email)
    existing_user = await database.fetch_one(query)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Insert new user
    query = users.insert().values(
        username=user.username, email=user.email, password=user.password
    )
    user_id = await database.execute(query)
    return {"message": "User registered successfully", "user_id": user_id}

@app.post("/login")
async def login_user(user: UserLogin):
    # Fetch user by email
    query = users.select().where(users.c.email == user.email)
    db_user = await database.fetch_one(query)
    
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Verify password
    # if not pwd_context.verify(user.password, db_user["password"]):
    #     raise HTTPException(status_code=401, detail="Invalid email or password")
    
    return {"message": f"Welcome back, {db_user['username']}!"}
