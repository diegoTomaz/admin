from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from admin.models.permission import Permission, Role, UserRole
from admin.repositories.permission import PermissionRepository, RoleRepository, UserRoleRepository
from admin.schemas.permission import (
    PermissionCreate, PermissionUpdate, RoleCreate, RoleUpdate,
    AssignRoleRequest, RolePermissionMatrix
)
from ..exceptions import (
    PermissionNotFoundError, RoleNotFoundError, RoleNameAlreadyExistsError,
    PermissionCodeAlreadyExistsError
)


class PermissionService:
    """Service layer for permission operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.permission_repo = PermissionRepository(db)

    async def get_permission(self, permission_id: int) -> Permission:
        """Get permission by ID."""
        permission = await self.permission_repo.get(permission_id)
        if not permission:
            raise PermissionNotFoundError(f"Permission with ID {permission_id} not found")
        return permission

    async def get_permissions(
        self,
        skip: int = 0,
        limit: int = 100,
        module: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[Permission]:
        """Get permissions with optional filters."""
        filters = {}
        if module:
            filters["module"] = module
        if is_active is not None:
            filters["is_active"] = is_active

        return await self.permission_repo.get_multi(skip=skip, limit=limit, **filters)

    async def get_active_permissions(self) -> List[Permission]:
        """Get all active permissions."""
        return await self.permission_repo.get_active_permissions()

    async def create_permission(self, permission_create: PermissionCreate) -> Permission:
        """Create a new permission."""
        # Check if codename already exists
        existing = await self.permission_repo.get_by_codename(permission_create.codename)
        if existing:
            raise PermissionCodeAlreadyExistsError(
                f"Permission with codename '{permission_create.codename}' already exists"
            )

        return await self.permission_repo.create(permission_create)

    async def update_permission(self, permission_id: int, permission_update: PermissionUpdate) -> Permission:
        """Update permission."""
        permission = await self.get_permission(permission_id)
        return await self.permission_repo.update(permission, permission_update)

    async def delete_permission(self, permission_id: int) -> bool:
        """Delete permission."""
        permission = await self.get_permission(permission_id)
        return await self.permission_repo.delete(permission_id)

    async def get_permissions_by_module(self, module: str) -> List[Permission]:
        """Get all permissions for a module."""
        return await self.permission_repo.get_by_module(module)


class RoleService:
    """Service layer for role operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.role_repo = RoleRepository(db)
        self.permission_repo = PermissionRepository(db)

    async def get_role(self, role_id: int) -> Role:
        """Get role by ID."""
        role = await self.role_repo.get(role_id)
        if not role:
            raise RoleNotFoundError(f"Role with ID {role_id} not found")
        return role

    async def get_role_with_permissions(self, role_id: int) -> Role:
        """Get role with permissions loaded."""
        role = await self.role_repo.get_with_permissions(role_id)
        if not role:
            raise RoleNotFoundError(f"Role with ID {role_id} not found")
        return role

    async def get_roles(
        self,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = None
    ) -> List[Role]:
        """Get roles with optional filters."""
        filters = {}
        if is_active is not None:
            filters["is_active"] = is_active

        return await self.role_repo.get_multi(skip=skip, limit=limit, **filters)

    async def get_all_roles_with_permissions(self) -> List[Role]:
        """Get all roles with permissions loaded."""
        return await self.role_repo.get_all_with_permissions()

    async def create_role(self, role_create: RoleCreate) -> Role:
        """Create a new role."""
        # Check if name already exists
        existing = await self.role_repo.get_by_name(role_create.name)
        if existing:
            raise RoleNameAlreadyExistsError(f"Role with name '{role_create.name}' already exists")

        # Create role without permissions first
        role_data = role_create.dict(exclude={"permission_ids"})
        role = await self.role_repo.create(role_data)

        # Assign permissions if provided
        if role_create.permission_ids:
            await self.assign_permissions_to_role(role.id, role_create.permission_ids)
            role = await self.get_role_with_permissions(role.id)

        return role

    async def update_role(self, role_id: int, role_update: RoleUpdate) -> Role:
        """Update role."""
        role = await self.get_role(role_id)

        # Check name uniqueness if name is being updated
        if role_update.name and role_update.name != role.name:
            existing = await self.role_repo.get_by_name(role_update.name)
            if existing:
                raise RoleNameAlreadyExistsError(f"Role with name '{role_update.name}' already exists")

        # Update role basic info
        update_data = role_update.dict(exclude={"permission_ids"}, exclude_unset=True)
        if update_data:
            role = await self.role_repo.update(role, update_data)

        # Update permissions if provided
        if role_update.permission_ids is not None:
            await self.assign_permissions_to_role(role_id, role_update.permission_ids)

        return await self.get_role_with_permissions(role_id)

    async def delete_role(self, role_id: int) -> bool:
        """Delete role."""
        role = await self.get_role(role_id)
        return await self.role_repo.delete(role_id)

    async def assign_permissions_to_role(self, role_id: int, permission_ids: List[int]) -> bool:
        """Assign permissions to a role."""
        role = await self.get_role(role_id)
        return await self.role_repo.assign_permissions(role_id, permission_ids)

    async def remove_permission_from_role(self, role_id: int, permission_id: int) -> bool:
        """Remove a permission from a role."""
        role = await self.get_role(role_id)
        return await self.role_repo.remove_permission(role_id, permission_id)

    async def get_role_permission_matrix(self) -> List[RolePermissionMatrix]:
        """Get role-permission matrix for UI display."""
        roles = await self.get_all_roles_with_permissions()
        all_permissions = await self.permission_repo.get_active_permissions()

        matrix = []
        for role in roles:
            assigned_permission_ids = [p.id for p in role.permissions]
            matrix.append(RolePermissionMatrix(
                role=role,
                permissions=all_permissions,
                assigned_permissions=assigned_permission_ids
            ))

        return matrix


