"""Reporting and analytics service."""
from src.db.connection import get_connection


class ReportService:

    def __init__(self):
        self.conn = get_connection()

    def unpaid_bills_report(self) -> list:
        """Returns rows of (consumer_id, customer_name, bill_number, bill_month, payable_amount, due_date)."""
        rows = self.conn.execute("""
            SELECT b.consumer_id, c.customer_name, b.bill_number,
                   b.bill_month, b.payable_amount, b.due_date
            FROM bills b
            JOIN customers c ON c.consumer_id = b.consumer_id
            WHERE b.status = 'unpaid'
            ORDER BY b.due_date
        """).fetchall()
        return [dict(r) for r in rows]

    def payment_history_report(self) -> list:
        rows = self.conn.execute("""
            SELECT p.transaction_id, p.consumer_id, c.customer_name,
                   p.bill_number, p.payment_mode, p.total_payable, p.paid_at
            FROM payments p
            JOIN customers c ON c.consumer_id = p.consumer_id
            ORDER BY p.paid_at DESC
        """).fetchall()
        return [dict(r) for r in rows]

    def complaint_report(self) -> list:
        rows = self.conn.execute("""
            SELECT co.complaint_id, co.consumer_id, c.customer_name,
                   co.complaint_type, co.status, co.created_at
            FROM complaints co
            JOIN customers c ON c.consumer_id = co.consumer_id
            ORDER BY co.created_at DESC
        """).fetchall()
        return [dict(r) for r in rows]

    def customer_report(self) -> list:
        rows = self.conn.execute("""
            SELECT consumer_id, customer_name, email, city, status, created_at
            FROM customers ORDER BY created_at DESC
        """).fetchall()
        return [dict(r) for r in rows]

    def monthly_revenue(self) -> list:
        rows = self.conn.execute("""
            SELECT strftime('%Y-%m', paid_at) AS month,
                   COUNT(*) AS transactions,
                   ROUND(SUM(total_payable), 2) AS revenue
            FROM payments
            GROUP BY month
            ORDER BY month DESC
        """).fetchall()
        return [dict(r) for r in rows]

    def avg_bill_by_city(self) -> list:
        rows = self.conn.execute("""
            SELECT c.city,
                   COUNT(b.id) AS total_bills,
                   ROUND(AVG(b.due_amount), 2) AS avg_amount
            FROM bills b
            JOIN customers c ON c.consumer_id = b.consumer_id
            WHERE c.city IS NOT NULL AND c.city != ''
            GROUP BY c.city
            ORDER BY avg_amount DESC
        """).fetchall()
        return [dict(r) for r in rows]

    def totals(self) -> dict:
        total_paid = self.conn.execute(
            "SELECT COALESCE(SUM(total_payable),0) AS t FROM payments"
        ).fetchone()["t"]
        total_unpaid = self.conn.execute(
            "SELECT COALESCE(SUM(payable_amount),0) AS t FROM bills WHERE status='unpaid'"
        ).fetchone()["t"]
        active_complaints = self.conn.execute(
            "SELECT COUNT(*) AS c FROM complaints WHERE status NOT IN ('Resolved','Closed')"
        ).fetchone()["c"]
        total_customers = self.conn.execute("SELECT COUNT(*) AS c FROM customers").fetchone()["c"]
        total_bills = self.conn.execute("SELECT COUNT(*) AS c FROM bills").fetchone()["c"]
        return {
            "total_paid":       round(total_paid, 2),
            "total_unpaid":     round(total_unpaid, 2),
            "active_complaints": active_complaints,
            "total_customers":  total_customers,
            "total_bills":      total_bills,
        }
