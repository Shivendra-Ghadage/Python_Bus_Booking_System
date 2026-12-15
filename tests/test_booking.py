
"""
Python Bus Booking System
Module: Booking Unit Tests

Tests booking creation, validation, unique IDs,
cancellation, payment updates and serialization.
"""

import unittest
from src.booking import Booking


class TestBooking(unittest.TestCase):

    def create_booking(self, **overrides):
        """Create a valid booking for unit testing."""

        booking_data = {
            "booking_id": "BK0000001",
            "passenger_id": "P000001",
            "journey_id": "J20261215_trip_1330_0",
            "bus_id": "BUS000001",
            "seat_number": "S01",
            "booking_date": "2026-12-14",
            "passenger_age": 25,
            "base_fare": 100.0,
            "discount_percent": 0.0,
            "fare_amount": 100.0,
            "booking_status": "CONFIRMED",
            "payment_status": "PAID",
            "data_source": "TEST",
        }

        booking_data.update(overrides)
        return Booking(**booking_data)

    # --------------------------------------------------
    # TEST 1: BOOKING CREATION
    # --------------------------------------------------

    def test_booking_creation(self):
        booking = self.create_booking()

        self.assertEqual(booking.booking_id, "BK0000001")
        self.assertEqual(booking.passenger_id, "P000001")
        self.assertEqual(booking.booking_status, "CONFIRMED")
        self.assertEqual(booking.payment_status, "PAID")

    # --------------------------------------------------
    # TEST 2: BOOKING ID GENERATION
    # --------------------------------------------------

    def test_generate_booking_id(self):
        self.assertEqual(
            Booking.generate_booking_id(1),
            "BK0000001",
        )

        self.assertEqual(
            Booking.generate_booking_id(100),
            "BK0000100",
        )

    # --------------------------------------------------
    # TEST 3: INVALID BOOKING ID SEQUENCE
    # --------------------------------------------------

    def test_invalid_booking_id_sequence(self):
        for sequence in [0, -1, 1.5, "abc", True]:
            with self.subTest(sequence=sequence):
                with self.assertRaises(ValueError):
                    Booking.generate_booking_id(sequence)

    # --------------------------------------------------
    # TEST 4: INVALID PASSENGER ID
    # --------------------------------------------------

    def test_empty_passenger_id(self):
        with self.assertRaises(ValueError):
            self.create_booking(passenger_id=" ")

    # --------------------------------------------------
    # TEST 5: INVALID SEAT NUMBER
    # --------------------------------------------------

    def test_invalid_seat_number(self):
        with self.assertRaises(ValueError):
            self.create_booking(seat_number="A01")

    # --------------------------------------------------
    # TEST 6: INVALID PASSENGER AGE
    # --------------------------------------------------

    def test_invalid_passenger_age(self):
        for age in [0, 121]:
            with self.subTest(age=age):
                with self.assertRaises(ValueError):
                    self.create_booking(passenger_age=age)

    # --------------------------------------------------
    # TEST 7: INVALID FARE
    # --------------------------------------------------

    def test_negative_base_fare(self):
        with self.assertRaises(ValueError):
            self.create_booking(base_fare=-100.0)

    def test_negative_fare_amount(self):
        with self.assertRaises(ValueError):
            self.create_booking(fare_amount=-10.0)

    def test_invalid_discount_percentage(self):
        for discount in [-1, 101]:
            with self.subTest(discount=discount):
                with self.assertRaises(ValueError):
                    self.create_booking(
                        discount_percent=discount
                    )

    # --------------------------------------------------
    # TEST 8: FARE VALIDATION
    # --------------------------------------------------

    def test_incorrect_fare_calculation(self):
        with self.assertRaises(ValueError):
            self.create_booking(fare_amount=90.0)

    # --------------------------------------------------
    # TEST 9: INVALID BOOKING DATE
    # --------------------------------------------------

    def test_invalid_booking_date(self):
        with self.assertRaises(ValueError):
            self.create_booking(booking_date="invalid-date")

    # --------------------------------------------------
    # TEST 10: INVALID BOOKING STATUS
    # --------------------------------------------------

    def test_invalid_booking_status(self):
        with self.assertRaises(ValueError):
            self.create_booking(
                booking_status="UNKNOWN"
            )

    # --------------------------------------------------
    # TEST 11: INVALID PAYMENT STATUS
    # --------------------------------------------------

    def test_invalid_payment_status(self):
        with self.assertRaises(ValueError):
            self.create_booking(
                payment_status="UNKNOWN"
            )

    # --------------------------------------------------
    # TEST 12: BOOKING CANCELLATION
    # --------------------------------------------------

    def test_cancel_confirmed_booking(self):
        booking = self.create_booking()

        result = booking.cancel()

        self.assertTrue(result)
        self.assertEqual(booking.booking_status, "CANCELLED")
        self.assertEqual(booking.payment_status, "REFUNDED")

    # --------------------------------------------------
    # TEST 13: PREVENT REPEATED CANCELLATION
    # --------------------------------------------------

    def test_cancel_already_cancelled_booking(self):
        booking = self.create_booking()
        booking.cancel()

        result = booking.cancel()

        self.assertFalse(result)
        self.assertEqual(booking.booking_status, "CANCELLED")

    # --------------------------------------------------
    # TEST 14: CANCEL BOOKING WITH PENDING PAYMENT
    # --------------------------------------------------

    def test_cancel_pending_payment_booking(self):
        booking = self.create_booking(
            payment_status="PENDING"
        )

        result = booking.cancel()

        self.assertTrue(result)
        self.assertEqual(booking.booking_status, "CANCELLED")
        self.assertEqual(booking.payment_status, "PENDING")

    # --------------------------------------------------
    # TEST 15: MARK PAYMENT AS PAID
    # --------------------------------------------------

    def test_mark_as_paid(self):
        booking = self.create_booking(
            payment_status="PENDING"
        )

        result = booking.mark_as_paid()

        self.assertTrue(result)
        self.assertEqual(booking.payment_status, "PAID")

    # --------------------------------------------------
    # TEST 16: PREVENT REPEATED PAYMENT UPDATE
    # --------------------------------------------------

    def test_mark_already_paid_booking(self):
        booking = self.create_booking()

        result = booking.mark_as_paid()

        self.assertFalse(result)
        self.assertEqual(booking.payment_status, "PAID")

    # --------------------------------------------------
    # TEST 17: PREVENT PAYMENT AFTER CANCELLATION
    # --------------------------------------------------

    def test_mark_cancelled_booking_as_paid(self):
        booking = self.create_booking()
        booking.cancel()

        result = booking.mark_as_paid()

        self.assertFalse(result)
        self.assertEqual(booking.payment_status, "REFUNDED")

    # --------------------------------------------------
    # TEST 18: BOOKING SERIALIZATION
    # --------------------------------------------------

    def test_get_details(self):
        booking = self.create_booking()

        details = booking.get_details()

        self.assertIsInstance(details, dict)
        self.assertEqual(details["booking_id"], "BK0000001")
        self.assertEqual(details["fare_amount"], 100.0)

    # --------------------------------------------------
    # TEST 19: CREATE BOOKING FROM DICTIONARY
    # --------------------------------------------------

    def test_from_dict(self):
        original = self.create_booking()
        booking_data = original.get_details()

        restored = Booking.from_dict(booking_data)

        self.assertIsInstance(restored, Booking)
        self.assertEqual(restored.booking_id, original.booking_id)
        self.assertEqual(restored.fare_amount, original.fare_amount)

    # --------------------------------------------------
    # TEST 20: STRING REPRESENTATION
    # --------------------------------------------------

    def test_booking_string_representation(self):
        booking = self.create_booking()

        result = str(booking)

        self.assertIn("BK0000001", result)
        self.assertIn("P000001", result)
        self.assertIn("CONFIRMED", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
