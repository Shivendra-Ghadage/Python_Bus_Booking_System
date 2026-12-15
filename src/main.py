
"""
Python Bus Booking System
Module: Main Application

Central controller for the console-based bus booking system.

Features:
1. View available journeys
2. Search journeys
3. View available seats
4. Register passenger
5. Book ticket
6. Join waiting list
7. Cancel booking
8. View booking details
9. Search passenger
10. View waiting list
11. Exit
"""

import csv
import json

from pathlib import Path

from src.passenger import Passenger
from src.booking import Booking
from src.reservation import ReservationSystem
from src.search import SearchManager


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

JOURNEY_FILE = DATA_DIR / "journeys.csv"
PASSENGER_FILE = DATA_DIR / "passengers.csv"
BOOKING_FILE = DATA_DIR / "bookings.json"

BASE_FARE = 50.0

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


# ============================================================
# 2. DATA LOADING
# ============================================================

def load_csv(file_path):
    """Load records from a CSV file."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required CSV file not found: {file_path}"
        )

    with open(
        file_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def load_json(file_path):
    """Load records from a JSON file."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required JSON file not found: {file_path}"
        )

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError(
            "Booking JSON must contain a list of records."
        )

    return records


def load_application_data():
    """Load journeys, passengers and existing bookings."""

    print("\nLOADING APPLICATION DATA")
    print("-" * 55)

    journeys = load_csv(JOURNEY_FILE)
    passengers = load_csv(PASSENGER_FILE)
    booking_records = load_json(BOOKING_FILE)

    print(f"Journeys loaded   : {len(journeys):,}")
    print(f"Passengers loaded : {len(passengers):,}")
    print(f"Bookings loaded   : {len(booking_records):,}")

    return journeys, passengers, booking_records


# ============================================================
# 3. PASSENGER CONVERSION
# ============================================================

def create_passenger_object(record):
    """Convert a passenger CSV record into a Passenger object."""

    passenger_name = (
        f"{record['first_name']} {record['last_name']}"
    ).strip()

    return Passenger(
        passenger_id=record["passenger_id"],
        passenger_name=passenger_name,
        age=int(record["age"]),
        gender=record["gender"],
        email=record["email"],
        phone=record["phone"],
        data_source=record.get(
            "data_source",
            "SYNTHETIC"
        )
    )


def create_passenger_lookup(passenger_records):
    """Create a lookup dictionary of Passenger objects."""

    passengers = {}

    for record in passenger_records:

        passenger = create_passenger_object(record)

        passengers[passenger.passenger_id] = passenger

    return passengers


# ============================================================
# 4. BOOKING CONVERSION AND PERSISTENCE
# ============================================================

def create_booking_objects(booking_records):
    """Convert JSON booking records into Booking objects."""

    return [
        Booking.from_dict(record)
        for record in booking_records
    ]


def save_bookings(reservation_system):
    """Save current application bookings to JSON."""

    records = [
        booking.to_dict()
        for booking in reservation_system.bookings
    ]

    with open(
        BOOKING_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            records,
            file,
            indent=2,
            ensure_ascii=False
        )


def save_passenger_record(record):
    """Append a newly registered passenger to passengers.csv."""

    file_exists = PASSENGER_FILE.exists()

    with open(
        PASSENGER_FILE,
        "a",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=PASSENGER_COLUMNS
        )

        if not file_exists or PASSENGER_FILE.stat().st_size == 0:
            writer.writeheader()

        writer.writerow(record)


# ============================================================
# 5. DISPLAY UTILITIES
# ============================================================

def display_title(title):
    """Display a formatted section heading."""

    print("\n" + "=" * 65)
    print(title.center(65))
    print("=" * 65)


def display_journey(journey):
    """Display journey information."""

    print(
        f"Journey ID : {journey['journey_id']}"
    )
    print(
        f"Route      : {journey['origin_stop_name']} "
        f"-> {journey['destination_stop_name']}"
    )
    print(
        f"Date       : {journey['travel_date']}"
    )
    print(
        f"Time       : {journey['departure_time']} "
        f"-> {journey['arrival_time']}"
    )
    print(
        f"Bus ID     : {journey['bus_id']}"
    )
    print(
        f"Capacity   : {journey['seat_capacity']}"
    )
    print("-" * 65)


