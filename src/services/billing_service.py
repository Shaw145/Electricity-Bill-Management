"""Bill / billing business logic service."""
from typing import List

from src.repositories.bill_repo import BillRepository
from src.repositories.customer_repo import CustomerRepository
from src.models.bill import Bill
from src.utils import validators as V
from src.utils.constants import UNITS_RATE
from src.utils.id_generator import generate_bill_number
from src.exceptions.custom_exceptions import ValidationError, NotFoundError


class BillingService:

    def __init__(self):
        self.repo = BillRepository()
        self.cust_repo = CustomerRepository()

    def add_bill(self, data: dict) -> Bill:
        if not self.cust_repo.consumer_id_exists(data["consumer_id"]):
            raise NotFoundError(f"Consumer ID {data['consumer_id']} not found.")

        # Auto-generate a unique 5-digit bill number
        bill_number = generate_bill_number()
        while self.repo.bill_number_exists(bill_number):
            bill_number = generate_bill_number()

        ok, msg = V.validate_units(str(data.get("units_consumed", 0)))
        if not ok:
            raise ValidationError(msg)

        units = float(data.get("units_consumed", 0))
        due_amount = data.get("due_amount")
        if due_amount is None:
            due_amount = round(units * UNITS_RATE, 2)
        else:
            due_amount = float(due_amount)

        ok, msg = V.validate_date(data["due_date"])
        if not ok:
            raise ValidationError(msg)

        bill = Bill(
            bill_number=bill_number,
            consumer_id=data["consumer_id"],
            bill_month=data["bill_month"],
            units_consumed=units,
            due_amount=due_amount,
            payable_amount=float(data.get("payable_amount", due_amount)),
            due_date=data["due_date"],
            status="unpaid",
        )
        self.repo.create(bill)
        return bill

    def update_bill(self, bill_number: str, fields: dict) -> None:
        if not self.repo.find_by_bill_number(bill_number):
            raise NotFoundError(f"Bill {bill_number} not found.")
        allowed = {"due_amount", "payable_amount", "due_date", "status", "units_consumed", "bill_month"}
        update_dict = {k: v for k, v in fields.items() if k in allowed}
        self.repo.update(bill_number, update_dict)

    def delete_bill(self, bill_number: str) -> None:
        rows = self.repo.delete(bill_number)
        if rows == 0:
            raise NotFoundError(f"Bill {bill_number} not found.")

    def get_bills_by_consumer(self, consumer_id: str) -> List[Bill]:
        return self.repo.find_by_consumer_id(consumer_id)

    def get_unpaid_bills(self, consumer_id: str = None) -> List[Bill]:
        return self.repo.get_unpaid(consumer_id)

    def get_paid_bills(self, consumer_id: str = None) -> List[Bill]:
        return self.repo.get_paid(consumer_id)

    def get_all_bills(self) -> List[Bill]:
        return self.repo.get_all()

    def get_bill(self, bill_number: str) -> Bill:
        b = self.repo.find_by_bill_number(bill_number)
        if not b:
            raise NotFoundError(f"Bill {bill_number} not found.")
        return b

    def search_by_email(self, email: str) -> List[Bill]:
        ok, msg = V.validate_email(email)
        if not ok:
            raise ValidationError(msg)
        return self.repo.find_by_email(email)

    def total_payable(self, consumer_id: str) -> float:
        return self.repo.total_payable_by_consumer(consumer_id)
