
"""
Python Bus Booking System
Module: Booking Management

Handles booking creation, unique booking IDs,
booking status, payment status and serialization.
"""

from dataclasses import dataclass, asdict
from datetime import date
import re


@dataclass
class Booking:
    """Represents a passenger's bus journey booking."""

    booking_id: str
    passenger_id: str
    journey_id: str
    bus_id: str
    seat_number: str
    booking_date: str
    passenger_age: int
    base_fare: float
    discount_percent: float
    fare_amount: float
    booking_status: str = "CONFIRMED"
    payment_status: str = "PAID"
    data_source: str = "SYNTHETIC"

    VALID_BOOKING_STATUSES = {
        "CONFIRMED", "CANCELLED", "WAITING"
    }

    VALID_PAYMENT_STATUSES = {
        "PAID", "PENDING", "REFUNDED", "FAILED"
    }

    def __post_init__(self):
        """Normalize and validate booking information."""

        self.booking_id = str(self.booking_id).strip().upper()
        self.passenger_id = str(self.passenger_id).strip()
        self.journey_id = str(self.journey_id).strip()
        self.bus_id = str(self.bus_id).strip()
        self.seat_number = str(self.seat_number).strip().upper()
        self.booking_status = str(self.booking_status).strip().upper()
        self.payment_status = str(self.payment_status).strip().upper()

        if not self.booking_id:
            raise ValueError("Booking ID cannot be empty.")

        if not self.passenger_id:
            raise ValueError("Passenger ID cannot be empty.")

        if not self.journey_id:
            raise ValueError("Journey ID cannot be empty.")

        if not self.bus_id:
            raise ValueError("Bus ID cannot be empty.")

        if not self.seat_number:
            raise ValueError("Seat number cannot be empty.")

        if not re.fullmatch(r"S\d{2,}", self.seat_number):
            raise ValueError(
                "Invalid seat number format. Example: S01."
            )

        if not 1 <= self.passenger_age <= 120:
            raise ValueError(
                "Passenger age must be between 1 and 120."
            )

        if self.base_fare < 0:
            raise ValueError("Base fare cannot be negative.")

        if not 0 <= self.discount_percent <= 100:
            raise ValueError(
                "Discount must be between 0 and 100."
            )

        if self.fare_amount < 0:
            raise ValueError("Fare amount cannot be negative.")

        try:
            date.fromisoformat(self.booking_date)
        except (TypeError, ValueError):
            raise ValueError(
                "Booking date must use YYYY-MM-DD format."
            )

        if self.booking_status not in self.VALID_BOOKING_STATUSES:
            raise ValueError("Invalid booking status.")

        if self.payment_status not in self.VALID_PAYMENT_STATUSES:
            raise ValueError("Invalid payment status.")

        expected_fare = round(
            self.base_fare * (1 - self.discount_percent / 100),
            2
        )

        if round(self.fare_amount, 2) != expected_fare:
            raise ValueError(
                "Fare amount does not match discount calculation."
            )

    @staticmethod
    def generate_booking_id(sequence_number: int) -> str:
        """Generate a sequential booking ID."""

        if isinstance(sequence_number, bool) or not isinstance(
            sequence_number, int
        ):
            raise ValueError(
                "Sequence number must be an integer."
            )

        if sequence_number <= 0:
            raise ValueError(
                "Sequence number must be positive."
            )

        return f"BK{sequence_number:07d}"

    def cancel(self) -> bool:
        """Cancel a confirmed booking."""

        if self.booking_status != "CONFIRMED":
            return False

        self.booking_status = "CANCELLED"

        if self.payment_status == "PAID":
            self.payment_status = "REFUNDED"

        return True

    def mark_as_paid(self) -> bool:
        """Mark a pending payment as paid."""

        if self.booking_status != "CONFIRMED":
            return False

        if self.payment_status != "PENDING":
            return False

        self.payment_status = "PAID"
        return True

    def to_dict(self) -> dict:
        """Convert the booking object into a dictionary for JSON storage."""

        return asdict(self)

    def get_details(self) -> dict:
        """Return booking details as a dictionary."""

        return self.to_dict()

    @classmethod
    def from_dict(cls, booking_data: dict):
        """Create a Booking object from a dictionary."""

        return cls(**booking_data)

    def __str__(self) -> str:
        """Return a readable booking summary."""

        return (
            f"Booking ID: {self.booking_id} | "
            f"Passenger: {self.passenger_id} | "
            f"Journey: {self.journey_id} | "
            f"Seat: {self.seat_number} | "
            f"Fare: Rs. {self.fare_amount:.2f} | "
            f"Status: {self.booking_status}"
        )
