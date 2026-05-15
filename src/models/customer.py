"""Customer data model."""
from dataclasses import dataclass, field


@dataclass
class Customer:
    consumer_id: str
    bill_number: str
    customer_name: str
    email: str
    mobile_number: str
    user_id: str
    title: str = ""
    mobile_country_code: str = "+91"
    status: str = "active"
    city: str = ""
    address: str = ""
    pincode: str = ""
    created_at: str = ""
    updated_at: str = ""
    id: int = None

    @classmethod
    def from_row(cls, row) -> "Customer":
        return cls(
            id=row["id"],
            consumer_id=row["consumer_id"],
            bill_number=row["bill_number"],
            title=row["title"] or "",
            customer_name=row["customer_name"],
            email=row["email"],
            mobile_country_code=row["mobile_country_code"] or "+91",
            mobile_number=row["mobile_number"],
            user_id=row["user_id"],
            status=row["status"] or "active",
            city=row["city"] or "",
            address=row["address"] or "",
            pincode=row["pincode"] if "pincode" in row.keys() else "",
            created_at=row["created_at"] or "",
            updated_at=row["updated_at"] or "",
        )
