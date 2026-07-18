from jose import jwt
from datetime import datetime,timedelta
from fastapi import HTTPException,Header
ACCESS_TOKEN_EXPIRE_MINUTES = 30.0
SECRET_KEY = "mySecretKey"
ALGORITHM = 'HS256'


def create_jwt(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode['to_expire']=expire.timestamp()
    token = jwt.encode(to_encode,SECRET_KEY, ALGORITHM)
    return token



async def authorize_jwt(authorization:str | None = Header(default=None)):
    if( authorization is None):
        raise HTTPException(status_code=401, detail="Authorization header is missing")
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid auth scheme")
        payload = jwt.decode(
            token,
            SECRET_KEY,
            ALGORITHM
        )
        return {
            "id": payload.get("id"),
            "name": payload.get("name"),
            "role": payload.get("role"),
            "payload":payload
        }
        
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


