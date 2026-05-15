"""Admin dashboard CLI menu."""
from src.services.auth_service import AuthService
from src.services.customer_service import CustomerService
from src.services.billing_service import BillingService
from src.services.report_service import ReportService
from src.utils.helpers import (
    print_header, print_success, print_error, print_info, print_menu,
    get_input, get_choice, press_enter, clear_screen, confirm,
)
from src.utils.formatter import format_table
from src.utils.constants import TITLES, MOBILE_COUNTRY_CODES, CUSTOMER_STATUSES
from src.utils.validators import (
    validate_consumer_id, validate_bill_number, validate_date,
    validate_units, validate_amount, validate_email,
)
from src.exceptions.error_handler import handle_error

cust_svc = CustomerService()
bill_svc = BillingService()
report_svc = ReportService()


def admin_menu(auth: AuthService):
    from src.cli.bill_menu import admin_bill_search_menu
    from src.cli.complaint_menu import complaint_menu

    options = [
        "Add Customer",
        "Update Customer",
        "Delete Customer",
        "Search / View Customers",
        "Add Bill",
        "Update Bill",
        "Delete Bill",
        "View / Search Bills",
        "View Unpaid Bills",
        "Complaints Management",
        "Reports & Analytics",
        "Logout",
    ]

    while True:
        clear_screen()
        print_menu("Admin Dashboard", options)
        choice = get_input("Enter choice: ")
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            print_error("Invalid choice.")
            press_enter()
            continue
        choice = int(choice)

        if   choice == 1:  _add_customer()
        elif choice == 2:  _update_customer()
        elif choice == 3:  _delete_customer()
        elif choice == 4:  _search_customers()
        elif choice == 5:  _add_bill()
        elif choice == 6:  _update_bill()
        elif choice == 7:  _delete_bill()
        elif choice == 8:  admin_bill_search_menu()
        elif choice == 9:
            clear_screen()
            print_header("All Unpaid Bills")
            bills = bill_svc.get_unpaid_bills()
            headers = ["Bill No.", "Consumer ID", "Month", "Payable (Rs.)", "Due Date"]
            rows = [(b.bill_number, b.consumer_id, b.bill_month,
                     f"{b.payable_amount:.2f}", b.due_date) for b in bills]
            print(format_table(headers, rows))
            press_enter()
        elif choice == 10: complaint_menu("", is_admin=True)
        elif choice == 11: _reports_menu()
        elif choice == 12:
            auth.logout()
            print_info("Admin logged out.")
            press_enter()
            break


# ── Customer management ───────────────────────────────────────────

def _add_customer():
    from src.services.auth_service import AuthService
    from src.cli.auth_menu import register_menu
    # Reuse the same registration flow (already has back support)
    _auth = AuthService()
    register_menu(_auth)


def _update_customer():
    clear_screen()
    print_header("Update Customer")
    print_info("Type 'back' as Consumer ID to return to the menu.")

    cid = get_input("Consumer ID to update: ")
    if cid.lower() == "back":
        return

    # Validate format first
    ok, msg = validate_consumer_id(cid)
    if not ok:
        print_error(msg)
        press_enter()
        return

    try:
        c = cust_svc.get_profile(cid)
        print(f"\n  Current Name   : {c.customer_name}")
        print(f"  Current Email  : {c.email}")
        print(f"  Current Mobile : {c.mobile_number}")
        print(f"  Current Address: {c.address}")
        print(f"  Current Pincode: {c.pincode}")
        print(f"  Current City   : {c.city}")
        print(f"  Current Status : {c.status}")
        print()
        print_info("Leave blank to keep current value.")
        updates = {}

        # Email update with immediate validation
        while True:
            email = get_input(f"  New Email [{c.email}]: ", required=False)
            if not email:
                break
            ok, msg = validate_email(email)
            if not ok:
                print_error(msg)
                continue
            updates["email"] = email
            break

        # Mobile update with immediate validation
        from src.utils.validators import validate_mobile_number
        while True:
            mobile = get_input(f"  New Mobile [{c.mobile_number}]: ", required=False)
            if not mobile:
                break
            ok, msg = validate_mobile_number(mobile)
            if not ok:
                print_error(msg)
                continue
            updates["mobile_number"] = mobile
            break

        addr = get_input(f"  New Address [{c.address}]: ", required=False)
        if addr:
            updates["address"] = addr

        # Pincode update with immediate validation
        from src.utils.validators import validate_pincode
        while True:
            pincode = get_input(f"  New Pincode [{c.pincode}]: ", required=False)
            if not pincode:
                break
            ok, msg = validate_pincode(pincode)
            if not ok:
                print_error(msg)
                continue
            updates["pincode"] = pincode
            break

        city = get_input(f"  New City [{c.city}]: ", required=False)
        if city:
            updates["city"] = city

        new_status = get_input(f"  Status (active/inactive) [{c.status}]: ", required=False)
        if new_status:
            if new_status not in ("active", "inactive"):
                print_error("Status must be 'active' or 'inactive'. No changes made to status.")
            else:
                updates["status"] = new_status

        if updates:
            cust_svc.update(cid, updates)
            print_success("Customer updated successfully.")
        else:
            print_info("No changes made.")
    except Exception as e:
        print_error(handle_error(e))
    press_enter()


