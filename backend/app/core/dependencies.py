
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User


# Use HTTPBearer consistently with the login router.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Check whether the request contains an Authorization header.
    if credentials is None:
        raise credentials_exception

    # Decode and validate the JWT.
    payload = decode_access_token(credentials.credentials)

    if payload is None:
        raise credentials_exception

    # Extract the user ID from the token.
    user_id = payload.get("sub")

    if user_id is None:
        raise credentials_exception

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        raise credentials_exception

    # Find the user in the database.
    user = db.query(User).filter(User.id == user_id).first()

    if user is None or not user.is_active or not user.is_verified:
        raise credentials_exception

    return user


def require_roles(*allowed_roles: str):

    def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:

        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "This action requires one of the following roles: "
                    f"{', '.join(allowed_roles)}"
                ),
            )

        return current_user

    return role_checker


# Role-based access dependencies.
require_student = require_roles("student")
require_company = require_roles("company")
require_admin = require_roles("admin")
require_faculty = require_roles("faculty")
require_admin_or_faculty = require_roles("admin", "faculty")
