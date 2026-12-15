
import csv
import heapq
import json
import random
from pathlib import Path
from datetime import datetime, timedelta
from collections import defaultdict


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

OPERATING_START_DATE = datetime(2026, 12, 15).date()
OPERATING_DAYS = 30
OPERATING_END_DATE = OPERATING_START_DATE + timedelta(days=OPERATING_DAYS - 1)

RANDOM_SEED = 42
TURNAROUND_MINUTES = 10

PASSENGER_COUNT = 50_000
BOOKING_COUNT = 100_000

BASE_FARE = 50.0

GTFS_FILES = {
    "agency": "agency.txt",
    "calendar": "calendar.txt",
    "routes": "routes.txt",
    "shapes": "shapes.txt",
    "stop_times": "stop_times.txt",
    "stops": "stops.txt",
    "trips": "trips.txt",
    "feed_info": "feed_info.txt",
}

UNIQUE_ID_COLUMNS = {
    "agency": ["agency_id"],
    "calendar": ["service_id"],
    "routes": ["route_id"],
    "stops": ["stop_id"],
    "trips": ["trip_id"],
}

REQUIRED_COLUMNS = {
    "agency": ["agency_name", "agency_url", "agency_timezone"],
    "calendar": [
        "service_id", "monday", "tuesday", "wednesday",
        "thursday", "friday", "saturday", "sunday",
        "start_date", "end_date",
    ],
    "routes": ["route_id", "route_short_name", "route_type"],
    "shapes": [
        "shape_id", "shape_pt_lat",
        "shape_pt_lon", "shape_pt_sequence",
    ],
    "stop_times": [
        "trip_id", "arrival_time", "departure_time",
        "stop_id", "stop_sequence",
    ],
    "stops": ["stop_id", "stop_name", "stop_lat", "stop_lon"],
    "trips": ["route_id", "service_id", "trip_id", "shape_id"],
    "feed_info": ["feed_publisher_name", "feed_lang"],
}

JOURNEY_COLUMNS = [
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
]

BUS_COLUMNS = [
    "bus_id",
    "registration_number",
    "bus_type",
    "seat_capacity",
    "status",
    "data_source",
]

PASSENGER_COLUMNS = [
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
]

BOOKING_FIELDS = [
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


# ============================================================
# 2. SYNTHETIC DATA VALUES
# ============================================================

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Arjun", "Sai",
    "Ishaan", "Reyansh", "Atharv", "Kabir", "Rohan",
    "Ananya", "Aadhya", "Diya", "Ira", "Saanvi",
    "Anika", "Myra", "Priya", "Neha", "Kavya",
]

LAST_NAMES = [
    "Patil", "Sharma", "Deshmukh", "Kulkarni", "Jadhav",
    "Pawar", "Shinde", "More", "Joshi", "Kadam",
    "Gaikwad", "Chavan", "Singh", "Verma", "Gupta",
]

CITIES = [
    "Pune", "Mumbai", "Nashik", "Nagpur",
    "Kolhapur", "Satara", "Sangli", "Solapur",
    "Ahmednagar", "Aurangabad",
]

GENDERS = ["Male", "Female", "Other"]
BUS_TYPES = ["AC", "NON_AC", "EXPRESS"]


# ============================================================
# 3. FILE AND CSV UTILITIES
# ============================================================

def load_gtfs_file(file_name):
    file_path = DATA_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(f"GTFS file not found: {file_path}")

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def load_all_gtfs_data():
    data = {}

    for table_name, file_name in GTFS_FILES.items():
        data[table_name] = load_gtfs_file(file_name)

    return data


def save_csv(file_name, records, columns):
    file_path = DATA_DIR / file_name

    with open(file_path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=columns,
            extrasaction="ignore",
        )

        writer.writeheader()
        writer.writerows(records)

    print(f"Created {file_name}: {len(records):,} records")


