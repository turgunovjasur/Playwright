"""Yangi UI kompaniyasining admin paroli. Baseline'da faqat kompaniya kodi turadi."""

import os
import re
import secrets
import string
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path

from dotenv import dotenv_values

from utils.data_store import load_data


def _credential_file(directory: Path) -> Path:
    path = directory / ".env"
    if path.resolve() != path:
        raise ValueError("Admin paroli uchun symlink ishlatilmaydi.")
    return path


def _admin_file(company: str, server: str) -> Path:
    if not re.fullmatch(r"autotest[0-9]{6}", company):
        raise ValueError("Yangi kompaniya kodi noto'g'ri.")
    server_id = sha256(server.encode()).hexdigest()[:16]
    private = Path(__file__).resolve().parents[2] / ".private"
    return _credential_file(private / f"{company}-{server_id}")


def saved_admin_password(company: str, server: str):
    path = _admin_file(company, server)
    if path.exists():
        return _read_password(path, company, server)
    return None


def prepare_admin_login(company: str) -> Path | None:
    """Saqlangan parolni tiklaydi. Faqat birinchi kirish uchun yangi fayl yo'lini beradi."""
    if os.environ["COMPANY_CODE"] != "1":
        return None
    if load_data("created_company_code", allow_missing=True) != company:
        return None
    server = os.environ["COMPANY_URL"]
    if load_data("url") != server:
        raise ValueError("Yangi kompaniya boshqa serverga tegishli.")
    password = saved_admin_password(company, server)
    if password:
        os.environ["COMPANY_PASSWORD"] = password
        return None
    if load_data("admin_login_completed", allow_missing=True):
        # Birinchi login parol so'ramasdan dashboardga o'tgan.
        return None
    return _admin_file(company, server)


def _read_password(path: Path, company: str, server: str) -> str:
    values = dotenv_values(path, interpolate=False)
    if (values.get("COMPANY_URL") != server
            or values.get("COMPANY_CODE") != company or not values.get("COMPANY_PASSWORD")):
        raise ValueError("Saqlangan admin ma'lumoti kompaniya va serverga mos emas.")
    return values["COMPANY_PASSWORD"]


def _generate_password() -> str:
    groups = (string.ascii_uppercase, string.ascii_lowercase, string.digits)
    chars = [secrets.choice(group) for group in groups]
    chars.extend(secrets.choice(string.ascii_letters + string.digits) for _ in range(15))
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars) + "!"


@contextmanager
def new_admin_password(path: Path, company: str):
    """Parolni yuborishdan oldin saqlaydi, qayta kirish tasdiqlangach faollashtiradi."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    pending = _credential_file(path.parent / "pending")
    pending.parent.mkdir(mode=0o700, exist_ok=True)
    if pending.exists():
        # Avvalgi urinish forma tasdiqlanmasidan uzilgan.
        password = _read_password(pending, company, os.environ["COMPANY_URL"])
    else:
        password = _generate_password()
        with os.fdopen(os.open(pending, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as stream:
            stream.write(f"COMPANY_URL={os.environ['COMPANY_URL']}\nCOMPANY_CODE={company}\nCOMPANY_PASSWORD={password}\n")

    os.environ["PENDING_ADMIN_PASSWORD"] = password
    yield password
    pending.replace(path)
    os.environ["COMPANY_PASSWORD"] = password
    del os.environ["PENDING_ADMIN_PASSWORD"]
