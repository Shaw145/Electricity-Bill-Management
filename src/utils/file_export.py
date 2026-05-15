"""
Receipt file generation (saved to data/receipts/).
"""
import os
from datetime import datetime

# Resolve the data/receipts directory relative to this file's location
_BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RECEIPTS_DIR = os.path.join(_BASE, "data", "receipts")


def _ensure_dirs():
    os.makedirs(RECEIPTS_DIR, exist_ok=True)


def save_receipt(data: dict) -> str:
    """
    Save a payment receipt as a .txt file.

    Expected keys in `data`:
        transaction_id, consumer_id, bill_number, bill_month,
        customer_name, payment_mode,
        card_last4   (filled for card payments),
        upi_id       (filled for UPI payments),
        due_amount, pg_charge, total_payable, paid_at
    Returns the absolute path to the saved receipt file.
    """
    _ensure_dirs()
    filename = f"receipt_{data['transaction_id']}.txt"
    filepath = os.path.join(RECEIPTS_DIR, filename)

    mode = data.get("payment_mode", "N/A")

    # Build payment-mode-specific line
    if mode == "UPI":
        mode_detail_line = f"  UPI ID          : {data.get('upi_id', 'N/A')}"
    else:
        mode_detail_line = f"  Card (Last 4)   : **** **** **** {data.get('card_last4', 'N/A')}"

    lines = [
        "=" * 55,
        "      ELECTRICITY BILL PAYMENT RECEIPT",
        "=" * 55,
        f"  Transaction ID  : {data.get('transaction_id', 'N/A')}",
        f"  Consumer ID     : {data.get('consumer_id', 'N/A')}",
        f"  Customer Name   : {data.get('customer_name', 'N/A')}",
        f"  Bill Number     : {data.get('bill_number', 'N/A')}",
        f"  Bill Month      : {data.get('bill_month', 'N/A')}",
        "-" * 55,
        f"  Payment Mode    : {mode}",
        mode_detail_line,
        "-" * 55,
        f"  Bill Amount     : Rs. {float(data.get('due_amount', 0)):.2f}",
        f"  PG Charge (2%)  : Rs. {float(data.get('pg_charge', 0)):.2f}",
        f"  Total Paid      : Rs. {float(data.get('total_payable', 0)):.2f}",
        "-" * 55,
        f"  Paid At         : {data.get('paid_at', 'N/A')}",
        "=" * 55,
        "  Thank you for your payment!",
        "  PowerCo Electricity Services",
        "=" * 55,
    ]

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    return filepath