def inspect_gtfs_data(data):
    print("\n" + "=" * 65)
    print("GTFS DATASET INSPECTION")
    print("=" * 65)

    total_records = 0

    for table_name, records in data.items():
        count = len(records)
        total_records += count
        print(f"{table_name:<15} {count:>12,} records")

    print("-" * 65)
    print(f"{'TOTAL':<15} {total_records:>12,} records")


# ============================================================
# 4. GTFS VALIDATION
# ============================================================

def validate_gtfs_data(data):
    print("\nGTFS REQUIRED COLUMN VALIDATION")

    for table_name, required_columns in REQUIRED_COLUMNS.items():
        actual_columns = set(data[table_name][0].keys())

        missing_columns = [
            column for column in required_columns
            if column not in actual_columns
        ]

        if missing_columns:
            raise ValueError(
                f"{table_name}: missing columns {missing_columns}"
            )

        print(f"PASS - {table_name}: required columns available")


def validate_duplicates(data):
    print("\nGTFS DUPLICATE VALIDATION")

    for table_name, columns in UNIQUE_ID_COLUMNS.items():
        records = data[table_name]

        for column in columns:
            values = [record[column] for record in records]
            duplicate_count = len(values) - len(set(values))

            if duplicate_count:
                raise ValueError(
                    f"{table_name}: {duplicate_count} duplicate {column} values"
                )

            print(f"PASS - {table_name}.{column}: no duplicates")


def validate_missing_values(data):
    print("\nGTFS MISSING VALUE VALIDATION")

    for table_name, required_columns in REQUIRED_COLUMNS.items():
        missing_count = 0

        for record in data[table_name]:
            for column in required_columns:
                if not str(record.get(column, "")).strip():
                    missing_count += 1

        if missing_count:
            raise ValueError(
                f"{table_name}: {missing_count} required values missing"
            )

        print(f"PASS - {table_name}: no missing required values")


def run_all_validations(data):
    validate_gtfs_data(data)
    validate_duplicates(data)
    validate_missing_values(data)

    route_ids = {row["route_id"] for row in data["routes"]}
    service_ids = {row["service_id"] for row in data["calendar"]}
    trip_ids = {row["trip_id"] for row in data["trips"]}
    shape_ids = {row["shape_id"] for row in data["shapes"]}
    stop_ids = {row["stop_id"] for row in data["stops"]}

    checks = {
        "Trips to routes": all(
            row["route_id"] in route_ids for row in data["trips"]
        ),
        "Trips to calendar": all(
            row["service_id"] in service_ids for row in data["trips"]
        ),
        "Trips to shapes": all(
            row["shape_id"] in shape_ids for row in data["trips"]
        ),
        "Stop times to trips": all(
            row["trip_id"] in trip_ids for row in data["stop_times"]
        ),
        "Stop times to stops": all(
            row["stop_id"] in stop_ids for row in data["stop_times"]
        ),
    }

    print("\nGTFS RELATIONSHIP VALIDATION")

    for description, passed in checks.items():
        if not passed:
            raise ValueError(f"FAILED - {description}")

        print(f"PASS - {description}")


# ============================================================
# 5. OPERATING DATE GENERATION
# ============================================================

def generate_operating_dates():
    return [
        OPERATING_START_DATE + timedelta(days=day_number)
        for day_number in range(OPERATING_DAYS)
    ]


def is_service_active(service, travel_date):
    date_string = travel_date.strftime("%Y%m%d")

    if date_string < service["start_date"]:
        return False

    if date_string > service["end_date"]:
        return False

    weekday_columns = [
        "monday", "tuesday", "wednesday", "thursday",
        "friday", "saturday", "sunday",
    ]

    weekday_column = weekday_columns[travel_date.weekday()]

    return service[weekday_column] == "1"


# ============================================================
# 6. JOURNEY GENERATION
# ============================================================

