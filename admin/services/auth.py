from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.user import User
from core.security import verify_password, create_access_token
from admin.repositories.user import UserRepository
from admin.services.user import UserService
from ..exceptions import InvalidCredentialsError


class AuthService:
    """Service layer for authentication operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.user_service = UserService(db)

    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        user = await self.user_repo.get_by_email(email)

        if not user:
            raise InvalidCredentialsError("Invalid email or password")

        if not user.is_active:
            raise InvalidCredentialsError("User account is inactive")

        if not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Invalid email or password")

        # Update last login
        await self.user_service.update_last_login(user.id)

        return user

    async def create_access_token_for_user(self, user: User) -> str:
        """Create access token for authenticated user."""
        return create_access_token(subject=user.id)

    async def login(self, email: str, password: str) -> dict:
        """Login user and return token and user info."""
        user = await self.authenticate_user(email, password)
        token = await self.create_access_token_for_user(user)

        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "is_superuser": user.is_superuser
            }
        }

    async def get_current_user(self, user_id: int) -> Optional[User]:
        """Get current user by ID from token."""
        user = await self.user_repo.get(user_id)

        if not user or not user.is_active:
            return None

        return user