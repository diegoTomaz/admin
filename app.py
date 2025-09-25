import asyncio
import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from core.database import create_db_and_tables
from admin.main import admin_app


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("Starting admin application...")

    # Create database tables
    await create_db_and_tables()
    print("Database tables created/verified")

    yield

    # Shutdown
    print("Shutting down admin application...")


# Create main FastAPI app
app = FastAPI(
    title="Painel Administrativo",
    description="Sistema de painel administrativo modular com FastAPI",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Mount admin app
app.mount("/admin", admin_app)


@app.get("/")
async def root():
    """Root endpoint - redirect to admin."""
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/admin")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "message": "Painel administrativo funcionando"}


def main():
    """Run the application."""
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()