def time_to_seconds(time_string):
    hours, minutes, seconds = map(int, time_string.split(":"))

    return hours * 3600 + minutes * 60 + seconds


def generate_journeys(data):
    print("\nGENERATING JOURNEYS")

    stops_lookup = {
        row["stop_id"]: row for row in data["stops"]
    }

    routes_lookup = {
        row["route_id"]: row for row in data["routes"]
    }

    calendar_lookup = {
        row["service_id"]: row for row in data["calendar"]
    }

    trips_lookup = {
        row["trip_id"]: row for row in data["trips"]
    }

    stop_times_by_trip = defaultdict(list)

    for row in data["stop_times"]:
        stop_times_by_trip[row["trip_id"]].append(row)

    for trip_id in stop_times_by_trip:
        stop_times_by_trip[trip_id].sort(
            key=lambda row: int(row["stop_sequence"])
        )

    journeys = []

    for travel_date in generate_operating_dates():
        for trip_id, trip in trips_lookup.items():
            service = calendar_lookup[trip["service_id"]]

            if not is_service_active(service, travel_date):
                continue

            trip_stops = stop_times_by_trip.get(trip_id, [])

            if len(trip_stops) < 2:
                continue

            first_stop_time = trip_stops[0]
            last_stop_time = trip_stops[-1]

            origin = stops_lookup[first_stop_time["stop_id"]]
            destination = stops_lookup[last_stop_time["stop_id"]]

            route = routes_lookup[trip["route_id"]]

            journey_id = (
                f"J{travel_date.strftime('%Y%m%d')}_{trip_id}"
            )

            journeys.append({
                "journey_id": journey_id,
                "source_trip_id": trip_id,
                "route_id": trip["route_id"],
                "service_id": trip["service_id"],
                "travel_date": travel_date.isoformat(),
                "origin_stop_id": origin["stop_id"],
                "origin_stop_name": origin["stop_name"],
                "destination_stop_id": destination["stop_id"],
                "destination_stop_name": destination["stop_name"],
                "departure_time": first_stop_time["departure_time"],
                "arrival_time": last_stop_time["arrival_time"],
                "trip_headsign": trip.get("trip_headsign", ""),
                "direction_id": trip.get("direction_id", ""),
                "shape_id": trip["shape_id"],
                "stop_count": len(trip_stops),
                "bus_id": "",
                "seat_capacity": 0,
                "_route_type": route["route_type"],
            })

    print(f"Generated journeys: {len(journeys):,}")

    return journeys


def validate_journeys(journeys, data):
    print("\nJOURNEY VALIDATION")

    route_ids = {row["route_id"] for row in data["routes"]}
    stop_ids = {row["stop_id"] for row in data["stops"]}
    trip_ids = {row["trip_id"] for row in data["trips"]}
    service_ids = {row["service_id"] for row in data["calendar"]}

    journey_ids = [row["journey_id"] for row in journeys]

    checks = {
        "Duplicate journey IDs": (
            len(journey_ids) == len(set(journey_ids))
        ),
        "Invalid route references": all(
            row["route_id"] in route_ids for row in journeys
        ),
        "Invalid origin stops": all(
            row["origin_stop_id"] in stop_ids for row in journeys
        ),
        "Invalid destination stops": all(
            row["destination_stop_id"] in stop_ids for row in journeys
        ),
        "Invalid source trips": all(
            row["source_trip_id"] in trip_ids for row in journeys
        ),
        "Invalid service references": all(
            row["service_id"] in service_ids for row in journeys
        ),
        "Missing required fields": all(
            all(
                str(row.get(column, "")).strip()
                for column in [
                    "journey_id", "travel_date", "departure_time",
                    "arrival_time", "origin_stop_id", "destination_stop_id",
                ]
            )
            for row in journeys
        ),
        "Valid travel dates": all(
            OPERATING_START_DATE
            <= datetime.strptime(row["travel_date"], "%Y-%m-%d").date()
            <= OPERATING_END_DATE
            for row in journeys
        ),
        "Valid journey timings": all(
            time_to_seconds(row["arrival_time"])
            >= time_to_seconds(row["departure_time"])
            for row in journeys
        ),
        "Valid stop counts": all(
            int(row["stop_count"]) >= 2 for row in journeys
        ),
    }

    for description, passed in checks.items():
        if not passed:
            raise ValueError(f"FAILED - {description}")

        print(f"PASS - {description}")