def display_passenger(passenger):
    """Display passenger information."""

    print(f"Passenger ID : {passenger.passenger_id}")
    print(f"Name         : {passenger.passenger_name}")
    print(f"Age          : {passenger.age}")
    print(f"Gender       : {passenger.gender}")
    print(f"Email        : {passenger.email}")
    print(f"Phone        : {passenger.phone}")
    print("-" * 55)


def display_booking(booking):
    """Display booking information."""

    details = booking.get_details()

    for field, value in details.items():
        print(f"{field.replace('_', ' ').title():<20}: {value}")

    print("-" * 55)


# ============================================================
# 6. INPUT VALIDATION
# ============================================================

def get_non_empty_input(message):
    """Read a non-empty value from the user."""

    while True:

        value = input(message).strip()

        if value:
            return value

        print("Input cannot be empty. Try again.")


def get_integer_input(message, minimum=None, maximum=None):
    """Read and validate an integer."""

    while True:

        try:
            value = int(input(message).strip())

            if minimum is not None and value < minimum:
                print(f"Value must be at least {minimum}.")
                continue

            if maximum is not None and value > maximum:
                print(f"Value must not exceed {maximum}.")
                continue

            return value

        except ValueError:
            print("Please enter a valid integer.")


# ============================================================
# 7. MAIN MENU
# ============================================================

def display_menu():

    print("\n")
    print("=" * 65)
    print("             PYTHON BUS BOOKING SYSTEM")
    print("=" * 65)

    print("1.  View Available Journeys")
    print("2.  Search Journeys")
    print("3.  View Available Seats")
    print("4.  Register Passenger")
    print("5.  Book Ticket")
    print("6.  Join Waiting List")
    print("7.  Cancel Booking")
    print("8.  View Booking Details")
    print("9.  Search Passenger")
    print("10. View Waiting List")
    print("11. Exit")

    print("=" * 65)


# ============================================================
# 8. VIEW AVAILABLE JOURNEYS
# ============================================================

def view_available_journeys(journeys, reservation_system):

    display_title("AVAILABLE JOURNEYS")

    from datetime import date

    upcoming_journeys = [
        journey
        for journey in journeys
        if date.fromisoformat(
            journey["travel_date"]
        ) >= date.today()
    ]

    upcoming_journeys.sort(
        key=lambda journey: (
            journey["travel_date"],
            journey["departure_time"]
        )
    )

    if not upcoming_journeys:
        print("No upcoming journeys found.")
        return

    print(
        f"Upcoming journeys available: "
        f"{len(upcoming_journeys):,}"
    )

    print("\nDisplaying first 20 journeys:\n")

    for journey in upcoming_journeys[:20]:

        display_journey(journey)

        available = reservation_system.get_available_seat_count(
            journey["journey_id"]
        )

        print(f"Available seats: {available}")
        print("-" * 65)

    if len(upcoming_journeys) > 20:
        print(
            "\nOnly the first 20 journeys are displayed. "
            "Use Search Journeys for specific results."
        )


# ============================================================
# 9. SEARCH JOURNEYS
# ============================================================

def search_journeys(
    journeys,
    passenger_records,
    reservation_system
):

    display_title("SEARCH JOURNEYS")

    origin = input(
        "Enter origin (press Enter to skip): "
    ).strip()

    destination = input(
        "Enter destination (press Enter to skip): "
    ).strip()

    search_manager = SearchManager(
        journeys=journeys
    )

    results = search_manager.search_journeys(
        origin=origin,
        destination=destination
    )

    if not results:
        print("\nNo matching journeys found.")
        return

    print(f"\nMatching journeys: {len(results):,}")

    for journey in results[:30]:

        display_journey(journey)

        available = reservation_system.get_available_seat_count(
            journey["journey_id"]
        )

        print(f"Available seats: {available}")
        print("-" * 65)

    if len(results) > 30:
        print("Only the first 30 matching journeys are displayed.")


