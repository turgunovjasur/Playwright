"""Xizmat / Import · https://api.greenwhite.uz/#/references/service-import"""
import allure

from tests.api.core.client import require_fields
from tests.api.core.public_client import accepted, evidence, one, records
from tests.api.methods import products
from tests.api.methods.products import service_import
from ..catalog import attach_qa_service, product_data, qa_measure
from ..checks import marks, read_after_import


pytestmark = marks("Xizmat / Import")


@allure.title("Xizmat / Import · Noma’lum o‘lchov birligi rad etiladi")
def test_service_import(api, qa_code):
    """1. Noma’lum o‘lchov birligi rad etiladi."""
    with allure.step("1 · Noma’lum o‘lchov birligi rad etiladi"):
        item = product_data(qa_code, "X" + qa_code[-8:])
        api.expect_rejection(service_import, {"service": [item]},
                             reason=r"measure|единиц|измерен|o.lchov", reference=qa_code)


@allure.title("Xizmat / Import · Xizmat o‘z o‘lchov birligida saqlanadi")
def test_service_import_save(api, smartup, qa_code):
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
