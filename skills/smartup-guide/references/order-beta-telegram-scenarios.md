# Order Beta — Telegramdagi QA xabarlaridan 23 ta regressiya ssenariysi

Status: user-reported
Verified: pending
Source: «Smartup order taking form 2.0» Telegram guruhi, 2026-11-30. Har bir ssenariy yonidagi vaqt orqali asl xabar va uning rasmini topish mumkin.

Bu hujjat kelajakdagi Playwright testlari uchun. «Kuzatilgan» ustuni guruhda nima yozilganini, oxirgi ustun esa test qaysi natijani tekshirishini bildiradi. Xabarlardan 22 ta tasvirlangan holat va bitta faqat rasmga tayangan tekshiruv olindi. Xtrade relizidan keyingi holati har biri uchun alohida tekshiruv kutadi.

## Mijozni topish va buyurtmani to‘g‘ri mijozga ochish

| № · xabar vaqti | Qanday takrorlanadi | Guruhda kuzatilgan | Autotestda tekshiriladigan natija |
|---|---|---|---|
| 01 · 14:02¹ | «Новый заказ»ni oching. Maydon tashqarisida turib `/` bosing va mijoz nomini yozing. Qidiruvni sichqoncha bilan ham takrorlang. | QA qidiruvga yozolmagan. Developer shu xabarga tuzatilgan deb javob bergan. | Fokus qidiruvga o‘tadi, kiritilgan matn maydonda ko‘rinadi va mos mijoz topiladi. |
| 02 · 14:02¹ | Shu mijoz uchun avvalgi qoralama bo‘lsin. Mijozni tanlab, «Продолжить черновик» taklifi chiqadigan birinchi qadamni oching. | QA ekran rasmini yuborgan. Rasmda mijoz qatorining bir qismi kesilgandek ko‘rinadi. Xabarda aynan qaysi element xato ekani yozilmagan. Developer tuzatilgan deb javob bergan. | Vizual tekshiruv uchun nomzod. Mijoz nomini o‘qish va qoralamani davom ettirish tugmasini bosish mumkinligini tekshiring. Avtomatik rasm taqqoslash uchun avval to‘g‘ri ko‘rinish namunasini tasdiqlang. |
| 03 · 15:08 | «Новый заказ → + Новый клиент» orqali jismoniy shaxs yarating. Ish zonasini belgilang va saqlang. Avtomatik tanlangan mijoz bilan keyingi qadamga o‘ting. | Zona o‘rnida chiziq, shtatlar ro‘yxati bo‘sh. Forma zona va shtat so‘raydi, lekin foydalanuvchi ularni to‘ldira olmaydi. QA eski formada davom eta olgan. | Sinov zonasiga biriktirilgan faol shtat tayyorlang. Yangi mijozning zonasini olish yoki tanlash, mos shtatni belgilash va tovarlar qadamiga o‘tish mumkin bo‘lsin. |
| 04 · 15:18 | Bugungi marshrutga nomlari o‘xshash kamida uchta mijoz qo‘shing. «По маршруту сегодня»da boshida uchinchi turgan mijozning to‘liq nomini yozib, Enter bosing. | Ro‘yxat avvalgi holicha qolgan va buyurtma birinchi mijozga ochilgan. | Tanlangan mijozni noyob kod yoki ID bilan solishtiring. Buyurtmani saqlab qayta ochganda ham aynan qidirilgan mijoz turishi kerak. |
| 05 · 15:19 | Ish zonasidagi yangi mijozni ma’lumotnomada saqlang. Darhol beta formada noyob nomi bilan qidiring. Shu nomni eski formada ham qidiring. | Eski forma mijozni topgan. Beta begona mijozlarni ko‘rsatgan, qaytadan yaratishda esa «Клиент уже существует» degan. Ertalab yaratilgan mijoz ham misol qilingan. | Yangi yozuvni aynan shu kod bilan topib, tanlab, buyurtmani boshlash mumkin. Qidiruvni sun’iy uzoq kutish bilan boshlash bu muammoni yashirishi mumkin. |
| 06 · 15:25 | Faqat sinov mijozida «Ещё заказ этому клиенту» havolasini saqlang. Mijozni nofaol qiling va shu havolani qayta oching. | Texnik xabar va ichki identifikator chiqqan, orqa fonda boshqa mijoz tanlangan. | Mijozdan foydalanib bo‘lmasligi tushunarli ko‘rsatiladi yoki operator mijoz tanlashga qaytadi. U ongli ravishda yangi mijoz tanlamaguncha boshqa mijozga buyurtma ochilmaydi. |

¹ Dastlabki ikki xabar guruhga uzatilgan. 14:02 — developer ularga javob bergan vaqt.

## Mahsulot kiritish va klaviatura

