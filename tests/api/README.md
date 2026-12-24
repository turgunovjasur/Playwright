# Smartup API testlari

Mavjud QA kompaniyasida to‘liq ro‘yxat 190 ta testdan iborat.

| Papka | Vazifa | Testlar |
|---|---|---:|
| [setup](setup/test_0_setup_runner.py) | Filial, foydalanuvchi, mahsulot va boshlang‘ich qoldiqni tayyorlaydi | 25 |
| [business/test_00_runner.py](business/test_00_runner.py) | Xarid, sotuv, to‘lov, USD kursini yangilash va boshqa biznes jarayonlarini tekshiradi | 33 |
| [methods/test_00_runner.py](methods/test_00_runner.py) | 97 ta API metodini 132 ta holatda tekshiradi | 132 |

PyCharm’da kerakli `test_00_runner.py` faylini ochib **Run pytest** ni tanlang.
Bitta holatni tekshirish uchun uning raqamlangan
faylini tanlash ham mumkin. Masalan, [03 · Sotuv va ikki to‘lov](business/test_03_sale_with_two_payments.py)
yoki [52 · Buyurtmani ID bo‘yicha topish](methods/orders/test_52_order_export_by_id.py).

Biznes fayllaridagi raqamlar mavjud `API-xx` kodlariga mos. Shu sababli 25 dan keyin
28 keladi. Metod testlari 01 dan 132 gacha raqamlangan. Papka tanlansa, runner
va alohida fayldagi bir xil test bir marta bajariladi.

- [core/endpoints](core/endpoints/) ichida Smartup API so‘rovlarini yuboradigan funksiyalar bor.
  Masalan, [buyurtma eksportini](core/endpoints/orders.py) metod testi ham, sotuv ssenariysi ham chaqiradi.
- [core](core/) ichida ichki va tashqi API klientlari, sessiyalar, muhit tekshiruvi va hisobot kodi bor.
  [core/request_templates.json](core/request_templates.json) setup so‘rovlari uchun shablonlarni saqlaydi.
- [helpers](helpers/) test ma’lumotlarini tayyorlash, tekshirish, litsenziya va aksiya bilan ishlash uchun umumiy funksiyalarni saqlaydi.
  Order va Purchase ham shu funksiyalardan foydalanadi.

## Testlarni tanlash

[run_config.toml](../../run_config.toml) ichida `[setup]` orqali UI yoki API tayyorlovini,
`[api]` orqali `business` va `methods` testlarini tanlang. `./run_tests.sh` ularni
tanlangan boshqa modullar bilan ketma-ket bajaradi. QA muhiti cheklovi ikkala tayyorlovda ham saqlanadi.

Alohida `./run_tests.sh api-business` yoki `./run_tests.sh api-methods` uchun
avval API setupni bajaring. Tanlangan server va kompaniya uchun muvaffaqiyatli
setup saqlangan bo‘lsa, undan foydalanish mumkin. Biznes va metod testlari birga yoki
alohida tanlanadi. [USD kursi testi](business/test_53_currency_refresh.py) biznes runnerida oxirgi bo‘lib bajariladi.

```bash
# 25 ta tayyorlov qadami
./run_tests.sh api-setup

# Faqat 33 ta biznes ssenariysi
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/business/test_00_runner.py

# Faqat 132 ta metod testi
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/methods/test_00_runner.py

# Faqat API-53 · Markaziy bankdan USD kursini yangilash va avvalgi holatni tiklash
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/business/test_53_currency_refresh.py
```

Biznes va metodlarni bitta hisobotga yig‘ish uchun ikkala runner yo‘lini bitta
buyruqda ko‘rsating. Alohida ishga tushirilganda har biri Smartup natijalar papkasini yangilaydi.

```bash
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/business/test_00_runner.py tests/api/methods/test_00_runner.py
```

Allure’da setup alohida ko‘rinadi. Qolgan 165 ta test avvalgidek `API Business`
guruhiga kiradi. Order va Purchase uchun ishlatiladigan setup natijalari alohida saqlanadi.

## ERP litsenziyasini boshqarish

