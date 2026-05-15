"""Complaint CLI menu — register and view complaints."""
from src.services.complaint_service import ComplaintService
from src.utils.helpers import (
    print_header, print_success, print_error, print_info, print_menu,
    get_input, get_choice, press_enter, clear_screen,
)
from src.utils.formatter import format_table
from src.utils.constants import COMPLAINT_TYPES, COMPLAINT_STATUSES
from src.exceptions.error_handler import handle_error

svc = ComplaintService()


def complaint_menu(consumer_id: str, is_admin: bool = False):
    """
    If is_admin=True, show extra admin options.
    consumer_id is used as the default submitter for new complaints.
    """
    if is_admin:
        options = [
            "View All Complaints",
            "Search by Consumer ID",
            "Search by Complaint ID",
            "Update Complaint Status",
            "Delete Complaint",
            "Count Active Complaints",
            "Back",
        ]
    else:
        options = [
            "Register New Complaint",
            "My Complaints",
            "Check Status by Complaint ID",
            "Back",
        ]

    while True:
        clear_screen()
        print_menu("Complaint Management" if is_admin else "Complaints", options)
        choice = get_input("Enter choice: ")
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            print_error("Invalid choice.")
            press_enter()
            continue
        choice = int(choice)

        if is_admin:
            if choice == 1:
                _list_all()
            elif choice == 2:
                _search_by_consumer()
            elif choice == 3:
                _search_by_id()
            elif choice == 4:
                _update_status()
            elif choice == 5:
                _delete_complaint()
            elif choice == 6:
                clear_screen()
                count = svc.count_active()
                print_header("Active Complaints")
                print_info(f"Total active complaints: {count}")
                press_enter()
            elif choice == 7:
                break
        else:
            if choice == 1:
                _register_complaint(consumer_id)
            elif choice == 2:
                _my_complaints(consumer_id)
            elif choice == 3:
                _search_by_id()
            elif choice == 4:
                break


# ── Shared helpers ────────────────────────────────────────────────

_HEADERS = ["Complaint ID", "Consumer ID", "Type", "Category", "Status", "Registered"]


def _row(c):
    return (c.complaint_id, c.consumer_id, c.complaint_type,
            c.category, c.status, c.created_at[:10] if c.created_at else "")


def _register_complaint(consumer_id: str):
    clear_screen()
    print_header("Register Complaint")

    # Let customer confirm or change their consumer_id
    cid = get_input(f"Consumer ID [{consumer_id}]: ", required=False) or consumer_id

    ctype = get_choice("Complaint Type", COMPLAINT_TYPES)
    contact = get_input("Contact Person Name: ")
    landmark = get_input("Landmark: ")
    mobile = get_input("Mobile Number (10 digits): ")
    address = get_input("Address: ")
    description = get_input("Problem Description: ")

    data = {
        "consumer_id":       cid,
        "complaint_type":    ctype,
        "contact_person":    contact,
        "landmark":          landmark,
        "mobile_number":     mobile,
        "address":           address,
        "problem_description": description,
    }

    try:
        complaint = svc.register(data)
        print_success("Complaint registered successfully!")
        print(f"\n  Complaint ID : {complaint.complaint_id}")
        print(f"  Type         : {complaint.complaint_type}")
        print(f"  Category     : {complaint.category}")
        print(f"  Status       : {complaint.status}")
    except Exception as e:
        print_error(handle_error(e))
    press_enter()


def _my_complaints(consumer_id: str):
    clear_screen()
    print_header("My Complaints")
    complaints = svc.get_by_consumer_id(consumer_id)
    rows = [_row(c) for c in complaints]
    print(format_table(_HEADERS, rows))
    press_enter()


def _list_all():
    clear_screen()
    print_header("All Complaints")
    complaints = svc.get_all()
    rows = [_row(c) for c in complaints]
    print(format_table(_HEADERS, rows))
    press_enter()


def _search_by_consumer():
    clear_screen()
    cid = get_input("Consumer ID: ")
    complaints = svc.get_by_consumer_id(cid)
    print_header(f"Complaints for {cid}")
    print(format_table(_HEADERS, [_row(c) for c in complaints]))
    press_enter()


def _search_by_id():
    clear_screen()
    cid = get_input("Complaint ID: ")
    try:
        c = svc.get_by_complaint_id(cid)
        print_header("Complaint Details")
        for label, val in [
            ("Complaint ID",  c.complaint_id),
            ("Consumer ID",   c.consumer_id),
            ("Type",          c.complaint_type),
            ("Category",      c.category),
            ("Contact",       c.contact_person),
            ("Landmark",      c.landmark),
            ("Mobile",        c.mobile_number),
            ("Address",       c.address),
            ("Description",   c.problem_description),
            ("Status",        c.status),
            ("Registered",    c.created_at[:10] if c.created_at else "N/A"),
            ("Last Updated",  c.updated_at[:10] if c.updated_at else "N/A"),
        ]:
            print(f"  {label:<16}: {val}")
    except Exception as e:
        print_error(handle_error(e))
    press_enter()


def _update_status():
    clear_screen()
    print_header("Update Complaint Status")
    cid = get_input("Complaint ID: ")
    new_status = get_choice("New Status", COMPLAINT_STATUSES)
    try:
        svc.update_status(cid, new_status)
        print_success(f"Complaint {cid} updated to '{new_status}'.")
    except Exception as e:
        print_error(handle_error(e))
    press_enter()


def _delete_complaint():
    clear_screen()
    cid = get_input("Complaint ID to delete: ")
    try:
        svc.delete(cid)
        print_success(f"Complaint {cid} deleted.")
    except Exception as e:
        print_error(handle_error(e))
    press_enter()
