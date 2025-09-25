from typing import Optional, List
from fastapi import APIRouter, Depends, Request, HTTPException, status, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_async_session
from core.models.user import User
from admin.dependencies.auth import require_permissions_read, require_permissions_write
from admin.services.permission import PermissionService, RoleService, UserRoleService
from admin.schemas.permission import PermissionCreate, RoleCreate, AssignRoleRequest
from admin.exceptions import (
    PermissionNotFoundError, RoleNotFoundError,
    RoleNameAlreadyExistsError, PermissionCodeAlreadyExistsError
)

router = APIRouter(prefix="/permissions", tags=["Permissions"])
templates = Jinja2Templates(directory="admin/templates")


@router.get("/", response_class=HTMLResponse)
async def list_permissions(
    request: Request,
    current_user: User = Depends(require_permissions_read),
    db: AsyncSession = Depends(get_async_session)
):
    """List permissions and roles."""
    permission_service = PermissionService(db)
    role_service = RoleService(db)

    permissions = await permission_service.get_permissions()
    roles = await role_service.get_all_roles_with_permissions()

    context = {
        "request": request,
        "title": "Permissões e Roles",
        "current_user": current_user,
        "permissions": permissions,
        "roles": roles
    }

    return templates.TemplateResponse("pages/permissions/list.html", context)


