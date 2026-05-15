"""Payment CLI menu — Card (Debit/Credit) and UPI payment flows."""
from src.services.payment_service import PaymentService
from src.services.billing_service import BillingService
from src.utils.helpers import (
    print_header, print_success, print_error, print_info, print_separator,
    get_input, get_password, get_choice, press_enter, clear_screen, confirm,
)
from src.utils.formatter import format_table
from src.utils.validators import validate_card_number, validate_cvv, validate_upi_id
from src.exceptions.error_handler import handle_error

pay_svc = PaymentService()
bill_svc = BillingService()


def payment_menu(consumer_id: str):
    clear_screen()
    print_header("Pay Bill")

    # Show unpaid bills
    unpaid = bill_svc.get_unpaid_bills(consumer_id)
    if not unpaid:
        print_info("No unpaid bills found.")
        press_enter()
        return

    headers = ["#", "Bill No.", "Month", "Amount (Rs.)", "Due Date"]
    rows = [(i + 1, b.bill_number, b.bill_month, f"{b.payable_amount:.2f}", b.due_date)
            for i, b in enumerate(unpaid)]
    print(format_table(headers, rows))

    raw = get_input("\n  Enter # to pay (0 to cancel / go back): ")
    if not raw.isdigit() or int(raw) == 0:
        print_info("Payment cancelled. Returning to menu.")
        press_enter()
        return
    idx = int(raw) - 1
    if not (0 <= idx < len(unpaid)):
        print_error("Invalid selection.")
        press_enter()
        return

    bill = unpaid[idx]

    try:
        summary = pay_svc.get_payment_summary(bill.bill_number)
    except Exception as e:
        print_error(handle_error(e))
        press_enter()
        return

    # Show payment summary
    clear_screen()
    print_header("Payment Summary")
    print(f"\n  Bill Number   : {bill.bill_number}")
    print(f"  Bill Month    : {bill.bill_month}")
    print(f"  Bill Amount   : Rs. {bill.payable_amount:.2f}")
    print(f"  PG Charge (2%): Rs. {summary['pg_charge']:.2f}")
    print_separator()
    print(f"  Total Payable : Rs. {summary['total_payable']:.2f}")
    print_separator()

    # ── Choose payment mode ──────────────────────────────────────────
    payment_mode = get_choice(
        "\n  Payment Mode",
        ["Debit Card", "Credit Card", "UPI", "Cancel / Go Back"]
    )

    if payment_mode == "Cancel / Go Back":
        print_info("Payment cancelled. Returning to menu.")
        press_enter()
        return

    payment_data = {}

    # ── Card flow ────────────────────────────────────────────────────
    if payment_mode in ("Debit Card", "Credit Card"):
        print()

        # Card number with immediate validation
        while True:
            card_number = get_input("  Card Number (16 digits, spaces/dashes ok): ")
            ok, msg = validate_card_number(card_number)
            if ok:
                break
            print_error(msg)

        # CVV with immediate validation
        while True:
            cvv = get_password("  CVV (3+ digits)")
            ok, msg = validate_cvv(cvv)
            if ok:
                break
            print_error(msg)

        payment_data = {"card_number": card_number, "cvv": cvv}

    # ── UPI flow ─────────────────────────────────────────────────────
    elif payment_mode == "UPI":
        print()
        print_info("UPI ID format: yourname@provider")
        print_info("Examples      : rajesh@okaxis  |  9876543210@upi  |  user@oksbi")
        print()

        # UPI ID with immediate validation
        while True:
            upi_id = get_input("  Enter your UPI ID: ")
            ok, msg = validate_upi_id(upi_id)
            if ok:
                break
            print_error(msg)

        payment_data = {"upi_id": upi_id}

    # ── Confirm ──────────────────────────────────────────────────────
    print()
    if not confirm(f"  Confirm payment of Rs. {summary['total_payable']:.2f} via {payment_mode}?"):
        print_info("Payment cancelled.")
        press_enter()
        return

    # ── Process ──────────────────────────────────────────────────────
    try:
        payment = pay_svc.process_payment(
            bill.bill_number, consumer_id, payment_mode, payment_data
        )
        clear_screen()
        print_header("Payment Successful!")
        print(f"\n  Transaction ID : {payment.transaction_id}")
        print(f"  Bill Number    : {payment.bill_number}")
        print(f"  Mode           : {payment.payment_mode}")

        if payment.payment_mode == "UPI":
            print(f"  UPI ID         : {payment.upi_id}")
        else:
            print(f"  Card (Last 4)  : **** **** **** {payment.card_last4}")

        print(f"  Amount Paid    : Rs. {payment.total_payable:.2f}")
        print(f"  Paid At        : {payment.paid_at}")
        print_separator()
        print_info(f"Receipt saved at:\n        {payment.receipt_path}")
    except Exception as e:
        print_error(handle_error(e))

    press_enter()
