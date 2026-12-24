import allure

from tests.shared.authorization import authorization
from tests.test_setup.flow_setup.flow_natural_person import (
    verify_person_and_read_id,
    close_natural_person_view,
    create_natural_person,
    open_natural_person_create,
    open_natural_person_list,
)
from utils.data_store import save_data
from tests.shared.list_search import find_list_record
from utils.base_pages.auto_base_page import AutoBasePage

pytestmark = [allure.epic("UI setup"), allure.feature("Setup"), allure.story("Natural Person")]

# ----------------------------------------------------------------------------------------------------------------------

def run_natural_person(page, code):
    """Testcase: xodim uchun jismoniy shaxs (natural person) yaratish.

    1. Физические лица ro'yxatini ochish.
    2. Yangi jismoniy shaxs yaratish formasini ochish.
    3. Код = c_n_p_pw{code}, Имя = natural_person-pw{code} ni kiritib saqlash.
    4. Ro'yxatda yaratilgan shaxs nomi va "Активный" statusini tekshirish.
    5. View formasini ochish.
    6. View formasida nom va statusni tekshirish.
    7. View URLdan userga bog'lanadigan person IDni olib, data_store ga saqlash.
    8. View formasini yopib, ro'yxatga qaytish.

    Setup zanjirida sahifa allaqachon filial-pw{code} da (run_room shu filialga
    o'tgan), shuning uchun bu yerda switch_filial qilinmaydi — standalone debug uchun
    filialga o'tish test_natural_person wrapper'ida bajariladi.
    """
    base = AutoBasePage(page)
    person_code = f"c_n_p_pw{code}"
    person_name = f"natural_person-pw{code}"

    open_natural_person_list(page, step_name="1 - Jismoniy shaxslar ro'yxatini ochish")
    if find_list_record(base, "natural_person_list", "code", person_code, search_field="search_code") is None:
        open_natural_person_create(page, step_name="2 - Yangi jismoniy shaxs formasini ochish")
        create_natural_person(page, person_name, person_code, step_name="3 - Jismoniy shaxs ma'lumotlarini kiritib saqlash")

    person_id = verify_person_and_read_id(page, person_code=person_code, person_name=person_name)
    with allure.step("7 - User person IDni saqlash"):
        save_data("user_person_id", person_id)

    close_natural_person_view(page, step_name="8 - View formasini yopib, ro'yxatga qaytish")

# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Xodim uchun jismoniy shaxs yaratish")
def test_natural_person(page, code):
    base = AutoBasePage(page)
    authorization(page, who="admin")
    base.switch_filial(name=f"filial-pw{code}")
    run_natural_person(page, code)
