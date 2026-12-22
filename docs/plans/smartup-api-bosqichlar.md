# Smartup Online · API sinovlari va keyingi ishlar

> Eski sinovlardan saqlanmagan natijalarning dastlabki fayl yo‘llari matn shaklida berilgan.

17.12.2026 · Toshkent vaqti · `autotest` kompaniyasi · [API bo‘yicha asosiy reja](smartup-api-biznes-reja.md)

## 17-dekabr · Yangi Allure hisoboti bilan qayta sinov

**150/150 birinchi urinishda o‘tdi.** Smartup Online · `filial-pw194572` · 15:55–16:42 · 46 daqiqa 44 soniya. 0 ta xato, 0 ta skip, 0 ta qayta urinish. Faqat 150 ta faol test (`test-results/local/smartup-allure.dKCJI22X/active.txt`) bajarildi. Avval ajratilgan 14 ta holat, UI va to‘liq regressiya ishga tushirilmadi.

| API Business ichidagi bo‘lim | O‘tdi |
|---|---:|
| 11 ta moduldagi ijobiy holatlar (POS) | 89 |
| Noto‘g‘ri ma’lumot yoki noma’lum yozuv bilan tekshiruvlar (NEG) | 31 |
| Biznes jarayonlari | 30 |

- [x] Metod testlariga qisqa nom, modul, metod va hujjat havolasi qo‘shildi. Biznes jarayonlarida avvalgi API raqamlari saqlandi.
- [x] 150 ta natijada «Kutilgan / Haqiqiy» jadvali tekshirildi. Tashqi API uchun 1 122 ta so‘rov va shuncha javob saqlandi. 7 ta HTTP 400 test shartiga mos keldi. HTTP 429 kuzatilmadi.
- [x] [API-03](../../tests/api/business/test_03_sale_with_two_payments.py) · №314702134 buyurtmada 28 000 so‘m qarz 10 000 va 18 000 so‘mlik to‘lovlar bilan yopildi. [API-30](../../tests/api/business/test_30_price_history.py) · №314707943 va №314707989 summalari 14 000 va 15 000 so‘m, tavsiya narxi 8 000 so‘m. Bu safar ikkala test birinchi urinishda o‘tdi.
- [x] Bir martalik tayyorlov kirimida jami miqdor valyuta bo‘yicha eksportdan, erkin miqdor V2 dan olindi. API-02 va klassik eksportning o‘z tekshiruvlari saqlandi. Oxirgi `balance$export` javobida kunlik 500 so‘rovdan 43 tasi qolgan edi.
- [x] API-25 davomida litsenziya B dan A ga qaytdi. Sinov oxirida dastlabki QA egasiga qaytarilgani yangi sessiyada tasdiqlandi (`test-results/local/smartup-allure.dKCJI22X/events.log`).

Allure HTML (`test-results/local/smartup-allure.dKCJI22X/Smartup-API-150.html`) · CSV (`test-results/local/smartup-allure.dKCJI22X/Smartup-API-150.csv`) · JUnit (`test-results/local/smartup-allure.dKCJI22X/run/result.xml`) · Pytest jurnali (`test-results/local/smartup-allure.dKCJI22X/run/pytest.log`)

## 17-dekabr · Dastlabki 150 ta faol API testi

**150/150 o‘tdi.** `filial-pw194572` · 14:47–15:36. Birinchi urinishda 149 ta test o‘tdi. API-30 ni tuzatib, faqat shu testni qayta ishga tushirdik. HTTP 429 kuzatilmadi. UI va to‘liq regressiya ishga tushirilmadi.

| Tekshiruv | Jami | Birinchi urinishda o‘tdi | Yakunda o‘tdi |
|---|---:|---:|---:|
| API metodlari | 120 | 120 | 120 |
| Biznes ssenariylari | 30 | 29 | 30 |
| **Jami** | **150** | **149** | **150** |

- [x] Birinchi sinov (`test-results/local/smartup-active.5fRxJbYr/run/result.xml`) 47 daqiqa 20 soniya davom etdi. API-30 ning 4-qadamida 7812284-tovar uchun sotuv narxi allaqachon 7 000 so‘m edi. Test shu qiymatni ko‘rib, hali bo‘sh kelgan tavsiya narxini songa aylantirishda to‘xtadi. Tovarni qayta yozmasdan yana o‘qiganda tavsiya narxi 8 000 so‘m chiqdi.
- [x] [API-30 tekshiruvi](../../tests/api/business/test_30_price_history.py) endi sotuv va tavsiya narxlari birga mos kelishini kutadi. Faqat eksport ko‘pi bilan uch marta o‘qiladi. Ikkala qiymat ham majburiy.
- [x] API-30 qayta sinovi (`test-results/local/smartup-active.5fRxJbYr/retry1/result.xml`) 52,93 soniyada o‘tdi. 7812293-tovarning sotuv narxi 7 000 dan 7 500 so‘mga o‘zgardi. №314689840 buyurtma 14 000 so‘mligicha qoldi, №314689882 buyurtma 15 000 so‘m bo‘ldi. Tavsiya narxi 8 000 so‘mligicha qoldi.
- [x] Har ikki sinovdan keyin ERP litsenziyasi dastlabki QA egasiga qaytgani yangi sessiyada tekshirildi (`test-results/local/smartup-active.5fRxJbYr/events.log`).

150 ta test natijasi (CSV) (`test-results/local/smartup-active.5fRxJbYr/results.csv`) · Bo‘limlar bo‘yicha natija (`test-results/local/smartup-active.5fRxJbYr/counts.md`) · Allure (`test-results/local/smartup-active.5fRxJbYr/report/index.html`)

## Smartup API · vaqtincha o‘tkazib yuboriladigan testlar

**164 ta testdan 10 tasi vaqtincha to‘xtatilgan, yana 4 tasi maxsus QA ma’lumotlariga bog‘liq.** Bu 14 ta test (`test-results/local/smartup-active.5fRxJbYr/excluded.txt`) yuqoridagi 150 ta faol testga kiritilmadi.

| Testlar | Jami | Vaqtincha skip | QA shartiga bog‘liq | Bajarildi |
|---|---:|---:|---:|---:|
| 97 ta metod tekshiruvlari | 132 | 8 | 4 | 120 |
| Biznes ssenariylari | 32 | 2 | 0 | 30 |
| **Smartup API** | **164** | **10** | **4** | **150** |