def _delete_customer():
    clear_screen()
    print_header("Delete Customer")
    print_info("Type 'back' as Consumer ID to return to the menu.")

    cid = get_input("Consumer ID to delete: ")
    if cid.lower() == "back":
        return

    if confirm(f"  Delete customer {cid}? This cannot be undone."):
        try:
            cust_svc.delete(cid)
            print_success(f"Customer {cid} deleted.")
        except Exception as e:
            print_error(handle_error(e))
    press_enter()


def _search_customers():
    options = [
        "List All Customers",
        "Search by Consumer ID",
        "Search by Email",
        "Search by Name",
        "Filter by City",
        "Back",
    ]
    while True:
        clear_screen()
        print_menu("Customer Search", options)
        choice = get_input("Enter choice: ")
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            press_enter()
            continue
        choice = int(choice)
        clear_screen()
        headers = ["Consumer ID", "Name", "Email", "City", "Mobile", "Status"]

        if choice == 1:
            print_header("All Customers")
            custs = cust_svc.get_all()
            rows = [(c.consumer_id, c.customer_name, c.email, c.city, c.mobile_number, c.status) for c in custs]
            print(format_table(headers, rows))

        elif choice == 2:
            cid = get_input("Consumer ID: ")
            try:
                c = cust_svc.search_by_consumer_id(cid)
                _print_customer(c)
            except Exception as e:
                print_error(handle_error(e))

        elif choice == 3:
            email = get_input("Email: ")
            try:
                c = cust_svc.search_by_email(email)
                _print_customer(c)
            except Exception as e:
                print_error(handle_error(e))

        elif choice == 4:
            name = get_input("Name (partial ok): ")
            custs = cust_svc.search_by_name(name)
            rows = [(c.consumer_id, c.customer_name, c.email, c.city, c.mobile_number, c.status) for c in custs]
            print(format_table(headers, rows))

        elif choice == 5:
            city = get_input("City: ")
            custs = cust_svc.get_by_city(city)
            rows = [(c.consumer_id, c.customer_name, c.email, c.city, c.mobile_number, c.status) for c in custs]
            print(format_table(headers, rows))

        elif choice == 6:
            break

        press_enter()


def _print_customer(c):
    print_header("Customer Details")
    for label, val in [
        ("Consumer ID",   c.consumer_id),
        ("Bill Number",   c.bill_number),
        ("Name",          f"{c.title} {c.customer_name}"),
        ("Email",         c.email),
        ("Mobile",        f"{c.mobile_country_code} {c.mobile_number}"),
        ("Address",       c.address),
        ("Pincode",       c.pincode),
        ("City",          c.city),
        ("Status",        c.status),
        ("User ID",       c.user_id),
        ("Created At",    c.created_at[:10] if c.created_at else "N/A"),
    ]:
        print(f"  {label:<16}: {val}")


# ── Bill management ───────────────────────────────────────────────

