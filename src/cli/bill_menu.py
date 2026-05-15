"""Bill CLI menu — view, search, filter bills."""
from src.services.billing_service import BillingService
from src.utils.helpers import (
    print_header, print_success, print_error, print_info, print_menu,
    get_input, press_enter, clear_screen,
)
from src.utils.formatter import format_table
from src.exceptions.error_handler import handle_error

svc = BillingService()


def _bill_rows(bills) -> list:
    return [
        (b.bill_number, b.bill_month, f"{b.units_consumed:.1f}",
         f"{b.due_amount:.2f}", f"{b.payable_amount:.2f}",
         b.due_date, b.status.upper())
        for b in bills
    ]


_HEADERS = ["Bill No.", "Month", "Units", "Due Amt (Rs.)", "Payable (Rs.)", "Due Date", "Status"]


def customer_bill_menu(consumer_id: str):
    options = [
        "View All My Bills",
        "View Unpaid Bills",
        "View Paid Bills",
        "Calculate Total Payable",
        "Back",
    ]
    while True:
        clear_screen()
        print_menu("My Bills", options)
        choice = get_input("Enter choice: ")
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            print_error("Invalid choice.")
            press_enter()
            continue
        choice = int(choice)

        if choice == 1:
            clear_screen()
            print_header("All My Bills")
            bills = svc.get_bills_by_consumer(consumer_id)
            print(format_table(_HEADERS, _bill_rows(bills)))

        elif choice == 2:
            clear_screen()
            print_header("Unpaid Bills")
            bills = svc.get_unpaid_bills(consumer_id)
            print(format_table(_HEADERS, _bill_rows(bills)))

        elif choice == 3:
            clear_screen()
            print_header("Paid Bills")
            bills = svc.get_paid_bills(consumer_id)
            print(format_table(_HEADERS, _bill_rows(bills)))

        elif choice == 4:
            clear_screen()
            total = svc.total_payable(consumer_id)
            print_header("Total Payable")
            print(f"\n  Total Unpaid Amount: Rs. {total:.2f}")

        elif choice == 5:
            break

        press_enter()


def admin_bill_search_menu():
    """Bill search menu for admin — search by consumer_id, bill_number, or email."""
    options = [
        "Search by Consumer ID",
        "Search by Bill Number",
        "Search by Email",
        "View All Bills",
        "View Unpaid Bills",
        "Back",
    ]
    while True:
        clear_screen()
        print_menu("Bill Search", options)
        choice = get_input("Enter choice: ")
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            print_error("Invalid choice.")
            press_enter()
            continue
        choice = int(choice)

        if choice == 1:
            clear_screen()
            cid = get_input("Consumer ID: ")
            try:
                bills = svc.get_bills_by_consumer(cid)
                print_header(f"Bills for {cid}")
                print(format_table(_HEADERS, _bill_rows(bills)))
            except Exception as e:
                print_error(handle_error(e))

        elif choice == 2:
            clear_screen()
            bn = get_input("Bill Number: ")
            try:
                b = svc.get_bill(bn)
                print_header(f"Bill {bn}")
                print(format_table(_HEADERS, _bill_rows([b])))
            except Exception as e:
                print_error(handle_error(e))

        elif choice == 3:
            clear_screen()
            email = get_input("Email: ")
            try:
                bills = svc.search_by_email(email)
                print_header(f"Bills for {email}")
                print(format_table(_HEADERS, _bill_rows(bills)))
            except Exception as e:
                print_error(handle_error(e))

        elif choice == 4:
            clear_screen()
            print_header("All Bills")
            bills = svc.get_all_bills()
            print(format_table(_HEADERS, _bill_rows(bills)))

        elif choice == 5:
            clear_screen()
            print_header("All Unpaid Bills")
            bills = svc.get_unpaid_bills()
            print(format_table(_HEADERS, _bill_rows(bills)))

        elif choice == 6:
            break

        press_enter()
