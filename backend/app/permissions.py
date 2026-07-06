from app.config import DASHBOARD_ROLES, UPLOAD_ROLES

ROLE_LABELS = {
    "employee": "Employee",
    "manager": "Manager",
    "admin": "Administrator",
}

CLEARANCE_LABELS = {
    "public": "Public",
    "internal": "Internal",
    "confidential": "Confidential",
    "restricted": "Restricted",
}


def can_upload_documents(role: str) -> bool:
    return role in UPLOAD_ROLES


def can_view_dashboard(role: str) -> bool:
    return role in DASHBOARD_ROLES


def can_manage_users(role: str) -> bool:
    return role == "admin"


def get_user_capabilities(user: dict) -> dict:
    role = user.get("role", "employee")
    return {
        "can_chat": True,
        "can_upload_documents": can_upload_documents(role),
        "can_delete_documents": can_upload_documents(role),
        "can_view_dashboard": can_view_dashboard(role),
        "can_manage_users": can_manage_users(role),
        "can_ask_sensitive": bool(user.get("can_ask_sensitive")),
        "clearance_level": user.get("clearance_level", "internal"),
    }
