"""Customer business logic service."""
from typing import List

from src.repositories.customer_repo import CustomerRepository
from src.models.customer import Customer
from src.utils import validators as V
from src.exceptions.custom_exceptions import ValidationError, NotFoundError, DuplicateError


class CustomerService:

    def __init__(self):
        self.repo = CustomerRepository()

    def get_profile(self, consumer_id: str) -> Customer:
        c = self.repo.find_by_consumer_id(consumer_id)
        if not c:
            raise NotFoundError(f"No customer found with Consumer ID: {consumer_id}")
        return c

    def get_all(self) -> List[Customer]:
        return self.repo.get_all()

    def search_by_consumer_id(self, consumer_id: str) -> Customer:
        c = self.repo.find_by_consumer_id(consumer_id)
        if not c:
            raise NotFoundError(f"No customer found with Consumer ID: {consumer_id}")
        return c

    def search_by_email(self, email: str) -> Customer:
        ok, msg = V.validate_email(email)
        if not ok:
            raise ValidationError(msg)
        c = self.repo.find_by_email(email)
        if not c:
            raise NotFoundError(f"No customer found with email: {email}")
        return c

    def search_by_name(self, name: str) -> List[Customer]:
        return self.repo.search_by_name(name)

    def get_by_city(self, city: str) -> List[Customer]:
        return self.repo.get_by_city(city)

    def update(self, consumer_id: str, fields: dict) -> None:
        c = self.repo.find_by_consumer_id(consumer_id)
        if not c:
            raise NotFoundError(f"Consumer ID {consumer_id} not found.")

        allowed = {"email", "mobile_number", "address", "city", "pincode", "status", "title", "customer_name"}
        update_dict = {}
        for key, val in fields.items():
            if key not in allowed:
                continue
            if key == "email":
                ok, msg = V.validate_email(val)
                if not ok:
                    raise ValidationError(msg)
                if self.repo.email_exists(val) and c.email != val:
                    raise DuplicateError("Email is already in use.")
            if key == "mobile_number":
                ok, msg = V.validate_mobile_number(val)
                if not ok:
                    raise ValidationError(msg)
            if key == "pincode":
                ok, msg = V.validate_pincode(val)
                if not ok:
                    raise ValidationError(msg)
            update_dict[key] = val

        self.repo.update(consumer_id, update_dict)

    def delete(self, consumer_id: str) -> None:
        rows = self.repo.delete(consumer_id)
        if rows == 0:
            raise NotFoundError(f"Consumer ID {consumer_id} not found.")
