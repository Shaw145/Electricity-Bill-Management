# ⚡ Electricity Bill Management System

A fully modular, production-style **CLI application** built in Python for managing electricity billing, customer accounts, payments, complaints, and administrative reporting. The system uses SQLite for persistent storage and follows a clean **CLI → Service → Repository** layered architecture.


<div align="center">

![Python](https://img.shields.io/badge/Python-3.11-blue)
![SQLite](https://img.shields.io/badge/Database-SQLite-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

</div>


## 📋 Table of Contents

- [About the Project](#about-the-project)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Installation & Running](#installation--running)
- [Demo Data — Login Credentials](#demo-data--login-credentials)
- [Project Structure](#project-structure)
- [Validation Rules](#validation-rules)
- [Payment Modes](#payment-modes)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

---

## About the Project

This system simulates a real-world electricity utility management platform where:
- **Customers** can view their bills, make payments, and register complaints.
- **Admins** can manage customers and bills, view reports, and handle complaints.

All data is stored in a local SQLite database (`data/electricity.db`) that is created and seeded automatically the first time you run the application.

---

## Features

### 👤 Customer
| Feature | Description |
|---|---|
| Registration | Full form with immediate field-by-field validation; back option available |
| Login / Logout | Secure SHA-256 hashed passwords |
| View Profile | Consumer ID, name, email, mobile, address, pincode, city, status |
| View Bills | All bills, unpaid bills, paid bills, total payable |
| Pay Bill | Debit Card, Credit Card, or UPI — with instant validation |
| Complaints | Register a complaint, view your complaints, check status by Complaint ID |
| Payment History | Full transaction history with receipt path |

### 🛠️ Admin
| Feature | Description |
|---|---|
| Manage Customers | Add, Update, Delete, Search (by ID/email/name/city) |
| Manage Bills | Add (with consumer existence check), Update, Delete, Search |
| View Unpaid Bills | All unpaid bills across all customers |
| Complaints Management | View all, search by consumer ID or complaint ID, update status, delete |
| Reports & Analytics | Dashboard, unpaid bills, payment history, complaint, customer, monthly revenue, avg bill by city |

### 💳 Payments
- **Debit Card / Credit Card** — 16-digit card number + 3-digit CVV, with immediate validation
- **UPI** — UPI ID in `localpart@provider` format (e.g. `name@okaxis`, `9876543210@upi`)
- 2% Payment Gateway charge on all transactions
- Auto-generated Transaction ID
- Receipt saved as `.txt` to `data/receipts/`

### 📑 Complaints
- 6 complaint types: Billing Issue, Voltage Issue, Frequent Power Cut, Street Light Issue, Meter Issue, Other
- Auto-derived category (Financial / Technical / Infrastructure / General)
- Status lifecycle: **Open → In Progress → Resolved → Closed**

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Database | SQLite 3 (built-in, zero installation required) |
| CLI Output | `colorama` (colors), `tabulate` (tables) |
| Password Security | SHA-256 hashing (`hashlib`, built-in) |
| Architecture | CLI → Service → Repository (3-layer) |

---

## Prerequisites

Make sure the following are installed on your system:

1. **Python 3.11 or higher**  
   Download: [Python Official Website](https://www.python.org/downloads/)

2. **pip** (comes bundled with Python)

3. **Required Python packages** — see [Installation](#installation--running)

---

## Installation & Running

### Step 1 — Clone or download the project

```bash
git clone https://github.com/Shaw145/Electricity-Bill-Management.git
```

Or download and extract the ZIP, then place the folder anywhere, e.g.:
```
C:\Users\YourName\Downloads\Electricity Bill Management\
```

### Step 2 — Open a terminal / command prompt

Navigate to the project root (the folder containing `main.py`):
```bash
cd "C:\Users\YourName\Downloads\Electricity Bill Management"
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

This installs `colorama` (coloured terminal output) and `tabulate` (formatted tables).

### Step 4 — Run the application

```bash
python main.py
```

> **First run:** The database is created automatically at `data/electricity.db` and seeded with 8 demo customers, bills, payments, and complaints. No manual setup needed.

---

## Demo Data — Login Credentials

Use the credentials below to explore the system without registering:

### Admin Account
| Field | Value |
|---|---|
| Username | `admin` |
| Password | `Admin@123` |

### Customer Accounts
| User ID | Password | Consumer ID | Name | City | Pincode |
|---|---|---|---|---|---|
| `user001` | `pass001` | `1234567890123` | Rajesh Kumar | Kolkata | 700016 |
| `user002` | `pass002` | `1234567890124` | Priya Sharma | Mumbai | 400001 |
| `user003` | `pass003` | `1234567890125` | Amit Singh | Delhi | 110001 |


### Sample Bill Numbers (for admin testing)
| Bill No. | Consumer | Month | Status |
|---|---|---|---|
| `10001` | Rajesh Kumar | January 2025 | Unpaid |
| `10011` | Rajesh Kumar | February 2025 | Unpaid |
| `10002` | Priya Sharma | January 2025 | Paid |
| `10003` | Amit Singh | January 2025 | Unpaid |
| `10005` | Vikram Rao | January 2025 | Unpaid |

---

## Project Structure

```
Electricity Bill Management/
├── main.py                    # Entry point — initializes DB and starts the menu
├── requirements.txt           # Python dependencies (colorama, tabulate)
├── README.md
│
├── data/
│   ├── electricity.db         # SQLite database (auto-created on first run)
│   ├── receipts/              # Payment receipts saved as .txt files
│   └── seed_data/             # Seed-related resources
│
└── src/
    ├── cli/                   # CLI menus (user interface layer)
    │   ├── menu.py            # Main menu router
    │   ├── auth_menu.py       # Register & Login
    │   ├── admin_menu.py      # Admin dashboard
    │   ├── customer_menu.py   # Customer dashboard
    │   ├── bill_menu.py       # Bill viewing & search
    │   ├── payment_menu.py    # Payment flow (Card + UPI)
    │   └── complaint_menu.py  # Complaint management
    │
    ├── services/              # Business logic layer
    │   ├── auth_service.py
    │   ├── billing_service.py
    │   ├── customer_service.py
    │   ├── payment_service.py
    │   ├── complaint_service.py
    │   └── report_service.py
    │
    ├── repositories/          # Data access layer (raw SQL)
    │   ├── customer_repo.py
    │   ├── bill_repo.py
    │   ├── payment_repo.py
    │   └── complaint_repo.py
    │
    ├── models/                # Data classes
    │   ├── customer.py
    │   ├── bill.py
    │   ├── payment.py
    │   └── complaint.py
    │
    ├── db/                    # Database setup
    │   ├── connection.py      # SQLite connection singleton + migrations
    │   ├── schema.sql         # Table definitions
    │   ├── init_db.py         # Schema initializer
    │   └── seed.py            # Demo data seeder
    │
    ├── utils/                 # Shared utilities
    │   ├── validators.py      # All input validation functions
    │   ├── helpers.py         # CLI print helpers, input prompts
    │   ├── constants.py       # App-wide constants
    │   ├── formatter.py       # Table formatter
    │   ├── file_export.py     # Receipt file generator
    │   └── id_generator.py    # Transaction/Complaint ID generators
    │
    └── exceptions/            # Custom exception classes
        ├── custom_exceptions.py
        └── error_handler.py
```

---

## Validation Rules

| Field | Rule |
|---|---|
| Consumer ID | Exactly 13 digits |
| Bill Number | Exactly 5 digits |
| Customer Name | Max 50 characters |
| Email | Valid `name@domain.tld` format, must be unique |
| Mobile Number | Exactly 10 digits |
| User ID | 5–20 characters, must be unique |
| Password | Max 30 characters, cannot be empty |
| Address | House/flat no. and street name only (city entered separately) |
| Pincode | Exactly 6 digits (e.g. `700001`) |
| UPI ID | Format: `localpart@provider` (e.g. `name@okaxis`) |
| Card Number | Min 16 digits (spaces/dashes allowed) |
| CVV | Min 3 digits |
| Due Date | `YYYY-MM-DD` format |
| Units Consumed | Non-negative number |
| Amount | Non-negative number |

> All validations are applied **immediately** field by field — you are notified right away and can re-enter the value. Most flows also support typing `back` to cancel and return to the previous menu.

---

## Payment Modes

| Mode | Details Required |
|---|---|
| **Debit Card** | 16-digit card number + CVV (3+ digits) |
| **Credit Card** | 16-digit card number + CVV (3+ digits) |
| **UPI** | UPI ID in format `name@provider` (e.g. `9876543210@upi`, `yourname@oksbi`) |

All modes include a **2% Payment Gateway charge** on top of the bill amount.  
A receipt `.txt` file is generated and saved in `data/receipts/` after every successful payment.

---

<!-- ## Contributing

Contributions, bug reports, and feature requests are welcome!

1. Fork the repository
2. Create your feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push to the branch: `git push origin feature/your-feature-name`
5. Open a Pull Request

Please ensure your code follows the existing layered architecture (CLI → Service → Repository) and includes proper input validation.

--- -->

## Final Notes

This project was built to simulate a real-world electricity billing and customer management system using a fully modular CLI architecture in Python.  
It demonstrates practical implementation of:

- Object-Oriented Programming (OOP)
- SQLite database integration
- Layered architecture
- Authentication & validation
- Payment processing
- Complaint management
- Reporting & analytics
- Exception handling
- File handling

The project is designed to be scalable, maintainable, and easy to extend with future enhancements such as GUI support, REST APIs, or cloud database integration.

---

## License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">
  <sub>Built with Python 🐍 | Powered by SQLite 🗄️</sub>
</div>
