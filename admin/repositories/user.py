from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload

from core.models.user import User
from admin.models.permission import UserRole
from admin.schemas.user import UserCreate, UserUpdate
from .base import BaseRepository


class UserRepository(BaseRepository[User, UserCreate, UserUpdate]):
    """Repository for User model with additional methods."""

    def __init__(self, db: AsyncSession):
        super().__init__(User, db)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return await self.get_by_field("email", email)

    async def get_active_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all active users."""
        return await self.get_multi(skip=skip, limit=limit, is_active=True)

    async def get_superusers(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all superusers."""
        return await self.get_multi(skip=skip, limit=limit, is_superuser=True)

    async def search_users(
        self,
        query: str,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False
    ) -> List[User]:
        """Search users by email, first name, or last name."""
        sql_query = select(User).where(
            or_(
                User.email.ilike(f"%{query}%"),
                User.first_name.ilike(f"%{query}%"),
                User.last_name.ilike(f"%{query}%")
            )
        )

        if not include_inactive:
            sql_query = sql_query.where(User.is_active == True)

        sql_query = sql_query.offset(skip).limit(limit)
        result = await self.db.execute(sql_query)
        return result.scalars().all()

    async def get_with_roles(self, user_id: int) -> Optional[User]:
        """Get user with their roles loaded."""
        query = select(User).options(
            selectinload(User.user_roles).selectinload(UserRole.role)
        ).where(User.id == user_id)

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_all_with_roles(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all users with their roles loaded."""
        query = select(User).options(
            selectinload(User.user_roles).selectinload(UserRole.role)
        ).offset(skip).limit(limit)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def activate_user(self, user_id: int) -> bool:
        """Activate a user account."""
        user = await self.get(user_id)
        if user:
            user.is_active = True
            await self.db.commit()
            return True
        return False

    async def deactivate_user(self, user_id: int) -> bool:
        """Deactivate a user account."""
        user = await self.get(user_id)
        if user:
            user.is_active = False
            await self.db.commit()
            return True
        return False

    async def update_last_login(self, user_id: int) -> bool:
        """Update user's last login timestamp."""
        from datetime import datetime
        user = await self.get(user_id)
        if user:
            user.last_login = datetime.utcnow()
            await self.db.commit()
            return True
        return False

    async def count_active_users(self) -> int:
        """Count active users."""
        return await self.count(is_active=True)

    async def count_verified_users(self) -> int:
        """Count verified users."""
        return await self.count(is_verified=True)

    async def email_exists(self, email: str, exclude_user_id: Optional[int] = None) -> bool:
        """Check if email already exists, optionally excluding a specific user."""
        query = select(User).where(User.email == email)
        if exclude_user_id:
            query = query.where(User.id != exclude_user_id)

        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None