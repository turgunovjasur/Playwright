"""Only the explicitly selected Smartup integration scenarios."""
import allure
import pytest

from tests.api.core import pending
from .inventory import run_inventory
from .receipts import run_receipts, run_automatic_receipt
from .sale import run_sale
from .reservations import run_cancel, run_mixed_batch, run_repeat_status
from .payments import run_targeted_payment, run_invalid_payment, run_cancel_offset
from .stock_periods import run_stock_periods
from .invalid_documents import run_invalid_documents
from .customer_returns import run_customer_return
from .order_lists import run_order_lists
from .delivery import run_delivery
from .supplier_returns import run_supplier_return
from .finance import run_cash
from .bank import run_bank
from .warehouse_rooms import run_warehouse_rooms
from .warehouse_operations import run_movement, run_writeoff
from .stocktaking import run_stocktaking
from .extra_cost import run_transport_cost
from .currency_stock import run_currency_lots
from .branch_transfer import run_branch_transfer
from .route_orders import run_route_orders
from .customer_rooms import run_customer_rooms
from .service_sale import run_service_sale
from .packaging import run_packaging
from .return_reasons import run_return_reason
from .order_contracts import run_order_contracts
from .price_history import run_price_history


pytestmark = [pytest.mark.api_external, allure.epic("API biznes jarayonlari")]


@allure.title("API-01 · Ombor qoldig‘i va erkin miqdorni ikki eksport bilan solishtirish")
def test_api_01(smartup):
    """1. Asosiy qoldiq. 2. Filtr va v2. 3. Band qoldiq."""
    run_inventory(smartup)


@allure.title("API-02 · Bitta xaridga 6 va 4 donalik kirim")
def test_api_02(smartup):
    """1. QA tovari. 2. Xarid. 3. Ikki kirim. 4. Jami qoldiq."""
    run_receipts(smartup)


@allure.title("API-03 · Xarid, kirim, sotuv va ikki to‘lov orqali qarzni yopish")
def test_api_03(smartup):
    """1. Muhit. 2. Xarid. 3. Kirim. 4–5. Sotuv. 6. To‘lovlar. 7. To‘lov va qoldiq."""
    run_sale(smartup)


@allure.title("API-04 · Bitta xaridga bitta avtomatik kirim")
def test_api_04(smartup):
    """1. Bo‘sh ombor qoldig‘i. 2. Xarid. 3. Kirim va qoldiq."""
    run_automatic_receipt(smartup)


@allure.title("API-05 · Buyurtmani bekor qilganda 4 dona tovarni bo‘shatish")
def test_api_05(smartup):
    """1–3. Kirim. 4. Qoralama. 5. Band qilish. 6. Bekor qilish va qoldiq."""
    run_cancel(smartup)


@allure.title("API-06 · Ikki buyurtmadan faqat yaroqli hujjatni saqlash")
def test_api_06(smartup):
    """1–3. Kirim. 4. Ikki buyurtma. 5. Rad sababi va bitta bron."""
    run_mixed_batch(smartup)


@allure.title("API-07 · Bir statusni ikki marta yuborganda band miqdor o‘zgarmaydi")
def test_api_07(smartup):
    """1–3. Kirim. 4–5. Band qilish. 6. Takroriy status."""
    run_repeat_status(smartup)


@allure.title("API-08 · Ikkinchi buyurtma ID si bilan to‘lov va mijozning jami qarzi")
def test_api_08(smartup):
    """1–3. Kirim. 4. Ikki qarz. 5. Aniq buyurtmaga to‘lov. 6. Qarz va to‘lov."""
    run_targeted_payment(smartup)


@allure.title("API-09 · Qoralama va bekor qilingan buyurtmaga pul tushmasligi")
def test_api_09(smartup):
    """1–3. Kirim. 4. Qoralama. 5–6. Ikki rad javobi va kassa. 7. Dalolatnoma."""
    run_invalid_payment(smartup)


@allure.title("API-10 · To‘lovni qarzdan ajratish va takroriy bekor qilish")
def test_api_10(smartup):
    """1–3. Kirim. 4–5. To‘lov va qarz. 6. Bog‘lanishni bekor qilish. 7. Takroriy rad."""
    run_cancel_offset(smartup)


@allure.title("API-11 · Ikki ombor va sana chegaralari bo‘yicha qoldiq")
def test_api_11(smartup):
    """1–2. Ikki ombor. 3. 30 kun farq. 4. Ikki rad javobi."""
    run_stock_periods(smartup)


@allure.title("API-12 · Noto‘g‘ri xarid va kirim statuslari qoldiqni o‘zgartirmaydi")
def test_api_12(smartup):
    """1. Qisman kirim. 2. Noma’lum xarid statusi. 3. X holatidagi kirim. 4. Hujjat va qoldiq."""
    run_invalid_documents(smartup)


@allure.title("API-13 · To‘langan va qarzli sotuvdan bittadan tovar qaytarish")
def test_api_13(smartup):
    """1–3. Kirim. 4. Sotuv. 5. Qoralama. 6. Arxiv. 7. Yaroqsiz sabab."""
    run_customer_return(smartup)


@pending.order_v3_export
@allure.title("API-14 · Ikki buyurtma va uch qatorni V2, V3 va klassik eksportda solishtirish")
def test_api_14(smartup):
    """1–4. Ikki tovar kirimi. 5. Ikki sotuv. 6. Klassik eksport. 7. V2. 8. V3. 9. Tashqi ID ustuvorligi."""
    run_order_lists(smartup)


