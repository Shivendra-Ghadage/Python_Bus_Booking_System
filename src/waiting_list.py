
import csv
import json
import random

from pathlib import Path
from datetime import datetime, timedelta, date
from collections import defaultdict


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

PASSENGER_FILE = DATA_DIR / "passengers.csv"
JOURNEY_FILE = DATA_DIR / "journeys.csv"
OUTPUT_FILE = DATA_DIR / "waiting_list.json"

WAITING_LIST_COUNT = 10_000
RANDOM_SEED = 42

SEAT_PREFERENCES = [
    "ANY",
    "WINDOW",
    "AISLE",
]

WAITING_STATUS = "WAITING"
DATA_SOURCE = "SYNTHETIC"


# ============================================================
# 2. LOAD CSV DATA
# ============================================================

def load_csv(file_path):
    if not file_path.exists():
        raise FileNotFoundError(
            f"Required file not found: {file_path}"
        )

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        return list(csv.DictReader(file))


def load_source_datasets():
    print("\nLOADING SOURCE DATASETS")

    passengers = load_csv(PASSENGER_FILE)
    journeys = load_csv(JOURNEY_FILE)

    print(f"Passengers loaded: {len(passengers):,}")
    print(f"Journeys loaded: {len(journeys):,}")

    return passengers, journeys


# ============================================================
# 3. GENERATE SYNTHETIC WAITING LIST RECORDS
# ============================================================

def generate_waiting_list(passengers, journeys):
    print("\nGENERATING SYNTHETIC WAITING LIST")

    random.seed(RANDOM_SEED)

    if not passengers:
        raise ValueError("Passenger dataset is empty.")

    if not journeys:
        raise ValueError("Journey dataset is empty.")

    passenger_ids = [
        passenger["passenger_id"]
        for passenger in passengers
    ]

    eligible_journeys = [
        journey for journey in journeys
        if int(journey["seat_capacity"]) > 0
    ]

    if not eligible_journeys:
        raise ValueError("No eligible journeys found.")

    records = []

    for number in range(1, WAITING_LIST_COUNT + 1):
        journey = random.choice(eligible_journeys)

        travel_date = datetime.strptime(
            journey["travel_date"],
            "%Y-%m-%d",
        ).date()

        earliest_date = travel_date - timedelta(days=30)

        days_available = (
            travel_date - earliest_date
        ).days

        request_date = earliest_date + timedelta(
            days=random.randint(0, days_available)
        )

        record = {
            "waiting_list_id": f"WL{number:07d}",
            "passenger_id": random.choice(passenger_ids),
            "journey_id": journey["journey_id"],
            "preferred_seat_type": random.choice(
                SEAT_PREFERENCES
            ),
            "queue_position": 0,
            "request_date": request_date.isoformat(),
            "status": WAITING_STATUS,
            "data_source": DATA_SOURCE,
        }

        records.append(record)

    journey_groups = defaultdict(list)

    for record in records:
        journey_groups[record["journey_id"]].append(record)

    for journey_id, journey_records in journey_groups.items():
        journey_records.sort(
            key=lambda record: (
                record["request_date"],
                record["waiting_list_id"],
            )
        )

        for position, record in enumerate(
            journey_records,
            start=1,
        ):
            record["queue_position"] = position

    print(f"Generated waiting records: {len(records):,}")
    print(f"Journeys with waiting entries: {len(journey_groups):,}")

    return records


# ============================================================
# 4. VALIDATE SYNTHETIC WAITING LIST
# ============================================================

