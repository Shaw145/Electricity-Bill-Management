"""
CLI helper utilities: print styling, input prompts, menus.
"""
import os
import getpass

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    _COLOR = True
except ImportError:
    _COLOR = False

    class _Stub:
        def __getattr__(self, _):
            return ""

    Fore = Style = _Stub()


# ─── Screen ──────────────────────────────────────────────

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def press_enter():
    input(f"\n{Fore.CYAN}  Press Enter to continue...{Style.RESET_ALL}")


# ─── Styled output ───────────────────────────────────────

def print_header(title: str, width: int = 62):
    print()
    print(Fore.CYAN + "=" * width)
    print(Fore.CYAN + title.upper().center(width))
    print(Fore.CYAN + "=" * width)


def print_success(msg: str):
    print(Fore.GREEN + f"\n  [OK]  {msg}" + Style.RESET_ALL)


def print_error(msg: str):
    print(Fore.RED + f"\n  [ERR] {msg}" + Style.RESET_ALL)


def print_warning(msg: str):
    print(Fore.YELLOW + f"\n  [!]   {msg}" + Style.RESET_ALL)


def print_info(msg: str):
    print(Fore.BLUE + f"\n  [i]   {msg}" + Style.RESET_ALL)


def print_separator(width: int = 62):
    print(Fore.CYAN + "-" * width)


# ─── Input helpers ───────────────────────────────────────

def get_input(prompt: str, required: bool = True) -> str:
    """Prompt user for text input, re-asking if required and empty."""
    while True:
        val = input(f"  {Fore.WHITE}{prompt}{Style.RESET_ALL}").strip()
        if required and not val:
            print(Fore.RED + "  ✖  This field is required." + Style.RESET_ALL)
            continue
        return val


def get_password(prompt: str = "Password") -> str:
    """Hidden password prompt (falls back to normal input if getpass fails)."""
    while True:
        try:
            val = getpass.getpass(f"  {prompt}: ")
        except Exception:
            val = input(f"  {prompt}: ")
        if val:
            return val
        print(Fore.RED + "  ✖  Password cannot be empty." + Style.RESET_ALL)


def get_choice(prompt: str, options: list) -> str:
    """Ask user to pick from a numbered list; returns the chosen string."""
    for i, opt in enumerate(options, 1):
        print(f"  {Fore.YELLOW}[{i}]{Fore.WHITE}  {opt}")
    while True:
        raw = get_input(f"\n  {prompt} (1-{len(options)}): ")
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1]
        print_error(f"Enter a number between 1 and {len(options)}.")


def confirm(prompt: str = "Are you sure?") -> bool:
    ans = get_input(f"{prompt} (y/n): ", required=False).lower()
    return ans in ("y", "yes")


# ─── Menu renderer ───────────────────────────────────────

def print_menu(title: str, options: list):
    print_header(title)
    for i, opt in enumerate(options, 1):
        print(f"  {Fore.YELLOW}[{i}]{Fore.WHITE}  {opt}")
    print()
