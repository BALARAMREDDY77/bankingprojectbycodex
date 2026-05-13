from collections.abc import Callable
from functools import wraps

from app.exceptions.base import AuthorizationError
from app.modules.auth.enums import UserRole
from app.modules.auth.schemas.auth import UserPrincipal


def ensure_role(user: UserPrincipal, *roles: UserRole) -> None:
    if user.role not in roles:
        raise AuthorizationError("Insufficient permissions")


def rbac_required(*roles: UserRole) -> Callable:
    """Decorator for service-layer methods that receive current_user as a keyword argument."""

    def decorator(function: Callable) -> Callable:
        @wraps(function)
        async def wrapper(*args, **kwargs):
            current_user = kwargs.get("current_user")
            if not isinstance(current_user, UserPrincipal):
                raise AuthorizationError("Authenticated user context is required")
            ensure_role(current_user, *roles)
            return await function(*args, **kwargs)

        return wrapper

    return decorator