[scripts/maintenance/test_change_license.py](../../scripts/maintenance/test_change_license.py) alohida ishga tushiriladi.
Bu amal 190 ta API testiga kirmaydi. Skript tanlangan server va kompaniyaga mos
muvaffaqiyatli API setup natijasini tekshiradi va mavjud litsenziyadan foydalanadi.

| Berilgan o‘zgaruvchilar | Amal |
|---|---|
| `LICENSE_FROM_USER_ID` | Litsenziyani shu foydalanuvchidan oladi |
| `LICENSE_TO_USER_ID` | Litsenziyani shu foydalanuvchiga beradi |
| Ikkalasi | Litsenziyani bir foydalanuvchidan boshqasiga o‘tkazadi |

Kerakli IDlarni muhitda belgilang. Loyiha ildizidagi `.env` qiymatlari ustun turadi.
Skriptni loyiha ildizidan `./.venv/bin/python scripts/maintenance/test_change_license.py` orqali
ishga tushiring. Muvaffaqiyatli o‘zgarish serverda saqlanadi.

## API setup

Bazaviy test muhitini HTTP orqali tayyorlaydigan alohida suite. Testlar browser,
`page` fixture yoki UI loginni ishlatmaydi. Login cookie sessiyasi ham HTTP orqali
olinadi. Asosiy runner: `setup/test_0_setup_runner.py`.

API konfiguratsiyasi `pytest-playwright` pluginini o'chiradi: uning avtomatik
output cleanup fixture'i UI natijalari yoki API baseline'ni tozalamaydi.
Har run faqat tanlangan API Allure natijalar papkasini yangilaydi.
Pytest sozlamalarni [pytest.ini](pytest.ini) joylashgan papkagacha izlaydi.
Shu sababli `tests/conftest.py`dagi UI sozlamalari API testlariga qo‘shilmaydi.
Standart UI collection API papkasini yig'maydi.

Repo rootidan ishga tushirish:

```bash
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/setup/test_0_setup_runner.py
```

Server va kirish ma’lumotlari repo ildizidagi `.env`dan olinadi. U bo‘lmasa
`--url`, `--company-code`, `--company-password` va muhit qiymatlari ishlatiladi.
Ijro sozlamalari [run_config.toml](../../run_config.toml) ichida.
`USER_PASSWORD` majburiy. To‘liq API setup runneri PyCharm yoki CLI orqali
ishga tushirilganda avtomatik yangi kod oladi.
Har bir HTTP chaqiruvining `API request / response` ilovasida URL, headerlar,
so‘rov tanasi, javob statusi va tanasi ko‘rinadi. Test ishlatgan parol va
cookie qiymatlarini ham hisobotni ochgan kishi ko‘ra oladi.
Parol tasdiqlangach login qayta yuboriladi; browser networkdagi kabi cookie
jar saqlanadi, alohida server sessiyasi ochilmaydi.

API natijalari:

- `test-results/api/data_store.json`: API baseline va yaratilgan IDlar.
- `test-results/api/allure-results/`: har bir qadam va HTTP statuslari.
- `test-results/api/setup-runner.xml`: IDE/direct pytest ham yozadigan JUnit natija.
- `test-results/api/setup-success.json`: faqat to‘liq muvaffaqiyatli runnerdan keyin
  yoziladigan API tayyorlovi tasdig‘i. Unda baseline va JUnit fayllarining hash qiymatlari bor.
  Xatoli, to‘xtatilgan yoki qisman setup yangi tasdiq yaratmaydi; yangi default
  baseline runi boshlanganda oldingi tasdiq bekor qilinadi. Collection bunga tegmaydi.
- `--api-data-file /absolute/path/baseline.json`: alohida API baseline yo'li.

UI `test-results/data/data_store.json` fayli o'zgarmaydi. API suite UI baselinega
qaramaydi. API yaratgan data serverda qoladi. Filial, user va mahsulot
nomlari UI setupdagi `*-pw{code}` ko'rinishida bo'ladi. Qadam yiqilsa, runner
unga bevosita yoki boshqa qadam orqali bog‘liq testlarni skip qiladi va sababida
yiqilgan test nomini ko‘rsatadi. Mustaqil qadamlar davom etadi. Parallel workerlar bilan
run qilish qo'llanmaydi.

