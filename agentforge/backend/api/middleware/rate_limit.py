from collections import defaultdict
from datetime import datetime, timedelta


_BUCKETS: dict[str, list[datetime]] = defaultdict(list)


def allow_request(key: str, max_per_minute: int = 60) -> bool:
    now = datetime.utcnow()
    window_start = now - timedelta(minutes=1)
    _BUCKETS[key] = [ts for ts in _BUCKETS[key] if ts >= window_start]
    if len(_BUCKETS[key]) >= max_per_minute:
        return False
    _BUCKETS[key].append(now)
    return True
