"""Order uchun mustaqil foizli katalog skidkasi va uning ikki bog'lanishi.

UI dalili: order-full-20261026/1154–1161, 1180–1185.
04.11.2026: bir kompaniyada percent=-10 takroran yaratish dup_val_on_index
bilan bloklanadi; shuning uchun mos mavjud skidka tekshirilib qayta ishlatiladi. Margin create faqat
Администрирование'da; filial va xona biriktirishlari alohida. API faqat
saqlangan ID/model hamda oldingi membershipni qayta o'qish uchun ishlatiladi.
"""
from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from scripts.atomic_files import write_json_atomic
from tests.shared.navigation import open_room_attachment, open_rooms, open_form_from_list
from tests.runners.helpers.retry.state import stable_uuid as uuid4

import allure
import pytest

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.core.qa_environment import qa_environment
from tests.api.helpers.rooms import room_rows
from tests.test_orders.helpers.auth_recovery import ModuleSetupState
from tests.runners.helpers.environment import authorization
from tests.runners.helpers.retry.reconcile import endpoint_path
from tests.shared.list_search import find_list_record
from utils.base_pages import UI_TIMEOUT_MS
from utils.base_pages.auto_base_page import AutoBasePage
from utils.helper_utils import is_ui_setup_company

pytestmark = [pytest.mark.orders, pytest.mark.order_positive,
              allure.epic("Orders"), allure.feature("Tayyor va qo'lda skidka"),
              allure.story("Tayyor skidka ma'lumotlari")]

MARGIN_LIST = "anor/mkr/margin_list"
MARGIN_TABLE = MARGIN_LIST + ":table"
MARGIN_TITLE = "Скидки/наценки"


def _open_margin_list(page, filial_name, filial_id):
    """Reopen the form in the selected branch, even when both branches share its URL."""
    base = AutoBasePage(page)
    base.switch_filial(name=filial_name)
    # A same-route menu click can refresh only the rows and leave the old
    # admin actions in place. Load the form and check the table's actual branch.
    with page.expect_response(
        lambda r: r.request.method == "POST" and endpoint_path(r.url) == MARGIN_TABLE,
        timeout=UI_TIMEOUT_MS,
    ) as loaded:
        base.open_route(MARGIN_LIST, heading=MARGIN_TITLE)
    response = loaded.value
    actual = response.request.header_value("filial_id")
    if not response.ok or actual != str(filial_id):
        raise AssertionError(
            f"«{MARGIN_TITLE}» · {filial_name} uchun filial {filial_id} kutilgan, "
            f"jadvalda {actual} (HTTP {response.status})"
        )
    response.finished()
    base.wait_for_loader()