@router.get("/roles/create", response_class=HTMLResponse)
async def create_role_page(
    request: Request,
    current_user: User = Depends(require_permissions_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Show create role form."""
    permission_service = PermissionService(db)
    permissions = await permission_service.get_permissions(is_active=True)

    return templates.TemplateResponse(
        "pages/permissions/create_role.html",
        {
            "request": request,
            "title": "Criar Role",
            "current_user": current_user,
            "permissions": permissions
        }
    )


@router.post("/roles/create")
async def create_role(
    request: Request,
    name: str = Form(...),
    description: Optional[str] = Form(None),
    permission_ids: List[int] = Form([]),
    is_active: bool = Form(True),
    is_default: bool = Form(False),
    current_user: User = Depends(require_permissions_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Handle create role form submission."""
    try:
        role_service = RoleService(db)

        role_create = RoleCreate(
            name=name,
            description=description,
            permission_ids=permission_ids,
            is_active=is_active,
            is_default=is_default
        )

        await role_service.create_role(role_create)
        return RedirectResponse(url="/admin/permissions", status_code=303)

    except RoleNameAlreadyExistsError as e:
        permission_service = PermissionService(db)
        permissions = await permission_service.get_permissions(is_active=True)

        return templates.TemplateResponse(
            "pages/permissions/create_role.html",
            {
                "request": request,
                "title": "Criar Role",
                "current_user": current_user,
                "permissions": permissions,
                "error": str(e),
                "form_data": {
                    "name": name,
                    "description": description,
                    "permission_ids": permission_ids,
                    "is_active": is_active,
                    "is_default": is_default
                }
            },
            status_code=400
        )


@router.get("/roles/{role_id}/edit", response_class=HTMLResponse)
async def edit_role_page(
    request: Request,
    role_id: int,
    current_user: User = Depends(require_permissions_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Show edit role form."""
    try:
        role_service = RoleService(db)
        permission_service = PermissionService(db)

        role = await role_service.get_role_with_permissions(role_id)
        all_permissions = await permission_service.get_active_permissions()

        return templates.TemplateResponse(
            "pages/permissions/edit_role.html",
            {
                "request": request,
                "title": f"Editar Role: {role.name}",
                "current_user": current_user,
                "role": role,
                "permissions": all_permissions,
                "assigned_permission_ids": [p.id for p in role.permissions]
            }
        )
    except RoleNotFoundError:
        raise HTTPException(status_code=404, detail="Role não encontrada")


@router.post("/roles/{role_id}/edit")
async def update_role(
    request: Request,
    role_id: int,
    name: str = Form(...),
    description: Optional[str] = Form(None),
    permission_ids: List[int] = Form([]),
    is_active: bool = Form(True),
    is_default: bool = Form(False),
    current_user: User = Depends(require_permissions_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Handle update role form submission."""
    try:
        from admin.schemas.permission import RoleUpdate

        role_service = RoleService(db)

        role_update = RoleUpdate(
            name=name,
            description=description,
            permission_ids=permission_ids,
            is_active=is_active,
            is_default=is_default
        )

        await role_service.update_role(role_id, role_update)
        return RedirectResponse(url="/admin/permissions", status_code=303)

    except (RoleNotFoundError, RoleNameAlreadyExistsError) as e:
        role_service = RoleService(db)
        permission_service = PermissionService(db)

        role = await role_service.get_role_with_permissions(role_id)
        all_permissions = await permission_service.get_active_permissions()

        return templates.TemplateResponse(
            "pages/permissions/edit_role.html",
            {
                "request": request,
                "title": f"Editar Role: {role.name}",
                "current_user": current_user,
                "role": role,
                "permissions": all_permissions,
                "assigned_permission_ids": [p.id for p in role.permissions],
                "error": str(e)
            },
            status_code=400
        )


@router.post("/roles/{role_id}/delete")
async def delete_role(
    role_id: int,
    current_user: User = Depends(require_permissions_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Delete role."""
    try:
        role_service = RoleService(db)
        await role_service.delete_role(role_id)
        return RedirectResponse(url="/admin/permissions", status_code=303)
    except RoleNotFoundError:
        raise HTTPException(status_code=404, detail="Role não encontrada")


@router.get("/assign", response_class=HTMLResponse)
async def assign_roles_page(
    request: Request,
    current_user: User = Depends(require_permissions_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Show assign roles to users page."""
    from admin.services.user import UserService

    user_service = UserService(db)
    role_service = RoleService(db)

    users = await user_service.get_users_with_roles(limit=100)  # Get all users with roles for display
    # Use get_all_roles_with_permissions to eagerly load permissions for template access
    all_roles = await role_service.get_all_roles_with_permissions()
    roles = [role for role in all_roles if role.is_active]  # Filter active roles

    return templates.TemplateResponse(
        "pages/permissions/assign.html",
        {
            "request": request,
            "title": "Atribuir Roles",
            "current_user": current_user,
            "users": users,
            "roles": roles
        }
    )


@router.post("/assign")
async def assign_roles(
    request: Request,
    user_id: int = Form(...),
    role_ids: List[int] = Form([]),
    current_user: User = Depends(require_permissions_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Handle assign roles form submission."""
    try:
        user_role_service = UserRoleService(db)

        assign_request = AssignRoleRequest(
            user_id=user_id,
            role_ids=role_ids
        )

        await user_role_service.assign_multiple_roles_to_user(assign_request)
        return RedirectResponse(url="/admin/permissions/assign", status_code=303)

    except Exception as e:
        from admin.services.user import UserService

        user_service = UserService(db)
        role_service = RoleService(db)

        users = await user_service.get_users_with_roles(limit=100)
        # Use get_all_roles_with_permissions to eagerly load permissions for template access
        all_roles = await role_service.get_all_roles_with_permissions()
        roles = [role for role in all_roles if role.is_active]  # Filter active roles

        return templates.TemplateResponse(
            "pages/permissions/assign.html",
            {
                "request": request,
                "title": "Atribuir Roles",
                "current_user": current_user,
                "users": users,
                "roles": roles,
                "error": str(e)
            },
            status_code=400
        )


# API endpoints
@router.get("/api/roles")
async def api_list_roles(
    current_user: User = Depends(require_permissions_read),
    db: AsyncSession = Depends(get_async_session)
):
    """API endpoint to list roles."""
    role_service = RoleService(db)
    roles = await role_service.get_all_roles_with_permissions()

    return {
        "roles": [
            {
                "id": role.id,
                "name": role.name,
                "description": role.description,
                "is_active": role.is_active,
                "permissions": [
                    {
                        "id": p.id,
                        "name": p.name,
                        "codename": p.codename
                    }
                    for p in role.permissions
                ]
            }
            for role in roles
        ]
    }


@router.get("/api/permissions")
async def api_list_permissions(
    current_user: User = Depends(require_permissions_read),
    db: AsyncSession = Depends(get_async_session)
):
    """API endpoint to list permissions."""
    permission_service = PermissionService(db)
    permissions = await permission_service.get_permissions()

    return {
        "permissions": [
            {
                "id": permission.id,
                "name": permission.name,
                "codename": permission.codename,
                "module": permission.module,
                "is_active": permission.is_active
            }
            for permission in permissions
        ]
    }