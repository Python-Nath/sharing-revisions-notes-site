"""Public account profiles that omit passwords and internal paths."""


def public_profile(user, include_status=False):
    """Return fields safe for HTML and JSON responses."""
    profile = {
        "id": user.id,
        "name": user.name,
        "surname": user.surname,
        "username": user.username,
        "role": user.role,
        "must_change_password": bool(user.must_change_password),
    }
    if include_status:
        profile["is_ban"] = bool(user.is_ban)
        profile["created_at"] = user.created_at.isoformat() if user.created_at else None
    return profile


def list_profiles():
    """List accounts in username order for management views."""
    from internal.database.model import User

    users = User.query.order_by(User.username).all()
    return [public_profile(user, include_status=True) for user in users]
