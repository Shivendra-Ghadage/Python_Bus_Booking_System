
"""
Python Bus Booking System
Module: Fare Calculation Tests

Tests:
1. Fare input validation
2. Age-based discount calculation
3. Final fare calculation
4. Fare breakdown
5. Fare display output
"""

import unittest
from io import StringIO
from contextlib import redirect_stdout

from src.fare import (
    FareBreakdown,
    validate_fare_inputs,
    get_discount_percentage,
    calculate_fare,
    get_fare_breakdown,
    display_fare_details
)


class TestFareInputValidation(unittest.TestCase):

    def test_valid_fare_inputs(self):
        self.assertIsNone(validate_fare_inputs(100, 25))

    def test_zero_base_fare(self):
        self.assertIsNone(validate_fare_inputs(0, 25))

    def test_negative_base_fare(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs(-100, 25)

    def test_string_base_fare(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs("100", 25)

    def test_boolean_base_fare(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs(True, 25)

    def test_infinite_base_fare(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs(float("inf"), 25)

    def test_nan_base_fare(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs(float("nan"), 25)

    def test_invalid_age_type(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs(100, 25.5)

    def test_boolean_age(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs(100, True)

    def test_age_below_one(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs(100, 0)

    def test_age_above_120(self):
        with self.assertRaises(ValueError):
            validate_fare_inputs(100, 121)


class TestDiscountCalculation(unittest.TestCase):

    def test_child_discount(self):
        self.assertEqual(get_discount_percentage(10), 50.0)

    def test_age_11_discount(self):
        self.assertEqual(get_discount_percentage(11), 50.0)

    def test_age_12_no_discount(self):
        self.assertEqual(get_discount_percentage(12), 0.0)

    def test_adult_no_discount(self):
        self.assertEqual(get_discount_percentage(25), 0.0)

    def test_age_59_no_discount(self):
        self.assertEqual(get_discount_percentage(59), 0.0)

    def test_senior_citizen_discount(self):
        self.assertEqual(get_discount_percentage(60), 30.0)

    def test_age_65_discount(self):
        self.assertEqual(get_discount_percentage(65), 30.0)

    def test_invalid_age_for_discount(self):
        with self.assertRaises(ValueError):
            get_discount_percentage(121)


class TestFareCalculation(unittest.TestCase):

    def test_child_final_fare(self):
        self.assertEqual(calculate_fare(100, 10), 50.0)

    def test_adult_final_fare(self):
        self.assertEqual(calculate_fare(100, 25), 100.0)

    def test_senior_final_fare(self):
        self.assertEqual(calculate_fare(100, 65), 70.0)

    def test_zero_fare(self):
        self.assertEqual(calculate_fare(0, 25), 0.0)

    def test_decimal_fare_rounding(self):
        self.assertEqual(calculate_fare(99.99, 10), 49.99)

    def test_fare_rounding_to_two_decimal_places(self):
        self.assertEqual(calculate_fare(100.55, 65), 70.38)

    def test_invalid_fare_calculation(self):
        with self.assertRaises(ValueError):
            calculate_fare(-100, 25)


class TestFareBreakdown(unittest.TestCase):

    def test_child_fare_breakdown(self):
        result = get_fare_breakdown(100, 10)

        self.assertIsInstance(result, FareBreakdown)
        self.assertEqual(result.base_fare, 100.0)
        self.assertEqual(result.passenger_age, 10)
        self.assertEqual(result.discount_percentage, 50.0)
        self.assertEqual(result.discount_amount, 50.0)
        self.assertEqual(result.final_fare, 50.0)

    def test_adult_fare_breakdown(self):
        result = get_fare_breakdown(100, 25)

        self.assertEqual(result.discount_percentage, 0.0)
        self.assertEqual(result.discount_amount, 0.0)
        self.assertEqual(result.final_fare, 100.0)

    def test_senior_fare_breakdown(self):
        result = get_fare_breakdown(450, 65)

        self.assertEqual(result.discount_percentage, 30.0)
        self.assertEqual(result.discount_amount, 135.0)
        self.assertEqual(result.final_fare, 315.0)

    def test_breakdown_to_dictionary(self):
        result = get_fare_breakdown(100, 10)
        data = result.to_dict()

        self.assertIsInstance(data, dict)
        self.assertEqual(data["base_fare"], 100.0)
        self.assertEqual(data["passenger_age"], 10)
        self.assertEqual(data["discount_percentage"], 50.0)
        self.assertEqual(data["discount_amount"], 50.0)
        self.assertEqual(data["final_fare"], 50.0)


class TestFareDisplay(unittest.TestCase):

    def test_display_fare_details(self):
        output = StringIO()

        with redirect_stdout(output):
            display_fare_details(100, 10)

        result = output.getvalue()

        self.assertIn("FARE DETAILS", result)
        self.assertIn("Passenger Age", result)
        self.assertIn("Base Fare", result)
        self.assertIn("50%", result)
        self.assertIn("Discount Amount", result)
        self.assertIn("Final Payable Fare", result)
        self.assertIn("50.00", result)

    def test_display_invalid_fare(self):
        with self.assertRaises(ValueError):
            display_fare_details(-100, 25)


if __name__ == "__main__":
    unittest.main()
