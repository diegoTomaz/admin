from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.user import User
from core.security import get_password_hash
from admin.repositories.user import UserRepository
from admin.schemas.user import UserCreate, UserUpdate, UserList
from ..exceptions import UserNotFoundError, EmailAlreadyExistsError


class UserService:
    """Service layer for user operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)

    async def get_user(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        user = await self.user_repo.get(user_id)
        if not user:
            raise UserNotFoundError(f"User with ID {user_id} not found")
        return user

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return await self.user_repo.get_by_email(email)

    async def get_users(
        self,
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None,
        is_active: Optional[bool] = None,
        is_superuser: Optional[bool] = None
    ) -> List[User]:
        """Get users with optional filters."""
        if search:
            return await self.user_repo.search_users(
                query=search,
                skip=skip,
                limit=limit,
                include_inactive=is_active is False
            )

        filters = {}
        if is_active is not None:
            filters["is_active"] = is_active
        if is_superuser is not None:
            filters["is_superuser"] = is_superuser

        return await self.user_repo.get_multi(skip=skip, limit=limit, **filters)

    async def get_users_with_roles(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get users with their roles loaded."""
        return await self.user_repo.get_all_with_roles(skip=skip, limit=limit)

    async def create_user(self, user_create: UserCreate) -> User:
        """Create a new user."""
        # Check if email already exists
        if await self.user_repo.email_exists(user_create.email):
            raise EmailAlreadyExistsError(f"Email {user_create.email} already exists")

        # Hash password
        user_data = user_create.dict()
        user_data["hashed_password"] = get_password_hash(user_data.pop("password"))

        return await self.user_repo.create(user_data)

    async def update_user(self, user_id: int, user_update: UserUpdate) -> User:
        """Update user."""
        user = await self.get_user(user_id)

        # Check email uniqueness if email is being updated
        if user_update.email and user_update.email != user.email:
            if await self.user_repo.email_exists(user_update.email, exclude_user_id=user_id):
                raise EmailAlreadyExistsError(f"Email {user_update.email} already exists")

        # Hash password if provided
        update_data = user_update.dict(exclude_unset=True)
        if "password" in update_data:
            update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

        return await self.user_repo.update(user, update_data)

    async def delete_user(self, user_id: int) -> bool:
        """Delete user."""
        user = await self.get_user(user_id)
        return await self.user_repo.delete(user_id)

    async def activate_user(self, user_id: int) -> User:
        """Activate user account."""
        user = await self.get_user(user_id)
        await self.user_repo.activate_user(user_id)
        return await self.get_user(user_id)

    async def deactivate_user(self, user_id: int) -> User:
        """Deactivate user account."""
        user = await self.get_user(user_id)
        await self.user_repo.deactivate_user(user_id)
        return await self.get_user(user_id)

    async def get_user_stats(self) -> Dict[str, int]:
        """Get user statistics."""
        total_users = await self.user_repo.count()
        active_users = await self.user_repo.count_active_users()
        verified_users = await self.user_repo.count_verified_users()
        superusers = await self.user_repo.count(is_superuser=True)

        return {
            "total_users": total_users,
            "active_users": active_users,
            "verified_users": verified_users,
            "superusers": superusers,
            "inactive_users": total_users - active_users
        }

    async def search_users(self, query: str, limit: int = 10) -> List[User]:
        """Search users for autocomplete."""
        return await self.user_repo.search_users(query=query, limit=limit)

    async def update_last_login(self, user_id: int) -> bool:
        """Update user's last login timestamp."""
        return await self.user_repo.update_last_login(user_id)

    async def change_password(self, user_id: int, new_password: str) -> bool:
        """Change user password."""
        user = await self.get_user(user_id)
        hashed_password = get_password_hash(new_password)
        await self.user_repo.update(user, {"hashed_password": hashed_password})
        return True

    async def bulk_activate_users(self, user_ids: List[int]) -> int:
        """Bulk activate users."""
        count = 0
        for user_id in user_ids:
            if await self.user_repo.activate_user(user_id):
                count += 1
        return count

    async def bulk_deactivate_users(self, user_ids: List[int]) -> int:
        """Bulk deactivate users."""
        count = 0
        for user_id in user_ids:
            if await self.user_repo.deactivate_user(user_id):
                count += 1
        return count