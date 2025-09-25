from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_async_session
from admin.dependencies.auth import get_current_user
from core.models.user import User

# Import routers
from .routers import auth, dashboard, users, permissions

# Create admin app
admin_app = FastAPI(title="Admin Panel", docs_url="/admin/docs", redoc_url="/admin/redoc")

# Mount static files
admin_app.mount("/static", StaticFiles(directory="admin/static"), name="admin_static")

# Setup templates
templates = Jinja2Templates(directory="admin/templates")

# Include routers
admin_app.include_router(auth.router)
admin_app.include_router(dashboard.router)
admin_app.include_router(users.router)
admin_app.include_router(permissions.router)


@admin_app.middleware("http")
async def redirect_unauthenticated(request: Request, call_next):
    """Middleware to redirect unauthenticated users to login page."""
    response = await call_next(request)

    # Skip redirect for login page, static files, and API endpoints
    if (
        request.url.path.startswith("/admin/auth/login") or
        request.url.path.startswith("/admin/static") or
        request.url.path.startswith("/admin/docs") or
        request.url.path.startswith("/admin/redoc") or
        request.url.path.startswith("/admin/api") or
        request.method == "POST"
    ):
        return response

    # Check if user is authenticated for protected routes
    if request.url.path.startswith("/admin") and response.status_code == 401:
        return RedirectResponse(url="/admin/auth/login", status_code=303)

    return response


@admin_app.get("/")
async def admin_root():
    """Redirect to dashboard."""
    return RedirectResponse(url="/admin/dashboard")


# Health check endpoint
@admin_app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "admin_panel"}