def validate_waiting_list(records, passengers, journeys):
    print("\nWAITING LIST VALIDATION")

    passenger_ids = {
        passenger["passenger_id"]
        for passenger in passengers
    }

    journeys_lookup = {
        journey["journey_id"]: journey
        for journey in journeys
    }

    waiting_ids = set()
    queue_positions = defaultdict(set)
    journey_groups = defaultdict(list)

    checks = {
        "Duplicate waiting-list IDs": True,
        "Invalid passenger references": True,
        "Invalid journey references": True,
        "Duplicate queue positions": True,
        "Invalid request dates": True,
        "Invalid seat preferences": True,
        "Invalid waiting statuses": True,
        "Missing required fields": True,
        "Incorrect data-source labels": True,
        "Invalid FIFO ordering": True,
    }

    required_fields = [
        "waiting_list_id",
        "passenger_id",
        "journey_id",
        "preferred_seat_type",
        "queue_position",
        "request_date",
        "status",
        "data_source",
    ]

    for record in records:

        waiting_id = record["waiting_list_id"]

        if waiting_id in waiting_ids:
            checks["Duplicate waiting-list IDs"] = False

        waiting_ids.add(waiting_id)

        if record["passenger_id"] not in passenger_ids:
            checks["Invalid passenger references"] = False

        journey = journeys_lookup.get(record["journey_id"])

        if journey is None:
            checks["Invalid journey references"] = False
            continue

        position = int(record["queue_position"])

        if position in queue_positions[record["journey_id"]]:
            checks["Duplicate queue positions"] = False

        queue_positions[record["journey_id"]].add(position)

        journey_groups[record["journey_id"]].append(record)

        request_date = datetime.strptime(
            record["request_date"],
            "%Y-%m-%d",
        ).date()

        travel_date = datetime.strptime(
            journey["travel_date"],
            "%Y-%m-%d",
        ).date()

        if request_date > travel_date:
            checks["Invalid request dates"] = False

        if record["preferred_seat_type"] not in SEAT_PREFERENCES:
            checks["Invalid seat preferences"] = False

        if record["status"] != WAITING_STATUS:
            checks["Invalid waiting statuses"] = False

        if not all(
            str(record.get(field, "")).strip()
            for field in required_fields
        ):
            checks["Missing required fields"] = False

        if record["data_source"] != DATA_SOURCE:
            checks["Incorrect data-source labels"] = False

    for journey_id, journey_records in journey_groups.items():
        ordered_records = sorted(
            journey_records,
            key=lambda record: (
                record["request_date"],
                record["waiting_list_id"],
            )
        )

        for expected_position, record in enumerate(
            ordered_records,
            start=1,
        ):
            if int(record["queue_position"]) != expected_position:
                checks["Invalid FIFO ordering"] = False
                break

    for description, passed in checks.items():
        if not passed:
            raise ValueError(f"FAILED - {description}")

        print(f"PASS - {description}")

    print(f"Validated waiting-list records: {len(records):,}")


# ============================================================
# 5. SAVE SYNTHETIC WAITING LIST JSON
# ============================================================

def save_waiting_list(records):
    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            records,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print(
        f"Created waiting_list.json: {len(records):,} records"
    )


# ============================================================
# 6. FIFO WAITING LIST MANAGER
# ============================================================

