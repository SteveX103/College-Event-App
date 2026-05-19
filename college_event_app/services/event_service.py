# =============================================================================
# services/event_service.py — Event & registration business logic
# =============================================================================

from database import db_manager


def get_all_events() -> list[dict]:
    return db_manager.get_all_events()


def search_events(query: str) -> list[dict]:
    if not query or not query.strip():
        return get_all_events()
    return db_manager.search_events(query.strip())


def get_event(event_id: int) -> dict | None:
    return db_manager.get_event_by_id(event_id)


def register_for_event(user_id: int, event_id: int, department: str) -> tuple[bool, str]:
    if not department.strip():
        return False, "Please select your department."
    return db_manager.register_for_event(user_id, event_id, department)


def get_user_registrations(user_id: int) -> list[dict]:
    return db_manager.get_user_registrations(user_id)


def is_user_registered(user_id: int, event_id: int) -> bool:
    return db_manager.is_user_registered(user_id, event_id)


def add_event(title, description, venue, date_time, deadline, organizer,
              banner="event_banner_1.png") -> tuple[bool, str]:
    from utils.validators import validate_not_empty
    for val, name in [(title, "Title"), (venue, "Venue"), (date_time, "Date/Time"),
                      (deadline, "Registration Deadline"), (organizer, "Organizer")]:
        ok, msg = validate_not_empty(val, name)
        if not ok:
            return False, msg
    return db_manager.add_event(title, description, venue, date_time, deadline, organizer, banner)


def update_event(event_id, title, description, venue, date_time,
                 deadline, organizer, banner_path=None) -> tuple[bool, str]:
    return db_manager.update_event(event_id, title, description, venue,
                                   date_time, deadline, organizer, banner_path)


def delete_event(event_id: int) -> tuple[bool, str]:
    return db_manager.delete_event(event_id)


def get_all_registrations() -> list[dict]:
    return db_manager.get_all_registrations()
