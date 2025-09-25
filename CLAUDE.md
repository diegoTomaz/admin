# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a complete Python 3.13+ admin panel built with FastAPI, using UV for dependency management. The project implements a full-featured administrative interface with async PostgreSQL database, role-based permissions, and modern web UI using Tailwind CSS, Alpine.js, and HTMX.

## Development Commands

### Environment Setup
```bash
# Install dependencies
uv sync

# Install development dependencies
uv sync --dev
```

### Running the Application
```bash
# Run the main application (starts on http://localhost:8000)
uv run python main.py

# Alternative: Run with uvicorn directly
uv run uvicorn main:app --reload --port 8000
```

### Database Operations
```bash
# Create initial migration
uv run alembic revision --autogenerate -m "Initial migration"

# Run migrations
uv run alembic upgrade head

# Create new migration after model changes
uv run alembic revision --autogenerate -m "Add new feature"

# Downgrade migration
uv run alembic downgrade -1

# Check migration status
uv run alembic current

# View migration history
uv run alembic history
```

### Development Tools
```bash
# Run linting and formatting
uv run ruff check .
uv run ruff format .
uv run black .
uv run isort .

# Run type checking
uv run mypy .

# Run tests (when implemented)
uv run pytest
```

## Architecture

### Core Stack
- **FastAPI**: Async web framework with automatic API documentation
- **SQLAlchemy 2.0**: Async ORM with PostgreSQL support via asyncpg
- **Alembic**: Database migration management with async support
- **Custom Auth**: JWT-based authentication with role-based permissions
- **Jinja2**: Template rendering for admin interface
- **Tailwind CSS**: Utility-first CSS framework
- **Alpine.js**: Lightweight JavaScript framework for interactivity
- **HTMX**: Dynamic HTML updates without complex JavaScript

### Project Structure
```
projeto/
├── core/                           # Core system configuration
│   ├── database.py                 # Async database configuration
│   ├── settings.py                 # Application settings
│   ├── security.py                 # Security utilities
│   └── models/                     # Shared models
│       ├── base.py                 # Base model class
│       └── user.py                 # User model with FastAPI-Users
├── admin/                          # Admin panel module
│   ├── main.py                     # Admin FastAPI app
│   ├── models/                     # Admin-specific models
│   │   └── permission.py           # Permission/Role models
│   ├── schemas/                    # Pydantic schemas
│   │   ├── user.py                 # User schemas
│   │   └── permission.py           # Permission schemas
│   ├── repositories/               # Data access layer
│   │   ├── base.py                 # Base repository
│   │   ├── user.py                 # User repository
│   │   └── permission.py           # Permission repository
│   ├── services/                   # Business logic layer
│   │   ├── auth.py                 # Authentication service
│   │   ├── user.py                 # User service
│   │   └── permission.py           # Permission service
│   ├── routers/                    # API routes
│   │   ├── auth.py                 # Authentication routes
│   │   ├── dashboard.py            # Dashboard routes
│   │   ├── users.py                # User CRUD routes
│   │   └── permissions.py          # Permission management
│   ├── templates/                  # HTML templates
│   │   ├── base.html               # Base template
│   │   ├── layouts/                # Layout templates
│   │   ├── pages/                  # Page templates
│   │   └── components/             # Reusable components
│   ├── static/                     # Static assets
│   │   ├── css/admin.css           # Custom CSS
│   │   └── js/admin.js             # Custom JavaScript
│   ├── dependencies/               # FastAPI dependencies
│   │   └── auth.py                 # Authentication dependencies
│   └── utils/                      # Utility functions
│       └── helpers.py              # Helper functions
├── migrations/                     # Alembic migrations
├── main.py                         # Main application entry point
├── .env                           # Environment variables
└── pyproject.toml                 # Project configuration
```

### Key Features Implemented
- **User Management**: Complete CRUD with search, pagination, activation/deactivation
- **Role-Based Permissions**: Flexible permission system with roles
- **Authentication**: JWT-based auth with secure cookie handling
- **Admin Dashboard**: Statistics and quick actions
- **Responsive UI**: Mobile-friendly interface with Tailwind CSS
- **Form Handling**: Server-side validation with error display
- **Async Database**: Full async support with connection pooling

## Database Configuration

### Connection Settings
- **Host**: localhost:5433
- **Database**: painel_admin
- **User**: postgres
- **Password**: postgres00 (configurable via .env)
- **Driver**: asyncpg for async operations

### Models Overview
- **User**: Base user model with FastAPI-Users integration
- **Permission**: Fine-grained permissions (e.g., "users.read", "admin.write")
- **Role**: Groups of permissions (e.g., "Admin", "Editor")
- **UserRole**: Many-to-many relationship between users and roles

## Authentication & Authorization

### Authentication Flow
1. User logs in via `/admin/auth/login`
2. JWT token stored in httpOnly cookie
3. Token validated on each request via dependencies
4. User permissions checked based on roles

### Permission System
- **Permissions**: Atomic permissions like "users.read", "users.write"
- **Roles**: Collections of permissions
- **Assignment**: Users can have multiple roles
- **Checking**: Automatic permission checking via dependencies

### Available Permission Dependencies
```python
from admin.dependencies.auth import (
    require_admin_read,
    require_admin_write,
    require_users_read,
    require_users_write,
    require_users_delete,
    require_permissions_read,
    require_permissions_write
)
```

## Application URLs

### Main URLs
- **Root**: `/` → redirects to `/admin`
- **Admin Panel**: `/admin` → redirects to `/admin/dashboard`
- **Health Check**: `/health`

### Admin URLs
- **Login**: `/admin/auth/login`
- **Logout**: `/admin/auth/logout`
- **Dashboard**: `/admin/dashboard`
- **Users**: `/admin/users` (list, create, edit, delete)
- **Permissions**: `/admin/permissions` (roles, assignments)

## Development Guidelines

### Adding New Features
1. Create models in appropriate module (`core/models/` or `admin/models/`)
2. Add Pydantic schemas in `admin/schemas/`
3. Implement repository in `admin/repositories/`
4. Create service layer in `admin/services/`
5. Add routes in `admin/routers/`
6. Create templates in `admin/templates/pages/`
7. Update navigation in `admin/templates/components/sidebar.html`

### Database Changes
1. Modify models
2. Generate migration: `uv run alembic revision --autogenerate -m "Description"`
3. Review generated migration
4. Apply migration: `uv run alembic upgrade head`

### Template Structure
- Extend `layouts/admin.html` for admin pages
- Extend `layouts/auth.html` for authentication pages
- Use components from `admin/templates/components/`
- Follow Tailwind CSS conventions

### Adding Permissions
1. Add permission entries to database via admin or seed script
2. Use `require_permission("permission.codename")` dependency
3. Update templates to show/hide based on permissions

## Environment Variables

Key variables in `.env`:
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT signing key (change in production!)
- `ADMIN_EMAIL`/`ADMIN_PASSWORD`: Default admin credentials
- `DEBUG`: Development mode

## Production Considerations

1. **Security**: Change `SECRET_KEY`, use strong passwords
2. **Database**: Use production PostgreSQL instance
3. **HTTPS**: Enable secure cookies (`secure=True`)
4. **Logging**: Configure proper logging levels
5. **Static Files**: Use CDN for static assets in production
6. **Performance**: Configure connection pooling and caching