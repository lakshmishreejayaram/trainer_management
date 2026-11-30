"""Role-based access control decorators and ownership helpers."""

from functools import wraps
from flask import abort
from flask_login import current_user, login_required


def role_required(*roles):
    """Allow access only to authenticated users with one of the specified roles."""

    def decorator(func):
        @wraps(func)
        @login_required
        def wrapper(*args, **kwargs):
            if not current_user.is_active:
                abort(403)
            if current_user.role not in roles:
                abort(403)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def get_current_trainer_id():
    """Return the linked Trainer.id if the current user is a trainer, else None."""
    if not current_user.is_authenticated:
        return None
    if current_user.role == "trainer" and current_user.trainer_profile:
        return current_user.trainer_profile.id
    return None
