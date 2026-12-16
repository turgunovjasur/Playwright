# Smartup Online · Tashqi API testlari rejasi

16.12.2026 · Playwright · QA filiali · Bitta Admin roli

**Joriy topshiriq** · API-01, API-02 va API-03. Qolgan to‘qqiztasi keyingi bosqichga qoldiriladi. Quyidagi jadvallar qabul mezonlarini bildiradi.

## Ish jurnali

- [x] Boshlang‘ich Git holati toza. Oldingi Order ishlari `85fc9e72` da. Yangi branch `codex/feature/smartup-api-01-03` uchun asos `origin/dev` · `a68737ed`.
- [x] Smartup Online, autotest, filial-pw378418. Setup tasdig‘i, JUnit va ma’lumotlar fayli tekshirildi.
- [x] Tashqi kirish tekshirildi. ERP o‘rni boshqa QA hisobida bo‘lganda beshta eksport HTTP 401 qaytardi. O‘rin vaqtincha sinov hisobiga o‘tkazildi. Klassik qoldiq, xarid, kirim, order va to‘lov eksportlari HTTP 200 qaytardi. V2 da anor loyihasi «Проект невидим» berdi. Shu Admin ishlatadigan SFA (trade) loyihasida V2 qoldiq va dalolatnoma HTTP 200 bilan ochildi. Asosiy ombor kodi bo‘sh. Sinov bu kodni o‘zgartirmaydi.
- [x] API-01 ni yozish, alohida ishga tushirish va natijasini qayd etish. **O‘tdi.** V2 javobidagi ombor kodi birinchi urinishda tovar qatoridan qidirilgan. Test tuzatildi. 2-urinish 62,27 soniyada o‘tdi. API va webda ombor 140988, tovar 7809569 uchun jami 100, band 0, erkin 100. Ombor 140994, tovar 7809622 uchun jami 2, band 0, erkin 2.
- [x] API-02 ni yozish, alohida ishga tushirish va natijasini qayd etish. **O‘tdi.** 4-urinish 93,58 soniya. Xarid ID 2748979, qator 105713925, tovar 7810241. Kirim 2579257 · 6 dona (30 000), 2579259 · 4 dona (20 000). Ombor 140994 da API bo‘yicha 0 → 6 → 10. Web va material hisobotida jami 10, band 0, erkin 10. Avval ikki urinishda tashqi status kodi topilmadi, bir urinishda test ichki saqlash manzilini xato ishlatdi. Vaqtinchalik kod qaytarildi. Uchta tayyorlov tovari va yetkazib beruvchisi xaridsiz qoldi.
- [x] API-03 ni yozish, alohida ishga tushirish va natijasini qayd etish. **O‘tdi.** 2-urinish 276,08 soniya. Xarid ID 2749023 (50 000), kirim 2579298 (10 dona), tovar 7810247. Buyurtma [№314308621](https://smartup.online/a2/trade/tdeal/order/order_view?deal_id=314308621) · 4 × 7 000. To‘lov 120628063 (10 000) va 120628067 (18 000). Hisob-kitoblar 121045002 va 121045052. Qarz 28 000 → 18 000 → 0. Avans 0. Yakunda web va material hisobotida jami 6, band 0, erkin 6. Birinchi urinishdagi №314306964 buyurtma ham alohida yakunlandi. To‘lovlar 120627696 va 120627703, dalolatnomada debet va kredit 28 000 so‘mdan, qoldiq 0.
- [x] Yakuniy sinovlarda JUnit va Allure bo‘yicha 3 ta test o‘tdi, 0 ta yiqildi, 0 ta tashlab ketildi. Setupning saqlangan ma’lumotlari va JUnit tasdig‘i qayta tekshirildi. ERP o‘rni 162430 dastlabki egasi user-pw983003 ga qaytarildi. Serverda aynan 23024892 hisobiga biriktirilgani tasdiqlandi. Asosiy ombor 140988, xarid statusi 11095 va kassa 102904 kodlari dastlabki bo‘sh holatida. Kassa ish zonasi va valyutalari ham tekshirildi.

### Yakuniy natijalar

Bular oxirgi kod bilan har bir testning alohida ishga tushirilgan natijalari. Yuqorida tuzatishgacha bo‘lgan urinishlar va birinchi muvaffaqiyatli natijalar ham saqlangan.

| Ssenariy | Natija | Vaqt | Dalil |
|---|---|---:|---|
| [API-01](../test-results/api/smartup-01/result.xml) | O‘tdi | 67,27 s | Ombor 140988 da 100 dona, 140994 da tanlangan tovardan 2 dona. Band 0. Ikkala karta API bilan mos. |
| [API-02](../test-results/api/smartup-02/result.xml) | O‘tdi | 106,18 s | Oxirgi qayta sinovdagi xarid 2749036, qator 105715551, tovar 7810249. Kirim 2579312 va 2579313. Jami 50 000 so‘m. Qoldiq 0 → 6 → 10. |
| [API-03](../test-results/api/smartup-03/result.xml) | O‘tdi | 276,08 s | 314308621 buyurtma. To‘lovlardan keyin qarz 28 000 → 18 000 → 0, avans 0. Omborda 6 dona qoldi. |

**Eslatmalar.** API-02 va API-03 da Smartup yuklagan Excel faylida standart uslub topilmagani haqida openpyxl ogohlantirdi. Qiymatlar o‘qildi va solishtirildi. Hujjatlar va QA katalogidagi yozuvlar tekshiruvni takrorlash uchun saqlandi. API-02 va API-03 ishga tushirilganda xarid uchun, API-03 da to‘lovlar uchun ham bo‘sh kodlar vaqtincha to‘ldirilib, keyin tiklandi. Ushbu topshiriqda to‘liq regression ishga tushirilmadi.

**Chegara.** Ish ketma-ket bajariladi. Har birida muvaffaqiyat, qayta urinish, hujjat ID lari, haqiqiy sonlar va ochiq qolgan tekshiruvlar alohida qayd etiladi. To‘liq regression, boshqa guruhlar, avtomatik yuborish va reliz bu topshiriqqa kirmaydi.

## 1. Hozirgi setup va yangi testlar qanday ishlaydi?

| Bosqich | Vazifa | Misol |
|---|---|---|
| Mavjud API setup | Smartup ichki so‘rovlari bilan sinov muhitini tayyorlaydi. | Filial, Admin, ombor, narx turi va ish zonasi tayyor. 24-qadam ikki bazaviy tovarning har birida 100 dona borligini tekshiradi. |
| Yangi tashqi API testlari | Hamkor dastur o‘rnida [rasmiy API](https://api.greenwhite.uz/#/) orqali hujjat yuboradi va natijani qayta oladi. | Xaridning 10 donasi to‘g‘ri saqlandimi? Shundan 6 dona qabul qilinsa, qoldiq aynan 6 bo‘ldimi? |
| Web orqali nazorat | Xuddi shu hujjatlarni filiali va ID bo‘yicha topib, foydalanuvchi ko‘radigan qiymatlarni solishtiradi. | «Материальный отчет», «Заказы», to‘lov kartasi va mijoz hisobidagi ma’lumotlar API bilan mosmi? |

**Asosiy qaror.** Setupdan o‘tgan muhitni qayta ishlatamiz. Yangi tekshiruvlar alohida tanlanadi. Ular uchun yana kompaniya, rol yoki litsenziya yaratish rejalashtirilmagan. SCN-029 va SCN-030 ishlashda davom etadi. Ularning raqamlari va natijalarni o‘qish usullaridan foydalanamiz. Tashqi integratsiya sinovi o‘z hujjatlarini o‘zi yaratadi.

## 2. Birinchi navbatdagi uchta ssenariy

- [x] **API-01 · Ombor qoldig‘ini o‘qish.** Bir filial, ombor va mahsulotni tanlash. Sana bo‘yicha qoldiqni, hozir sotish mumkin bo‘lgan miqdorni va web hisobotini solishtirish. Yangi setupdagi harakatsiz tovar uchun jami 100, band 0, erkin 100. Avval ishlatilgan muhitda joriy web ko‘rsatkichini olish. Unda doim 100 dona kutish xato bo‘ladi.
- [x] **API-02 · Xaridni ikki qismda qabul qilish.** 10 × 5 000 so‘mlik xaridga ombor kodini bermaslik. Xarid eksportidan hujjat va qator IDlarini olish. Shu qatorga 6 va 4 donalik ikkita yakunlangan kirim yuborish. Kirimlar 30 000 va 20 000 so‘m. Qoldiq 0 → 6 → 10. Har bir kirim kerakli xaridga bog‘langanini tekshirish.
- [x] **API-03 · Xariddan qarz yopilguncha.** Alohida yangi tovar va mijoz bilan quyidagi jadvalni boshidan oxirigacha bajarish. Oldingi ikki testni ishga tushirish talab qilinmaydi.

### API-03 uchun nazorat jadvali

Bitta ombor, bir xil filial, dona o‘lchovi va so‘m ishlatiladi. Boshlang‘ich qoldiq, qarz va avans nol. Qo‘shimcha chegirma, ustama yoki narx ustiga soliq qo‘shilmaydi.

| API orqali bajariladigan amal | Omborda jami | Band | Erkin | Mijoz qarzi |
|---|---:|---:|---:|---:|
| 10 × 5 000 so‘mlik xaridni ombor kodisiz o‘tkazish | 0 | 0 | 0 | 0 |
| Xaridga bog‘langan 10 donalik kirimni yakunlash | 10 | 0 | 10 | 0 |
| 4 × 7 000 so‘mlik buyurtmani qoralama qilish | 10 | 0 | 10 | 0 |
| «Новый» holatiga o‘tkazish | 10 | 4 | 6 | 0 |
| «В обработке» va «В ожидании» bosqichlaridan o‘tkazish | 10 | 4 | 6 | 0 |
| «Отгружен», keyin «Доставлен» holatiga o‘tkazish (4 dona yo‘lda) | 6 | 0 | 6 | 0 |
| Arxivlash | 6 | 0 | 6 | 28 000 |
| Shu buyurtmaga 10 000 so‘m to‘lov o‘tkazish | 6 | 0 | 6 | 18 000 |
| Shu buyurtmaga yana 18 000 so‘m to‘lov o‘tkazish | 6 | 0 | 6 | 0 |

Har bir statusdan so‘ng 28 000 so‘mlik buyurtma, ombor qoldig‘i, erkin miqdor va mijoz qarzi qayta o‘qildi. «Отгружен» va «Доставлен»da 4 dona yo‘lda edi. Arxivlanganda yo‘ldagi qoldiq 0 bo‘ldi va 28 000 so‘m qarz paydo bo‘ldi. To‘lovlardan keyin dalolatnoma, ikkita to‘lov kartasi va buyurtma bo‘yicha hisob-kitoblar tekshirildi.

Yakunida bitta xarid, bitta kirim, bitta buyurtma va ikki to‘lov bo‘lishi kerak. To‘lovlar summasi 28 000 so‘m. Mijoz avansi 0. Mijozning umumiy qarzi bilan birga aynan shu buyurtmaning ochiq summasi tekshiriladi.

## 3. Qo‘shimcha ssenariylar

Har bir band mustaqil bajariladi. Undagi boshlang‘ich hujjatlar shu ssenariyning o‘zida tayyorlanadi.

| Holat | ID | Sinov | O‘tish sharti |
|---|---|---|---|
| ☐ | API-04 | Ombor kodini berib, 10 × 5 000 so‘mlik xaridni avtomatik kirim bilan o‘tkazish | Qo‘shimcha kirim yuborilmaydi. Xaridga bitta kirim bog‘langan. 10 dona va 50 000 so‘m bir marta hisoblangan. |
| ☐ | API-05 | 10 donadan 4 tasini buyurtma bilan band qilish va buyurtmani bekor qilish | Jami 10 saqlanadi. Band 0 → 4 → 0, erkin 10 → 6 → 10. Qarz 0. |
| ☐ | API-06 | Bir so‘rovda ikki buyurtma yuborish. Birida tovar kodi to‘g‘ri, boshqasida mavjud bo‘lmagan kod | Faqat to‘g‘ri hujjat saqlanadi. Rad sababi va qaysi hujjatga tegishli ekani tekshiriladi. Rad etilgan buyurtma qoldiq va qarzga ta’sir qilmaydi. |
| ☐ | API-07 | «Новый» holatidagi 4 donalik buyurtmaga aynan shu statusni qayta yuborish | Muvaffaqiyatli javob. O‘sha ID saqlanadi. Band miqdor 4 bo‘lib qoladi. Qayta bron va ikkinchi hujjat yo‘q. |
| ☐ | API-08 | Bir mijozda 14 000 va 28 000 so‘mlik ikkita qarz ochish. Ikkinchisining ID si bilan 10 000 so‘m to‘lash | Birinchi qarz 14 000, ikkinchisi 18 000, jami 32 000. To‘lovning aynan ikkinchi buyurtmaga bog‘langanini webda ko‘rish. |
| ☐ | API-09 | Qoralama va bekor qilingan buyurtmaga alohida to‘lov yuborish | Har ikki urinishda tushunarli biznes xatosi. Yangi to‘lov, kassa harakati, qarz yoki avans yaratilmaydi. |
| ☐ | API-10 | 28 000 so‘mlik qarzga 10 000 so‘mni bog‘lash, keyin shu bog‘lanishni bekor qilish va yana bekor qilishga urinish | Buyurtma qarzi 18 000 → 28 000. To‘lov saqlanadi, 10 000 avansga qaytadi. Sof qarz 18 000. Takroriy bekor qilish xato qaytaradi, pul ikkinchi marta o‘zgarmaydi. |
| ☐ | API-11 | Ombor va sana filtrlarini tekshirish. Ikki omborda bir xil tovardan 7 va 3 dona. Alohida so‘rovlar bilan sana farqini 30 va 31 kun qilish | Omborlar alohida 7 va 3 qaytaradi. 30 kun farq qabul qilinadi. 31 kun farq va kelajakdagi yakuniy sana rad qilinadi. Turli kunlarning qoldiqlari qo‘shilmaydi. |
| ☐ | API-12 | Noma’lum status kodi bilan xarid, keyin boshqa mavjud xaridga yaroqsiz status bilan kirim yuborish | Har ikkisi alohida rad etiladi. Noto‘g‘ri xarid va kirim saqlanmaydi. Mavjud xarid, ombor qoldig‘i va hisobot o‘zgarmaydi. |

## 4. Qaysi rasmiy amallar kerak?

Dastlab besh yo‘nalishda 12 ta amal va mijoz hisobini mustaqil tekshirish uchun yana bitta amal tanlandi. **Jami 13 ta turli API amali**. Bir amal bir nechta ssenariyda qatnashishi mumkin.

| Yo‘nalish | Rasmiy hujjat | Asosiy ssenariylar |
|---|---|---|
| Xarid | [Import](https://api.greenwhite.uz/#/documents-warehouse/purchase-import) · [Eksport](https://api.greenwhite.uz/#/documents-warehouse/purchase-export) | 02, 03, 04, 12 |
| Kirim | [Import](https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-import) · [Eksport](https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-export) | 02, 03, 04, 12 |
| Buyurtma | [Import](https://api.greenwhite.uz/#/documents-sale/order-import) · [Eksport](https://api.greenwhite.uz/#/documents-sale/order-export) · [Status](https://api.greenwhite.uz/#/documents-sale/order-status-change) | 03, 05, 06, 07, 08, 09 |
| Mijoz to‘lovi | [Import](https://api.greenwhite.uz/#/documents-finance/payments-from-clients-import) · [Eksport](https://api.greenwhite.uz/#/documents-finance/payments-from-clients-export) · [Hisob-kitobni bekor qilish](https://api.greenwhite.uz/#/documents-finance/payments-from-clients-offsetting-cancel) | 03, 08, 09, 10 |
| Qoldiq | [Sana bo‘yicha](https://api.greenwhite.uz/#/balance/inventory-balance-export) · [Hozirgi erkin miqdor](https://api.greenwhite.uz/#/api-v2-sale/inventory-balance-export) | 01–07, 11, 12 |
| Qo‘shimcha nazorat | [Mijoz solishtirma dalolatnomasi](https://api.greenwhite.uz/#/api-v2-sale/reconciliation-act-export) | 03, 08, 10 |

Bu bosqichda to‘lov deganda mijozdan kelgan pul olinadi. Yetkazib beruvchiga to‘lov, bank ko‘chirmasi, valyuta bo‘yicha qoldiq, qaytarish, markirovka va boshqa API versiyalari keyingi qamrovga qoladi.

## 5. Playwright loyihasiga qo‘shish tartibi

### A. Muhit va ma’lumotlar

- [x] Mavjud `tests/api/setup/test_0_setup_runner.py` saqlanadi. `scripts/api_setup_bridge.py` ichidagi `validate_api_baseline` bilan setup muvaffaqiyatli tugagani va server hamda kompaniya mosligi tekshiriladi. Natijaning nusxasi bilan ishlanadi.
- [x] [Tashqi kirish](https://api.greenwhite.uz/#/guide/external-access-restriction) haqiqiy amallar bilan tekshirildi. Tashqi API orqali xarid, kirim, buyurtma va mijoz to‘lovlari eksport va import qilindi. Qoldiq, status o‘zgartirish va solishtirma dalolatnoma ishladi. Boshqa filialga umumlashtirilmaydi.
- [x] Asosiy omborning kodi bo‘sh. Kirim va jo‘natish uchun ish zonasidagi kodli ombor ishlatiladi. Xona, shtat, savdo vakili va sotuv narxi turi kodlari setup shablonidan, to‘lov turi esa filialdan olinadi. «Завершено» holatining ichki `ANOR:5` belgisi bilan import rad etilgan. Tashqi kod bo‘sh bo‘lsa, test vaqtinchalik kodni faqat xarid importi davomida qo‘yadi va qayta o‘qib tiklanishini tekshiradi.
- [x] Har bir yozuvchi ssenariyga alohida QA tovari, xaridga tegishli yetkazib beruvchi va zarur bo‘lsa yangi mijoz tayyorlanadi. Mavjud tayyorlov funksiyalarining mos qismlari qayta ishlatiladi. Umumiy 100 donalik tovarlar sotilmaydi. Bir test boshqasidan qolgan buyurtma, pul yoki qoldiqqa tayanmaydi.

### B. API va web tekshiruvi

- [x] [Alohida API testlari](../tests/api/integrations/smartup/test_smartup_runner.py) mavjud `BaseAPI` asosida [Basic Auth](https://api.greenwhite.uz/#/guide/authorization) va HTTPS bilan ishga tushadi. Aynan shu QA foydalanuvchisida `project_code=trade` ishladi. Yangi integratsiyada so‘rov va javobning to‘liq matni Allure’ga biriktirilmaydi.
- [x] Har yozuvga noyob tashqi ID beriladi. Xarid eksportidan `purchase_id` va `purchase_item_id` olinadi. Kirim shu qatorga bog‘lanadi. To‘lovga haqiqiy `deal_id` beriladi. To‘lov eksportidan `cashin_id` olinadi. Noma’lum buyurtma ID si yuborilganda pul boshqa qarzga ketishi mumkin, shuning uchun bog‘lanish alohida tekshiriladi.
- [ ] Bir nechta hujjatni bitta so‘rovda [qisman saqlash](https://api.greenwhite.uz/#/guide/partial-success-and-commit-semantics) API-06 da tekshiriladi. Hozirgi testlar bitta so‘rovga bitta hujjat yuboradi va tasdiqlar soni hamda natijani qayta tekshiradi.
- [x] Qoldiq sana, ombor va mahsulot bo‘yicha jamlanadi. Ombordagi jami miqdor uchun klassik eksportda `F` va `B` tanlanadi, yo‘ldagi miqdor `T` bilan alohida o‘qiladi. V2 orqali sotish mumkin bo‘lgan miqdor tekshiriladi. 314306964 buyurtmada jo‘natilgach filtrsiz 10, erkin 6, band 0 va yo‘lda 4 dona chiqdi. Hisoblash xatosi birinchi test variantida bo‘lgan.
- [x] Pul qiymatlari aniq hisoblanadi. Solishtirma dalolatnomada yakuniy debet va kredit alohida tekshiriladi. Buyurtmaga to‘lov bog‘langanini aniqlash uchun webdagi hisob-kitobdan foydalaniladi. Umumiy saldo noto‘g‘ri buyurtmaga tushgan to‘lovni yashirishi mumkin.
- [x] API bosqichidan webga aynan shu test yaratgan ID lar xotira orqali uzatiladi. `pytest-playwright` plagini o‘chiq qoladi. Test yakuniy solishtirish uchun yashirin Chromium oynasini bevosita Playwright orqali ochib, tekshiruv tugaganda yopadi.
- [x] Web nazoratida SCN-001, SCN-005, SCN-029 va SCN-030 dagi qoidalar, ombor qoldig‘i, buyurtma qidiruvi, hisob-kitob tarixi va material hisobotini o‘qish funksiyalari qayta ishlatildi. Web bosqichida yangi hujjat yaratilmaydi.

### C. Ishga tushirish va hisobot

- [x] `tests/api/conftest.py` Smartup testlarini valyuta integratsiyasi va setupdan ajratadi. Oddiy ishga tushirishda hisobot nomi `smartup-integration`. Ushbu tekshiruvda har bir ssenariyning Allure va JUnit natijalari alohida saqlandi.
- [ ] Taklif etilgan `smartup-api` buyrug‘i uchun `scripts/run_tests.py`da bitta ssenariy, tezkor guruh va to‘liq guruh tanlovi rejalashtiriladi. Bu buyruq hali mavjud emas.
- [ ] Reliz oldi guruhiga 12 ta ssenariyning barchasi tayyor bo‘lganda qo‘shish. Kundalik ishda faqat ta’sirlangan ssenariylar tanlanadi.
- [x] Har safar bitta test `-x` bilan tanlandi. HTTP 200 ichida biznes xatosi kelsa ham test yiqiladi. Hujjatni yaratish so‘rovi avtomatik takrorlanmaydi.
- [ ] Barcha 12 ssenariydan keyin rasmiy amallar bo‘yicha qamrov jadvalini qayta baholash. Bu uchta ssenariyda 12 xil tashqi amal ishlatiladi. To‘lovni qarzdan ajratish (13-amal) API-10 ga qoldirilgan.

## 6. Sinovlarni alohida ishga tushirish

Oldindan tasdiqlangan Smartup Online QA muhiti, Admin uchun faol ERP o‘rni va ish zonasiga biriktirilgan kodli ombor kerak. API-01 kodli omborda qoldig‘i musbat tovarni ham talab qiladi. Yangi, hali qo‘shimcha ombori bo‘lmagan filialda bu shart avtomatik bajarilmaydi. Sinovlar litsenziyani o‘zlari ko‘chirmaydi.

Loyiha ildizida kerakli bitta buyruq tanlanadi.

```bash
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/integrations/smartup/test_smartup_runner.py::test_api_01 -s -x --alluredir=test-results/api/smartup-01/allure-results --junitxml=test-results/api/smartup-01/result.xml
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/integrations/smartup/test_smartup_runner.py::test_api_02 -s -x --alluredir=test-results/api/smartup-02/allure-results --junitxml=test-results/api/smartup-02/result.xml
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/integrations/smartup/test_smartup_runner.py::test_api_03 -s -x --alluredir=test-results/api/smartup-03/allure-results --junitxml=test-results/api/smartup-03/result.xml
```

**Qayta ishga tushirish.** API-02 va API-03 yangi QA hujjatlari yaratadi. Uzilishdan keyin qayta ishga tushirishdan oldin hisobotdagi ID larni tekshirish kerak. Ombor va mijozning avvalgi testdagi qoldiqlari yangi ssenariyga o‘tmaydi.

## 7. Ketma-ketlik

1. Avval mavjud Admin bilan yozuv yaratmasdan **API-01** ni tekshirish. Bu kirish, filial, kodlar va qoldiqni o‘qish ishlashini ko‘rsatadi.
2. So‘ng **API-02** orqali xarid bilan kirim orasidagi bog‘lanishni isbotlash.
3. **API-03** orqali sotuv, to‘lov va mijoz hisobini birlashtirish.
4. Birinchi uchta ssenariy mustaqil va takroriy ishlagach, **API-04–12** ni bittadan qo‘shish.

**Chegara.** Bu bosqichda API-04–12 reja sifatida qoladi. Natijalar faqat ish jurnalida ko‘rsatilgan filial va bajarilgan qadamlarga tegishli.
