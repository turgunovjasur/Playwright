# XTrade xaridlar bo‘yicha qo‘lda sinov ssenariylari

2026-12-30 · Smartup Task Manager MCP · `tasks_read` → `task:card` · 9 ta karta, 20 ta izoh. Barcha kartalar o‘qilgan paytda «На проверке». 6 ta task uchun 32 ta test ssenariysi tuzildi. Navbat QA sinoviga tegishli. Har bir qatorda Task Manager ichki IDsi va versiyasi berilgan. Izoh raqamlari talabni qayta topish uchun keltirildi.

| Navbat | Task | Karta / versiya | Qamrov | Qaror |
|---|---|---|---|---|
| 1 | TASK-1202 | 647787 / 9 | Yetkazib beruvchi balansi va shartnoma | QA |
| 2 | TASK-1191 | 647776 / 9 | Kirim bo‘yicha jami | QA |
| 3 | TASK-1186 | 647771 / 10 | Mahsulot va xizmat tanlash | QA |
| 4 | TASK-1154 | 647739 / 10 | So‘rov → buyurtma → xarid qoldig‘i | QA |
| 5 | TASK-1144 | 647729 / 10 | Qo‘shimcha xarajatli birlik narxi | QA |
| 6 | TASK-2254 | 651539 / 9 | Tender MVP | QA, eng oxirida |
| — | TASK-1161 | 647746 / 10 | Bir xaridda turli markirovka guruhlari | Faqat tahlil, tekshirilmaydi |
| — | TASK-1148 | 647733 / 17 | Soliq Servis orqali qo‘shimcha xarajat | Faqat tahlil, tekshirilmaydi |
| — | TASK-1153 | 647738 / 9 | EDO’dan kelgan xarid sanasi va vaqti | Faqat tahlil, tekshirilmaydi |

## Sinov tartibi

Codex ichki brauzeri, XTrade A2, operatsion filial, «Склад». BA faqat mavjud ro‘yxat va kartalarni ko‘rish uchun. QA uchun alohida test hujjatlari, noyob raqam yoki hisob-faktura belgisi va boshlang‘ich ko‘rsatkichlar kerak. Boshqa hujjatlarni tahrirlamang. Har bir ssenariyda filial, sana, valyuta, manba raqami, status, haqiqiy sonlar va xato matnini qayd eting. Server javobi kelmasidan «Нет результатов»ni bo‘sh ro‘yxat deb hisoblamang.

BA’dagi namuna QA natijasi hisoblanmaydi. Ko‘rish oynalarida so‘rov **100 / 90 / 10**, buyurtma **90 / 80 / 10** ko‘rindi. Kirimning «ТМЦ» tabida to‘qqiz ko‘rsatkichli bitta umumiy jami bor edi. Yakunlangan tenderda 2 pozitsiya, 2 taklif va 1 buyurtma ko‘rindi. Xarid ro‘yxati birinchi urinishda `XTRADE.MKW_UTIL`, keyingi ochishda `XTRADE.UI_ANOR288` paket xatosini berdi.

## 1. TASK-1202 · Yetkazib beruvchi balansi

TZ va 492815, 492816, 493860, 494093, 494370. 19-dekabrdagi 494093 izohidagi ikki ustunli Tez maketi asosiy mezon. Keyingi havola eski dizayn deb belgilangan. 0.00 kulrang ko‘rinishi taklif sifatida yozilgan, tasdiqlanmaguncha kuzatuv. Hisob sanasi bugun, xarid sanasi boshqa bo‘lsa ham.

