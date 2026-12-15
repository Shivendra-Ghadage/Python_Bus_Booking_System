
"""
Bus Booking System
Module: Passenger Management

This module defines the Passenger class and validates
passenger information.
"""

from dataclasses import dataclass, asdict
import re


@dataclass
class Passenger:
    """Represents a passenger using the bus booking system."""

    passenger_id: str
    passenger_name: str
    age: int
    gender: str
    email: str
    phone: str
    data_source: str = "SYNTHETIC"

    def __post_init__(self):
        """Validate and normalize passenger information."""

        self.passenger_id = str(self.passenger_id).strip()
        self.passenger_name = " ".join(
            str(self.passenger_name).strip().split()
        ).title()
        self.gender = str(self.gender).strip().upper()
        self.email = str(self.email).strip().lower()
        self.phone = str(self.phone).strip()
        self.data_source = str(self.data_source).strip()

        if not self.passenger_id:
            raise ValueError("Passenger ID cannot be empty.")

        if not self.passenger_name:
            raise ValueError("Passenger name cannot be empty.")

        if not isinstance(self.age, int) or isinstance(self.age, bool):
            raise ValueError("Passenger age must be an integer.")

        if not 1 <= self.age <= 120:
            raise ValueError("Passenger age must be between 1 and 120.")

        if self.gender not in {"MALE", "FEMALE", "OTHER"}:
            raise ValueError("Gender must be MALE, FEMALE or OTHER.")

        if not self.is_valid_email(self.email):
            raise ValueError("Invalid email address.")

        if not self.is_valid_phone(self.phone):
            raise ValueError("Phone number must contain 10 digits.")

    @staticmethod
    def is_valid_email(email: str) -> bool:
        """Check basic email address format."""

        pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"
        return bool(re.match(pattern, email))

    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        """Check whether phone number contains 10 digits."""

        return bool(re.fullmatch(r"\d{10}", phone))

    def get_details(self) -> dict:
        """Return passenger information as a dictionary."""

        return asdict(self)

    def get_contact_details(self) -> dict:
        """Return passenger contact information."""

        return {
            "email": self.email,
            "phone": self.phone
        }

    def update_contact(self, email: str, phone: str) -> None:
        """Update passenger email and phone after validation."""

        email = str(email).strip().lower()
        phone = str(phone).strip()

        if not self.is_valid_email(email):
            raise ValueError("Invalid email address.")

        if not self.is_valid_phone(phone):
            raise ValueError("Phone number must contain 10 digits.")

        self.email = email
        self.phone = phone

    @classmethod
    def from_dict(cls, passenger_data: dict):
        """Create a Passenger object from a dictionary."""

        return cls(**passenger_data)

    def __str__(self) -> str:
        """Return a readable passenger summary."""

        return (
            f"Passenger ID: {self.passenger_id} | "
            f"Name: {self.passenger_name} | "
            f"Age: {self.age} | "
            f"Gender: {self.gender}"
        )
