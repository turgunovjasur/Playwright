"""Integer validation shared by Visit login and synchronization."""


def positive_int(value, field, *, error=ValueError):
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise error(f"{field} integer emas") from exc
    if parsed <= 0:
        raise error(f"{field} musbat integer emas")
    return parsed
