"""Customer dashboard CLI menu."""
from src.services.customer_service import CustomerService
from src.services.auth_service import AuthService
from src.utils.helpers import (
    print_header, print_success, print_error, print_info, print_menu,
    get_input, press_enter, clear_screen, confirm,
)
from src.utils.formatter import format_table
from src.exceptions.error_handler import handle_error


def _show_profile(consumer_id: str):
    svc = CustomerService()
    try:
        c = svc.get_profile(consumer_id)
        print_header("My Profile")
        rows = [
            ("Consumer ID",     c.consumer_id),
            ("Name",            f"{c.title} {c.customer_name}"),
            ("Email",           c.email),
            ("Mobile",          f"{c.mobile_country_code} {c.mobile_number}"),
            ("Address",         c.address),
            ("Pincode",         c.pincode),
            ("City",            c.city),
            ("Account Status",  c.status),
            ("Member Since",    c.created_at[:10] if c.created_at else "N/A"),
        ]
        for label, val in rows:
            print(f"  {label:<20}: {val}")
    except Exception as e:
        print_error(handle_error(e))


def customer_menu(auth: AuthService):
    """Main loop for the customer dashboard."""
    from src.cli.bill_menu import customer_bill_menu
    from src.cli.payment_menu import payment_menu
    from src.cli.complaint_menu import complaint_menu

    options = [
        "View Profile",
        "View Bills",
        "Pay Bill",
        "Register Complaint",
        "Check Complaint Status",
        "Payment History",
        "Logout",
    ]

    while True:
        clear_screen()
        session = auth.get_session()
        consumer_id = session.get("consumer_id", "")
        print_menu(f"Customer Dashboard — {session.get('user_id','')}", options)

        choice = get_input("Enter choice: ")
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            print_error("Invalid choice.")
            press_enter()
            continue

        choice = int(choice)

        if choice == 1:
            clear_screen()
            _show_profile(consumer_id)
            press_enter()

        elif choice == 2:
            customer_bill_menu(consumer_id)

        elif choice == 3:
            payment_menu(consumer_id)

        elif choice == 4:
            complaint_menu(consumer_id, is_admin=False)

        elif choice == 5:
            _check_complaint_status(consumer_id)

        elif choice == 6:
            _payment_history(consumer_id)

        elif choice == 7:
            auth.logout()
            print_info("You have been logged out.")
            press_enter()
            break


def _check_complaint_status(consumer_id: str):
    from src.services.complaint_service import ComplaintService
    svc = ComplaintService()
    clear_screen()
    print_header("Complaint Status")
    print("  [1] Search by Complaint ID")
    print("  [2] View all my complaints")
    print()
    choice = get_input("Enter choice: ", required=False)

    if choice == "1":
        cid = get_input("Complaint ID: ")
        try:
            c = svc.get_by_complaint_id(cid)
            _print_complaint(c)
        except Exception as e:
            print_error(handle_error(e))
    else:
        complaints = svc.get_by_consumer_id(consumer_id)
        if not complaints:
            print_info("No complaints found.")
        else:
            headers = ["Complaint ID", "Type", "Status", "Registered"]
            rows = [(c.complaint_id, c.complaint_type, c.status, c.created_at[:10]) for c in complaints]
            print(format_table(headers, rows))
    press_enter()


def _print_complaint(c):
    print(f"\n  Complaint ID  : {c.complaint_id}")
    print(f"  Type          : {c.complaint_type}")
    print(f"  Category      : {c.category}")
    print(f"  Status        : {c.status}")
    print(f"  Description   : {c.problem_description}")
    print(f"  Registered    : {c.created_at[:10] if c.created_at else 'N/A'}")
    print(f"  Last Updated  : {c.updated_at[:10] if c.updated_at else 'N/A'}")


def _payment_history(consumer_id: str):
    from src.services.payment_service import PaymentService
    svc = PaymentService()
    clear_screen()
    print_header("Payment History")
    try:
        payments = svc.get_payment_history(consumer_id)
        if not payments:
            print_info("No payment history found.")
        else:
            headers = ["Transaction ID", "Bill No.", "Mode", "Amount (Rs.)", "Paid At"]
            rows = [
                (p.transaction_id, p.bill_number, p.payment_mode,
                 f"{p.total_payable:.2f}", p.paid_at[:16])
                for p in payments
            ]
            print(format_table(headers, rows))
    except Exception as e:
        print_error(handle_error(e))
    press_enter()