| № · xabar vaqti | Qanday takrorlanadi | Guruhda kuzatilgan | Autotestda tekshiriladigan natija |
|---|---|---|---|
| 07 · 14:57 | «Товары»da mahsulot qo‘shing, miqdorga 2 yozing. Tab bilan «Кейсы»ga o‘ting va Ctrl+Enter bosing. «Примечание» ichida ham takrorlang. | «Кейсы»da hech narsa bo‘lmagan. Izohda yangi satr qo‘shilgan. Bo‘sh joyga bosib olgandan keyin tugmalar ishlagan. | Fokus har ikki maydonda turganda ham «Оплата и доставка» ochiladi. Ortga qaytganda miqdor 2 va izoh matni saqlangan bo‘ladi. |
| 08 · 15:02 | Tahrirda narxi ma’lum mahsulotga −3 kiriting va Tab bosing. Miqdor va summani o‘qing. | −3 ogohlantirishsiz +3 bo‘lgan va uch dona mahsulot puli hisoblangan. QA eski formada ham kuzatgan. | Operator tuzatishi kerak bo‘lgan qiymatni ko‘radi. Forma uning tasdig‘isiz +3 dona sotuv yozmaydi. Keyin 3 kiritilganda summa uch dona bo‘yicha hisoblanadi. |
| 09 · 15:15 | «Товары → Промо»ga sichqoncha va Alt+3 bilan kiring. Ikkala qatordagi bo‘limlarni solishtiring. | Ichkarida «ТМЦ», «Услуга», «Промо» kabi bo‘limlar yana takrorlangan. «Нагрузка», «Рекомендации», «Акции» esa faqat ichki qatorda bo‘lgan. | QA bitta tablar qatorini kutgan. Navigatsiya dizayni tasdiqlangach, takroriy tablar va faqat ichkarida bo‘lgan uch bo‘limga kirish imkonini birga tekshiring. |
| 10 · 15:17 | Qorong‘i mavzuda mijoz tanlash jadvali va buyurtmalar ro‘yxatini oching. Qatorni sichqoncha, so‘ng klaviatura bilan tanlang. | Tanlangan qatorda och fonda oq yozuv bo‘lgan. Nom, sana va summani o‘qish qiyinlashgan. | Har ikkala jadvalda tanlangan qatordagi qiymatlarni o‘qish mumkin. Vizual tekshiruv aynan tanlangan holatga qaratilsin. |

## Ombor qoldig‘i, band qilish va buyurtmani takrorlash

| № · xabar vaqti | Qanday takrorlanadi | Guruhda kuzatilgan | Autotestda tekshiriladigan natija |
|---|---|---|---|
| 11 · 15:10 | Bitta omborda 1 dona erkin qoldiq tayyorlang. Ikki oynada bittadan buyurtmaga 1 dona qo‘shing. Birinchisini saqlab, keyin ikkinchisini saqlang. | Ikkinchisida ichki kod va «свсе» imlo xatosi chiqqan. QA haqiqiy qoldiq 0 bo‘lsa ham xabar va jadvalda 1 qolganini yozgan. | Oxirgi dona faqat bir marta band qilinadi. Ikkinchi oynada yangilangan qoldiq va miqdorni tuzatish sababi tushunarli ko‘rinadi. Yakuniy qoldiqni ombor yozuvi bilan solishtiring. |
| 12 · 15:12 | «Подбор»da qoldig‘i 98,5 bo‘lgan mahsulot uchun «Показывать без остатка»ni yoqing. 100 kiriting va «Забронировать сейчас → Да»ni bosing. | Xabarda 1,5 «Остаток» deb ko‘rsatilgan. Aslida 1,5 — yetishmagan miqdor. Hisob va partiya tafsilotlari ham chiqqan. | Mavjud 98,5 va yetishmagan 1,5 ning ma’nosi to‘g‘ri ko‘rsatiladi. 100 dona band qilinmaydi. Miqdorni ruxsat etilgan qiymatga tuzatib davom etish mumkin. |
| 13 · 15:13 | Yetarli qoldiq bilan «Подбор»da 1 dona kiriting. «Забронировать сейчас → Да»ni bosing va shu ekranda qoling. | Tugma rangi o‘zgargan, o‘chirish belgisi chiqqan. Buyurtma yaratilganini faqat uchinchi qadamda bilish mumkin bo‘lgan. | Amal tugashi bilan foydalanuvchi band qilinganini biladi. Ko‘rsatilgan buyurtma raqami yoki tasdiqni keyingi qadamdagi haqiqiy buyurtma bilan tekshiring. |
| 14 · 17:09 | Mijozning oxirgi buyurtmasi bitta mahsulotdan iborat bo‘lsin. Uning joriy qoldig‘ini 0 qiling. Yangi buyurtmada «Клиент за 6 месяцев → Повторить заказ»ni bosing. | Oldingi buyurtmada qator bor, lekin forma takrorlashga qator yo‘qligini aytgan. Qaysi tovar nega olinmaganini ko‘rsatmagan. | Qaysi mahsulotda qoldiq yo‘qligi ko‘rinadi. Qoldiqli mahsulot bilan alohida nazorat misolida takrorlash ishlaydi. Eski formadagi «Копировать» qoralama yaratishi alohida kuzatuv. |

