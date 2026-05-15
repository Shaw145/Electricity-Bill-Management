"""Payment data model."""
from dataclasses import dataclass


@dataclass
class Payment:
    transaction_id: str
    consumer_id: str
    bill_number: str
    payment_mode: str
    total_payable: float
    card_last4: str = ""
    upi_id: str = ""
    pg_charge: float = 0.0
    paid_at: str = ""
    receipt_path: str = ""
    id: int = None

    @classmethod
    def from_row(cls, row) -> "Payment":
        return cls(
            id=row["id"],
            transaction_id=row["transaction_id"],
            consumer_id=row["consumer_id"],
            bill_number=row["bill_number"],
            payment_mode=row["payment_mode"],
            card_last4=row["card_last4"] or "",
            upi_id=row["upi_id"] if "upi_id" in row.keys() else "",
            pg_charge=row["pg_charge"] or 0.0,
            total_payable=row["total_payable"],
            paid_at=row["paid_at"] or "",
            receipt_path=row["receipt_path"] or "",
        )
