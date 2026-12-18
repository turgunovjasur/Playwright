# Smartup API · Beshta PR uchun tayyor tavsif

17.12.2026 · [Ikki testning Smartup Online natijasi](smartup-api-bosqichlar.md#qa-api40-marking)

**Beshta draft PR ochildi.** Har biri `greenwhite` reposidagi `patch` branchiga yo‘naltirilgan. GitHub’da har bir PRning commiti, fayli va tavsifi tekshirildi. Merge’ni dasturchi bajaradi.

| Tuzatish | Forkdagi branch | Commit | GitHub PR |
|---|---|---|---|
| 1. Tashriflar soni | [trade · `codex/fix/visit-aggregated-export`](https://github.com/turgunovjasur/smartup5x_trade/tree/codex/fix/visit-aggregated-export) | [`8f130fae`](https://github.com/turgunovjasur/smartup5x_trade/commit/8f130fae49c99a66c9e564cca41a307b59ab233f) | [#7184](https://github.com/greenwhite/smartup5x_trade/pull/7184) |
| 2. Yangi mijoz guruhi | [anor · `codex/fix/person-group-default`](https://github.com/turgunovjasur/smartup5x_anor/tree/codex/fix/person-group-default) | [`f7e4ea47`](https://github.com/turgunovjasur/smartup5x_anor/commit/f7e4ea47e5a4abfd35d7c559b91c294ea2767c76) | [#12410](https://github.com/greenwhite/smartup5x_anor/pull/12410) |
| 3. Shtatni kod bo‘yicha topish | [anor · `codex/fix/robot-export-code`](https://github.com/turgunovjasur/smartup5x_anor/tree/codex/fix/robot-export-code) | [`8a33547a`](https://github.com/turgunovjasur/smartup5x_anor/commit/8a33547a6bdd824d8e3cd3e35640305f0dd8ae78) | [#12411](https://github.com/greenwhite/smartup5x_anor/pull/12411) |
| 4. Yo‘q buyurtmaga markirovka biriktirish | [anor · `codex/fix/order-marking-missing-deal`](https://github.com/turgunovjasur/smartup5x_anor/tree/codex/fix/order-marking-missing-deal) | [`77c38bc6`](https://github.com/turgunovjasur/smartup5x_anor/commit/77c38bc6ac467fc9b717fc58a613705764e03467) | [#12412](https://github.com/greenwhite/smartup5x_anor/pull/12412) |
| 5. API-37 · Shartnoma ID larini solishtirish | [anor · `codex/fix/contract-external-id`](https://github.com/turgunovjasur/smartup5x_anor/tree/codex/fix/contract-external-id) | [`a3cbcec9`](https://github.com/turgunovjasur/smartup5x_anor/commit/a3cbcec990f6ed0165d352cb05a2ede16186bb08) | [#12413](https://github.com/greenwhite/smartup5x_anor/pull/12413) |

## Tekshiruv chegarasi

- [x] Har bir branchni GitHub’dan qayta o‘qidik. Har biri `patch` bilan solishtirilganda faqat bitta yangi commit va bitta o‘zgargan PL/SQL fayli bor.
- [x] Branchlar forkdagi `master`dan boshlandi. Bu GitHub Actions fayllarini ko‘chirmaslik uchun tanlandi. Joriy [anor patch](https://github.com/greenwhite/smartup5x_anor/commit/ad61e694a5f65386074dd726bda2965f85a06805) va [trade patch](https://github.com/greenwhite/smartup5x_trade/commit/bb1825268bccc1e46051563c8cd058d86a3ffacf) bilan har bir faylni mahalliy uch tomonlama solishtirishda ziddiyat chiqmadi. Natijalar bevosita shu `patch`ga qo‘llangan tuzatishlar bilan baytma-bayt teng.
- [ ] Oracle QA bazasida o‘zgargan paketlarni kompilyatsiya qilish, xatolar va yaroqsiz obyektlar yo‘qligini tekshirish. Mahalliy muhitda Oracle bazasi yo‘q.
- [ ] Tuzatishlar QA serveriga o‘rnatilgach quyidagi testlarni alohida bajarish. Bu yerda qayd etilgan Smartup javoblari tuzatishlar o‘rnatilishidan oldin olingan.

**QA muhiti.** Smartup Online · `autotest` · `filial-pw194572` · `filial_id=23041924` · Admin 23041927. So‘rovlar `https://app-api.smartup.online` manziliga ushbu profilning Basic Auth ma’lumotlari, `project_code=trade` va `Content-Type=application/json` bilan yuboriladi. Hisob ma’lumotlarini PR matniga kiritmang.

**API-40** uchun serverda o‘zgarish talab qilinmadi. [Qaytarish sababi eksportida](https://api.greenwhite.uz/#/references/return-reason-export) noma’lum kod bilan ID yuborilsa qidiruv ID orqali davom etadi. Ikkalasi ham aniqlanmasa, to‘liq ro‘yxat qaytadi. Tuzatilgan test bu holatlarni tasdiqladi.

## 1. Tashriflar soni

**PR sarlavhasi** · `fix: expose Aggregated_Export in the visit API specification`

`turgunovjasur/smartup5x_trade:codex/fix/visit-aggregated-export` → `greenwhite/smartup5x_trade:patch`

### Summary

- Tashriflar sonini so‘raganda server `HTTP 500` va `PLS-00302` qaytaradi. Marshrut `Ui_Trade158.Aggregated_Export` ni chaqiradi. Funksiya paket tanasida yozilgan, ammo ochiq funksiyalar ro‘yxatida yo‘q.
- Paket spetsifikatsiyasiga mavjud funksiyaning `Json_Object_t` qabul qiluvchi va qaytaruvchi deklaratsiyasi qo‘shildi. Hisoblash tartibi o‘zgarishsiz qoldi.
- [Ui_Trade158](https://github.com/turgunovjasur/smartup5x_trade/commit/8f130fae49c99a66c9e564cca41a307b59ab233f) · `main/oracle/ui/trade/txs/tvt/visit/visit.pks`

### Type of change

- [x] Bug fix

### Test plan

[API hujjati](https://api.greenwhite.uz/#/documents-sale/visit-aggregated-export) · `POST /b/trade/txs/tvt/visit:aggregated_export`

1. Tashrif mavjud filialni tanlang. `from` va `to` ni `DD/MM/YYYY` formatida, `filial_id` ni son sifatida yuboring. Ketma-ket ikki kunning har birini, keyin ikkala kunni bitta so‘rovda oling.
2. `visits` uchala so‘rovda teng. Har kun uchun `new_visits` yig‘indisi ikki kunlik qiymatga teng.

- [ ] `tests/api/integrations/smartup/contracts/visits/test_visit_aggregated_export.py::test_visit_aggregated_export`

**Tekshiruv holati.** Git farqi ko‘rib chiqildi. Paketning kompilyatsiyasi va tuzatishdan keyingi API sinovi kutilmoqda.

---

## 2. Yangi mijoz guruhi

**PR sarlavhasi** · `fix: initialize the required flag on new person group imports`

`turgunovjasur/smartup5x_anor:codex/fix/person-group-default` → `greenwhite/smartup5x_anor:patch`

### Summary

- Yangi guruh va ichki turini import qilganda `is_required` bo‘sh deb rad etiladi. Mavjud guruhni yangilash ishlaydi. Yangi yozuv yaratish vaqtida majburiy belgi berilmagan.
- Yangi guruhga UI bilan bir xil `Is_Required = N` qiymati berildi. Oldindan saqlangan guruhning belgisi yangilash paytida saqlanadi.
- [Ui_Anor973](https://github.com/turgunovjasur/smartup5x_anor/commit/f7e4ea47e5a4abfd35d7c559b91c294ea2767c76) · `main/oracle/ui/anor/mxsx/mr/person_group/person_group.pkb`

### Type of change

- [x] Bug fix

### Test plan

[API hujjati](https://api.greenwhite.uz/#/references/persons-group-import) · `POST /b/anor/mxsx/mr/person_group$import`

1. Yangi, band bo‘lmagan kod bilan `person_group` ichida `name`, `code`, `person_kind=L`, `state=A` va bir dona `person_group_types` yuboring. Ichki turga ham alohida kod, nom va faol holat bering. Eksport orqali guruhni o‘qing. Oldindan `Is_Required=Y` bo‘lgan QA guruhida faqat nomini yangilang.
2. Yangi guruh va turi bittadan saqlanadi. Mavjud guruh yangilanganda ID va `Y` belgisi o‘zgarmaydi. `Y` holatini alohida tekshirish kerak.

- [ ] `tests/api/integrations/smartup/contracts/partners/test_person_group_import.py::test_person_group_import`
- [ ] `tests/api/integrations/smartup/contracts/partners/test_person_group_import.py::test_person_group_import_update`

**Tekshiruv holati.** Git farqi ko‘rib chiqildi. Paketning kompilyatsiyasi va tuzatishdan keyingi API sinovi kutilmoqda.

---

## 3. Shtatni kod bo‘yicha topish

**PR sarlavhasi** · `fix: preserve text and leading zeros in robot export codes`

`turgunovjasur/smartup5x_anor:codex/fix/robot-export-code` → `greenwhite/smartup5x_anor:patch`

### Summary

- Shtatning harf va raqamli kodi bilan qidirganda `HTTP 400 · A02-24-122` qaytadi. Sana yuborilmagan bo‘lsa ham xabarda sana formati ko‘rsatiladi. Kod son sifatida o‘qilgan.
- `Get_Robot_Id` ga `code` matn sifatida uzatiladi. Boshidagi nollar saqlanadi. ID va sana bo‘yicha qidirish o‘zgarishsiz qoldi.
- [Ui_Anor1455](https://github.com/turgunovjasur/smartup5x_anor/commit/8a33547a6bdd824d8e3cd3e35640305f0dd8ae78) · `main/oracle/ui/anor/mxsx/mrf/robot/robot.pkb`

### Type of change

- [x] Bug fix

### Test plan

[API hujjati](https://api.greenwhite.uz/#/references/robot-export) · `POST /b/anor/mxsx/mrf/robot$export`

1. Faol QA shtatining kodini oling. Avval faqat `code`, keyin shu yozuvning `robot_id` qiymatini yuboring. Alohida sinovda kodlari `0012` va `12` bo‘lgan ikkita shtatni har biri bo‘yicha qidiring.
2. ID bilan va matnli kod bilan topilgan shtat bir xil. `0012` bilan `12` aralashmaydi. Sana bo‘yicha qidirish ham ishlaydi. Boshida nol bo‘lgan kodlar alohida tekshiriladi.

- [ ] `tests/api/integrations/smartup/contracts/partners/test_robot_export.py::test_robot_export`
- [ ] `tests/api/integrations/smartup/contracts/partners/test_robot_export.py::test_robot_export_by_id`
- [ ] `tests/api/integrations/smartup/contracts/partners/test_robot_export.py::test_robot_export_by_modified_date`

**Tekshiruv holati.** Git farqi ko‘rib chiqildi. Paketning kompilyatsiyasi va tuzatishdan keyingi API sinovi kutilmoqda.

---

## 4. Yo‘q buyurtmaga markirovka biriktirish

**PR sarlavhasi** · `fix: return an item error when the marking order is missing`

`turgunovjasur/smartup5x_anor:codex/fix/order-marking-missing-deal` → `greenwhite/smartup5x_anor:patch`

### Summary

- Mavjud bo‘lmagan buyurtmada `HTTP 500 · Gmap:code not found` chiqadi. Buyurtmani o‘qish paytidagi xato oldin sodir bo‘ladi. Xato javobi tuzilayotganda `code` hali yozilmagan bo‘ladi.
- So‘rovdagi `deal_id` oldindan saqlanadi. `Take` buyurtmani topmasa mahsulotlar tekshirilishidan oldin `errors` ichida tushunarli sabab qaytadi. Mavjud buyurtmaning avvalgi tekshiruvlari saqlangan.
- [Ui_Anor962](https://github.com/turgunovjasur/smartup5x_anor/commit/77c38bc6ac467fc9b717fc58a613705764e03467) · `main/oracle/ui/anor/mxsx/mdeal/order/order.pkb`

### Type of change

- [x] Bug fix

### Test plan

[API hujjati](https://api.greenwhite.uz/#/documents-sale/order-attach-marking-codes) · `POST /b/anor/mxsx/mdeal/order$import_order_marking_codes`

1. `{"deal_id":-1,"products":[{"product_unit_id":-1,"marking_codes":["QA-MISSING"]}]}` yuboring. So‘ng haqiqiy QA buyurtmasi va mavjud bo‘lmagan qator bilan qayta tekshiring.
2. Birinchi so‘rovda `HTTP 200`, bo‘sh `successes`, bitta xato va buyurtma topilmagani haqida izoh kutiladi. Taklif etilgan kod `code=-1` qaytaradi. API hujjatida buyurtma topilmaganda `code` tushib qolishi ko‘rsatilgan. Test ikkisini ham qabul qiladi. Ikkinchi so‘rovda buyurtma holati va kodlari o‘zgarmaydi.

- [ ] `tests/api/integrations/smartup/contracts/orders/test_order_attach_marking_codes.py::test_order_attach_marking_codes`
- [ ] `tests/api/integrations/smartup/contracts/orders/test_order_attach_marking_codes.py::test_order_attach_marking_codes_unknown_line`

**Tekshiruv holati.** Git farqi ko‘rib chiqildi. Paketning kompilyatsiyasi va tuzatishdan keyingi API sinovi kutilmoqda.

---

## 5. API-37 · Shartnoma ID larini solishtirish

**PR sarlavhasi** · `fix: compare imported contract external IDs as text`

`turgunovjasur/smartup5x_anor:codex/fix/contract-external-id` → `greenwhite/smartup5x_anor:patch`

### Summary

- Ikki shartnomaning ichki va tashqi ID lari aralashtirilganda harfli `external_id` uchun `HTTP 500` va matnni songa aylantirish xatosi chiqadi. Sonli qiymatda `HTTP 400 · A02-24-044` to‘g‘ri qaytgan.
- Importdagi `v_Doc_External_Id` turi `varchar2(4000)` bo‘ldi. Saqlangan va kiruvchi tashqi ID lar matn sifatida solishtiriladi. Ichki `contract_id` sonligicha qoladi.
- [Ui_Anor1127](https://github.com/turgunovjasur/smartup5x_anor/commit/a3cbcec990f6ed0165d352cb05a2ede16186bb08) · `main/oracle/ui/anor/mxsx/mkf/contract/contract.pkb`

### Type of change

- [x] Bug fix

### Test plan

[API hujjati](https://api.greenwhite.uz/#/references/contract-import) · `POST /b/anor/mxsx/mkf/contract$import`

1. Bir mijoz uchun A va B shartnomalarni yarating. B shartnomasining to‘liq ma’lumotlarini uning harfli `external_id` qiymati bilan qayta yuboring. Faqat `contract_id` ga A ning ID sini yozing. Sonli tashqi ID lar bilan ham takrorlang.
2. Ikkala holatda `HTTP 400 · A02-24-044` va xabarda ikkala ID qaytadi. Qayta eksportda hech qaysi shartnomaning muddati yoki ID si o‘zgarmaydi.

- [ ] `tests/api/integrations/smartup/test_smartup_runner.py::test_api_37`
- [ ] `tests/api/integrations/smartup/contracts/partners/test_contract_import.py::test_contract_import_numeric_conflict`

**Tekshiruv holati.** Git farqi ko‘rib chiqildi. Paketning kompilyatsiyasi va tuzatishdan keyingi API sinovi kutilmoqda.
