
import csv
import json
import unittest

from pathlib import Path
from collections import defaultdict
from datetime import date


# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

EXPECTED_COUNTS = {
    "routes.csv": 346,
    "stops.csv": 7011,
    "buses.csv": 46770,
    "journeys.csv": 292140,
    "passengers.csv": 50000,
    "bookings.json": 100000,
    "waiting_list.json": 10000,
}

REQUIRED_COLUMNS = {
    "routes.csv": [
        "route_id",
        "route_short_name",
        "route_type",
    ],
    "stops.csv": [
        "stop_id",
        "stop_name",
        "stop_lat",
        "stop_lon",
    ],
    "buses.csv": [
        "bus_id",
        "registration_number",
        "bus_type",
        "seat_capacity",
        "status",
        "data_source",
    ],
    "journeys.csv": [
        "journey_id",
        "source_trip_id",
        "route_id",
        "service_id",
        "travel_date",
        "origin_stop_id",
        "origin_stop_name",
        "destination_stop_id",
        "destination_stop_name",
        "departure_time",
        "arrival_time",
        "trip_headsign",
        "direction_id",
        "shape_id",
        "stop_count",
        "bus_id",
        "seat_capacity",
    ],
    "passengers.csv": [
        "passenger_id",
        "first_name",
        "last_name",
        "age",
        "gender",
        "email",
        "phone",
        "city",
        "registration_date",
        "data_source",
    ],
}

BOOKING_REQUIRED_FIELDS = [
    "booking_id",
    "passenger_id",
    "journey_id",
    "bus_id",
    "seat_number",
    "booking_date",
    "passenger_age",
    "base_fare",
    "discount_percent",
    "fare_amount",
    "booking_status",
    "payment_status",
    "data_source",
]

WAITING_REQUIRED_FIELDS = [
    "waiting_list_id",
    "passenger_id",
    "journey_id",
    "preferred_seat_type",
    "queue_position",
    "request_date",
    "status",
    "data_source",
]


# ============================================================
# DATA LOADING UTILITIES
# ============================================================

def load_csv(file_name):
    file_path = DATA_DIR / file_name

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        return list(csv.DictReader(file))


def load_json(file_name):
    file_path = DATA_DIR / file_name

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def expected_fare(base_fare, age):
    if age < 12:
        discount = 50
    elif age >= 60:
        discount = 30
    else:
        discount = 0

    fare = base_fare * (1 - discount / 100)

    return round(fare, 2), discount


# ============================================================
# DATA QUALITY TESTS
# ============================================================

