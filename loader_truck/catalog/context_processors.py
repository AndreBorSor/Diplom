from typing import Dict, Any


def user_data(request) -> Dict[str, Any]:
    user = request.user
    if not user.is_authenticated:
        return {}
    user_name = user.get_full_name() or user.username
    if user.is_superuser or user.is_staff:
        role_label = "MANAGER"
    else:
        try:
            role_label = user.get_role_display()
        except Exception:
            role_label = getattr(user, "role", "")
    company = getattr(user, "company", None)
    if hasattr(company, "name"):
        company_label = company.name
    else:
        company_label = company
    return {
        "user_is_authenticated": True,
        "user_name": user_name,
        "user_role": role_label,
        "user_company": company_label,
    }
