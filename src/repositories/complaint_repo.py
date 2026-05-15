"""Complaint repository — raw SQL CRUD operations."""
from datetime import datetime
from typing import List, Optional

from src.db.connection import get_connection
from src.models.complaint import Complaint


class ComplaintRepository:

    def __init__(self):
        self.conn = get_connection()

    def create(self, c: Complaint) -> None:
        self.conn.execute("""
            INSERT INTO complaints
              (complaint_id, consumer_id, complaint_type, category,
               contact_person, landmark, problem_description,
               mobile_number, address, status)
            VALUES (?,?,?,?,?,?,?,?,?,?)
        """, (c.complaint_id, c.consumer_id, c.complaint_type, c.category,
              c.contact_person, c.landmark, c.problem_description,
              c.mobile_number, c.address, c.status))
        self.conn.commit()

    def find_by_complaint_id(self, complaint_id: str) -> Optional[Complaint]:
        row = self.conn.execute(
            "SELECT * FROM complaints WHERE complaint_id = ?", (complaint_id,)
        ).fetchone()
        return Complaint.from_row(row) if row else None

    def find_by_consumer_id(self, consumer_id: str) -> List[Complaint]:
        rows = self.conn.execute(
            "SELECT * FROM complaints WHERE consumer_id = ? ORDER BY created_at DESC",
            (consumer_id,)
        ).fetchall()
        return [Complaint.from_row(r) for r in rows]

    def get_all(self) -> List[Complaint]:
        rows = self.conn.execute(
            "SELECT * FROM complaints ORDER BY created_at DESC"
        ).fetchall()
        return [Complaint.from_row(r) for r in rows]

    def get_by_status(self, status: str) -> List[Complaint]:
        rows = self.conn.execute(
            "SELECT * FROM complaints WHERE status = ? ORDER BY created_at DESC",
            (status,)
        ).fetchall()
        return [Complaint.from_row(r) for r in rows]

    def count_active(self) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) AS cnt FROM complaints WHERE status NOT IN ('Resolved','Closed')"
        ).fetchone()
        return row["cnt"] if row else 0

    def update_status(self, complaint_id: str, status: str) -> int:
        cur = self.conn.execute(
            "UPDATE complaints SET status=?, updated_at=? WHERE complaint_id=?",
            (status, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), complaint_id)
        )
        self.conn.commit()
        return cur.rowcount

    def delete(self, complaint_id: str) -> int:
        cur = self.conn.execute(
            "DELETE FROM complaints WHERE complaint_id = ?", (complaint_id,)
        )
        self.conn.commit()
        return cur.rowcount
