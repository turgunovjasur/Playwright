"""Shared role navigation."""
import allure

from tests.shared.navigation import open_users


def open_roles(base):
    with allure.step("1 - Foydalanuvchilar ro'yxatini ochish"):
        open_users(base)

    with allure.step("2 - Rollar ro'yxatini ochish"):
        base.click(name="Роли", role="link")
        base.expect_page(heading="Роли", url="trade/tr/role_list")
