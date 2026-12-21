"""Ishlab chiqarishning boshlang'ich qoldig'i / Import · https://api.greenwhite.uz/#/documents-manufacturing/init-manufacture-balance-import"""
import allure

from tests.api.core.client import positive_id, require_fields
from tests.api.core.public_client import accepted
from tests.api.methods.accounting import init_manufacture_balance_import
from ..checks import marks, today


pytestmark = marks("Ishlab chiqarishning boshlang'ich qoldig'i / Import")


@allure.title("Ishlab chiqarishning boshlang'ich qoldig'i / Import · Mavjud bo‘lmagan omborga boshlang‘ich qoldiq yozilmaydi")
def test_init_manufacture_balance_import(api, api_state, qa_code):
    """1. Mavjud bo‘lmagan omborga boshlang‘ich qoldiq yozilmaydi."""
    with allure.step("1 · Mavjud bo‘lmagan omborga boshlang‘ich qoldiq yozilmaydi"):
        payload = {"warehouse_id": -1, "balance_number": qa_code, "currency_id": int(api_state["currency_id_uzb"]),
                   "balance_date": today(), "markings": [qa_code]}
        api.expect_rejection(init_manufacture_balance_import, payload,
                             reason=r"warehouse|склад|marking|маркиров|no_data_found")


@allure.title("Ishlab chiqarishning boshlang'ich qoldig'i / Import · Ishlab chiqarish qoralamasi o‘sha ID bilan yangilanadi")
def test_init_manufacture_balance_import_draft(api, api_state, qa_code, smartup):
    """1. Ishlab chiqarish qoralamasi o‘sha ID bilan yangilanadi."""
    with allure.step("1 · Ishlab chiqarish qoralamasi o‘sha ID bilan yangilanadi"):
        item = {"warehouse_id": int(api_state["warehouse_id"]), "balance_number": qa_code,
                "currency_id": int(api_state["currency_id_uzb"]), "balance_date": today(),
                "markings": ["010478000000000121" + qa_code]}
        identity = positive_id(accepted(init_manufacture_balance_import(api, item))["code"])
        item.update(balance_id=identity, markings=["010478000000000121" + qa_code + "B"])
        accepted(init_manufacture_balance_import(api, item), code=identity)
        table = "anor/mfg/manufacture/init_manufacture_balance_list:table"
        row = smartup[2].one(table, ["balance_id", "posted"], filters=["balance_number", "=", qa_code])
        require_fields(row, balance_id=identity, posted="N")
