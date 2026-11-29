from datetime import datetime , timezone

def get_datetime_now() -> datetime:
    return datetime.now(timezone.utc)