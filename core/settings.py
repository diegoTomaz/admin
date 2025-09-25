from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres00@localhost:5433/painel_admin"
    db_host: str = "localhost"
    db_port: int = 5433
    db_name: str = "painel_admin"
    db_user: str = "postgres"
    db_password: str = "postgres00"

    # Security
    secret_key: str = "your-super-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Admin
    admin_email: str = "admin@example.com"
    admin_password: str = "admin123"

    # Application
    app_name: str = "Painel Administrativo"
    debug: bool = True

    # Email Configuration (optional)
    smtp_host: Optional[str] = "localhost"
    smtp_port: Optional[int] = 587
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_tls: Optional[bool] = True

    # File Upload Configuration (optional)
    max_file_size: Optional[int] = 10485760  # 10MB
    upload_path: Optional[str] = "uploads/"

    # Logging Configuration (optional)
    log_level: Optional[str] = "INFO"
    log_file: Optional[str] = "logs/app.log"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()