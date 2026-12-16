"""Only the explicitly selected Smartup Online integration scenarios."""
import allure
import pytest

from .inventory import run_inventory
from .receipts import run_receipts
from .sale import run_sale


pytestmark = [pytest.mark.api_external, allure.epic("Smartup API"), allure.feature("Tashqi integratsiya")]


@allure.title("API-01 · Ombordagi jami, band va erkin miqdorlarni web bilan solishtirish")
def test_api_01(smartup, open_web):
    """1. Asosiy qoldiq. 2. Filtr va v2. 3. Webdagi ikki ombor."""
    run_inventory(smartup, open_web)


@allure.title("API-02 · Bitta xaridga 6 va 4 donalik kirim")
def test_api_02(smartup, open_web):
    """1. QA tovari. 2. Xarid. 3. Ikki kirim. 4. Web va material hisoboti."""
    run_receipts(smartup, open_web)


@allure.title("API-03 · Xarid, kirim, sotuv va ikki to‘lov orqali qarzni yopish")
def test_api_03(smartup, open_web):
    """1. Muhit. 2. Xarid. 3. Kirim. 4–5. Sotuv. 6. To‘lovlar. 7–8. Web nazorati."""
    run_sale(smartup, open_web)
