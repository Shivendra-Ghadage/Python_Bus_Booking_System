# Python Bus Booking System

A Python-based, console-driven Bus Booking and Reservation Management System designed to manage journeys, passengers, seat availability, ticket bookings, cancellations, fare calculations, and FIFO waiting-list operations.

---

## 1. Project Overview

The Python Bus Booking System is an application developed using Python and Object-Oriented Programming (OOP) principles.

It provides a structured reservation workflow that allows users to search journeys, register passengers, book tickets, manage cancellations, check booking details, and handle waiting lists.

The system uses CSV and JSON files for dataset management and booking persistence.

## 2. Project Scenario

SwiftTravel is a fictional transport company operating bus services between different cities.

The system simulates the company's reservation operations through a console-based application.

The project uses public transport schedule data from PMPML GTFS as its primary journey schedule source, supplemented with simulated fleet, passenger, booking, and waiting-list records.

### Data Transparency

- Journey schedules: PMPML GTFS public dataset.
- Bus fleet: Simulated records.
- Passenger information: Synthetic records, with additional application registrations.
- Booking information: Synthetic and application-generated records.
- Waiting-list information: Synthetic dataset and runtime application requests.
- Fare: Simulated flat base fare of ₹50, with age-based discounts.

GTFS provides scheduled transport information. It does not represent live vehicle tracking, real-time seat availability, actual fleet allocation, or real booking transactions.

## 3. Project Objectives

- Develop a functional bus reservation application using Python.
- Implement Object-Oriented Programming concepts.
- Manage passenger and journey information.
- Provide seat availability and booking operations.
- Implement fare calculation and age-based discounts.
- Support booking cancellation and seat release.
- Implement FIFO waiting-list management.
- Store and retrieve application data using CSV and JSON.
- Apply input validation and exception handling.
- Perform automated testing and data quality validation.

## 4. Application Screenshots

The following screenshots demonstrate the application's actual console operations and manual testing.

### 4.1 Main Application Menu

![Main Menu](screenshots/01_main_menu.png)

### 4.2 Available Journeys

![Available Journeys](screenshots/02_available_journeys.png)

### 4.3 Available Seats

![Available Seats](screenshots/03_available_seats.png)

### 4.4 Passenger Registration

![Passenger Registration](screenshots/04_passenger_registration.png)

### 4.5 Ticket Booking

![Ticket Booking](screenshots/05_ticket_booking.png)

### 4.6 Booking Details

![Booking Details](screenshots/06_booking_details.png)

### 4.7 Booking Cancellation

![Booking Cancellation](screenshots/07_booking_cancellation.png)

### 4.8 Seat Release Verification

![Seat Release Verification](screenshots/08_seat_release_verification.png)

### 4.9 Passenger Search

![Passenger Search](screenshots/09_passenger_search.png)

### 4.10 Waiting List

![Waiting List](screenshots/10_waiting_list.png)

### 4.11 Application Exit

![Application Exit](screenshots/11_application_exit.png)

## 5. Core Features

### Journey Management

- View available journeys.
- Search journeys by origin and destination.
- Search journeys by date, route, and journey ID.
- View journey details.
- Check available seats.

### Passenger Management

- Register new passengers.
- Validate passenger information.
- Search passengers using ID, name, email, or phone.

### Booking Management

- Book bus tickets.
- Generate unique booking IDs.
- Assign seats.
- Calculate ticket fares.
- View booking details.
- Cancel existing bookings.
- Release cancelled seats.
- Save and load booking information.

### Fare Management

The application applies the following age-based discounts:

| Passenger Age | Discount |
|---|---:|
| Below 12 years | 50% |
| 12–59 years | 0% |
| 60 years and above | 30% |

### Waiting List Management

- Register passengers when journeys are fully booked.
- Store preferred seat-type information.
- Maintain FIFO queue ordering.
- Promote the next waiting passenger when a seat is released.

**Note:** Seat preference is recorded, but preference-based seat allocation is not currently implemented. Runtime waiting-list requests are maintained in memory and are not persisted between application restarts.

## 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| OOP | Application architecture |
| CSV | Structured dataset storage |
| JSON | Booking data persistence |
| Git | Version control |
| GitHub | Source code management |
| unittest | Automated testing |
| MySQL | Not currently implemented |

## 7. Dataset Overview

The project uses a hybrid CSV and JSON data architecture.

### Initial Dataset Size

| Dataset | Records |
|---|---:|
| Routes | 346 |
| Stops | 7,011 |
| Simulated Buses | 46,770 |
| Generated Journeys | 292,140 |
| Initial Synthetic Passengers | 50,000 |
| Initial Synthetic Bookings | 100,000 |
| Synthetic Waiting-list Records | 10,000 |

Additional passenger registrations and bookings are stored through application operations.

### Dataset Sources

- Public transport schedules: PMPML GTFS.
- Fleet information: Simulated.
- Passenger information: Synthetic and application-generated.
- Booking information: Synthetic and application-generated.
- Waiting-list information: Synthetic and runtime-generated.
- Fare information: Simulated.

Dataset counts represent the initial generated dataset. Application operations may increase passenger and booking record counts.

## 8. Project Structure

