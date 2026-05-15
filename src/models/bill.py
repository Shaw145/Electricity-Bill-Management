"""Bill data model."""
from dataclasses import dataclass


@dataclass
class Bill:
    bill_number: str
    consumer_id: str
    bill_month: str
    due_amount: float
    payable_amount: float
    due_date: str
    units_consumed: float = 0.0
    status: str = "unpaid"
    created_at: str = ""
    updated_at: str = ""
    id: int = None

    @classmethod
    def from_row(cls, row) -> "Bill":
        return cls(
            id=row["id"],
            bill_number=row["bill_number"],
            consumer_id=row["consumer_id"],
            bill_month=row["bill_month"],
            units_consumed=row["units_consumed"] or 0.0,
            due_amount=row["due_amount"],
            payable_amount=row["payable_amount"],
            due_date=row["due_date"],
            status=row["status"] or "unpaid",
            created_at=row["created_at"] or "",
            updated_at=row["updated_at"] or "",
        )
