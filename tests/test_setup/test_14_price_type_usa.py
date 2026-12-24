
import allure

from tests.test_setup.flow_setup.flow_price_type import close_price_type, ensure_price_type, view_price_type
from tests.shared.authorization import authorization
from tests.shared.nps_survey import handle_nps_survey
from utils.data_store import save_data

pytestmark = [allure.epic("UI setup"), allure.feature("Setup"), allure.story("Price Type")]

# ----------------------------------------------------------------------------------------------------------------------

def run_price_type_usa(page, code, *, nps_action="submit_10"):
    """Testcase: USA narx turini yaratib, ish zonasiga biriktirish.

    1. Справочники -> Цены ro'yxatini ochish.
    2. Yangi narx turiga kod va nom kiritib, room-pw{code} ish zonasini tanlash.
    3. Saqlab, ro'yxatda narx turini tekshirish va keyingi flowlar uchun nomini saqlash.
    4. View formasini ochib, USA price type IDni data_store ga saqlash.
    5. View formasini yopib, narx turlari ro'yxatiga qaytish.
    """
    price_type_code = f"c_p_t_usa_pw{code}"
    price_type_name = f"Price Type USA-pw{code}"
    room_name = f"room-pw{code}"

    with allure.step("1 - Optional NPS Survey modalini qayta ishlash"):
        handle_nps_survey(page, action=nps_action)

    ensure_price_type(
        page, price_type_code=price_type_code, price_type_name=price_type_name,
        room_name=room_name, currency="Доллар США",
    )
    save_data("price_type_name_USA", price_type_name)
    with allure.step("5 - View formasidan USA price type IDni olish va saqlash"):
        save_data("price_type_id_usa", view_price_type(page, price_type_name, price_type_code))
    with allure.step("6 - View formasini yopib, narx turlari ro'yxatiga qaytish"):
        close_price_type(page)

# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Narx turi (USA) yaratish")
def test_price_type_usa(page, code):
    authorization(page, who="user", code=code)
    run_price_type_usa(page, code)
