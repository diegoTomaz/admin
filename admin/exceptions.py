"""Custom exceptions for the admin module."""


class AdminException(Exception):
    """Base exception for admin module."""
    pass


class UserNotFoundError(AdminException):
    """Raised when user is not found."""
    pass


class EmailAlreadyExistsError(AdminException):
    """Raised when email already exists."""
    pass


class PermissionNotFoundError(AdminException):
    """Raised when permission is not found."""
    pass


class RoleNotFoundError(AdminException):
    """Raised when role is not found."""
    pass


class RoleNameAlreadyExistsError(AdminException):
    """Raised when role name already exists."""
    pass


class PermissionCodeAlreadyExistsError(AdminException):
    """Raised when permission code already exists."""
    pass


class InsufficientPermissionsError(AdminException):
    """Raised when user lacks required permissions."""
    pass


class InvalidCredentialsError(AdminException):
    """Raised when login credentials are invalid."""
    pass