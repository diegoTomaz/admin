from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_async_session
from core.models.user import User
from admin.dependencies.auth import get_current_active_user, require_admin_read
from admin.services.user import UserService

router = APIRouter(prefix="", tags=["Dashboard"])
templates = Jinja2Templates(directory="admin/templates")




@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    current_user: User = Depends(require_admin_read),
    db: AsyncSession = Depends(get_async_session)
):
    """Admin dashboard."""
    user_service = UserService(db)
    user_stats = await user_service.get_user_stats()

    context = {
        "request": request,
        "title": "Dashboard",
        "current_user": current_user,
        "user_stats": user_stats
    }

    return templates.TemplateResponse("pages/dashboard.html", context)


@router.get("/api/stats")
async def get_dashboard_stats(
    current_user: User = Depends(require_admin_read),
    db: AsyncSession = Depends(get_async_session)
):
    """Get dashboard statistics (API endpoint)."""
    user_service = UserService(db)
    user_stats = await user_service.get_user_stats()

    return {
        "users": user_stats,
        "system": {
            "version": "1.0.0",
            "status": "online"
        }
    }