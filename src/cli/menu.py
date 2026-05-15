"""Main menu router."""
from src.services.auth_service import AuthService
from src.utils.helpers import (
    print_header, print_info, print_error, print_menu,
    get_input, press_enter, clear_screen,
)
from src.exceptions.error_handler import handle_error


def main_menu(auth: AuthService):
    options = ["Consumer Register", "Consumer Login", "Admin Login", "Exit"]

    while True:
        clear_screen()
        print_header("Electricity Bill Management System")
        print_info("PowerCo Customer Portal")
        print()
        print_menu("", options)

        choice = get_input("Enter choice: ")
        if not choice.isdigit() or not (1 <= int(choice) <= len(options)):
            print_error("Please enter a number between 1 and 4.")
            press_enter()
            continue
        choice = int(choice)

        if choice == 1:
            from src.cli.auth_menu import register_menu
            register_menu(auth)

        elif choice == 2:
            from src.cli.auth_menu import login_menu
            success = login_menu(auth)
            if success:
                from src.cli.customer_menu import customer_menu
                customer_menu(auth)

        elif choice == 3:
            from src.cli.auth_menu import admin_login_menu
            success = admin_login_menu(auth)
            if success:
                from src.cli.admin_menu import admin_menu
                admin_menu(auth)

        elif choice == 4:
            clear_screen()
            print_info("Thank you for using PowerCo Bill Management. Goodbye!")
            print()
            break
