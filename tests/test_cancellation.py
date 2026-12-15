
import unittest

from src.waiting_list import WaitingListManager


class TestWaitingListPromotion(unittest.TestCase):

    def setUp(self):
        self.manager = WaitingListManager()

        self.journey = {
            "journey_id": "TEST_JOURNEY_001",
            "travel_date": "2027-01-10",
            "seat_capacity": 35
        }

        self.passenger_1 = {
            "passenger_id": "TEST_P001",
            "passenger_name": "Passenger One"
        }

        self.passenger_2 = {
            "passenger_id": "TEST_P002",
            "passenger_name": "Passenger Two"
        }

        self.passenger_3 = {
            "passenger_id": "TEST_P003",
            "passenger_name": "Passenger Three"
        }

    def test_fifo_waiting_list_promotion(self):

        first = self.manager.add_to_waiting_list(
            self.passenger_1,
            self.journey,
            "ANY"
        )

        second = self.manager.add_to_waiting_list(
            self.passenger_2,
            self.journey,
            "WINDOW"
        )

        third = self.manager.add_to_waiting_list(
            self.passenger_3,
            self.journey,
            "AISLE"
        )

        self.assertEqual(first["queue_position"], 1)
        self.assertEqual(second["queue_position"], 2)
        self.assertEqual(third["queue_position"], 3)

        promoted = self.manager.promote_next(
            "TEST_JOURNEY_001",
            ["S01"]
        )

        self.assertEqual(
            promoted["passenger_id"],
            "TEST_P001"
        )

        self.assertEqual(promoted["status"], "PROMOTED")
        self.assertEqual(promoted["assigned_seat"], "S01")

        remaining = self.manager.get_queue(
            "TEST_JOURNEY_001"
        )

        self.assertEqual(len(remaining), 2)
        self.assertEqual(
            remaining[0]["passenger_id"],
            "TEST_P002"
        )
        self.assertEqual(
            remaining[1]["passenger_id"],
            "TEST_P003"
        )

    def test_empty_queue_returns_none(self):

        result = self.manager.promote_next(
            "TEST_JOURNEY_001",
            ["S01"]
        )

        self.assertIsNone(result)

    def test_no_available_seat_returns_none(self):

        self.manager.add_to_waiting_list(
            self.passenger_1,
            self.journey
        )

        result = self.manager.promote_next(
            "TEST_JOURNEY_001",
            []
        )

        self.assertIsNone(result)

        queue = self.manager.get_queue(
            "TEST_JOURNEY_001"
        )

        self.assertEqual(len(queue), 1)
        self.assertEqual(queue[0]["status"], "WAITING")


if __name__ == "__main__":
    unittest.main(verbosity=2)