# ============================================================
# 7. SIMULATED BUS FLEET
# ============================================================

def generate_bus_profile(bus_number):
    bus_type = random.choice(BUS_TYPES)

    return {
        "bus_id": f"BUS{bus_number:06d}",
        "registration_number": f"MH12AB{bus_number % 10000:04d}",
        "bus_type": bus_type,
        "seat_capacity": random.choice([30, 35, 40, 45, 50]),
        "status": "ACTIVE",
        "data_source": "SIMULATED",
    }


def assign_simulated_fleet(journeys):
    print("\nASSIGNING SIMULATED BUS FLEET")

    journeys_by_date = defaultdict(list)

    for journey in journeys:
        journeys_by_date[journey["travel_date"]].append(journey)

    buses = []
    next_bus_number = 1
    heap_sequence = 0

    for travel_date in sorted(journeys_by_date):
        daily_journeys = journeys_by_date[travel_date]

        daily_journeys.sort(
            key=lambda row: time_to_seconds(row["departure_time"])
        )

        available_buses = []

        for journey in daily_journeys:
            departure = time_to_seconds(journey["departure_time"])
            arrival = time_to_seconds(journey["arrival_time"])

            if available_buses and available_buses[0][0] <= departure:
                _, _, bus = heapq.heappop(available_buses)
            else:
                bus = generate_bus_profile(next_bus_number)
                buses.append(bus)
                next_bus_number += 1

            journey["bus_id"] = bus["bus_id"]
            journey["seat_capacity"] = bus["seat_capacity"]

            available_again = (
                arrival + TURNAROUND_MINUTES * 60
            )

            # Unique sequence prevents dictionary comparison in heapq.
            heap_sequence += 1

            heapq.heappush(
                available_buses,
                (available_again, heap_sequence, bus),
            )

    print(f"Simulated buses assigned: {len(buses):,}")

    return buses


def validate_fleet_assignments(journeys, buses):
    print("\nFLEET VALIDATION")

    buses_lookup = {
        bus["bus_id"]: bus for bus in buses
    }

    checks = {
        "Invalid bus references": all(
            row["bus_id"] in buses_lookup for row in journeys
        ),
        "Invalid seat capacities": all(
            int(row["seat_capacity"]) > 0 for row in journeys
        ),
        "Valid simulated fleet labels": all(
            bus["data_source"] == "SIMULATED" for bus in buses
        ),
    }

    for description, passed in checks.items():
        if not passed:
            raise ValueError(f"FAILED - {description}")

        print(f"PASS - {description}")

    assignments = defaultdict(list)

    for journey in journeys:
        travel_date = journey["travel_date"]
        departure = time_to_seconds(journey["departure_time"])
        arrival = time_to_seconds(journey["arrival_time"])

        assignments[(travel_date, journey["bus_id"])].append(
            (departure, arrival, journey["journey_id"])
        )

    overlap_count = 0

    for bus_journeys in assignments.values():
        bus_journeys.sort()

        for index in range(1, len(bus_journeys)):
            previous_arrival = bus_journeys[index - 1][1]
            current_departure = bus_journeys[index][0]

            if (
                previous_arrival + TURNAROUND_MINUTES * 60
                > current_departure
            ):
                overlap_count += 1

    if overlap_count:
        raise ValueError(
            f"Fleet overlap validation failed: {overlap_count}"
        )

    print("PASS - No overlapping bus assignments")


