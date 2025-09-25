from typing import List
from sqlalchemy import Integer, String, Text, Boolean, ForeignKey, Table, Column
from sqlalchemy.orm import relationship, Mapped, mapped_column

from core.models.base import Base


# Association table for many-to-many relationship between Role and Permission
role_permission = Table(
    'role_permission',
    Base.metadata,
    Column('role_id', Integer, ForeignKey('role.id'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permission.id'), primary_key=True)
)


class Permission(Base):
    """Permission model for fine-grained access control."""

    __tablename__ = "permission"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    codename: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    module: Mapped[str] = mapped_column(String(50), nullable=False, default="admin")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    roles = relationship("Role", secondary=role_permission, back_populates="permissions")

    def __repr__(self):
        return f"<Permission(id={self.id}, codename='{self.codename}')>"


class Role(Base):
    """Role model for grouping permissions."""

    __tablename__ = "role"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    permissions = relationship("Permission", secondary=role_permission, back_populates="roles")
    user_roles = relationship("UserRole", back_populates="role", lazy="selectin")

    def __repr__(self):
        return f"<Role(id={self.id}, name='{self.name}')>"


class UserRole(Base):
    """Association model for User-Role relationship with additional metadata."""

    __tablename__ = "user_role"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    role_id: Mapped[int] = mapped_column(Integer, ForeignKey("role.id"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    user = relationship("User", back_populates="user_roles")
    role = relationship("Role", back_populates="user_roles")

    def __repr__(self):
        return f"<UserRole(user_id={self.user_id}, role_id={self.role_id})>"