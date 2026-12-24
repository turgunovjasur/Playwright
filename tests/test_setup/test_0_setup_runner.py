import os

import allure
import pytest

from tests.test_setup.plan_data import INTEGRATIONS, prepare_module_data, selected_modules
from tests.test_setup.test_00_company import run_company
from tests.test_setup.test_01_legal_person import run_legal_person
from tests.test_setup.test_02_filial import run_filial
from tests.test_setup.test_03_room import run_room
from tests.test_setup.test_04_robot import run_robot
from tests.test_setup.test_05_natural_person import run_natural_person
from tests.test_setup.test_06_user import run_user
from tests.test_setup.test_07_user_attach_form import run_user_attach_form
from tests.test_setup.test_08_role import run_role
from tests.test_setup.test_09_role_attach_form import run_role_attach_form
from tests.test_setup.test_10_buy_license import run_buy_license
from tests.test_setup.test_11_attach_license import run_attach_license
from tests.test_setup.test_12_change_password import run_change_password
from tests.test_setup.test_13_price_type_uzb import run_price_type_uzb
from tests.test_setup.test_14_price_type_usa import run_price_type_usa
from tests.test_setup.test_15_currency import run_currency
from tests.test_setup.test_16_payment_type import run_payment_type
from tests.test_setup.test_17_sector import run_sector
from tests.test_setup.test_18_product import run_product
from tests.test_setup.test_19_product_usa import run_product_usa
from tests.test_setup.test_20_natural_person_for_client_1 import run_natural_person_for_client_1
from tests.test_setup.test_21_room_attachment import run_room_attachment
from tests.test_setup.test_22_warehouse import run_warehouse
from tests.test_setup.test_23_init_balance import run_init_balance
from tests.test_setup.test_24_balance import run_balance

pytestmark = [
    pytest.mark.user_setup,
    allure.epic("UI setup"),
    allure.feature("Setup"),
    allure.story("Setup Chain"),
]

# ----------------------------------------------------------------------------------------------------------------------


@allure.title("00 - Company")
def test_00_company(session_page, code):
    run_company(session_page, code)


@allure.title("01 - Legal Person")
def test_01_legal_person(session_page, code):
    run_legal_person(session_page, code, include_bank=bool(selected_modules() & INTEGRATIONS))


@allure.title("02 - Filial")
def test_02_filial(session_page, code):
    run_filial(session_page, code)


@allure.title("03 - Room")
def test_03_room(session_page, code):
    run_room(session_page, code)


@allure.title("04 - Robot")
def test_04_robot(session_page, code):
    run_robot(session_page, code)


@allure.title("05 - Natural Person")
def test_05_natural_person(session_page, code):
    run_natural_person(session_page, code)


@allure.title("06 - User")
def test_06_user(session_page, code):
    run_user(session_page, code)


@allure.title("07 - User Attach Form")
def test_07_user_attach_form(session_page, code):
    run_user_attach_form(session_page, code)


@allure.title("08 - Role")
def test_08_role(session_page):
    run_role(session_page)


@allure.title("09 - Role Attach Form")
def test_09_role_attach_form(session_page):
    run_role_attach_form(session_page)


@allure.title("10 - Buy License")
def test_10_buy_license(session_page, logger):
    run_buy_license(session_page, logger)


@allure.title("11 - Attach License")
def test_11_attach_license(session_page, code, logger):
    run_attach_license(session_page, code, logger)


@allure.title("12 - Change Password")
def test_12_change_password(session_page, code):
    run_change_password(session_page, code)


@allure.title("13 - Price Type UZB")
def test_13_price_type_uzb(session_page, code):
    # Reports prepare only the branch and price data, using the admin session.
    nps_action = "close" if os.environ.get("TEST_TARGET") == "reports" else "submit_10"
    run_price_type_uzb(session_page, code, nps_action=nps_action)


@allure.title("14 - Price Type USA")
def test_14_price_type_usa(session_page, code):
    run_price_type_usa(session_page, code)


@allure.title("15 - Currency")
def test_15_currency(session_page, logger):
    run_currency(session_page, logger)


@allure.title("16 - Payment Type")
def test_16_payment_type(session_page):
    run_payment_type(session_page)


@allure.title("17 - Sector")
def test_17_sector(session_page, code):
    run_sector(session_page, code)


@allure.title("18 - Product UZS")
def test_18_product_uzs(session_page, code):
    run_product(session_page, code, save_product_id=True)


@allure.title("19 - Product USD")
def test_19_product_usa(session_page, code):
    run_product_usa(session_page, code)


@allure.title("20 - Natural Person For Client 1")
def test_20_natural_person_for_client_1(session_page, code):
    run_natural_person_for_client_1(session_page, code)


@allure.title("21 - Room Attachment")
def test_21_room_attachment(session_page, code):
    run_room_attachment(session_page, code)


@allure.title("22 - Warehouse")
def test_22_warehouse(session_page):
    run_warehouse(session_page)


@allure.parent_suite("S1 Boshlang‘ich qoldiq")
@allure.suite("G1 Filial ish boshlaydi")
@allure.sub_suite("Setup")
@allure.title("23 - Init Balance")
def test_23_init_balance(session_page, code):
    run_init_balance(session_page, code)


@allure.title("24 - Balance")
def test_24_balance(session_page, code, request):
    run_balance(session_page, code)
    if not request.session.testsfailed:
        prepare_module_data(code)


# ----------------------------------------------------------------------------------------------------------------------
