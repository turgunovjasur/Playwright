"""Shaxslar guruhi / Import · https://api.greenwhite.uz/#/references/persons-group-import"""
import allure

from tests.api.core.client import require_fields
from tests.api.core import pending
from tests.api.core.public_client import accepted, one
from tests.api.methods import partners
from tests.api.methods.partners import person_group_import
from ..catalog import export_group, group_data, read_group, save_group, seed_empty_person_group
from ..checks import marks


pytestmark = marks("Shaxslar guruhi / Import")


@pending.new_person_group
@allure.title("Shaxslar guruhi / Import · Mijoz guruhi ichki turi bilan saqlanadi")
def test_person_group_import(api, qa_code):
    """1. Mijoz guruhi ichki turi bilan saqlanadi."""
    with allure.step("1 · Mijoz guruhi ichki turi bilan saqlanadi"):
        save_group(api, person_group_import, "person", qa_code)
        read_group(api, partners.person_group_export, "person", qa_code)


@allure.title("Shaxslar guruhi / Import · Mavjud guruh nomi o‘zgaradi va yangi turi saqlanadi")
def test_person_group_import_update(api, api_state, qa_code):
    """1. Bo‘sh guruh yaratish. 2. Kodi bilan yangilash. 3. ID va yangi turini qayta o‘qish."""
    with allure.step("1 · Ichki API orqali faqat shu test uchun guruh ochish"):
        identity = seed_empty_person_group(api, api_state.user(), qa_code)
    with allure.step("2 · Mavjud kodga yangi nom va bitta ichki tur yuborish"):
        item = group_data("person", qa_code)
        item.pop("is_required")
        item["name"] = qa_code + " updated"
        accepted(person_group_import(api, {"person_group": [item]}), code=qa_code)
    with allure.step("3 · Avvalgi ID, o‘zgargan nom va ichki turni eksportda tekshirish"):
        reply = export_group(api, partners.person_group_export, "person_group", qa_code)
        saved = one(reply, "person_group", person_group_id=identity, code=qa_code,
                    name=item["name"], person_kind="L", state="A")
        if "is_required" in saved:
            require_fields(saved, is_required="N")
        one(saved, "person_group_types", **item["person_group_types"][0])