# ============================================================
# 10. VIEW AVAILABLE SEATS
# ============================================================

def view_available_seats(reservation_system):

    display_title("AVAILABLE SEATS")

    journey_id = get_non_empty_input(
        "Enter Journey ID: "
    )

    try:

        journey = reservation_system.get_journey(
            journey_id
        )

        seats = reservation_system.get_available_seats(
            journey_id
        )

        print(
            f"\nRoute: {journey['origin_stop_name']} "
            f"-> {journey['destination_stop_name']}"
        )

        print(f"Total seats: {journey['seat_capacity']}")
        print(f"Available seats: {len(seats)}")

        if seats:
            print("\nAvailable seat numbers:")
            print(", ".join(seats))
        else:
            print("\nNo seats available.")

    except ValueError as error:
        print(f"\nError: {error}")


# ============================================================
# 11. REGISTER PASSENGER
# ============================================================

def register_passenger(
    passenger_records,
    passenger_lookup
):

    display_title("PASSENGER REGISTRATION")

    first_name = get_non_empty_input(
        "First name: "
    )

    last_name = get_non_empty_input(
        "Last name: "
    )

    age = get_integer_input(
        "Age: ",
        minimum=1,
        maximum=120
    )

    gender = get_non_empty_input(
        "Gender (MALE/FEMALE/OTHER): "
    ).upper()

    email = get_non_empty_input(
        "Email: "
    ).lower()

    phone = get_non_empty_input(
        "10-digit phone number: "
    )

    city = get_non_empty_input(
        "City: "
    )

    # Check duplicate email and phone.
    for record in passenger_records:

        if record["email"].lower() == email:
            print("\nThis email is already registered.")
            return

        if record["phone"] == phone:
            print("\nThis phone number is already registered.")
            return

    # Generate the next passenger ID.
    highest_number = 0

    for record in passenger_records:

        passenger_id = record["passenger_id"]

        if passenger_id.startswith("P"):
            numeric_part = passenger_id[1:]

            if numeric_part.isdigit():
                highest_number = max(
                    highest_number,
                    int(numeric_part)
                )

    new_passenger_id = f"P{highest_number + 1:06d}"

    passenger = Passenger(
        passenger_id=new_passenger_id,
        passenger_name=f"{first_name} {last_name}",
        age=age,
        gender=gender,
        email=email,
        phone=phone,
        data_source="SYNTHETIC"
    )

    from datetime import date

    record = {
        "passenger_id": passenger.passenger_id,
        "first_name": first_name,
        "last_name": last_name,
        "age": passenger.age,
        "gender": passenger.gender,
        "email": passenger.email,
        "phone": passenger.phone,
        "city": city,
        "registration_date": date.today().isoformat(),
        "data_source": "SYNTHETIC"
    }

    save_passenger_record(record)

    passenger_records.append(record)

    passenger_lookup[passenger.passenger_id] = passenger

    print("\nPassenger registered successfully!")
    display_passenger(passenger)


# ============================================================
# 12. BOOK TICKET
# ============================================================

def book_ticket(
    reservation_system,
    passenger_lookup
):

    display_title("TICKET BOOKING")

    passenger_id = get_non_empty_input(
        "Enter Passenger ID: "
    ).upper()

    passenger = passenger_lookup.get(passenger_id)

    if passenger is None:
        print("\nPassenger not found. Register first.")
        return

    journey_id = get_non_empty_input(
        "Enter Journey ID: "
    )

    try:

        journey = reservation_system.get_journey(
            journey_id
        )

        seats = reservation_system.get_available_seats(
            journey_id
        )

        if not seats:
            print("\nThis journey is full.")
            print("You can join the waiting list.")
            return

        print("\nAvailable seats:")
        print(", ".join(seats))

        seat_number = get_non_empty_input(
            "\nSelect seat number: "
        ).upper()

        booking = reservation_system.book_ticket(
            passenger=passenger,
            journey_id=journey_id,
            seat_number=seat_number,
            payment_status="PAID"
        )

        save_bookings(reservation_system)

        print("\nTICKET BOOKED SUCCESSFULLY!")
        display_booking(booking)

    except (ValueError, TypeError) as error:
        print(f"\nBooking failed: {error}")


