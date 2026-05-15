"""
Seed the database with comprehensive demo data.
This is idempotent — safe to run multiple times (skips existing records).
"""
import hashlib
from src.db.connection import get_connection
from src.utils.constants import ADMIN_USERNAME, ADMIN_PASSWORD
from src.utils.id_generator import generate_complaint_id


def _hash(p: str) -> str:
    return hashlib.sha256(p.encode()).hexdigest()


def seed_data():
    conn = get_connection()
    cur = conn.cursor()

    # ──────────────────────────────────────────────
    # 1. USERS  (admin + 8 customers)
    # ──────────────────────────────────────────────
    users = [
        (ADMIN_USERNAME,  _hash(ADMIN_PASSWORD), "admin"),
        ("user001", _hash("pass001"), "customer"),
        ("user002", _hash("pass002"), "customer"),
        ("user003", _hash("pass003"), "customer"),
        ("user004", _hash("pass004"), "customer"),
        ("user005", _hash("pass005"), "customer"),
        ("user006", _hash("pass006"), "customer"),
        ("user007", _hash("pass007"), "customer"),
        ("user008", _hash("pass008"), "customer"),
    ]
    for u in users:
        cur.execute("SELECT id FROM users WHERE username=?", (u[0],))
        if not cur.fetchone():
            cur.execute("INSERT INTO users (username,password_hash,role) VALUES (?,?,?)", u)

    # ──────────────────────────────────────────────
    # 2. CUSTOMERS
    #    (consumer_id, bill_number, title, name, email,
    #     mob_code, mobile, user_id, status, city, address, pincode)
    # ──────────────────────────────────────────────
    customers = [
        ("1234567890123","10001","Mr.", "Rajesh Kumar",    "rajesh@example.com", "+91","9876543210","user001","active",  "Kolkata", "123 Park Street",        "700016"),
        ("1234567890124","10002","Mrs.","Priya Sharma",    "priya@example.com",  "+91","9876543211","user002","active",  "Mumbai",  "45 MG Road",              "400001"),
        ("1234567890125","10003","Mr.", "Amit Singh",      "amit@example.com",   "+91","9876543212","user003","active",  "Delhi",   "78 Ring Road",            "110001"),
        ("1234567890126","10004","Ms.", "Sunita Patel",    "sunita@example.com", "+91","9876543213","user004","active",  "Mumbai",  "22 Bandra West",          "400050"),
        ("1234567890127","10005","Mr.", "Vikram Rao",      "vikram@example.com", "+91","9000000001","user005","active",  "Chennai", "55 Anna Nagar",           "600040"),
        ("1234567890128","10006","Mrs.","Deepa Nair",      "deepa@example.com",  "+91","9000000002","user006","active",  "Kolkata", "88 Salt Lake",            "700091"),
        ("1234567890129","10007","Dr.", "Suresh Verma",    "suresh@example.com", "+91","9000000003","user007","active",  "Delhi",   "12 Connaught Place",     "110001"),
        ("1234567890130","10008","Ms.", "Ananya Das",      "ananya@example.com", "+91","9000000004","user008","inactive","Chennai", "34 T Nagar",              "600017"),
    ]
    for c in customers:
        cur.execute("SELECT id FROM customers WHERE consumer_id=?", (c[0],))
        if not cur.fetchone():
            cur.execute("""
                INSERT INTO customers
                  (consumer_id,bill_number,title,customer_name,email,
                   mobile_country_code,mobile_number,user_id,status,city,address,pincode)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """, c)

    # ──────────────────────────────────────────────
    # 3. BILLS
    #    (bill_number, consumer_id, bill_month, units,
    #     due_amount, payable_amount, due_date, status)
    # ──────────────────────────────────────────────
    bills = [
        # Rajesh Kumar (user001) — 3 bills, 2 unpaid
        ("10001","1234567890123","January 2025",  150, 750.00,  750.00,  "2025-02-28","unpaid"),
        ("10011","1234567890123","February 2025", 180, 900.00,  900.00,  "2025-03-31","unpaid"),
        ("10012","1234567890123","March 2025",    95,  475.00,  475.00,  "2025-04-30","paid"),

        # Priya Sharma (user002) — 2 bills, 1 paid
        ("10002","1234567890124","January 2025",  200,1000.00, 1000.00,  "2025-02-28","paid"),
        ("10013","1234567890124","February 2025", 215,1075.00, 1075.00,  "2025-03-31","unpaid"),

        # Amit Singh (user003) — 3 bills, all unpaid
        ("10003","1234567890125","January 2025",  120, 600.00,  600.00,  "2025-02-28","unpaid"),
        ("10014","1234567890125","February 2025", 135, 675.00,  675.00,  "2025-03-31","unpaid"),
        ("10015","1234567890125","March 2025",    110, 550.00,  550.00,  "2025-04-30","unpaid"),

        # Sunita Patel (user004) — 2 bills, 1 paid
        ("10004","1234567890126","January 2025",  300,1500.00, 1500.00,  "2025-02-28","unpaid"),
        ("10016","1234567890126","February 2025", 280,1400.00, 1400.00,  "2025-03-31","paid"),

        # Vikram Rao (user005) — 2 bills, both unpaid
        ("10005","1234567890127","January 2025",  400,2000.00, 2000.00,  "2025-02-28","unpaid"),
        ("10017","1234567890127","February 2025", 360,1800.00, 1800.00,  "2025-03-31","unpaid"),

        # Deepa Nair (user006) — 2 bills, 1 paid
        ("10006","1234567890128","January 2025",  90,  450.00,  450.00,  "2025-02-28","paid"),
        ("10018","1234567890128","February 2025", 105, 525.00,  525.00,  "2025-03-31","unpaid"),

        # Suresh Verma (user007) — 1 bill, unpaid
        ("10007","1234567890129","January 2025",  250,1250.00, 1250.00,  "2025-02-28","unpaid"),

        # Ananya Das (user008, inactive) — 1 overdue unpaid bill
        ("10008","1234567890130","December 2024", 170, 850.00,  850.00,  "2025-01-31","unpaid"),
    ]
    for b in bills:
        cur.execute("SELECT id FROM bills WHERE bill_number=?", (b[0],))
        if not cur.fetchone():
            cur.execute("""
                INSERT INTO bills
                  (bill_number,consumer_id,bill_month,units_consumed,
                   due_amount,payable_amount,due_date,status)
                VALUES (?,?,?,?,?,?,?,?)
            """, b)

    # ──────────────────────────────────────────────
    # 4. PAYMENTS  (for every bill marked 'paid')
    #    (transaction_id, consumer_id, bill_number,
    #     payment_mode, card_last4, pg_charge, total_payable, receipt_path)
    # ──────────────────────────────────────────────
    payments = [
        # Rajesh — March paid
        ("TXN-SEED000000001","1234567890123","10012","Debit Card", "1234", 9.50,  484.50,  ""),
        # Priya — Jan paid
        ("TXN-SEED000000002","1234567890124","10002","Credit Card","5678",20.00, 1020.00,  ""),
        # Sunita — Feb paid
        ("TXN-SEED000000003","1234567890126","10016","Debit Card", "9012",28.00, 1428.00,  ""),
        # Deepa — Jan paid
        ("TXN-SEED000000004","1234567890128","10006","Credit Card","3456", 9.00,  459.00,  ""),
    ]
    for p in payments:
        cur.execute("SELECT id FROM payments WHERE transaction_id=?", (p[0],))
        if not cur.fetchone():
            cur.execute("""
                INSERT INTO payments
                  (transaction_id,consumer_id,bill_number,payment_mode,
                   card_last4,pg_charge,total_payable,receipt_path)
                VALUES (?,?,?,?,?,?,?,?)
            """, p)

    # ──────────────────────────────────────────────
    # 5. COMPLAINTS  (one of every type)
    # ──────────────────────────────────────────────
    complaints = [
        ("1234567890123","Billing Issue",      "Financial",     "Rajesh Kumar",  "Near Metro Station",      "9876543210","123 Park Street","Bill amount looks incorrect for Jan 2025",    "Open"),
        ("1234567890124","Voltage Issue",       "Technical",     "Priya Sharma",  "MG Road Junction",        "9876543211","45 MG Road",    "Frequent voltage fluctuations every evening",  "In Progress"),
        ("1234567890125","Frequent Power Cut",  "Technical",     "Amit Singh",    "Near Ring Road flyover",  "9876543212","78 Ring Road",  "Power cut daily 6–8 PM since last 2 weeks",   "Open"),
        ("1234567890126","Street Light Issue",  "Infrastructure","Sunita Patel",  "Bandra West signal",      "9876543213","22 Bandra West","Street light at corner not working for 3 days","Open"),
        ("1234567890127","Meter Issue",         "Technical",     "Vikram Rao",    "Near Anna Nagar park",    "9000000001","55 Anna Nagar", "Meter reading appears frozen since Feb",       "Resolved"),
        ("1234567890128","Other",               "General",       "Deepa Nair",    "Salt Lake Sector 5 gate", "9000000002","88 Salt Lake",  "New connection request not processed yet",    "Closed"),
    ]
    for comp in complaints:
        cur.execute(
            "SELECT id FROM complaints WHERE consumer_id=? AND complaint_type=?",
            (comp[0], comp[1])
        )
        if not cur.fetchone():
            cid = generate_complaint_id()
            cur.execute("""
                INSERT INTO complaints
                  (complaint_id,consumer_id,complaint_type,category,
                   contact_person,landmark,mobile_number,address,problem_description,status)
                VALUES (?,?,?,?,?,?,?,?,?,?)
            """, (cid, comp[0], comp[1], comp[2], comp[3],
                  comp[4], comp[5], comp[6], comp[7], comp[8]))

    conn.commit()


if __name__ == "__main__":
    seed_data()
    print("Demo data seeded successfully.")
