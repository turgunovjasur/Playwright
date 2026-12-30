"""QA environments allowed to create Smartup integration data."""
from dataclasses import dataclass

from tests.api.core.client import APIError


@dataclass(frozen=True)
class QAEnvironment:
    name: str
    export_url: str
    equipment_requires_legal_person: bool = False
    allow_service_markup_creation: bool = False


# Match the full deployment path and tenant together before passing credentials.
# Xtrade serves session exports under its application prefix on the same host.
_QA_ENVIRONMENTS = {
    ("https://smartup.online", "autotest"): QAEnvironment("Smartup Online", "https://app-api.smartup.online"),
    ("https://app3.greenwhite.uz/xtrade", "red_test"): QAEnvironment(
        "Xtrade", "https://app3.greenwhite.uz/xtrade",
        equipment_requires_legal_person=True,
        allow_service_markup_creation=True,
    ),
}


def qa_environment(state):
    return _QA_ENVIRONMENTS.get((state["url"].rstrip("/"), state["company_code"]))


def require_qa_environment(state):
    environment = qa_environment(state)
    if environment is None:
        raise APIError("Smartup API sinovlari uchun server va QA kompaniyasi mos emas")
    return environment
