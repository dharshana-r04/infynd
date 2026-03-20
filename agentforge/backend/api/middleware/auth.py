from fastapi import Header, HTTPException


def require_auth(authorization: str | None = Header(default=None)) -> str:
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")
    return authorization
