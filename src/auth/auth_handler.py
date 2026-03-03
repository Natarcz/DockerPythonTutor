from datetime import datetime, timedelta
import time
from typing import Dict

import jwt
from decouple import config, Config, RepositoryEnv
from fastapi import HTTPException

JWT_SECRET = config("secret")
JWT_ALGORITHM = config("algorithm")

def create_access_token(user_id: str):
    payload = {
        "sub": user_id,
        "type": "access",   # 👈 различаем
        "exp": datetime.utcnow() + timedelta(minutes=15)
    }
    print(payload)
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def create_refresh_token(user_id: str):
    payload = {
        "sub": user_id,
        "type": "refresh",  # 👈 различаем
        "exp": datetime.utcnow() + timedelta(days=7)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def token_response(token: str):
    return {
        "access_token": token
    }

def signJWT(user_id: str) -> Dict[str, str]:
    return token_response(create_access_token(user_id=user_id))

def decodeJWT(token: str) -> dict:
    try:
        decoded_token = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return decoded_token if decoded_token["exp"] >= time.time() else None
    except Exception as e:
        print("JWT decode error:", e)
        return {}

def refresh_access_JWT(token: str):
    try:
        payload = decodeJWT(token)
        print(payload)

        if payload.get("type") != "access":
            raise HTTPException(status_code=403, detail="Not a refresh token")
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=403, detail="Invalid refresh token")

        new_access = signJWT(email)
        print(new_access)
        return new_access

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Refresh token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Invalid refresh token")

def refresh_JWT(token: str):
    try:
        payload = decodeJWT(token)
        print(payload)

        if payload.get("type") != "refresh":
            raise HTTPException(status_code=403, detail="Not a refresh token")
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=403, detail="Invalid refresh token")

        new_access = signJWT(email)
        print(new_access)
        return new_access

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Refresh token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=403, detail="Invalid refresh token")

