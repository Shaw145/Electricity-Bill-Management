"""
Table formatting utilities using tabulate.
"""
try:
    from tabulate import tabulate as _tabulate
    _HAS_TABULATE = True
except ImportError:
    _HAS_TABULATE = False

try:
    from colorama import Fore, Style
except ImportError:
    class _Stub:
        def __getattr__(self, _): return ""
    Fore = Style = _Stub()


def format_table(headers: list, rows: list, fmt: str = "rounded_outline") -> str:
    if not rows:
        return Fore.YELLOW + "  No records found." + Style.RESET_ALL
    if _HAS_TABULATE:
        return _tabulate(rows, headers=headers, tablefmt=fmt)
    # Fallback plain text table
    col_widths = [max(len(str(h)), max((len(str(r[i])) for r in rows), default=0))
                  for i, h in enumerate(headers)]
    sep = "+-" + "-+-".join("-" * w for w in col_widths) + "-+"
    row_fmt = "| " + " | ".join(f"{{:<{w}}}" for w in col_widths) + " |"
    lines = [sep, row_fmt.format(*headers), sep]
    for row in rows:
        lines.append(row_fmt.format(*[str(c) for c in row]))
    lines.append(sep)
    return "\n".join(lines)


def mask_card(card_number: str) -> str:
    cleaned = card_number.replace(" ", "").replace("-", "")
    return "**** **** **** " + cleaned[-4:]
