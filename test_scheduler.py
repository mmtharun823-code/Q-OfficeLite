import unittest
from scheduler import overlaps, validate_meetings, allocate_meetings

class SchedulerTests(unittest.TestCase):
    def test_adjacent_meetings_do_not_overlap(self):
        self.assertFalse(overlaps(540, 600, 600, 660))
    def test_actual_overlap(self):
        self.assertTrue(overlaps(540, 615, 600, 660))
    def test_capacity_and_assignment(self):
        meetings = [dict(meeting_id="A", title="A", team="X", date="2026-12-26", start="09:00", end="10:00", attendees=4)]
        rooms = [dict(room="Small", capacity=4)]
        result = allocate_meetings(meetings, rooms, lambda opts: opts[0])
        self.assertEqual(result[0]["assigned_room"], "Small")
        self.assertEqual(result[0]["status"], "Allocated")
    def test_conflicting_meetings_get_different_rooms(self):
        meetings = [
            dict(meeting_id="A", title="A", team="X", date="2026-12-26", start="09:00", end="10:00", attendees=2),
            dict(meeting_id="B", title="B", team="Y", date="2026-12-26", start="09:30", end="10:30", attendees=2),
        ]
        rooms = [dict(room="R1", capacity=4), dict(room="R2", capacity=4)]
        result = allocate_meetings(meetings, rooms, lambda opts: opts[-1])
        self.assertNotEqual(result[0]["assigned_room"], result[1]["assigned_room"])
    def test_invalid_time(self):
        bad = [dict(meeting_id="A", title="A", team="X", date="2026-12-26", start="10:00", end="09:00", attendees=2)]
        rooms = [dict(room="R1", capacity=4)]
        self.assertTrue(validate_meetings(bad, rooms))

if __name__ == "__main__":
    unittest.main()
