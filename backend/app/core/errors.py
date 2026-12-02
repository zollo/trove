"""Domain errors raised by the service layer; main.py maps them to HTTP responses.

The classes are the Zollo Platform ones (zollo_platform.errors); TroveError is the base.
"""
from __future__ import annotations

from zollo_platform.errors import AppError as TroveError
from zollo_platform.errors import Conflict, Forbidden, Invalid, NotFound, TooLarge

__all__ = ["Conflict", "Forbidden", "Invalid", "NotFound", "TooLarge", "TroveError"]
