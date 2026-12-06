"""Shared SQLAlchemy instance and account models."""

from internal.database.model import User, db

__all__ = ["User", "db"]
