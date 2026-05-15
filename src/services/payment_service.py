"""
Payment service.
Supports: Debit Card, Credit Card, UPI.
Card validation: card number (16 digits) + CVV (3+ digits).
UPI validation: UPI ID format (localpart@provider).
"""
from datetime import datetime

from src.repositories.bill_repo import BillRepository
from src.repositories.payment_repo import PaymentRepository
from src.repositories.customer_repo import CustomerRepository
from src.models.payment import Payment
from src.utils import validators as V
from src.utils.constants import PG_CHARGE_RATE
from src.utils.id_generator import generate_transaction_id
from src.utils.file_export import save_receipt
from src.exceptions.custom_exceptions import ValidationError, NotFoundError, PaymentError


class PaymentService:

    def __init__(self):
        self.bill_repo = BillRepository()
        self.pay_repo = PaymentRepository()
        self.cust_repo = CustomerRepository()

    def get_payment_summary(self, bill_number: str) -> dict:
        """Return bill + PG charge + total before payment."""
        bill = self.bill_repo.find_by_bill_number(bill_number)
        if not bill:
            raise NotFoundError(f"Bill {bill_number} not found.")
        if bill.status == "paid":
            raise PaymentError(f"Bill {bill_number} is already paid.")

        pg_charge = round(bill.payable_amount * PG_CHARGE_RATE, 2)
        total = round(bill.payable_amount + pg_charge, 2)
        return {"bill": bill, "pg_charge": pg_charge, "total_payable": total}

    def process_payment(self, bill_number: str, consumer_id: str,
                        payment_mode: str, payment_data: dict) -> Payment:
        """
        Validate payment details and process the transaction.

        payment_data keys:
          - For card modes: card_number, cvv
          - For UPI:        upi_id
        """
        card_last4 = ""
        upi_id = ""

        if payment_mode in ("Debit Card", "Credit Card"):
            ok, msg = V.validate_card_number(payment_data["card_number"])
            if not ok:
                raise ValidationError(f"Card number: {msg}")

            ok, msg = V.validate_cvv(payment_data["cvv"])
            if not ok:
                raise ValidationError(f"CVV: {msg}")

            card_last4 = payment_data["card_number"].replace(" ", "").replace("-", "")[-4:]

        elif payment_mode == "UPI":
            ok, msg = V.validate_upi_id(payment_data["upi_id"])
            if not ok:
                raise ValidationError(f"UPI ID: {msg}")
            upi_id = payment_data["upi_id"].strip()

        else:
            raise ValidationError(f"Unknown payment mode: {payment_mode}")

        summary = self.get_payment_summary(bill_number)
        bill = summary["bill"]
        txn_id = generate_transaction_id()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cust = self.cust_repo.find_by_consumer_id(consumer_id)
        customer_name = cust.customer_name if cust else "N/A"

        receipt_data = {
            "transaction_id": txn_id,
            "consumer_id":    consumer_id,
            "customer_name":  customer_name,
            "bill_number":    bill_number,
            "bill_month":     bill.bill_month,
            "payment_mode":   payment_mode,
            "card_last4":     card_last4,
            "upi_id":         upi_id,
            "due_amount":     bill.payable_amount,
            "pg_charge":      summary["pg_charge"],
            "total_payable":  summary["total_payable"],
            "paid_at":        now_str,
        }

        receipt_path = save_receipt(receipt_data)

        payment = Payment(
            transaction_id=txn_id,
            consumer_id=consumer_id,
            bill_number=bill_number,
            payment_mode=payment_mode,
            card_last4=card_last4,
            upi_id=upi_id,
            pg_charge=summary["pg_charge"],
            total_payable=summary["total_payable"],
            receipt_path=receipt_path,
        )
        self.pay_repo.create(payment)
        self.bill_repo.mark_paid(bill_number)
        return payment

    def get_payment_history(self, consumer_id: str):
        return self.pay_repo.find_by_consumer_id(consumer_id)
