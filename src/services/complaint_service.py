"""Complaint management service."""
from typing import List

from src.repositories.complaint_repo import ComplaintRepository
from src.repositories.customer_repo import CustomerRepository
from src.models.complaint import Complaint
from src.utils import validators as V
from src.utils.constants import COMPLAINT_TYPE_CATEGORY, COMPLAINT_STATUSES
from src.utils.id_generator import generate_complaint_id
from src.exceptions.custom_exceptions import ValidationError, NotFoundError


class ComplaintService:

    def __init__(self):
        self.repo = ComplaintRepository()
        self.cust_repo = CustomerRepository()

    def register(self, data: dict) -> Complaint:
        if not self.cust_repo.consumer_id_exists(data["consumer_id"]):
            raise NotFoundError(f"Consumer ID {data['consumer_id']} not found.")

        ok, msg = V.validate_mobile_number(data.get("mobile_number", ""))
        if not ok:
            raise ValidationError(f"Mobile number: {msg}")

        ctype = data.get("complaint_type", "")
        if ctype not in COMPLAINT_TYPE_CATEGORY:
            raise ValidationError(f"Invalid complaint type: {ctype}")

        complaint = Complaint(
            complaint_id=generate_complaint_id(),
            consumer_id=data["consumer_id"],
            complaint_type=ctype,
            category=COMPLAINT_TYPE_CATEGORY[ctype],
            contact_person=data.get("contact_person", ""),
            landmark=data.get("landmark", ""),
            problem_description=data.get("problem_description", ""),
            mobile_number=data["mobile_number"],
            address=data.get("address", ""),
            status="Open",
        )
        self.repo.create(complaint)
        return complaint

    def get_by_consumer_id(self, consumer_id: str) -> List[Complaint]:
        return self.repo.find_by_consumer_id(consumer_id)

    def get_by_complaint_id(self, complaint_id: str) -> Complaint:
        c = self.repo.find_by_complaint_id(complaint_id)
        if not c:
            raise NotFoundError(f"Complaint {complaint_id} not found.")
        return c

    def get_all(self) -> List[Complaint]:
        return self.repo.get_all()

    def get_by_status(self, status: str) -> List[Complaint]:
        return self.repo.get_by_status(status)

    def count_active(self) -> int:
        return self.repo.count_active()

    def update_status(self, complaint_id: str, new_status: str) -> None:
        if new_status not in COMPLAINT_STATUSES:
            raise ValidationError(f"Allowed statuses: {', '.join(COMPLAINT_STATUSES)}")
        c = self.repo.find_by_complaint_id(complaint_id)
        if not c:
            raise NotFoundError(f"Complaint {complaint_id} not found.")
        self.repo.update_status(complaint_id, new_status)

    def delete(self, complaint_id: str) -> None:
        rows = self.repo.delete(complaint_id)
        if rows == 0:
            raise NotFoundError(f"Complaint {complaint_id} not found.")
