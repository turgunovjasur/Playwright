"""Xizmat / Import"""
import allure
import pytest

from tests.api.core.client import require_fields
from tests.api.core.endpoints import products
from tests.api.core.endpoints.products import service_import
from tests.api.core.public_client import accepted, evidence, one, read_after_import, records
from tests.api.core.reporting import method_case
from tests.api.helpers.catalog import attach_qa_service, product_data, qa_measure


pytestmark = pytest.mark.api_external


def run_service_import_save(api, smartup, qa_code):
    """1. Xizmat o‘z o‘lchov birligida saqlanadi."""
    with allure.step("1 · Xizmat o‘z o‘lchov birligida saqlanadi"):
        state, _, setup = smartup
        measure = qa_measure(state, setup, "S")
        item = product_data(qa_code, measure)
        evidence("Xizmat", code=qa_code, measure=measure)
        accepted(service_import(api, {"service": [item]}), code=qa_code)
        identity = attach_qa_service(state, setup, qa_code)
        reply = read_after_import(
            lambda: products.service_export(api, {"code": qa_code}),
            lambda data: records(data, "service"),
        )
        saved = one(reply, "service", code=qa_code, name=qa_code, measure_code=measure, state="A")
        require_fields(saved, service_id=identity)


case = method_case(
    run_service_import_save, "Xizmat / Import",
    "POS-01 · Xizmat o‘z o‘lchov birligida saqlanadi",
    "https://api.greenwhite.uz/#/references/service-import",
)


@case
def test_95_service_import_save(api, smartup, qa_code):
    run_service_import_save(api, smartup, qa_code)
