"""A small PNG for the test catalog only, without customer files or personal metadata."""
from base64 import b64decode
import re

from tests.api.core.client import APIError


def upload_qa_photo(setup):
    png = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUB"
                    "AScY42YAAAAASUVORK5CYII=")
    response = setup.post("b/biruni/m:save_temp_file", files={"file": ("qa.png", png, "image/png")},
                          headers={"biruniupload": "alone", "filename": "qa.png"}, allow_redirects=False)
    if response.status_code != 200:
        raise APIError(f"QA faylini yuklash · HTTP {response.status_code}")
    digest = response.text.strip()
    if not re.fullmatch(r"[a-fA-F0-9]{64}", digest):
        raise APIError(f"Fayl ombori 64 belgili SHA qaytarmadi · {len(digest)}")
    return digest
