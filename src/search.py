
"""
Python Bus Booking System
Module: Search Management

Provides search functionality for:
- Journeys
- Passengers
- Bookings
"""

from datetime import date, datetime


class SearchManager:
    """Handles search operations for the bus booking system."""

    def __init__(
        self,
        journeys=None,
        passengers=None,
        bookings=None
    ):
        self.journeys = journeys if journeys is not None else []
        self.passengers = passengers if passengers is not None else []
        self.bookings = bookings if bookings is not None else []

    # ========================================================
    # 1. HELPER METHOD
    # ========================================================

    @staticmethod
    def _get_value(record, field):
        """Read a field from either a dictionary or an object."""

        if isinstance(record, dict):
            return record.get(field)

        return getattr(record, field, None)

    @staticmethod
    def _normalize(value):
        """Normalize text for case-insensitive searching."""

        if value is None:
            return ""

        return str(value).strip().lower()

    # ========================================================
    # 2. SEARCH JOURNEYS BY ORIGIN AND DESTINATION
    # ========================================================

    def search_journeys(
        self,
        origin=None,
        destination=None
    ):
        """Search journeys using origin and destination."""

        results = []

        origin = self._normalize(origin)
        destination = self._normalize(destination)

        for journey in self.journeys:

            journey_origin = self._normalize(
                self._get_value(
                    journey,
                    "origin_stop_name"
                )
            )

            journey_destination = self._normalize(
                self._get_value(
                    journey,
                    "destination_stop_name"
                )
            )

            origin_match = (
                not origin
                or origin in journey_origin
            )

            destination_match = (
                not destination
                or destination in journey_destination
            )

            if origin_match and destination_match:
                results.append(journey)

        return results

    # ========================================================
    # 3. SEARCH JOURNEYS BY TRAVEL DATE
    # ========================================================

    def search_journeys_by_date(self, travel_date):
        """Find journeys operating on a particular date."""

        if isinstance(travel_date, date):
            travel_date = travel_date.isoformat()

        else:
            travel_date = str(travel_date).strip()

            try:
                datetime.strptime(
                    travel_date,
                    "%Y-%m-%d"
                )
            except ValueError:
                raise ValueError(
                    "Travel date must use YYYY-MM-DD format."
                )

        return [
            journey
            for journey in self.journeys
            if self._get_value(
                journey,
                "travel_date"
            ) == travel_date
        ]

    # ========================================================
    # 4. SEARCH JOURNEYS BY ROUTE ID
    # ========================================================

    def search_journeys_by_route(self, route_id):
        """Find journeys belonging to a particular route."""

        route_id = self._normalize(route_id)

        return [
            journey
            for journey in self.journeys
            if self._normalize(
                self._get_value(journey, "route_id")
            ) == route_id
        ]

    # ========================================================
    # 5. SEARCH JOURNEY BY JOURNEY ID
    # ========================================================

    def search_journey_by_id(self, journey_id):
        """Find a single journey using its ID."""

        journey_id = self._normalize(journey_id)

        for journey in self.journeys:

            current_id = self._normalize(
                self._get_value(
                    journey,
                    "journey_id"
                )
            )

            if current_id == journey_id:
                return journey

        return None

    # ========================================================
    # 6. SEARCH PASSENGERS
    # ========================================================

    def search_passengers(self, keyword):
        """
        Search passengers by ID, name, email or phone.
        """

        keyword = self._normalize(keyword)

        if not keyword:
            raise ValueError(
                "Passenger search keyword cannot be empty."
            )

        results = []

        searchable_fields = [
            "passenger_id",
            "passenger_name",
            "email",
            "phone",
        ]

        for passenger in self.passengers:

            for field in searchable_fields:

                value = self._normalize(
                    self._get_value(
                        passenger,
                        field
                    )
                )

                if keyword in value:
                    results.append(passenger)
                    break

        return results

    # ========================================================
    # 7. SEARCH PASSENGER BY ID
    # ========================================================

    def search_passenger_by_id(self, passenger_id):
        """Find a passenger using passenger ID."""

        passenger_id = self._normalize(passenger_id)

        for passenger in self.passengers:

            current_id = self._normalize(
                self._get_value(
                    passenger,
                    "passenger_id"
                )
            )

            if current_id == passenger_id:
                return passenger

        return None

    # ========================================================
    # 8. SEARCH BOOKINGS BY BOOKING ID
    # ========================================================

    def search_booking_by_id(self, booking_id):
        """Find a booking using booking ID."""

        booking_id = self._normalize(booking_id)

        for booking in self.bookings:

            current_id = self._normalize(
                self._get_value(
                    booking,
                    "booking_id"
                )
            )

            if current_id == booking_id:
                return booking

        return None

    # ========================================================
    # 9. SEARCH BOOKINGS BY PASSENGER ID
    # ========================================================

    def search_bookings_by_passenger(self, passenger_id):
        """Find all bookings belonging to a passenger."""

        passenger_id = self._normalize(passenger_id)

        return [
            booking
            for booking in self.bookings
            if self._normalize(
                self._get_value(
                    booking,
                    "passenger_id"
                )
            ) == passenger_id
        ]

    # ========================================================
    # 10. SEARCH BOOKINGS BY JOURNEY ID
    # ========================================================

    def search_bookings_by_journey(self, journey_id):
        """Find all bookings for a particular journey."""

        journey_id = self._normalize(journey_id)

        return [
            booking
            for booking in self.bookings
            if self._normalize(
                self._get_value(
                    booking,
                    "journey_id"
                )
            ) == journey_id
        ]

    # ========================================================
    # 11. FILTER BOOKINGS BY STATUS
    # ========================================================

    def filter_bookings_by_status(
        self,
        booking_status=None,
        payment_status=None
    ):
        """Filter bookings by booking and payment status."""

        booking_status = (
            self._normalize(booking_status)
            if booking_status is not None
            else ""
        )

        payment_status = (
            self._normalize(payment_status)
            if payment_status is not None
            else ""
        )

        results = []

        for booking in self.bookings:

            current_booking_status = self._normalize(
                self._get_value(
                    booking,
                    "booking_status"
                )
            )

            current_payment_status = self._normalize(
                self._get_value(
                    booking,
                    "payment_status"
                )
            )

            booking_match = (
                not booking_status
                or current_booking_status == booking_status
            )

            payment_match = (
                not payment_status
                or current_payment_status == payment_status
            )

            if booking_match and payment_match:
                results.append(booking)

        return results

    # ========================================================
    # 12. SEARCH SUMMARY
    # ========================================================

    def get_search_summary(self):
        """Return a summary of available search records."""

        return {
            "total_journeys": len(self.journeys),
            "total_passengers": len(self.passengers),
            "total_bookings": len(self.bookings),
        }
