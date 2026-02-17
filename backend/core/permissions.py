from fastapi import HTTPException


def require_role(required_roles):
    def wrapper(user_role: str):
        if user_role not in required_roles:
            raise HTTPException(status_code=403, detail="Unauthorized")
        return True
    return wrapper