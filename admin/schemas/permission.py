from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class PermissionBase(BaseModel):
    """Base permission schema."""
    name: str
    codename: str
    description: Optional[str] = None
    module: str = "admin"
    is_active: bool = True


class PermissionCreate(PermissionBase):
    """Schema for creating permission."""
    pass


class PermissionUpdate(BaseModel):
    """Schema for updating permission."""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class PermissionRead(PermissionBase):
    """Schema for reading permission."""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class RoleBase(BaseModel):
    """Base role schema."""
    name: str
    description: Optional[str] = None
    is_active: bool = True
    is_default: bool = False


class RoleCreate(RoleBase):
    """Schema for creating role."""
    permission_ids: List[int] = []


class RoleUpdate(BaseModel):
    """Schema for updating role."""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None
    permission_ids: Optional[List[int]] = None


class RoleRead(RoleBase):
    """Schema for reading role."""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    permissions: List[PermissionRead] = []

    model_config = ConfigDict(from_attributes=True)


class UserRoleBase(BaseModel):
    """Base user role schema."""
    user_id: int
    role_id: int
    is_active: bool = True


class UserRoleCreate(UserRoleBase):
    """Schema for creating user role assignment."""
    pass


class UserRoleUpdate(BaseModel):
    """Schema for updating user role assignment."""
    is_active: Optional[bool] = None


class UserRoleRead(UserRoleBase):
    """Schema for reading user role assignment."""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class AssignRoleRequest(BaseModel):
    """Schema for role assignment request."""
    user_id: int
    role_ids: List[int]


class RolePermissionMatrix(BaseModel):
    """Schema for role-permission matrix display."""
    role: RoleRead
    permissions: List[PermissionRead]
    assigned_permissions: List[int]  # List of permission IDs assigned to this role