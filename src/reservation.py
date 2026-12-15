
"""
Python Bus Booking System
Module: Reservation Management

Handles:
- Ticket reservations
- Seat availability
- Booking cancellation
- Seat release
- Waiting-list registration
- Automatic FIFO passenger promotion
"""

from datetime import date
from typing import Optional

from src.booking import Booking
from src.passenger import Passenger
from src.fare import get_fare_breakdown
from src.waiting_list import WaitingListManager


class ReservationSystem:
    """Manages reservations and waiting lists for bus journeys."""

    def __init__(
        self,
        journeys: list[dict],
        bookings: Optional[list[Booking]] = None,
        base_fare: float = 50.0,
        waiting_list_manager: Optional[WaitingListManager] = None
    ):

        self.journeys = {
            str(journey["journey_id"]): journey
            for journey in journeys
        }

        self.bookings = bookings if bookings is not None else []
        self.base_fare = float(base_fare)

        if self.base_fare < 0:
            raise ValueError("Base fare cannot be negative.")

        self.booking_counter = self._get_next_booking_number()

        self.reserved_seats = {}

        # Waiting-list integration.
        self.waiting_list_manager = (
            waiting_list_manager
            if waiting_list_manager is not None
            else WaitingListManager()
        )

        # Keep Passenger objects available for automatic promotion.
        self.waiting_passengers = {}

        # Stores the latest booking created through promotion.
        self.last_promoted_booking = None

        for booking in self.bookings:
            if booking.booking_status == "CONFIRMED":
                self.reserved_seats.setdefault(
                    booking.journey_id, set()
                ).add(booking.seat_number)

    # ========================================================
    # 1. BOOKING ID MANAGEMENT
    # ========================================================

    def _get_next_booking_number(self) -> int:
        """Find the next booking sequence from existing records."""

        highest_number = 0

        for booking in self.bookings:
            booking_id = booking.booking_id

            if booking_id.startswith("BK"):
                numeric_part = booking_id[2:]

                if numeric_part.isdigit():
                    highest_number = max(
                        highest_number,
                        int(numeric_part)
                    )

        return highest_number + 1

    # ========================================================
    # 2. JOURNEY MANAGEMENT
    # ========================================================

    def get_journey(self, journey_id: str) -> dict:
        """Find a journey using its journey ID."""

        journey = self.journeys.get(str(journey_id).strip())

        if journey is None:
            raise ValueError("Journey not found.")

        return journey

    def get_available_seats(self, journey_id: str) -> list[str]:
        """Return all currently available seats for a journey."""

        journey = self.get_journey(journey_id)

        capacity = int(journey["seat_capacity"])

        reserved = self.reserved_seats.get(
            str(journey_id).strip(), set()
        )

        return [
            f"S{seat_number:02d}"
            for seat_number in range(1, capacity + 1)
            if f"S{seat_number:02d}" not in reserved
        ]

    def get_available_seat_count(self, journey_id: str) -> int:
        """Return the number of available seats."""

        return len(self.get_available_seats(journey_id))

    # ========================================================
    # 3. INTERNAL BOOKING CREATION
    # ========================================================

    def _create_booking(
        self,
        passenger: Passenger,
        journey_id: str,
        seat_number: str,
        payment_status: str = "PAID"
    ) -> Booking:
        """Create and register a confirmed booking."""

        journey = self.get_journey(journey_id)

        fare = get_fare_breakdown(
            self.base_fare,
            passenger.age
        )

        booking_id = Booking.generate_booking_id(
            self.booking_counter
        )

        booking = Booking(
            booking_id=booking_id,
            passenger_id=passenger.passenger_id,
            journey_id=journey_id,
            bus_id=str(journey["bus_id"]).strip(),
            seat_number=seat_number,
            booking_date=date.today().isoformat(),
            passenger_age=passenger.age,
            base_fare=fare.base_fare,
            discount_percent=fare.discount_percentage,
            fare_amount=fare.final_fare,
            booking_status="CONFIRMED",
            payment_status=payment_status,
            data_source="SYNTHETIC"
        )

        self.bookings.append(booking)

        self.reserved_seats.setdefault(
            journey_id, set()
        ).add(seat_number)

        self.booking_counter += 1

        return booking

    # ========================================================
    # 4. NORMAL TICKET BOOKING
    # ========================================================

    def book_ticket(
        self,
        passenger: Passenger,
        journey_id: str,
        seat_number: str,
        payment_status: str = "PAID"
    ) -> Booking:
        """Create a booking after validating passenger and seat."""

        if not isinstance(passenger, Passenger):
            raise TypeError("A valid Passenger object is required.")

        journey_id = str(journey_id).strip()
        seat_number = str(seat_number).strip().upper()

        journey = self.get_journey(journey_id)

        travel_date = date.fromisoformat(
            journey["travel_date"]
        )

        if travel_date < date.today():
            raise ValueError(
                "Cannot book a journey in the past."
            )

        if seat_number not in self.get_available_seats(journey_id):
            raise ValueError(
                f"Seat {seat_number} is unavailable or invalid."
            )

        return self._create_booking(
            passenger,
            journey_id,
            seat_number,
            payment_status
        )

    # ========================================================
    # 5. WAITING-LIST REGISTRATION
    # ========================================================

    def join_waiting_list(
        self,
        passenger: Passenger,
        journey_id: str,
        preferred_seat_type: str = "ANY"
    ) -> dict:
        """Add a passenger to a full journey's waiting list."""

        if not isinstance(passenger, Passenger):
            raise TypeError(
                "A valid Passenger object is required."
            )

        journey_id = str(journey_id).strip()

        journey = self.get_journey(journey_id)

        travel_date = date.fromisoformat(
            journey["travel_date"]
        )

        if travel_date < date.today():
            raise ValueError(
                "Cannot join waiting list for a past journey."
            )

        if self.get_available_seat_count(journey_id) > 0:
            raise ValueError(
                "Seats are available. Book a ticket instead."
            )

        waiting_record = (
            self.waiting_list_manager.add_to_waiting_list(
                passenger={
                    "passenger_id": passenger.passenger_id
                },
                journey=journey,
                preferred_seat_type=preferred_seat_type
            )
        )

        passenger_key = (
            journey_id,
            passenger.passenger_id
        )

        self.waiting_passengers[passenger_key] = passenger

        return waiting_record

    # ========================================================
    # 6. WAITING-LIST INFORMATION
    # ========================================================

    def get_waiting_queue(self, journey_id: str) -> list[dict]:
        """Return the active FIFO queue for a journey."""

        self.get_journey(journey_id)

        return self.waiting_list_manager.get_queue(
            str(journey_id).strip()
        )

    def get_waiting_queue_size(self, journey_id: str) -> int:
        """Return the number of passengers waiting."""

        self.get_journey(journey_id)

        return self.waiting_list_manager.get_queue_size(
            str(journey_id).strip()
        )

    def cancel_waiting_request(
        self,
        waiting_list_id: str
    ) -> bool:
        """Cancel an active waiting-list request."""

        record = self.waiting_list_manager.get_waiting_record(
            waiting_list_id
        )

        if record is None:
            raise ValueError(
                "Waiting-list record not found."
            )

        return self.waiting_list_manager.cancel_waiting_request(
            waiting_list_id
        )

    # ========================================================
    # 7. AUTOMATIC FIFO PROMOTION
    # ========================================================

    def _promote_next_waiting_passenger(
        self,
        journey_id: str,
        released_seat: str
    ) -> Optional[Booking]:
        """
        Promote the first waiting passenger and assign
        the released seat.
        """

        self.last_promoted_booking = None

        promoted_record = (
            self.waiting_list_manager.promote_next(
                journey_id,
                [released_seat]
            )
        )

        if promoted_record is None:
            return None

        passenger_key = (
            journey_id,
            promoted_record["passenger_id"]
        )

        passenger = self.waiting_passengers.get(
            passenger_key
        )

        if passenger is None:
            # Restore queue status if passenger details are missing.
            for record in self.waiting_list_manager.records:
                if (
                    record["waiting_list_id"]
                    == promoted_record["waiting_list_id"]
                ):
                    record["status"] = "WAITING"
                    record["assigned_seat"] = None
                    break

            raise ValueError(
                "Passenger details unavailable for promotion."
            )

        try:
            booking = self._create_booking(
                passenger=passenger,
                journey_id=journey_id,
                seat_number=released_seat,
                payment_status="PAID"
            )

        except Exception:
            # Restore the waiting request if booking creation fails.
            for record in self.waiting_list_manager.records:
                if (
                    record["waiting_list_id"]
                    == promoted_record["waiting_list_id"]
                ):
                    record["status"] = "WAITING"
                    record["assigned_seat"] = None
                    break

            raise

        self.last_promoted_booking = booking

        del self.waiting_passengers[passenger_key]

        return booking

    # ========================================================
    # 8. FIND BOOKING
    # ========================================================

    def find_booking(
        self,
        booking_id: str
    ) -> Optional[Booking]:
        """Find a booking using its booking ID."""

        booking_id = str(booking_id).strip().upper()

        for booking in self.bookings:
            if booking.booking_id == booking_id:
                return booking

        return None

    # ========================================================
    # 9. CANCEL BOOKING AND PROMOTE WAITING PASSENGER
    # ========================================================

    def cancel_booking(self, booking_id: str) -> bool:
        """
        Cancel a confirmed booking, release its seat,
        and automatically promote the first waiting passenger.
        """

        booking = self.find_booking(booking_id)

        if booking is None:
            raise ValueError("Booking not found.")

        if booking.booking_status != "CONFIRMED":
            return False

        if not booking.cancel():
            return False

        journey_id = booking.journey_id
        released_seat = booking.seat_number

        reserved = self.reserved_seats.get(
            journey_id, set()
        )

        reserved.discard(released_seat)

        # Automatically promote the first waiting passenger.
        promoted_booking = self._promote_next_waiting_passenger(
            journey_id,
            released_seat
        )

        if promoted_booking is not None:
            print("\nWAITING LIST PROMOTION")
            print("-" * 45)
            print(
                f"Passenger ID : {promoted_booking.passenger_id}"
            )
            print(
                f"Booking ID   : {promoted_booking.booking_id}"
            )
            print(
                f"Assigned seat: {promoted_booking.seat_number}"
            )
            print(
                f"Journey ID   : {promoted_booking.journey_id}"
            )
            print("Status       : CONFIRMED")

        return True

    # ========================================================
    # 10. BOOKING DETAILS
    # ========================================================

    def get_booking_details(
        self,
        booking_id: str
    ) -> Optional[dict]:
        """Return booking details for a booking ID."""

        booking = self.find_booking(booking_id)

        if booking is None:
            return None

        return booking.get_details()

    # ========================================================
    # 11. JOURNEY SUMMARY
    # ========================================================

    def get_journey_summary(self, journey_id: str) -> dict:
        """Return journey details and current seat availability."""

        journey = self.get_journey(journey_id)

        return {
            "journey_id": journey["journey_id"],
            "travel_date": journey["travel_date"],
            "origin": journey["origin_stop_name"],
            "destination": journey["destination_stop_name"],
            "departure_time": journey["departure_time"],
            "arrival_time": journey["arrival_time"],
            "bus_id": journey["bus_id"],
            "total_seats": int(journey["seat_capacity"]),
            "available_seats": self.get_available_seat_count(
                journey_id
            ),
            "waiting_passengers": self.get_waiting_queue_size(
                journey_id
            )
        }
