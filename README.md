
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

**Data transparency:**
- Journey schedules: PMPML GTFS public dataset.
- Bus fleet: Simulated records.
- Passenger information: Synthetic records, with additional application registrations.
- Booking information: Synthetic and application-generated records.
- Waiting-list information: Synthetic dataset and runtime application requests.
- Fare: Simulated flat base fare of ₹50, with age-based discounts.

The GTFS schedule does not represent live vehicle tracking or real-time seat availability.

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

## 4. Core Features

### Journey Management
- View available journeys.
- Search journeys by origin and destination.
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
- Support seat preference selection.
- Maintain FIFO queue ordering.
- Promote the next eligible passenger when a seat is released.

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| OOP | Application architecture |
| CSV | Structured dataset storage |
| JSON | Booking data persistence |
| MySQL | Not currently implemented |
| Git | Version control |
| GitHub | Source code management |
| unittest | Automated testing |

## 6. Dataset Overview

The project uses a hybrid CSV and JSON data architecture.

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

- Public transport schedule: PMPML GTFS.
- Fleet information: Simulated.
- Passenger information: Synthetic and application-generated.
- Booking information: Synthetic and application-generated.
- Waiting-list information: Synthetic and runtime-generated.

## 7. Project Structure

```text
Python_Bus_Booking_System/
│
├── data/
│   ├── bookings.json
│   ├── .gitkeep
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
│   └── .gitkeep
│
├── .gitignore
├── requirements.txt
└── README.md
```

## 8. Installation and Execution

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

### Step 3: Run the Application

```bash
python -m src.main
```

Note: The application requires the generated project datasets in the data directory. Keep the original GTFS source files and generated datasets available locally.

## 9. Application Menu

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

## 10. Testing

The project uses Python's built-in unittest framework.

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

### Latest Test Results

| Test Area | Tests | Result |
|---|---:|---|
| Waiting-list promotion | 3 | Passed |
| Dataset quality audit | 10 | Passed |
| Total | 13 | Passed |

Latest execution result:

```text
Ran 13 tests

OK
```

The tests cover dataset counts, required fields, unique identifiers, data relationships, passenger quality, booking validation, fare calculations, booking dates, and FIFO waiting-list ordering.

## 11. Current Project Status

- Core console application: Implemented.
- Journey management: Implemented.
- Passenger management: Implemented.
- Booking management: Implemented.
- Fare calculation: Implemented.
- Cancellation and seat release: Implemented.
- Waiting-list manager: Implemented.
- CSV and JSON persistence: Implemented.
- Automated unit tests: 13 passed.
- Integrated application testing: In progress.
- Documentation review: In progress.

## 12. Future Enhancements

- Persistent waiting-list storage.
- Advanced seat selection and seat maps.
- More comprehensive integration testing.
- Improved reporting and booking analytics.
- Database integration.
- Graphical user interface.

## 13. Author

**Shivendra Ghadage**

GitHub: https://github.com/Shivendra-Ghadage

---

## License

This project is developed for educational and portfolio purposes.