class UserRoleService:
    """Service layer for user-role operations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_role_repo = UserRoleRepository(db)
        self.role_repo = RoleRepository(db)

    async def assign_role_to_user(self, user_id: int, role_id: int) -> UserRole:
        """Assign a role to a user."""
        # Verify role exists
        role = await self.role_repo.get(role_id)
        if not role:
            raise RoleNotFoundError(f"Role with ID {role_id} not found")

        return await self.user_role_repo.assign_role_to_user(user_id, role_id)

    async def assign_multiple_roles_to_user(self, assign_request: AssignRoleRequest) -> bool:
        """Assign multiple roles to a user."""
        # Verify all roles exist
        for role_id in assign_request.role_ids:
            role = await self.role_repo.get(role_id)
            if not role:
                raise RoleNotFoundError(f"Role with ID {role_id} not found")

        return await self.user_role_repo.assign_multiple_roles(
            assign_request.user_id,
            assign_request.role_ids
        )

    async def remove_role_from_user(self, user_id: int, role_id: int) -> bool:
        """Remove a role from a user."""
        return await self.user_role_repo.remove_role_from_user(user_id, role_id)

    async def get_user_roles(self, user_id: int) -> List[UserRole]:
        """Get all roles for a user."""
        return await self.user_role_repo.get_user_roles(user_id)

    async def get_role_users(self, role_id: int) -> List[UserRole]:
        """Get all users for a role."""
        return await self.user_role_repo.get_role_users(role_id)

    async def user_has_role(self, user_id: int, role_name: str) -> bool:
        """Check if user has a specific role."""
        return await self.user_role_repo.user_has_role(user_id, role_name)

    async def get_user_permissions(self, user_id: int) -> List[Permission]:
        """Get all permissions for a user through their roles."""
        return await self.user_role_repo.get_user_permissions(user_id)

    async def user_has_permission(self, user_id: int, permission_codename: str) -> bool:
        """Check if user has a specific permission."""
        permissions = await self.get_user_permissions(user_id)
        return any(p.codename == permission_codename for p in permissions)