| ID | QA’da bajariladigan amal | Kutilgan natija |
|---|---|---|
| B1 | «Закупки → Создать закуп». Yetkazib beruvchisiz boshlang, so‘ng balansli yetkazib beruvchini tanlang. Saqlangan o‘z xaridingizni tahrirlashda ham oching. | «Основное» o‘ngida «Баланс поставщика». Begona qiymat qolmaydi. Ikkala summa bo‘lsa qizil «Долг», yashil «Предоплата» va balans. Bitta summa bo‘lsa balans. |
| B2 | Bitta kontragent bo‘yicha bugun to‘lanadigan 100, oldingi 50, kelajakdagi 70 va avans 40 tayyorlang. Shu sanadagi o‘zaro hisob-kitob bilan solishtiring. | 6010 bo‘yicha muddati kelgan qarz 150, avans 40, balans 40 − 150 = −110. Kelajakdagi 70 qarzga kirmaydi. |
| B3 | ☰ orqali to‘lanmaganlar oynasini oching. To‘lov sanasi ertaga, bugun, 7 va 8 kun avval bo‘lgan xaridlarni solishtiring. | Hisoblagich kelajakdagini ham qamrab oladi. Kelajak qatori kulrang. «Дни просрочки» −1 yashil, 0 va 7 sariq, 8 qizil. |
| B4 | 1 000 limitli shartnoma, 300 o‘tkazilgan, 100 qoralama. Summasiz shartnomaga almashtiring, so‘ng shartnomani olib tashlang. | «Остаток по договору» 1 000 / 300 / 700, «закупок» yozuvi. Summasizida nollar, tanlanmaganda blok yo‘q. Limit oshishi qizil, saqlashga alohida taqiq yo‘q. |
| B5 | Yetkazib beruvchi, shartnoma, valyuta va subfilialni bittadan almashtiring va qaytaring. Sotuv «Заказ»ini oching. | Bloklar tegishli kesimga darhol yangilanadi, valyutalar alohida satrlarga ajralmaydi. Sotuvdagi mijoz balansi va shartnoma avvalgidek. |

## 2. TASK-1191 · Omborga kirim

TZ va 492807 ni 494084 aniqlashtiradi. Birinchi xarid valyutasi butun kirimga tegishli. Eski to‘rt qadam va turli valyutalar bo‘yicha alohida jami talabi almashtirilgan. Hisoblash tartibi SKU, pozitsiyalar, brutto, miqdor, summa, chegirma/ustama, qayta baholangan summa, QQS, yakun. Har bir summa ustuni tegishli qatorlardan yig‘iladi.

| ID | QA’da bajariladigan amal | Kutilgan natija |
|---|---|---|
| I1 | «Поступления ТМЦ на склад» ro‘yxatida «Валюта»ni, kerak bo‘lsa ustun tanlagichini tekshiring. Yangi kirimga ombor va bir xarid tanlang. | «Основное» ichida xaridlar. Xarid tagida va umumiy blokda bir xil to‘qqiz ko‘rsatkich, valyuta qisqa nomda. |
| I2 | Bir xil valyutada 1-xarid A×2, B×3, 2-xarid A×4, narx 100, QQS va chegirma 0. Ikkalasini yig‘ing, bloklarni yoping, sahifani aylantiring. | 500 va 400. Jami 2 SKU, 3 pozitsiya, 9 birlik, 900. Birliklar turlicha bo‘lsa ham miqdorlar qo‘shiladi. Yopiq blokda jami saqlanadi. Umumiy jami qisqa kontent ostida, uzunida pastga yopishadi. |
| I3 | A×4 ni 1 ga tushiring, ikkinchi xaridni olib tashlang, qayta qo‘shing. Boshqa valyutali xaridni qidiring. | Saqlamasdan jami 6 / 600, keyin 5 / 500. Qayta tanlovda haqiqiy miqdor bilan hisoblanadi. Ikkinchi valyuta aralashmaydi. |
| I4 | Brutto, chegirma, QQS bor qatorni oling, «Доп. расходы»da xarajat taqsimlang, «Завершение»ga o‘ting. | «Распределение · № расхода» mavjud. Xarajat asosiy jamini oshirmaydi. Yakunda «Дополнительные расходы» ustuni yo‘q. O‘tish tugmalari qadam nomida, oxirgisi «Завершить». |
| I5 | Saqlang, tahrirda qayta tekshiring. «Просмотреть → ТМЦ»ni oching. | Qayta ochilganda raqamlar saqlanadi. Ko‘rishda faqat «Итого по поступлению», to‘qqiz ko‘rsatkich qatorlarga mos. |

## 3. TASK-1186 · ТМЦ tanlash

TZ va 492798. S0 ga hech narsa biriktirilmagan. S1 ga faqat A biriktirilgan. A va B faol, C nofaol. Har bir yo‘lda «Товар», «Сырьё», «Рекламное оборудование», «Запасная часть», «Услуга», mavjud bo‘lsa «ОС»ni alohida qayd eting. Buyurtma tanlovi va yangi saqlash cheklovi qamrovga kirmaydi.

