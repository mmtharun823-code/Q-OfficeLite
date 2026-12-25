"""Classical meeting-room constraint checking and allocation logic."""
from datetime import datetime

REQUIRED = {"meeting_id", "title", "team", "date", "start", "end", "attendees"}

def _minutes(value):
    parsed = datetime.strptime(str(value), "%H:%M")
    return parsed.hour * 60 + parsed.minute

def validate_meetings(meetings, rooms):
    errors = []
    if not rooms:
        errors.append("Add at least one room.")
    room_names = set()
    for room in rooms:
        try:
            name = str(room["room"]).strip()
            cap = int(room["capacity"])
            if not name or cap <= 0:
                errors.append("Each room needs a name and positive capacity.")
            room_names.add(name)
        except Exception:
            errors.append("Each room must contain a room name and numeric capacity.")
    ids = set()
    for i, meeting in enumerate(meetings, start=1):
        missing = REQUIRED - set(meeting)
        if missing:
            errors.append(f"Meeting row {i} is missing: {', '.join(sorted(missing))}.")
            continue
        mid = str(meeting["meeting_id"]).strip()
        if not mid or mid in ids:
            errors.append(f"Meeting row {i}: meeting IDs must be non-empty and unique.")
        ids.add(mid)
        try:
            start, end = _minutes(meeting["start"]), _minutes(meeting["end"])
            if end <= start:
                errors.append(f"Meeting {mid}: end time must be after start time.")
            if int(meeting["attendees"]) <= 0:
                errors.append(f"Meeting {mid}: attendees must be positive.")
            datetime.strptime(str(meeting["date"]), "%Y-%m-%d")
        except Exception:
            errors.append(f"Meeting {mid or i}: use date YYYY-MM-DD, time HH:MM and numeric attendees.")
    return errors

def overlaps(a_start, a_end, b_start, b_end):
    # Half-open intervals: 09:00-10:00 and 10:00-11:00 do not overlap.
    return a_start < b_end and b_start < a_end

def allocate_meetings(meetings, rooms, chooser):
    """Greedy, explainable scheduler. chooser(options) breaks equal-room ties."""
    bookings = {str(r["room"]): [] for r in rooms}
    capacities = {str(r["room"]): int(r["capacity"]) for r in rooms}
    ordered = sorted(meetings, key=lambda m: (str(m["date"]), _minutes(m["start"]), str(m["meeting_id"])))
    results = []
    for m in ordered:
        start, end = _minutes(m["start"]), _minutes(m["end"])
        candidates = []
        for room, capacity in capacities.items():
            if capacity < int(m["attendees"]):
                continue
            conflict = any(
                date == str(m["date"]) and overlaps(start, end, old_start, old_end)
                for date, old_start, old_end in bookings[room]
            )
            if not conflict:
                candidates.append(room)
        if not candidates:
            results.append({**m, "assigned_room": "—", "status": "Unallocated", "reason": "No room with sufficient capacity is free"})
            continue
        # Prefer the smallest room that fits; use quantum choice only for equal-size ties.
        min_capacity = min(capacities[r] for r in candidates)
        best = [r for r in candidates if capacities[r] == min_capacity]
        chosen = chooser(best) if len(best) > 1 else best[0]
        bookings[chosen].append((str(m["date"]), start, end))
        results.append({**m, "assigned_room": chosen, "status": "Allocated", "reason": "Capacity and time constraints satisfied"})
    return results
