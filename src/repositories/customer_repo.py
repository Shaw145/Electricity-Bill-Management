"""Customer repository — raw SQL CRUD operations."""
from datetime import datetime
from typing import Optional, List

from src.db.connection import get_connection
from src.models.customer import Customer


class CustomerRepository:

    def __init__(self):
        self.conn = get_connection()

    # ── Create ───────────────────────────────────────────────────

    def create(self, c: Customer) -> None:
        self.conn.execute("""
            INSERT INTO customers
              (consumer_id, bill_number, title, customer_name, email,
               mobile_country_code, mobile_number, user_id, status, city, address, pincode)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (c.consumer_id, c.bill_number, c.title, c.customer_name, c.email,
              c.mobile_country_code, c.mobile_number, c.user_id,
              c.status, c.city, c.address, c.pincode))
        self.conn.commit()

    # ── Read ─────────────────────────────────────────────────────

    def find_by_consumer_id(self, consumer_id: str) -> Optional[Customer]:
        row = self.conn.execute(
            "SELECT * FROM customers WHERE consumer_id = ?", (consumer_id,)
        ).fetchone()
        return Customer.from_row(row) if row else None

    def find_by_email(self, email: str) -> Optional[Customer]:
        row = self.conn.execute(
            "SELECT * FROM customers WHERE email = ?", (email,)
        ).fetchone()
        return Customer.from_row(row) if row else None

    def find_by_user_id(self, user_id: str) -> Optional[Customer]:
        row = self.conn.execute(
            "SELECT * FROM customers WHERE user_id = ?", (user_id,)
        ).fetchone()
        return Customer.from_row(row) if row else None

    def search_by_name(self, name: str) -> List[Customer]:
        rows = self.conn.execute(
            "SELECT * FROM customers WHERE customer_name LIKE ? ORDER BY customer_name",
            (f"%{name}%",)
        ).fetchall()
        return [Customer.from_row(r) for r in rows]

    def get_all(self) -> List[Customer]:
        rows = self.conn.execute(
            "SELECT * FROM customers ORDER BY created_at DESC"
        ).fetchall()
        return [Customer.from_row(r) for r in rows]

    def get_by_city(self, city: str) -> List[Customer]:
        rows = self.conn.execute(
            "SELECT * FROM customers WHERE city LIKE ? ORDER BY customer_name",
            (f"%{city}%",)
        ).fetchall()
        return [Customer.from_row(r) for r in rows]

    # ── Update ───────────────────────────────────────────────────

    def update(self, consumer_id: str, fields: dict) -> None:
        fields["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        set_clause = ", ".join(f"{k} = ?" for k in fields)
        values = list(fields.values()) + [consumer_id]
        self.conn.execute(
            f"UPDATE customers SET {set_clause} WHERE consumer_id = ?", values
        )
        self.conn.commit()

    # ── Delete ───────────────────────────────────────────────────

    def delete(self, consumer_id: str) -> int:
        cur = self.conn.execute(
            "DELETE FROM customers WHERE consumer_id = ?", (consumer_id,)
        )
        self.conn.commit()
        return cur.rowcount

    # ── Existence checks ─────────────────────────────────────────

    def email_exists(self, email: str) -> bool:
        row = self.conn.execute(
            "SELECT id FROM customers WHERE email = ?", (email,)
        ).fetchone()
        return row is not None

    def consumer_id_exists(self, consumer_id: str) -> bool:
        row = self.conn.execute(
            "SELECT id FROM customers WHERE consumer_id = ?", (consumer_id,)
        ).fetchone()
        return row is not None