Universal rejada `setup.new_code = 0` saqlangan API Setup tasdig‘ini tekshiradi
va ma’lumot yaratish qadamlarini takrorlamaydi. Yakka qadam uchun ham `[setup]`
bo‘limida `new_code = 0` qo‘yib, oldingi API ma’lumotidan foydalanish mumkin.

```bash
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/setup/test_24_balance.py
```

Mahsulot qadamlari mavjud exact code’ni qidirib, nomini tekshirgach qayta ishlatadi; bu barcha create qadamlari uchun umumiy deduplication degani emas. Avtomatik server cleanup yo‘q.

Bevosita to‘liq API runneri yoki `setup.new_code = 1` bilan tanlangan qadam eski API ma’lumotini `baseline-backups/`ga saqlab, yangi IDlar to‘plamini boshlaydi. Alohida qadam `setup.new_code = 0` bilan faqat mos server va kompaniyani qabul qiladi.

## Aksiyalar setupdan ajratilgan — 04.11.2026

API setup `00–25` qadamlarini bajaradi. Mavjud kompaniyada `00 Company` tanlanmagani uchun 25 qadam bor.
`25–29` aksiya yaratuvchi testlar API setupdan chiqarildi.
[Beshta aksiya UI testi](../test_action/) alohida ishga tushiriladi. UI setup runneri ularni chaqirmaydi.

| Oldingi qadam | Endi qayerga tegishli? |
|---|---|
| 25 — miqdor bo‘yicha 10% chegirma | `tests/test_orders/setup_cases/quantity_discount.py`; promotions, payments va returns runnerlarida alohida tayyorlov |
| 26 — miqdor bo‘yicha bonus | Shu eski aksiyaning IDsi ishlatilmagan. Order guruhlarining mavjud `preparations/bonus.py` tayyorlovi A10→B1 aksiyasini o‘zi yaratadi |
| 27 — summa shartli chegirma | Hozir consumer biznes testi yo‘q. Kelajakdagi summa shartli aksiya flowiga tegishli; avtomatik yaratilmaydi |
| 28 — summa shartli bonus | Hozir consumer biznes testi yo‘q. Kelajakdagi summa shartli bonus flowiga tegishli; avtomatik yaratilmaydi |
| 29 — siklli bonus | Eski ID ishlatilmagan. `bonus_limit` runnerining `test_03_prepare_action` testi o‘z limitli aksiyasini yaratadi; limitsiz siklli bonus alohida kelajak qamrovi |

Beshta HTTP payload shabloni `core/request_templates.json`da saqlanadi. Shablon mavjudligi
uni setupda bajarish degani emas. Baseline uchun `action_*` IDlari majburiy emas.
Eski muvaffaqiyatli setup tasdig‘i aynan eski beshta qo‘shimcha qadam bilan
mos kelsa, baseline/JUnit hashlari o‘zgarmagan holda qabul qilinadi. Natija
fayllari qayta yozilmaydi. Boshqa noma’lum yoki qisman qadamlar to‘plami qabul qilinmaydi.

Quyidagi eski live natijalar
o‘sha paytdagi, aksiyalar ham setupda bo‘lgan versiyaga tegishli.

## API setupdan keyin Order

API runnerni IDE’dan butun fayl sifatida pytest Run qilish ham tasdiq faylini
avtomatik yozadi. So‘ng `./run_tests.sh orders` yoki `./run_tests.sh purchases` buyrug‘ini tanlang. Modul tasdiqlangan
API ma’lumotlarini o‘zi tanlaydi, qo‘lda copy qilish kerak emas. Yoki Orderning
`test_promotions_runner.py` / `test_payments_runner.py` guruh runnerini tanlang.

Bu ulanish standart `test-results/api/data_store.json` uchun. Custom
`--api-data-file` bilan run standart API baseline tasdig‘ini yaratmaydi.
Eski API runidan faqat data_store/Allure qolgan bo‘lsa, tasdiqni taxminan tiklamang:
yangi to‘liq API setup kerak (`setup.new_code = 1`). Oldingi ma’lumot o‘chirilmaydi.

## API setupdan keyin group testlar

