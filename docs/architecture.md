
# System Architecture – Python Bus Booking System

## 1. Introduction

The Python Bus Booking System follows a modular, object-oriented architecture.

The application is developed as a console-based reservation system using Python. It separates application responsibilities into individual modules to improve readability, maintainability, testing, and code reuse.

The system manages journeys, passengers, bookings, fares, cancellations, seat availability, searching, and waiting-list operations.

## 2. Architecture Overview

The application is organized into four logical layers:

1. User Interface Layer
2. Application Logic Layer
3. Data Management Layer
4. Storage Layer

### Architecture Flow

```text
                  USER
                    |
                    v
           CONSOLE INTERFACE
                 main.py
                    |
                    v
          APPLICATION LOGIC
                    |
          +---------+----------+
          |         |          |
          v         v          v
     Reservation  Search     Fare
      System     Manager   Calculation
          |
     +----+----------------+
     |         |           |
     v         v           v
    Bus    Passenger     Booking
   Module    Module      Module
     |
     v
 Waiting List Manager
     |
     v
  STORAGE LAYER
     |
  +--+----------+
  |             |
  v             v
 CSV           JSON
Datasets    Booking Data
```

## 3. Module Architecture

### 3.1 main.py – Application Controller

Responsibilities:

- Starts the application.
- Displays the main menu.
- Accepts user input.
- Loads application datasets.
- Coordinates application modules.
- Handles menu operations.
- Saves booking information.

### 3.2 bus.py – Bus and Journey Management

Responsibilities:

- Defines Bus and Journey classes.
- Stores bus and journey information.
- Checks seat availability.
- Reserves seats.
- Releases cancelled seats.
- Provides journey details.

### 3.3 passenger.py – Passenger Management

Responsibilities:

- Defines the Passenger class.
- Stores passenger information.
- Validates passenger details.
- Validates email and phone numbers.
- Updates passenger contact information.

### 3.4 booking.py – Booking Management

Responsibilities:

- Defines the Booking class.
- Generates unique booking IDs.
- Stores booking information.
- Maintains booking and payment status.
- Supports booking cancellation.
- Converts booking objects into dictionaries for storage.

### 3.5 reservation.py – Reservation Controller

Responsibilities:

- Coordinates booking operations.
- Manages journey and booking records.
- Checks available seats.
- Creates bookings.
- Handles cancellations.
- Releases cancelled seats.
- Promotes waiting-list passengers after cancellation.
- Retrieves booking details.

### 3.6 fare.py – Fare Calculation

Responsibilities:

- Validates fare inputs.
- Calculates age-based discounts.
- Calculates final ticket fares.
- Generates fare breakdowns.
- Displays fare details.

Discount rules:

| Passenger Age | Discount |
|---|---:|
| Below 12 | 50% |
| 12–59 | 0% |
| 60 and above | 30% |

### 3.7 search.py – Search Management

Responsibilities:

- Searches journeys by origin and destination.
- Searches journeys by date and route.
- Searches journeys by journey ID.
- Searches passengers by ID, name, email, and phone.
- Searches bookings by booking ID.
- Retrieves bookings by passenger or journey.
- Filters bookings by status.

### 3.8 waiting_list.py – Waiting List Management

Responsibilities:

- Manages waiting-list records.
- Adds passengers to the waiting queue.
- Maintains FIFO ordering.
- Retrieves queue information.
- Cancels waiting requests.
- Promotes the next eligible passenger when seats become available.

Runtime waiting-list requests are maintained in memory. Synthetic waiting-list records are stored separately in JSON.

Runtime waiting-list requests are not currently persisted between application restarts.

### 3.9 storage.py – Data Generation and Validation

Responsibilities:

- Loads original GTFS files.
- Inspects source datasets.
- Validates GTFS relationships and data quality.
- Generates operating journeys.
- Generates simulated bus fleet records.
- Generates synthetic passengers and bookings.
- Generates waiting-list datasets.
- Saves processed CSV and JSON datasets.

## 4. Data Architecture

The project uses a hybrid CSV and JSON storage approach.

### CSV Datasets

| File | Purpose |
|---|---|
| routes.csv | Route information |
| stops.csv | Bus stop information |
| buses.csv | Simulated bus fleet |
| journeys.csv | Generated journey schedules |
| passengers.csv | Passenger records |

### JSON Datasets