| ID | QA’da bajariladigan amal | Kutilgan natija |
|---|---|---|
| P1 | «Поставщики → Просмотреть → ТМЦ»dan bog‘lanishni tasdiqlang. Xaridda S0 → «ТМЦ → Подбор», kod va nom bo‘yicha qidiring, filtrni qo‘llab tozalang. | A va B, shu jumladan faol xizmatlar topiladi. C chiqmaydi. Ro‘yxat bo‘shab qolmaydi. |
| P2 | S0 bilan «Название → Поиск»dan B ni tanlab, miqdor va narx kiriting. Xaridni saqlang va qayta oching. | B saqlanadi, bog‘lanish xatosi yo‘q, C qidiruvda yo‘q. |
| P3 | S1 bilan ikkala tanlov usulini takrorlang. | Faqat A ko‘rinadi. B va C chiqmaydi. |
| P4 | Excel shablonida A, B, C ni alohida sinang. Yaroqli test markirovka kodlari bilan KM importida takrorlang. | S0 faol A va B ni qabul qiladi. S1 uchun A o‘tadi, B ga bog‘lanish xatosi. C hujjatga kirmaydi. Noto‘g‘ri fayl yoki KM bu talabni isbotlamaydi. |

## 4. TASK-1154 · So‘rovdan xaridgacha

TZ va 492772, 494162. Bitta mahsulot va bitta o‘lchov birligidan foydalaning. So‘rovdan buyurtma qilingan son ayriladi. Buyurtmadan esa xarid qilingan son ayriladi. Kirimning 70 donasi bu ikki qoldiqqa ta’sir qilmasligi kerak. Avtomatik status, kirim funksiyasi va yangi hisobot ushbu taskka kirmaydi.

| ID | QA’da bajariladigan amal | Kutilgan natija |
|---|---|---|
| Q1 | «Запросы на закупку»da 100 dona yarating, «Принято»ga o‘tkazing. Undan 90 donalik buyurtmani «Черновик», keyin «Новый» holatida tekshiring. | Har ikki holatda yangi buyurtmaga 100 taklif qilinadi. So‘rovda 0 buyurtma, 100 qoldiq. |
| Q2 | 90 donalik buyurtmani qabul qiling. So‘rovni ko‘ring va yana buyurtma boshlang. 10 o‘rniga 20 ni sinab, saqlashgacha bo‘lgan holatni yozing. | «Заказано» 90, «Осталось» 10. Maydon standarti 10 va «10 / 100». Ortiqcha kiritishni o‘zgartirish talabi yo‘q. #12448 bo‘yicha oddiy so‘rovdan 20 ga ruxsat bor. |
| Q3 | Qabul qilingan buyurtmadan 80 dona xaridni o‘tkazing. Buyurtma kartasini oching, ikkinchi xarid boshlang. | «Закуплено» 80, «Осталось» 10. Taklif «10 / 90». So‘rov qoldig‘i hali ham 10. |
| Q4 | Ikkala ro‘yxatda «С остатком»ni yoqing. Qisman va to‘liq bajarilgan namunalarni qidiring. | Kamida bitta qatorida qoldiq bor hujjat topiladi, to‘liq bajarilgani chiqmaydi. |
| Q5 | Mustaqil, xaridsiz sinov buyurtmasini qabul qilib keyin bekor qiling. Alohida namunada «Завершено»ni tekshiring. | «Отменено»da 90 qaytadi, so‘rov yana 100. «Завершено»da 90 hisobga olinadi, 10 qoladi. |

## 5. TASK-1144 · Excel hisoboti

TZ va 492764. «Закупки → qator → Отчёт → Отчёт по Дополнительному расходу». Aynan eksport qilingan Excel faylini oching. Tannarxning boshqa hisoboti bu tekshiruvni almashtirmaydi.