def _add_bill():
    clear_screen()
    print_header("Add Bill")
    print_info("Type 'back' at Consumer ID prompt to return to the menu.")

    # ── Step 1: Consumer ID — validate format AND existence ──────────
    while True:
        consumer_id = get_input("Consumer ID (13 digits): ")
        if consumer_id.lower() == "back":
            print_info("Add Bill cancelled.")
            press_enter()
            return

        ok, msg = validate_consumer_id(consumer_id)
        if not ok:
            print_error(msg + "  (re-enter or type 'back' to cancel)")
            continue

        # Verify the customer actually exists in the database
        try:
            cust_svc.get_profile(consumer_id)
            break  # customer found, proceed
        except Exception:
            print_error(
                f"No customer found with Consumer ID '{consumer_id}'. "
                "Please check the ID and try again.  (or type 'back' to cancel)"
            )
            continue

    # ── Step 2: Bill Month ───────────────────────────────────────────
    bill_month = get_input("Bill Month (e.g. January 2025): ")

    # ── Step 3: Units ────────────────────────────────────────────────
    while True:
        units = get_input("Units Consumed: ")
        ok, msg = validate_units(units)
        if ok:
            break
        print_error(msg)

    # ── Step 4: Due Date with immediate validation ───────────────────
    while True:
        due_date = get_input("Due Date (YYYY-MM-DD): ")
        ok, msg = validate_date(due_date)
        if ok:
            break
        print_error(msg)

    # ── Step 5: Optional manual amount ──────────────────────────────
    while True:
        manual_amount = get_input(
            "Due Amount (leave blank to auto-calculate from units @ Rs.5/unit): ",
            required=False
        )
        if not manual_amount:
            break
        ok, msg = validate_amount(manual_amount)
        if ok:
            break
        print_error(msg)

    data = {
        "consumer_id":    consumer_id,
        "bill_month":     bill_month,
        "units_consumed": float(units),
        "due_date":       due_date,
    }
    if manual_amount:
        data["due_amount"] = float(manual_amount)
        data["payable_amount"] = float(manual_amount)

    try:
        bill = bill_svc.add_bill(data)
        print_success("Bill added successfully!")
        print(f"\n  Bill Number   : {bill.bill_number}")
        print(f"  Consumer ID   : {bill.consumer_id}")
        print(f"  Month         : {bill.bill_month}")
        print(f"  Units         : {bill.units_consumed}")
        print(f"  Due Amount    : Rs. {bill.due_amount:.2f}")
        print(f"  Payable       : Rs. {bill.payable_amount:.2f}")
        print(f"  Due Date      : {bill.due_date}")
    except Exception as e:
        print_error(handle_error(e))
    press_enter()


def _update_bill():
    clear_screen()
    print_header("Update Bill")
    print_info("Type 'back' as Bill Number to return to the menu.")

    bill_number = get_input("Bill Number: ")
    if bill_number.lower() == "back":
        return

    try:
        b = bill_svc.get_bill(bill_number)
        print(f"\n  Current Month   : {b.bill_month}")
        print(f"  Current Amount  : Rs. {b.due_amount:.2f}")
        print(f"  Current Status  : {b.status}")
        print_info("Leave blank to keep current value.")

        updates = {}

        # Amount with immediate validation
        while True:
            amt = get_input(f"  New Due Amount [{b.due_amount}]: ", required=False)
            if not amt:
                break
            ok, msg = validate_amount(amt)
            if not ok:
                print_error(msg)
                continue
            updates["due_amount"] = float(amt)
            updates["payable_amount"] = float(amt)
            break

        # Due date with immediate validation
        while True:
            ddate = get_input(f"  New Due Date [{b.due_date}]: ", required=False)
            if not ddate:
                break
            ok, msg = validate_date(ddate)
            if not ok:
                print_error(msg)
                continue
            updates["due_date"] = ddate
            break

        # Status with immediate validation
        while True:
            status = get_input(f"  New Status (unpaid/paid) [{b.status}]: ", required=False)
            if not status:
                break
            if status not in ("unpaid", "paid"):
                print_error("Status must be 'unpaid' or 'paid'.")
                continue
            updates["status"] = status
            break

        if updates:
            bill_svc.update_bill(bill_number, updates)
            print_success("Bill updated.")
        else:
            print_info("No changes made.")
    except Exception as e:
        print_error(handle_error(e))
    press_enter()


