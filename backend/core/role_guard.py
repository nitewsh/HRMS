from fastapi import Header, HTTPException


def require_roles(allowed_roles: list):
    def role_checker(user_role: str = Header(...)):
        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied for role: {user_role}"
            )
        return user_role
    return role_checker