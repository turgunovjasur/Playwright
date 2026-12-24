import re
from urllib.parse import parse_qs, urlsplit


ADMIN_FILIAL_NAME = "Администрирование"


def is_ui_setup_company(baseline):
    """UI Setup yaratgan sinov kompaniyasi aynan shu baseline uchun tasdiqlangan."""
    code = str(baseline.get("code", ""))
    return (
        baseline.get("suite") == "ui_setup"
        and re.fullmatch(r"[0-9]{6}", code) is not None
        and baseline.get("company_code") == baseline.get("created_company_code") == f"autotest{code}"
    )


def setup_license_policy_disabled(baseline):
    """Faqat UI Setup yaratgan va qayta ochib tekshirgan kompaniyaga tegishli."""
    return is_ui_setup_company(baseline) and baseline.get("license_policy_disabled") is True


def verified_setup_company(baseline):
    if not setup_license_policy_disabled(baseline) or not baseline.get("admin_login_completed"):
        raise ValueError("Yangi kompaniya adminining kirishi yoki litsenziya siyosati tasdiqlanmagan")
    return baseline["company_code"]


def label_pattern(label):
    """Semantic labelni oddiy va quote-escaped DOM matniga moslaydi."""
    if isinstance(label, re.Pattern):
        return label

    parts = []
    for char in str(label):
        if char in {'"', "'"}:
            parts.append(rf"\\?{re.escape(char)}\\?")
        else:
            parts.append(re.escape(char))
    return re.compile(
        rf"^\s*{''.join(parts)}\s*(?:\*)?\s*$",
        re.IGNORECASE,
    )


def first_non_admin_filial(names):
    """Filial nomlaridan birinchi ``Администрирование`` bo'lmaganini qaytaradi."""
    cleaned_names = [str(name).strip() for name in names if str(name).strip()]
    for name in cleaned_names:
        if name != ADMIN_FILIAL_NAME:
            return name
    raise AssertionError(
        f"'{ADMIN_FILIAL_NAME}' bo'lmagan operatsion filial topilmadi. "
        f"Ko'ringan filiallar: {cleaned_names}"
    )


def query_int_from_url(url, name):
    """Oddiy yoki hash-router URL query parametridan musbat integer qaytaradi."""
    parsed_url = urlsplit(str(url or ""))
    query = parsed_url.query
    if not query and parsed_url.fragment:
        query = urlsplit(parsed_url.fragment).query

    values = parse_qs(query).get(name, [])
    if len(values) != 1 or not values[0].isdigit() or int(values[0]) <= 0:
        raise AssertionError(
            f"URL ichida musbat integer '{name}' parametri topilmadi: {url}"
        )
    return int(values[0])
