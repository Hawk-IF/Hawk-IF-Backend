from datetime import datetime, timezone
import time
from api.core.datetime import get_datetime_now


def test_get_datetime_now_returns_utc_datetime():
    """Garante que a função retorna um datetime válido com timezone UTC."""
    now = get_datetime_now()

    assert isinstance(now, datetime)

    assert now.tzinfo is not None
    assert now.tzinfo == timezone.utc


def test_get_datetime_now_is_recent():
    """Garante que o timestamp gerado reflete o momento atual (com margem de tolerância)."""
    
    before = datetime.now(timezone.utc)
    time.sleep(0.01)
    generated_time = get_datetime_now()
    time.sleep(0.01)
    after = datetime.now(timezone.utc)

    assert before <= generated_time <= after