@allure.title("API-15 · TTN va band qoldiqni saqlab, transport va izohni yangilash")
def test_api_15(smartup):
    """1–4. Transport va sotuv. 5. Izoh. 6. Xato transport. 7. Olib ketish."""
    run_delivery(smartup)


@allure.title("API-16 · 10 donadan 2 tasini yetkazib beruvchiga qaytarish")
def test_api_16(smartup):
    """1–3. Kirim. 4. Qoralama. 5. Yakunlash. 6. Xato status. 7. QQS."""
    run_supplier_return(smartup)


@allure.title("API-17 · Kassada chiqimni yangilashda balans 14 000 dan 12 000 ga o‘zgaradi")
def test_api_17(smartup):
    """1. Kassa. 2. Kirim va chiqim. 3. Tahrir. 4. Nol summa."""
    run_cash(smartup)


@allure.title("API-18 · Bank chiqimi tahrirlanganda ikkita hujjat va 80 000 so‘m farq")
def test_api_18(smartup):
    """1. Hisob va kontragent. 2. Kirim va chiqim. 3. Tahrir. 4. Manfiy summa."""
    run_bank(smartup)


@allure.title("API-19 · Omborni ikkita zonadan faqat bittasiga o‘tkazish")
def test_api_19(smartup):
    """1. Zona va tur. 2. Ikkala zona. 3. Bitta zona. 4. ID ustuvorligi."""
    run_warehouse_rooms(smartup)


@allure.title("API-20 · Ikki ombor orasida 4 dona ko‘chirish")
def test_api_20(smartup):
    """1–3. Kirim. 4. Qoralama. 5. Yakunlash. 6. Nol miqdor."""
    run_movement(smartup)


@allure.title("API-21 · Chiqim 2 dan 3 donaga yangilanganda 7 dona qoladi")
def test_api_21(smartup):
    """1–3. Kirim va sabab. 4–5. Chiqim va tahrir. 6. Xato tovar."""
    run_writeoff(smartup)


@allure.title("API-22 · Uchta tovar sanog‘ida −1, +1 va 0 dona farq")
def test_api_22(smartup):
    """1. Uch xil kirim. 2. Sanoq. 3–4. Miqdor xatolari."""
    run_stocktaking(smartup)


@allure.title("API-23 · Transport xarajati va takroriy importni rad etish")
def test_api_23(smartup):
    """1. Xarid. 2. Xarajat. 3. Bir donaga hisoblangan xarajat. 4. Takroriy import."""
    run_transport_cost(smartup)


@allure.title("API-24 · Bir tovarning so‘mdagi 7 va dollardagi 3 donasini ajratish")
def test_api_24(smartup):
    """1. Ishlab chiqaruvchilar. 2. Xaridlar. 3. Partiyalar. 4. Filtr."""
    run_currency_lots(smartup)


@allure.title("API-25 · Filiallararo jo‘natma, qabul va 10 donaning saqlanishi")
def test_api_25(smartup):
    """1–3. Kirim. 4. B katalogi. 5. Bekor qilish. 6. Jo‘natish. 7. Qabul. 8. Qoldiq va litsenziya."""
    run_branch_transfer(smartup)


@allure.title("API-30 · Narx o‘zgargach eski sotuv 14 000, yangi sotuv 15 000 so‘m")
def test_api_30(smartup):
    """1–3. Kirim. 4–6. Narx tarixi. 7–8. Ikkinchi narx va karta kodi."""
    run_price_history(smartup)


@pending.contract_external_id
@allure.title("API-37 · Buyurtma mijozning ikkinchi shartnomasiga bog‘lanadi")
def test_api_37(smartup):
    """1–3. Kirim. 4–5. Shartnomalar va muddat. 6. Sotuv. 7. Zid ID lar."""
    run_order_contracts(smartup)


@allure.title("API-40 · Yangilangan sabab bilan bir dona qaytarish va qarzni tekshirish")
def test_api_40(smartup):
    """1–3. Kirim. 4. Sabab. 5–6. Sotuv va qaytarim. 7–9. Autentifikatsiya va filtr."""
    run_return_reason(smartup)


@allure.title("API-28 · Qadoq 8 dan 12 donaga o‘zgarganda shtrix-kodlar va sotuv")
def test_api_28(smartup):
    """1. Qadoq, kodlar va V2. 2–3. Kirim. 4. Sotuv va qoldiq."""
    run_packaging(smartup)


@allure.title("API-31 · 7 000 so‘mlik tovar va 3 000 so‘mlik xizmat sotish")
def test_api_31(smartup):
    """1–3. Kirim. 4. Xizmat. 5–6. Sotuv va summa. 7. Qoldiq."""
    run_service_sale(smartup)


@allure.title("API-35 · Yuridik mijoz zonasini o‘zgartirganda manzil va buyurtma egasi")
def test_api_35(smartup):
    """1–2. Ikki zona va yangi manzil. 3. Kirim. 4–5. Mijoz va filtr."""
    run_customer_rooms(smartup)


@allure.title("API-41 · Marshrutdan bir buyurtmani chiqarish va ikkala summani tekshirish")
def test_api_41(smartup):
    """1–3. Kirim. 4–5. Ikki buyurtma. 6–7. Tarkib va summalar."""
    run_route_orders(smartup)
