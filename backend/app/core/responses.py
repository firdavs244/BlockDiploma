import math
from typing import Any


def success_response(data: Any, meta: dict | None = None) -> dict:
    """Create a standardized success response."""
    return {"success": True, "data": data, "meta": meta}


def error_response(code: str, message: str, details: dict | None = None) -> dict:
    """Create a standardized error response."""
    return {
        "success": False,
        "error": {"code": code, "message": message, "details": details},
    }


def paginated_response(items: list, total: int, page: int, size: int) -> dict:
    """Create a standardized paginated response."""
    pages = math.ceil(total / size) if size > 0 else 0
    return {
        "success": True,
        "data": items,
        "meta": {
            "page": page,
            "size": size,
            "total": total,
            "pages": pages,
        },
    }
