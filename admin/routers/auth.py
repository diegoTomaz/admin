from fastapi import APIRouter, Depends, HTTPException, status, Form, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_async_session
from admin.services.auth import AuthService
from admin.dependencies.auth import get_current_user, get_current_active_user
from admin.exceptions import InvalidCredentialsError
from core.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])
templates = Jinja2Templates(directory="admin/templates")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, current_user: User = Depends(get_current_user)):
    """Show login page."""
    # Redirect if already logged in
    if current_user:
        return RedirectResponse(url="/admin/dashboard", status_code=303)

    return templates.TemplateResponse(
        "pages/login.html",
        {"request": request, "title": "Login"}
    )


@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_async_session)
):
    """Handle login form submission."""
    try:
        auth_service = AuthService(db)
        login_data = await auth_service.login(email, password)

        # Create response with redirect
        response = RedirectResponse(url="/admin/dashboard", status_code=303)

        # Set token in httpOnly cookie
        response.set_cookie(
            key="access_token",
            value=login_data["access_token"],
            httponly=True,
            secure=False,  # Set to True in production with HTTPS
            samesite="lax"
        )

        return response

    except InvalidCredentialsError as e:
        # Return to login page with error
        return templates.TemplateResponse(
            "pages/login.html",
            {
                "request": request,
                "title": "Login",
                "error": str(e)
            },
            status_code=400
        )


@router.post("/logout")
async def logout():
    """Handle logout."""
    response = RedirectResponse(url="/admin/auth/login", status_code=303)
    response.delete_cookie("access_token")
    return response


@router.get("/logout")
async def logout_get():
    """Handle logout via GET (for convenience)."""
    response = RedirectResponse(url="/admin/auth/login", status_code=303)
    response.delete_cookie("access_token")
    return response


# API endpoints for AJAX/JSON responses
@router.post("/api/login")
async def api_login(
    email: str = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_async_session)
):
    """API endpoint for login (returns JSON)."""
    try:
        auth_service = AuthService(db)
        return await auth_service.login(email, password)
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.get("/api/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user information."""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "is_superuser": current_user.is_superuser,
        "is_active": current_user.is_active
    }