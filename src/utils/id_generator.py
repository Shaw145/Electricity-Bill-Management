"""
Unique ID generators for transactions, complaints, etc.
"""
import uuid
import random


def generate_transaction_id() -> str:
    """Generate a unique transaction ID like TXN-A1B2C3D4E5F6."""
    return "TXN-" + uuid.uuid4().hex[:12].upper()


def generate_complaint_id() -> str:
    """Generate a unique complaint ID like CMP-A1B2C3D4."""
    return "CMP-" + uuid.uuid4().hex[:8].upper()


def generate_bill_number() -> str:
    """Generate a random 5-digit bill number."""
    return str(random.randint(10000, 99999))
