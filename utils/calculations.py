"""
Remuneration calculation utilities.
"""

RATE_PER_SCRIPT = 15.0  # ₹15 per script


def calculate_remuneration(scripts_evaluated: int) -> float:
    """Calculate total remuneration for given number of scripts."""
    if scripts_evaluated < 0:
        raise ValueError("Scripts evaluated cannot be negative")
    return scripts_evaluated * RATE_PER_SCRIPT


def format_currency(amount: float) -> str:
    """Format amount as Indian Rupees."""
    return f"₹{amount:,.2f}"
