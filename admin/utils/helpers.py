"""Helper functions for the admin module."""

import hashlib
import secrets
import string
from datetime import datetime
from typing import Optional, List, Dict, Any


def generate_random_string(length: int = 32) -> str:
    """Generate a random string of specified length."""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def generate_hash(text: str) -> str:
    """Generate SHA256 hash of text."""
    return hashlib.sha256(text.encode()).hexdigest()


def format_datetime(dt: datetime, format_str: str = "%d/%m/%Y %H:%M") -> str:
    """Format datetime to string."""
    return dt.strftime(format_str) if dt else ""


def format_date(dt: datetime, format_str: str = "%d/%m/%Y") -> str:
    """Format date to string."""
    return dt.strftime(format_str) if dt else ""


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate text to max length with suffix."""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def clean_filename(filename: str) -> str:
    """Clean filename for safe storage."""
    import re
    # Remove special characters and spaces
    filename = re.sub(r'[^\w\-_\.]', '_', filename)
    # Remove multiple underscores
    filename = re.sub(r'_+', '_', filename)
    return filename.lower()


def get_file_extension(filename: str) -> str:
    """Get file extension from filename."""
    return filename.split('.')[-1].lower() if '.' in filename else ''


def is_valid_email(email: str) -> bool:
    """Basic email validation."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def paginate_query_params(page: int = 1, limit: int = 20) -> Dict[str, int]:
    """Calculate skip and limit for pagination."""
    skip = (page - 1) * limit
    return {"skip": skip, "limit": limit}


def calculate_pagination_info(total: int, page: int = 1, limit: int = 20) -> Dict[str, Any]:
    """Calculate pagination information."""
    total_pages = (total + limit - 1) // limit
    has_prev = page > 1
    has_next = page < total_pages

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "has_prev": has_prev,
        "has_next": has_next,
        "prev_page": page - 1 if has_prev else None,
        "next_page": page + 1 if has_next else None
    }


def build_search_filters(search: Optional[str], **filters) -> Dict[str, Any]:
    """Build search filters dictionary."""
    result = {}

    if search:
        result["search"] = search.strip()

    for key, value in filters.items():
        if value is not None:
            result[key] = value

    return result


def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format."""
    if size_bytes == 0:
        return "0 B"

    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1

    return f"{size_bytes:.1f} {size_names[i]}"


def get_initials(name: str) -> str:
    """Get initials from name."""
    if not name:
        return "?"

    parts = name.strip().split()
    if len(parts) == 1:
        return parts[0][0].upper()

    return "".join(part[0].upper() for part in parts[:2])


def mask_email(email: str) -> str:
    """Mask email for privacy."""
    if not email or '@' not in email:
        return email

    local, domain = email.split('@', 1)
    if len(local) <= 2:
        masked_local = local
    else:
        masked_local = local[0] + '*' * (len(local) - 2) + local[-1]

    return f"{masked_local}@{domain}"


def generate_avatar_color(text: str) -> str:
    """Generate consistent color for avatar based on text."""
    colors = [
        "#F87171", "#FB923C", "#FBBF24", "#A3E635", "#34D399",
        "#22D3EE", "#60A5FA", "#A78BFA", "#F472B6", "#FB7185"
    ]

    hash_value = hash(text.lower())
    return colors[hash_value % len(colors)]


def validate_password_strength(password: str) -> Dict[str, Any]:
    """Validate password strength."""
    import re

    result = {
        "is_valid": True,
        "errors": [],
        "score": 0
    }

    if len(password) < 8:
        result["errors"].append("Senha deve ter pelo menos 8 caracteres")
        result["is_valid"] = False
    else:
        result["score"] += 1

    if not re.search(r'[a-z]', password):
        result["errors"].append("Senha deve conter pelo menos uma letra minúscula")
        result["is_valid"] = False
    else:
        result["score"] += 1

    if not re.search(r'[A-Z]', password):
        result["errors"].append("Senha deve conter pelo menos uma letra maiúscula")
        result["is_valid"] = False
    else:
        result["score"] += 1

    if not re.search(r'\d', password):
        result["errors"].append("Senha deve conter pelo menos um número")
        result["is_valid"] = False
    else:
        result["score"] += 1

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        result["errors"].append("Senha deve conter pelo menos um caractere especial")
    else:
        result["score"] += 1

    # Calculate strength
    if result["score"] >= 4:
        result["strength"] = "strong"
    elif result["score"] >= 3:
        result["strength"] = "medium"
    else:
        result["strength"] = "weak"

    return result