## Buyurtmani ko‘rish, tahrirlash va tarix

| № · xabar vaqti | Qanday takrorlanadi | Guruhda kuzatilgan | Autotestda tekshiriladigan natija |
|---|---|---|---|
| 15 · 14:59 | Bitta buyurtmaning ma’lum maydonini ketma-ket 2–3 marta turli qiymatlarga o‘zgartiring. Har safar saqlang va «История»ni oching. | Bir saqlashda 2–4 yozuv qo‘shilgan. Ayrimida faqat «Изменение — Обновлен» yozilgan. Qoralama avtosaqlovi ham aralashgan. | Har bir qilingan o‘zgarish uchun maydon, eski va yangi qiymatni topish mumkin. Tekshiruv faqat yozuvlar soniga tayanmasin. |
| 16 · 14:59 | Arxivlash huquqi bor bir rol bilan «Доставлен» buyurtmani oching. Kartadagi «Сменить статус»ni ochib, ayni buyurtma uchun ro‘yxatdagi menyu bilan solishtiring. | Kartada «Архив» yo‘q, ro‘yxatdagi ommaviy amalda va eski formada bor bo‘lgan. | Kartadan arxivlash ko‘zda tutilgani tasdiqlansa, amal mavjud va tanlangach qayta ochilgan buyurtmada «Архив» ko‘rinadi. |
| 17 · 15:01, javob 15:10 | Sinov buyurtmasining saqlangan tahrir havolasini faqat buyurtma identifikatori bilan oching; unda tahrir versiyasi parametri bo‘lmasin. | «Не удалось загрузить» bilan birga «Hashmap:modified_id not found» chiqqan. Javobda yuklash xabarining rasmi bor. | To‘g‘ri buyurtma ochiladi yoki operator tushunarli xabar orqali ro‘yxatga qaytib, buyurtmani tahrirlay oladi. Oddiy tahrir tugmasi nazorat misoli bo‘ladi. |
| 18 · 15:14 | Buyurtma kartasidan «Оплата и доставка → Доставка и документы → Изменить»ni bosing. | Tahrir birinchi qadam «Клиент и условия»dan ochilgan. Operator yana ikki marta keyingiga o‘tgan. | Shu buyurtmaning yetkazish qadami bevosita ochiladi. Yetkazish qiymatini o‘zgartirib saqlaganda o‘zgarish kartada ham ko‘rinadi. |
| 19 · 15:21 | Majburiy aksiyada sotiladigan va bonusga beriladigan mahsulot kodi bir xil bo‘lsin. 5 dona + 1 bonusli buyurtmani saqlang. Sotuvni avval 4, keyin 10 ga o‘zgartirib, har safar saqlang. | Tarixda asosiy va bonus qatorlari bir-biri bilan solishtirilgan. 5 → 4 va 4 → 10 o‘rniga 1 → 4, 4 → 1 kabi yozuvlar chiqqan. | Sotilgan miqdor ketma-ketligi 5 → 4 → 10 ekanini tarixdan o‘qish mumkin. Bonusning olib tashlanishi va qayta qo‘shilishi alohida aniqlanadi. |
| 20 · 15:22 | 10 dona bilan majburiy aksiyaga tushadigan, 4 dona bilan tushmaydigan buyurtma tayyorlang. Tahrirda 10 ni 4 ga almashtirib Tab bosing. | Aksiya qayta hisoblangan, lekin qizil texnik xato oynasi chiqqan. Uni yopgach davom etsa bo‘lgan. | Operator aksiya nega bekor bo‘lganini ko‘radi va saqlay oladi. Qayta ochilganda 4 dona qolishi, bonus olib tashlanishi va summa qayta hisoblanishini tekshiring. |
| 21 · 15:24 | Bir xil profil va filialda ma’lum yuk xati va hisob-faktura shablonlarini tayyorlang. Buyurtmani belgilang va «Накладные» menyusini oching. | Hisob-faktura shablonlari «НАКЛАДНЫЕ» ostida, yuk xatlari «ОТЧЁТЫ» ostida chiqqan. QA eski formadagi guruhlar bilan solishtirgan. | Yuk xati va hisob-faktura o‘z turiga mos guruhdan topiladi. Tanlangan shablon aynan belgilangan buyurtma uchun ochiladi. |

