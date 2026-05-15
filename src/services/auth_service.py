"""
Authentication service — registration, login, session management.
"""
import hashlib

from src.db.connection import get_connection
from src.repositories.customer_repo import CustomerRepository
from src.models.customer import Customer
from src.utils import validators as V
from src.exceptions.custom_exceptions import (
    AuthError, ValidationError, DuplicateError,
)


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


class AuthService:
    """Manages login/logout and session state."""

    def __init__(self):
        self.conn = get_connection()
        self._session: dict = {}

    # ── Registration ─────────────────────────────────────────────

    def register(self, data: dict) -> Customer:
        repo = CustomerRepository()

        # Validate fields
        checks = [
            V.validate_consumer_id(data["consumer_id"]),
            V.validate_bill_number(data["bill_number"]),
            V.validate_customer_name(data["customer_name"]),
            V.validate_email(data["email"]),
            V.validate_mobile_number(data["mobile_number"]),
            V.validate_user_id(data["user_id"]),
            V.validate_password(data["password"]),
        ]
        for ok, msg in checks:
            if not ok:
                raise ValidationError(msg)

        if data["password"] != data["confirm_password"]:
            raise ValidationError("Passwords do not match.")

        if repo.email_exists(data["email"]):
            raise DuplicateError("Email is already registered.")
        if repo.consumer_id_exists(data["consumer_id"]):
            raise DuplicateError("Consumer ID is already registered.")

        # Check user_id unique
        existing = self.conn.execute(
            "SELECT id FROM users WHERE username = ?", (data["user_id"],)
        ).fetchone()
        if existing:
            raise DuplicateError("User ID is already taken.")

        # Create user record
        self.conn.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?,?,?)",
            (data["user_id"], _hash(data["password"]), "customer"),
        )
        self.conn.commit()

        # Create customer record
        customer = Customer(
            consumer_id=data["consumer_id"],
            bill_number=data["bill_number"],
            title=data.get("title", ""),
            customer_name=data["customer_name"],
            email=data["email"],
            mobile_country_code=data.get("mobile_country_code", "+91"),
            mobile_number=data["mobile_number"],
            user_id=data["user_id"],
            city=data.get("city", ""),
            address=data.get("address", ""),
            pincode=data.get("pincode", ""),
        )
        repo.create(customer)
        return customer

    # ── Login ────────────────────────────────────────────────────

    def login(self, username: str, password: str) -> dict:
        row = self.conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

        if not row or row["password_hash"] != _hash(password):
            raise AuthError("Invalid User ID or Password.")

        session = {"user_id": row["username"], "role": row["role"]}

        if row["role"] == "customer":
            repo = CustomerRepository()
            cust = repo.find_by_user_id(row["username"])
            if not cust:
                raise AuthError("Customer profile not found. Contact admin.")
            session["consumer_id"] = cust.consumer_id

        self._session = session
        return session

    # ── Logout ───────────────────────────────────────────────────

    def logout(self):
        self._session = {}

    # ── Session helpers ──────────────────────────────────────────

    def is_logged_in(self) -> bool:
        return bool(self._session)

    def get_session(self) -> dict:
        return self._session

    def is_admin(self) -> bool:
        return self._session.get("role") == "admin"

    def current_consumer_id(self) -> str:
        return self._session.get("consumer_id", "")

    def current_user_id(self) -> str:
        return self._session.get("user_id", "")
