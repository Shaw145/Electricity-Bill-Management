"""
Custom application exception classes.
"""


class AppError(Exception):
    """Base exception for all application errors."""
    pass


class ValidationError(AppError):
    """Raised when input fails validation."""
    pass


class DuplicateError(AppError):
    """Raised when a unique constraint would be violated."""
    pass


class NotFoundError(AppError):
    """Raised when a requested record does not exist."""
    pass


class AuthError(AppError):
    """Raised on authentication / authorization failure."""
    pass


class PaymentError(AppError):
    """Raised when a payment operation fails."""
    pass
