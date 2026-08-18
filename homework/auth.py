from jose import jwt, JWTError
from fastapi import HTTPException, status

SECRET_KEY = "secret-key"
ALGORITHM = "HS256"


def create_token(user_id, username, role):
    data = {
        "user_id": user_id,
        "username": username,
        "role": role
    }

    token = jwt.encode(
        data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def decode_token(token):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token không hợp lệ hoặc đã hết hạn"
        )