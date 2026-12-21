"""API equivalent of UI setup step 21: Room Attachment."""

import allure
import pytest

from tests.api.core.client import APIError
from tests.api.core.setup_reporting import api_setup_case
from tests.api.helpers.branches import attach_branch_price_type
from tests.api.helpers.rooms import attach_to_room, room_member_key, room_rows


pytestmark = pytest.mark.api_setup


def run_room_attachment(api_setup):
    """3 - Ensure the built-in promotion price type belongs to the filial
    4 - Verify the promotion price type is attached to the room
    """
    s = api_setup
    api = s.user()
    room_id = s["room_id"]
    for kind, names in (
        ("payment_type", {"Наличные деньги", "Терминал", "Перечисление", "Чековая книжка"}),
        ("warehouse", {"Основной склад"}),
        ("cashbox", {"Основная касса"}),
        ("natural_person", {f"natural_client-pw{s.code}"}),
    ):
        with allure.step(f"1 - Read and attach {kind} to the setup room"):
            available = room_rows(api, room_id, kind, attached=False)
            selected = ([row for row in available if row["name"] in names]
                        if kind == "natural_person" else available)
            if selected and kind != "natural_person" and len(selected) != len(names):
                raise APIError(f"Available {kind} count differs from the UI setup confirmation")
            if selected:
                key = room_member_key(kind)
                attach_to_room(api, room_id, kind, [row[key] for row in selected])
        with allure.step(f"2 - Verify attached {kind}"):
            attached = room_rows(api, room_id, kind)
            if not names.issubset({row["name"] for row in attached}):
                raise APIError(f"Missing required room attachment: {kind}")
    with allure.step("3 - Ensure the built-in promotion price type belongs to the filial"):
        columns = ["price_type_id", "name"]
        attached = room_rows(api, room_id, "price_type")
        if not any(row["name"] == "Акция" for row in attached):
            available = room_rows(api, room_id, "price_type", attached=False)
            matches = [row for row in available if row["name"] == "Акция"]
            if not matches:
                catalog = api.one("anor/mkr/price_type_list+attach:table", columns, filters=["name", "=", "Акция"])
                attach_branch_price_type(api, room_id, catalog["price_type_id"])
                matches = [catalog]
            if len(matches) != 1:
                raise APIError("Promotion price type is ambiguous")
            attach_to_room(api, room_id, "price_type", [matches[0]["price_type_id"]])
    with allure.step("4 - Verify the promotion price type is attached to the room"):
        rows = room_rows(api, room_id, "price_type")
        if not any(row["name"] == "Акция" for row in rows):
            raise APIError("Promotion price type is missing from the room")


@api_setup_case
def test_21_room_attachment(api_setup):
    run_room_attachment(api_setup)
