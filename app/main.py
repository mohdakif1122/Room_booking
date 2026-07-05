from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Room_Type, Room, Guest, Booking
from app.schemas import RoomTypeCreate, RoomCreate, GuestCreate, BookingCreate

from app.utils import duration, total_amount, generate_booking_reference

app = FastAPI()
Base.metadata.create_all(bind=engine)


@app.get("/")
def health():
    return {"message": "FastAPI is running successfully!"}


# ---------------- ROOM TYPE ----------------
@app.post("/roomType")
def add_room_type(roomtype: RoomTypeCreate, db: Session = Depends(get_db)):
    existing = db.query(Room_Type).filter(
        Room_Type.room_type == roomtype.room_type
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Room type already exists.")

    new_room_type = Room_Type(**roomtype.model_dump())
    db.add(new_room_type)
    db.commit()
    db.refresh(new_room_type)

    return new_room_type


# ---------------- ROOMS ----------------
@app.post("/rooms")
def add_room(room: RoomCreate, db: Session = Depends(get_db)):
    room_type = db.query(Room_Type).filter(
        Room_Type.RoomType_id == room.room_type_id
    ).first()

    if room_type is None:
        raise HTTPException(status_code=400, detail="Invalid room_type_id.")

    existing_room = db.query(Room).filter(
        Room.room_number == room.room_number
    ).first()

    if existing_room:
        raise HTTPException(status_code=400, detail="Room number already exists.")

    new_room = Room(**room.model_dump())
    db.add(new_room)
    db.commit()
    db.refresh(new_room)

    return new_room


# ---------------- GUEST ----------------
@app.post("/Guest")
def add_guest(guest: GuestCreate, db: Session = Depends(get_db)):
    new_guest = Guest(**guest.model_dump())
    db.add(new_guest)
    db.commit()
    db.refresh(new_guest)

    return new_guest


# ---------------- BOOKING ----------------
@app.post("/Booking")
def create_booking(booking: BookingCreate, db: Session = Depends(get_db)):
    try:
        # Step 1: Check Guest Exists
        guest = db.query(Guest).filter(Guest.Guest_id == booking.guest_id).first()
        if not guest:
            # Save failed record to history
            failed_booking = Booking(
                guest_id=None, # Set to None because DB will reject invalid FKs
                room_type_id=None,
                room_id=None,
                check_in_date=booking.check_in_date,
                check_out_date=booking.check_out_date,
                number_of_guest=booking.number_of_guest,
                duration=0,
                total_amount=0,
                booking_status="FAILED",
                failure_reason=f"Guest not found (Attempted ID: {booking.guest_id})"
            )
            db.add(failed_booking)
            db.commit()
            raise HTTPException(status_code=404, detail="Guest not found")

        # Step 2: Check Room Type Exists
        room_type = db.query(Room_Type).filter(Room_Type.RoomType_id == booking.room_type_id).first()
        if not room_type:
            failed_booking = Booking(
                guest_id=booking.guest_id,
                room_type_id=None, # Set to None because DB will reject invalid FKs
                room_id=None,
                check_in_date=booking.check_in_date,
                check_out_date=booking.check_out_date,
                number_of_guest=booking.number_of_guest,
                duration=0,
                total_amount=0,
                booking_status="FAILED",
                failure_reason=f"Invalid room type (Attempted ID: {booking.room_type_id})"
            )
            db.add(failed_booking)
            db.commit()
            raise HTTPException(status_code=400, detail="Invalid room type")

        # Step 3: Find Available Room (Auto-assigns the FIRST room matching room_type_id)
        room = db.query(Room).filter(Room.room_type_id == booking.room_type_id).first()
        if not room:
            failed_booking = Booking(
                guest_id=booking.guest_id,
                room_type_id=booking.room_type_id,
                room_id=None,
                check_in_date=booking.check_in_date,
                check_out_date=booking.check_out_date,
                number_of_guest=booking.number_of_guest,
                duration=0,
                total_amount=0,
                booking_status="FAILED",
                failure_reason="No room available"
            )
            db.add(failed_booking)
            db.commit()
            raise HTTPException(status_code=400, detail="No room available")

        # Step 4: Calculate Duration
        days = duration(booking.check_in_date, booking.check_out_date)

        # Step 5 & 6: Calculate Total Amount
        amount = total_amount(room_type.price, booking.check_in_date, booking.check_out_date)

        # Step 8: Insert Successful Booking
        new_booking = Booking(
            guest_id=booking.guest_id,
            room_type_id=booking.room_type_id,
            room_id=room.Room_id, # Safely assigned automatically!
            check_in_date=booking.check_in_date,
            check_out_date=booking.check_out_date,
            number_of_guest=booking.number_of_guest,
            duration=days,
            total_amount=amount,
            booking_status="SUCCESS",
            failure_reason=None
        )
        db.add(new_booking)
        db.commit()
        db.refresh(new_booking)

        # Step 7: Generate Booking Reference using generated ID
        new_booking.booking_reference = generate_booking_reference(new_booking.Booking_id)
        db.commit()
        db.refresh(new_booking)

        return {
            "booking_reference": new_booking.booking_reference,
            "status": "SUCCESS",
            "total_amount": amount
        }

    except ValueError:
        db.rollback()
        failed_booking = Booking(
            guest_id=None,
            room_type_id=None,
            room_id=None,
            check_in_date=booking.check_in_date,
            check_out_date=booking.check_out_date,
            number_of_guest=booking.number_of_guest,
            duration=0,
            total_amount=0,
            booking_status="FAILED",
            failure_reason="Invalid date format or check-in/out logic"
        )
        db.add(failed_booking)
        db.commit()
        raise HTTPException(status_code=400, detail="Invalid date format or logic")