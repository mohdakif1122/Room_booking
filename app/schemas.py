from pydantic import BaseModel

class RoomTypeCreate(BaseModel):
    room_type: str
    price: int
    class Config:
        from_attributes = True

class RoomCreate(BaseModel):
    room_number: str
    room_type_id: int
    class Config:
        from_attributes = True

class GuestCreate(BaseModel):
    guest_name: str
    guest_contact: str
    class Config:
        from_attributes = True

class BookingCreate(BaseModel):
    guest_id: int
    room_type_id: int
    check_in_date: str
    check_out_date: str
    number_of_guest: int
    class Config:
        from_attributes = True