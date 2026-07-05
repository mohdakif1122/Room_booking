from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Room_Type(Base):
    __tablename__ = "Room_types"
    RoomType_id = Column(Integer, primary_key=True, index=True)
    room_type = Column(String, unique=True, nullable=False)
    price = Column(Integer, nullable=False)
    rooms = relationship(
        "Room",
        back_populates="room_type_rel",
        cascade="all, delete"
    )
    bookings = relationship(
        "Booking",
        back_populates="room_type"
    )

class Room(Base):
    __tablename__ = "Rooms"
    Room_id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String, unique=True, nullable=False)
    room_type_id = Column(Integer,ForeignKey(
        "Room_types.RoomType_id", ondelete="CASCADE"),nullable=False)
    room_type_rel = relationship(
        "Room_Type",
        back_populates="rooms"
    )
    bookings = relationship(
        "Booking",
        back_populates="room"
    )

class Guest(Base):
    __tablename__ = "Guests"
    Guest_id = Column(Integer, primary_key=True, index=True)
    guest_name = Column(String, nullable=False)
    guest_contact = Column(String, nullable=False)
    bookings = relationship(
        "Booking",
        back_populates="guest",
        cascade="all, delete"
    )

class Booking(Base):
    __tablename__ = "Bookings"
    Booking_id = Column(Integer, primary_key=True, index=True)
    booking_reference = Column(String,unique=True,nullable=True)
    guest_id = Column(Integer,ForeignKey(
        "Guests.Guest_id", ondelete="CASCADE"),nullable=False)
    room_type_id = Column(Integer,ForeignKey(
        "Room_types.RoomType_id"),nullable=False)
    room_id = Column(Integer,ForeignKey("Rooms.Room_id"),nullable=True)
    check_in_date = Column(String, nullable=False)
    check_out_date = Column(String, nullable=False)
    number_of_guest = Column(Integer, nullable=False)
    duration = Column(Integer, nullable=False)
    total_amount = Column(Integer, nullable=False)
    booking_status = Column(String, nullable=False)
    failure_reason = Column(String,nullable=True)
    guest = relationship(
        "Guest",
        back_populates="bookings"
    )
    room = relationship(
        "Room",
        back_populates="bookings"
    )
    room_type = relationship(
        "Room_Type",
        back_populates="bookings"
    )