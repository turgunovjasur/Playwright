# Smartup QA ish rejasi

> `docs/plans/local/` va `docs/reports/local/` ichidagi manbalar faqat ishchi kompyuterda saqlanadi.

**15-dekabr 2026 · Smartup Online.** 2-bosqichda 3 guruhning oxirgi ijrolari 27/27 o‘tdi. 3-bosqichda 6 yangi guruh yozildi va alohida ishga tushirildi. 5 guruh o‘tdi. SCN-047 da 2 ta summa mos kelmadi. To‘liq regressiya qayta ishga tushirilmadi.

[Holat](#holat) · [Barqarorlik](#barqarorlik) · [Yangi oltitalik](#keyingi) · [Choraklar](#choraklar) · [Ssenariylar va kod](#xarita) · [Eski rejalar](#tarix) · [Meros](#meros)

<a id="holat"></a>
## 1. Yangi guruhlar qo‘shilishidan oldingi reliz

| 15-dekabrdagi lokal ijro | Birinchi urinishda o‘tdi | Qayta urinishda o‘tdi | Yakunda o‘tdi | O‘tkazib yuborildi |
|---|---:|---:|---:|---:|
| API tayyorlovi | 24 | 0 | 24 | 1 |
| Order | 287 | 3 | 290 | 0 |
| Purchase | 28 | 0 | 28 | 0 |
| **Jami** | **339** | **3** | **342** | **1** |

**318 qadam** ichida 196 ta tayyorlov va 122 ta biznes tekshiruvi bor. Bu 17 yo‘nalishdagi 37 ta Order va 7 ta Purchase guruhi. SCN-029 ikkala modulni bog‘laydi va Order tarkibida bir marta sanaladi. API tayyorlovi alohida hisoblandi. Mavjud kompaniyada yangisini yaratish tanlanmadi. Smartup Online’da litsenziya sotib olish qadami o‘tkazib yuborildi.

Tekshirilgan `dev` — `a68737ed`. Regression ijrosi — `20261215T065446Z-6898eeef`, davomiyligi 2 soat 1 daqiqa 47 soniya. Lokal dalillar shu ijroning `test-results/runs/` ichidagi papkasida, yakuniy natijalar `suite-outcome.json`da. [Reliz va tekshiruvlar](https://github.com/turgunovjasur/Playwright/releases/tag/v2026.12.15) · [Ishga tushirish tartibi](tests/regression/README.md)

- [x] **Xarid → ombor → sotuv → to‘lov → qaytarish.** SCN-029 da 10 dona kirim, 4 dona sotuv, 28 000 so‘m qarzning yopilishi va 1 dona qaytarish tekshirildi. Yakunda 7 dona qoldiq va 7 000 so‘m avans. [Biznes tekshiruvi](tests/regression/test_orders/business_cases/purchase_to_return.py)
- [x] **Filiallararo jo‘natma.** API tayyorlovining 25-qadami B filialini va operatorini tayyorlaydi. SCN-041 tovarni B katalogiga bog‘laydi, litsenziyani A → B → A tartibida o‘tkazadi. №820642 jo‘natmasidan keyin A da 6, B da 4, yo‘lda 0 dona. [Filial](tests/api/setup/test_25_interorg_receiver.py) · [Litsenziya](tests/api/helpers/license.py) · [Jo‘natma](tests/regression/test_orders/test_stock/business_cases/interorg_transfer.py)
- [x] **Kunlik tekshiruv va reliz.** API tayyorlovi, Order va Purchase bir oqimda. 14-dekabrdagi ikkita CI ijrosida ham 318 qadam o‘tgan. 15-dekabr relizidagi lokal natija yuqorida. [CI jurnali](docs/reports/local/daily-scrum.md) · [GitHub Actions](.github/workflows/run-smartup-suite.yml)
- [x] **1-bosqich.** Eski rejalardagi vazifalar, joriy testlar va bajarilgan ishlar shu hujjatda jamlandi. Ssenariy kodi yoki Allure raqami bo‘yicha pastdagi xaritadan testga o‘tish mumkin.

### Eski «Заказы» uchun yakunlangan oltita holat

Olti holat beshta guruhda bajariladi. SCN-042 ikkita mustaqil natijani tekshiradi. [Dastlabki reja va rasmlar](docs/plans/local/eski-order-avtotest-rejasi.md)

- [x] **N01 · SCN-009.** Chegirma usuli foiz → summa → foizga qaytganda qiymat bo‘sh. Qayta ochilganda chegirma 0, jami 14 000 so‘m.
- [x] **MIG-05 · SCN-042.** 5 dona 6 donaga o‘zgartirilgach, dastlabki va joriy miqdor alohida saqlanadi.
- [x] **QQS · SCN-042.** Oddiy tovar 1 dan 2 donaga o‘zgartirilgach, jami 2 240 so‘m, shundan QQS 240 so‘m.
- [x] **C01 · SCN-043.** Bir Excel faylidan yetkazish sanalari farqli, summalari 1 500 va 4 500 so‘m bo‘lgan ikkita buyurtma yaratiladi.
- [x] **F04 / N03 · SCN-044.** 10 donadan 3 tasi rad etilgach, sotuv 7 dona, qarz 49 000 so‘m. Bu ijroda «Отказы в пути» o‘chiq.
- [x] **MIG-12–14 asosidagi almashuv · SCN-045.** Tahrirda qaytarim ombori qayta tanlanadi. Miqdor, to‘lov va saqlangan buyurtma tekshiriladi.

<a id="barqarorlik"></a>
## 2. Davom etayotgan ishlar

**2-bosqich · 3 ta test tahlil qilindi, uchalasi uchun kod yangilandi.** Xato tavsiflari 15-dekabrdagi avvalgi ijroning ikki urinishidan olindi. Tuzatishdan keyingi alohida ijrolar quyida.

Uchala birinchi urinishda Smartup `HTTP 401` va «Нет лицензии для входа в систему!» xabarini qaytargan. SCN-003 va SCN-011 da tekshiruv vaqtida litsenziya faol va foydalanuvchiga biriktirilgan. SCN-038 da birinchi urinishda bu tekshiruv bo‘lmagan. Server nega 401 qaytargani brauzer yozuvidan aniqlanmadi.

- [x] **SCN-003 · S4-F1-T09 · Aksiyali buyurtma to‘lovi.** Qarzni tekshirishda bildirishnomalar so‘rovi (`m:notifications`) rad etilgan. Litsenziya tekshirilguncha parol oynasi yopilgan, test esa 30 soniya parol maydonini kutgan. Endi oyna yopilgan bo‘lsa, test profil va sahifani tekshirib, qarz jadvalini o‘qishni davom ettiradi. To‘lov qayta yuborilmaydi. Avvalgi ijroda bitta 63 000 so‘mlik kirim, yakuniy qarz 0 so‘m.
- [x] **SCN-011 · S6-F2-T11 · Ikki ombordan jo‘natish.** Buyurtma kartasini ochish (`order_view:model`) rad etilgan. Parol oynasi yopilgan, lekin kartada xato qolgan. Endi test zarur bo‘lsa «Обновить страницу»ni bir marta bosadi va ayni buyurtma uchun HTTP 200 talab qiladi. Jo‘natish takrorlanmaydi. Avvalgi ijroda omborlarda 3 va 2 dona qolgan, rezerv 0.
- [x] **SCN-038 · S9-F2-T07 · Qaytarimdan keyingi saldo.** «Обороты по контрагентам» hisoboti (`person_turnovers:run`) yangi oynada rad etilgan. Asosiy oyna 60 soniya Excel faylini kutgan. Endi test yangi oynadagi rad javobini aniqlaydi. Litsenziya, profil va filial tasdiqlansa, o‘sha hisobotni yana bir marta so‘raydi. Avvalgi ijroda yakuniy saldo −21 000 so‘m.

### Tuzatishdan keyingi tekshiruvlar

Smartup Online · 15-dekabr · `--order-retries 0 --maxfail 1`. Natijalar ijro vaqtida `suite-outcome.json` va sessiya jurnalidan o‘qilgan. Yangi ijrolarda eski lokal papkalar avtomatik tozalanadi.

- [x] **SCN-003** · `20261215T103559Z-50334066` · 7 tayyorlov va 2 biznes testi birinchi urinishda o‘tdi. №314225541 aksiyali buyurtmada qarz qolmadi. Sessiyani tiklash talab qilinmadi.
- [x] **SCN-011** · `20261215T104105Z-f68ca94f` · 6 tayyorlov va 5 biznes testi birinchi urinishda o‘tdi. №314226741 jo‘natilgach omborlarda 3 va 2 dona qoldi, rezerv 0. Yakunda 5 dona sotildi, yo‘lda 0. Sessiyani tiklash talab qilinmadi.
- [x] **SCN-038** · `20261215T104519Z-f3c8af18` da 6 tayyorlov o‘tdi. Tovar qoldig‘i so‘rovi `inventory_view:balances` 401 qaytargan, test qayta kirgach bu jadvalni yangilay olmadi. Mahsulot IDsi mos kelganda tiklash qo‘shildi. `20261215T105055Z-f5078c33` da 6 tayyorlov va 1 biznes testi o‘tdi. №314229787 uchun 10 − 4 + 1 = 7 dona, saldo −21 000 so‘m. Oxirgi ijroda sessiya uzilmadi.
- [ ] **401 paytidagi tiklash.** 401 takrorlanmasa, tiklash yo‘li sinovdan o‘tgan deb belgilanmaydi. [Sessiya](tests/regression/helpers/session_recovery/controller.py) · [Buyurtmani o‘qish](tests/regression/helpers/session_recovery/reads.py) · [Excel](tests/shared/report_exports.py)
- [ ] **To‘liq oqim.** Rejalashtirilgan regressiyada uchala qadamni qayta tekshirish. Alohida vazifalar uchun faqat tegishli guruhlar ishga tushiriladi.
- [ ] **Tezlik.** 15-dekabr Allure hisobotida eng uzoq muvaffaqiyatli qadamlar oddiy to‘lov (220 s), xariddan qaytarishgacha (201 s) va statuslar (140 s). Kutish, tablar va ombor tayyorlovini bir xil qadamlar bo‘yicha solishtirish. Natijada vaqt va takroriy urinishlar sonini birga qayd etish. [Tezlik rejasi](docs/plans/regressiyani-tezlashtirish-rejasi.md) · [Tablar piloti](docs/plans/regressiyada-tablar-rejasi.md) · [UI kutishlari](docs/plans/ui-kutish-rejasi.md)

<a id="keyingi"></a>
## 3. Yangi oltita biznes holati

**6/6 ssenariy yozildi va ishga tushirildi. 5/6 o‘tdi.** 21 ta tayyorlovdan 21 tasi, 12 ta biznes tekshiruvidan 10 tasi o‘tdi. Jami 31/33. Har bir guruhning oxirgi ijrosi bir marta sanaldi. Ochiq belgi tekshiruvdagi tafovutni bildiradi.

Smartup Online · autotest · eski «Продажа → Заказы» · «Админ». Asosiy filial `filial-pw378418`. Ikki oynali sinovlarda bitta login ishlatildi. Har bir guruh alohida, avtomatik qayta urinishsiz bajarildi. [Ssenariylar manbasi](docs/plans/local/Order-avtotest-katalogi.md#flows)

- [x] **P0 · F05 — avans yetmaydi.** [SCN-046 · S4-F6](tests/regression/test_orders/test_payments/runners/test_short_advance_runner.py) · `20261215T105525Z-cacaf618` · 4 tayyorlov va 5 biznes testi o‘tdi. 20 500 so‘mdan №314230459 uchun 7 000, №314230714 uchun 13 500 ajratildi. Kartalar va to‘lov tarixi qayta ochildi. Qarzlar 0 va 500, erkin va band avans 0, saldo −500 so‘m.
- [ ] **P0 · B08 — xizmat ustamasi.** [SCN-047 · S4-F7](tests/regression/test_orders/test_payments/runners/test_service_markup_runner.py) · `20261215T112935Z-a330c3ee` · 2/4 o‘tdi, 2 ta tafovut. №314240258 · 1 000 + 20% = 1 200, QQS 128,57. Xizmat qatorida 1 200, yakunlashda ustama 20 va jami 1 020 (180 kam). Saqlangan karta 1 200, 4010 debeti 892,86 + 200 + 128,57 = 1 221,43 (21,43 ortiq). Codex ichida №314234408 va №314239475 da ham tasdiqlandi. `QA-Order-MIG-0412`da bitta «Админ» rolli QA operatori o‘z hujjatini yaratadi va arxivlaydi. Ikkala tekshiruvni birga ko‘rish uchun faqat shu guruhda `--maxfail 0` ishlatildi.
- [x] **P0 · F02 — oxirgi dona.** [SCN-048 · S6-F6](tests/regression/test_orders/test_stock/runners/test_last_unit_runner.py) · `20261215T113736Z-6aa1616c` · 5/5 o‘tdi. Bitta login, ikki oyna, ikki mijoz. Oxirgi dona faqat №314241752 ga band bo‘ldi. Ikkinchi TTN ro‘yxatga tushmadi. Omborda jami 1, band 1, erkin 0. Avvalgi sinovda Online qaytargan `A02-02-024` qoldiq xatosini ham test endi mahsulot nomi bilan tekshiradi.
- [x] **P0 · F03 — qayta saqlash.** [SCN-049 · S8-F5](tests/regression/test_orders/test_editing/runners/test_repeat_save_runner.py) · `20261215T113909Z-46ed398c` · 5/5 o‘tdi. Tasdiq ikki marta bosilganda bitta №314241981 saqlandi. 10 → 11 donadan so‘ng eski oynada izoh saqlash A02-16-145 bilan rad etildi. Keyingi izoh serverda saqlandi, sinov faqat uning javobini shu oynada uzdi. Mustaqil ochilganda izoh, 11 dona, 77 000 so‘m va yagona ID tasdiqlandi. Codex ichida №314238017 da ikki marta bosish va eski nusxa alohida tekshirildi (1 donasi 1 000 so‘m).
- [x] **P1 · F06 — arizani qisman bajarish.** [SCN-050 · S10-F2](tests/regression/test_orders/test_requests/runners/test_partial_request_runner.py) · `20261215T114405Z-bc75d2d9` · 5/5 o‘tdi. №15963 arizadan 6 dona uchun bitta №314242969 qoralama (42 000 so‘m). Boshqa oynada 4 dona qoldi. Excel hisobotida «В процессе» va «Черновик» bo‘yicha aynan bir juft ID tasdiqlandi. Buyurtma bekor qilingach 10 dona qayta tanlandi. Birinchi ijroda test hisobotning «Завершен» filtrini o‘zgartirmagan. Shu filtr tuzatildi.
- [x] **P1 · MIG-15 — ommaviy TTN.** [SCN-051 · S8-F6](tests/regression/test_orders/test_editing/runners/test_bulk_ttn_runner.py) · `20261215T114930Z-e671dbff` · 5/5 o‘tdi. «Прикрепить к заказам (2)» saqlagach №314243877 va №314243953 da `Be1fe9890a54`, tanlanmagan №314244017 da avvalgi `Be1fe9890a53` qoldi. Uchala kartada 1, 2, 3 dona va 7 000, 14 000, 21 000 so‘m tekshirildi. Birinchi ijroda yangi test ortiqcha tasdiq oynasini kutdi. Codex ichida saqlangan uchta karta tekshirildi. Endi test serverdagi 2/2 natijani ham tekshiradi.

### SCN-047 ni qanday takrorlash mumkin?

**16-dekabr 2026.** Ikkala xato dasturchiga yuborildi. T01 va T02 faol. Tuzatishdan so‘ng [T03 va T04 dagi `@pytest.mark.skip` belgilarini](tests/regression/test_orders/test_payments/runners/test_service_markup_runner.py#L44) olib tashlab, quyidagi 3-qadam bilan guruhni qayta tekshirish kerak.

1. Smartup Online’da `autotest` kompaniyasining `QA-Order-MIG-0412` filialini tanlang. [№314234408 qoralamasi](https://smartup.online/a2/trade/tdeal/order/order_view?deal_id=314234408) → «Редактировать» → «Далее» → «Услуга». 1 000 so‘mlik bitta xizmatga 20% ustama qo‘shilgan. Qatorda 200 va 1 200, pastdagi jami satrida hamda «Завершение»da 20 va 1 020 ko‘rinadi. Ikkala joyda ham 200 va 1 200 chiqishi kerak. Saqlamay chiqing.
2. [№314240258 arxiv kartasida](https://smartup.online/a2/trade/tdeal/order/order_view?deal_id=314240258) «Услуга»ni oching. Jami 1 200 so‘m. «Продажа → Архив заказов»da shu IDni topib, «Проводки»ni bosing. 4010 debeti bo‘yicha uch qator jami 1 221,43 so‘m. Kartaga mos kelishi uchun 1 200 bo‘lishi kerak.
3. Avtotest yangi hujjat yaratadi. Faqat shu guruhni ikkala tekshiruv bilan bajarish uchun `./.venv/bin/python tests/regression/run.py --group SCN-047 --order-retries 0 --maxfail 0` ishlatiladi. Yangi QA hisob `user-pw4722940158@autotest` shu filialda saqlandi. Litsenziya qayta tekshirildi, asosiy `user-pw378418@autotest` profilida 1 ta, vaqtinchalik foydalanuvchida 0 ta. Mahalliy rasmlar `test-results/order-checks/20261215-SCN-047/` ichida.

**Alohida ochiq variantlar**

- [ ] SCN-044 ni «Разрешить сохранять отказы в пути» yoqilgan filialda tasdiqlash. «Отказы»da shu buyurtmaga bitta hujjat, arxivda 7 dona sotuv bo‘lishi kerak.
- [ ] F01 uchun SCN-001 va SCN-029 bitta profildagi biznes natijasini qoplaydi. Operator, omborchi va kassir vakolatlarini taqqoslash ko‘p rolli bosqichga qoldirilgan.

<a id="choraklar"></a>
## 4. Choraklar bo‘yicha reja

Muddatlar [tasdiqlangan yo‘l xaritasi](skills/project-guide/references/autotest-roadmap.md) va [batafsil rejadan](docs/plans/smartup-qa-batafsil-roadmap.pdf) olindi. [Dastlabki taklif](docs/plans/smartup-autotest-roadmap.md) arxivda saqlanadi.

### 2026-yil IV chorak – 2027-yil mart

- [x] **Dekabr · Web.** Bitta mahsulotning xaridi, kirimi, sotuvi, to‘lovi va qaytarilishini ombor hamda mijoz hisobida solishtirish — SCN-029.
- [ ] **Dekabr–yanvar · API.** [Tayyorlov](tests/api/setup/test_0_setup_runner.py) va [valyuta kursi sinovi](tests/api/business/test_53_currency_refresh.py) mavjud. Hujjatlangan amallar, jumladan jihozlar bo‘yicha har bir operatsiya uchun test, saqlangan qiymatni webda tekshirish va reliz oldi ijrosini qayd etish. To‘liq ro‘yxat bilan solishtirilgach qamrovni hisoblash.
- [ ] **Sinov muhitiga bog‘liq.** Onlayn kassa va markirovka uchun muhit tayyor bo‘lgach, hujjat va qabul tasdig‘ini solishtirish.
- [ ] **Har sprint · mijoz xatolari.** Takrorlash qadami aniq murojaatni Jira → test → reliz natijasi tartibida bog‘lash. Masalan, [DEV-11027](https://smartupx.atlassian.net/browse/DEV-11027) → SCN-036. Yanvarda kerakli huquq va ma’lumotlarni tayyorlash, martgacha 2025–2026-yil murojaatlarini ko‘rib chiqish.
- [ ] **I chorak · agent.** [Mobil API tashriflari](tests/smoke/test_groups/test_visit_grup/test_0_visit_runner.py) mavjud. Haqiqiy telefonda buyurtmali va buyurtmasiz tashrifni tekshirish. Oflayn buyurtma ilova qayta ochilganda saqlansin, aloqa qaytganda webda bir marta paydo bo‘lsin.
- [ ] **I chorak · KPI.** Yanvarda xodim, hudud, tovar va mijoz sozlamalarini saqlash. Fevralda maqsad va bonusni hisoblash. Martda bonusni aynan shu xodim va davr hisobotiga solishtirish.
- [ ] **I chorak · kadrlar va ish haqi.** Tuzatilgan holatlarni dastlabki ma’lumot bilan qayta tekshirib, reliz sinovlariga qaytarish. Bir xodimning ma’lumoti boshqa hisobga ta’sir qilmasin.

### 2027-yil II–IV choraklar

- [ ] **II chorak · ekspeditor.** Mobil yuk qabuli, to‘liq va qisman yetkazish, to‘lov va kun yakuni. Masalan, 10 donadan 8 tasi topshirilsa va 50 000 so‘m olinsa, 80 000 so‘m savdo, 2 dona qaytim va 30 000 so‘m qarz chiqadi. SCN-044 webdagi qisman rad etish qismini qoplaydi.
- [ ] **III chorak · hamkorlar.** Qabul tasdig‘i kechikkanida hujjatni qayta yuborish. Ikkala tizimda ham bitta hujjat, bir xil tarkib va summa qolishi kerak.
- [ ] **III chorak · yuklama.** Eng band soatdagi mobil sinxronlashlar, buyurtmalar, to‘lovlar va hamkor so‘rovlarini birga takrorlash. Hajm, javob vaqti, xatolar va navbatni o‘lchash.
- [ ] **IV chorak · tiklanish.** Yuklama chegarasini va tiklanish vaqtini o‘lchash. Uzilishdan avval qabul qilingan hujjatlar va to‘lovlar yo‘qolmaganini, takrorlanmaganini tekshirish.

<a id="xarita"></a>
## 5. Ssenariydan avtotestga

**SCN** havolasi guruh faylini ochadi. **T** havolalari shu guruhdagi biznes testlarining kodiga olib boradi. Masalan, SCN-003 qatoridagi T09 ni Allure’da `S4-F1-T09` orqali topish mumkin. **Jami** ustuniga guruh tayyorlovi ham kiradi. SCN-045 gacha bo‘lgan guruhlar avvalgi relizga tegishli. SCN-046–051 bo‘yicha oxirgi alohida ijrolar [3-bosqichda](#keyingi). **↻** belgilangan qadam ikkinchi urinishda o‘tgan.

[Order guruhlari](tests/regression/test_orders/groups.py) · [Purchase guruhlari](tests/regression/test_purchases/groups.py) · [Umumiy runner](tests/regression/run.py)

[SCN-015](tests/regression/test_orders/verification/test_recovery_runner.py) ataylab uzilish hosil qilib, qayta urinish mexanizmini sinaydi. U alohida ishga tushiriladi va 318 qadam hisobiga kirmaydi.

### Order · 43 guruh, 323 qadam

Order va Purchase birga 50 guruh, 351 qadam. Bu koddagi testlar soni. 318 tasi avvalgi to‘liq ijroda, 33 tasi oltita yangi guruhda tekshirilgan.

| Guruh | Allure | Tekshiriladigan natija | Jami | Biznes qadamlari |
|---|---|---|---:|---|
| [SCN-001](tests/regression/test_orders/test_statuses/runners/test_statuses_runner.py) | S5-F1 | Buyurtmaning olti statusida qoldiq va rezerv | 5 | [T05](tests/regression/test_orders/test_statuses/runners/test_statuses_runner.py#L89) |
| [SCN-002](tests/regression/test_orders/test_promotions/runners/test_promotions_runner.py) | S2-F1 | 10% chegirma, bepul bonus va ikkalasi birga | 8 | [T06](tests/regression/test_orders/test_promotions/runners/test_promotions_runner.py#L66) [T07](tests/regression/test_orders/test_promotions/runners/test_promotions_runner.py#L77) [T08](tests/regression/test_orders/test_promotions/runners/test_promotions_runner.py#L88) |
| [SCN-003](tests/regression/test_orders/test_payments/runners/test_payments_runner.py) | S4-F1 | Oddiy va aksiyali sotuvni qisman va to‘liq to‘lash | 9 | [T08](tests/regression/test_orders/test_payments/runners/test_payments_runner.py#L87) [T09 ↻](tests/regression/test_orders/test_payments/runners/test_payments_runner.py#L97) |
| [SCN-004](tests/regression/test_orders/test_promotions/runners/test_mandatory_runner.py) | S2-F2 | To‘lov turi, narx va miqdor o‘zgarganda majburiy bonus | 13 | [T07](tests/regression/test_orders/test_promotions/runners/test_mandatory_runner.py#L71) [T08](tests/regression/test_orders/test_promotions/runners/test_mandatory_runner.py#L81) [T09](tests/regression/test_orders/test_promotions/runners/test_mandatory_runner.py#L91) [T10](tests/regression/test_orders/test_promotions/runners/test_mandatory_runner.py#L101) [T11](tests/regression/test_orders/test_promotions/runners/test_mandatory_runner.py#L111) [T12](tests/regression/test_orders/test_promotions/runners/test_mandatory_runner.py#L121) [T13](tests/regression/test_orders/test_promotions/runners/test_mandatory_runner.py#L131) |
| [SCN-005](tests/regression/test_orders/test_stock/runners/test_stock_runner.py) | S6-F1 | Buyurtma bekor qilinganda rezervning bo‘shashi | 4 | [T04](tests/regression/test_orders/test_stock/runners/test_stock_runner.py#L40) |
| [SCN-006](tests/regression/test_orders/test_limits/runners/test_bonus_limit_runner.py) | S3-F1 | Ikki mijozning umumiy bonus limiti va bekor qilinganda limit tiklanishi | 13 | [T08](tests/regression/test_orders/test_limits/runners/test_bonus_limit_runner.py#L81) [T09](tests/regression/test_orders/test_limits/runners/test_bonus_limit_runner.py#L91) [T10](tests/regression/test_orders/test_limits/runners/test_bonus_limit_runner.py#L101) [T11](tests/regression/test_orders/test_limits/runners/test_bonus_limit_runner.py#L111) [T12](tests/regression/test_orders/test_limits/runners/test_bonus_limit_runner.py#L121) [T13](tests/regression/test_orders/test_limits/runners/test_bonus_limit_runner.py#L131) |
| [SCN-007](tests/regression/test_orders/test_returns/runners/test_returns_runner.py) | S9-F1 | To‘langan 10 donadan avval 2 dona va bonusni, so‘ng 8 donani qaytarish | 14 | [T10](tests/regression/test_orders/test_returns/runners/test_returns_runner.py#L97) [T11](tests/regression/test_orders/test_returns/runners/test_returns_runner.py#L106) [T12](tests/regression/test_orders/test_returns/runners/test_returns_runner.py#L115) [T13](tests/regression/test_orders/test_returns/runners/test_returns_runner.py#L124) [T14](tests/regression/test_orders/test_returns/runners/test_returns_runner.py#L133) |
| [SCN-008](tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py) | S4-F2 | 40 000 so‘mni ikki qarzga ajratish va 5 000 so‘m ortiqcha avans | 10 | [T05](tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py#L48) [T06](tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py#L57) [T07](tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py#L66) [T08](tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py#L75) [T09](tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py#L84) [T10](tests/regression/test_orders/test_payments/runners/test_multi_payments_runner.py#L93) |
| [SCN-009](tests/regression/test_orders/test_discounts/runners/test_manual_discounts_runner.py) | S1-F1 | Tayyor, qo‘lda va qiymati bo‘sh chegirma | 11 | [T07](tests/regression/test_orders/test_discounts/runners/test_manual_discounts_runner.py#L70) [T08](tests/regression/test_orders/test_discounts/runners/test_manual_discounts_runner.py#L79) [T09](tests/regression/test_orders/test_discounts/runners/test_manual_discounts_runner.py#L88) [T10](tests/regression/test_orders/test_discounts/runners/test_manual_discounts_runner.py#L97) [T11](tests/regression/test_orders/test_discounts/runners/test_manual_discounts_runner.py#L107) |
| [SCN-010](tests/regression/test_orders/test_limits/runners/test_product_limit_runner.py) | S3-F2 | Kunlik 10 dona limitni ikki buyurtmaga bo‘lish va qayta ishlatish | 8 | [T05](tests/regression/test_orders/test_limits/runners/test_product_limit_runner.py#L62) [T06](tests/regression/test_orders/test_limits/runners/test_product_limit_runner.py#L73) [T07](tests/regression/test_orders/test_limits/runners/test_product_limit_runner.py#L84) [T08](tests/regression/test_orders/test_limits/runners/test_product_limit_runner.py#L94) |
| [SCN-011](tests/regression/test_orders/test_stock/runners/test_two_warehouses_runner.py) | S6-F2 | Ikki omborda rezerv, tahrir, bekor qilish va jo‘natish | 11 | [T07](tests/regression/test_orders/test_stock/runners/test_two_warehouses_runner.py#L78) [T08](tests/regression/test_orders/test_stock/runners/test_two_warehouses_runner.py#L88) [T09](tests/regression/test_orders/test_stock/runners/test_two_warehouses_runner.py#L98) [T10](tests/regression/test_orders/test_stock/runners/test_two_warehouses_runner.py#L108) [T11 ↻](tests/regression/test_orders/test_stock/runners/test_two_warehouses_runner.py#L118) |
| [SCN-012](tests/regression/test_orders/test_promotions/runners/test_mixed_promotions_runner.py) | S2-F3 | Ixtiyoriy chegirma o‘zgarganda majburiy bonus saqlanishi | 8 | [T07](tests/regression/test_orders/test_promotions/runners/test_mixed_promotions_runner.py#L74) [T08](tests/regression/test_orders/test_promotions/runners/test_mixed_promotions_runner.py#L84) |
| [SCN-013](tests/regression/test_orders/test_payments/runners/test_auto_offset_runner.py) | S4-F3 | Kirim bilan buyurtma qarzini avtomatik yopish | 6 | [T05](tests/regression/test_orders/test_payments/runners/test_auto_offset_runner.py#L57) [T06](tests/regression/test_orders/test_payments/runners/test_auto_offset_runner.py#L67) |
| [SCN-014](tests/regression/test_orders/test_payments/runners/test_prepayment_first_runner.py) | S4-F4 | Savdodan oldingi avansni qarzga ajratish | 7 | [T05](tests/regression/test_orders/test_payments/runners/test_prepayment_first_runner.py#L58) [T06](tests/regression/test_orders/test_payments/runners/test_prepayment_first_runner.py#L68) [T07](tests/regression/test_orders/test_payments/runners/test_prepayment_first_runner.py#L78) |
| [SCN-016](tests/regression/test_orders/test_prices/runners/test_catalog_price_history_runner.py) | S7-F1 | Katalogdagi yangi narx va oldingi qoralama summasi | 8 | [T05](tests/regression/test_orders/test_prices/runners/test_catalog_price_history_runner.py#L60) [T06](tests/regression/test_orders/test_prices/runners/test_catalog_price_history_runner.py#L70) [T07](tests/regression/test_orders/test_prices/runners/test_catalog_price_history_runner.py#L80) [T08](tests/regression/test_orders/test_prices/runners/test_catalog_price_history_runner.py#L90) |
| [SCN-017](tests/regression/test_orders/test_promotions/runners/test_excel_import_promotion_runner.py) | S2-F4 | Excel importidan keyin bepul bonus | 8 | [T06](tests/regression/test_orders/test_promotions/runners/test_excel_import_promotion_runner.py#L75) [T07](tests/regression/test_orders/test_promotions/runners/test_excel_import_promotion_runner.py#L85) [T08](tests/regression/test_orders/test_promotions/runners/test_excel_import_promotion_runner.py#L95) |
| [SCN-018](tests/regression/test_orders/test_payments/runners/test_consignment_due_dates_runner.py) | S4-F5 | Konsignatsiya qarzini ikki muddat bo‘yicha yopish | 9 | [T08](tests/regression/test_orders/test_payments/runners/test_consignment_due_dates_runner.py#L90) [T09](tests/regression/test_orders/test_payments/runners/test_consignment_due_dates_runner.py#L100) |
| [SCN-019](tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py) | S5-F2 | Arxivdan tiklash, bekor qilish va qoralamaga qaytarish | 11 | [T05](tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py#L66) [T06](tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py#L76) [T07](tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py#L87) [T08](tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py#L98) [T09](tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py#L108) [T10](tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py#L119) [T11](tests/regression/test_orders/test_statuses/runners/test_archive_restore_runner.py#L129) |
| [SCN-020](tests/regression/test_orders/test_prices/runners/test_bulk_missing_price_runner.py) | S7-F2 | Yangi narxi yo‘q qatorda eski narx turini saqlash | 6 | [T05](tests/regression/test_orders/test_prices/runners/test_bulk_missing_price_runner.py#L63) [T06](tests/regression/test_orders/test_prices/runners/test_bulk_missing_price_runner.py#L73) |
| [SCN-021](tests/regression/test_orders/test_discounts/runners/test_fractional_quantity_runner.py) | S1-F2 | Chegirmali miqdorni 1,25 kg dan 2,5 kg ga o‘zgartirish | 6 | [T05](tests/regression/test_orders/test_discounts/runners/test_fractional_quantity_runner.py#L63) [T06](tests/regression/test_orders/test_discounts/runners/test_fractional_quantity_runner.py#L73) |
| [SCN-022](tests/regression/test_orders/test_discounts/runners/test_discount_apply_all_runner.py) | S1-F3 | Chegirmani barcha qatorlarga tarqatishni rad etish va tasdiqlash | 7 | [T06](tests/regression/test_orders/test_discounts/runners/test_discount_apply_all_runner.py#L74) [T07](tests/regression/test_orders/test_discounts/runners/test_discount_apply_all_runner.py#L84) |
| [SCN-023](tests/regression/test_orders/test_editing/runners/test_delivery_address_runner.py) | S8-F1 | Yetkazish manzilini almashtirish va tozalash | 8 | [T06](tests/regression/test_orders/test_editing/runners/test_delivery_address_runner.py#L69) [T07](tests/regression/test_orders/test_editing/runners/test_delivery_address_runner.py#L79) [T08](tests/regression/test_orders/test_editing/runners/test_delivery_address_runner.py#L89) |
| [SCN-024](tests/regression/test_orders/test_editing/runners/test_line_history_runner.py) | S8-F2 | Kilogrammdagi qator tahriri tarixini o‘qish | 7 | [T05](tests/regression/test_orders/test_editing/runners/test_line_history_runner.py#L64) [T06](tests/regression/test_orders/test_editing/runners/test_line_history_runner.py#L74) [T07](tests/regression/test_orders/test_editing/runners/test_line_history_runner.py#L84) |
| [SCN-025](tests/regression/test_orders/test_statuses/runners/test_service_status_runner.py) | S5-F3 | Faqat xizmatdan iborat buyurtma statuslari | 7 | [T04](tests/regression/test_orders/test_statuses/runners/test_service_status_runner.py#L53) [T05](tests/regression/test_orders/test_statuses/runners/test_service_status_runner.py#L63) [T06](tests/regression/test_orders/test_statuses/runners/test_service_status_runner.py#L73) [T07](tests/regression/test_orders/test_statuses/runners/test_service_status_runner.py#L83) |
| [SCN-026](tests/regression/test_orders/test_discounts/runners/test_goods_service_discount_runner.py) | S1-F4 | Tovar va xizmatga umumiy 17% chegirma | 8 | [T07](tests/regression/test_orders/test_discounts/runners/test_goods_service_discount_runner.py#L79) [T08](tests/regression/test_orders/test_discounts/runners/test_goods_service_discount_runner.py#L89) |
| [SCN-027](tests/regression/test_orders/test_export/runners/test_order_xml_runner.py) | S12-F1 | XML faylida ikki buyurtmaning IDlari, miqdorlari va summalari | 8 | [T05](tests/regression/test_orders/test_export/runners/test_order_xml_runner.py#L58) [T06](tests/regression/test_orders/test_export/runners/test_order_xml_runner.py#L68) [T07](tests/regression/test_orders/test_export/runners/test_order_xml_runner.py#L78) [T08](tests/regression/test_orders/test_export/runners/test_order_xml_runner.py#L88) |
| [SCN-028](tests/regression/test_orders/test_promotions/runners/test_bonus_recalculation_runner.py) | S2-F5 | Narx turi almashtirilgach «Подбор» va miqdor orqali bonusni qayta hisoblash | 13 | [T08](tests/regression/test_orders/test_promotions/runners/test_bonus_recalculation_runner.py#L99) [T09](tests/regression/test_orders/test_promotions/runners/test_bonus_recalculation_runner.py#L109) [T10](tests/regression/test_orders/test_promotions/runners/test_bonus_recalculation_runner.py#L119) [T11](tests/regression/test_orders/test_promotions/runners/test_bonus_recalculation_runner.py#L129) [T12](tests/regression/test_orders/test_promotions/runners/test_bonus_recalculation_runner.py#L139) [T13](tests/regression/test_orders/test_promotions/runners/test_bonus_recalculation_runner.py#L149) |
| [SCN-029](tests/regression/test_orders/runners/test_purchase_to_return_runner.py) | S13-F1 | Xarid, kirim, sotuv, to‘lov, qaytarish va yakuniy saldo | 7 | [T07](tests/regression/test_orders/runners/test_purchase_to_return_runner.py#L79) |
| [SCN-037](tests/regression/test_orders/test_requests/runners/test_order_request_runner.py) | S10-F1 | Savdo arizasini to‘liq buyurtmaga aylantirish va IDlarni hisobotda solishtirish | 5 | [T05](tests/regression/test_orders/test_requests/runners/test_order_request_runner.py#L55) |
| [SCN-038](tests/regression/test_orders/test_returns/runners/test_unpaid_return_runner.py) | S9-F2 | Qarzi ochiq sotuvdan bir dona qaytarish va saldoni tekshirish | 7 | [T07 ↻](tests/regression/test_orders/test_returns/runners/test_unpaid_return_runner.py#L79) |
| [SCN-039](tests/regression/test_orders/test_stock/runners/test_stock_transfer_runner.py) | S6-F3 | Ikki ombor o‘rtasida ko‘chirish va ikkinchi ombordan sotuv | 8 | [T07](tests/regression/test_orders/test_stock/runners/test_stock_transfer_runner.py#L78) [T08](tests/regression/test_orders/test_stock/runners/test_stock_transfer_runner.py#L88) |
| [SCN-040](tests/regression/test_orders/test_stock/runners/test_stocktaking_runner.py) | S6-F4 | 10 dona qoldiqni 10, 11 va 9 dona deb sanash | 6 | [T04](tests/regression/test_orders/test_stock/runners/test_stocktaking_runner.py#L41) [T05](tests/regression/test_orders/test_stock/runners/test_stocktaking_runner.py#L51) [T06](tests/regression/test_orders/test_stock/runners/test_stocktaking_runner.py#L61) |
| [SCN-041](tests/regression/test_orders/test_stock/runners/test_interorg_transfer_runner.py) | S6-F5 | A dan B ga 4 dona jo‘natish va ikki filialdagi qoldiq | 6 | [T05](tests/regression/test_orders/test_stock/runners/test_interorg_transfer_runner.py#L52) [T06](tests/regression/test_orders/test_stock/runners/test_interorg_transfer_runner.py#L62) |
| [SCN-042](tests/regression/test_orders/test_editing/runners/test_original_quantity_runner.py) | S8-F3 | Dastlabki va joriy miqdor, oddiy tovar QQSi | 6 | [T05](tests/regression/test_orders/test_editing/runners/test_original_quantity_runner.py#L59) [T06](tests/regression/test_orders/test_editing/runners/test_original_quantity_runner.py#L69) |
| [SCN-043](tests/regression/test_orders/test_imports/runners/test_order_date_import_runner.py) | S11-F1 | Excel orqali ikki yetkazish sanasiga ikkita buyurtma | 5 | [T05](tests/regression/test_orders/test_imports/runners/test_order_date_import_runner.py#L57) |
| [SCN-044](tests/regression/test_orders/test_returns/runners/test_partial_refusal_runner.py) | S9-F3 | Yetkazilgan 10 donadan 3 tasini rad etish va aksiyani qayta hisoblash | 6 | [T06](tests/regression/test_orders/test_returns/runners/test_partial_refusal_runner.py#L66) |
| [SCN-045](tests/regression/test_orders/test_editing/runners/test_exchange_warehouse_runner.py) | S8-F4 | Almashuvda miqdor, yakuniy to‘lov va qaytarim ombori | 1 | [T01](tests/regression/test_orders/test_editing/runners/test_exchange_warehouse_runner.py#L18) |
| [SCN-046](tests/regression/test_orders/test_payments/runners/test_short_advance_runner.py) | S4-F6 | 20 500 so‘m avansdan ikki buyurtmaga to‘lov va 500 so‘m qarz | 9 | [T05](tests/regression/test_orders/test_payments/runners/test_short_advance_runner.py#L58) [T06](tests/regression/test_orders/test_payments/runners/test_short_advance_runner.py#L69) [T07](tests/regression/test_orders/test_payments/runners/test_short_advance_runner.py#L80) [T08](tests/regression/test_orders/test_payments/runners/test_short_advance_runner.py#L91) [T09](tests/regression/test_orders/test_payments/runners/test_short_advance_runner.py#L102) |
| [SCN-047](tests/regression/test_orders/test_payments/runners/test_service_markup_runner.py) | S4-F7 | QQSli xizmatning jami summasi va 4010 debeti. T03, T04 da tafovut bor | 4 | [T02](tests/regression/test_orders/test_payments/runners/test_service_markup_runner.py#L32) [T03](tests/regression/test_orders/test_payments/runners/test_service_markup_runner.py#L44) [T04](tests/regression/test_orders/test_payments/runners/test_service_markup_runner.py#L56) |
| [SCN-048](tests/regression/test_orders/test_stock/runners/test_last_unit_runner.py) | S6-F6 | Oxirgi donani ikki oynadan band qilish | 5 | [T05](tests/regression/test_orders/test_stock/runners/test_last_unit_runner.py#L61) |
| [SCN-049](tests/regression/test_orders/test_editing/runners/test_repeat_save_runner.py) | S8-F5 | Takroriy tasdiq, eski nusxa va server javobining uzilishi | 5 | [T05](tests/regression/test_orders/test_editing/runners/test_repeat_save_runner.py#L56) |
| [SCN-050](tests/regression/test_orders/test_requests/runners/test_partial_request_runner.py) | S10-F2 | Ariza qoldig‘i va bekor qilinganda tiklanishi | 5 | [T05](tests/regression/test_orders/test_requests/runners/test_partial_request_runner.py#L56) |
| [SCN-051](tests/regression/test_orders/test_editing/runners/test_bulk_ttn_runner.py) | S8-F6 | Faqat ikkita tanlangan qoralamaga TTN berish | 5 | [T05](tests/regression/test_orders/test_editing/runners/test_bulk_ttn_runner.py#L56) |

### Purchase · 28 qadam

| Guruh | Allure | Tekshiriladigan natija | Jami | Biznes qadamlari |
|---|---|---|---:|---|
| [SCN-030](tests/regression/test_purchases/test_receipts/runners/test_purchase_receipts_runner.py) | S14-F1 | Avtomatik kirim va xaridni 6 hamda 4 donaga bo‘lib qabul qilish | 4 | [T03](tests/regression/test_purchases/test_receipts/runners/test_purchase_receipts_runner.py#L45) [T04](tests/regression/test_purchases/test_receipts/runners/test_purchase_receipts_runner.py#L56) |
| [SCN-031](tests/regression/test_purchases/test_returns_writeoffs/runners/test_supplier_return_runner.py) | S15-F1 | Asl partiyadan yetkazib beruvchiga 2 dona qaytarish | 3 | [T03](tests/regression/test_purchases/test_returns_writeoffs/runners/test_supplier_return_runner.py#L39) |
| [SCN-032](tests/regression/test_purchases/test_payments/runners/test_supplier_payment_runner.py) | S16-F1 | Xarid qarzini ikki to‘lov bilan yopish | 4 | [T04](tests/regression/test_purchases/test_payments/runners/test_supplier_payment_runner.py#L55) |
| [SCN-033](tests/regression/test_purchases/test_receipts/runners/test_purchase_request_runner.py) | S14-F2 | Xarid so‘rovidan kirimgacha va o‘sha partiyadan sotuv | 6 | [T05](tests/regression/test_purchases/test_receipts/runners/test_purchase_request_runner.py#L58) [T06](tests/regression/test_purchases/test_receipts/runners/test_purchase_request_runner.py#L69) |
| [SCN-034](tests/regression/test_purchases/test_expenses/runners/test_landed_cost_runner.py) | S17-F1 | Qo‘shimcha xarajat, tannarx va ixtiyoriy analitika | 4 | [T03](tests/regression/test_purchases/test_expenses/runners/test_landed_cost_runner.py#L39) [T04](tests/regression/test_purchases/test_expenses/runners/test_landed_cost_runner.py#L50) |
| [SCN-035](tests/regression/test_purchases/test_returns_writeoffs/runners/test_purchase_writeoff_runner.py) | S15-F2 | Bojxonadagi xariddan hisobdan chiqarish va mobil ombor tasdig‘i | 4 | [T03](tests/regression/test_purchases/test_returns_writeoffs/runners/test_purchase_writeoff_runner.py#L39) [T04](tests/regression/test_purchases/test_returns_writeoffs/runners/test_purchase_writeoff_runner.py#L50) |
| [SCN-036](tests/regression/test_purchases/test_expenses/runners/test_purchase_draft_runner.py) | S17-F2 | Qoralama xaridni tahrirlashda xarajatni qayta taqsimlash | 3 | [T03](tests/regression/test_purchases/test_expenses/runners/test_purchase_draft_runner.py#L42) |

<a id="tarix"></a>
## 6. Eski rejalardagi bandlarni qanday topamiz?

### Noyabrdagi 13 ta jarayon

[Eski hisobotlar rejasida](docs/plans/local/pozitiv-ssenariylar-va-hisobotlar.md) S1–S13 jarayon raqami edi. Hozirgi Allure’da S raqami bo‘limni bildiradi. Masalan, eski S13 hozir SCN-041, Allure’da S6-F5. Quyida har bir jarayon uchun mos sinovlar berilgan. Ayrim jarayonlar bir nechta hisobotni talab qiladi.

| Eski band | Amaldagi tekshiruv | Qamrov |
|---|---|---|
| S1 · Boshlang‘ich qoldiq | [API 23](tests/api/setup/test_23_init_balance.py), [API 24](tests/api/setup/test_24_balance.py) | Qoldiq tayyorlanadi va o‘qiladi. Oltita UI varianti quyida ochiq. |
| S2 · Xarid va kirim | SCN-030 | Avtomatik va qisman kirim |
| S3 · Xarid so‘rovi | SCN-033 | Partiyaning sotuvgacha harakati |
| S4 · Tannarx | SCN-034, 036 | Kirim xarajati va qoralama tahriri |
| S5 · Buyurtma | SCN-023, 037, 049, 050, 051 | Bevosita, arizadan to‘liq va qisman olish, takroriy saqlash, ommaviy TTN. |
| S6 · Aksiya va limit | SCN-002, 006, 009, 010, 017 | Bonus, chegirma, limit va Excel |
| S7 · Rezerv | SCN-001, 005, 011, 048 | Bitta va ikkita ombordan jo‘natish, oxirgi dona uchun ikkita savat |
| S8 · Mijoz puli | SCN-003, 008, 013, 014, 018, 046, 047 | To‘lov, yetarli bo‘lmagan avans va xizmat ustamasining 4010 debeti. |
| S9 · Qaytarish | SCN-007, 029, 038 | To‘langan va qarzi ochiq sotuv |
| S10 · Yetkazib beruvchi | SCN-031, 032 | Qaytarish va qarzni yopish |
| S11 · Omborlararo harakat | SCN-039 | Qabul va sotuv |
| S12 · Inventarizatsiya | SCN-035, 040 | Sanoq, farqlar va hisobdan chiqarish |
| S13 · Filiallararo harakat | SCN-041 | B filialidagi kirim va ikkala qoldiq 15-dekabrda tasdiqlangan. |

### Eski rejadan saqlangan vazifalar

- [x] [Sentabrdagi P00–P03 va P09–P11](docs/archive/regression-plan.md) doirasida hozir [umumiy runner](tests/regression/run.py), mustaqil API tayyorlovi va hisobotlar ishlaydi. Xarid, ortiqcha sanoq, qaytarish, ichki va filiallararo kirimlar yuqoridagi S2, S9, S11–S13 da bor.
- [ ] **P04–P06.** [Eski mahsulot runneri](tests/regression/legacy/products/runners/test_0_products_runner.py) bo‘yicha karta, Excel orqali bir nechta mahsulot va ikki xil narxlash natijalarini qayta tasdiqlash. 318 qadamlik hisobot bu alohida runnerga tegishli emas.
- [ ] **P07–P08.** Boshlang‘ich qoldiqni oddiy jadval, «Подбор» va import orqali bittadan hamda bir nechta tovar bilan kiritish. Har birida ombor, miqdor va narxni solishtirish.
- [ ] **P10.** [Sentabrdagi 88 holat](docs/archive/reliz.md), [Order katalogi](docs/plans/local/Order-avtotest-katalogi.md) va [ORD ro‘yxati](skills/write-test/references/order-test-coverage.md)dagi qo‘lda sinovlarni bir xil boshlang‘ich shart, amal va natija bo‘yicha solishtirish. 244 ta UI holati, 46 ta aksiya, 149 ta Beta bandi va 16 ta migratsiya bandi orasida takrorlar bor. Testga mosligi tasdiqlanmagan bandlar ochiq qoladi.
- [ ] **Alohida smoke.** [TTN va statuslar](tests/smoke/test_life_cycle/test_order.py) uchun alohida smoke ijrosi dalilini qo‘shish. SCN-001 statuslarni regressionda tekshiradi.
- [ ] **Migratsiya.** [MIG-01–16](docs/plans/local/Order-avtotest-katalogi.md#migration) tarixiy taqqoslash uchun saqlangan. MIG-05 va almashuvning eski «Заказы»dagi qismi SCN-042 va SCN-045 da bor. MIG-06 uchun SCN-037, MIG-07 uchun SCN-007/038, MIG-16 uchun SCN-020 yaqin misollar. NEW’dagi filtr, ustun va ommaviy amallar alohida tasdiq talab qiladi. MIG-15 dagi ommaviy TTN eski «Заказы»da SCN-051 bilan tekshirildi. Tavsiyalar bilan bog‘liq MIG-01, 02 va 11 hozirgi oltitalikdan tashqarida. MIG-03, 04 va 08–10 uchun NEW’da to‘liq avtotest dalili ochiq.

<a id="meros"></a>
## 7. Meros

[13-dekabr jurnali](docs/reports/local/daily-scrum.md) va [Meros versiyasi](https://github.com/turgunovjasur/Playwright/tree/meros-2026-12-13) bo‘yicha qayta sinovlar bilan 317/318 qadam o‘tgan. Meros natijasi Online hisobidan alohida yuritiladi.

- [x] Yetkazib beruvchiga to‘lov va filiallararo qabul qayta tekshirildi.
- [ ] **SCN-043-T05.** «Импорт по датам» menyusi Merosda bo‘lishi kerakligini aniqlash. Talabga ko‘ra shu amalni qayta tekshirish yoki muhit farqini qayd etish.
- [ ] Qo‘lda tekshiruvdagi 20 topilma va 2 savolning keyingi holatini aniqlash. 68 ta bo‘sh jadvalga qidiruvni tekshirish uchun ma’lumot tayyorlash.

## Yangilash tartibi

1. Yangi holatga manba IDsi, boshlang‘ich shart, amal va kutilgan natijani yozing. Mavjud guruh qisman qoplasa, aynan qaysi natija yetishmayotganini belgilang.
2. Kod qo‘shilgach guruh va test havolasini kiriting. Sinov o‘tganida muhit, sana va ijro IDsi bilan bandni yoping. Takroriy urinishni alohida sanang.
3. Relizda yakuniy natijalarni test IDsi bo‘yicha bir martadan hisoblang. Guruhlar, tayyorlovlar va biznes qadamlari sonini yangilang. Kundalik tafsilotlar [Daily Scrum](docs/reports/local/daily-scrum.md)da saqlanadi.
