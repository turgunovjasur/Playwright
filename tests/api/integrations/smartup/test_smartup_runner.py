"""Only the explicitly selected Smartup Online integration scenarios."""
import allure
import pytest

from .inventory import run_inventory
from .receipts import run_receipts, run_automatic_receipt
from .sale import run_sale
from .reservations import run_cancel, run_mixed_batch, run_repeat_status
from .payments import run_targeted_payment, run_invalid_payment, run_cancel_offset
from .stock_periods import run_stock_periods
from .invalid_documents import run_invalid_documents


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


@allure.title("API-04 · Bitta xaridga bitta avtomatik kirim")
def test_api_04(smartup, open_web):
    """1. Bo‘sh ombor qoldig‘i. 2. Xarid. 3. Avtomatik kirim. 4. Web va hisobot."""
    run_automatic_receipt(smartup, open_web)


@allure.title("API-05 · Buyurtmani bekor qilganda 4 dona tovarni bo‘shatish")
def test_api_05(smartup, open_web):
    """1–3. Kirim. 4. Qoralama. 5. Band qilish. 6. Bekor qilish va hisobot."""
    run_cancel(smartup, open_web)


@allure.title("API-06 · Ikki buyurtmadan faqat yaroqli hujjatni saqlash")
def test_api_06(smartup, open_web):
    """1–3. Kirim. 4. Ikki buyurtma. 5. Rad sababi va bitta bron. 6. Webdagi qoldiq."""
    run_mixed_batch(smartup, open_web)


@allure.title("API-07 · Bir statusni ikki marta yuborganda band miqdor o‘zgarmaydi")
def test_api_07(smartup, open_web):
    """1–3. Kirim. 4–5. Band qilish. 6. Xuddi shu statusni takrorlash. 7. Webdagi qoldiq."""
    run_repeat_status(smartup, open_web)


@allure.title("API-08 · Ikki qarzdan faqat ikkinchisini qisman yopish")
def test_api_08(smartup, open_web):
    """1–3. Kirim. 4. Ikki qarz. 5. Aniq buyurtmaga to‘lov. 6. Webdagi qarz va bog‘lanish."""
    run_targeted_payment(smartup, open_web)


@allure.title("API-09 · Qoralama va bekor qilingan buyurtmaga pul tushmasligi")
def test_api_09(smartup, open_web):
    """1–3. Kirim. 4. Qoralama. 5–6. Ikki rad javobi va kassa. 7. Webdagi balans."""
    run_invalid_payment(smartup, open_web)


@allure.title("API-10 · To‘lovni qarzdan ajratish va takroriy bekor qilish")
def test_api_10(smartup, open_web):
    """1–3. Kirim. 4–5. To‘lov va qarz. 6. Avansga qaytarish. 7. Takroriy rad va webdagi balans."""
    run_cancel_offset(smartup, open_web)


@allure.title("API-11 · Ikki ombor va sana chegaralari bo‘yicha qoldiq")
def test_api_11(smartup, open_web):
    """1–2. Ikki ombor. 3. 30 kun farq. 4. Ikki rad javobi. 5–6. Web va hisobot."""
    run_stock_periods(smartup, open_web)


@allure.title("API-12 · Noto‘g‘ri xarid va kirim statuslari qoldiqni o‘zgartirmaydi")
def test_api_12(smartup, open_web):
    """1. Qisman kirim. 2. Noma’lum xarid statusi. 3. X holatidagi kirim. 4. Hujjat va hisobot."""
    run_invalid_documents(smartup, open_web)
