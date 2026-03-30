"""Tools package with explicit registrations."""

# Import tool modules to trigger decorator-based registration.
from . import calculate  # noqa: F401
from .base import ToolDispatcher, registry

__all__ = ["ToolDispatcher", "registry"]
