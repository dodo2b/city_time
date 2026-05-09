#!/usr/bin/env python3
from datetime import datetime
from zoneinfo import ZoneInfo

zones = {
    "Paris": "Europe/Paris",
    "Tokyo": "Asia/Tokyo",
    "New York": "America/New_York",
}

now = datetime.now

for city, tz_name in zones.items():
    local_time = now(ZoneInfo(tz_name))
    print(f"{city}: {local_time:%Y-%m-%d %H:%M:%S}")