Mavjud company rejimida API setup group testlarga kerak bo'lgan user, filial,
room, robot, klient, mahsulot, narx va ombor qoldig'ini yaratadi. ID va `code`
har run uchun yangi bo'ladi; biznes preconditionlar UI setupdagi kabi.
Visit uchun kerakli kalitlar API setupda bor. [Mijoz hisob-kitobi](../test_orders/test_payments/runners/test_client_offset_runner.py) Order modulida API setup ma’lumotlarini bevosita oladi.

Hozir group testlar `test-results/data/data_store.json`ni o'qiydi. API natijasi
avtomatik shu faylga ko'chirilmaydi. API runner to'liq muvaffaqiyatli tugagach,
aynan shu server/company va parol sozlamalari bilan baseline'ni tanlang:

```bash
mkdir -p test-results/data
cp test-results/api/data_store.json test-results/data/data_store.json
```

Bu oldingi umumiy baseline'ni almashtiradi. API run failed yoki qisman bajarilgan
bo'lsa ko'chirmang. Keyin `./run_tests.sh visit` orqali Visit modulini tanlang.
UI tayyorlovini yangidan boshlash uchun `./run_tests.sh setup` ishlatiladi.

API setup faqat tayyorlovchi UI qadamlar o'rnini bosadi. Group ichidagi UI
sahifalari ishlamayotgan bo'lsa, API baseline o'sha UI xatosini tuzatmaydi.
2026-10-19 kungi tarixiy UI tekshiruvida o‘sha paytdagi to‘rtta hisob-kitob testi va
ikkala Visit testi o‘tgan. Dastlab Report 5 passed, 1 failed; aynan shu CisLink failure UI
setup zanjirida ham takrorlandi. CisLink birinchi operatsion filialni tanlagan va
o'sha filialda `price_types` javobi bo'sh bo'lgan. Keyingi tuzatishda CisLink
`filial_name` va `price_type_name_UZB`ni umumiy baseline'dan oladigan qilindi;
API baseline bilan yakka qayta run: 1 passed, 43.91 s.
Group-only run `.env`dagi `NEW_CODE=1` bilan API baseline code'ni qayta ishlatdi.

## Qamrov

| UI setup qadam | API amali va tekshiruvi |
|---|---|
| 01–06 | Legal person, filial, room, robot, natural person va user yaratish; view orqali tekshirish |
| 07–09 | User form/report/invoice/external-system ruxsatlari, Admin rol funksiyalari, barcha formalarga ruxsat |
| 11–12 | ERP users litsenziyasini ulash; boshlang'ich parolni tasdiqlash va qayta login |
| 13–17 | UZS/USD narx turlari va room bog'lanishi, USD kursi, 4 to'lov turi, TMC to'plami |
| 18–20 | Ikki mahsulot, 7000 UZS/1 USD narxlari, client yaratish va qayta o'qish |
| 21–24 | Roomga kataloglar va `Акция` narx turini ulash, ombor, ikki boshlang'ich qoldiqni o'tkazish, har mahsulotdan 100 dona tekshirish |
| 25 | SCN-041 uchun B filiali, operatori va omborini tayyorlash hamda API `data_store.json` ichidagi `receiver` bo‘limiga yozish |

Joriy capture mavjud company uchun olingan. `00 Company` mavjud company rejimida
UI suite kabi deselect qilinadi. `COMPANY_CODE=1` uchun company create/security
requestlari hali capture qilinmagan: bu rejim aniq xato bilan to'xtaydi.

`10 Buy License` `smartup.online`da UI setup kabi skip qilinadi. Xtrade’da UI networkdan olingan xarid oqimi bajariladi: payer va shartnoma IDlari joriy serverdan topiladi, yangi `ERP users` litsenziyasi qayta o‘qib tekshiriladi. `11 Attach License` aynan shu xarid litsenziyasini tanlaydi; UI setupdagi kabi oldingi ulangan userlarni ajratib, yangi setup userni ulaydi.

## Requestlar manbasi

`core/request_templates.json` — browser networkdan olingan save payloadlari. Entity IDlari,
code, sanalar va user paroli runtime qiymatlari bilan almashtiriladi. UI-only
region katalogi bo'shatilgan; legal-person guruhlari esa joriy form modelidan
olinadi. Companyga tegishli currency, role va measure IDlari query orqali topiladi.

