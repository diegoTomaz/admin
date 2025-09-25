from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_
from sqlalchemy.orm import selectinload

from admin.models.permission import Permission, Role, UserRole
from admin.schemas.permission import PermissionCreate, PermissionUpdate, RoleCreate, RoleUpdate
from .base import BaseRepository


class PermissionRepository(BaseRepository[Permission, PermissionCreate, PermissionUpdate]):
    """Repository for Permission model."""

    def __init__(self, db: AsyncSession):
        super().__init__(Permission, db)

    async def get_by_codename(self, codename: str) -> Optional[Permission]:
        """Get permission by codename."""
        return await self.get_by_field("codename", codename)

    async def get_by_module(self, module: str) -> List[Permission]:
        """Get all permissions for a specific module."""
        return await self.get_multi(module=module)

    async def get_active_permissions(self) -> List[Permission]:
        """Get all active permissions."""
        return await self.get_multi(is_active=True)


class RoleRepository(BaseRepository[Role, RoleCreate, RoleUpdate]):
    """Repository for Role model."""

    def __init__(self, db: AsyncSession):
        super().__init__(Role, db)

    async def get_by_name(self, name: str) -> Optional[Role]:
        """Get role by name."""
        return await self.get_by_field("name", name)

    async def get_with_permissions(self, role_id: int) -> Optional[Role]:
        """Get role with permissions loaded."""
        query = select(Role).options(
            selectinload(Role.permissions)
        ).where(Role.id == role_id)

        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_all_with_permissions(self) -> List[Role]:
        """Get all roles with permissions loaded."""
        query = select(Role).options(selectinload(Role.permissions))
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_active_roles(self) -> List[Role]:
        """Get all active roles."""
        return await self.get_multi(is_active=True)

    async def get_default_role(self) -> Optional[Role]:
        """Get the default role."""
        return await self.get_by_field("is_default", True)

    async def assign_permissions(self, role_id: int, permission_ids: List[int]) -> bool:
        """Assign permissions to a role."""
        role = await self.get_with_permissions(role_id)
        if not role:
            return False

        # Get permissions
        permissions_query = select(Permission).where(Permission.id.in_(permission_ids))
        result = await self.db.execute(permissions_query)
        permissions = result.scalars().all()

        # Clear existing permissions and assign new ones
        role.permissions.clear()
        role.permissions.extend(permissions)

        await self.db.commit()
        return True

    async def remove_permission(self, role_id: int, permission_id: int) -> bool:
        """Remove a specific permission from a role."""
        role = await self.get_with_permissions(role_id)
        if not role:
            return False

        # Find and remove the permission
        permission_to_remove = None
        for permission in role.permissions:
            if permission.id == permission_id:
                permission_to_remove = permission
                break

        if permission_to_remove:
            role.permissions.remove(permission_to_remove)
            await self.db.commit()
            return True

        return False


class UserRoleRepository(BaseRepository[UserRole, dict, dict]):
    """Repository for UserRole model."""

    def __init__(self, db: AsyncSession):
        super().__init__(UserRole, db)

    async def get_user_roles(self, user_id: int) -> List[UserRole]:
        """Get all roles for a user."""
        query = select(UserRole).options(
            selectinload(UserRole.role)
        ).where(and_(UserRole.user_id == user_id, UserRole.is_active == True))

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_role_users(self, role_id: int) -> List[UserRole]:
        """Get all users for a role."""
        query = select(UserRole).options(
            selectinload(UserRole.user)
        ).where(and_(UserRole.role_id == role_id, UserRole.is_active == True))

        result = await self.db.execute(query)
        return result.scalars().all()

    async def assign_role_to_user(self, user_id: int, role_id: int) -> UserRole:
        """Assign a role to a user."""
        # Check if assignment already exists
        existing = await self.db.execute(
            select(UserRole).where(
                and_(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
        )
        existing_role = existing.scalar_one_or_none()

        if existing_role:
            # Reactivate if exists but inactive
            if not existing_role.is_active:
                existing_role.is_active = True
                await self.db.commit()
            return existing_role

        # Create new assignment
        user_role = UserRole(user_id=user_id, role_id=role_id, is_active=True)
        self.db.add(user_role)
        await self.db.commit()
        await self.db.refresh(user_role)
        return user_role

    async def remove_role_from_user(self, user_id: int, role_id: int) -> bool:
        """Remove a role from a user."""
        result = await self.db.execute(
            delete(UserRole).where(
                and_(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
        )
        await self.db.commit()
        return result.rowcount > 0

    async def deactivate_user_role(self, user_id: int, role_id: int) -> bool:
        """Deactivate a user role assignment."""
        user_role = await self.db.execute(
            select(UserRole).where(
                and_(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
        )
        user_role_obj = user_role.scalar_one_or_none()

        if user_role_obj:
            user_role_obj.is_active = False
            await self.db.commit()
            return True
        return False

    async def assign_multiple_roles(self, user_id: int, role_ids: List[int]) -> bool:
        """Assign multiple roles to a user, replacing existing assignments."""
        # Remove all existing active assignments
        await self.db.execute(
            delete(UserRole).where(UserRole.user_id == user_id)
        )

        # Create new assignments
        for role_id in role_ids:
            user_role = UserRole(user_id=user_id, role_id=role_id, is_active=True)
            self.db.add(user_role)

        await self.db.commit()
        return True

    async def user_has_role(self, user_id: int, role_name: str) -> bool:
        """Check if user has a specific role by name."""
        query = select(UserRole).join(Role).where(
            and_(
                UserRole.user_id == user_id,
                Role.name == role_name,
                UserRole.is_active == True,
                Role.is_active == True
            )
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None

    async def get_user_permissions(self, user_id: int) -> List[Permission]:
        """Get all permissions for a user through their roles."""
        query = select(Permission).join(
            Role.permissions
        ).join(UserRole).where(
            and_(
                UserRole.user_id == user_id,
                UserRole.is_active == True,
                Role.is_active == True,
                Permission.is_active == True
            )
        ).distinct()

        result = await self.db.execute(query)
        return result.scalars().all()