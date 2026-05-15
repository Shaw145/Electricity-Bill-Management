"""Auth CLI menus — Register and Login."""
from src.services.auth_service import AuthService
from src.utils.helpers import (
    print_header, print_success, print_error, print_info, print_warning,
    get_input, get_password, get_choice, press_enter, clear_screen,
)
from src.utils.constants import TITLES, MOBILE_COUNTRY_CODES
from src.utils.validators import (
    validate_consumer_id, validate_bill_number, validate_email,
    validate_mobile_number, validate_user_id, validate_password,
    validate_customer_name, validate_pincode,
)
from src.exceptions.error_handler import handle_error


def register_menu(auth: AuthService):
    clear_screen()
    print_header("Customer Registration")

    print_info("Please fill in the details below. All fields are required.")
    print_info("Type 'back' at any prompt to cancel and return to the main menu.")
    print()

    # ── Helper: back-aware required input ────────────────────────────
    def ask(prompt: str, validator=None, required: bool = True):
        """
        Ask for input, validate immediately, and return the value.
        Returns None if the user types 'back'.
        """
        while True:
            val = get_input(prompt, required=required)
            if val.lower() == "back":
                return None
            if validator:
                ok, msg = validator(val)
                if not ok:
                    print_error(msg + "  (or type 'back' to cancel)")
                    continue
            return val

    # ── Consumer ID ──────────────────────────────────────────────────
    consumer_id = ask("Consumer ID (exactly 13 digits): ", validate_consumer_id)
    if consumer_id is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    # ── Bill Number ──────────────────────────────────────────────────
    bill_number = ask("Bill Number (exactly 5 digits): ", validate_bill_number)
    if bill_number is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    # ── Title ────────────────────────────────────────────────────────
    title = get_choice("Select Title", TITLES)

    # ── Customer Name ────────────────────────────────────────────────
    customer_name = ask("Customer Name (max 50 chars): ", validate_customer_name)
    if customer_name is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    # ── Email ────────────────────────────────────────────────────────
    email = ask("Email Address (e.g. name@domain.com): ", validate_email)
    if email is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    # ── Mobile ───────────────────────────────────────────────────────
    mob_code = get_choice("Mobile Country Code", MOBILE_COUNTRY_CODES)

    mobile = ask("Mobile Number (exactly 10 digits): ", validate_mobile_number)
    if mobile is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    # ── User ID ──────────────────────────────────────────────────────
    user_id = ask("User ID (5–20 characters, used to login): ", validate_user_id)
    if user_id is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    # ── Password ─────────────────────────────────────────────────────
    while True:
        password = get_password("Password (max 30 chars)")
        ok, msg = validate_password(password)
        if not ok:
            print_error(msg)
            continue
        confirm_password = get_password("Confirm Password")
        if password != confirm_password:
            print_error("Passwords do not match. Please try again.")
            continue
        break

    # ── Address ──────────────────────────────────────────────────────
    print_info("Address: Enter your house/flat no. and street name only.")
    print_info("         Example:  '45 MG Road'  or  'Flat 3B, Sunrise Apartments'")
    address = ask("Address (house/flat no. + street): ")
    if address is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    # ── Pincode ──────────────────────────────────────────────────────
    pincode = ask("Pincode (6 digits, e.g. 700001): ", validate_pincode)
    if pincode is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    city = ask("City: ")
    if city is None:
        print_info("Registration cancelled.")
        press_enter()
        return

    data = {
        "consumer_id":        consumer_id,
        "bill_number":        bill_number,
        "title":              title,
        "customer_name":      customer_name,
        "email":              email,
        "mobile_country_code": mob_code,
        "mobile_number":      mobile,
        "user_id":            user_id,
        "password":           password,
        "confirm_password":   confirm_password,
        "address":            address,
        "pincode":            pincode,
        "city":               city,
    }

    try:
        customer = auth.register(data)
        print_success("Registration successful!")
        print(f"\n  Consumer ID  : {customer.consumer_id}")
        print(f"  Name         : {customer.customer_name}")
        print(f"  Email        : {customer.email}")
        print(f"  User ID      : {customer.user_id}")
    except Exception as e:
        print_error(handle_error(e))

    press_enter()


def login_menu(auth: AuthService) -> bool:
    """Returns True if login succeeded."""
    clear_screen()
    print_header("Customer Login")
    user_id = get_input("User ID: ")
    password = get_password("Password")
    try:
        session = auth.login(user_id, password)
        print_success(f"Welcome, {session['user_id']}!")
        press_enter()
        return True
    except Exception as e:
        print_error(handle_error(e))
        press_enter()
        return False


def admin_login_menu(auth: AuthService) -> bool:
    """Returns True if admin login succeeded."""
    clear_screen()
    print_header("Admin Login")
    user_id = get_input("Admin Username: ")
    password = get_password("Admin Password")
    try:
        session = auth.login(user_id, password)
        if session["role"] != "admin":
            auth.logout()
            print_error("Access denied. This account is not an admin.")
            press_enter()
            return False
        print_success(f"Welcome, Admin {session['user_id']}!")
        press_enter()
        return True
    except Exception as e:
        print_error(handle_error(e))
        press_enter()
        return False