# ============================================================
# 8. SYNTHETIC PASSENGER GENERATION
# ============================================================

def generate_passengers():
    print("\nGENERATING SYNTHETIC PASSENGERS")

    random.seed(RANDOM_SEED)

    passengers = []

    for number in range(1, PASSENGER_COUNT + 1):
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        age = random.randint(1, 85)

        passenger = {
            "passenger_id": f"P{number:06d}",
            "first_name": first_name,
            "last_name": last_name,
            "age": age,
            "gender": random.choice(GENDERS),
            "email": f"passenger{number:06d}@example.com",
            "phone": f"9{number:09d}",
            "city": random.choice(CITIES),
            "registration_date": (
                OPERATING_START_DATE - timedelta(
                    days=random.randint(1, 90)
                )
            ).isoformat(),
            "data_source": "SYNTHETIC",
        }

        passengers.append(passenger)

    print(f"Generated passengers: {len(passengers):,}")

    return passengers


def validate_passengers(passengers):
    print("\nPASSENGER VALIDATION")

    passenger_ids = [row["passenger_id"] for row in passengers]
    emails = [row["email"] for row in passengers]
    phones = [row["phone"] for row in passengers]

    checks = {
        "Duplicate passenger IDs": (
            len(passenger_ids) == len(set(passenger_ids))
        ),
        "Duplicate email addresses": (
            len(emails) == len(set(emails))
        ),
        "Duplicate phone numbers": (
            len(phones) == len(set(phones))
        ),
        "Invalid passenger ages": all(
            1 <= int(row["age"]) <= 100 for row in passengers
        ),
        "Missing passenger fields": all(
            all(
                str(row.get(column, "")).strip()
                for column in PASSENGER_COLUMNS
            )
            for row in passengers
        ),
        "Incorrect data-source labels": all(
            row["data_source"] == "SYNTHETIC" for row in passengers
        ),
    }

    for description, passed in checks.items():
        if not passed:
            raise ValueError(f"FAILED - {description}")

        print(f"PASS - {description}")


# ============================================================
# 9. BOOKING FARE CALCULATION
# ============================================================

def calculate_discount(age):
    if age < 12:
        return 50

    if age >= 60:
        return 30

    return 0


def calculate_fare(base_fare, age):
    discount_percent = calculate_discount(age)

    final_fare = base_fare * (
        1 - discount_percent / 100
    )

    return round(final_fare, 2)


# ============================================================
# 10. SYNTHETIC BOOKING GENERATION
# ============================================================

