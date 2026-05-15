# ─────────────────────────────────────────────
# Application-wide constants
# ─────────────────────────────────────────────

# Payment Gateway charge rate (2%)
PG_CHARGE_RATE = 0.02

# Electricity rate per unit (₹ per kWh)
UNITS_RATE = 5.0

# Admin default credentials (seeded on first run)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin@123"

# Allowed titles
TITLES = ["Mr.", "Mrs.", "Ms.", "Dr.", "Prof."]

# Mobile country codes
MOBILE_COUNTRY_CODES = ["+91", "+1", "+44", "+61", "+971"]

# Complaint types mapped to category
COMPLAINT_TYPE_CATEGORY = {
    "Billing Issue":        "Financial",
    "Voltage Issue":        "Technical",
    "Frequent Power Cut":   "Technical",
    "Street Light Issue":   "Infrastructure",
    "Meter Issue":          "Technical",
    "Other":                "General",
}

COMPLAINT_TYPES = list(COMPLAINT_TYPE_CATEGORY.keys())

# Complaint lifecycle statuses
COMPLAINT_STATUSES = ["Open", "In Progress", "Resolved", "Closed"]

# Bill statuses
BILL_STATUSES = ["unpaid", "paid"]

# Customer statuses
CUSTOMER_STATUSES = ["active", "inactive"]