| ID | QA’da bajariladigan amal | Kutilgan natija |
|---|---|---|
| E1 | Ustun nomi, joyi va qo‘shni ustunlarni tekshiring. | «Цена ед. с доп. расходами (в валюте закупки)» aynan «Сумма включённых доп. расходов» bilan «Сумма закупа с учётом доп. расхода (в валюте закупа)» orasida. Avvalgi ma’lumotlar saqlangan. |
| E2 | 100 va 300 donani 5 000 dan oling. 300 000 va 900 000 taqsimlang. Qo‘shimcha ravishda bo‘linmaydigan qiymatni tekshiring. | 800 000 / 100 = 8 000,00 va 2 400 000 / 300 = 8 000,00. 100 / 3 = 33,33. Excel formatida ikki kasr. |
| E3 | Bir necha turdagi, boshqa valyutadagi va tannarxga kiritilmagan xarajatni solishtiring. | Har satr uchun xarid valyutasidagi xarajatli summani miqdorga bo‘ling. Kiritilmagan xarajat narxni o‘zgartirmaydi. |
| E4 | «Итог» va 0 miqdorli satrni tekshiring. | Birlik narxi kataklari bo‘sh, 0 yoki bo‘lish xatosi yo‘q. 0 miqdorni UI bermasa ushbu qism alohida ochiq qoladi. |

## 6. TASK-2254 · Tender MVP, oxirgi sinov

TZ va 493974–493976, 493978, 493979. Eski prototip o‘rniga 18-dekabrdagi MVP. Faqat QA yetkazib beruvchilari, test fayli va ichki sinov ma’lumoti. Tashqi xabar yubormang. Shartlar «Описание»da. Ball, alohida QQS, bir necha g‘olib va yetkazib beruvchi portali kirmaydi.

| ID | QA’da bajariladigan amal | Kutilgan natija |
|---|---|---|
| T1 | «Тендеры» ro‘yxatida qidiruv, davr va status tanlang. | Raqam, nom, yaratilgan sana, muddat, tur, taklif qilinganlar, KP soni, g‘olib, buyurtma, mas’ul, budjet, status. Status kesimida son va summa. |
| T2 | Bo‘sh forma, avtomatik raqam, sana, nom, mas’ul, muddat, tur, min. KP va ixtiyoriy budjet/valyutani tekshiring. Ikki so‘rovdan bir xil A×2 va A×3 qo‘shing. | Majburiy maydonlar tekshiriladi, min. KP 2. Faqat so‘rovdan, A×5. Spetsifikatsiya, «Нужно к», analog belgisi. Budjet yetkazib beruvchiga ko‘rsatilmaydi. |
| T3 | Qoralama yarating. Oldindan tasdiqlashni yoqib shablon tanlang, alohida namunada o‘chiring. Kartani oching. | «Черновик» → ixtiyoriy «Согласование условий» → «Сбор КП». Asosiy ma’lumot, ТМЦ, so‘rov, taklif, taqqoslash, tasdiqlash, buyurtma, tarix va voqealar lentasi. |
| T4 | Ochiq tenderga ikki sun’iy kontragent kiriting. Birini «Запрос КП» ichida yarating. Kanal, sana, raqam, ixtiyoriy amal qilish muddati, faylsiz va faylli KPni solishtiring. Ikki pozitsiyali namunada bitta narxni bo‘sh qoldiring. | Istalgan yetkazib beruvchi, narx darhol. Fayl majburiy. Bo‘sh narx taklif yo‘qligini bildiradi. So‘rov kanali va javob holati ko‘rinadi. |
| T5 | Yopiq tenderda taklif qilinmagan kontragentni tanlab ko‘ring. Muddatgacha va undan keyin KP kiriting. Muddatni uzaytiring. | Faqat taklif etilganlar. Muddatgacha kim, qachon va fayl, narxlar keyin. Kechikkan yangi KP uzaytirilguncha qabul qilinmaydi. |
| T6 | Minimumdan kam KP bilan baholashga o‘ting. To‘liq ikki KP uchun 5×100 va 5×120 ni taqqoslang. Qimmatroq g‘olibni avval sababsiz, so‘ng sabab bilan tanlang. | Ogohlantirish davom etishga imkon beradi. «Оценка»da satrlar ТМЦ, ustunlar yetkazib beruvchi, 500 yashil minimum, tanlangan 600. Asossiz tanlab bo‘lmaydi, bitta g‘olib. |
| T7 | «На согласовании»da darajalar, izoh, rad etish va tasdiqlashni tekshiring. Oxirgi imzodan keyin tahrir va buyurtmagacha baholashga sabab bilan qaytishni sinang. | «Утверждён» tahrirga yopiq. Buyurtmasiz qaytish sababli. Rad va bekor qilish voqealari tarixda. |
| T8 | Tasdiqlangan qator → «Заказ на закупку» va yangi buyurtma → «На основании → Тендер». | G‘olib, ТМЦ, 5 dona, 120 narx. TZ bo‘yicha narx va miqdor qulflangan. PRdagi qisman buyurtma bilan farq quyida berilgan. «Источник» tenderga bog‘langan. To‘liq buyurtma → «Завершён». Bog‘langan tender o‘chirilishi bloklangan. |
| T9 | «Главное → Шаблоны накладных»da «Тендер» manbasini tekshiring. Kartadan «Документы» orqali faol shablonda hujjat shakllantiring. | Faqat faol shablonlar. Faylda sarlavha va tashkilot, ТМЦ, ishtirokchi, hujjat, KP pozitsiyalari, minimum, g‘olib, asos, tasdiqlar, uzaytirish, buyurtma va jami kartaga mos. Maydon nomlari taklif, qiymatlar mezon. |