def generate_bookings(passengers, journeys):
    print("\nGENERATING SYNTHETIC BOOKINGS")

    random.seed(RANDOM_SEED + 1)

    if not passengers:
        raise ValueError("Passenger dataset is empty.")

    if not journeys:
        raise ValueError("Journey dataset is empty.")

    passengers_lookup = {
        passenger["passenger_id"]: passenger
        for passenger in passengers
    }

    passenger_ids = list(passengers_lookup.keys())

    eligible_journeys = [
        journey for journey in journeys
        if int(journey["seat_capacity"]) > 0
    ]

    if not eligible_journeys:
        raise ValueError("No journeys have available seat capacity.")

    used_seats = defaultdict(int)
    bookings = []

    for number in range(1, BOOKING_COUNT + 1):
        journey = random.choice(eligible_journeys)

        journey_id = journey["journey_id"]
        capacity = int(journey["seat_capacity"])

        attempts = 0

        while used_seats[journey_id] >= capacity:
            journey = random.choice(eligible_journeys)
            journey_id = journey["journey_id"]
            capacity = int(journey["seat_capacity"])

            attempts += 1

            if attempts > 10_000:
                raise RuntimeError(
                    "Unable to find a journey with available seats."
                )

        used_seats[journey_id] += 1
        seat_number = f"S{used_seats[journey_id]:02d}"

        passenger_id = random.choice(passenger_ids)
        passenger = passengers_lookup[passenger_id]

        passenger_age = int(passenger["age"])

        travel_date = datetime.strptime(
            journey["travel_date"], "%Y-%m-%d"
        ).date()

        earliest_booking_date = max(
            travel_date - timedelta(days=30),
            OPERATING_START_DATE - timedelta(days=30),
        )

        booking_days = (
            travel_date - earliest_booking_date
        ).days

        booking_date = earliest_booking_date + timedelta(
            days=random.randint(0, booking_days)
        )

        discount_percent = calculate_discount(passenger_age)
        fare_amount = calculate_fare(BASE_FARE, passenger_age)

        booking_status = (
            "CANCELLED" if random.random() < 0.05 else "CONFIRMED"
        )

        payment_status = (
            "REFUNDED" if booking_status == "CANCELLED" else "PAID"
        )

        booking = {
            "booking_id": f"BK{number:07d}",
            "passenger_id": passenger_id,
            "journey_id": journey_id,
            "bus_id": journey["bus_id"],
            "seat_number": seat_number,
            "booking_date": booking_date.isoformat(),
            "passenger_age": passenger_age,
            "base_fare": BASE_FARE,
            "discount_percent": discount_percent,
            "fare_amount": fare_amount,
            "booking_status": booking_status,
            "payment_status": payment_status,
            "data_source": "SYNTHETIC",
        }

        bookings.append(booking)

    print(f"Generated bookings: {len(bookings):,}")

    return bookings


# ============================================================
# 11. BOOKING VALIDATION
# ============================================================

def validate_bookings(bookings, passengers, journeys):
    print("\nBOOKING VALIDATION")

    passenger_ids = {
        passenger["passenger_id"] for passenger in passengers
    }

    journeys_lookup = {
        journey["journey_id"]: journey for journey in journeys
    }

    booking_ids = set()
    allocated_seats = set()
    seat_counts = defaultdict(int)

    checks = {
        "Duplicate booking IDs": True,
        "Invalid passenger references": True,
        "Invalid journey references": True,
        "Duplicate seat allocations": True,
        "Journey capacity exceeded": True,
        "Booking date after travel date": True,
        "Incorrect fare calculations": True,
        "Invalid booking or payment statuses": True,
        "Missing booking fields": True,
        "Incorrect data-source labels": True,
    }

    for booking in bookings:
        booking_id = booking["booking_id"]

        if booking_id in booking_ids:
            checks["Duplicate booking IDs"] = False

        booking_ids.add(booking_id)

        if booking["passenger_id"] not in passenger_ids:
            checks["Invalid passenger references"] = False

        journey = journeys_lookup.get(booking["journey_id"])

        if journey is None:
            checks["Invalid journey references"] = False
            continue

        seat_key = (
            booking["journey_id"],
            booking["seat_number"],
        )

        if seat_key in allocated_seats:
            checks["Duplicate seat allocations"] = False

        allocated_seats.add(seat_key)
        seat_counts[booking["journey_id"]] += 1

        if seat_counts[booking["journey_id"]] > int(
            journey["seat_capacity"]
        ):
            checks["Journey capacity exceeded"] = False

        booking_date = datetime.strptime(
            booking["booking_date"], "%Y-%m-%d"
        ).date()

        travel_date = datetime.strptime(
            journey["travel_date"], "%Y-%m-%d"
        ).date()

        if booking_date > travel_date:
            checks["Booking date after travel date"] = False

        expected_fare = calculate_fare(
            float(booking["base_fare"]),
            int(booking["passenger_age"]),
        )

        if (
            float(booking["fare_amount"]) != expected_fare
            or int(booking["discount_percent"])
            != calculate_discount(int(booking["passenger_age"]))
        ):
            checks["Incorrect fare calculations"] = False

        valid_status = (
            booking["booking_status"] == "CONFIRMED"
            and booking["payment_status"] == "PAID"
        ) or (
            booking["booking_status"] == "CANCELLED"
            and booking["payment_status"] == "REFUNDED"
        )

        if not valid_status:
            checks["Invalid booking or payment statuses"] = False

        if not all(
            str(booking.get(column, "")).strip()
            for column in BOOKING_FIELDS
        ):
            checks["Missing booking fields"] = False

        if booking["data_source"] != "SYNTHETIC":
            checks["Incorrect data-source labels"] = False

    for description, passed in checks.items():
        if not passed:
            raise ValueError(f"FAILED - {description}")

        print(f"PASS - {description}")

    print(f"Validated booking records: {len(bookings):,}")
    print(f"Unique seat allocations: {len(allocated_seats):,}")