| File | Purpose |
|---|---|
| bookings.json | Booking and payment information |
| waiting_list.json | Synthetic waiting-list records |

The application reads journey and passenger information from CSV files and booking information from JSON.

New passenger registrations are appended to passengers.csv. Booking changes are saved to bookings.json.

## 5. Data Sources

The system uses public transport schedule data supplemented by simulated and synthetic operational data.

| Data Category | Source |
|---|---|
| Routes | PMPML GTFS |
| Stops | PMPML GTFS |
| Journey schedules | Generated from GTFS trips |
| Bus fleet | Simulated |
| Passengers | Synthetic and application-generated |
| Bookings | Synthetic and application-generated |
| Waiting list | Synthetic and runtime-generated |
| Fare | Simulated |

GTFS provides scheduled transport information. It does not provide live vehicle tracking, real-time seat availability, actual fleet allocation, or the application's booking transactions.

The simulated fleet, passenger, booking, and fare information should not be interpreted as actual PMPML operational records.

## 6. Booking Workflow

The booking process follows this sequence:

1. User selects a journey.
2. System checks journey availability.
3. User selects or provides passenger information.
4. System validates passenger information.
5. System calculates the ticket fare.
6. System checks seat availability.
7. System generates a unique booking ID.
8. System assigns a seat.
9. Booking information is saved.
10. Confirmation is displayed.

## 7. Cancellation Workflow

The cancellation process follows this sequence:

1. User provides a booking ID.
2. System searches for the booking.
3. System validates the booking status.
4. System changes the booking status to CANCELLED.
5. System updates payment status to REFUNDED when applicable.
6. System releases the allocated seat.
7. System checks the waiting queue.
8. If a waiting passenger exists, the next eligible passenger is promoted.
9. Updated booking information is saved.

## 8. Waiting List Architecture

The waiting-list manager follows the First-In, First-Out (FIFO) principle.

The first passenger added to a queue is considered first when a seat becomes available.

```text
       ALL SEATS BOOKED
              |
              v
      PASSENGER JOINS QUEUE
              |
              v
        FIFO WAITING LIST
              |
              v
      EXISTING BOOKING CANCELLED
              |
              v
        SEAT RELEASED
              |
              v
      CHECK WAITING QUEUE
              |
        +-----+-----+
        |           |
        v           v
   QUEUE EXISTS   QUEUE EMPTY
        |           |
        v           v
  PROMOTE NEXT   SEAT REMAINS
   PASSENGER      AVAILABLE
        |
        v
  CREATE BOOKING
        |
        v
   ASSIGN SEAT
```

The runtime queue operates in memory. The separate synthetic waiting-list dataset is stored in JSON.

## 9. Error Handling and Validation

The application uses input validation and exception handling to improve reliability.

Examples:

- Empty input validation.
- Numeric input validation.
- Passenger information validation.
- Invalid journey ID handling.
- Invalid booking ID handling.
- Duplicate passenger checks.
- Seat availability checks.
- Booking status validation.
- File loading and saving error handling.

## 10. Testing Architecture

The project uses Python's built-in unittest framework.

Test modules:

| File | Testing Responsibility |
|---|---|
| test_booking.py | Booking operations |
| test_cancellation.py | Cancellation and waiting-list promotion |
| test_fare.py | Fare calculations |
| test_storage.py | Dataset quality and relationships |

### Latest Full Test Execution

Command:

```powershell
python -m unittest discover -s tests -v
```

Latest verified result:

```text
Ran 67 tests in 12.296s

OK
```

All 67 tests passed with zero failures and zero errors in the latest recorded execution.

## 11. Design Principles

The system follows these development principles:

- Modular programming.
- Object-Oriented Programming.
- Separation of responsibilities.
- Reusable functions and methods.
- Data validation.
- Exception handling.
- File-based persistence.
- Automated testing.

## 12. Future Architecture Improvements

Possible future improvements include:

- Database integration.
- Persistent runtime waiting-list storage.
- Advanced seat selection.
- Improved reporting.
- Graphical user interface.
- API-based application integration.

These are future enhancements and are not part of the currently implemented architecture.

---

**Project:** Python Bus Booking System

**Architecture Type:** Modular, Object-Oriented Console Application

**Primary Language:** Python

**Storage:** CSV and JSON

**Testing Framework:** Python unittest
