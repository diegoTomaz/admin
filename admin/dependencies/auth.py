from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_async_session
from core.models.user import User
from core.settings import settings
from admin.services.auth import AuthService
from admin.services.permission import UserRoleService


security = HTTPBearer(auto_error=False)


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_async_session)
) -> Optional[User]:
    """Get current user from JWT token."""

    # Check for token in Authorization header
    token = None
    if credentials:
        token = credentials.credentials

    # If no token in header, check for token in cookies (for web interface)
    if not token and hasattr(request, 'cookies'):
        token = request.cookies.get("access_token")

    if not token:
        return None

    try:
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
    except JWTError:
        return None

    auth_service = AuthService(db)
    user = await auth_service.get_current_user(int(user_id))
    return user


async def get_current_active_user(
    current_user: Optional[User] = Depends(get_current_user)
) -> User:
    """Get current active user, raise exception if not authenticated."""
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


async def get_current_superuser(
    current_user: User = Depends(get_current_active_user)
) -> User:
    """Get current superuser, raise exception if not superuser."""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user


def require_permission(permission_codename: str):
    """Dependency factory for requiring specific permissions."""

    async def permission_checker(
        current_user: User = Depends(get_current_active_user),
        db: AsyncSession = Depends(get_async_session)
    ) -> User:
        # Superusers have all permissions
        if current_user.is_superuser:
            return current_user

        # Check if user has the required permission
        user_role_service = UserRoleService(db)
        has_permission = await user_role_service.user_has_permission(
            current_user.id, permission_codename
        )

        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{permission_codename}' required"
            )

        return current_user

    return permission_checker


def require_role(role_name: str):
    """Dependency factory for requiring specific roles."""

    async def role_checker(
        current_user: User = Depends(get_current_active_user),
        db: AsyncSession = Depends(get_async_session)
    ) -> User:
        # Superusers have all roles
        if current_user.is_superuser:
            return current_user

        # Check if user has the required role
        user_role_service = UserRoleService(db)
        has_role = await user_role_service.user_has_role(
            current_user.id, role_name
        )

        if not has_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{role_name}' required"
            )

        return current_user

    return role_checker


# Common permission dependencies
require_admin_read = require_permission("admin.read")
require_admin_write = require_permission("admin.write")
require_users_read = require_permission("users.read")
require_users_write = require_permission("users.write")
require_users_delete = require_permission("users.delete")
require_permissions_read = require_permission("permissions.read")
require_permissions_write = require_permission("permissions.write")