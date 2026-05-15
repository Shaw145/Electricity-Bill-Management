"""
Validation functions for all user inputs.
Each function returns (bool, error_message).
"""
import re
from datetime import datetime


def validate_consumer_id(value: str):
    if not value.isdigit() or len(value) != 13:
        return False, "Consumer ID must be exactly 13 digits."
    return True, ""


def validate_bill_number(value: str):
    if not value.isdigit() or len(value) != 5:
        return False, "Bill number must be exactly 5 digits."
    return True, ""


def validate_customer_name(value: str):
    if not value.strip():
        return False, "Customer name cannot be empty."
    if len(value.strip()) > 50:
        return False, "Customer name must be at most 50 characters."
    return True, ""


def validate_email(value: str):
    pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, value):
        return False, "Invalid email format."
    return True, ""


def validate_mobile_number(value: str):
    if not value.isdigit() or len(value) != 10:
        return False, "Mobile number must be exactly 10 digits."
    return True, ""


def validate_user_id(value: str):
    if not (5 <= len(value) <= 20):
        return False, "User ID must be between 5 and 20 characters."
    return True, ""


def validate_password(value: str):
    if not value:
        return False, "Password cannot be empty."
    if len(value) > 30:
        return False, "Password must be at most 30 characters."
    return True, ""


def validate_card_number(value: str):
    cleaned = value.replace(" ", "").replace("-", "")
    if not cleaned.isdigit() or len(cleaned) < 16:
        return False, "Card number must be at least 16 digits."
    return True, ""


def validate_card_holder_name(value: str):
    if len(value.strip()) < 10:
        return False, "Card holder name must be at least 10 characters."
    return True, ""


def validate_expiry(value: str):
    pattern = r'^(0[1-9]|1[0-2])\/\d{2}$'
    if not re.match(pattern, value):
        return False, "Expiry must be in MM/YY format."
    month, year = value.split('/')
    exp_year = int("20" + year)
    exp_month = int(month)
    now = datetime.now()
    if exp_year < now.year or (exp_year == now.year and exp_month < now.month):
        return False, "Card has expired."
    return True, ""


def validate_cvv(value: str):
    if not value.isdigit() or len(value) < 3:
        return False, "CVV must be at least 3 digits."
    return True, ""


def validate_units(value: str):
    try:
        u = float(value)
        if u < 0:
            raise ValueError
        return True, ""
    except ValueError:
        return False, "Units consumed must be a non-negative number."


def validate_amount(value: str):
    try:
        a = float(value)
        if a < 0:
            raise ValueError
        return True, ""
    except ValueError:
        return False, "Amount must be a non-negative number."


def validate_date(value: str):
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True, ""
    except ValueError:
        return False, "Date must be in YYYY-MM-DD format."


def validate_upi_id(value: str):
    """
    UPI IDs follow the format  localpart@provider
    e.g. name@okaxis, 9876543210@upi, user.name@oksbi
    """
    pattern = r'^[\w.\-+]+@[\w.]+$'
    if not re.match(pattern, value.strip()):
        return False, "Invalid UPI ID format. Expected format: name@provider  (e.g. yourname@okaxis)"
    return True, ""


def validate_pincode(value: str):
    """6-digit postal / PIN code (leading zero allowed, e.g. 011001)."""
    if not value.isdigit() or len(value) != 6:
        return False, "Pincode must be exactly 6 digits (e.g. 700001)."
    return True, ""


