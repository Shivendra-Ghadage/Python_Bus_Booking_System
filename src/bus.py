
"""
Bus Booking System
Module: Bus and Journey Models

This module defines the Bus and Journey classes.
It represents simulated buses and scheduled journeys.
"""

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Bus:
    """Represents a bus in the reservation system."""

    bus_id: str
    registration_number: str
    bus_type: str
    capacity: int
    data_source: str = "SYNTHETIC"

    def __post_init__(self):
        self.bus_id = str(self.bus_id).strip()
        self.registration_number = str(self.registration_number).strip()
        self.bus_type = str(self.bus_type).strip()

        if not self.bus_id:
            raise ValueError("Bus ID cannot be empty.")

        if self.capacity <= 0:
            raise ValueError("Bus capacity must be greater than zero.")

    def get_details(self) -> dict:
        """Return bus information as a dictionary."""
        return {
            "bus_id": self.bus_id,
            "registration_number": self.registration_number,
            "bus_type": self.bus_type,
            "capacity": self.capacity,
            "data_source": self.data_source
        }


@dataclass
class Journey:
    """Represents a scheduled bus journey."""

    journey_id: str
    route_id: str
    travel_date: str
    departure_stop_id: str
    arrival_stop_id: str
    departure_time: str
    arrival_time: str
    bus_id: str
    capacity: int
    base_fare: float = 50.0
    available_seats: Optional[int] = None
    data_source: str = "PMPML_GTFS"

    def __post_init__(self):
        self.journey_id = str(self.journey_id).strip()
        self.route_id = str(self.route_id).strip()
        self.bus_id = str(self.bus_id).strip()

        if not self.journey_id:
            raise ValueError("Journey ID cannot be empty.")

        if not self.bus_id:
            raise ValueError("Bus ID cannot be empty.")

        if self.capacity <= 0:
            raise ValueError("Journey capacity must be greater than zero.")

        if self.base_fare < 0:
            raise ValueError("Base fare cannot be negative.")

        if self.available_seats is None:
            self.available_seats = self.capacity

        if not 0 <= self.available_seats <= self.capacity:
            raise ValueError(
                "Available seats must be between zero and total capacity."
            )

    def get_details(self) -> dict:
        """Return journey information as a dictionary."""
        return {
            "journey_id": self.journey_id,
            "route_id": self.route_id,
            "travel_date": self.travel_date,
            "departure_stop_id": self.departure_stop_id,
            "arrival_stop_id": self.arrival_stop_id,
            "departure_time": self.departure_time,
            "arrival_time": self.arrival_time,
            "bus_id": self.bus_id,
            "capacity": self.capacity,
            "base_fare": self.base_fare,
            "available_seats": self.available_seats,
            "data_source": self.data_source
        }

    def has_available_seats(self) -> bool:
        """Check whether the journey has any available seats."""
        return self.available_seats > 0

    def get_available_seats(self) -> int:
        """Return the current available seat count."""
        return self.available_seats

    def reserve_seat(self) -> bool:
        """Reserve one seat if capacity is available."""
        if not self.has_available_seats():
            return False

        self.available_seats -= 1
        return True

    def release_seat(self) -> bool:
        """Release one previously reserved seat."""
        if self.available_seats >= self.capacity:
            return False

        self.available_seats += 1
        return True

    def get_route_summary(self) -> str:
        """Return a readable journey summary."""
        return (
            f"Journey: {self.journey_id} | "
            f"Route: {self.route_id} | "
            f"Date: {self.travel_date} | "
            f"Departure: {self.departure_time} | "
            f"Arrival: {self.arrival_time} | "
            f"Available Seats: {self.available_seats}/{self.capacity}"
        )