class WaitingListManager:
    """
    Manages runtime waiting-list operations.

    Runtime records are kept separately from the synthetic
    dataset generated by the main workflow.
    """

    def __init__(self):
        self.records = []
        self.next_waiting_number = 1

    # --------------------------------------------------------
    # Add passenger to waiting list
    # --------------------------------------------------------

    def add_to_waiting_list(
        self,
        passenger,
        journey,
        preferred_seat_type="ANY",
    ):

        if not isinstance(passenger, dict):
            raise TypeError("Passenger must be a dictionary.")

        if not isinstance(journey, dict):
            raise TypeError("Journey must be a dictionary.")

        required_passenger_fields = [
            "passenger_id",
        ]

        required_journey_fields = [
            "journey_id",
            "travel_date",
            "seat_capacity",
        ]

        for field in required_passenger_fields:
            if not passenger.get(field):
                raise ValueError(
                    f"Missing passenger field: {field}"
                )

        for field in required_journey_fields:
            if not journey.get(field):
                raise ValueError(
                    f"Missing journey field: {field}"
                )

        if preferred_seat_type not in SEAT_PREFERENCES:
            raise ValueError("Invalid seat preference.")

        travel_date = datetime.strptime(
            journey["travel_date"],
            "%Y-%m-%d",
        ).date()

        if travel_date < date.today():
            raise ValueError(
                "Cannot join waiting list for a past journey."
            )

        journey_id = journey["journey_id"]
        passenger_id = passenger["passenger_id"]

        # Prevent duplicate active waiting requests.
        for record in self.records:
            if (
                record["journey_id"] == journey_id
                and record["passenger_id"] == passenger_id
                and record["status"] == "WAITING"
            ):
                raise ValueError(
                    "Passenger is already in this journey's waiting list."
                )

        existing_positions = [
            record["queue_position"]
            for record in self.records
            if (
                record["journey_id"] == journey_id
                and record["status"] == "WAITING"
            )
        ]

        next_position = (
            max(existing_positions, default=0) + 1
        )

        record = {
            "waiting_list_id": (
                f"WLRT{self.next_waiting_number:07d}"
            ),
            "passenger_id": passenger_id,
            "journey_id": journey_id,
            "preferred_seat_type": preferred_seat_type,
            "queue_position": next_position,
            "request_date": date.today().isoformat(),
            "status": "WAITING",
            "assigned_seat": None,
            "data_source": "RUNTIME",
        }

        self.records.append(record)
        self.next_waiting_number += 1

        return record.copy()

    # --------------------------------------------------------
    # Get active queue for a journey
    # --------------------------------------------------------

    def get_queue(self, journey_id):

        queue = [
            record
            for record in self.records
            if (
                record["journey_id"] == journey_id
                and record["status"] == "WAITING"
            )
        ]

        return sorted(
            queue,
            key=lambda record: record["queue_position"],
        )

    # --------------------------------------------------------
    # Get queue size
    # --------------------------------------------------------

    def get_queue_size(self, journey_id):

        return len(self.get_queue(journey_id))

    # --------------------------------------------------------
    # Promote first passenger using FIFO
    # --------------------------------------------------------

    def promote_next(self, journey_id, available_seats):

        if not isinstance(available_seats, list):
            raise TypeError(
                "Available seats must be provided as a list."
            )

        if not available_seats:
            return None

        queue = self.get_queue(journey_id)

        if not queue:
            return None

        first_passenger = queue[0]

        assigned_seat = available_seats[0]

        first_passenger["status"] = "PROMOTED"
        first_passenger["assigned_seat"] = assigned_seat

        return first_passenger.copy()

    # --------------------------------------------------------
    # Cancel a waiting-list request
    # --------------------------------------------------------

    def cancel_waiting_request(self, waiting_list_id):

        for record in self.records:

            if record["waiting_list_id"] == waiting_list_id:

                if record["status"] != "WAITING":
                    raise ValueError(
                        "Only active waiting requests can be cancelled."
                    )

                record["status"] = "CANCELLED"

                return True

        raise ValueError("Waiting-list record not found.")

    # --------------------------------------------------------
    # Get waiting-list record
    # --------------------------------------------------------

    def get_waiting_record(self, waiting_list_id):

        for record in self.records:
            if record["waiting_list_id"] == waiting_list_id:
                return record.copy()

        return None

    # --------------------------------------------------------
    # Get all runtime records
    # --------------------------------------------------------

    def get_all_records(self):

        return [
            record.copy()
            for record in self.records
        ]


# ============================================================
# 7. MAIN DATA GENERATION WORKFLOW
# ============================================================

def main():
    print("=" * 65)
    print("PYTHON BUS BOOKING SYSTEM - WAITING LIST GENERATION")
    print("=" * 65)

    # STEP 1: Load source data.
    passengers, journeys = load_source_datasets()

    # STEP 2: Generate waiting-list records.
    records = generate_waiting_list(
        passengers,
        journeys,
    )

    # STEP 3: Validate records.
    validate_waiting_list(
        records,
        passengers,
        journeys,
    )

    # STEP 4: Save JSON.
    save_waiting_list(records)

    # STEP 5: Summary.
    print("\n" + "=" * 65)
    print("WAITING LIST DATA GENERATION COMPLETED")
    print("=" * 65)

    print(f"Passengers available : {len(passengers):,}")
    print(f"Journeys available   : {len(journeys):,}")
    print(f"Waiting-list records : {len(records):,}")
    print(f"Output file          : {OUTPUT_FILE}")

    print("\nAll waiting-list validations passed.")


if __name__ == "__main__":
    main()