def run_prepare_margin(page, baseline, data, directory, *, percent="10", markup_branch=None):
    """1. Filial va xonaning avvalgi skidka bog'lanishlarini qayd etish.
    2. Mavjud faol chegirma yoki ustamani ishlatish. Yetishmagan ustamani faqat yangi UI
       kompaniyasida yoki ruxsat berilgan QA muhitida yaratish va qiymatlarini tekshirish.
    3. Tanlangan yozuvni test filialiga biriktirish.
    4. Shu yozuvni test ish zonasiga biriktirish.
    5. Har ikki ro'yxat eski bog'lanishlar + yangi ID ekanini tasdiqlash.

    Katalog, filial va xona mutatsiyalari UI orqali; mavjud skidkalar saqlanadi.
    """
    markup = markup_branch is not None
    kind = "M" if markup else "D"
    label = "Наценка" if markup else "Скидка"
    if percent not in ({"20"} if markup else {"10", "17"}):
        raise ValueError("Order guruhlari uchun kutilmagan chegirma foizi")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    run_id = uuid4("margin").hex[:12]
    code = str(baseline["code"])
    room_name, filial_name = f"room-pw{code}", f"filial-pw{code}"
    if markup:
        filial_name, room_name = markup_branch
    margin = {
        "status": "process", "stage": "planned", "run_id": run_id,
        "name": f"Order manual {percent}-pw{code}-{run_id}",
        "code": f"c_md{percent}_{code}_{run_id}", "percent": percent, "percent_type": kind,
        "state": "A", "filial_id": str(baseline["filial_id"]),
        "room_id": str(baseline["room_id"]), "retention": "retained",
    }
    data["margin"] = margin
    state = ModuleSetupState(directory / "margin-state.json", deepcopy(baseline))
    base = AutoBasePage(page)

    def persist(stage):
        margin["stage"] = stage
        path = directory / "margin-setup.json"
        write_json_atomic(path, margin)

    persist("planned")
    try:
        with allure.step("1 - Filial va xonadagi mavjud skidka IDlarini qayd etish"):
            api = state.admin()
            filial_before = {positive_id(row["margin_id"]) for row in api.table(MARGIN_TABLE, ["margin_id"])}
            room_before = {positive_id(row["margin_id"]) for row in room_rows(
                api, margin["room_id"], "margin", with_names=False)}
            margin["filial_ids_before"] = sorted(filial_before)
            margin["room_ids_before"] = sorted(room_before)
            persist("membership_snapshot")
        with allure.step(f"Kompaniyada faol «{label}» {percent}% yozuvini tekshirish"):
            head_api = state.admin(head_filial=True)
            matches = []
            for row in head_api.table(MARGIN_TABLE, ["margin_id", "name"]):
                model = head_api.model("anor/mkr/margin+edit", margin_id=positive_id(row["margin_id"]))
                if model.get("percent_type") == kind and Decimal(str(model["percent"])) == Decimal(percent):
                    matches.append(model)
            if len(matches) > 1:
                raise APIError("Katalogda bir xil foizli bir nechta skidka topildi; aniq targetni tanlab bo'lmaydi")
            if matches:
                saved = matches[0]
                require_fields(saved, state="A", percent_type=kind, percent=percent)
                margin.update(id=positive_id(saved["margin_id"]), name=saved["name"],
                              code=saved["code"], preparation="reused_existing")
                persist("existing_verified")
            else:
                if markup and not is_ui_setup_company(baseline):
                    environment = qa_environment(baseline)
                    if environment is None or not environment.allow_service_markup_creation:
                        raise APIError("20% ustama topilmadi. Umumiy katalog o‘zgartirilmadi.")
                margin["preparation"] = "created_new"
        if markup and margin.get("id") in filial_before and margin["id"] in room_before:
            margin["status"] = "passed"
            persist("verified")
            return
        with allure.step("2 - Admin sifatida kirish"):
            authorization(page, who="admin")
        with allure.step("3 - «Администрирование»da chegirmalar katalogini ochish"):
            _open_margin_list(page, "Администрирование", head_api.admin_filial_id)
        if "id" not in margin:
            existing = find_list_record(base, "margin_list", "name", margin["name"])
            if existing is None:
                with allure.step(f"4 - Alohida faol «{label}» {percent}% yozuvini yaratish"):
                    open_form_from_list(base.page, heading="Скидка/наценка (создание)", url=re.compile(r"margin(?:%2[Bb]|\+)add"))
                    base.input(label="Код", value=margin["code"])
                    base.input(label="Название", value=margin["name"])
                    base.input(label="Процент", value=margin["percent"])
                    base.radio(label=label, click=markup, expect_checked=True)
                    base.checkbox(label="Статус", expect_checked=True)
                with allure.step(f"5 - «{label}» yozuvini saqlash"):
                    base.click(name="Сохранить", exact=True)
                    base.expect_page(heading=MARGIN_TITLE, url=MARGIN_LIST)
            else:
                margin["preparation"] = "reused_existing"
            with allure.step("Chegirma IDsi va qiymatlarini tekshirish"):
                api = state.admin(head_filial=True)
                saved = api.one(MARGIN_TABLE, ["margin_id", "name"],
                                filters=["name", "=", margin["name"]])
                margin["id"] = positive_id(saved["margin_id"])
                persist(margin["preparation"])
                require_fields(api.model("anor/mkr/margin+edit", margin_id=margin["id"]),
                               margin_id=margin["id"], name=margin["name"], code=margin["code"],
                               state="A", percent_type=kind, percent=percent)
                base.grid_controller(search=margin["name"])
                base.grid(margin["name"], margin["code"], label, "Активный")
                persist("margin_verified")
        with allure.step("6 - Test uchun tayyorlangan filialda chegirmalar ro'yxatini ochish"):
            _open_margin_list(page, filial_name, margin["filial_id"])
        if margin["id"] not in filial_before:
            with allure.step("7 - Filialga biriktirish katalogini ochish"):
                base.click(name="Прикрепление", exact=True)
                base.expect_page(heading="Скидки/наценки (прикрепление)",
                                 url=re.compile(r"margin_list(?:%2[Bb]|\+)attach"), timeout=UI_TIMEOUT_MS)
            with allure.step('8 - Faqat test uchun yaratilgan chegirmani filialga biriktirish'):
                base.grid_controller(search=margin["name"])
                base.grid(margin["name"], margin["code"], click=True)
                base.click(name="Прикрепить", exact=True)
                with page.expect_response(lambda response: unquote(urlsplit(response.url).path).endswith(
                    "/anor/mkr/margin_list+attach$attach"
                )) as attaching:
                    base.confirm_biruni(f"Прикрепить {margin['name']}?")
                if not attaching.value.ok:
                    raise APIError(f"Chegirmani filialga biriktirishda HTTP {attaching.value.status}")
                attaching.value.finished()
                base.wait_for_loader()
                persist("filial_attached")
                api = state.admin()
                filial_after = {positive_id(row["margin_id"]) for row in api.table(MARGIN_TABLE, ["margin_id"])}
                margin["filial_ids_after"] = sorted(filial_after)
                if filial_after != filial_before | {margin["id"]}:
                    raise APIError("Filial skidkalari oldingi IDlar va yangi skidka IDsi yig'indisiga teng emas")
                persist("filial_verified")
        else:
            margin["filial_ids_after"] = sorted(filial_before)
            persist("filial_verified")
        with allure.step("9 - Test uchun tayyorlangan ish zonalari ro'yxatini ochish"):
            open_rooms(base)
        with allure.step('10 - Aynan test ish zonasining biriktirish formasini ochish'):
            base.grid_controller(search=room_name)
            open_room_attachment(base, room_name)
        base.tab(name=MARGIN_TITLE, section=True)
        if margin["id"] not in room_before:
            with allure.step("11 - Test chegirmasini ish zonasining Доступные ro'yxatidan biriktirish"):
                base.tab(name="Доступные")
                base.wait_for_loader()
                base.grid_controller(search=margin["name"])
                base.grid(margin["name"], click=True)
                base.click(name="Прикрепить", exact=True)
                base.confirm_biruni(f"Прикрепить {margin['name']}?")
                base.wait_for_loader()
                persist("room_attached")
        with allure.step("12 - Xonada tanlangan skidka va eski bog'lanishlar saqlanganini tekshirish"):
            base.tab(name="Прикрепленные")
            base.wait_for_loader()
            base.grid_controller(search=margin["name"])
            base.grid(margin["name"], percent if markup else f"-{percent}", "Активный")
            api = state.admin()
            room_after = {positive_id(row["margin_id"]) for row in room_rows(
                api, margin["room_id"], "margin", with_names=False)}
            margin["room_ids_after"] = sorted(room_after)
            if room_after != room_before | {margin["id"]}:
                raise APIError("Xona skidkalari oldingi IDlar va yangi skidka IDsi yig'indisiga teng emas")
            margin["status"] = "passed"
            persist("verified")
    except Exception as error:
        margin.update(status="failed", error_type=type(error).__name__)
        raise
    finally:
        persist(margin["stage"])
        allure.attach(json.dumps(margin, ensure_ascii=False), f"Tayyor {percent}% — ID va bog‘lanishlar", allure.attachment_type.JSON)
        state.close()