O‘sha sinovda valyuta kursi alohida `EXT-01` edi. Hozir [API-53](../../tests/api/business/test_53_currency_refresh.py) biznes runneriga kiradi. Allure’dagi API Business guruhida 33 ta biznes va 132 ta metod testi bor.

- [x] [Vaqtinchalik skip sabablari](../../tests/api/core/pending.py) har bir belgilangan testda ko‘rinadi. Avval o‘tgan testlarga belgi qo‘yilmadi. API-40 faol.
- [ ] **5 ta server tuzatishi.** [Tashriflar #7184](https://github.com/greenwhite/smartup5x_trade/pull/7184), [yangi mijoz guruhi #12410](https://github.com/greenwhite/smartup5x_anor/pull/12410), [shtat kodi #12411](https://github.com/greenwhite/smartup5x_anor/pull/12411), [yo‘q buyurtmaga markirovka #12412](https://github.com/greenwhite/smartup5x_anor/pull/12412) va [API-37 #12413](https://github.com/greenwhite/smartup5x_anor/pull/12413) bo‘yicha tuzatishlar QA serveriga chiqqach tegishli testni qayta tekshirish.
- [ ] **5 ta HTTP 403.** V3 buyurtma eksporti ochilgach API-14 va ID bo‘yicha V3 eksportini tekshirish. Markirovka huquqlari berilgach kodlar eksportining ikki holati va noma’lum qutini ajratish testini tekshirish.
- [ ] **4 ta shartli skip.** Arca kassasi bo‘lsa uni furgonga bog‘lash va ajratish, markirovka yoqilib QA kodlari tayyor bo‘lsa buyurtmaga kod biriktirish va qutini ajratish ishlaydi. Bu testlarning avvalgi shartlari saqlandi.

**Qayta tekshirish.** Kerakli testni aniq fayl va funksiya nomi bilan tanlab, faqat o‘sha ishga tushirish uchun `SMARTUP_RETEST_BLOCKED=1` bering. Bu belgi 10 ta vaqtinchalik cheklovni chetlab o‘tadi. QA ma’lumoti va litsenziya tekshiruvlari saqlanadi. Test o‘tgach, shu funksiyadan `@pending.*` belgisini olib tashlang. Boshqa test ham ishlatadigan sababni oxirgi test qayta yoqilguncha saqlang.

<a id="qa-api40-marking"></a>
## 17-dekabr · API-40 va mavjud bo‘lmagan buyurtma

**Smartup Online’da ikki test qayta bajarildi. API-40 o‘tdi. Markirovka testi HTTP 500 bilan yiqildi.** JUnit (`test-results/local/api40-marking.OBDcCbhY/run/result.xml`) · pytest logi (`test-results/local/api40-marking.OBDcCbhY/run/pytest.log`) · 90,53 soniya.

- [x] [API-40](../../tests/api/business/test_40_update_return_reason.py) · 23866-sabab yangilandi. 314626164-sotuvdan bir dona qaytarildi. Qaytarim 314626524. Qoldiq 6 → 7 dona, qarz 28 000 → 21 000 so‘m.
- [x] 9-qadam tuzatildi. [API hujjatiga](https://api.greenwhite.uz/#/references/return-reason-export) ko‘ra noma’lum kod bilan ID yuborilsa shu ID ishlatiladi. 23866 topildi. ID berilmaganda qaytgan 154 ta sababning ID lari filtrsiz so‘rov bilan to‘liq mos keldi. Avval test xato qilib bo‘sh ro‘yxat kutgan.
- [x] [Markirovka testi](../../tests/api/methods/orders/test_49_order_attach_marking_codes_unknown_line.py) yangilandi. [Hujjatga](https://api.greenwhite.uz/#/documents-sale/order-attach-marking-codes) ko‘ra topilmagan buyurtmada `errors[0].code` tushib qolishi mumkin. Agar qaytsa, `-1` bo‘lishi shart. Muvaffaqiyatli qatorlar bo‘sh bo‘lishi va bitta xatoda buyurtma topilmagani ko‘rsatilishi kerak.
- [ ] Server tuzatishi o‘rnatilgach markirovkani qayta tekshirish. `deal_id=-1`, `product_unit_id=-1` so‘roviga yana `HTTP 500 · Gmap:code not found` keldi. Server javobining tuzilishini tekshirishgacha yetib bormadi.
- [x] `filial-pw194572` · Admin 23041927. ERP litsenziyasi avvalgi egasi 23042616 ga qaytgani tekshirildi. UI va to‘liq regression ishga tushirilmadi.

**4-bosqichda hozir 7 tadan 6 tasi o‘tgan.** API-37 ochiq. [Avvalgi 28 ta tekshiruv](#qa-retest) tarixiy natija. Ikki qayta sinov shu 28 ta ichidan olingan.

### GitHub · beshta server tuzatishi

[Beshta PR uchun tavsif, GitHub farqlari va takrorlash qadamlari](smartup-api-pr-tavsiflari.md)

- [x] Tashriflar soni · [trade · 8f130fae](https://github.com/turgunovjasur/smartup5x_trade/commit/8f130fae49c99a66c9e564cca41a307b59ab233f)
- [x] Yangi mijoz guruhi · [anor · f7e4ea47](https://github.com/turgunovjasur/smartup5x_anor/commit/f7e4ea47e5a4abfd35d7c559b91c294ea2767c76)
- [x] Shtatni kod bo‘yicha topish · [anor · 8a33547a](https://github.com/turgunovjasur/smartup5x_anor/commit/8a33547a6bdd824d8e3cd3e35640305f0dd8ae78)
- [x] Yo‘q buyurtmaga markirovka biriktirish · [anor · 77c38bc6](https://github.com/turgunovjasur/smartup5x_anor/commit/77c38bc6ac467fc9b717fc58a613705764e03467)
- [x] API-37 · Shartnoma ID larini solishtirish · [anor · a3cbcec9](https://github.com/turgunovjasur/smartup5x_anor/commit/a3cbcec990f6ed0165d352cb05a2ede16186bb08)
- [x] `patch` uchun beshta draft PR ochildi. [trade #7184](https://github.com/greenwhite/smartup5x_trade/pull/7184) · [anor #12410](https://github.com/greenwhite/smartup5x_anor/pull/12410) · [anor #12411](https://github.com/greenwhite/smartup5x_anor/pull/12411) · [anor #12412](https://github.com/greenwhite/smartup5x_anor/pull/12412) · [anor #12413](https://github.com/greenwhite/smartup5x_anor/pull/12413). Har birida bitta commit va bitta fayl bor. Merge va reliz qilinmadi.
- [ ] Oracle QA bazasida kompilyatsiya va tuzatishlar o‘rnatilgandan keyingi tekshiruv.

**3–4-bosqichlar bo‘yicha so‘nggi natijalar.** 3-bosqichda 33/34, 4-bosqichning birinchi guruhida 6/7. Dastlabki 41 ssenariyning 39 tasi o‘tdi. Quyidagi markirovka testi alohida metod sinoviga kiradi.

| Ochiq test | Qaysi qadamda to‘xtadi | Nima kerak |
|---|---|---|
| API-14 | 8-qadam. V3 eksportiga HTTP 403 | «Заказы(v3)» formasi va eksportga kirish huquqini tekshirish. |
| API-37 | 7-qadam. Ikki shartnomaning ID lari aralashtirilganda HTTP 500 | Server xatosi o‘rniga ID lar mos kelmaganini bildiradigan javob. Test HTTP 400 kutadi. |
| Markirovka · yo‘q buyurtma | HTTP 500, javobda buyurtma topilmagani ko‘rsatilmagan | Server tuzatishidan so‘ng shu testni takrorlash. |

[3-bosqich natijasi](#natija-3) · [7 ta yangi ssenariy va dalillar](#natija-4)

## 1-bosqich · 17-dekabrda bajarilgan ishlar

- [x] Har bir yangi testni alohida jarayonda ishlatish.
- [x] Xato bergan testni birinchi qo‘yib, beshtasini bitta jarayonda qayta tekshirish.
- [x] HTTP 429 kelgan metod va unga bog‘liq 23 ta testni 16-dekabr loglaridan aniqlash.
- [x] API setupga so‘mdagi QA bank hisobini qo‘shish va yangi filialda ikki marta qayta o‘qish.
- [x] Avvalgi QA profilida ERP litsenziyasi tiklanganini ikki ishga tushirishdan keyin ham serverdan tekshirish.

### Besh test natijasi

Filial `filial-pw194572` · ID `23041924`. Har ikkala tekshiruv ham bir xil tasdiqlangan API setupdan boshlandi. Ikkinchi urinish tartibi — 06, 10, 04, 03, 02. Raqamlar dasturchiga berilgan hujjatdagi bandlarga mos.

| Band va amal | Alohida | Birga | Smartup javobi yoki saqlangan natija |
|---|---|---|---|
| 02 · Mavjud mijoz guruhini yangilash | O‘tdi | O‘tdi | Nomi va ichki turi o‘zgardi. Guruh ID si saqlandi. |
| 03 · Shtatni o‘zgarish sanasi bilan topish | O‘tdi | O‘tdi | Yangi shtat bugungi natijada bir marta chiqdi. Kechagi ro‘yxatda yo‘q. |
| 04 · Buyurtmaning noto‘g‘ri qatoriga kod biriktirish | O‘tdi | O‘tdi | Smartup amalni rad etdi. Qator, summa va holat saqlandi. Kod qo‘shilmadi. |
| 06 · Yo‘q buyurtma uchun markirovka kodlarini so‘rash | HTTP 403 | HTTP 403 | Forma yopiq. Bo‘sh ro‘yxat qaytishini tekshirib bo‘lmadi. |
| 10 · Furgonga noma’lum Arca kassasini ulash | O‘tdi | O‘tdi | Smartup amalni rad etdi. Furgonga kassa bog‘lanmadi. |

**06 bo‘yicha ochiq ish.** [Test](../../tests/api/methods/orders/test_45_marking_code_export_unknown_order.py) buyurtma ID si sifatida `-1` yuboradi. Server «Нет доступа к форме Коды маркировки в заказе» deb javob berdi. [Admin tekshiruvi](#qa-retest) to‘rtta QA filialida `mm` litsenziyasi yo‘qligini ko‘rsatdi.

- [ ] Ruxsat ochilgach `test_marking_code_export_unknown_order`ni takrorlash. HTTP 200, `count=0` va `data=[]` bo‘lsa yopish.

### Nega avval bitta xatodan keyin boshqa testlar ham bajarilmagan?

16-dekabrdagi birinchi ishga tushirishda API-14 yiqilgach, pytest sozlamasi API-15–25 ni tashlab ketgan. Keyin ular alohida ishga tushirilgan. [Sozlama](../../tests/api/conftest.py) tuzatildi. Smartup API testlari xatodan keyin davom etadi. Foydalanuvchi bergan `-x` yoki `--maxfail` va API setupdagi haqiqiy bog‘liqliklar saqlandi.

**Jonli dalil.** 06 birinchi bo‘lib yiqildi. Keyingi to‘rt test bajarildi va o‘tdi. O‘tkazib yuborilgan testlar soni 0. Ikki urinish bitta natija sifatida sanaldi.

**1-bosqich paytidagi kod tahlili.** 97 ta fayldagi 131 ta metod testi va 25 ta biznes ssenariysi orasida boshqa testni to‘g‘ridan to‘g‘ri chaqirish topilmadi. 15 ta tayyorlov funksiyasi har bir testga alohida ishlaydi. Barcha 156 ta sinovning istalgan tartibda ishlashi jonli tasdiqlanmagan. Faol litsenziya, filial ma’lumoti, markirovka kodlari va Arca kassasi kabi tashqi shartlar saqlanadi.

### API setup bank hisobini qanday ochadi?

[Setupning 01-qadami](../../tests/api/setup/test_01_legal_person.py) A filial uchun yuridik shaxsni yaratish paytida so‘m hisobini ham ochadi. [Hisob tekshiruvi](../../tests/api/helpers/bank_account.py) MFO `00001` va valyuta `860` bo‘yicha ID larni Smartup’dan oladi. [API-18 va uchta bank testi](../../tests/api/business/test_18_update_bank_expense.py) aynan shu egaga tegishli faol QA hisobini tekshiradi. Mavjud hisoblar, asosiy hisob tanlovi va B filialiga tegilmaydi.

- [x] Alohida QA ma’lumotlari bilan faqat 01 va 02-qadamlar bajarildi. Smartup’da `filial-pw430371` (ID `23042723`) va bitta sinov hisobi (ID `425743`) qoldi. Har bir yangi sessiyada aynan shu hisob topildi.
- [x] Avvalgi `filial-pw194572` filialida ikkita hisob orasidan oldingi QA hisobi `425739` tanlandi. Tasdiqlangan asosiy setup fayli almashtirilmadi.
- [x] Yangi to‘liq API setupdan so‘ng bank eksporti, manfiy summa, kirim va API-18 ketma-ket o‘tdi. API-18 da 425744 sinov hisobi va 23756448, 23756449 hujjatlari tekshirildi. Tahrirdan keyingi sof kirim 80 000 so‘m.

### HTTP 429 · ombor qoldig‘i

16-dekabrdagi metod va biznes testlarining Allure yozuvlarida faqat `POST /b/anor/mxsx/mkw/balance$export` sanaldi. V2, boshqa eksportlar va qo‘lda diagnostika so‘rovlari bu hisobga kirmaydi.

| Test turi | Muvaffaqiyatli so‘rov | HTTP 429 | Jami |
|---|---:|---:|---:|
| Metodlar | 68 | 16 | 84 |
| Biznes ssenariylari | 88 | 7 | 95 |
| Jami | 156 | 23 | 179 |

Birinchi so‘rov 19:02:09 da yuborilgan. Oxirgi muvaffaqiyatli so‘rov 19:20:15 da, birinchi 429 olgan so‘rov esa 19:20:18 da boshlangan. Dastlabki 156 so‘rov o‘tgan. Keyingi 23 so‘rovda server qisqa vaqtda juda ko‘p so‘rov kelganini yozgan. Oxirgi 429 soat 20:43:53 da kuzatilgan. Birinchi 429 dan keyin boshqa metodlarga 87 ta so‘rov muvaffaqiyatli borgan.

**So‘rovlar nega ko‘p edi?** [Xarid va kirim tayyorlovi](../../tests/api/business/test_02_split_purchase_receipts.py) avval bitta kirim uchun qoldiqni uch marta o‘qigan. Endi tayyorlovda har bir kirimdan keyin jami va erkin qoldiq tekshiriladi. API-02 da xariddan avval va keyin nol qoldiqni tekshirish ham saqlandi.

**17-dekabrdagi limit.** `balance$export` uchun server kuniga 500 ta so‘rov ko‘rsatdi. Hisoblagich kompaniya, metod manzili va serverdagi kun bo‘yicha yuritiladi. 16-dekabrda 429 chiqqan paytdagi hisoblagich va `Retry-After` saqlanmagan. O‘sha kuni aynan qaysi cheklov ishga tushganini tasdiqlab bo‘lmaydi.

<details>
<summary>429 sababli qayta tekshiriladigan 23 ta test · hammasi o‘tdi</summary>

- [x] Tayyorlovda to‘xtagan 8 ta metod testi — `test_branch_movement_export`, `test_branch_movement_import`, `test_inventory_balance_export`, `test_movement_export`, `test_movement_import_zero_quantity`, `test_movement_import_complete`, `test_supplier_return_export`, `test_supplier_return_import`.
- [x] Testning o‘zida to‘xtagan 8 ta metod testi — `test_input_import_partial`, `test_input_import_invalid_status`, `test_purchase_import_no_input`, `test_stocktaking_export`, `test_stocktaking_import_ambiguous_quantity`, `test_stocktaking_import_shortage`, `test_writeoff_export`, `test_writeoff_import`.
- [x] Biznes ssenariylari — API-15, API-16, API-20, API-21, API-22, API-24 va API-25. 7 tasi o‘tdi (`test-results/local/api-34-1712.p9bzxiBv/flows/result.xml`).

</details>

## 2-bosqich · Hisobotda to‘rtta guruh

- [x] 16-dekabrda saqlangan yakuniy natijalarni to‘rtta guruhga ajratish. Regression uchun fayl yo‘li va test nomi, boshqa guruhlar ichida test nomi bo‘yicha takrorlar tekshirildi. Har bir test o‘z guruhida bir marta hisoblandi.

| Asosiy guruh | Qaysi ishlar kiradi |
|---|---|
| API setup | Filial, hisoblar, foydalanuvchi va zarur QA ma’lumotlarini HTTP orqali tayyorlash |
| UI setup | Shu ma’lumotlarni brauzer orqali tayyorlash |
| Regression | Buyurtma, xarid va SCN-046–051 dagi oltita biznes jarayoni |
| API Business | Tashqi API metodlari, API-01–25 va valyuta kursi tekshiruvi |

**16-dekabrdagi mavjud natijalar.** 17-dekabrda tekshirilgan beshta yangi test bu jadvalga kirmaydi.

| Guruh | Jami | O‘tdi | HTTP 429 | Boshqa xato | O‘tkazib yuborildi |
|---|---:|---:|---:|---:|---:|
| API setup | 25 | 24 | 0 | 0 | 1 |
| UI setup | 24 | 23 | 0 | 0 | 1 |
| Regression | 351 | 349 | 0 | 0 | 2 |
| API Business | 152 | 116 | 23 | 9 | 4 |
| **Jami** | **552** | **512** | **23** | **9** | **8** |

- [x] Avvalgi jami bilan solishtirish. 552 ta test saqlandi. 23 ta HTTP 429 holati JUnit yozuvlari bilan mos.
- [x] [Allure hisoboti](../../scripts/allure/generate_allure.mjs), CSV, `run-summary.json` va `group-summary.md` uchun bir xil guruhlash qo‘shildi. Avvalgi ishga tushirish usullari va valyuta testining alohida muhiti saqlandi.
- [x] 16-dekabr arxividan hisobot qayta yaratildi. SCN-046 va SCN-047 dagi 13 ta testning Allure fayllari saqlanmagan. Ularning JUnit XML fayllari ishlatildi. To‘rtta guruhda 552 ta natija, guruhsiz 0 ta. 32 ta muvaffaqiyatsiz natija sababli Allure yakuniy tekshiruvi 4 kodi bilan tugadi. Bu arxiv natijasi.

### Alohida ishga tushirilgan testlarni bitta hisobotga yig‘ish

Quyidagi misolda birinchi papka asosiy manba. Boshqa papkalar uchun `--also-results` takrorlanadi. Yo‘llarni aynan bir sinovga tegishli papkalarga almashtiring. Bir testning Allure va JUnit yozuvini birga bermang. JUnit faqat Allure fayli yo‘q holatlar uchun kerak.

```bash
./.venv/bin/python scripts/allure/allure_report_cli.py generate test-results/api/allure-results \
  --also-results "test-results/regression-natijalari" \
  --also-results "test-results/ui-setup-natijalari" \
  --also-results "test-results/api-business-natijalari" \
  --config allurerc.mjs --output test-results/combined-report
```

Natija `combined-report/index.html` va `combined-report/group-summary.md` fayllarida chiqadi. Buyruq saqlangan natijalarni o‘qiydi. Testlarni ishga tushirmaydi.

## 3-bosqich · Mustaqillik, tezlik va natijaning ishonchliligi

- [x] API-14–25 bir jarayonda (`test-results/local/api-34-1712.p9bzxiBv/flows/result.xml`). API-14 ga HTTP 403 qaytdi. Keyingi 11 ta test bajarildi va o‘tdi. O‘tkazib yuborilgan test yo‘q.
- [x] [Ombor tanlash va tayyorlash](../../tests/api/business/test_19_change_warehouse_rooms.py) A va B filiallari uchun umumiy. Yetishmagan ombor faqat `autotest` kompaniyasida yaratiladi. Import, eksport, faol holat va ish zonasiga bog‘lanish tekshiriladi.
- [x] Yangi API setupdan keyin A filialida ikki kodli ombor va musbat qoldiqni jonli tasdiqlash. Setupning 22-qadamidan keyin faqat kodsiz asosiy ombor bor edi. API-01 ikkita alohida ombor yaratdi. Asosiy ombor tahrirlanmadi.
- [x] API-01 da band qoldiq ikkala ombor uchun bitta javobdan olinadi. API-02 da oxirgi kirimdan so‘ng o‘qilgan haqiqiy jami va erkin qoldiq qayta ishlatiladi. Kod bo‘yicha klassik qoldiq eksporti ikki marta, V2 bir marta kamroq chaqiriladi. API-01 ga ish zonasi uchun bitta ichki so‘rov qo‘shildi.
- [x] HTTP 429 chiqqanda [API klienti](../../tests/api/core/public_client.py) metod, vaqt va mavjud bo‘lsa `Retry-After` qiymatini Allure’ga yozadi. Xato saqlanadi, so‘rov avtomatik takrorlanmaydi.
- [x] Avval 429 olgan 23 ta test ketma-ket bajarildi. 7 ta biznes va 16 ta metod testi o‘tdi. 429 kuzatilmadi, limitni o‘lchash uchun qo‘shimcha yuk berilmadi.
- [x] 04-band (`test-results/local/api-34-1712.p9bzxiBv/line/result.xml`) bo‘yicha 314583612 buyurtmaning noto‘g‘ri qatoriga kod biriktirilmadi. Eksportda holat, mahsulot qatori va summa saqlandi. Kod yozilmadi. Sinov oxirida buyurtma bekor qilindi. Smartup texnik `ORA-01403: no data found` javobini berdi. Amaldagi tekshiruv bu javobni qabul qiladi.
- [ ] Dasturchi 04-bandda mavjud buyurtmaning yo‘q qatori uchun qanday xabar qaytishini tasdiqlagach xabar matnini qat’iy tekshirish.
- [x] Tovar yaratish va ikki ombor orasida ko‘chirishga tayyorgarlik biznes ssenariysi va metod testlari uchun umumiy qilindi. Xarid statusi kodi vaqtincha berilganda tiklangach ID, nom, holat, tartib, rang va kodlar qayta tekshiriladi.
- [x] Yangi kod Smartup Online’da tekshirildi. Quyida davomiylik, so‘rovlar va saqlangan QA hujjatlari keltirilgan.

<a id="natija-3"></a>

### 17-dekabr · Smartup Online’da qayta tekshirish

Yangi filial `filial-pw576249` (23042782), Admin 23042783, ish zonasi 254263. Sinovlar HTTP orqali alohida API setup nusxasida bajarildi. Asosiy setup fayli almashtirilmadi.

| Tekshiruv | Natija | Dalil |
|---|---|---|
| API setup (`test-results/local/api-34-1712.p9bzxiBv/fresh01/result.xml`) | 24 ta o‘tdi, 1 ta o‘tkazib yuborildi | Mavjud ERP o‘rni ishlatildi. Yangi litsenziya sotib olinmadi. QA bank hisobi 425744. |
| API-01 va API-02 (`test-results/local/api-34-1712.p9bzxiBv/stock1/result.xml`) | Ikkalasi o‘tdi | Omborlar 141120 va 141121. Nazorat hujjati 120923. 141119 va 141120 omborlarida 100 donadan. Xarid 2751522, kirimlar 2581258 va 2581260. 6 + 4 = 10 dona. |
| Bank metodlari (`test-results/local/api-34-1712.p9bzxiBv/bank1/result.xml`) | 3 tadan 3 tasi o‘tdi | Bank ko‘chirmasini eksport qilish, kirim va noto‘g‘ri summani rad etish. |
| API-01 takrori (`test-results/local/api-34-1712.p9bzxiBv/stock2/result.xml`) | O‘tdi | 141120 va 141121 qayta ishlatildi. Yangi ombor yoki qoldiq yaratilmadi. Klassik eksport 5 marta, V2 bir marta chaqirildi. API-02 da mos ravishda 4 va 4 marta. |
| API-14 | HTTP 403 | 314577790 va 314577791 buyurtmalari klassik eksport va V2 da to‘g‘ri. 8-qadamda `POST /b/trade/api/v3/tdeal/order$export` ga «Нет доступа к форме Заказы(v3)» qaytdi. V3 da 8 va 9-qadamlarni tasdiqlash uchun kompaniya formasi va eksport huquqi kerak. |
| API-15–19 | 5 tasi o‘tdi | 314577948 buyurtmada 4 dona band qoldi. Yetkazib beruvchiga qaytarimlar 417128, 417131. Kassa hujjatlari 110018722 va 110018724. Bank va omborning ish zonalari tekshirildi. |
| API-20–23 | 4 tasi o‘tdi | Ko‘chirish 4279220, chiqim 622904, sanoq 454452, transport xarajati 257937. Ikki omborda jami 10 dona saqlandi. Chiqim tahriridan keyin tegishli tovar 7 dona qoldi. |
| API-24–25 | Ikkalasi o‘tdi | Xaridlar 2751554 va 2751555 ikki valyutada ajratildi. B da 141123 ombori yaratildi. 821541 qoralamasi bekor qilindi. 821542 jo‘natmasidan keyin A da 6, B da 4, yo‘lda 0 dona. ERP B dan A ga qaytdi. |

**3-bosqich natijasi.** 34 xil tekshiruvdan 33 tasi o‘tdi, 1 tasi HTTP 403. Setup alohida hisoblandi. API-01 takrori bilan 35 ta ishga tushirish 22 daqiqa 4 soniya davom etdi. JUnit vaqtlari yig‘indisiga setupning 2 daqiqa 52 soniyasi kirmaydi. Allure’da 504 ta tashqi POST qadami qayd etildi. Shundan 122 tasi klassik qoldiq eksporti, 108 tasi V2. ERP o‘rni avvalgi 23042616 foydalanuvchiga qaytgani 10:02:12 da serverdan tasdiqlandi.

16 ta metod uchun mahalliy JUnit natijalari 1–4 (`test-results/local/api-34-1712.p9bzxiBv/methods1/result.xml`), 5–8 (`test-results/local/api-34-1712.p9bzxiBv/methods2/result.xml`), 9–12 (`test-results/local/api-34-1712.p9bzxiBv/methods3/result.xml`), 13–16 (`test-results/local/api-34-1712.p9bzxiBv/methods4/result.xml`). Lokal ishga tushirish jurnali (`test-results/local/api-34-1712.p9bzxiBv/events.log`). Hujjatlar sinov filialida qoldi. Natija fayllari Git orqali tarqatilmaydi.

## 4-bosqich · Rejadagi 27 ta biznes ssenariysi

[27 ta holatning har biri bo‘yicha mavjud kod va qolgan tekshiruv](../reports/smartup-api-26-52-qamrov.md). 7 ta jarayon birinchi navbatda, 8 tasida mavjud sinovdan foydalanish mumkin, 12 tasida maxsus ma’lumot yoki sozlama zarur. Birinchi 7 ta ssenariy bo‘yicha natijalar quyida.

- [x] Pul va buyurtmaga ta’siri yuqori jarayonlarni ajratish. Birinchi uchta ish — API-30 narx tarixi, API-37 shartnoma va API-40 qaytarish sababi.
- [x] API-26–33 dan qolgan tovar, qadoq, narx va aksiya holatlarini saralash.
- [x] API-34–41 dan qolgan mijoz, hudud, shtat va marshrut holatlarini saralash.
- [x] API-42–47 uchun tashrif va uskunalar bo‘yicha kerakli sinov ma’lumotlarini aniqlash.
- [x] API-48–52 uchun Arca, markirovka, ishlab chiqarish va ish haqi bo‘yicha alohida shartlarni belgilash.
- [x] Birinchi 7 ta ssenariy uchun alohida tayyorlov, tekshiruv va JUnit dalili qo‘shildi. Har biri alohida ishga tushirildi.
- [ ] 7 tadan qolgan 2 ta ochiq natijani server javobi aniqlashtirilgach qayta tekshirish. Keyingi 20 ta ssenariy bu ishga tushirishga kirmadi.

<a id="natija-4"></a>

### Dastlabki 7 ta ssenariy

Dastlab 7 ta yangi testdan 5 tasi o‘tdi. [API-40 qayta tekshirilgach](#qa-api40-marking) 6 tasi o‘tdi. Har biri alohida pytest jarayonida bajarildi. Ssenariylar umumiy tasdiqlangan filialdan foydalanadi va o‘z hujjatlarini o‘zi tayyorlaydi. [Ishga tushirish fayli](../../tests/api/business/test_00_runner.py). 17.12.2026 · filial-pw576249 · Admin 23042783.

- [x] API-30 · Narx tarixi · O‘tdi (`test-results/local/api-34-1712.p9bzxiBv/api30r2/result.xml`). 314584684 arxivda 14 000, 314584701 da 15 000 so‘m. Tavsiya narxi 8 000. Ikkinchi narx o‘chirildi. Karta kodisiz narx A02-24-188 bilan rad etildi. Birinchi urinishda 7811641 tovar eksportida eski narx chiqdi, alohida o‘qishda 7 500 tasdiqlandi. Endi faqat eksport uch martagacha o‘qiladi.
- [ ] API-37 · Ikki shartnoma · HTTP 500 (`test-results/local/api-34-1712.p9bzxiBv/api37r2/result.xml`). 314585582 buyurtmasida ikkinchi shartnoma 10304301, muddati 17.03.2027. 7-qadamda birinchi shartnomaning sonli contract_id=10304299 va ikkinchisining external_id=EQA015876ec7f1fB qiymatlari birga yuborildi. Smartup tushunarli rad javobi o‘rniga PL/SQL son formatiga o‘tkazish xatosini ikki urinishda ham qaytardi. Har ikki shartnoma saqlanib qoldi.
- [x] API-40 · Dastlabki 401 (`test-results/local/api-34-1712.p9bzxiBv/api40r3/result.xml`) API serverida yangi sessiya ochish bilan hal qilindi. [9-qadam ham o‘tdi](#qa-api40-marking).
- [x] API-28 · Qadoq va shtrix-kod · O‘tdi (`test-results/local/api-34-1712.p9bzxiBv/api28r2/result.xml`). 7811657 tovarida qadoq 8 → 12. Bitta 2905781006044 kodi qoldi. Boshqa tovar kartasi o‘zgarmadi. V2 miqdori 12, 314588459 buyurtmada 84 000 so‘m, qoldiq 0. Birinchi urinishda guruh filtri 13 qator qaytardi. Qayta o‘qishda yagona guruh talab qilinadi.
- [x] API-31 · Tovar bilan xizmat · O‘tdi (`test-results/local/api-34-1712.p9bzxiBv/api31r1/result.xml`). Xizmat 7811659 yangi nom bilan faol qoldi. №314589125 buyurtmada 7 000 so‘mlik tovar va 3 000 so‘mlik xizmat. Jami 10 000 so‘m. Tovar qoldig‘i 10 → 9 dona.
- [x] API-35 · Mijoz manzili va ish zonalari · O‘tdi (`test-results/local/api-34-1712.p9bzxiBv/api35r1/result.xml`). 23043112 da manzil QA 1 → QA 2, zona 254265 olib tashlandi, 254263 qoldi. Koordinata 41.31,69.28 va nazorat mijozi 23043113 o‘zgarmadi. №314590728 egasi mos. Noma’lum zona rad etildi.
- [x] API-41 · Marshrut tarkibi · O‘tdi (`test-results/local/api-34-1712.p9bzxiBv/api41r1/result.xml`). 288599 marshrutidan №314591353 chiqarildi, №314591389 bir marta qoldi. Summalar 7 000 va 14 000 so‘m. Birinchi buyurtma kartasida QA576249 furgoni saqlanib qoldi. Alohida talab tasdiqlanmagani uchun bu kuzatuv xato sifatida sanalmadi.

Oxirgi 7 ta urinishning JUnit vaqti 8 daqiqa 14 soniya. Dastlabki urinishlar bilan 12 ta ishga tushirish 11 daqiqa 6 soniya. Oxirgi tekshiruvdan so‘ng 10:29:11 da yagona ERP litsenziyasi sinovdan oldingi 23042616 foydalanuvchiga qaytdi. 10:31:14 da serverdan yana tekshirildi. Asosiy filial-pw194572 uchun saqlangan API setup tasdiqdan o‘tdi. QA buyurtmalari va hujjatlari tekshirish uchun filialda qoldi.

### Dastlabki urinishlarni takrorlash

Tasdiqlangan Smartup Online API setup va shu filialga biriktirilgan litsenziyali Admin kerak. Har bir buyruq mustaqil QA ma’lumotlari yaratadi. Avvalgi ID larni boshqa filialga ko‘chirish kerak emas.

```bash
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/business/test_00_runner.py::test_14_compare_order_exports
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/business/test_00_runner.py::test_37_order_contract
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/business/test_00_runner.py::test_40_update_return_reason
```

- **API-37.** Bir mijozga ikki shartnoma yarating. Ikkinchisining muddatini 60 kundan 90 kunga o‘zgartirib, u bilan sotuv oching. [Shartnoma importiga](https://api.greenwhite.uz/#/references/contract-import) ikkinchi shartnomaning to‘liq yozuvini yuboring, faqat `contract_id` ni birinchisidan oling. `POST /b/anor/mxsx/mkf/contract$import` javobi `HTTP 500 · PL/SQL: numeric or value error: character to number conversion error`. Ikki yozuvni eksport orqali tekshiring.
- **API-40.** Dastlabki sinovda oddiy serverdagi veb-sessiya bilan eksportga HTTP 401 qaytgan. [API serveridagi yangi sessiya va filtr bo‘yicha so‘nggi natija](#qa-api40-marking).

<a id="qa-retest"></a>
## 17-dekabr · Ruxsatlar va API testlarini qayta tekshirish

**28 ta alohida testdan 14 tasi o‘tdi, 10 tasi kutilgan natijani bermadi, 4 tasi uchun sharoit yetishmadi.** 32 ta urinishdan har testning oxirgi natijasi olindi. Faqat tanlangan API testlari bajarildi. UI va to‘liq regression ishga tushirilmadi.

Smartup Online · `autotest` · `filial-pw194572` · filial 23041924 · Admin roli · foydalanuvchi 23041927.

28 ta test ro‘yxati (`test-results/local/qa-admin-1712.NAqDm1/cases.csv`) · Admin tekshiruvi (`test-results/local/qa-admin-1712.NAqDm1/admin.json`) · 16 ta metod limiti (`test-results/local/qa-admin-1712.NAqDm1/limits.csv`) · Birinchi guruh (`test-results/local/qa-admin-1712.NAqDm1/access/result.xml`) · Eksport va metodlar (`test-results/local/qa-admin-1712.NAqDm1/methods/result.xml`) · Shartnomalarni solishtirish (`test-results/local/qa-admin-1712.NAqDm1/compare/result.xml`)

### Admin orqali tekshirilgan uchta ruxsat

- [x] Foydalanuvchiga biriktirilgan 96 ta va Admin roliga biriktirilgan 99 ta tashqi API formasi tekshirildi. Ikkala ro‘yxatda ham quyidagi uchta forma yo‘q. Biriktirish mumkin bo‘lgan qo‘shimcha formalar ro‘yxati ikkala joyda ham bo‘sh.
- [x] 23041924, 23042782, 23020156 va 23042615 filiallarida `mm` litsenziyasi yo‘q, `use_marking=N`. To‘rttasida ham `uz` faol, Arca kassalari soni 0. Rollar o‘zgartirilmadi.
- [x] Yagona ERP litsenziyasi test vaqtida 23041927 profilida bo‘ldi. Test tugagach avvalgi egasi 23042616 ga qaytarildi. Soat 11:45:50 da yangi Admin sessiyasida ham shu egasi tasdiqlandi.

| Kirish yopiq bo‘lgan amal | Nima tekshirildi | Qayta ishlatish uchun nima kerak |
|---|---|---|
| API-14 · V3 buyurtma eksporti | 314616749 va 314616752 buyurtmalari klassik eksportda va V2 da to‘g‘ri chiqdi. V3 da 8-qadamga HTTP 403 qaytdi. | Kompaniyaga «Заказы(v3)» formasini ochish, formalarni qayta yaratish va «Экспорт» huquqini berish. |
| Markirovka kodlari eksporti | Mavjud buyurtma va noma’lum ID bilan ikkala testda HTTP 403. | QA filialida Marking litsenziyasi, `mm` va «Коды маркировки в заказе» eksport huquqi. |
| Qutini ajratish | Noma’lum kod bilan amalni tekshirishgacha HTTP 403. | Xuddi shu filialda «Дезагрегация» amalini ham ochish. |

**Uchta ruxsat to‘rtta testga ta’sir qildi.** Qolgan oltita muvaffaqiyatsiz test quyida alohida berilgan.

### Avvalgi sinovdagi oltita holat

Beshta holat uchun server kodida tuzatish tayyorlandi. [API-40 testidagi xato tuzatildi](#qa-api40-marking).

| Test | Amalda nima bo‘ldi | Kutilgan natija |
|---|---|---|
| Tashriflar soni | HTTP 500, `AGGREGATED_EXPORT must be declared` | Tanlangan davrdagi tashriflar soni. |
| Yangi mijoz guruhi | `is_required=N` yuborilsa ham qiymat bo‘sh deb rad etildi. Mavjud guruhni yangilash o‘tdi. | Yangi guruh va ichki turi saqlanadi. |
| Shtat eksporti | Faqat kod yuborilganda sana formati xato degan HTTP 400 qaytdi. ID va sana orqali qidirish o‘tdi. | Kodga mos bitta shtat qaytadi. |
| Yo‘q buyurtmaga kod ulash | `deal_id=-1`, `product_unit_id=-1` bilan HTTP 500, `Gmap:code not found`. Mavjud buyurtmadagi noto‘g‘ri qatorni rad qilish o‘tdi. | Buyurtma topilmagani haqida tushunarli javob. |
| API-37 · Shartnomalar | Raqamli tashqi ID bilan to‘g‘ri HTTP 400 qaytdi. Harf qatnashgan tashqi ID bilan ikkala urinishda HTTP 500. | Har ikki holatda `A02-24-044` va ID lar mos kelmagani haqidagi izoh. |
| API-40 · Qaytarish sababini qidirish | Sessiya bilan mavjud kod topildi. Mavjud bo‘lmagan kodga filtrsiz ro‘yxatdagi 153 ta sabab qaytdi. | Bu javob API hujjatiga mos. [Yangilangan test o‘tdi](#qa-api40-marking). |

### API-37 ni takrorlash

1. Bitta mijozga ikki shartnoma saqlang. Tashqi ID lar harf va raqamlardan iborat bo‘lsin. Oxirgi sinovda 10304474 va 10304475 shartnomalari, 314618547 buyurtmasi yaratildi.
2. Ikkinchi shartnomaning to‘liq ma’lumotlarini `POST /b/anor/mxsx/mkf/contract$import` ga qayta yuboring. Faqat `contract_id` ni birinchi hujjatdan oling. Sinovda `contract_id=10304474` va `external_id=EQA9c07c723df09B` birga yuborildi.
3. HTTP 500 va matnni songa aylantirish xatosi takrorlandi. Qayta eksportda ikki shartnomaning ID lari va muddatlari o‘zgarmadi.
4. [Yangi nazorat testi](../../tests/api/methods/partners/test_62_contract_import_numeric_conflict.py) shu amalni sonli tashqi ID lar bilan bajaradi. 10304470 va 10304471 shartnomalarida server to‘g‘ri HTTP 400 va `A02-24-044` qaytardi. [Kodda](https://github.com/greenwhite/smartup5x_anor/blob/ad61e694a5f65386074dd726bda2965f85a06805/main/oracle/ui/anor/mxsx/mkf/contract/contract.pkb#L374) saqlangan tashqi ID uchun sonli o‘zgaruvchi ajratilgan. [Qiymatni o‘qish](https://github.com/greenwhite/smartup5x_anor/blob/ad61e694a5f65386074dd726bda2965f85a06805/main/oracle/ui/anor/mxsx/mkf/contract/contract.pkb#L465-L479) ID larni solishtirishdan oldin bajariladi.

### API-40 ni takrorlash

1. [API serverida](https://app-api.smartup.online) yangi sessiya oching. Yuqoridagi filial va Admin profilini tanlang. Ushbu metod uchun Basic Auth ga HTTP 403 qaytadi. Avtotest API serveriga alohida kiradi.
2. `POST /b/anor/mxsx/mdeal/return_reason$export` ga `{"code":"RQA6c2fc34dc5e1"}` yuboring. Bitta sabab qaytadi, ID 23865. Shu sabab bilan 314617623 sotuvdan bir dona qaytarildi. Qaytarim 314617685, qoldiq 6 → 7 dona, qarz 28 000 → 21 000 so‘m.
3. Xuddi shu sessiyada `{"code":"XQA6c2fc34dc5e1"}` yuboring. Sinovda 153 ta sabab qaytdi. Birortasining kodi so‘ralgan kodga teng emas.
4. Filtrsiz `{}` yuboring. Ikkala ro‘yxatdagi ID lar bir xil (`test-results/local/qa-admin-1712.NAqDm1/return-reason-filter.json`). Keyinroq sabablar soni o‘zgarishi mumkin. [Serverda](https://github.com/greenwhite/smartup5x_anor/blob/ad61e694a5f65386074dd726bda2965f85a06805/main/oracle/ui/anor/mxsx/mdeal/return_reason/return_reason.pkb#L196-L217) kod topilmasa ID bo‘sh qoladi va so‘rov barcha sabablarni tanlaydi. Avtotest endi ikkala ro‘yxatning barcha ID larini solishtiradi.
5. Noma’lum kodga haqiqiy `return_reason_id` qo‘shing. Faqat shu sabab qaytishi kerak.

### Limit va tayyorlangan ma’lumotlar

- [x] [Hisoblagich](https://github.com/greenwhite/smartup5x_core/blob/c2875a06efba5d120fc521e8af5e74fd6a2e3ea4/main/oracle/module/mx/mx_util/mx_util.pkb#L156-L175) kompaniya, metod va sana bo‘yicha yuritiladi. 16 ta metod javobida har biriga kuniga 500 tadan so‘rov ko‘rindi. Boshqa metodlar uchun limit tekshirilmadi. `balance$export` oxirgi javobida 184 tasi ishlatilgan, 316 tasi qolgan edi. Ushbu tekshiruvda 429 kuzatilmadi.
- [x] Uchta ssenariyda klassik qoldiq so‘rovlari jami 14 tadan 6 taga kamaydi. API-14 da 6 → 2, API-37 da 3 → 1, API-40 da 5 → 3. API-02 da barcha 4 ta nazorat saqlandi. 141095 omboriga 2752019 xariddan 2581708 va 2581709 kirimlari o‘tdi. Jami ham, erkin qoldiq ham 10 dona.
- [x] Qoldiq testi birinchi tayyorlovda yetkazib beruvchini saqlashda «Нет лицензии» javobini oldi. Yangidan tayyorlab takrorlanganda 10 donadan 4 tasi sotildi va 6 dona qoldi. Birinchi 401 sababini server loglarisiz tasdiqlab bo‘lmadi.
- [x] 171677 QA furgoni yaratildi. Mavjud bo‘lmagan kassani ulash rad etildi. Furgon bo‘sh qoldi.
- [ ] **Ikki markirovka testi** uchun litsenziyali filialda bir dona markirovkali QA tovar, uning buyurtmasi va alohida ichki kodlari bor sinov qutisi kerak. [Ma’lumot shakli](smartup-api-biznes-reja.md#qa-seeds).
- [ ] **Ikki Arca testi** uchun shu filialda faol, bo‘sh, sinxronlangan `QA194572` sinov kassasi va uning kuryer UUID si kerak. Qo‘lda uydirma fiskal ID kiritilmadi.
