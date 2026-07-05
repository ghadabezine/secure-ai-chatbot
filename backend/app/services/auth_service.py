from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
import os
from dotenv import load_dotenv
from app.config import ENV_FILE

load_dotenv(ENV_FILE)

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- Fake users (hashed passwords generated once, see bottom) ---
FAKE_USERS_DB = {
    "employee": {
        "username": "employee",
        "hashed_password": "$2b$12$3psBlMkTm8J4Aj9mQBHPMOEVN8DDDYaQgSdPaKJI1ALHxuwUBcOSe",  # employee123
        "role": "employee",
    },
    "manager": {
        "username": "manager",
        "hashed_password": "$2b$12$.JL7JUoNi3iQJ0qM1w3LNuv5FIinVhfkjDxcyk0AlbvCxH7AfZiCu",  # manager123
        "role": "manager",
    },
}


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def authenticate_user(username: str, password: str):
    user = FAKE_USERS_DB.get(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user


def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None