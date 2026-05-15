"""Payment repository — raw SQL CRUD operations."""
from typing import List, Optional

from src.db.connection import get_connection
from src.models.payment import Payment


class PaymentRepository:

    def __init__(self):
        self.conn = get_connection()

    def create(self, p: Payment) -> None:
        self.conn.execute("""
            INSERT INTO payments
              (transaction_id, consumer_id, bill_number, payment_mode,
               card_last4, upi_id, pg_charge, total_payable, receipt_path)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (p.transaction_id, p.consumer_id, p.bill_number, p.payment_mode,
              p.card_last4, p.upi_id, p.pg_charge, p.total_payable, p.receipt_path))
        self.conn.commit()

    def find_by_consumer_id(self, consumer_id: str) -> List[Payment]:
        rows = self.conn.execute(
            "SELECT * FROM payments WHERE consumer_id = ? ORDER BY paid_at DESC",
            (consumer_id,)
        ).fetchall()
        return [Payment.from_row(r) for r in rows]

    def find_by_bill_number(self, bill_number: str) -> Optional[Payment]:
        row = self.conn.execute(
            "SELECT * FROM payments WHERE bill_number = ? ORDER BY paid_at DESC LIMIT 1",
            (bill_number,)
        ).fetchone()
        return Payment.from_row(row) if row else None

    def get_all(self) -> List[Payment]:
        rows = self.conn.execute(
            "SELECT * FROM payments ORDER BY paid_at DESC"
        ).fetchall()
        return [Payment.from_row(r) for r in rows]

    def total_revenue(self) -> float:
        row = self.conn.execute(
            "SELECT COALESCE(SUM(total_payable),0) AS total FROM payments"
        ).fetchone()
        return row["total"] if row else 0.0

    def monthly_revenue(self) -> list:
        """Returns list of (month, total_revenue) tuples."""
        rows = self.conn.execute("""
            SELECT strftime('%Y-%m', paid_at) AS month,
                   ROUND(SUM(total_payable),2) AS revenue
            FROM payments
            GROUP BY month
            ORDER BY month DESC
        """).fetchall()
        return [(r["month"], r["revenue"]) for r in rows]