## Excel importi

| № · xabar vaqti | Qanday takrorlanadi | Guruhda kuzatilgan | Autotestda tekshiriladigan natija |
|---|---|---|---|
| 22 · 17:10, muhokama 17:34 | Ikkinchi qadamda «Импорт → Настройки»da kodni 1-, miqdorni 2-ustunga bog‘lang. «Балансовый»ni bo‘sh qoldirib saqlang. Ombor va narx turini tanlab ikki ustunli faylni yuklang. | Sozlama saqlangan, lekin har bir qator Y/N xatosi bilan rad etilgan. Uchinchi ustun bog‘lanib Y yuborilganda QA import o‘tganini yozgan. | Uch misolni farqlang: ustun bog‘lanmagan, bog‘langan katak bo‘sh, katakda aniq Y yoki N bor. Yakuniy qoida tasdiqlangach, import natijasi ham, olingan qoldiq turi ham unga mos tekshirilsin. **Bo‘sh qiymat N bo‘lishi hali kelishilmagan.** |
| 23 · 17:11 | Omborda qoldig‘i 0, tanlangan narx turida narxi 3 000 bo‘lgan mahsulot tayyorlang. Kod, 1 dona va Y bilan Excel qatorini yuklang. | Uchta xabardan biri narx belgilanmaganini aytgan. QA mahsulot narxi borligini va eski importda ham shu holatni ko‘rganini yozgan. | Xabar qoldiq muammosini aniq aytadi. Narxi bor mahsulot «narxi yo‘q» deb belgilanmaydi. Shu narx va ombor bilan qoldiq qo‘shilgach importni nazorat uchun takrorlang. |

## Developer javoblari va reliz

- **14:02–14:03** — dastlabki ikki xabarga developer tuzatilgan deb javob bergan.
- **16:46** — backend ishlari bajarilgani yozilgan. **17:34 va 17:44** da ayrim masalalar yana backendga yo‘naltirilgan. Importda bo‘sh qiymat uchun QA taklifi N. Qoldiq tanlashga ta’siri sababli yakuniy qiymat ochiq qolgan (22).
- **17:44** — developer qoldiq xabaridagi «свсе» yozuvi (11–12), bonus qatorlarini tarixda ajratish uchun kerakli maydonlar (19) va bo‘sh «Балансовый» tekshiruvi (22) haqida yozgan. Yangi mijoz qidiruv indeksiga kech tushishi uchun bazadan qo‘shimcha qidiruv qo‘shilgani aytilgan (05). Bu izohlar sababni tekshirish uchun manba bo‘ladi.
- **18:16** — o‘zgarishlar Xtrade’ga qo‘yilgani xabar qilingan. **19:28–19:39** — keyingi kuni to‘liq sinash va ishlab chiqarish muhitiga chiqarish muhokama qilingan. Ko‘rilgan tarix shu kelishuv bilan tugagan.
- **15:17–16:25** — jamoa avvalgi PDF hisobotlarini ham ulashgan. «Smartup-order-beta.pdf» nomida turli hajmdagi ikkita fayl ko‘ringan. «Smartup-beta.pdf», «Smartup-beta-muammolar.pdf» va 30-noyabrdagi qayta tekshiruv hisoboti ham ulashilgan. Yuqoridagi raqamlar chatda tasvirlangan alohida holatlarni sanaydi.

## Autotest yozishni nimadan boshlash kerak

1. **Noto‘g‘ri buyurtma yoki summa xavfi.** Avval 04 (boshqa mijozga buyurtma), 08 (−3 o‘rniga +3), 11 (oxirgi dona), 19 (sotuv va bonus tarixi) holatlarini oling. Har birida ekrandagi qiymatni saqlangan buyurtma, ombor qoldig‘i yoki tarix bilan solishtiring.
2. **Buyurtma tuzish to‘xtab qoladigan joylar.** Keyin 03 va 05 (yangi mijoz), 12 (yetishmagan qoldiq), 22 va 23 (Excel) bo‘yicha ishlang. 22 uchun bo‘sh qiymatning biznes qoidasini oldin aniqlang.
3. **Mavjud testni kengaytirish.** Ombor, aksiya va status sinovlarini yozishdan oldin tegishli mavjud testlarni ko‘ring. Beta kartasi, klaviatura yoki import oynasidagi harakatni testning o‘zida bajaring. [Ombor](../../../tests/regression/test_orders/test_stock/business_cases/) · [Aksiyalar](../../../tests/regression/test_orders/test_promotions/business_cases/) · [Statuslar](../../../tests/regression/test_orders/test_statuses/business_cases/)
