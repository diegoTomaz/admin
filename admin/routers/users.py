from typing import Optional
from fastapi import APIRouter, Depends, Request, HTTPException, status, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_async_session
from core.models.user import User
from admin.dependencies.auth import require_users_read, require_users_write, require_users_delete
from admin.services.user import UserService
from admin.schemas.user import UserCreate, UserUpdate
from admin.exceptions import UserNotFoundError, EmailAlreadyExistsError

router = APIRouter(prefix="/users", tags=["Users"])
templates = Jinja2Templates(directory="admin/templates")


@router.get("/", response_class=HTMLResponse)
async def list_users(
    request: Request,
    page: int = 1,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(require_users_read),
    db: AsyncSession = Depends(get_async_session)
):
    """List users with pagination and filters."""
    user_service = UserService(db)

    limit = 20
    skip = (page - 1) * limit

    users = await user_service.get_users(
        skip=skip,
        limit=limit,
        search=search,
        is_active=is_active
    )

    # Get total count for pagination
    total_users = await user_service.user_repo.count()

    context = {
        "request": request,
        "title": "Usuários",
        "current_user": current_user,
        "users": users,
        "page": page,
        "search": search,
        "is_active": is_active,
        "total_users": total_users,
        "total_pages": (total_users + limit - 1) // limit
    }

    return templates.TemplateResponse("pages/users/list.html", context)


@router.get("/create", response_class=HTMLResponse)
async def create_user_page(
    request: Request,
    current_user: User = Depends(require_users_write)
):
    """Show create user form."""
    return templates.TemplateResponse(
        "pages/users/create.html",
        {
            "request": request,
            "title": "Criar Usuário",
            "current_user": current_user
        }
    )


@router.post("/create")
async def create_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    first_name: Optional[str] = Form(None),
    last_name: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    is_active: bool = Form(True),
    is_superuser: bool = Form(False),
    current_user: User = Depends(require_users_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Handle create user form submission."""
    try:
        user_service = UserService(db)

        user_create = UserCreate(
            email=email,
            password=password,
            first_name=first_name or None,
            last_name=last_name or None,
            phone=phone or None,
            is_active=is_active,
            is_superuser=is_superuser
        )

        await user_service.create_user(user_create)
        return RedirectResponse(url="/admin/users", status_code=303)

    except EmailAlreadyExistsError as e:
        return templates.TemplateResponse(
            "pages/users/create.html",
            {
                "request": request,
                "title": "Criar Usuário",
                "current_user": current_user,
                "error": str(e),
                "form_data": {
                    "email": email,
                    "first_name": first_name,
                    "last_name": last_name,
                    "phone": phone,
                    "is_active": is_active,
                    "is_superuser": is_superuser
                }
            },
            status_code=400
        )


@router.get("/{user_id}/edit", response_class=HTMLResponse)
async def edit_user_page(
    request: Request,
    user_id: int,
    current_user: User = Depends(require_users_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Show edit user form."""
    try:
        user_service = UserService(db)
        user = await user_service.get_user(user_id)

        return templates.TemplateResponse(
            "pages/users/edit.html",
            {
                "request": request,
                "title": f"Editar {user.full_name}",
                "current_user": current_user,
                "user": user
            }
        )
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")


@router.post("/{user_id}/edit")
async def update_user(
    request: Request,
    user_id: int,
    email: str = Form(...),
    first_name: Optional[str] = Form(None),
    last_name: Optional[str] = Form(None),
    phone: Optional[str] = Form(None),
    is_active: bool = Form(True),
    is_superuser: bool = Form(False),
    password: Optional[str] = Form(None),
    current_user: User = Depends(require_users_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Handle update user form submission."""
    try:
        user_service = UserService(db)

        update_data = {
            "email": email,
            "first_name": first_name or None,
            "last_name": last_name or None,
            "phone": phone or None,
            "is_active": is_active,
            "is_superuser": is_superuser
        }

        if password:
            update_data["password"] = password

        user_update = UserUpdate(**update_data)
        await user_service.update_user(user_id, user_update)

        return RedirectResponse(url="/admin/users", status_code=303)

    except (UserNotFoundError, EmailAlreadyExistsError) as e:
        user = await user_service.get_user(user_id)
        return templates.TemplateResponse(
            "pages/users/edit.html",
            {
                "request": request,
                "title": f"Editar {user.full_name}",
                "current_user": current_user,
                "user": user,
                "error": str(e)
            },
            status_code=400
        )


@router.post("/{user_id}/delete")
async def delete_user(
    user_id: int,
    current_user: User = Depends(require_users_delete),
    db: AsyncSession = Depends(get_async_session)
):
    """Delete user."""
    try:
        user_service = UserService(db)
        await user_service.delete_user(user_id)
        return RedirectResponse(url="/admin/users", status_code=303)
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")


@router.post("/{user_id}/activate")
async def activate_user(
    user_id: int,
    current_user: User = Depends(require_users_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Activate user."""
    try:
        user_service = UserService(db)
        await user_service.activate_user(user_id)
        return RedirectResponse(url="/admin/users", status_code=303)
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")


@router.post("/{user_id}/deactivate")
async def deactivate_user(
    user_id: int,
    current_user: User = Depends(require_users_write),
    db: AsyncSession = Depends(get_async_session)
):
    """Deactivate user."""
    try:
        user_service = UserService(db)
        await user_service.deactivate_user(user_id)
        return RedirectResponse(url="/admin/users", status_code=303)
    except UserNotFoundError:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")


# API endpoints
@router.get("/api/")
async def api_list_users(
    page: int = 1,
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    current_user: User = Depends(require_users_read),
    db: AsyncSession = Depends(get_async_session)
):
    """API endpoint to list users."""
    user_service = UserService(db)

    limit = 20
    skip = (page - 1) * limit

    users = await user_service.get_users(
        skip=skip,
        limit=limit,
        search=search,
        is_active=is_active
    )

    return {
        "users": [
            {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "is_active": user.is_active,
                "is_superuser": user.is_superuser,
                "created_at": user.created_at.isoformat()
            }
            for user in users
        ],
        "page": page,
        "total": await user_service.user_repo.count()
    }