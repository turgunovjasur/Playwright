# Smartup Online · Tashqi API testlari rejasi

16.12.2026 · Playwright · QA filiali · Bitta Admin roli

**Keyingi reja** · [Qolgan 83 amal uchun 40 ta biznes ssenariysi va 6 bosqichli checklist](#api-83). Yangi ssenariylar hozircha faqat rejalashtirilgan.

**API-04–12 yakunlandi. 9 ta o‘tdi, 0 ta yiqildi, 0 ta tashlab ketildi.** Sakkiztasi birinchi urinishda, API-12 testdagi tekshiruv tuzatilgach ikkinchi urinishda o‘tdi. Smartup’da ushbu to‘qqiz ssenariy bo‘yicha yangi xato tasdiqlanmadi.

**Muhit** · Smartup Online, `autotest`, `filial-pw378418` (23020156), Admin (23020157). Har bir test alohida ishga tushirildi. To‘liq regression ishga tushirilmadi. API-01–03 avvalgi bosqichda o‘tgan va `784682a7` commitida saqlangan. Umumiy yordamchi funksiyalar o‘zgargach, bu uchta test qayta ishlatilmadi.

## Ish jurnali

- [x] Boshlang‘ich Git holati toza. Oldingi Order ishlari `85fc9e72` da. Yangi branch `codex/feature/smartup-api-01-03` uchun asos `origin/dev` · `a68737ed`.
- [x] Smartup Online, autotest, filial-pw378418. Setup tasdig‘i, JUnit va ma’lumotlar fayli tekshirildi.
- [x] Tashqi kirish tekshirildi. ERP o‘rni boshqa QA hisobida bo‘lganda beshta eksport HTTP 401 qaytardi. O‘rin vaqtincha sinov hisobiga o‘tkazildi. Klassik qoldiq, xarid, kirim, order va to‘lov eksportlari HTTP 200 qaytardi. V2 da anor loyihasi «Проект невидим» berdi. Shu Admin ishlatadigan SFA (trade) loyihasida V2 qoldiq va dalolatnoma HTTP 200 bilan ochildi. Asosiy ombor kodi bo‘sh. Sinov bu kodni o‘zgartirmaydi.
- [x] API-01 ni yozish, alohida ishga tushirish va natijasini qayd etish. **O‘tdi.** V2 javobidagi ombor kodi birinchi urinishda tovar qatoridan qidirilgan. Test tuzatildi. 2-urinish 62,27 soniyada o‘tdi. API va webda ombor 140988, tovar 7809569 uchun jami 100, band 0, erkin 100. Ombor 140994, tovar 7809622 uchun jami 2, band 0, erkin 2.
- [x] API-02 ni yozish, alohida ishga tushirish va natijasini qayd etish. **O‘tdi.** 4-urinish 93,58 soniya. Xarid ID 2748979, qator 105713925, tovar 7810241. Kirim 2579257 · 6 dona (30 000), 2579259 · 4 dona (20 000). Ombor 140994 da API bo‘yicha 0 → 6 → 10. Web va material hisobotida jami 10, band 0, erkin 10. Avval ikki urinishda tashqi status kodi topilmadi, bir urinishda test ichki saqlash manzilini xato ishlatdi. Vaqtinchalik kod qaytarildi. Uchta tayyorlov tovari va yetkazib beruvchisi xaridsiz qoldi.
- [x] API-03 ni yozish, alohida ishga tushirish va natijasini qayd etish. **O‘tdi.** 2-urinish 276,08 soniya. Xarid ID 2749023 (50 000), kirim 2579298 (10 dona), tovar 7810247. Buyurtma [№314308621](https://smartup.online/a2/trade/tdeal/order/order_view?deal_id=314308621) · 4 × 7 000. To‘lov 120628063 (10 000) va 120628067 (18 000). Hisob-kitoblar 121045002 va 121045052. Qarz 28 000 → 18 000 → 0. Avans 0. Yakunda web va material hisobotida jami 6, band 0, erkin 6. Birinchi urinishdagi №314306964 buyurtma ham alohida yakunlandi. To‘lovlar 120627696 va 120627703, dalolatnomada debet va kredit 28 000 so‘mdan, qoldiq 0.
- [x] API-01–03 avvalgi bosqichda o‘tdi. Setup, xarid statusi, kassa va ERP o‘rnining tiklanishi tekshirildi.

- [x] API-04–12 ketma-ket yozildi va bittadan bajarildi. JUnit va Allure bo‘yicha oxirgi 9 ta natija mos. Oxirgi urinishlarning jami davomiyligi 20 daqiqa 25 soniya.
- [x] [API-12 birinchi urinishida](../test-results/api/smartup-12/attempt-1.xml) test 82,36 soniyadan keyin to‘xtadi. Smartup kirimni to‘g‘ri rad etgan. Test `error input status` matnini tanimagani uchun endi javobdagi kirim ID si va `new_status=X` sababi birga tekshiriladi. 2579474 raqamli kirim saqlanmagani alohida tekshirildi. 2749218 xarid va 2579469 kirim bo‘yicha 3 dona qoldi. Takroriy sinov yangi tovar bilan bajarildi.
- [x] API-04–12 tugagach ombor 140988, xarid statusi 11095 va kassa 102904 kodlari dastlabki bo‘sh holatida ekanligi tekshirildi. Kassa ish zonasi va valyutalari ham mos. ERP litsenziyasi 162430 sinov hisobidan dastlabki egasi 23024892 ga qaytarildi. Setup fayllarining tasdig‘i saqlangan.

### Natijalar va dalillar

Har bir satrda tegishli bosqichdagi oxirgi alohida urinish vaqti ko‘rsatilgan. API-01–03 avvalgi, API-04–12 joriy bosqichga tegishli.

| Ssenariy | Natija | Vaqt | Dalil |
|---|---|---:|---|
| [API-01](../test-results/api/smartup-01/result.xml) | O‘tdi | 67,27 s | Ombor 140988 da 100 dona, 140994 da tanlangan tovardan 2 dona. Band 0. Ikkala karta API bilan mos. |
| [API-02](../test-results/api/smartup-02/result.xml) | O‘tdi | 106,18 s | Oxirgi qayta sinovdagi xarid 2749036, qator 105715551, tovar 7810249. Kirim 2579312 va 2579313. Jami 50 000 so‘m. Qoldiq 0 → 6 → 10. |
| [API-03](../test-results/api/smartup-03/result.xml) | O‘tdi | 276,08 s | 314308621 buyurtma. To‘lovlardan keyin qarz 28 000 → 18 000 → 0, avans 0. Omborda 6 dona qoldi. |
| [API-04](../test-results/api/smartup-04/result.xml) | O‘tdi | 70,11 s | 1-urinish. Xarid 2749121, qator 105718824. Qo‘shimcha kirim yuborilmadi. Avtomatik kirim 2579383 bir marta yaratildi. 10 dona, 50 000 so‘m. Ombor 140994, tovar 7810253. Web va material hisobotida jami 10, band 0, erkin 10. |
| [API-05](../test-results/api/smartup-05/result.xml) | O‘tdi | 133,24 s | 1-urinish. Xarid 2749130, kirim 2579392, buyurtma 314313701. Band 0 → 4 → 0, erkin 10 → 6 → 10. Har bosqichda qarz 0. Tovar 7810254 kartasi va material hisobotida 10 dona erkin. |
| [API-06](../test-results/api/smartup-06/result.xml) | O‘tdi | 84,53 s | 1-urinish. Xarid 2749140, kirim 2579402. Bir so‘rovdan faqat 314315215 buyurtma saqlandi. QA8e0f6d393192X uchun kutilgan `A02-24-003` javobida BADQA8e0f6d393192 tovari topilmagani ko‘rsatildi. Qarz 0, web va API da jami 10, band 4, erkin 6. |
| [API-07](../test-results/api/smartup-07/result.xml) | O‘tdi | 106,42 s | 1-urinish. Xarid 2749143, kirim 2579404. «Новый» ikki marta yuborildi. Mijozda yagona buyurtma 314315650 qoldi. Tovar 7810260 bo‘yicha jami 10, band 4, erkin 6. Qarz 0. |
| [API-08](../test-results/api/smartup-08/result.xml) | O‘tdi | 124,71 s | 1-urinish. Xarid 2749157, kirim 2579415. Birinchi buyurtma 314316195 qarzi 14 000 so‘m bo‘lib qoldi. №120629728 to‘lov faqat 314316212 ga bog‘landi (hisob-kitob 121048890). Ikkinchi qarz 28 000 → 18 000. Web va dalolatnomada jami qarz 32 000, avans 0. |
| [API-09](../test-results/api/smartup-09/result.xml) | O‘tdi | 182,04 s | 1-urinish. Xarid 2749173, kirim 2579421. Buyurtma 314317073 uchun qoralamada ham, bekor qilinganda ham `A03-08-027` qaytdi. Har birida rad etilgan raqam va buyurtma holati mos. To‘lov, kassa harakati, qarz va avans 0. |
| [API-10](../test-results/api/smartup-10/result.xml) | O‘tdi | 245,01 s | 1-urinish. Xarid 2749189, kirim 2579438. Buyurtma 314318823 ga to‘lov 120630473 bog‘landi. Hisob-kitob 121049520 bekor bo‘lgach qarz 18 000 → 28 000, avans 0 → 10 000. Sof qarz 18 000. Ikkinchi urinishda `A03-08-030` qaytdi. Summalar va yagona kassa kirimi 109971438 o‘zgarmadi. |
| [API-11](../test-results/api/smartup-11/result.xml) | O‘tdi | 125,97 s | 1-urinish. Xarid 2749204, tovar 7810278. Kirim 2579456 → ombor 140994 da 7 dona. Kirim 2579457 → 140995 da 3 dona. Web va material hisoboti ham mos. 16.11–16.12 farqi 30 kun, bugungi jami 10. 31 kun farq `A02-24-074`, kelajak sana `A02-24-073` bilan rad etildi. |
| [API-12](../test-results/api/smartup-12/result.xml) | O‘tdi | 153,30 s | 2-urinish. Xarid 2749229, kirim 2579481, tovar 7810282. Noma’lum xarid statusi `A02-24-088`, 7 donalik kirim `new_status=X` bilan rad etildi. Ikkala xato hujjat ham saqlanmadi. Mavjud xarid va kirim o‘zgarmadi. Oldin ham, keyin ham API, web va material hisobotida 3 dona erkin. |

**Excel ogohlantirishi.** Smartup yuklagan ayrim hisobotlarda standart uslub topilmadi. `openpyxl` o‘z uslubini qo‘lladi. Jadvaldagi haqiqiy sonlar o‘qildi va solishtirildi.

**Qamrov.** Har bir ssenariy alohida ishlatilgan. To‘liq regression, boshqa guruhlar, avtomatik yuborish va reliz bu topshiriqqa kirmaydi.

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

Har bir band mustaqil bajarildi. Har birida o‘zining boshlang‘ich hujjatlari tayyorlandi.

| Holat | ID | Sinov | O‘tish sharti |
|---|---|---|---|
| ✅ | API-04 | Ombor kodini berib, 10 × 5 000 so‘mlik xaridni avtomatik kirim bilan o‘tkazish | Qo‘shimcha kirim yuborilmaydi. Xaridga bitta kirim bog‘langan. 10 dona va 50 000 so‘m bir marta hisoblangan. |
| ✅ | API-05 | 10 donadan 4 tasini buyurtma bilan band qilish va buyurtmani bekor qilish | Jami 10 saqlanadi. Band 0 → 4 → 0, erkin 10 → 6 → 10. Qarz 0. |
| ✅ | API-06 | Bir so‘rovda ikki buyurtma yuborish. Birida tovar kodi to‘g‘ri, boshqasida mavjud bo‘lmagan kod | Faqat to‘g‘ri hujjat saqlanadi. Rad sababi va qaysi hujjatga tegishli ekani tekshiriladi. Rad etilgan buyurtma qoldiq va qarzga ta’sir qilmaydi. |
| ✅ | API-07 | «Новый» holatidagi 4 donalik buyurtmaga aynan shu statusni qayta yuborish | Muvaffaqiyatli javob. O‘sha ID saqlanadi. Band miqdor 4 bo‘lib qoladi. Qayta bron va ikkinchi hujjat yo‘q. |
| ✅ | API-08 | Bir mijozda 14 000 va 28 000 so‘mlik ikkita qarz ochish. Ikkinchisining ID si bilan 10 000 so‘m to‘lash | Birinchi qarz 14 000, ikkinchisi 18 000, jami 32 000. To‘lovning aynan ikkinchi buyurtmaga bog‘langanini webda ko‘rish. |
| ✅ | API-09 | Qoralama va bekor qilingan buyurtmaga alohida to‘lov yuborish | Har ikki urinishda tushunarli biznes xatosi. Yangi to‘lov, kassa harakati, qarz yoki avans yaratilmaydi. |
| ✅ | API-10 | 28 000 so‘mlik qarzga 10 000 so‘mni bog‘lash, keyin shu bog‘lanishni bekor qilish va yana bekor qilishga urinish | Buyurtma qarzi 18 000 → 28 000. To‘lov saqlanadi, 10 000 avansga qaytadi. Sof qarz 18 000. Takroriy bekor qilish xato qaytaradi, pul ikkinchi marta o‘zgarmaydi. |
| ✅ | API-11 | Ombor va sana filtrlarini tekshirish. Ikki omborda bir xil tovardan 7 va 3 dona. Alohida so‘rovlar bilan sana farqini 30 va 31 kun qilish | Omborlar alohida 7 va 3 qaytaradi. 30 kun farq qabul qilinadi. 31 kun farq va kelajakdagi yakuniy sana rad qilinadi. Turli kunlarning qoldiqlari qo‘shilmaydi. |
| ✅ | API-12 | Noma’lum status kodi bilan xarid, keyin boshqa mavjud xaridga yaroqsiz status bilan kirim yuborish | Har ikkisi alohida rad etiladi. Noto‘g‘ri xarid va kirim saqlanmaydi. Mavjud xarid, ombor qoldig‘i va hisobot o‘zgarmaydi. |

## 4. Qaysi API amallari tekshirildi?

**14 xil tashqi API amali** ishlatildi. Rejadagi 13 amalga qo‘shimcha ravishda API-09 va API-10 da kassa harakatlari ham eksport qilindi. Jadval Allure’dagi bajarilgan so‘rovlar asosida tuzildi. Raqamlar ssenariy ID larini bildiradi.

| Yo‘nalish | Rasmiy hujjat | Asosiy ssenariylar |
|---|---|---|
| Xarid | [Import](https://api.greenwhite.uz/#/documents-warehouse/purchase-import) · [Eksport](https://api.greenwhite.uz/#/documents-warehouse/purchase-export) | 02–12 |
| Kirim | [Import](https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-import) · [Eksport](https://api.greenwhite.uz/#/documents-warehouse/receipts-to-warehouse-export) | Import 02, 03, 05–12. Eksport 02–12. API-04 da kirim avtomatik |
| Buyurtma | [Import](https://api.greenwhite.uz/#/documents-sale/order-import) · [Eksport](https://api.greenwhite.uz/#/documents-sale/order-export) · [Status](https://api.greenwhite.uz/#/documents-sale/order-status-change) | Import va eksport 03, 05–10. Status 03, 05, 07, 09 |
| Mijoz to‘lovi | [Import](https://api.greenwhite.uz/#/documents-finance/payments-from-clients-import) · [Eksport](https://api.greenwhite.uz/#/documents-finance/payments-from-clients-export) · [Hisob-kitobni bekor qilish](https://api.greenwhite.uz/#/documents-finance/payments-from-clients-offsetting-cancel) | Import va eksport 03, 08–10. Hisob-kitobni bekor qilish 10 |
| Qoldiq | [Sana bo‘yicha](https://api.greenwhite.uz/#/balance/inventory-balance-export) · [Hozirgi erkin miqdor](https://api.greenwhite.uz/#/api-v2-sale/inventory-balance-export) | 01–12 |
| Mijoz hisobi | [Solishtirma dalolatnoma](https://api.greenwhite.uz/#/api-v2-sale/reconciliation-act-export) | 03, 05–10 |
| Kassa | [Kassa operatsiyalari eksporti](https://api.greenwhite.uz/#/documents-finance/cash-operations-export) | 09, 10 |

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
- [x] [Qisman saqlash](https://api.greenwhite.uz/#/guide/partial-success-and-commit-semantics) API-06 da tekshirildi. Ikki buyurtma uchun bitta tasdiq va bitta rad javobi keldi. Eksportda yangi mijozga tegishli bitta buyurtma bor.
- [x] Qoldiq sana, ombor va mahsulot bo‘yicha jamlanadi. Ombordagi jami miqdor uchun klassik eksportda `F` va `B` tanlanadi, yo‘ldagi miqdor `T` bilan alohida o‘qiladi. V2 orqali sotish mumkin bo‘lgan miqdor tekshiriladi. 314306964 buyurtmada jo‘natilgach filtrsiz 10, erkin 6, band 0 va yo‘lda 4 dona chiqdi. Hisoblash xatosi birinchi test variantida bo‘lgan.
- [x] Pul qiymatlari aniq hisoblanadi. Solishtirma dalolatnomada yakuniy debet va kredit alohida tekshiriladi. Buyurtmaga to‘lov bog‘langanini aniqlash uchun webdagi hisob-kitobdan foydalaniladi. Umumiy saldo noto‘g‘ri buyurtmaga tushgan to‘lovni yashirishi mumkin.
- [x] API bosqichidan webga aynan shu test yaratgan ID lar xotira orqali uzatiladi. `pytest-playwright` plagini o‘chiq qoladi. Test yakuniy solishtirish uchun yashirin Chromium oynasini bevosita Playwright orqali ochib, tekshiruv tugaganda yopadi.
- [x] Web nazoratida SCN-001, SCN-005, SCN-029 va SCN-030 dagi qoidalar, ombor qoldig‘i, buyurtma qidiruvi, hisob-kitob tarixi va material hisobotini o‘qish funksiyalari qayta ishlatildi. Web bosqichida yangi hujjat yaratilmaydi.

### C. Ishga tushirish va hisobot

- [x] `tests/api/conftest.py` Smartup testlarini valyuta integratsiyasi va setupdan ajratadi. Oddiy ishga tushirishda hisobot nomi `smartup-integration`. Ushbu tekshiruvda har bir ssenariyning Allure va JUnit natijalari alohida saqlandi.
- [ ] Taklif etilgan `smartup-api` buyrug‘i uchun `scripts/run_tests.py`da bitta ssenariy, tezkor guruh va to‘liq guruh tanlovi rejalashtiriladi. Bu buyruq hali mavjud emas.
- [ ] Reliz oldi guruhiga 12 ta ssenariyning barchasi tayyor bo‘lganda qo‘shish. Kundalik ishda faqat ta’sirlangan ssenariylar tanlanadi.
- [x] Har safar bitta test `-x` bilan tanlandi. HTTP 200 ichidagi kutilmagan biznes xatosi ham testni to‘xtatadi. Rad etilishi kerak bo‘lgan so‘rovlarda aniq sabab va hujjat yoki sana tekshiriladi. Yozish so‘rovlari avtomatik takrorlanmaydi.
- [x] Qamrov jadvali 12 ta alohida natija bo‘yicha yangilandi. API-10 da to‘lovni qarzdan ajratish va takroriy rad javobi ham tekshirildi.

## 6. Sinovlarni alohida ishga tushirish

Tasdiqlangan Smartup Online QA muhiti, Admin uchun faol ERP o‘rni va ish zonasiga biriktirilgan kodli ombor kerak. API-01 kodli omborda musbat qoldiqni, API-11 ikkita kodli omborni talab qiladi. Sinovlar litsenziyani o‘zlari ko‘chirmaydi. Vaqtincha kodlarni ishlatadigan sinovlarni bir vaqtda bitta filialda parallel ishlatmang.

Loyiha ildizida bitta ssenariyning ikki xonali raqamini tanlang. Quyidagi misol faqat API-12 ni ishlatadi. Boshqa ssenariy uchun `N` ni 01 dan 12 gacha almashtiring.

```bash
N=12
caffeinate -i ./.venv/bin/python -m pytest -c tests/api/pytest.ini \
  "tests/api/integrations/smartup/test_smartup_runner.py::test_api_${N}" -s -x \
  --alluredir="test-results/api/smartup-${N}/allure-results" \
  --junitxml="test-results/api/smartup-${N}/result.xml"
```

**Qayta ishga tushirish.** API-02–12 har safar yangi QA hujjatlari yaratadi. Uzilishdan keyin hisobotdagi ID larni tekshiring. Avvalgi hujjatlar sinov filialida qoladi. Testlar har safar alohida tovar ishlatadi. Jadvaldagi XML havolalari mahalliy natijalarga olib boradi. Qayta ishga tushirilganda aynan shu ssenariyning hisoboti yangilanadi.

## 7. Bajarilgan ishlar va qolgan integratsiya

1. API-01 bilan Admin kirishi va qoldiqni o‘qish tekshirildi.
2. API-02 bitta xaridga ikkita kirim bog‘langanini tasdiqladi.
3. API-03 sotuv, ikki to‘lov va mijoz qarzining yopilishini tasdiqladi.
4. API-04–12 qo‘shildi va bittadan ishga tushirildi. Ularni umumiy buyruq va reliz oldi guruhiga ulash alohida vazifa sifatida ochiq qoldi.

**Chegara.** Faqat yuqorida natijasi qayd etilgan ssenariylar va QA filiali tekshirilgan.

<a id="api-83"></a>

## 8. Qolgan 83 amal uchun biznes ssenariylari

**16.12.2026 · Reja.** API-13–52 bo‘yicha 40 ta ssenariy taklif qilindi. Bu bo‘limdagi barcha sinovlar hali yozilmagan va ishga tushirilmagan. Quyidagi sonlar va natijalar kelajakdagi testlar uchun qabul mezonlaridir.

**Birinchi navbatda API-13 va API-14.** Mijoz qaytargan mahsulot omborga tushib, puli hisobga yozilmay qolishi yoki hamkor savdoning ayrim qatorlarini olmasligi mumkin. Ikkala holatni hozirgi xarid, sotuv va to‘lov tayyorlovlari bilan takrorlash mumkin. Shundan so‘ng qolgan pul va ombor ssenariylarini oling.

### 8.1. Qamrov qanday hisoblandi?

- [x] [Smartup API katalogi](https://api.greenwhite.uz/#/) va uning [o‘zbekcha ma’lumotlari](https://api.greenwhite.uz/data/uz.js) bo‘yicha 97 ta alohida manzil aniqlandi.
- [x] [API-01–12 testlari](../tests/api/integrations/smartup/test_smartup_runner.py) uchun saqlangan Allure natijalaridan 14 ta turli tashqi amal ajratildi. Ichki setup, web va boshqa loyihalardagi so‘rovlar bu songa kirmaydi.
- [x] Qolgan 83 amalning har biri bitta asosiy ssenariyga biriktirildi. Masalan, mijoz qaytarimi va yetkazib beruvchiga qaytarishning manzillari boshqa-boshqa. Kassa eksporti avval tekshirilgani uchun API-17 da faqat import yangi amal hisoblanadi.

**Yetkazib beruvchiga to‘lov.** Katalogda buning uchun alohida import manzili ko‘rsatilmagan. API-16 yetkazib beruvchiga tovar qaytarishni, API-17 va API-18 pul harakatini tekshiradi. Yetkazib beruvchi qarzining aynan qaysi xaridga yopilganini SCN-032 web sinovi tekshiradi. Uni bu 83 amalga qo‘shmadik.

**Ustuvorlik.** P0 da bitta xato pulga, qarzga, jo‘natishga yoki qoldiqqa darhol ta’sir qiladi. P1 da katalog yoki bog‘lanishdagi xato bir nechta savdoga tarqaladi. P2 da tashrif va uskunaning hisoboti tekshiriladi. Maxsus sinovlar uchun muhit tayyorligi hal qiluvchi omil. Bu tartib biznes xavfi, mavjud tayyorlov va tekshirish imkoniyatiga asoslangan. Mijozlar kesimidagi foydalanish statistikasi olinmagan.

| Bosqich | Ustuvorlik | Ssenariylar | Soni | Yangi amal | Bosqich tugagandagi maqsad |
|---|---|---|---:|---:|---:|
| [1. Buyurtma, qaytarim va pul](#api-step-1) | P0 | API-13–18 | 6 | 11 | 25/97 |
| [2. Ombor, tannarx va filiallar](#api-step-2) | P0 | API-19–25 | 7 | 14 | 39/97 |
| [3. Tovar, narx va aksiya](#api-step-3) | P1 | API-26–33 | 8 | 17 | 56/97 |
| [4. Mijoz, shartnoma va yetkazish](#api-step-4) | P1 | API-34–41 | 8 | 20 | 76/97 |
| [5. Tashrif, savdo nuqtasi va uskuna](#api-step-5) | P2 | API-42–47 | 6 | 14 | 90/97 |
| [6. Maxsus sinov muhiti talab qiladigan amallar](#api-step-6) | Shartli | API-48–52 | 5 | 7 | 97/97 |
| **Jami** | | **API-13–52** | **40** | **83** | **97/97** |

Hozirgi qamrov **14/97**. Oxirgi ustun barcha oldingi bosqichlar muvaffaqiyatli tugagandagi mo‘ljal. Bir manzil ishlatilgani uning barcha parametr va chekka holatlari tekshirilganini anglatmaydi.

### 8.2. Har bosqichni bajarish tartibi

1. **Tayyorlash.** Smartup Online’dagi QA filialini, bitta Admin rolini, faol litsenziyani, tashqi kirish va tegishli modulni tekshiring. Faqat shu ssenariyga tegishli kodlar, shaxslar va hujjatlarni tayyorlang. Bir test avvalgi test qoldirgan ma’lumotga tayanmasin.
2. **Amal.** Avval boshlang‘ich sonlar va ID larni yozing. Asosiy amalni ko‘rsatilgan tashqi API orqali bajaring. Har banddagi havola rasmiy sahifani ochadi. Barcha 83 so‘rov turi `POST`. API-32 dagi aksiya eksporti va API-46 dagi uskuna arizasi statusini almashtirish uchun hujjatda `project_code=anor` berilgan. Amaldagi Admin uchun kirishni alohida tasdiqlang. API-40 eksporti uchun web sessiyasi zarur.
3. **Natija.** Har bir hujjat ID si, qatori va natijasini eksportdan qayta o‘qing. Web kartasi, ombor yoki pul hisobotidan mustaqil tasdiq oling. Faqat importi bor amallarda kartaga, faqat eksporti borlarida oldindan ma’lum yozuvga tayaning. Pulni valyuta, qoldiqni sana, ombor va partiya kesimida tekshiring.
4. **Chegara.** Noto‘g‘ri so‘rovdagi sabab va qaysi yozuv rad etilganini aniqlang. HTTP 200 bilan cheklanmang. Qisman saqlanadigan paketda har bir qatorni, yaxlit bajariladigan paketda butun natijani qayta tekshiring. V2 dagi `list` turidagi ro‘yxatlarda kichik `limit` va `next_cursor` bilan oxirgi bo‘sh sahifagacha yuring. ID lar tushib qolmasin yoki takrorlanmasin.
5. **Yakun.** Vaqtinchalik sozlama va litsenziyani xatoda ham tiklang. Javob uzilsa, yangi yozish so‘rovidan avval ID yoki yagona raqam bo‘yicha hujjatni qidiring. Natijaga sana, filial, hujjat ID si, kutilgan va olingan qiymat, Allure yoki JUnit dalilini qo‘shing. Parol, token va shaxsiy ma’lumotlarni kiritmang.

**Belgilash qoidasi.** Amal katagini tegishli so‘rov bajarilib dalili saqlangach, ssenariy katagini barcha natijalar mos kelgach belgilang. Muhit yetishmasa yoki ma’lum cheklov natijani to‘liq tekshirishga yo‘l bermasa, katak ochiq qoladi. Qaysi qadam to‘xtaganini yozing. Mustaqil bandlarni davom ettiring.

### 8.3. Mavjud ishlarni qayta ishlatish

| Qaysi sinovlar uchun | Mavjud tayanch | Yangi tekshiruv |
|---|---|---|
| API-13–18 | [Buyurtma va qaytarim](../tests/regression/test_orders/business_cases/purchase_to_return.py), [to‘lovlar](../tests/api/integrations/smartup/payments.py), SCN-029, 031, 038 | Hamkor yuborgan qaytarim, bank va kassa yozuvlari bilan webdagi mijoz hisobini solishtirish |
| API-19–25 | [Kirim](../tests/api/integrations/smartup/receipts.py), [ombor qoldig‘i](../tests/api/integrations/smartup/inventory.py), [xarid guruhlari](../tests/regression/test_purchases/groups.py), SCN-034, 039–041 | Tashqi hujjatning ikkala omborga, tannarxga va qabul qiluvchi filialga ta’siri |
| API-26–41 | [Sotuv tayyorlovi](../tests/api/integrations/smartup/sale.py), [savdo guruhlari](../tests/regression/test_orders/groups.py), SCN-012, 016, 020, 023 | Importdan keyingi karta, narx tarixi, shartnoma va tanlovlar. Webda bajarilgan bir xil sotuvni boshidan takrorlash shart emas |
| API-42–47 | [Tashrif tayyorlovi](../tests/smoke/test_groups/test_visit_grup/test_0_visit_runner.py) | Tashrif ma’lumotlarining eksportlarda to‘liqligi va seriyali uskuna tarixi |
| API-48–52 | [Tashqi API ulanishi](../tests/api/integrations/smartup/client.py) va tegishli sinov moduli | Provayderga ulanish, qaytarib bo‘lmaydigan amal yoki dublikat xavfi bo‘yicha alohida nazorat |

### 8.4. Bosqichlar va tekshirish qadamlari

<a id="api-step-1"></a>

#### 1-bosqich. Buyurtma, qaytarim va pul

**P0 · 6 ta ssenariy · 11 ta yangi amal.** Mijoz qarzi, kassaga tushgan pul yoki qaytgan tovar miqdori xato ko‘rinsa, mijozdan ortiqcha pul talab qilinishi mumkin.

**Tayyorlov.** Avval API-13 va API-14 ni oling. Mavjud sotuv va to‘lov tayyorlovidan foydalaning. Oldindan qaytarim ombori, sabab kodi va V2/V3 kirishlarini tekshiring. API-15 uchun test transporti, API-17–18 uchun esa faqat QA kassasi, bank hisobi va mos buxgalteriya sozlamalari kerak.

- [ ] **API-13 · Mijoz to‘langan buyurtmadan bir dona qaytaradi**
  - **Qadamlar.** 10 donadan 4 tasini 7 000 so‘mdan soting. Mijozdan to‘liq 28 000 so‘m to‘lov oling. Asl buyurtma ID si, partiya va mavjud sabab bilan 1 donani avval qoralama, keyin arxiv holatida qaytaring.
  - **Kutilgan natija.** Qoralamada omborda 6 dona qoladi. Arxivda 7 dona, qaytarim 7 000 so‘m, qarz 0 va avans 7 000 so‘m. Eksport va webda bitta qaytarim asl sotuvga bog‘langan.
  - **Qo‘shimcha tekshiruv.** Noma’lum sababni boshqa raqam bilan yuboring. Qoldiq va avans o‘zgarmasin. SCN-038 dagi to‘lanmagan variantda shu sozlamalar bilan buyurtma qarzi 28 000 so‘m va avans 7 000 so‘mni alohida tekshiring.
  - [ ] [Qaytarish · Import](https://api.greenwhite.uz/#/documents-sale/return-import) · `/b/anor/mxsx/mdeal/return$import`
  - [ ] [Qaytarish · Eksport](https://api.greenwhite.uz/#/documents-sale/return-export) · `/b/anor/mxsx/mdeal/return$export`

- [ ] **API-14 · Hamkor ikkita buyurtmani qatorlari bilan to‘liq oladi**
  - **Qadamlar.** Birinchi buyurtmaga 2 × 7 000 va 1 × 5 000, ikkinchisiga 1 × 7 000 kiriting. V2 da ikki ID ni bir qatordan sahifalab oling. V3 va klassik eksportda shu ID larni tekshiring.
  - **Kutilgan natija.** 2 ta buyurtma va 3 ta alohida tovar qatori bor. Hisoblangan summalar 19 000 va 7 000 so‘m. V3 summasi, statusi, mijoz va web kartasi mos.
  - **Qo‘shimcha tekshiruv.** Har bir ro‘yxat uchun alohida cursor yuriting. Faqat bitta ID bilan takrorlang. Ikkinchi buyurtma qatorlari aralashmasin.
  - [ ] [Buyurtma · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/order-list) · `/b/anor/api/v2/mdeal/order$list`
  - [ ] [Buyurtma mahsulotlari · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/order-products-list) · `/b/anor/api/v2/mdeal/order$list_products`
  - [ ] [Buyurtma v3 · Eksport](https://api.greenwhite.uz/#/api-v2-sale/order-v3-export) · `/b/trade/api/v3/tdeal/order$export`

- [ ] **API-15 · Buyurtmani qaytadan yaratmasdan yetkazish ma’lumotini yangilash**
  - **Qadamlar.** Yetkazish raqami va transporti bor buyurtmaga faqat izoh yuboring. Keyin mijozning o‘zi olib ketishini belgilang.
  - **Kutilgan natija.** Birinchi amalda raqam va transport saqlanadi, izoh o‘zgaradi. Ikkinchisida transport tozalanadi. Eksport va kartada ID, summa, band miqdor o‘zgarishsiz.
  - **Qo‘shimcha tekshiruv.** Noma’lum transport kodi bilan alohida yetkazish so‘rovini yuboring. Rad javobidan keyin avvalgi to‘g‘ri qiymatlar qolsin.
  - [ ] [Buyurtmaga ma’lumot biriktirish](https://api.greenwhite.uz/#/documents-sale/order-attach-data) · `/b/trade/txs/tdeal/order$attach_data`

- [ ] **API-16 · Yetkazib beruvchiga xaridning bir qismini qaytarish**
  - **Qadamlar.** 10 × 5 000 so‘mlik kirimdan 2 donani o‘sha yetkazib beruvchiga qaytaring. Qoralama va yakunlangan hujjatni alohida o‘qing. Asosiy variantda QQS 0.
  - **Kutilgan natija.** Omborda 10 → 8 dona. Qaytarilgan summa 10 000 so‘m. Xarid ID si va yetkazib beruvchi mos. Yakuniy eksportda 2 dona chiqim, material hisobotida 8 dona.
  - **Qo‘shimcha tekshiruv.** Qoralama eksportida hali chiqarilmagan qatorlar bo‘lmasligi mumkin. Noto‘g‘ri statusda ikkinchi chiqim bo‘lmasin. QQSli variantda bir kod javobning ikkala ro‘yxatida chiqsa, saqlangan holatni tekshiring.
  - [ ] [Yetkazib beruvchiga qaytarish · Import](https://api.greenwhite.uz/#/documents-warehouse/return-to-suppliers-import) · `/b/anor/mxsx/mkw/return$import`
  - [ ] [Yetkazib beruvchiga qaytarish · Eksport](https://api.greenwhite.uz/#/documents-warehouse/return-to-suppliers-export) · `/b/anor/mxsx/mkw/return$export`

- [ ] **API-17 · Kassaga kirim va chiqimni to‘g‘ri yozish**
  - **Qadamlar.** Boshlang‘ich balansni oling. Alohida raqamlar bilan 20 000 so‘m kirim va 6 000 so‘m chiqim o‘tkazing. Chiqimni o‘sha ID bilan 8 000 ga yangilang.
  - **Kutilgan natija.** Kassa balansi avval 14 000, keyin 12 000 so‘mga oshadi. Kassa eksporti va webda ikki operatsiya bor. Oldingi 6 000 qayta ayrilmaydi.
  - **Qo‘shimcha tekshiruv.** Nol summani rad etishi kerak. Mijozga to‘lov bog‘lamang. Nazorat uchun API-09–10 dagi kassa eksportidan foydalaning.
  - [ ] [Kassa operatsiyalari · Import](https://api.greenwhite.uz/#/documents-finance/cash-operations-import) · `/b/anor/mxsx/mkcs/cash_operation$import`

- [ ] **API-18 · Bank ko‘chirmasini qayta yuklashda pulni ikki marta hisoblamaslik**
  - **Qadamlar.** Sinov bank hisobiga yuridik kontragentdan 100 000 so‘m kirim va 30 000 so‘m chiqim yozing. Chiqimni o‘sha ID bilan 20 000 ga yangilang.
  - **Kutilgan natija.** Hisobdagi o‘zgarish +70 000 dan +80 000 so‘mga o‘tadi. Eksport va bank jurnalida ikki hujjat. Kontragent va valyuta mos.
  - **Qo‘shimcha tekshiruv.** Manfiy summani rad eting. Eksportdagi ichki hisob identifikatorlarini importga yuborilgan kodlar bilan tegishli ma’lumotnoma orqali solishtiring.
  - [ ] [Bank ko’chirmalari · Import](https://api.greenwhite.uz/#/documents-finance/bank-statements-import) · `/b/anor/mxsx/mkcs/bank_operation$import`
  - [ ] [Bank ko’chirmalari · Eksport](https://api.greenwhite.uz/#/documents-finance/bank-statements-export) · `/b/anor/mxsx/mkcs/bank_operation$export`

**Bosqichni yopish mezoni.** Buyurtma ID si, tovar, qarz, avans va pul harakati sinovdan oldin ham, keyin ham mos. Takroriy yozuvlar yo‘q. [Reja jadvaliga qaytish](#api-83)

<a id="api-step-2"></a>

#### 2-bosqich. Ombor, tannarx va filiallar

**P0 · 7 ta ssenariy · 14 ta yangi amal.** Bir martalik xato ko‘chirish yoki noto‘g‘ri sanoq keyingi sotuvda mavjud bo‘lmagan qoldiqni ko‘rsatishi mumkin.

**Tayyorlov.** Ikkita kodli QA ombori, alohida partiyalar va tasdiqlangan xarajat moddasi kerak. Valyuta variantiga ikki valyuta, filiallararo variantga B filiali kerak.

- [ ] **API-19 · Omborni kerakli ish zonasiga bog‘lash**
  - **Qadamlar.** Noyob kod bilan asosiy bo‘lmagan QA ombori yarating. Uni ikkita sinov zonasiga bog‘lang, keyin shu ID bilan faqat ikkinchi zonani yuboring.
  - **Kutilgan natija.** Eksportda bir ombor, webda faqat ikkinchi zona bog‘langan. Birinchi zonadagi savdo uchun u tanlovdan chiqadi.
  - **Qo‘shimcha tekshiruv.** ID va boshqa ombor kodini birga berib, eksportda ID ustuvorligini tekshiring. Standart omborni tahrirlamang.
  - [ ] [Ombor · Import](https://api.greenwhite.uz/#/documents-warehouse/warehouse-import) · `/b/anor/mxsx/mkw/warehouse$import`
  - [ ] [Ombor · Eksport](https://api.greenwhite.uz/#/documents-warehouse/warehouse-export) · `/b/anor/mxsx/mkw/warehouse$export`

- [ ] **API-20 · Bir filialning ikki ombori orasida 4 dona ko‘chirish**
  - **Qadamlar.** A omborda 10, B da 0 dona tayyorlang. 4 dona ko‘chirishni qoralamada saqlang, keyin o‘sha hujjatni yakunlang.
  - **Kutilgan natija.** Qoralamada 10 va 0, yakunda 6 va 4 dona. Jami 10. Harakat hujjati, partiya, ikkala ombor kartasi va eksport mos.
  - **Qo‘shimcha tekshiruv.** Nol miqdorli alohida ko‘chirish rad etilsin. Ikkala qoldiqni qayta o‘qing.
  - [ ] [Ichki ko’chirish · Import](https://api.greenwhite.uz/#/documents-warehouse/internal-movement-import) · `/b/anor/mxsx/mkw/movement$import`
  - [ ] [Ichki ko’chirish · Eksport](https://api.greenwhite.uz/#/documents-warehouse/internal-movement-export) · `/b/anor/mxsx/mkw/movement$export`

- [ ] **API-21 · Yaroqsiz tovarni hisobdan chiqarish**
  - **Qadamlar.** 10 donadan 2 tasini sabab bilan hisobdan chiqaring. O‘tkazilgan hujjatni shu ID bilan 3 donaga yangilang.
  - **Kutilgan natija.** Qoldiq 10 → 8 → 7 dona. Eksport va chiqim hisobotida aynan 3 dona. Oldingi 2 dona qayta ayrilmaydi.
  - **Qo‘shimcha tekshiruv.** Noma’lum mahsulotli yangi hujjat rad etilsin. Oldingi chiqim o‘zgarmasin.
  - [ ] [Hisobdan chiqarish · Import](https://api.greenwhite.uz/#/documents-warehouse/write-off-import) · `/b/anor/mxsx/mkw/writeoff$import`
  - [ ] [Hisobdan chiqarish · Eksport](https://api.greenwhite.uz/#/documents-warehouse/write-off-export) · `/b/anor/mxsx/mkw/writeoff$export`

- [ ] **API-22 · Inventarizatsiyada sanalgan miqdor va farqni ajratish**
  - **Qadamlar.** Uchta alohida tovarning har birida 10 donadan bo‘lsin. Birinchisida 9 dona sanang, ikkinchisiga +1 farq yuboring, uchinchisida 10 dona sanang. O‘tkazish uchun P holatini ishlating.
  - **Kutilgan natija.** Yakuniy qoldiqlar 9, 11 va 10. Eksport bo‘yicha dastlabki qoldiqqa −1, +1 va 0 farqlarni qo‘shib, web hisobotiga solishtiring.
  - **Qo‘shimcha tekshiruv.** Bir qatorda `quantity` va `balance_quantity` ni birga, keyin ikkalasini ham bermay yuboring. Ikkala xato ham qoldiqni o‘zgartirmasin.
  - [ ] [Inventarizatsiya · Import](https://api.greenwhite.uz/#/documents-warehouse/stocktaking-import) · `/b/anor/mxsx/mkw/stocktaking$import`
  - [ ] [Inventarizatsiya · Eksport](https://api.greenwhite.uz/#/documents-warehouse/stocktaking-export) · `/b/anor/mxsx/mkw/stocktaking$export`

- [ ] **API-23 · Transport xarajatini tannarxga bir marta qo‘shish**
  - **Qadamlar.** 10 × 5 000 so‘mlik bitta QA partiyasi uchun 10 000 so‘m QQSsiz xarajat tayyorlang. Miqdor bo‘yicha taqsimlab o‘tkazing. Eksportga filial kodini bering.
  - **Kutilgan natija.** Tannarxga ta’sir qiladigan sozlamada birlik 6 000, jami 60 000 so‘m. Miqdor 10. Eksport, xarajat kartasi va ombor hisoboti mos.
  - **Qo‘shimcha tekshiruv.** O‘tkazilgan hujjatning o‘sha ID sini qayta yuboring. Rad etilsin va xarajat ikkinchi marta qo‘shilmasin.
  - [ ] [Qo’shimcha xarajat · Import](https://api.greenwhite.uz/#/documents-warehouse/extra-cost-import) · `/b/anor/mxsx/mkw/extra_cost$import`
  - [ ] [Qo’shimcha xarajat · Eksport](https://api.greenwhite.uz/#/documents-warehouse/extra-cost-export) · `/b/anor/mxsx/mkw/extra_cost$export`

- [ ] **API-24 · Bir tovarning ikki valyutadagi qoldig‘ini ajratish**
  - **Qadamlar.** Bir omborda bir xil tovardan ikki partiya tayyorlang. 7 donani so‘mda, 3 donani USD da kirim qiling. Faqat bitta sana va shu omborni so‘rang.
  - **Kutilgan natija.** Kirim valyutalari bo‘yicha 7 va 3 dona. Klassik eksportda jami 10. Partiya, ishlab chiqaruvchi va bazaviy narxni kirim hamda karta bilan solishtiring.
  - **Qo‘shimcha tekshiruv.** Bitta ishlab chiqaruvchiga filtrlang. Boshqa ishlab chiqaruvchi qatori kelmasin. Turli valyutadagi pul qiymatlarini qo‘shmang.
  - [ ] [TMQ qoldig’i · Valyuta bo’yicha eksport](https://api.greenwhite.uz/#/balance/inventory-balance-export-by-currency) · `/b/anor/mxsx/mkw/balance$export_two`

- [ ] **API-25 · A filialdan B filialga 4 dona jo‘natish**
  - **Qadamlar.** SCN-041 dagi tayyorlov bilan yangi tovarni B katalogiga bog‘lang. A da 10 dona, B da 0. Qoralama yarating, status amali bilan jo‘nating va qabulni yakunlang.
  - **Kutilgan natija.** Qoralamada miqdor o‘zgarmaydi. Yakunda A da 6, B da 4, yo‘lda 0. Bitta ko‘chirish ID si har ikki filial hujjatlari va material hisobotiga mos.
  - **Qo‘shimcha tekshiruv.** Jo‘natishni status amali bilan tekshiring. Importdagi `S` ham yakunlashga olib kelishi mumkin. Alohida qoralamada bekor qilishni sinang. B uchun vaqtincha o‘tkazilgan litsenziyani har qanday yakunda A ga qaytaring.
  - [ ] [Tashkilotlararo ko’chirish · Import](https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-import) · `/b/anor/mxsx/mfm/movement$import`
  - [ ] [Tashkilotlararo ko’chirish · Eksport](https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-export) · `/b/anor/mxsx/mfm/movement$export`
  - [ ] [Tashkilotlararo ko’chirish statusini o’zgartirish](https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-status-change) · `/b/anor/mxsx/mfm/movement$change_status`

**Bosqichni yopish mezoni.** Har bir ombor kesimida dastlabki va yakuniy qoldiq, yo‘ldagi miqdor, tannarx va tegishli hisobotlar mos. [Reja jadvaliga qaytish](#api-83)

<a id="api-step-3"></a>

#### 3-bosqich. Tovar, narx va aksiya

**P1 · 8 ta ssenariy · 17 ta yangi amal.** Katalogdagi bir xato ko‘plab buyurtmalarga tarqaladi. Asosiy xavf narx o‘zgarganda eski savdo summasining ham o‘zgarishi yoki turli mahsulotlar aralashib ketishidir.

**Tayyorlov.** QA mahsuloti, o‘lchov birligi, guruh, narx turi va filial ko‘ra oladigan aksiya kerak. Rasm uchun oldindan saqlangan ikkita zararsiz sinov faylini oling.

- [ ] **API-26 · Mahsulot guruhi va turlarini yo‘qotmasdan yangilash**
  - **Qadamlar.** A va B nomli ikkita turga ega bitta guruh yarating. Shu guruh kodi bilan A nomini yangilang, B ni qayta yubormang. Mahsulotga B ni biriktiring.
  - **Kutilgan natija.** Eksportda bitta guruh va ikkita tur qoladi. V2 da guruh ID si ikkala turga mos. Mahsulot kartasida B saqlanadi.
  - **Qo‘shimcha tekshiruv.** Boshqa guruhga ham A kodini kiriting. Turlarni guruh ID si bilan ajrating. Noma’lum guruh kodi bo‘yicha keng javob kelsa, uni kerakli guruh deb qabul qilmang.
  - [ ] [Mahsulotlar guruhi · Import](https://api.greenwhite.uz/#/references/product-group-import) · `/b/anor/mxsx/mr/product_group$import`
  - [ ] [Mahsulotlar guruhi · Eksport](https://api.greenwhite.uz/#/references/product-group-export) · `/b/anor/mxsx/mr/product_group$export`
  - [ ] [Mahsulotlar guruhi · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/product-group-list) · `/b/anor/api/v2/mr/product_group$list`
  - [ ] [Mahsulot turi · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/product-type-list) · `/b/anor/api/v2/mr/product_type$list`

- [ ] **API-27 · Ishlab chiqaruvchini to‘g‘ri tashkilotga bog‘lash**
  - **Qadamlar.** Mamlakati belgilangan mavjud QA shaxsini ishlab chiqaruvchi sifatida belgilang. `person_code` bo‘yicha eksport qilib, tovar kartasida tanlang.
  - **Kutilgan natija.** Shaxs ID si o‘zgarmaydi, ikkinchi tashkilot yaratilmaydi. Eksport va tovar bir ishlab chiqaruvchiga bog‘langan.
  - **Qo‘shimcha tekshiruv.** Alohida paketga boshqa yaroqli shaxs va noma’lum kod qo‘shing. Butun so‘rov rad etilgach, yaroqli shaxsga ham belgi qo‘yilmasin.
  - [ ] [Ishlab chiqaruvchilar · Import](https://api.greenwhite.uz/#/references/producers-import) · `/b/anor/mxsx/mr/producer$import`
  - [ ] [Ishlab chiqaruvchilar · Eksport](https://api.greenwhite.uz/#/references/producers-export) · `/b/anor/mxsx/mr/producer$export`

- [ ] **API-28 · Tovar, qadoq va shtrix-kodlarni yangilash**
  - **Qadamlar.** Ikkita shtrix-kod, guruh va 8 donalik qadoq bilan tovar yarating. Barcha maydonlarni qayta yuborib, qadoqni 12 ga o‘zgartiring. Keyin faqat bitta shtrix-kod qoldiring.
  - **Kutilgan natija.** Bir xil mahsulot ID si saqlanadi. Eksportda bitta shtrix-kod, V2 da qadoq 12 va kerakli tur. Webda bir qadoq tanlanganda 12 dona chiqadi.
  - **Qo‘shimcha tekshiruv.** Faqat shu sinov tovarida ro‘yxat to‘liq almashtirilishini tekshiring. Yana bir tovarning kartasi va kodlari o‘zgarmasin.
  - [ ] [TMQ · Import](https://api.greenwhite.uz/#/references/inventory-import) · `/b/anor/mxsx/mr/inventory$import`
  - [ ] [TMQ · Eksport](https://api.greenwhite.uz/#/references/inventory-export) · `/b/anor/mxsx/mr/inventory$export`
  - [ ] [TMQ · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/inventory-list) · `/b/anor/api/v2/mr/inventory$list`

- [ ] **API-29 · Narx turini bir marta yaratish va tahrirlash**
  - **Qadamlar.** Ikkita faol QA narx turini yarating. Birining nomini o‘sha kod va barcha majburiy maydonlar bilan o‘zgartiring. Eksportni kichik sahifalarda oling.
  - **Kutilgan natija.** Har bir kod bir marta uchraydi. Yangilangan nom, valyuta va kartaga bog‘liqlik web bilan mos. `count` jami yozuvlar soni bo‘lib qoladi.
  - **Qo‘shimcha tekshiruv.** Kodsiz qator va yaroqli qatorni birga yuboring. Kodsiz qator rad etilib, ikkinchisi saqlansin.
  - [ ] [Narx turi · Import](https://api.greenwhite.uz/#/references/price-type-import) · `/b/anor/api/v2/mkr/price_type$import`
  - [ ] [Narx turi · Eksport](https://api.greenwhite.uz/#/references/price-type-export) · `/b/anor/api/v2/mkr/price_type$export`

- [ ] **API-30 · Yangi narx kelganda eski buyurtma summasini saqlash**
  - **Qadamlar.** Narxni 7 000, tavsiya narxini 8 000 qiling. Ikki donalik sotuvni arxivlang. Narxni 7 500 ga yangilang, tavsiya narxini yubormang. Yangi buyurtmada ikki dona tanlang.
  - **Kutilgan natija.** Eksportda narx 7 500, tavsiya narxi 8 000. Yangi buyurtmada 15 000, oldingi arxivda 14 000 so‘m.
  - **Qo‘shimcha tekshiruv.** Alohida QA narxida `price=null` bilan o‘chirishni tekshiring. Boshqa narx turi saqlansin. Kartali narxda karta kodi bo‘lmasa, rad sababini tekshiring.
  - [ ] [TMQ narxi · Import](https://api.greenwhite.uz/#/references/inventory-price-import) · `/b/anor/api/v2/mkf/product_price$import`
  - [ ] [TMQ narxi · Eksport](https://api.greenwhite.uz/#/references/inventory-price-export) · `/b/anor/api/v2/mkf/product_price$export`

- [ ] **API-31 · Xizmatni buyurtmaga qo‘shish**
  - **Qadamlar.** Xizmat yarating, nomini o‘sha kod bilan yangilang. Eksportdan uni toping. Bir dona 7 000 so‘mlik tovar va 3 000 so‘mlik xizmatni bitta sotuvga kiriting.
  - **Kutilgan natija.** Jami 10 000 so‘m. Ombordan faqat bir dona tovar chiqadi. Xizmat bitta va yangi nomda.
  - **Qo‘shimcha tekshiruv.** Noma’lum xizmat kodi bilan eksport bo‘sh qaytsin. Importdagi `state` maydoni holatni o‘zgartirmasligi hujjatda ko‘rsatilgan.
  - [ ] [Xizmat · Import](https://api.greenwhite.uz/#/references/service-import) · `/b/anor/mxsx/mr/service$import`
  - [ ] [Xizmat · Eksport](https://api.greenwhite.uz/#/references/service-export) · `/b/anor/mxsx/mr/service$export`

- [ ] **API-32 · Aksiya qaysi filial va sanada amal qilishini solishtirish**
  - **Qadamlar.** QA filialida 2 dona xaridga 1 sovg‘a beradigan aksiya va kelajakda boshlanadigan nazorat aksiyasini tayyorlang. Eksportni bugungi web sozlamasi bilan solishtiring.
  - **Kutilgan natija.** Bugungi faol aksiya va uning sharti eksportda bor. Kelajakdagi va nofaol aksiyalar yo‘q. Webda 1 dona uchun sovg‘a yo‘q, 2 dona uchun bitta sovg‘a.
  - **Qo‘shimcha tekshiruv.** Sahifalashda aksiya takrorlanmasin. `limit=1001` alohida rad etilsin. Boshqa aksiyadan bonus tushmasligi uchun ajratilgan tovarni ishlating.
  - [ ] [Aksiya · Eksport](https://api.greenwhite.uz/#/api-v2-sale/action-export) · `/b/anor/api/v2/mcg/action:export`

- [ ] **API-33 · Tovar kartasidagi asosiy va qo‘shimcha surat**
  - **Qadamlar.** Suratsiz mahsulotga oldindan yuklangan ikki xil faylning SHA qiymatlarini navbat bilan bog‘lang. Kartani qayta oching.
  - **Kutilgan natija.** Birinchi surat asosiy, ikkinchisi qo‘shimcha. Ikkala rasm ham faqat kerakli mahsulotda ko‘rinadi.
  - **Qo‘shimcha tekshiruv.** Kodsiz paket rad etilsin. Hujjatda bir xil SHA ni qayta yuborish asosiylik belgisini o‘zgartirishi qayd etilgan. Avtomatik qayta yubormang.
  - [ ] [Mahsulot fotosurati · Import](https://api.greenwhite.uz/#/references/product-photo-import) · `/b/anor/mxsx/mr/product_photo$import`

**Bosqichni yopish mezoni.** Yangilangan katalog tashqi eksport, V2 ro‘yxat va sotuv formasida to‘g‘ri ko‘rinadi. Oldingi savdo summasi o‘zgarmaydi. [Reja jadvaliga qaytish](#api-83)

<a id="api-step-4"></a>

#### 4-bosqich. Mijoz, shartnoma va yetkazish

**P1 · 8 ta ssenariy · 20 ta yangi amal.** Mijoz yoki shtat noto‘g‘ri bog‘lansa, buyurtma boshqa mijozga yozilishi, operatorga ko‘rinmasligi yoki marshrutdan tushib qolishi mumkin.

**Tayyorlov.** Bitta Admin, faqat test mijozlari va ish zonalari. Qaytarish sababi eksportiga shu Adminning web sessiyasi, logistika uchun ekspeditor va sinov furgoni zarur.

- [ ] **API-34 · Mijoz turini o‘z guruhiga moslash**
  - **Qadamlar.** Ikki guruhda bir xil kodli tur yarating. Birinchi guruhdagi tur nomini tahrirlang. Guruhlar eksporti, V2 guruh va tur ro‘yxatlari bilan tekshiring.
  - **Kutilgan natija.** Nom faqat tanlangan guruhda o‘zgaradi. Mijoz kartasidagi guruh va tur ID lari shu juftlik bilan mos.
  - **Qo‘shimcha tekshiruv.** Tur ro‘yxatidagi `person_group_ids` kalitiga hujjat bo‘yicha tur ID lari beriladi. Guruh va tur ID lari har xil bo‘lgan misolni tanlang.
  - [ ] [Shaxslar guruhi · Import](https://api.greenwhite.uz/#/references/persons-group-import) · `/b/anor/mxsx/mr/person_group$import`
  - [ ] [Shaxslar guruhi · Eksport](https://api.greenwhite.uz/#/references/persons-group-export) · `/b/anor/mxsx/mr/person_group$export`
  - [ ] [Shaxslar guruhi · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/person-group-list) · `/b/anor/api/v2/mr/person_group$list`
  - [ ] [Shaxs turi · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/person-type-list) · `/b/anor/api/v2/mr/person_type$list`

- [ ] **API-35 · Yuridik mijozning manzili va savdo zonasi**
  - **Qadamlar.** Sinov korxonasini A va B zonalariga ulang. To‘liq yozuvni yangi manzil bilan, faqat B zonasi va oldingi koordinatani yubormagan holda yangilang.
  - **Kutilgan natija.** Bitta mijoz ID si, yangilangan manzil, saqlangan koordinata. A bog‘lanishi olib tashlangan. Filial eksporti, V2 va buyurtma kartasidagi mijoz mos.
  - **Qo‘shimcha tekshiruv.** Noma’lum ish zonasi bilan filtrni filial sessiyasida sinang. Rad javobini tekshiring. Boshqa mijoz bog‘lanishlari o‘zgarmasin.
  - [ ] [Yuridik shaxs · Import](https://api.greenwhite.uz/#/references/legal-entity-import) · `/b/anor/mxsx/mr/legal_person$import`
  - [ ] [Yuridik shaxs · Eksport](https://api.greenwhite.uz/#/references/legal-entity-export) · `/b/anor/mxsx/mr/legal_person$export`
  - [ ] [Yuridik shaxs · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/legal-person-list) · `/b/anor/api/v2/mr/legal_person$list`

- [ ] **API-36 · Jismoniy mijozni qo‘shish va nofaol qilish**
  - **Qadamlar.** Sun’iy ma’lumotli mijozni yarating. Eksport va V2 da ID bo‘yicha toping, yangi buyurtmada tanlang. So‘ng test mijozini nofaol qiling.
  - **Kutilgan natija.** Faol holatda mijoz bir marta chiqadi. Nofaol bo‘lgach klassik eksportda yo‘q. Holatni web kartasidan tasdiqlang.
  - **Qo‘shimcha tekshiruv.** Harfli STIR bilan alohida yozuvni yuboring. Sababli rad etilsin, qo‘shimcha shaxs saqlanmasin.
  - [ ] [Jismoniy shaxslar · Import](https://api.greenwhite.uz/#/references/natural-persons-import) · `/b/anor/mxsx/mr/natural_person$import`
  - [ ] [Jismoniy shaxslar · Eksport](https://api.greenwhite.uz/#/references/natural-persons-export) · `/b/anor/mxsx/mr/natural_person$export`
  - [ ] [Jismoniy shaxs · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/natural-person-list) · `/b/anor/api/v2/mr/natural_person$list`

- [ ] **API-37 · Buyurtmani kerakli shartnomaga biriktirish**
  - **Qadamlar.** Bir mijozga turli tashqi ID bilan ikki shartnoma yarating. Ikkinchisining muddatini yangilang va shu shartnoma bilan buyurtma yarating.
  - **Kutilgan natija.** Har ikkala shartnoma o‘z ID sini saqlaydi. Eksport va buyurtmada ikkinchi shartnoma kodi, mijoz, muddat va valyuta tegishli maydonlarda mos.
  - **Qo‘shimcha tekshiruv.** Birinchisining ichki ID si va ikkinchisining tashqi ID sini bir so‘rovda yuboring. Rad etilsin, ikkala yozuv o‘zgarmasin.
  - [ ] [Shartnoma · Import](https://api.greenwhite.uz/#/references/contract-import) · `/b/anor/mxsx/mkf/contract$import`
  - [ ] [Shartnoma · Eksport](https://api.greenwhite.uz/#/references/contract-export) · `/b/anor/mxsx/mkf/contract$export`

- [ ] **API-38 · Ish zonasi yangilanganda dublikatni oldini olish**
  - **Qadamlar.** Filial sessiyasida QA zonasi yarating. Kod harflari registrini almashtirib, to‘liq yozuv bilan yangi nom yuboring.
  - **Kutilgan natija.** Eksport va webda shu filialda bitta zona, bir xil ID va yangi nom. Sinov mijozini shu zonaga biriktirish mumkin.
  - **Qo‘shimcha tekshiruv.** Noma’lum zona kodi bo‘yicha eksport bo‘sh qaytsin. Boshqa filial sozlamalariga tegmang.
  - [ ] [Ish zonalari · Import](https://api.greenwhite.uz/#/references/workspaces-import) · `/b/anor/mxsx/mrf/room$import`
  - [ ] [Ish zonalari · Eksport](https://api.greenwhite.uz/#/references/workspaces-export) · `/b/anor/mxsx/mrf/room$export`

- [ ] **API-39 · Shtat uchun kerakli zonalarni saqlash**
  - **Qadamlar.** Alohida QA shtatini A va B zonalariga bog‘lang. Keyin faqat B zonasini, avvalgi rol ro‘yxatini to‘liq yuboring. Ishlayotgan Admin shtatini tahrirlamang.
  - **Kutilgan natija.** Eksportda shu shtat ID si, B zonasi va dastlabki rollar bor. A bilan aloqa olib tashlangan. Web kartasi mos.
  - **Qo‘shimcha tekshiruv.** Turli yozuvlarga tegishli `robot_id` va `code` bilan eksport qiling. ID ustun kelishini tekshiring. Yangi kirish huquqi bermang.
  - [ ] [Shtat birligi · Import](https://api.greenwhite.uz/#/references/robot-import) · `/b/anor/mxsx/mrf/robot$import`
  - [ ] [Shtat birligi · Eksport](https://api.greenwhite.uz/#/references/robot-export) · `/b/anor/mxsx/mrf/robot$export`

- [ ] **API-40 · Qaytarish sababini yaratish va sotuvda ishlatish**
  - **Qadamlar.** Sabab yarating, shu kod bilan nomini yangilang. Eksportni ruxsatli web sessiyasi orqali oling va sinov qaytarimida uni tanlang.
  - **Kutilgan natija.** Bitta sabab ID si, yangilangan nom va qaytarimda aynan shu kod saqlanadi. Eksportning faqat sessiya bilan ishlashi alohida qayd etiladi.
  - **Qo‘shimcha tekshiruv.** Basic Auth bilan eksportga ruxsat berilmasligi kutiladi. Sessiya tayyor bo‘lmasa ijobiy tekshiruvni ochiq qoldiring. Noma’lum kodga qaytgan to‘liq ro‘yxatni moslik deb sanamang.
  - [ ] [Qaytarish sababi · Import](https://api.greenwhite.uz/#/references/return-reason-import) · `/b/anor/mxsx/mdeal/return_reason$import`
  - [ ] [Qaytarish sababi · Eksport](https://api.greenwhite.uz/#/references/return-reason-export) · `/b/anor/mxsx/mdeal/return_reason$export`

- [ ] **API-41 · Marshrutdagi buyurtmalar tarkibini almashtirish**
  - **Qadamlar.** Bir sanaga A va B buyurtmalarni bitta furgon hamda ekspeditorga biriktiring. O‘sha logistika ID si bilan faqat B ni qayta yuboring.
  - **Kutilgan natija.** Avval ikkala ID, keyin faqat B marshrutda qoladi. A buyurtma kartasi saqlanadi va marshrutdan ajraladi. Ikkala summa ham avvalgidek.
  - **Qo‘shimcha tekshiruv.** Qatorlarni `deal_id` orqali ajrating. Ichki `deals[].external_id` logistika hujjatiga tegishli. Bir buyurtma ikkinchi marta qo‘shilmasin.
  - [ ] [Logistika · Import](https://api.greenwhite.uz/#/documents-logistics/logistics-import) · `/b/trade/txs/tdeal/logistics$import`
  - [ ] [Logistika · Eksport](https://api.greenwhite.uz/#/documents-logistics/logistics-export) · `/b/trade/txs/tdeal/logistics$export`

**Bosqichni yopish mezoni.** To‘g‘ri mijoz va shartnoma buyurtmada tanlanadi. Zona, shtat va marshrut bog‘lanishlari eksport bilan mos. Ishlatilayotgan profil huquqlari o‘zgarmagan. [Reja jadvaliga qaytish](#api-83)

<a id="api-step-5"></a>

#### 5-bosqich. Tashrif, savdo nuqtasi va uskuna

**P2 · 6 ta ssenariy · 14 ta yangi amal.** Ofis hisoboti agent amalda kiritgan ma’lumotdan farq qilsa, tashriflar noto‘g‘ri sanaladi yoki uskuna boshqa mijozda ko‘rinadi.

**Tayyorlov.** Alohida QA savdo nuqtasi, reja, agent kiritgan nazorat yozuvlari va seriya raqamli uskuna kerak. Mavjud Visit tayyorlovi kerakli yozuvni bermasa, avval QA muhitida tayyorlash usulini aniqlang.

- [ ] **API-42 · Tashrif rejasi, amaldagi tashrif va jamlanma mosligi**
  - **Qadamlar.** Avval filial hisoblagichlarini oling. Bir rejalangan tashrifni yarating va yakunlang. Shu davrga yana bitta qoralama qo‘shing. Reja, tashrif va jamlanmani oling.
  - **Kutilgan natija.** Rejada mijoz, agent va sana mos. Yakunlangan tashrif bir marta hisobga olinadi, qoralama qo‘shilmaydi. Boshqa yozuvlar o‘zgarmaganida jami va davr soni 1 taga oshadi.
  - **Qo‘shimcha tekshiruv.** `visits` jami, `new_visits` esa ko‘rsatilgan davrda yaratilgan tashriflar soni. Alohida boshqa davrni so‘rang. Oddiy eksportda `dd.mm.yyyy`, jamlanmada `dd/mm/yyyy` ishlatiladi.
  - [ ] [Rejalashtirilgan tashriflar · Eksport](https://api.greenwhite.uz/#/merchandising/planned-visits-export) · `/b/trade/txs/tvt/planned_visits$export`
  - [ ] [Tashrif · Eksport](https://api.greenwhite.uz/#/documents-sale/visit-export) · `/b/trade/txs/tvt/visit$export`
  - [ ] [Tashrif · Agregatlangan eksport](https://api.greenwhite.uz/#/documents-sale/visit-aggregated-export) · `/b/trade/txs/tvt/visit:aggregated_export`

- [ ] **API-43 · Savdo nuqtasidagi displey va planogramma**
  - **Qadamlar.** Bir tashrifda ikki displey yozing. Biriga QA surati, boshqasiga yo‘qlik sababi qo‘shing. Planogrammada reja 10, amalda 8 dona kiriting.
  - **Kutilgan natija.** Bir tashrifga ikkita displey, tegishli surat va sabab to‘g‘ri bog‘langan. Planogrammada 10 va 8, farq 2. Uskuna va surat shu tashrifga tegishli.
  - **Qo‘shimcha tekshiruv.** Ikkinchi tashrif ma’lumotlari aralashmasin. Hujjatda `planogram_products` hozir bo‘sh qaytishi ko‘rsatilgan. Mahsulot satrlari bo‘yicha qamrovni ochiq qoldiring.
  - [ ] [Displeylar · Eksport](https://api.greenwhite.uz/#/merchandising/displays-export) · `/b/trade/txs/tvt/displays$export`
  - [ ] [Planogrammalar · Eksport](https://api.greenwhite.uz/#/merchandising/planograms-export) · `/b/trade/txs/tvt/planograms$export`

- [ ] **API-44 · Ikki tashrifdagi narx yorliqlarini yo‘qotmaslik**
  - **Qadamlar.** Bir tovarni ikki tashrifda 7 200 va 7 400 so‘mdan qayd eting. Har birini ID bo‘yicha, keyin ikkalasini bitta davr bilan so‘rang.
  - **Kutilgan natija.** Alohida so‘rovlarda kuzatilgan narx va tashrif ID lari mos. Katalog narxi avvalgi qiymatda qoladi. Birgalikdagi javobni ikki alohida natija bilan solishtiring.
  - **Qo‘shimcha tekshiruv.** Rasmiy hujjatda umumiy so‘rovdan avvalgi tashrif yo‘qolishi mumkinligi qayd etilgan. Takrorlansa, ikki ID bilan ma’lum cheklov sifatida belgilang. To‘liqlik tekshiruvi ochiq qoladi.
  - [ ] [Narx yorliqlari · Eksport](https://api.greenwhite.uz/#/merchandising/price-tags-export) · `/b/trade/txs/tvt/price_tags$export`

- [ ] **API-45 · Javondagi o‘z mahsulotimiz va raqib ulushini ajratish**
  - **Qadamlar.** Bir tashrifda o‘z mahsulotimizdan 6 dona, raqib mahsulotidan 4 dona kiriting. Eksportni shu tashrif va savdo nuqtasi bo‘yicha oling.
  - **Kutilgan natija.** Ikkala ro‘yxatda tegishli mahsulotlar va miqdorlar mos. Nazorat hisobida 6 / 10 = 60%. Foizni testning o‘zi hisoblaydi.
  - **Qo‘shimcha tekshiruv.** Raqib yozuvi yo‘q ikkinchi tashrifni alohida o‘qing. Oldingi 4 dona ko‘chib o‘tmasin. Jami nol bo‘lsa foiz hisoblamang.
  - [ ] [Javon ulushlari · Eksport](https://api.greenwhite.uz/#/merchandising/shelf-shares-export) · `/b/trade/txs/tvt/shelf_shares$export`

- [ ] **API-46 · Uskuna o‘rnatish talabnomasini shartnoma bilan yakunlash**
  - **Qadamlar.** Faol mijoz, zona va shtatga uskuna o‘rnatish arizasi yarating. Shartnomasiz yakunlashga urining. Keyin shartnoma raqami va boshlanish sanasini kiriting, statusni yakunlang.
  - **Kutilgan natija.** Birinchi urinishda shartnoma yetishmasligi haqida xabar va o‘zgarmagan status. Ikkinchisida shu ariza ID si bilan yakunlangan holat, mijoz va seriya raqami mos.
  - **Qo‘shimcha tekshiruv.** Yakunlangan talabnomani bevosita bekor qilish rad etilsin. Alohida yangi talabnomada bekor qilishga ruxsat borligini tekshiring.
  - [ ] [Uskuna talabnomasi · Import](https://api.greenwhite.uz/#/documents-equipment/equipment-request-import) · `/b/anor/mxsx/mqpf/equipment_request$import`
  - [ ] [Uskuna talabnomasi · Eksport](https://api.greenwhite.uz/#/documents-equipment/equipment-request-export) · `/b/anor/mxsx/mqpf/equipment_request$export`
  - [ ] [Uskuna arizasi holatini o’zgartirish](https://api.greenwhite.uz/#/documents-equipment/equipment-request-status-change) · `/b/anor/mxsx/mqpf/equipment_request$change_status`

- [ ] **API-47 · Seriya raqamli uskunani mijozlar orasida ko‘chirish**
  - **Qadamlar.** A mijozda bitta uskuna, B da shu seriya yo‘qligini tekshiring. Ko‘chirish yarating va N → F → P → C bosqichlaridan o‘tkazing.
  - **Kutilgan natija.** Har bosqichda hujjat ID si o‘sha. Demontaj va o‘rnatish arizalari mos. Yakuniy qoldiqda aynan shu seriya faqat B mijozda bir marta chiqadi.
  - **Qo‘shimcha tekshiruv.** Noma’lum qabul qiluvchi bilan ikkinchi ko‘chirish rad etilsin. Uskuna joyi o‘zgarmasin. 50 qatorlik cheklovdan oshsa, keyingi sahifalarni ham tekshiring.
  - [ ] [Uskuna ko’chirish · Import](https://api.greenwhite.uz/#/documents-equipment/equipment-movement-import) · `/b/anor/mxsx/mqpf/equipment_movement$import`
  - [ ] [Uskunalarni ko’chirish · Eksport](https://api.greenwhite.uz/#/documents-equipment/equipment-movement-export) · `/b/anor/mxsx/mqpf/equipment_movement$export`
  - [ ] [Uskunalarni ko’chirish statusini o’zgartirish](https://api.greenwhite.uz/#/documents-equipment/equipment-movement-status-change) · `/b/anor/mxsx/mqpf/equipment_movement$change_status`
  - [ ] [Uskunalar qoldig’i · Eksport](https://api.greenwhite.uz/#/documents-equipment/equipment-balance-export) · `/b/trade/txs/tvt/equipment_balance$export_data`

**Bosqichni yopish mezoni.** Har bir eksportni oldindan ma’lum tashrif yoki uskuna bilan tekshiring. Ma’lum cheklovni, yangi farqni va yetishmayotgan sinov ma’lumotini alohida yozing. [Reja jadvaliga qaytish](#api-83)

<a id="api-step-6"></a>

#### 6-bosqich. Maxsus sinov muhiti talab qiladigan amallar

**Shartli · 5 ta ssenariy · 7 ta yangi amal.** Kassa bog‘lanishi, markirovka va ish haqi yozuvlari xatoga sezgir. Ularni mos uskunasiz yoki haqiqiy hisoblarda sinash natijani ishonchsiz qiladi.

**Tayyorlov.** Har bir ssenariyning o‘z shartini tekshiring. Faqat QA provayderi, sarflash mumkin bo‘lgan kodlar, test xodimi va alohida davr ishlatiladi. Tayyor ssenariylar boshqa modulni kutmaydi.

- [ ] **API-48 · Sinov furgoniga kassani ulash va ajratish**
  - **Qadamlar.** `uz` moduli, bo‘sh QA furgoni va test provayderi identifikatorini tayyorlang. Ulang, logistika eksporti va web orqali tekshiring, so‘ng ajrating.
  - **Kutilgan natija.** Provayder ID si to‘g‘ri ichki kassaga mos keladi. Ulanish faqat tanlangan furgonda ko‘rinadi. Ajratilgach, dastlabki bo‘sh holat qaytadi.
  - **Qo‘shimcha tekshiruv.** To‘g‘ri va noto‘g‘ri bog‘lanishni bir paketda yuboring. Xato bo‘lsa butun paket bekor bo‘lsin. Sinov tugaganda furgon holatini qayta o‘qing.
  - [ ] [Logistika · kassani biriktirish](https://api.greenwhite.uz/#/documents-logistics/logistics-attach-cash-register) · `/b/trade/txs/tdeal/logistics$attach_cash_register`
  - [ ] [Logistika · kassani ajratish](https://api.greenwhite.uz/#/documents-logistics/logistics-detach-cash-register) · `/b/trade/txs/tdeal/logistics$detach_cash_register`

- [ ] **API-49 · Ikkita mahsulotga ikkita markirovka kodini bog‘lash**
  - **Qadamlar.** Buyurtmaga biriktirish usuli `O` bo‘lgan, erkin skanerlash o‘chirilgan tovarda 2 dona tayyorlang. Avval bitta, so‘ng ikkita mos QA kodi yuboring.
  - **Kutilgan natija.** Birinchi urinishda qisman bog‘lanish yo‘q. Ikkinchisida eksport shu buyurtma qatoriga tegishli ikkita alohida kodni qaytaradi. Arxivdan keyin ham tarix mos.
  - **Qo‘shimcha tekshiruv.** Boshqa tovarning kodini bitta to‘g‘ri kod bilan aralashtiring. Butun so‘rov rad etilsin. To‘liq kodlarni hisobotda yashiring.
  - [ ] [Buyurtmaga markirovka kodlarini biriktirish](https://api.greenwhite.uz/#/documents-sale/order-attach-marking-codes) · `/b/anor/mxsx/mdeal/order$import_order_marking_codes`
  - [ ] [Markirovka kodi · Eksport](https://api.greenwhite.uz/#/documents-sale/marking-code-export) · `/b/anor/mxsx/mdeal/marking_code$export`

- [ ] **API-50 · Guruh markirovkasini ajratish**
  - **Qadamlar.** Faqat shu sinovga ajratilgan, boshqa buyurtmada ishlatilmaydigan QA guruh kodi va mos omborni tayyorlang. Alohida noma’lum kodni, so‘ng yaroqli guruhni yuboring.
  - **Kutilgan natija.** Noma’lum kod bo‘yicha harakat yo‘q. Yaroqli guruh arxivlanadi, jurnalda amal bir marta o‘tadi. Natijani markirovka tarixidan o‘qing.
  - **Qo‘shimcha tekshiruv.** Amal avtomatik o‘tkaziladi. Aloqa uzilsa avval jurnalni tekshiring. Sarflangan kodni keyingi sinovda ishlatmang.
  - [ ] [Markirovkani dezagregatsiya qilish](https://api.greenwhite.uz/#/documents-warehouse/marking-disaggregation) · `/b/anor/mxsx/mkw/marking_disaggregation$disaggregate`

- [ ] **API-51 · Ishlab chiqarish boshlang‘ich qoldig‘i qoralamasini tahrirlash**
  - **Qadamlar.** QA ishlab chiqarish moduli, ombor va valyutaning ichki ID lari bilan qoralama yarating. Javobdagi `balance_id` orqali alohida sinov kodlari ro‘yxatini yangilang.
  - **Kutilgan natija.** Webda bitta qoralama, o‘sha ID va yangilangan ro‘yxat. Markirovka tekshiruvi qayta boshlanadi. O‘tkazilgan ombor qoldig‘i o‘zgarmaydi.
  - **Qo‘shimcha tekshiruv.** `markings` kalitisiz alohida so‘rov rad etilsin. Ikkinchi qoralama yaratilmasin. O‘tkazilgan hujjatga tegmang.
  - [ ] [Ishlab chiqarishning boshlang’ich qoldig’i · Import](https://api.greenwhite.uz/#/documents-manufacturing/init-manufacture-balance-import) · `/b/anor/mxsx/mfg/init_manufacture_balance$import`

- [ ] **API-52 · Ish haqi vedomostini kerakli oyga bir marta yozish**
  - **Qadamlar.** Faqat sinov bo‘limi va faol sun’iy xodimni oling. Operatsiya turi, hisoblash stavkalari va yaxlitlash qoidalarini yozib oling. Oy o‘rtasidagi sana bilan bitta vedomost yuboring.
  - **Kutilgan natija.** Webda bir oylik hujjat, davr oyning birinchi kuni, to‘g‘ri xodim va boshlang‘ich summa. Hisoblangan ushlanmalar va sof summani oldindan hisoblangan QA qiymatlari bilan solishtiring.
  - **Qo‘shimcha tekshiruv.** Noma’lum test xodimi uchun boshqa vedomost rad etilsin. Yaratish amali dublikatni to‘smaydi. Javob uzilsa qayta yubormasdan hujjat raqamini tekshiring.
  - [ ] [Ish haqi vedomosti · Import](https://api.greenwhite.uz/#/documents-payroll/payroll-book-import) · `/b/anor/mxsx/mpr/book$import`

**Bosqichni yopish mezoni.** Tashqi xizmatga ta’sir, o‘zgargan yozuvlar va tiklash natijasi qayd etilgan. Muhit yetishmasa, tegishli amal bajarilmagan deb qoladi. [Reja jadvaliga qaytish](#api-83)

### 8.5. Ishga tushirish va natijani belgilash rejasi

- [ ] Dastlab bitta yangi ssenariyni alohida ishga tushirish. Xato bo‘lsa, to‘xtagan qadamni, aynan qaysi yozuv saqlanganini va sababni aniqlash.
- [ ] Umumiy yordamchi funksiya o‘zgarsa, faqat undan foydalanadigan eski va yangi ssenariylarni tanlash. Masalan, qaytarimdagi hisob-kitob o‘zgarsa API-03, API-08, API-10 va API-13 ni ko‘rib chiqish.
- [ ] Bosqich tugaganda o‘sha bosqich natijalarini va amalda chaqirilgan manzillarni qayta sanash. Bir amal boshqa ssenariyda yordamchi sifatida ishlatilsa, qamrovga ikkinchi marta qo‘shmaslik.
- [ ] Tezkor sinov uchun avval API-13, API-14, API-20 va API-30 davomiyligini o‘lchash. Faqat mos o‘zgarishlarda kerakli bandni tanlash. Ikki soatlik to‘liq regressionni oddiy o‘zgarishlarga bog‘lamaslik.
- [ ] Reliz oldi guruhini shakllantirishdan avval ma’lumotlari mustaqil, qayta ishlashi tasdiqlangan ssenariylarni ajratish. Maxsus muhit talab qiladigan ishlarni alohida rejalashtirish.

**Natijani yozish uchun namuna**

| Ssenariy | Sana va filial | Holat | Hujjat ID si | Kutilgan va olingan natija | Dalil yoki ochiq sabab |
|---|---|---|---|---|---|
| API-13 | — | Rejada | — | Qaytarimdan keyin 7 dona va 7 000 so‘m avans. Amaldagi qiymat hali olinmagan. | — |

**Hozirgi holat.** 83 ta amal rejalashtirilgan. 40 ta yangi ssenariydan 0 tasi yozilgan. 1–7-bo‘limlardagi API-01–12 natijalari avvalgi ishga tegishli.
