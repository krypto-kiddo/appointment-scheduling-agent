from datetime import datetime, timedelta


def parse_time(time_str: str) -> datetime:
    return datetime.strptime(time_str, "%H:%M")


def format_time(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def time_overlap(start1, end1, start2, end2) -> bool:
    return max(start1, start2) < min(end1, end2)


def generate_slots(start_time: str, end_time: str, duration_minutes: int):
    slots = []
    current = parse_time(start_time)
    end = parse_time(end_time)

    while current + timedelta(minutes=duration_minutes) <= end:
        slot_end = current + timedelta(minutes=duration_minutes)
        slots.append((format_time(current), format_time(slot_end)))
        current += timedelta(minutes=15)  # fixed granularity

    return slots
