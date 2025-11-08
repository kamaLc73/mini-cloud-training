"""
Module d'authentification pour Mini Cloud Training
Support JWT avec utilisateurs en mémoire (à migrer vers DB en production)
"""

import os
import jwt
from datetime import datetime, timedelta
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional

security = HTTPBearer()

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

# Base de données simple en mémoire
# TODO: Migrer vers PostgreSQL avec bcrypt pour production
USERS_DB = {
    "admin": {
        "password": "admin123",  # À hasher avec bcrypt
        "role": "admin",
        "email": "admin@minicloud.local"
    },
    "user": {
        "password": "user123",
        "role": "user",
        "email": "user@minicloud.local"
    }
}

def create_access_token(username: str) -> str:
    """Crée un token JWT pour l'utilisateur"""
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    payload = {
        "sub": username,
        "exp": expire,
        "iat": datetime.utcnow(),
        "role": USERS_DB[username]["role"]
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Vérifie et décode le token JWT"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        
        if username is None or username not in USERS_DB:
            raise HTTPException(status_code=401, detail="Token invalide")
        
        return {
            "username": username,
            "role": payload.get("role", "user")
        }
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expiré")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token invalide")

def authenticate_user(username: str, password: str) -> Optional[dict]:
    """Authentifie un utilisateur"""
    user = USERS_DB.get(username)
    if user and user["password"] == password:
        return user
    return None

def require_admin(user: dict = Depends(verify_token)) -> dict:
    """Middleware pour vérifier les droits admin"""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Accès réservé aux administrateurs")
    return user