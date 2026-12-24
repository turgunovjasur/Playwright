import allure

from tests.shared.authorization import change_password_and_relogin, login, user_credentials

pytestmark = [allure.epic("UI setup"), allure.feature("Setup"), allure.story("User")]

# ----------------------------------------------------------------------------------------------------------------------

def run_change_password(page, code):
    """Testcase: foydalanuvchi parolini "Пароль (изменение)" formasida tasdiqlash.

    1. user-pw{code} sifatida kirish.
    2. Majburiy parol formasi ochilganini va e'lon bilan to'silmaganini tekshirish.
    3. Текущий/Новый/Подтверждение парол maydonlarini to'ldirib "Подтвердить" bilan tasdiqlash.
    4. Password-change sessiyasini davom ettirmasdan, user bilan yangidan login qilib dashboardni tekshirish.

    Bu run_ o'zi user sifatida login qiladi (authorization wrapper'da chaqirilmaydi).
    "Пароль (изменение)" — user qo'shilganda (birinchi login), user paroli o'zgartirilganda
    yoki profildan "Изменить пароль" orqali ochiladigan bir xil forma (URL biruni/md/change_password).
    """
    with allure.step("1 - Foydalanuvchi sifatida kirish"):
        user_email, user_password = user_credentials(code)
        login(page, email=user_email, password=user_password)
    change_password_and_relogin(
        page, email=user_email, current_password=user_password, new_password=user_password,
    )

# ----------------------------------------------------------------------------------------------------------------------

@allure.title("Foydalanuvchi parolini o'zgartirish")
def test_change_password(page, code):
    run_change_password(page, code)