Dastlabki manba:
`docs/reports/local/online-regression-20261018/canonical-traces/preserved-setup-session-trace.zip`
ichidagi `trace.network`; `source_request_index` nolga asoslangan snapshot indeksi.
Bu trace runtime dependency emas. Testlar arxivga murojaat qilmaydi.

`core/client.py` umumiy `BaseAPI` transportini qayta ishlatadi va Biruni model/table
formatlarini ochadi. `core/state.py` faqat API baseline va sessiyalarini boshqaradi.
Biznes qadamlari raqamlangan leaf fayllardagi `run_*` funksiyalarida; runner
faqat ularni ketma-ket chaqiradi.

## Live tekshiruv

2026-10-19 kuni, `tests/api`ga ko'chirishdan oldin, `smartup.online` mavjud
company rejimida:

- UI setup: `28 passed, 1 skipped, 1 deselected`, 1298.17 soniya.
- API setup: `28 passed, 1 skipped, 1 deselected`, 51.89 soniya.

Bu ikki run orasida API taxminan 25 marta tezroq ishladi. UI run networkidagi
21 save request endpointi va payload kalitlari shablonlar bilan solishtirildi.
API tekshiruvlari serverdan qayta o'qilgan qiymatlar, 100 dona qoldiq,
500 000 UZS provodka va beshta aksiya shartlarini ham qamrab oladi.

`tests/api`ga ko'chirilgach, shu kuni ikki to'liq zanjir ketma-ket run qilindi
(Forms ishga tushirilmadi):

| Zanjir | Natija | Vaqt |
|---|---|---|
| UI setup → eski hisob-kitob guruhi → Visit → Report | 39 passed, 1 failed, 1 skipped, 1 deselected | 1743.43 s |
| API setup | 28 passed, 1 skipped, 1 deselected | 54.23 s |
| API baseline → eski hisob-kitob guruhi → Visit → Report | 11 passed, 1 failed | 425.38 s |

Ikkala group runidagi 12 test natijasi bir xil. Yagona failure:
`test_report_01_cislink` — `Тип цены` dropdownida tanlanadigan qiymat yo'q.
Har ikki tracedagi `cislink_template+add:price_types` javobi HTTP 200,
`{"count":0,"data":[]}`. Setupga tegishli 12 ta baseline maydoni group runidan
keyin saqlangan. Run tafsilotlari:
`docs/reports/local/setup-api-groups-20261019-1210/verification.md`.


## USD kursi

[Setup 15](setup/test_15_currency.py) bugungi USD kursini 10 000 so‘m qilib saqlaydi
va qayta o‘qiydi. [API-24](business/test_24_currency_lots.py) xarid narxlarini
tekshirish uchun amaldagi kursni o‘qiydi.

[API-53](business/test_53_currency_refresh.py) shu filialning kurslari va o‘zgarishlar
tarixini o‘qiydi. Smartup orqali Markaziy bankdan USD kursini yangilaydi. Bank
qaytargan sana bugundan oldin ham bo‘lishi mumkin. Test kursni mustaqil manba bilan
solishtirmaydi.

Test xato bilan tugasa ham avvalgi holatni tiklashga urinadi. Yangi sanaga test
qo‘shgan kurs o‘chiriladi. Avvaldan bor sanaga yozilgan kursning eski qiymati
qaytariladi. Yakunda barcha sanalar va qiymatlar qayta tekshiriladi. O‘zgarishni
test foydalanuvchisiga bog‘lab bo‘lmasa, test yozuvlarga tegmay xato beradi.
Tiklash muvaffaqiyatli o‘tsa ham yangilashdagi xato hisobotda qoladi.

Bir kompyuterda bir xil filialdan foydalanayotgan Order yoki Purchase ijrosi va API-53
bir vaqtda kurs bilan ishlamaydi. Boshqa kompyuterlarda shu filialni parallel
ishlatmang. Filialda kurslar tarixini o‘qish, yangilash, tahrirlash va o‘chirish
huquqlari kerak.
