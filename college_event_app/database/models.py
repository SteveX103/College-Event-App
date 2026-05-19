# =============================================================================
# database/models.py — Data model classes (lightweight ORM wrappers)
# =============================================================================

from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime


@dataclass
class User:
    id: Optional[int] = None
    full_name: str = ""
    email: str = ""
    phone: str = ""
    password_hash: str = ""
    is_admin: int = 0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    @staticmethod
    def from_row(row: tuple) -> "User":
        return User(
            id=row[0],
            full_name=row[1],
            email=row[2],
            phone=row[3],
            password_hash=row[4],
            is_admin=row[5],
            created_at=row[6],
        )


@dataclass
class Event:
    id: Optional[int] = None
    title: str = ""
    description: str = ""
    venue: str = ""
    date_time: str = ""
    deadline: str = ""
    organizer: str = ""
    banner_path: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    @staticmethod
    def from_row(row: tuple) -> "Event":
        return Event(
            id=row[0],
            title=row[1],
            description=row[2],
            venue=row[3],
            date_time=row[4],
            deadline=row[5],
            organizer=row[6],
            banner_path=row[7],
            created_at=row[8],
        )


@dataclass
class Registration:
    id: Optional[int] = None
    user_id: int = 0
    event_id: int = 0
    department: str = ""
    registered_at: str = field(default_factory=lambda: datetime.now().isoformat())
    # Joined fields (not in DB column)
    event_title: str = ""
    event_date: str = ""
    event_venue: str = ""
    user_name: str = ""
    user_email: str = ""
    user_phone: str = ""

    @staticmethod
    def from_row(row: tuple) -> "Registration":
        return Registration(
            id=row[0],
            user_id=row[1],
            event_id=row[2],
            department=row[3],
            registered_at=row[4],
        )
