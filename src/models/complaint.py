"""Complaint data model."""
from dataclasses import dataclass


@dataclass
class Complaint:
    complaint_id: str
    consumer_id: str
    complaint_type: str
    category: str
    status: str = "Open"
    contact_person: str = ""
    landmark: str = ""
    problem_description: str = ""
    mobile_number: str = ""
    address: str = ""
    created_at: str = ""
    updated_at: str = ""
    id: int = None

    @classmethod
    def from_row(cls, row) -> "Complaint":
        return cls(
            id=row["id"],
            complaint_id=row["complaint_id"],
            consumer_id=row["consumer_id"],
            complaint_type=row["complaint_type"],
            category=row["category"],
            contact_person=row["contact_person"] or "",
            landmark=row["landmark"] or "",
            problem_description=row["problem_description"] or "",
            mobile_number=row["mobile_number"] or "",
            address=row["address"] or "",
            status=row["status"] or "Open",
            created_at=row["created_at"] or "",
            updated_at=row["updated_at"] or "",
        )