# ============================================================
# 13. JOIN WAITING LIST
# ============================================================

def join_waiting_list(
    reservation_system,
    passenger_lookup
):

    display_title("JOIN WAITING LIST")

    passenger_id = get_non_empty_input(
        "Enter Passenger ID: "
    ).upper()

    passenger = passenger_lookup.get(passenger_id)

    if passenger is None:
        print("\nPassenger not found. Register first.")
        return

    journey_id = get_non_empty_input(
        "Enter Journey ID: "
    )

    print("\nSeat preferences:")
    print("1. ANY")
    print("2. WINDOW")
    print("3. AISLE")

    preference_options = {
        "1": "ANY",
        "2": "WINDOW",
        "3": "AISLE"
    }

    preference_choice = input(
        "Select preference: "
    ).strip()

    preference = preference_options.get(
        preference_choice
    )

    if preference is None:
        print("\nInvalid seat preference.")
        return

    try:

        record = reservation_system.join_waiting_list(
            passenger=passenger,
            journey_id=journey_id,
            preferred_seat_type=preference
        )

        print("\nSuccessfully joined waiting list!")
        print(f"Waiting ID : {record['waiting_list_id']}")
        print(f"Passenger  : {record['passenger_id']}")
        print(f"Journey    : {record['journey_id']}")
        print(f"Position   : {record['queue_position']}")
        print(f"Preference : {record['preferred_seat_type']}")
        print(f"Status     : {record['status']}")

    except (ValueError, TypeError) as error:
        print(f"\nWaiting-list registration failed: {error}")


# ============================================================
# 14. CANCEL BOOKING
# ============================================================

def cancel_booking(reservation_system):

    display_title("CANCEL BOOKING")

    booking_id = get_non_empty_input(
        "Enter Booking ID: "
    ).upper()

    try:

        booking = reservation_system.find_booking(
            booking_id
        )

        if booking is None:
            print("\nBooking not found.")
            return

        if booking.booking_status != "CONFIRMED":
            print("\nThis booking is already cancelled or inactive.")
            return

        print("\nBooking details:")
        display_booking(booking)

        confirmation = input(
            "Confirm cancellation? (Y/N): "
        ).strip().upper()

        if confirmation != "Y":
            print("\nCancellation aborted.")
            return

        result = reservation_system.cancel_booking(
            booking_id
        )

        if result:

            save_bookings(reservation_system)

            print("\nBooking cancelled successfully.")

            if reservation_system.last_promoted_booking:
                print(
                    "\nA waiting passenger was automatically promoted."
                )

                print(
                    "New Booking ID:",
                    reservation_system.last_promoted_booking.booking_id
                )

        else:
            print("\nBooking could not be cancelled.")

    except ValueError as error:
        print(f"\nCancellation failed: {error}")


# ============================================================
# 15. VIEW BOOKING DETAILS
# ============================================================

def view_booking_details(reservation_system):

    display_title("BOOKING DETAILS")

    booking_id = get_non_empty_input(
        "Enter Booking ID: "
    )

    booking = reservation_system.find_booking(
        booking_id
    )

    if booking is None:
        print("\nBooking not found.")
        return

    display_booking(booking)


# ============================================================
# 16. SEARCH PASSENGER
# ============================================================