# ============================================================
# 12. SAVE BOOKING JSON
# ============================================================

def save_bookings_json(bookings):
    file_path = DATA_DIR / "bookings.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            bookings,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print(f"Created bookings.json: {len(bookings):,} records")


# ============================================================
# 13. MAIN DATA INTEGRATION WORKFLOW
# ============================================================

def main():
    random.seed(RANDOM_SEED)

    print("=" * 65)
    print("PYTHON BUS BOOKING SYSTEM - DATA INTEGRATION")
    print("=" * 65)

    # STEP 1: Load GTFS data.
    print("\nSTEP 1: LOAD GTFS DATA")

    data = load_all_gtfs_data()
    inspect_gtfs_data(data)

    # STEP 2: Validate GTFS data.
    print("\nSTEP 2: VALIDATE GTFS DATA")

    run_all_validations(data)

    # STEP 3: Generate processed routes and stops.
    print("\nSTEP 3: GENERATE PROCESSED CSV FILES")

    save_csv(
        "routes.csv",
        data["routes"],
        list(data["routes"][0].keys()),
    )

    save_csv(
        "stops.csv",
        data["stops"],
        list(data["stops"][0].keys()),
    )

    # STEP 4: Generate journeys.
    print("\nSTEP 4: GENERATE JOURNEYS")

    journeys = generate_journeys(data)
    validate_journeys(journeys, data)

    # STEP 5: Assign simulated fleet.
    print("\nSTEP 5: GENERATE AND ASSIGN BUS FLEET")

    buses = assign_simulated_fleet(journeys)
    validate_fleet_assignments(journeys, buses)

    # STEP 6: Generate passengers.
    print("\nSTEP 6: GENERATE PASSENGERS")

    passengers = generate_passengers()
    validate_passengers(passengers)

    # STEP 7: Generate bookings.
    print("\nSTEP 7: GENERATE BOOKINGS")

    bookings = generate_bookings(passengers, journeys)
    validate_bookings(bookings, passengers, journeys)

    # STEP 8: Save all generated datasets.
    print("\nSTEP 8: SAVE GENERATED DATASETS")

    save_csv("buses.csv", buses, BUS_COLUMNS)
    save_csv("journeys.csv", journeys, JOURNEY_COLUMNS)
    save_csv("passengers.csv", passengers, PASSENGER_COLUMNS)
    save_bookings_json(bookings)

    # STEP 9: Final summary.
    print("\n" + "=" * 65)
    print("DATA INTEGRATION COMPLETED SUCCESSFULLY")
    print("=" * 65)

    print(f"Operating period : {OPERATING_START_DATE} to {OPERATING_END_DATE}")
    print(f"Journeys         : {len(journeys):,}")
    print(f"Simulated buses  : {len(buses):,}")
    print(f"Passengers       : {len(passengers):,}")
    print(f"Bookings         : {len(bookings):,}")
    print(f"Base fare        : Rs. {BASE_FARE:.2f}")
    print(f"Output directory : {DATA_DIR}")

    print("\nAll generated datasets passed validation.")


if __name__ == "__main__":
    main()