Qisman buyurtmaga ruxsat va to‘liq bo‘lmagan KPni eng arzon sifatida baholash ochiq savol. Kuzatuvni yozing, tasdiqlanmagan qoidani nuqson deb belgilamang.

### Tenderga tayyorgarlik va to‘siqni aniqlash

Quyidagi havolalar Smartup GitHub repolaridagi `debug` kodiga tegishli. XTrade’da o‘rnatilgan aniq versiyani alohida tasdiqlash kerak.

1. **Menyu.** Administrator «Главное → Организации → Просмотреть → Продукты»da Warehouse Advanced modulini tekshiradi. [Trade PR 7234](https://github.com/greenwhite/smartup5x_trade/pull/7234) bo‘yicha Tender formalariga `wha`, `ERP:USERS` va kerakli rol amallari tegishli. Menyu, «Создать» yoki shablondagi «Добавить» tugmasi yo‘qligini bo‘sh jarayonlar ro‘yxatidan ajrating.
2. **Kompaniya.** «Шаблон согласования → Добавить → Процесс» ichida «Тендер» bo‘lishi kerak. [Ui_Anor484.Query_Processes](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/ui/anor/mkcs/request/sign_template/sign_template.pkb#L3-L23) joriy kompaniya va loyiha uchun faol `MKCS_REQUESTS` va `MKW_TENDERS` yozuvlarini so‘raydi. Faqat pul oqimi chiqsa, avval paket versiyasi va faol `MKW_TENDERS` (`TRADE:4`) yozuvini tekshirtiring.
3. **Server.** Yangi kompaniyalar uchun [tr_setting.sql](https://github.com/greenwhite/smartup5x_trade/blob/5c88d64f10115c677a172b8ce07fe8dbac898589/main/oracle/module/tr/setup/tr_setting.sql#L221-L224), mavjud kompaniyalar uchun [12_22_2026(2.dml).sql](https://github.com/greenwhite/smartup5x_trade/blob/5c88d64f10115c677a172b8ce07fe8dbac898589/main/oracle/migr/12_22_2026%282.dml%29.sql#L1-L35) tegishli. PR matnida raqam eskirgan. Ikkinchi fayl `MKCS_REQUESTS` bor va `MKW_TENDERS` hali yo‘q kompaniyalarni tanlaydi. Bu umumiy migratsiya. Faol bo‘lmagan yozuvni qayta yoqmaydi. Sinovdan oldin server mas’uli qo‘llangan versiya va ma’lumotlarni tekshiradi.
4. **Filial.** Jarayon ko‘ringach, «Процесс → Тендер»ni tanlang. Faol shablon, xodimi biriktirilgan sinov shtati, 1-daraja, kamida bitta imzo bilan saqlang. Tender formasini qayta oching. [Tanlov](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/ui/anor/mkw/purchase/tender/tender.pkb#L48-L74) va [saqlash](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/module/mkw/mkw_tender/mkw_tender.pkb#L312-L334) aynan shu filialdagi faol Tender shablonini talab qiladi. Shartlarni oldindan kelishish ixtiyoriy, yakuniy kelishuv uchun shablon doim kerak. [Formada](https://github.com/greenwhite/anor-angular/blob/177162ed2126c200c89fc62caef06309a1558c86/src/app/pages/mkw/purchase/tender-form/tender-form.ts#L399-L415) valyuta, mas’ul va shablon tekshiriladi. [Budjet summasi](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/module/mkw/mkw_tender/mkw_tender.pkb#L524-L535) bo‘sh bo‘lishi mumkin. Buni T2 da alohida sinang.
5. **Buyurtma.** [Tender manbalari](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/ui/anor/mkw/purchase/order_add/order_add.pkb#L589-L603) tasdiqlangan, joriy filialdagi va sanasi buyurtma sanasidan kech bo‘lmagan tenderlardan olinadi. T8 da bo‘sh tanlov, tasdiqlangan tender, kelajak sanasi va to‘liq buyurtma qilingan tenderni alohida tekshiring.

## Tender bo‘yicha GitHub tekshiruvi

Rasmdagi barcha PRlar `debug`ga qo‘shilgan. Vaqt Toshkent bo‘yicha. Merge vaqti XTrade serveriga o‘rnatilgan vaqtni bildirmaydi.

| PR | Merge va commit | QA uchun ahamiyati |
|---|---|---|
| [anor-angular #679](https://github.com/greenwhite/anor-angular/pull/679) | 23.12 11:23:29 · `33dbf9b8` | Tender ro‘yxati, yaratish, karta va taqqoslash. Buyurtmaga «Тендер» manbasi qo‘shilgan. Yangi Tender shablonida pul oqimiga oid parametrlar va E-IMZO yashiriladi. |
| [anor-angular #726](https://github.com/greenwhite/anor-angular/pull/726) | 28.12 11:01:54 · `c4705d60` | «Спецификация» 3 qatorgacha kengayadi. Ikkala KP oynasida yangi kontragent darhol tanlanishi, saqlangan KP va uzaytirish oynasida kalendar faqat bosilganda ochilishi kerak. |
| [kernel #2113](https://github.com/greenwhite/kernel/pull/2113) | 28.12 11:15:08 · `8ee259ed` | Faqat `modules/anor` ko‘rsatkichi `53ebb374`dan #726 dagi `c4705d60`ga ko‘chgan. Bu o‘zgarish kompaniyaga jarayon qo‘shmaydi. |
| [anor #12448](https://github.com/greenwhite/smartup5x_anor/pull/12448) | 29.12 16:41:26 · `791dca12` | TASK-1154. «Принято» va «Завершено» so‘rov qoldig‘ini kamaytiradi. Oldingi ma’lumotni qayta hisoblash uchun Anor `12_22_2026(1.dml_after_start).sql`. Tender rezervi uchun zarur. |
| [anor #12451](https://github.com/greenwhite/smartup5x_anor/pull/12451) | 29.12 16:41:38 · `46431014` | Tender jadvallari, rezervlar, imzolash, buyurtma va chop etish. Anor migratsiyalari `1.ddl`, `2.partitioning`, `3.dml_after_start`. `Ui_Anor484` va `Ui_Anor486`dagi tanlovga Tender qo‘shilgan. |
| [trade #7234](https://github.com/greenwhite/smartup5x_trade/pull/7234) | 29.12 16:42:02 · `5c88d64f` | Menyu, 5 forma, `wha`, `ERP:USERS`, amallar va tasdiqlash jarayoni. [Oxirgi commit](https://github.com/greenwhite/smartup5x_trade/commit/eaee4a270064c960333a21b3738e192d14c18208) mavjud kompaniyalar migratsiyasini `12_22_2026(2.dml).sql`ga qayta nomlagan. |

### Jarayon yo‘qligini ajratish

- [Eski paket](https://github.com/greenwhite/smartup5x_anor/blob/768db6fb51aa1e80fdeeb14d5e0b94c6f23e3497/main/oracle/ui/anor/mkcs/request/sign_template/sign_template.pkb#L3-L20) faqat `MKCS_REQUESTS`ni, [yangi paket](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/ui/anor/mkcs/request/sign_template/sign_template.pkb#L3-L23) joriy loyiha va kompaniyadagi faol `MKCS_REQUESTS` va `MKW_TENDERS`ni tanlaydi. [Yangi shablon formasi](https://github.com/greenwhite/anor-angular/blob/177162ed2126c200c89fc62caef06309a1558c86/src/app/pages/mkcs/request/sign-template-form/sign-template-form.ts#L180-L191) yaratish paytida Tenderni yashirmaydi. Saqlangan pul oqimi shablonini Tenderga aylantirish cheklangan.
- [«Документооборот → Фильтры → Процесс»](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/ui/anor/mrf/sign_document_list/sign_document_list.pkb#L34-L43) kompaniyaning barcha jarayonlarini so‘raydi. Ushbu so‘rovda loyiha, filial va faollik cheklovi yo‘q. [«Шаблоны документооборота → Фильтры → Процесс»](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/ui/anor/mkcs/request/sign_template_list/sign_template_list.pkb#L55-L66) tegishli loyiha va manbalarni tanlaydi. [Yangi kompaniya yaratilganda](https://github.com/greenwhite/smartup5x_core/blob/b99fb6c201f895ffa3b7f0c6da3e9ac6c10d9664/main/oracle/module/mdf/mdf_watcher/mdf_watcher.pkb#L3-L22) bosh kompaniya jarayonlari ko‘chiriladi.
- Diagnostika uchun avval umumiy jarayonlarni, keyin shablonlar filtrini va oxirida «Создать → Процесс»ni taqqoslang. Uchalasida ham Tender yo‘q bo‘lsa, birinchi tekshiruv kompaniyada `MKW_TENDERS` yozuvi mavjudligi. Umumiy ro‘yxatda bo‘lib, yaratishda chiqmasa, loyiha, holat, paket versiyasi va yangi shablon yaratish huquqini ajrating. Kompaniya IDsi va filial IDsi turli qiymatlar.

### TZ bilan aniqlashtiriladigan holatlar

- **Q2.** #12448 tavsifiga ko‘ra oddiy so‘rovdan qolganidan ko‘p buyurtma berishga ruxsat saqlangan. **T8.** #679 va #12451 bo‘yicha Tenderdan bir qismni buyurtma qilish mumkin. Narx g‘olibniki, miqdor 0 dan katta va qoldiqdan oshmasligi kerak. Bu 493975 izohidagi miqdorni qulflash talabi bilan farq qiladi. BA tasdig‘igacha ikkala holatni ajratib qayd eting. 5 dona uchun 0, 3, 5 va 6 ni sinang. 3 dona o‘tkazilgach 2 dona qolishi kerak.
- **T6.** Kod umumiy minimumga faqat barcha pozitsiyaga narx bergan KPni kiritadi. Ikki pozitsiya uchun 100 + 150 va 80 + bo‘sh takliflarini taqqoslang. To‘liq minimum 250 bo‘lishini alohida tekshiring. Ushbu qoida ham BA tasdig‘ini kutadi.
- **#12451 sharhlari bo‘yicha regressiya.** Bir mahsulotga ikki so‘rovdan 50 + 50 kiriting. Qisman buyurtmani oshirganda [serverdagi taqsimot](https://github.com/greenwhite/smartup5x_anor/blob/c0a177552fb39f0d70995fb14d0c59fe599403f3/main/oracle/module/mkw/mkw_tender/mkw_tender.pkb#L1632-L1677) so‘rovlar kesimida yangilanishi kerak. Alohida namunada 100 dan 40 buyurtma qilib, tender qo‘lda yopilgach 60 ni boshqa tenderga oling. Birinchi buyurtma bekor qilinganda shu 60 ikki marta band bo‘lmasin. «Принято»dagi buyurtma so‘rovda ham, Tender rezervida ham ikki marta ayrilmasin.

## Faqat tahlil qilingan bog‘liqliklar

- **TASK-1161** · 492779. Xaridda aralash markirovka guruhlari uchun tanlov, import 139 va saqlash 137 cheklovi olib tashlanadi. Kodlar satr bo‘yicha. P1–P4 da yetkazib beruvchi filtrini izolyatsiya qilish uchun guruhlarni aralashtirmang.
- **TASK-1148** · 493575, 494090, 494366. Soliq Servis ro‘yxati va kartasida ruxsatli qo‘shimcha xarajat, EHF ma’lumotlarini ko‘chirish, yagona bog‘lanish va takrorni taqiqlash. E1–E4 uchun oddiy xarid va xarajat yetarli.
- **TASK-1153** · izoh yo‘q. EDO orqali xarid sanasi hisob-faktura kuni 00:00:00, yopiq davr alohida masala. Qo‘lda xarid qilish orqali EDOga bog‘liqlikni chetlab o‘ting.

## Keyingi Playwright qamrovi

- [Xarid va kirim](../../tests/test_purchases/flows/receipts.py) · B, I, P uchun `start_purchase`, `open_receipt`, `allocate_expense`. Kiritishdan avval hisob va hujjat identifikatorlarini ajrating. Chegirma, QQS, brutto va SKU ni satrlardan mustaqil hisoblang.
- [Yetkazib beruvchi](../../tests/test_purchases/setup_cases/supplier.py) · `run_prepare_supplier` mahsulotni biriktiradi, S1 uchun mos. S0 uchun [fill_new_supplier](../../tests/test_suppliers/flow_supplier/creation.py) orqali yarating va «ТМЦ»da 0/0 ni tekshiring. [check_accounts](../../tests/test_purchases/flows/supplier_accounts.py) ro‘yxatdagi qarz va avansni tekshiradi. B2 uchun bir sanaga shakllangan o‘zaro hisob-kitob hisobotini ham solishtiring. `apply_advance` ma’lumotni o‘zgartiradi, uni solishtirish uchun chaqirmang.
- [SCN-033](../../tests/test_purchases/test_receipts/business_cases/purchase_request.py) · to‘liq yetkazish ssenariysidan alohida 100 → 90 → 80 oqimi. Qayta urinishda saqlangan raqamni tekshirib dublikatni oldini oling.
- [Xarajat](../../tests/test_purchases/flows/expenses.py) · E uchun haqiqiy Excel yuklamasi, ustun nomidan indeks, Decimal, format va bo‘sh qiymatlarni tekshirish. [Mavjud hisobotlar](../../tests/test_purchases/flows/reports.py) boshqa ko‘rinishlarni ham qamraydi.
- T uchun yangi mustaqil Purchase guruhi, ikkita qabul qilingan so‘rov, QA tasdiqlovchi va mahalliy KP fayli. Har bir statusdan keyin qayta ochib tekshiring. Real vaqt chegaralari uchun oldindan ikki xil muddatli test ma’lumoti tayyorlang.

| Avtotestga ajratish | Tekshiruv va takrorlash tartibi |
|---|---|
| B1–B5 | Serverning bugungi kunidan −8, −7, 0, +1 kunlik to‘lov sanalari. O‘tkazishdan avval va keyin yangi xaridda shartnoma qoldig‘i. Qoralama tahririda shartnomani qayta tanlamay yakuniy qadamdagi nomini tekshiring. |
| I1–I5 | SKUni mahsulot IDsi bo‘yicha, pozitsiyani qatorlar bo‘yicha hisoblang. Bir xil mahsulotga ikki partiya qo‘ying. Kiritish, yig‘ish, olib tashlash, qayta qo‘shish va tahrirdan keyin jamilarni solishtiring. |
| P1–P4 | Taqqoslashda ikki yetkazib beruvchi uchun bitta fayldan foydalaning. Yangi foydalanuvchining birinchi importini sozlamalari avval saqlangan importdan alohida tekshiring. |
| Q1–Q5 | Har status o‘zgarishini qayta ochib tasdiqlang. Asosiy 90 donalik buyurtmani saqlang. Bekor qilish uchun qolgan 10 donadan alohida buyurtma yarating. Kutilgan so‘rov qoldig‘i 10 → 0 → 10. |
| E1–E4 | Jadval sarlavhasidagi birlashtirilgan kataklarni hisobga oling. Qo‘shimcha xarajat turlari ko‘payganda birlik narxi ustuni siljiydi. Hisobda tijoriy yaxlitlash, tekshiruvda son turi va ikki kasrli format muhim. |
| T1–T9 | T3 dan avval shablon borligini tekshiring. U topilmasa T1, T2, T8 ning manba tanlovi va T9 ning o‘zgaruvchilar ro‘yxati mustaqil tekshiriladi. Qolgan qadamlar bloklangan deb qayd etiladi. |
