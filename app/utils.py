from datetime import datetime

def duration(in_date: str, out_date: str) -> int:

    date_format = "%d-%m-%Y"
    check_in = datetime.strptime(in_date, date_format)
    check_out = datetime.strptime(out_date, date_format)

    diff = check_out - check_in

    if diff.days < 0:
        raise ValueError("check-out date must be after check-in date")

    return max(diff.days, 1)

def total_amount(room_price: int, in_date: str, out_date: str) -> int:

    days = duration(in_date, out_date)
    return room_price * days

def generate_booking_reference(booking_id: int) -> str:

    return f"B{str(booking_id).zfill(3)}"