class TestStorageDataQuality(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        print("\nLoading project datasets for quality audit...")

        for file_name in EXPECTED_COUNTS:
            file_path = DATA_DIR / file_name

            if not file_path.exists():
                raise FileNotFoundError(
                    f"Required dataset missing: {file_path}"
                )

        cls.routes = load_csv("routes.csv")
        cls.stops = load_csv("stops.csv")
        cls.buses = load_csv("buses.csv")
        cls.journeys = load_csv("journeys.csv")
        cls.passengers = load_csv("passengers.csv")

        cls.bookings = load_json("bookings.json")
        cls.waiting_list = load_json("waiting_list.json")

        cls.route_ids = {
            row["route_id"] for row in cls.routes
        }

        cls.stop_ids = {
            row["stop_id"] for row in cls.stops
        }

        cls.bus_lookup = {
            row["bus_id"]: row for row in cls.buses
        }

        cls.journey_lookup = {
            row["journey_id"]: row for row in cls.journeys
        }

        cls.passenger_ids = {
            row["passenger_id"] for row in cls.passengers
        }

    # --------------------------------------------------------
    # TEST 1: FILE RECORD COUNTS
    # --------------------------------------------------------

    def test_01_dataset_record_counts(self):
        """Check fixed dataset sizes and minimum sizes for live data."""

        actual_counts = {
            "routes.csv": len(self.routes),
            "stops.csv": len(self.stops),
            "buses.csv": len(self.buses),
            "journeys.csv": len(self.journeys),
            "passengers.csv": len(self.passengers),
            "bookings.json": len(self.bookings),
            "waiting_list.json": len(self.waiting_list),
        }

        fixed_datasets = {
            "routes.csv",
            "stops.csv",
            "buses.csv",
            "journeys.csv",
            "waiting_list.json",
        }

        application_data_files = {
            "passengers.csv",
            "bookings.json",
        }

        for file_name, expected_count in EXPECTED_COUNTS.items():
            actual_count = actual_counts[file_name]

            with self.subTest(file=file_name):
                if file_name in fixed_datasets:
                    self.assertEqual(
                        actual_count,
                        expected_count,
                        f"Incorrect record count in {file_name}",
                    )

                elif file_name in application_data_files:
                    self.assertGreaterEqual(
                        actual_count,
                        expected_count,
                        f"{file_name} has fewer records than expected",
                    )

        print(
            "PASS - Dataset record counts "
            "(fixed files exact; application files minimum)"
        )

    # --------------------------------------------------------
    # TEST 2: REQUIRED COLUMNS
    # --------------------------------------------------------

    def test_02_required_columns(self):
        for file_name, required_columns in REQUIRED_COLUMNS.items():

            with self.subTest(file=file_name):
                records = {
                    "routes.csv": self.routes,
                    "stops.csv": self.stops,
                    "buses.csv": self.buses,
                    "journeys.csv": self.journeys,
                    "passengers.csv": self.passengers,
                }[file_name]

                actual_columns = set(records[0].keys())
                missing_columns = set(required_columns) - actual_columns

                self.assertFalse(
                    missing_columns,
                    f"{file_name} missing columns: {missing_columns}",
                )

        for booking in self.bookings:
            self.assertTrue(
                set(BOOKING_REQUIRED_FIELDS).issubset(booking.keys())
            )

        for record in self.waiting_list:
            self.assertTrue(
                set(WAITING_REQUIRED_FIELDS).issubset(record.keys())
            )

        print("PASS - Required dataset columns and fields")

    # --------------------------------------------------------
    # TEST 3: UNIQUE IDENTIFIERS
    # --------------------------------------------------------

    def test_03_unique_identifiers(self):
        datasets = {
            "routes": [row["route_id"] for row in self.routes],
            "stops": [row["stop_id"] for row in self.stops],
            "buses": [row["bus_id"] for row in self.buses],
            "journeys": [
                row["journey_id"] for row in self.journeys
            ],
            "passengers": [
                row["passenger_id"] for row in self.passengers
            ],
            "bookings": [
                row["booking_id"] for row in self.bookings
            ],
            "waiting_list": [
                row["waiting_list_id"]
                for row in self.waiting_list
            ],
        }

        for dataset_name, identifiers in datasets.items():
            with self.subTest(dataset=dataset_name):
                self.assertEqual(
                    len(identifiers),
                    len(set(identifiers)),
                    f"Duplicate identifiers in {dataset_name}",
                )

        print("PASS - All dataset identifiers are unique")

    # --------------------------------------------------------
    # TEST 4: JOURNEY RELATIONSHIPS
    # --------------------------------------------------------

    def test_04_journey_relationships(self):
        for journey in self.journeys:
            self.assertIn(journey["route_id"], self.route_ids)
            self.assertIn(journey["origin_stop_id"], self.stop_ids)
            self.assertIn(journey["destination_stop_id"], self.stop_ids)
            self.assertIn(journey["bus_id"], self.bus_lookup)

            bus = self.bus_lookup[journey["bus_id"]]

            self.assertEqual(
                int(journey["seat_capacity"]),
                int(bus["seat_capacity"]),
            )

        print("PASS - Journey route, stop and bus relationships")

    # --------------------------------------------------------
    # TEST 5: PASSENGER DATA QUALITY
    # --------------------------------------------------------

    def test_05_passenger_data_quality(self):
        emails = set()
        phones = set()

        for passenger in self.passengers:
            self.assertTrue(1 <= int(passenger["age"]) <= 100)
            self.assertEqual(passenger["data_source"], "SYNTHETIC")

            self.assertNotIn(passenger["email"], emails)
            self.assertNotIn(passenger["phone"], phones)

            emails.add(passenger["email"])
            phones.add(passenger["phone"])

        print("PASS - Passenger data quality")

    # --------------------------------------------------------
    # TEST 6: BOOKING RELATIONSHIPS AND SEATS
    # --------------------------------------------------------

    def test_06_booking_relationships_and_seats(self):
        allocated_seats = set()
        journey_seat_counts = defaultdict(int)

        for booking in self.bookings:
            self.assertIn(booking["passenger_id"], self.passenger_ids)
            self.assertIn(booking["journey_id"], self.journey_lookup)

            journey = self.journey_lookup[booking["journey_id"]]

            self.assertEqual(booking["bus_id"], journey["bus_id"])

            seat_key = (
                booking["journey_id"],
                booking["seat_number"],
            )

            self.assertNotIn(seat_key, allocated_seats)
            allocated_seats.add(seat_key)

            journey_seat_counts[booking["journey_id"]] += 1

        for journey_id, allocated_count in journey_seat_counts.items():
            journey = self.journey_lookup[journey_id]

            self.assertLessEqual(
                allocated_count,
                int(journey["seat_capacity"]),
            )

        print("PASS - Booking references and seat allocations")

    # --------------------------------------------------------
    # TEST 7: BOOKING FARE AND PAYMENT VALIDATION
    # --------------------------------------------------------

    def test_07_booking_fare_and_payment(self):
        for booking in self.bookings:
            age = int(booking["passenger_age"])
            base_fare = float(booking["base_fare"])

            fare, discount = expected_fare(base_fare, age)

            self.assertEqual(float(booking["fare_amount"]), fare)

            self.assertEqual(
                int(booking["discount_percent"]),
                discount,
            )

            if booking["booking_status"] == "CONFIRMED":
                self.assertEqual(booking["payment_status"], "PAID")

            elif booking["booking_status"] == "CANCELLED":
                self.assertEqual(booking["payment_status"], "REFUNDED")

            else:
                self.fail(
                    f"Invalid booking status: {booking['booking_status']}"
                )

            self.assertEqual(booking["data_source"], "SYNTHETIC")

        print("PASS - Booking fares and payment statuses")

    # --------------------------------------------------------
    # TEST 8: BOOKING DATE VALIDATION
    # --------------------------------------------------------

    def test_08_booking_dates(self):
        for booking in self.bookings:
            journey = self.journey_lookup[booking["journey_id"]]

            booking_date = date.fromisoformat(booking["booking_date"])
            travel_date = date.fromisoformat(journey["travel_date"])

            self.assertLessEqual(booking_date, travel_date)

        print("PASS - Booking dates")

    # --------------------------------------------------------
    # TEST 9: WAITING LIST RELATIONSHIPS
    # --------------------------------------------------------

    def test_09_waiting_list_relationships(self):
        valid_preferences = {"ANY", "WINDOW", "AISLE"}

        for record in self.waiting_list:
            self.assertIn(record["passenger_id"], self.passenger_ids)
            self.assertIn(record["journey_id"], self.journey_lookup)

            self.assertIn(
                record["preferred_seat_type"],
                valid_preferences,
            )

            self.assertEqual(record["status"], "WAITING")
            self.assertEqual(record["data_source"], "SYNTHETIC")

            request_date = date.fromisoformat(record["request_date"])

            travel_date = date.fromisoformat(
                self.journey_lookup[record["journey_id"]]["travel_date"]
            )

            self.assertLessEqual(request_date, travel_date)

        print("PASS - Waiting-list relationships")

    # --------------------------------------------------------
    # TEST 10: FIFO QUEUE VALIDATION
    # --------------------------------------------------------

    def test_10_waiting_list_fifo_order(self):
        queue_groups = defaultdict(list)

        for record in self.waiting_list:
            queue_groups[record["journey_id"]].append(record)

        for journey_id, records in queue_groups.items():
            ordered_records = sorted(
                records,
                key=lambda record: (
                    record["request_date"],
                    record["waiting_list_id"],
                ),
            )

            actual_positions = [
                int(record["queue_position"])
                for record in ordered_records
            ]

            expected_positions = list(
                range(1, len(ordered_records) + 1)
            )

            self.assertEqual(
                actual_positions,
                expected_positions,
                f"FIFO queue order incorrect for {journey_id}",
            )

        print("PASS - Waiting-list FIFO ordering")


# ============================================================
# TEST EXECUTION
# ============================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
