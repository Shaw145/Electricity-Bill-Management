"""Bill repository — raw SQL CRUD operations."""
from datetime import datetime
from typing import Optional, List

from src.db.connection import get_connection
from src.models.bill import Bill


class BillRepository:

    def __init__(self):
        self.conn = get_connection()

    # ── Create ───────────────────────────────────────────────────

    def create(self, b: Bill) -> None:
        self.conn.execute("""
            INSERT INTO bills
              (bill_number, consumer_id, bill_month, units_consumed,
               due_amount, payable_amount, due_date, status)
            VALUES (?,?,?,?,?,?,?,?)
        """, (b.bill_number, b.consumer_id, b.bill_month, b.units_consumed,
              b.due_amount, b.payable_amount, b.due_date, b.status))
        self.conn.commit()

    # ── Read ─────────────────────────────────────────────────────

    def find_by_bill_number(self, bill_number: str) -> Optional[Bill]:
        row = self.conn.execute(
            "SELECT * FROM bills WHERE bill_number = ?", (bill_number,)
        ).fetchone()
        return Bill.from_row(row) if row else None

    def find_by_consumer_id(self, consumer_id: str) -> List[Bill]:
        rows = self.conn.execute(
            "SELECT * FROM bills WHERE consumer_id = ? ORDER BY created_at DESC",
            (consumer_id,)
        ).fetchall()
        return [Bill.from_row(r) for r in rows]

    def find_by_email(self, email: str) -> List[Bill]:
        rows = self.conn.execute("""
            SELECT b.* FROM bills b
            JOIN customers c ON c.consumer_id = b.consumer_id
            WHERE c.email = ?
            ORDER BY b.created_at DESC
        """, (email,)).fetchall()
        return [Bill.from_row(r) for r in rows]

    def get_all(self) -> List[Bill]:
        rows = self.conn.execute(
            "SELECT * FROM bills ORDER BY created_at DESC"
        ).fetchall()
        return [Bill.from_row(r) for r in rows]

    def get_unpaid(self, consumer_id: str = None) -> List[Bill]:
        if consumer_id:
            rows = self.conn.execute(
                "SELECT * FROM bills WHERE status='unpaid' AND consumer_id=? ORDER BY due_date",
                (consumer_id,)
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM bills WHERE status='unpaid' ORDER BY due_date"
            ).fetchall()
        return [Bill.from_row(r) for r in rows]

    def get_paid(self, consumer_id: str = None) -> List[Bill]:
        if consumer_id:
            rows = self.conn.execute(
                "SELECT * FROM bills WHERE status='paid' AND consumer_id=? ORDER BY due_date DESC",
                (consumer_id,)
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM bills WHERE status='paid' ORDER BY due_date DESC"
            ).fetchall()
        return [Bill.from_row(r) for r in rows]

    # ── Update ───────────────────────────────────────────────────

    def update(self, bill_number: str, fields: dict) -> None:
        fields["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [bill_number]
        self.conn.execute(
            f"UPDATE bills SET {set_clause} WHERE bill_number = ?", values
        )
        self.conn.commit()

    def mark_paid(self, bill_number: str) -> None:
        self.update(bill_number, {"status": "paid"})

    # ── Delete ───────────────────────────────────────────────────

    def delete(self, bill_number: str) -> int:
        cur = self.conn.execute(
            "DELETE FROM bills WHERE bill_number = ?", (bill_number,)
        )
        self.conn.commit()
        return cur.rowcount

    # ── Aggregates ───────────────────────────────────────────────

    def total_payable_by_consumer(self, consumer_id: str) -> float:
        row = self.conn.execute(
            "SELECT COALESCE(SUM(payable_amount),0) AS total FROM bills WHERE consumer_id=? AND status='unpaid'",
            (consumer_id,)
        ).fetchone()
        return row["total"] if row else 0.0

    def bill_number_exists(self, bill_number: str) -> bool:
        row = self.conn.execute(
            "SELECT id FROM bills WHERE bill_number = ?", (bill_number,)
        ).fetchone()
        return row is not None
