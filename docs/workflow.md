
# System Workflow – Python Bus Booking System

## 1. Introduction

This document explains the operational workflow of the Python Bus Booking System.

The application allows users to search journeys, register passengers, book tickets, calculate fares, cancel bookings, search records, and manage waiting-list requests through a console-based interface.

## 2. Application Startup Workflow

When the application starts:

1. Python executes `src/main.py`.
2. The system loads journey data from `journeys.csv`.
3. Passenger information is loaded from `passengers.csv`.
4. Booking information is loaded from `bookings.json`.
5. Passenger and booking objects are initialized.
6. Reservation and search managers are created.
7. The main menu is displayed.

```text
       START APPLICATION
               |
               v
        EXECUTE main.py
               |
               v
         LOAD CSV DATA
               |
               v
         LOAD JSON DATA
               |
               v
       INITIALIZE OBJECTS
               |
               v
       CREATE MANAGERS
               |
               v
          DISPLAY MENU
```

## 3. Main Menu Workflow

The application provides the following menu operations:

| Option | Operation |
|---|---|
| 1 | View Available Journeys |
| 2 | Search Journeys |
| 3 | View Available Seats |
| 4 | Register Passenger |
| 5 | Book Ticket |
| 6 | Join Waiting List |
| 7 | Cancel Booking |
| 8 | View Booking Details |
| 9 | Search Passenger |
| 10 | View Waiting List |
| 11 | Exit |

The user selects an option, and the application executes the corresponding operation.

## 4. View Available Journeys

Workflow:

1. User selects View Available Journeys.
2. System retrieves journey records.
3. Past journeys are excluded.
4. Upcoming journeys are displayed.
5. Journey information includes origin, destination, date, departure time, arrival time, and available seats.

```text
       SELECT OPTION 1
              |
              v
       LOAD JOURNEYS
              |
              v
       FILTER PAST DATES
              |
              v
       DISPLAY JOURNEYS
```

## 5. Search Journey Workflow

Workflow:

1. User selects Search Journeys.
2. System asks for origin and destination.
3. User enters search criteria.
4. SearchManager processes the criteria.
5. Matching journeys are retrieved.
6. Matching results are displayed.

Users can also search journeys by date, route, or journey ID through the search module.

## 6. Passenger Registration Workflow

Workflow:

1. User selects Register Passenger.
2. System collects passenger information.
3. Passenger details are validated.
4. Duplicate email and phone checks are performed.
5. A unique passenger ID is generated.
6. A Passenger object is created.
7. The passenger record is appended to `passengers.csv`.
8. Registration confirmation is displayed.

```text
       REGISTER PASSENGER
               |
               v
       ENTER DETAILS
               |
               v
       VALIDATE INPUT
               |
               v
       CHECK DUPLICATES
               |
          +----+----+
          |         |
          v         v
        VALID     INVALID
          |         |
          v         v
      CREATE ID   SHOW ERROR
          |
          v
     SAVE TO CSV
          |
          v
    CONFIRM REGISTRATION
```

## 7. Ticket Booking Workflow

Workflow:

1. User selects Book Ticket.
2. System asks for passenger ID.
3. Passenger information is retrieved.
4. System asks for journey ID.
5. Journey information is retrieved.
6. Available seats are checked.
7. Fare is calculated based on passenger age.
8. A unique booking ID is generated.
9. A seat is allocated.
10. Booking status is set to CONFIRMED.
11. Payment status is set to PAID.
12. Booking information is saved in `bookings.json`.
13. Ticket details are displayed.

```text
         BOOK TICKET
              |
              v
       ENTER PASSENGER ID
              |
              v
       VALIDATE PASSENGER
              |
              v
        ENTER JOURNEY ID
              |
              v
       VALIDATE JOURNEY
              |
              v
       CHECK AVAILABLE SEAT
              |
         +----+----+
         |         |
         v         v
       SEAT      NO SEAT
     AVAILABLE  AVAILABLE
         |         |
         v         v
    CALCULATE   WAITING LIST
       FARE       OPTION
         |
         v
    GENERATE BOOKING ID
         |
         v
     ASSIGN SEAT
         |
         v
     SAVE BOOKING
         |
         v
    DISPLAY TICKET
```

