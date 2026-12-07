from datetime import datetime


def get_current_time(timezone: str = "UTC") -> str:
    """Returns the current time in the specified timezone."""
    return f"Current system time ({timezone}): {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"


def calculate_compound_interest(principal: float, rate: float, time: float) -> float:
    """
    Calculates compound interest.
    Args:
        principal (float): The initial amount of money.
        rate (float): The annual interest rate (in decimal).
        time (float): The time the money is invested for (in years).

    """
    amount = principal * ((1 + (rate / 100)) ** time)
    return {
        "principal": principal,
        "rate": rate,
        "time": time,
        "final_amount": round(amount, 2),
        "interest_earned": round(amount - principal, 2)
    }

# Export list of available tools for the agent

AVAILABLE_TOOLS = [get_current_time, calculate_compound_interest]