```text
Python_Bus_Booking_System/
│
├── data/
│   ├── buses.csv
│   ├── journeys.csv
│   ├── passengers.csv
│   ├── routes.csv
│   ├── stops.csv
│   ├── waiting_list.json
│   └── .gitkeep
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── bus.py
│   ├── passenger.py
│   ├── booking.py
│   ├── reservation.py
│   ├── fare.py
│   ├── storage.py
│   ├── search.py
│   └── waiting_list.py
│
├── tests/
│   ├── test_booking.py
│   ├── test_cancellation.py
│   ├── test_fare.py
│   └── test_storage.py
│
├── docs/
│   ├── architecture.md
│   └── workflow.md
│
├── screenshots/
│   ├── 01_main_menu.png
│   ├── 02_available_journeys.png
│   ├── 03_available_seats.png
│   ├── 04_passenger_registration.png
│   ├── 05_ticket_booking.png
│   ├── 06_booking_details.png
│   ├── 07_booking_cancellation.png
│   ├── 08_seat_release_verification.png
│   ├── 09_passenger_search.png
│   ├── 10_waiting_list.png
│   └── 11_application_exit.png
│
├── .gitignore
├── requirements.txt
└── README.md
```

**Local data note:** `bookings.json` is generated and maintained locally and is excluded from Git tracking. Original GTFS source files are also kept locally and excluded from the repository. These files must be available locally where required by the data-generation workflow.

## 9. Installation and Execution

### Prerequisites

- Python 3.10 or later.
- Visual Studio Code (recommended).
- Git (optional).

### Step 1: Clone the Repository

```bash
git clone https://github.com/Shivendra-Ghadage/Python_Bus_Booking_System.git
```

### Step 2: Navigate to the Project

```bash
cd Python_Bus_Booking_System
```

### Step 3: Prepare Project Datasets

The application requires the generated datasets in the `data` directory.

Keep the required generated CSV and JSON datasets available locally. Original GTFS source files are needed for the data-generation workflow, not for ordinary execution when the generated datasets are already available.

### Step 4: Run the Application

```bash
python -m src.main
```

## 10. Application Menu

The application provides the following operations:

```text
===============================================================
                 PYTHON BUS BOOKING SYSTEM
===============================================================

1.  View Available Journeys
2.  Search Journeys
3.  View Available Seats
4.  Register Passenger
5.  Book Ticket
6.  Join Waiting List
7.  Cancel Booking
8.  View Booking Details
9.  Search Passenger
10. View Waiting List
11. Exit

===============================================================
```

## 11. Testing

The project uses Python's built-in unittest framework.

### Run Individual Test Modules

Booking tests:

```bash
python -m unittest tests.test_booking -v
```

Cancellation and waiting-list tests:

```bash
python -m unittest tests.test_cancellation -v
```

Fare calculation tests:

```bash
python -m unittest tests.test_fare -v
```

Complete test suite:

```bash
python -m unittest discover -s tests -v
```

### Latest Verified Test Results

| Test Area | Tests | Result |
|---|---:|---|
| Booking | 22 | Passed |
| Cancellation and Waiting List | 3 | Passed |
| Fare Calculation | 32 | Passed |
| Dataset Quality | 10 | Passed |
| **Total** | **67** | **Passed** |

Latest verified execution:

```text
Ran 67 tests in 8.386s

OK
```

All 67 tests passed with zero failures and zero errors in the latest recorded execution.

The tests cover:

- Booking creation and validation.
- Booking cancellation and payment status.
- FIFO waiting-list promotion.
- Age-based fare calculation.
- Fare input validation and breakdown.
- Dataset record counts.
- Required fields and unique identifiers.
- Journey, passenger, and booking relationships.
- Passenger and booking data quality.
- Waiting-list data quality and FIFO ordering.

## 12. Application Verification Status

| Component | Status |
|---|---|
| Core console application | Implemented |
| Journey management | Implemented |
| Passenger management | Implemented |
| Booking management | Implemented |
| Fare calculation | Implemented |
| Cancellation and seat release | Implemented |
| Waiting-list manager | Implemented |
| CSV and JSON persistence | Implemented |
| Automated unit tests | 67 passed |
| Manual application testing | Completed for tested operations |
| Architecture documentation | Reviewed |
| Workflow documentation | Reviewed |

Manual verification included journey viewing and searching, passenger registration, booking creation, booking persistence after restart, cancellation, seat release, passenger search, and waiting-list validation.

A full end-to-end waiting-list promotion scenario was verified separately through an isolated ReservationSystem test because the generated dataset did not contain fully booked journeys.

## 13. Future Enhancements

- Persistent runtime waiting-list storage.
- Advanced seat selection and seat maps.
- Preference-based seat allocation.
- More comprehensive integration testing.
- Improved reporting and booking analytics.
- Database integration.
- Graphical user interface.
- API-based application integration.

These features are future enhancements and are not part of the current implementation.

## 14. Documentation

Additional project documentation:

- `docs/architecture.md` – System architecture and module responsibilities.
- `docs/workflow.md` – Application workflows and operational processes.

## 15. Author

**Shivendra Ghadage**

GitHub: https://github.com/Shivendra-Ghadage

Repository: https://github.com/Shivendra-Ghadage/Python_Bus_Booking_System

---

## License

This project is developed for educational and portfolio purposes.