def _delete_bill():
    clear_screen()
    print_header("Delete Bill")
    print_info("Type 'back' as Bill Number to return to the menu.")

    bn = get_input("Bill Number to delete: ")
    if bn.lower() == "back":
        return

    if confirm(f"  Delete bill {bn}?"):
        try:
            bill_svc.delete_bill(bn)
            print_success(f"Bill {bn} deleted.")
        except Exception as e:
            print_error(handle_error(e))
    press_enter()


# ── Reports ───────────────────────────────────────────────────────

def _reports_menu():
    options = [
        "Dashboard Summary",
        "Unpaid Bills Report",
        "Payment History Report",
        "Complaint Report",
        "Customer Report",
        "Monthly Revenue",
        "Average Bill by City",
        "Back",
    ]
    while True:
        clear_screen()
        print_menu("Reports & Analytics", options)
        choice = get_input("Enter choice: ")
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            press_enter()
            continue
        choice = int(choice)
        clear_screen()

        if choice == 1:
            t = report_svc.totals()
            print_header("Dashboard Summary")
            print(f"\n  Total Customers   : {t['total_customers']}")
            print(f"  Total Bills       : {t['total_bills']}")
            print(f"  Total Paid        : Rs. {t['total_paid']:.2f}")
            print(f"  Total Unpaid      : Rs. {t['total_unpaid']:.2f}")
            print(f"  Active Complaints : {t['active_complaints']}")

        elif choice == 2:
            print_header("Unpaid Bills Report")
            data = report_svc.unpaid_bills_report()
            headers = ["Consumer ID", "Customer", "Bill No.", "Month", "Payable (Rs.)", "Due Date"]
            rows = [(d["consumer_id"], d["customer_name"], d["bill_number"],
                     d["bill_month"], f"{d['payable_amount']:.2f}", d["due_date"]) for d in data]
            print(format_table(headers, rows))

        elif choice == 3:
            print_header("Payment History Report")
            data = report_svc.payment_history_report()
            headers = ["Txn ID", "Consumer ID", "Customer", "Bill No.", "Mode", "Amount (Rs.)", "Paid At"]
            rows = [(d["transaction_id"], d["consumer_id"], d["customer_name"],
                     d["bill_number"], d["payment_mode"], f"{d['total_payable']:.2f}", d["paid_at"][:16])
                    for d in data]
            print(format_table(headers, rows))

        elif choice == 4:
            print_header("Complaint Report")
            data = report_svc.complaint_report()
            headers = ["Complaint ID", "Consumer ID", "Customer", "Type", "Status", "Registered"]
            rows = [(d["complaint_id"], d["consumer_id"], d["customer_name"],
                     d["complaint_type"], d["status"], d["created_at"][:10]) for d in data]
            print(format_table(headers, rows))

        elif choice == 5:
            print_header("Customer Report")
            data = report_svc.customer_report()
            headers = ["Consumer ID", "Name", "Email", "City", "Status", "Joined"]
            rows = [(d["consumer_id"], d["customer_name"], d["email"],
                     d["city"], d["status"], d["created_at"][:10]) for d in data]
            print(format_table(headers, rows))

        elif choice == 6:
            print_header("Monthly Revenue Summary")
            data = report_svc.monthly_revenue()
            headers = ["Month", "Transactions", "Revenue (Rs.)"]
            rows = [(d["month"], d["transactions"], f"{d['revenue']:.2f}") for d in data]
            print(format_table(headers, rows))

        elif choice == 7:
            print_header("Average Bill by City")
            data = report_svc.avg_bill_by_city()
            headers = ["City", "Total Bills", "Avg Amount (Rs.)"]
            rows = [(d["city"], d["total_bills"], f"{d['avg_amount']:.2f}") for d in data]
            print(format_table(headers, rows))

        elif choice == 8:
            break

        press_enter()