## 8. Fare Calculation Workflow

The fare calculation uses the base fare and passenger age.

Discount rules:

| Age Group | Discount |
|---|---:|
| Below 12 | 50% |
| 12–59 | No discount |
| 60 and above | 30% |

Formula:

```text
Discount Amount = Base Fare × Discount Percentage

Final Fare = Base Fare - Discount Amount
```

Example:

```text
Base Fare       = ₹100
Passenger Age   = 65
Discount        = 30%
Discount Amount = ₹30
Final Fare      = ₹70
```

## 9. Waiting List Workflow

When all seats on a journey are occupied, a passenger can request to join the waiting list.

Workflow:

1. User selects Join Waiting List.
2. System retrieves the passenger.
3. System retrieves the journey.
4. System checks seat availability.
5. If seats are available, the system asks the user to book normally.
6. If no seats are available, the waiting-list request is created.
7. The request is added to the FIFO queue.

Runtime waiting-list requests are maintained in memory.

## 10. Booking Cancellation Workflow

Workflow:

1. User selects Cancel Booking.
2. System requests the booking ID.
3. Booking record is retrieved.
4. System checks whether the booking can be cancelled.
5. Booking status changes to CANCELLED.
6. Payment status changes to REFUNDED.
7. The allocated seat is released.
8. System checks the waiting list.
9. If a waiting passenger exists, the next eligible passenger is promoted.
10. Updated booking information is saved.

```text
       CANCEL BOOKING
              |
              v
       ENTER BOOKING ID
              |
              v
       FIND BOOKING
              |
              v
       VALIDATE STATUS
              |
              v
       CANCEL BOOKING
              |
              v
       RELEASE SEAT
              |
              v
       CHECK WAITING LIST
              |
         +----+----+
         |         |
         v         v
     PASSENGER   NO WAITING
      WAITING     REQUEST
         |         |
         v         v
      PROMOTE    SEAT STAYS
      PASSENGER  AVAILABLE
         |
         v
      CREATE NEW
       BOOKING
         |
         v
      SAVE DATA
```

## 11. View Booking Details

Workflow:

1. User selects View Booking Details.
2. System asks for a booking ID.
3. Booking information is retrieved.
4. Passenger and journey details are displayed where available.
5. Booking and payment statuses are shown.

## 12. Search Passenger Workflow

Workflow:

1. User selects Search Passenger.
2. System accepts a passenger ID, name, email, or phone number.
3. SearchManager searches passenger records.
4. Matching passenger information is displayed.

## 13. View Waiting List Workflow

Workflow:

1. User selects View Waiting List.
2. System requests a journey ID.
3. Waiting-list records for that journey are retrieved.
4. Queue position and passenger information are displayed.
5. If no passengers are waiting, the system displays an appropriate message.

## 14. Data Persistence Workflow

The application uses CSV and JSON files for storage.

### Passenger Data

- New passenger records are saved to `passengers.csv`.
- Existing passenger records are loaded during startup.

### Booking Data

- Booking records are stored in `bookings.json`.
- New bookings are saved.
- Cancellation updates are saved.
- Booking information is loaded again when the application restarts.

### Journey Data

- Journey records are loaded from `journeys.csv`.
- Journey information is generated from GTFS source data during dataset preparation.

## 15. Application Exit Workflow

When the user selects Exit:

1. The application saves booking information.
2. The main loop terminates.
3. The application displays a goodbye message.
4. The program stops.

```text
         SELECT EXIT
              |
              v
       SAVE BOOKING DATA
              |
              v
       DISPLAY GOODBYE
              |
              v
        END APPLICATION
```

## 16. Exception Handling

The application validates user inputs and handles common errors.

Examples:

- Invalid menu selections.
- Missing passenger records.
- Invalid journey IDs.
- Invalid booking IDs.
- Incorrect passenger details.
- Invalid numeric inputs.
- Unavailable seats.
- Duplicate passenger information.
- File reading and writing errors.

## 17. Conclusion

The workflow demonstrates how the Python Bus Booking System handles the complete reservation process through modular Python components.

The system combines journey data, passenger management, booking operations, fare calculations, cancellation, search functionality, and FIFO waiting-list management.

The current implementation uses CSV and JSON file-based persistence and a console-based user interface.