def search_passenger(passenger_records):

    display_title("SEARCH PASSENGER")

    keyword = get_non_empty_input(
        "Enter passenger ID, name, email or phone: "
    )

    search_manager = SearchManager(
        passengers=passenger_records
    )

    results = search_manager.search_passengers(
        keyword
    )

    if not results:
        print("\nNo matching passengers found.")
        return

    print(f"\nMatching passengers: {len(results)}")

    for passenger in results[:30]:

        print(
            f"Passenger ID : {passenger['passenger_id']}"
        )

        print(
            f"Name         : "
            f"{passenger['first_name']} "
            f"{passenger['last_name']}"
        )

        print(f"Age          : {passenger['age']}")
        print(f"Email        : {passenger['email']}")
        print(f"Phone        : {passenger['phone']}")
        print("-" * 55)


# ============================================================
# 17. VIEW WAITING LIST
# ============================================================

def view_waiting_list(reservation_system):

    display_title("WAITING LIST")

    journey_id = get_non_empty_input(
        "Enter Journey ID: "
    )

    try:

        queue = reservation_system.get_waiting_queue(
            journey_id
        )

        if not queue:
            print("\nNo passengers are waiting for this journey.")
            return

        print(f"\nWaiting passengers: {len(queue)}")

        for record in queue:

            print(
                f"Waiting ID : {record['waiting_list_id']}"
            )

            print(
                f"Passenger  : {record['passenger_id']}"
            )

            print(
                f"Position   : {record['queue_position']}"
            )

            print(
                f"Preference : {record['preferred_seat_type']}"
            )

            print(
                f"Status     : {record['status']}"
            )

            print("-" * 55)

    except ValueError as error:
        print(f"\nError: {error}")


# ============================================================
# 18. APPLICATION INITIALIZATION
# ============================================================

def initialize_application():

    journeys, passenger_records, booking_records = (
        load_application_data()
    )

    passenger_lookup = create_passenger_lookup(
        passenger_records
    )

    booking_objects = create_booking_objects(
        booking_records
    )

    reservation_system = ReservationSystem(
        journeys=journeys,
        bookings=booking_objects,
        base_fare=BASE_FARE
    )

    print("\nAPPLICATION INITIALIZED SUCCESSFULLY")
    print("-" * 55)

    return (
        journeys,
        passenger_records,
        passenger_lookup,
        reservation_system
    )


# ============================================================
# 19. MAIN APPLICATION LOOP
# ============================================================

def main():

    print("=" * 65)
    print("WELCOME TO PYTHON BUS BOOKING SYSTEM")
    print("=" * 65)

    try:

        (
            journeys,
            passenger_records,
            passenger_lookup,
            reservation_system
        ) = initialize_application()

    except Exception as error:

        print("\nAPPLICATION INITIALIZATION FAILED")
        print(f"Reason: {error}")

        return

    while True:

        display_menu()

        choice = input(
            "\nEnter your choice (1-11): "
        ).strip()

        try:

            if choice == "1":

                view_available_journeys(
                    journeys,
                    reservation_system
                )

            elif choice == "2":

                search_journeys(
                    journeys,
                    passenger_records,
                    reservation_system
                )

            elif choice == "3":

                view_available_seats(
                    reservation_system
                )

            elif choice == "4":

                register_passenger(
                    passenger_records,
                    passenger_lookup
                )

            elif choice == "5":

                book_ticket(
                    reservation_system,
                    passenger_lookup
                )

            elif choice == "6":

                join_waiting_list(
                    reservation_system,
                    passenger_lookup
                )

            elif choice == "7":

                cancel_booking(
                    reservation_system
                )

            elif choice == "8":

                view_booking_details(
                    reservation_system
                )

            elif choice == "9":

                search_passenger(
                    passenger_records
                )

            elif choice == "10":

                view_waiting_list(
                    reservation_system
                )

            elif choice == "11":

                print("\nThank you for using Python Bus Booking System!")

                save_bookings(reservation_system)

                print("Application data saved.")
                print("Goodbye!")

                break

            else:

                print(
                    "\nInvalid choice. Please select 1 to 11."
                )

        except KeyboardInterrupt:

            print("\n\nOperation interrupted.")

        except Exception as error:

            print(f"\nUnexpected error: {error}")


# ============================================================
# 20. APPLICATION ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
