"""
Central error-handling utilities.
"""
import logging

from src.exceptions.custom_exceptions import (
    AppError, ValidationError, DuplicateError,
    NotFoundError, AuthError, PaymentError,
)

logger = logging.getLogger(__name__)


def handle_error(exc: Exception) -> str:
    """
    Log the exception and return a user-friendly message string.
    Keeps the CLI layer clean — just call print_error(handle_error(exc)).
    """
    if isinstance(exc, ValidationError):
        logger.warning("Validation error: %s", exc)
        return str(exc)
    if isinstance(exc, DuplicateError):
        logger.warning("Duplicate error: %s", exc)
        return str(exc)
    if isinstance(exc, NotFoundError):
        logger.warning("Not found: %s", exc)
        return str(exc)
    if isinstance(exc, AuthError):
        logger.warning("Auth error: %s", exc)
        return str(exc)
    if isinstance(exc, PaymentError):
        logger.warning("Payment error: %s", exc)
        return str(exc)
    if isinstance(exc, AppError):
        logger.error("App error: %s", exc)
        return str(exc)

    # Unexpected exception — log full traceback
    logger.exception("Unexpected error: %s", exc)
    return f"An unexpected error occurred: {exc}"
