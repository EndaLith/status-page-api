from datetime import timedelta

STALE_AFTER = timedelta(minutes=5)


def compute_status(last_check, in_maintenance, now):
    if in_maintenance:
        return "maintenance"
    if last_check is None:
        return "unknown"
    if now - last_check.checked_at > STALE_AFTER:
        return "unknown"
    return "operational" if last_check.is_up else "down"


def compute_overall(statuses: list[str]) -> str:
    for status in ("down", "maintenance", "unknown", "operational"):
        if status in statuses:
            return status
    return "unknown"
