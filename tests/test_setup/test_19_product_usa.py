import allure

from tests.shared.authorization import authorization
from tests.test_setup.flow_setup.flow_product import create_product_with_price
from utils.base_pages.auto_base_page import AutoBasePage
from utils.data_store import save_data
from utils.helper_utils import query_int_from_url

pytestmark = [allure.epic("UI setup"), allure.feature("Setup"), allure.story("Product")]

# ----------------------------------------------------------------------------------------------------------------------


def run_product_usa(page, code):
    """Testcase: USD TMC yaratish va 1 USD narx belgilash.

    1. TMC ro'yxatini ochish.
    2. USD TMC yaratish formasini to'ldirish.
    3. TMCni saqlab, ro'yxatda tekshirish.
    4. View formasida yaratilgan TMCni tekshirish.
    5. View formasini yopish.
    6. Narx belgilash formasini ochish.
    7. 1 USD narxni saqlash va ro'yxatda tekshirish.
    """
    product_view_url = create_product_with_price(
        page,
        product_name=f"product-usa-pw{code}",
        product_code=f"c_p_usa_pw{code}",
        sector_name=f"sector-pw{code}",
        price_type_name=f"Price Type USA-pw{code}",
        price="1",
        price_label="USD",
    )
    save_data("product_id_usa", query_int_from_url(product_view_url, "product_id"))


# ----------------------------------------------------------------------------------------------------------------------


@allure.title("USD mahsulotini yaratish va narx belgilash")
def test_product_usa(page, code):
    authorization(page, who="user", code=code)
    AutoBasePage(page).switch_filial(name=f"filial-pw{code}")
    run_product_usa(page, code)
