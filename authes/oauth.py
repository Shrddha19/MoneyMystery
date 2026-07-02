from jose import jwt
from jose import JWTError
from fastapi import Cookie,HTTPException
from authes.auth import SECRET_KEY,ALGORITHM

def verify(tokens:str=Cookie(None)):
    try:
        payload=jwt.decode(tokens,SECRET_KEY,algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=404,detail="Unauthorized")
    
    