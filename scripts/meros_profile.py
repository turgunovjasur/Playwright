"""Server-specific expectations for the Meros test deployment."""
import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values


LICENSE_SKIP = "Meros serverida litsenziya ishlatilmaydi"


def is_meros(url):
    return urlsplit(url or "").hostname == "smartup.merospharm.uz"


def configured_server():
    # Page objects bind timeout defaults at import, before pytest configures the environment.
    env_file = Path(__file__).resolve().parents[1] / ".env"
    if env_file.is_file():
        return dotenv_values(env_file, interpolate=False).get("COMPANY_URL")
    return os.environ.get("COMPANY_URL")
