
"""
Python Bus Booking System
Module: Fare Calculation

Fare rules:
1. Age below 12: 50% discount.
2. Age 12 to 59: No discount.
3. Age 60 and above: 30% discount.
"""

from dataclasses import dataclass
import math


@dataclass
class FareBreakdown:
    """Stores the complete fare calculation details."""

    base_fare: float
    passenger_age: int
    discount_percentage: float
    discount_amount: float
    final_fare: float

    def to_dict(self) -> dict:
        """Convert fare breakdown into a dictionary."""
        return {
            "base_fare": self.base_fare,
            "passenger_age": self.passenger_age,
            "discount_percentage": self.discount_percentage,
            "discount_amount": self.discount_amount,
            "final_fare": self.final_fare
        }


def validate_fare_inputs(base_fare: float, age: int) -> None:
    """Validate base fare and passenger age."""

    if isinstance(base_fare, bool) or not isinstance(
        base_fare, (int, float)
    ):
        raise ValueError("Base fare must be a valid number.")

    if not math.isfinite(base_fare) or base_fare < 0:
        raise ValueError("Base fare must be finite and non-negative.")

    if isinstance(age, bool) or not isinstance(age, int):
        raise ValueError("Passenger age must be an integer.")

    if not 1 <= age <= 120:
        raise ValueError("Passenger age must be between 1 and 120.")


def get_discount_percentage(age: int) -> float:
    """Return discount percentage according to passenger age."""

    if isinstance(age, bool) or not isinstance(age, int):
        raise ValueError("Passenger age must be an integer.")

    if not 1 <= age <= 120:
        raise ValueError("Passenger age must be between 1 and 120.")

    if age < 12:
        return 50.0
    elif age >= 60:
        return 30.0
    else:
        return 0.0


def calculate_fare(base_fare: float, age: int) -> float:
    """Calculate final ticket fare after age-based discount."""

    validate_fare_inputs(base_fare, age)

    discount_percentage = get_discount_percentage(age)
    discount_amount = base_fare * discount_percentage / 100

    return round(base_fare - discount_amount, 2)


def get_fare_breakdown(base_fare: float, age: int) -> FareBreakdown:
    """Return complete fare calculation information."""

    validate_fare_inputs(base_fare, age)

    discount_percentage = get_discount_percentage(age)
    discount_amount = round(
        base_fare * discount_percentage / 100, 2
    )
    final_fare = round(base_fare - discount_amount, 2)

    return FareBreakdown(
        base_fare=round(float(base_fare), 2),
        passenger_age=age,
        discount_percentage=discount_percentage,
        discount_amount=discount_amount,
        final_fare=final_fare
    )


def display_fare_details(base_fare: float, age: int) -> None:
    """Display fare calculation in a readable format."""

    breakdown = get_fare_breakdown(base_fare, age)

    print("\n========== FARE DETAILS ==========")
    print(f"Passenger Age      : {breakdown.passenger_age}")
    print(f"Base Fare          : Rs. {breakdown.base_fare:.2f}")
    print(
        f"Discount           : "
        f"{breakdown.discount_percentage:.0f}%"
    )
    print(f"Discount Amount    : Rs. {breakdown.discount_amount:.2f}")
    print(f"Final Payable Fare : Rs. {breakdown.final_fare:.2f}")
    print("==================================")
