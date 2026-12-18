# Smartup Online · Tashqi API testlari rejasi

**17.12.2026 · [Smartup Online sinovlari va ochiq natijalar](smartup-api-bosqichlar.md)**

3-bosqichda 34 ta tekshiruvdan 33 tasi o‘tdi. API-14 da V3 huquqi yopiq. 4-bosqichda 7 ta yangi biznes ssenariysi yozildi. API-28, 30, 31, 35, [40](smartup-api-bosqichlar.md#qa-api40-marking) va 41 o‘tdi. API-37 ochiq. Sonli tashqi ID larni solishtirish testi qo‘shilgach, kodda 32 ta biznes ssenariysi va 97 ta metodga 132 ta test bor. [Avvalgi 28 ta tekshiruv](smartup-api-bosqichlar.md#qa-retest) alohida hisoblandi.

**1-bosqich**
5 ta yangi testdan 4 tasi o‘tdi. Markirovka eksportiga kirish yopiq. Har bir test alohida va beshtasi birga tekshirildi.

## 17.12.2026 · Dasturchi javob bergan 11 ta holat

**1-bosqich yakunida 97 ta metod uchun 131 ta test yozilgan edi.** Avval 126 ta edi.
17-dekabrda 1-bosqichda quyidagi 5 ta yangi test Smartup Online’da bajarildi. Dasturchi 16-dekabrda
`upstream/patch` kodini tekshirgan. Serverga qaysi tuzatishlar tushgani alohida tasdiqlanadi.

### Qo‘shilgan 5 ta testning natijasi

- [x] [02 · Mavjud mijoz guruhini yangilash](../tests/api/integrations/smartup/contracts/partners/test_person_group_import.py) — nomi va ichki turi o‘zgaradi, guruh ID si saqlanadi.
- [x] [03 · Shtatni o‘zgartirilgan sana bo‘yicha topish](../tests/api/integrations/smartup/contracts/partners/test_robot_export.py) — yangi shtat bugungi ro‘yxatda bor, kechagi ro‘yxatda yo‘q.
- [x] [04 · Mavjud buyurtmaning noto‘g‘ri qatoriga kod yuborish](../tests/api/integrations/smartup/contracts/orders/test_order_attach_marking_codes.py) — server rad javobida buyurtma ID sini qaytaradi. Buyurtma holati, summasi va qatori saqlanadi.
- [ ] [06 · Mavjud bo‘lmagan buyurtma kodlarini so‘rash](../tests/api/integrations/smartup/contracts/orders/test_marking_code_export.py) — ikki urinishda ham HTTP 403. `use_marking=N`. Ruxsat ochilgach `count=0` va `data=[]` kelishini tekshirish kerak.
- [x] [10 · Mavjud furgonga noma’lum Arca kassasini ulash](../tests/api/integrations/smartup/contracts/logistics/test_logistics_attach_cash_register.py) — server sababini qaytaradi, furgon kassasiz qoladi.

### Qayta tekshiriladigan holatlar

| № | Test nimani tekshiradi | Hali nima kerak |
|---|---|---|
| 01 | Ikki kun bo‘yicha jami tashriflar bir xil. Har kuni yaratilgan tashriflar yig‘indisi ikki kunlik songa teng. | Dasturchi `Aggregated_Export` funksiyasini paketda e’lon qilib, serverga chiqarishi kerak. Bo‘sh filialda sanalar farqini isbotlab bo‘lmaydi. |
| 02 | Yangi guruh yaratish va mavjudini yangilash alohida tekshiriladi. | Yangi guruhni saqlashda server `is_required` qiymatini o‘qishi kerak. |
| 03 | Shtatni matnli kod, ID va sana orqali topish alohida tekshiriladi. | Server matnli kodni son sifatida o‘qishini tuzatish kerak. |
| 04 | Yo‘q buyurtma uchun HTTP 500 xato hisoblanadi. | HTTP 200, bo‘sh `successes` va bitta xatoda buyurtma topilmagani kutiladi. Hujjatga ko‘ra `code` bo‘lmasligi mumkin. Qaytsa, u so‘rovdagi `-1` ga teng bo‘lishi kerak. |
| 05 | V3 ichki va tashqi ID bo‘yicha bir xil sotuvni qaytaradi. API-14 da ikkita turli buyurtma ko‘rsatilsa, `external_id` ustun keladi. | Kompaniyaga «Заказы(v3)» formasini biriktirish, formalarni qayta yaratish va «Экспорт» huquqini berish kerak. |
| 06–07 | Kodsiz buyurtmada ro‘yxat bo‘sh. Noma’lum quti kodi uchun xabarda sabab va aynan shu so‘rovning `external_id` qiymati keladi. | Oddiy filialda `mm` moduli va Marking litsenziyasi kerak. HTTP 403 testni yiqitadi. |
| 08 | Kod ulanib, buyurtma `B#W` holatiga o‘tadi. Buyurtma va kodlar eksportida aynan shu kod va qator qaytishi shart. | Bir dona markirovkali tovar va tizimdagi bir martalik QA kodi kerak. |
| 09 | QA qutisi bir marta ajratiladi. Boshqa hujjat raqami bilan takrorlansa server rad etadi. | Ichki kodli quti kerak. Ichki kodlarning `Usable` holati va qoldiq o‘zgarishi bevosita tekshirilmaydi. |
| 10–11 | QA furgoniga Arca kassasini ulash va ajratishdan so‘ng bog‘lanish qayta o‘qiladi. | `uz` moduli va sinxronlangan Arca sinov kassasi kerak. |

- [x] 97 ta metodda HTTP 200 bilan kelgan `errors` tekshirilishini koddan ko‘rib chiqish. [96 ta metod](../tests/api/integrations/smartup/client.py) va [sessiya ishlatadigan bitta metod](../tests/api/client.py) xatoli javobni ijobiy natija deb qabul qilmaydi. Rad javobini kutadigan testlar uning sababini tekshiradi.
- [x] Yangi 5 ta testni alohida va boshqa tartibda birga bajarib, natijalarni yozish.
- [ ] Avvaldan mavjud, keyin o‘zgargan testlarni tegishli tuzatish va ruxsatlar berilgach alohida tekshirish.

<a id="qa-seeds"></a>
### Markirovka va Arca uchun sinov ma’lumoti

08 va 09 uchun `SMARTUP_QA_MARKINGS` o‘zgaruvchisida lokal JSON fayl yo‘lini ko‘rsating.
Masalan, `test-results/local/qa-markings.json` fayliga quyidagi shaklda faqat QA uchun ajratilgan qiymatlarni kiriting.
Faqat bitta test tayyor bo‘lsa, ikkinchi bo‘limni olib tashlash mumkin.

```json
{
  "company_code": "autotest",
  "filial_id": "<API setup filial ID si>",
  "qa_only": true,
  "order": {
    "deal_id": "<buyurtma ID si>",
    "product_unit_id": "<qator ID si>",
    "delivery_number": "QA<buyurtma raqami>",
    "serial": "<tizimga kiritilgan dona kodi>"
  },
  "aggregate": {
    "warehouse_code": "<QA ombor kodi>",
    "parent": "<quti kodi>",
    "children": ["<shu quti ichidagi dona kodi>"]
  }
}
```

- **08.** `B#N` holatida, `with_marking=Y`, `marking_attaching_method=O` bo‘lgan bitta qatorli, bir donalik QA buyurtmasi kerak. Unda avvaldan kod bo‘lmasin. Kodni ulash buyurtma holatini o‘zgartiradi.
- **09.** Quti va ichidagi kodlar avvaldan QA tizimida bog‘langan bo‘lishi kerak. Fayldagi ro‘yxat bu bog‘lanishni yaratmaydi. 08 dagi kodni bu yerda ishlatmang.
- Ikkala amal ham bir martalik. Yozish so‘rovidan oldin kodning xeshi lokal saqlanadi. Javob uzilsa ham shu ish papkasida o‘sha kod avtomatik qayta yuborilmaydi. Yangi sinovga yangi ma’lumot ajrating.
- **10–11.** Arca sinov akkauntidan yuklangan kassa nomi `QA<setup kodi>` bo‘lishi kerak. `is_self_shipment=N` va kassa boshqa furgonga ulanmagan bo‘lishi shart. Kerak bo‘lsa `SMARTUP_QA_ARCA_COURIER_ID` orqali aynan shu kuryer UUID sini belgilang. Test Arca bilan sinxronlashni boshlamaydi. Faqat o‘zi ulagan kassani ajratadi.

## 16.12.2026 · Avvalgi sinov natijalari

16.12.2026 · `autotest` · `filial-pw378418` · filial ID `23020156` · Admin

### 97 ta tashqi API metodi bo‘yicha natija

**126 ta testdan 114 tasi o‘tdi, 8 tasi o‘tmadi, 4 tasi uchun sinov sharoiti yetishmadi.** Har bir testning oxirgi natijasi bir marta sanaldi. Faqat HTTP orqali [metod testlari](../tests/api/integrations/smartup/contracts) bajarildi. UI regressiyasi va 25 ta alohida biznes ssenariysi ishga tushirilmadi.

| Testlar | Jami | O‘tdi | O‘tmadi | Sharoit yo‘q |
|---|---:|---:|---:|---:|
| Dastlabki testlar, tuzatishlardan so‘ng | 109 | 101 | 8 | 0 |
| Yangi ijobiy holatlar | 17 | 13 | 0 | 4 |
| **Jami** | **126** | **114** | **8** | **4** |

Birinchi to‘liq urinishda 88 ta test o‘tdi. 19 ta testda tekshiruv, 2 tasida tayyorlov muvaffaqiyatsiz tugadi. Shu 21 ta testning hammasi qayta bajarildi va 13 tasi o‘tdi. **97 ta metoddan 87 tasida barcha yozilgan testlar o‘tdi.** 3 tasida ayrim testlar o‘tdi, 7 tasida o‘tgan test yo‘q. Sinovlar barcha mumkin bo‘lgan biznes vaziyatlarini qamramaydi.

### O‘tmagan 8 ta test

Quyidagi to‘rtta javobni API tomonda tekshirish kerak. Qayta urinishda ham takrorlandi.

- [ ] [Tashriflar bo‘yicha jami son](https://api.greenwhite.uz/#/documents-sale/visit-aggregated-export) · `visit:aggregated_export`. Filial ID si va `from`, `to` uchun `16/12/2026` yuborildi. Jami va yangi tashriflar soni o‘rniga HTTP 500 va `PLS-00302: AGGREGATED_EXPORT must be declared` qaytdi.
- [ ] [Mijoz guruhini yaratish](https://api.greenwhite.uz/#/references/persons-group-import) · `person_group$import`. Yangi guruh kodi, nomi, `person_kind=L`, ichki turi va `is_required=N` yuborildi. API `ORA-20999: mr_person_groups null value is_required` qaytardi. Shu ma’lumotlarni tayyorlov API si orqali alohida saqlash, eksport va ikkala ro‘yxat testi o‘tdi.
- [ ] [Shtatni kodi bilan topish](https://api.greenwhite.uz/#/references/robot-export) · `robot$export`. Faqat `{"code":"c_rb_pw378418"}` yuborilganda HTTP 400, `A02-24-122` va sana formati xato degan javob keldi. So‘rovda sana yo‘q. Shu shtat ID bilan topildi.
- [ ] [Mavjud bo‘lmagan buyurtmaga markirovka biriktirish](https://api.greenwhite.uz/#/documents-sale/order-attach-marking-codes) · `order$import_order_marking_codes`. `deal_id=-1`, `product_unit_id=-1` va bitta sinov kodi yuborildi. Xato sababi `errors` ichida qaytishi kutilgan. HTTP 500 va `Gmap:code not found` keldi. [Yangilangan testda ham HTTP 500 takrorlandi](smartup-api-bosqichlar.md#qa-api40-marking).

Dastlab to‘rtta testda kirish rad etilgan edi. Qayta tekshirilganda uchta forma yopiq qoldi. Qaytarish sababi eksportiga sessiya orqali kirildi.

- [ ] [Markirovka kodlari eksporti](https://api.greenwhite.uz/#/documents-sale/marking-code-export) · `marking_code$export` so‘roviga HTTP 403 qaytdi. Markirovkasiz buyurtmada bo‘sh ro‘yxat qaytishini tekshirib bo‘lmadi.
- [ ] [V3 buyurtma eksporti](https://api.greenwhite.uz/#/api-v2-sale/order-v3-export) · `trade/api/v3/tdeal/order$export` yangi QA buyurtmasining ID si bilan HTTP 403 qaytardi.
- [ ] [Markirovkani ajratish](https://api.greenwhite.uz/#/documents-warehouse/marking-disaggregation) · `marking_disaggregation$disaggregate` so‘roviga HTTP 403 qaytdi. Noma’lum kod bo‘yicha rad sababi tekshirilmadi.
- [x] [Qaytarish sababi eksporti](https://api.greenwhite.uz/#/references/return-reason-export) · API serverida sessiya ochilgach mavjud kod bo‘yicha eksport o‘tdi. [Noma’lum kod bilan ID va ID siz tekshiruvlar o‘tdi](smartup-api-bosqichlar.md#qa-api40-marking).

### Yangi 17 ta ijobiy holat

- [ ] [Aynan shu buyurtma qatoriga bitta QA kodi yoziladi](../tests/api/integrations/smartup/contracts/orders/test_order_attach_marking_codes.py) · Markirovka yoqilgan filial kerak.
- [ ] [Faqat yangi kirimdagi bir martalik QA kodini ajratish](../tests/api/integrations/smartup/contracts/warehouse/test_marking_disaggregation.py) · Markirovka yoqilgan filial kerak.
- [x] [Uskuna ko‘chirish hujjati yangi holatda saqlanadi](../tests/api/integrations/smartup/contracts/equipment/test_equipment_movement_import.py).
- [x] [Uskuna ko‘chirish hujjati bekor qilinadi](../tests/api/integrations/smartup/contracts/equipment/test_equipment_movement_change_status.py).
- [x] [O‘rnatish arizasi yangi holatda saqlanadi](../tests/api/integrations/smartup/contracts/equipment/test_equipment_request_import.py).
- [x] [O‘rnatish arizasi bekor qilinadi](../tests/api/integrations/smartup/contracts/equipment/test_equipment_request_change_status.py).
- [x] [Yangi buyurtmani shu filialdagi ekspeditor marshrutiga bog‘lash](../tests/api/integrations/smartup/contracts/logistics/test_logistics_import.py).
- [ ] [Alohida QA furgoniga kassani ulash](../tests/api/integrations/smartup/contracts/logistics/test_logistics_attach_cash_register.py) · Arca kuryer ID si kerak.
- [ ] [Alohida QA furgoniga kassani ulab ajratish](../tests/api/integrations/smartup/contracts/logistics/test_logistics_detach_cash_register.py) · Arca kuryer ID si kerak.
- [x] [Ishlab chiqarish qoralamasi o‘sha ID bilan yangilanadi](../tests/api/integrations/smartup/contracts/accounting/test_init_manufacture_balance_import.py).
- [x] [Alohida QA xodimiga bitta ish haqi hujjati yoziladi](../tests/api/integrations/smartup/contracts/accounting/test_payroll_book_import.py).
- [x] [Tovar o‘z o‘lchov birligida saqlanadi](../tests/api/integrations/smartup/contracts/products/test_inventory_import.py).
- [x] [Xizmat o‘z o‘lchov birligida saqlanadi](../tests/api/integrations/smartup/contracts/products/test_service_import.py).
- [x] [Yuklangan rasm faqat yangi QA mahsulotiga birikadi](../tests/api/integrations/smartup/contracts/products/test_product_photo_import.py).
- [x] [Yangi shtat faqat berilgan QA zonasiga birikadi](../tests/api/integrations/smartup/contracts/partners/test_robot_import.py).
- [x] [ID bo‘yicha aynan tayyorlangan shtat qaytadi](../tests/api/integrations/smartup/contracts/partners/test_robot_export.py).
- [x] [Yangi mijozga shartnoma yoziladi va kod bilan topiladi](../tests/api/integrations/smartup/contracts/partners/test_contract_import.py).

**4 ta sinovning shartlari**

Markirovka bo‘yicha ikki sinov `use_marking=N` sababli to‘xtadi. Arca kassasi bo‘yicha ikki sinovga provayder bergan `courier_id` va shu filialga tegishli, boshqa furgonga bog‘lanmagan `QA378418` nomli kassa kerak. Arca ro‘yxatida 0 ta kassa bor. Mahalliy Arca ERP yozuviga provayder ID si berilmaydi. Sinov real chek yubormaydi.

### Testdagi tuzatishlar va qayta tekshiruv

- [x] `api_contract` belgisi metod testlarini ajratadi. 17-dekabrdan Smartup metodlari va biznes ssenariylarida bitta xato keyingi testni avtomatik tashlab ketmaydi. `-x` va `--maxfail` amal qiladi.
- [x] Noma’lum uskuna uchun `A02-24-003` va aynan yuborilgan kod tekshiriladi. Shartnomada noma’lum mijozga HTTP 400, `A02-24-008` va mijoz kodi kutiladi. Tovar va xizmat uchun o‘lchov birligi kodi maydon uzunligiga moslandi.
- [x] [Mijoz turi filtrida](https://api.greenwhite.uz/#/api-v2-list/person-type-list) hujjatdagi qoidaga ko‘ra `person_group_ids` ichiga tur ID si yuboriladi. Qaytgan tur kodi va guruhi solishtiriladi.
- [x] Uskuna qoldig‘i testida alohida seriya yaratiladi va egasi tekshiriladi. Xizmat bosh katalogdan QA filialining to‘plamiga bog‘lanadi. Ish haqi uchun alohida operatsiya turi va QA xodimi, mahsulot rasmi uchun haqiqiy PNG fayli tayyorlanadi.
- [x] Narx importi bir xil narx turi va summa bilan ikkita kodni tekshiradi. Mavjud tovar `GQAeca68970216c` uchun 12 500 so‘m eksportda tasdiqlandi. Noma’lum `QAf6c260a28eae` rad etildi, yangi tovar ochilmadi. Smartup bu kod uchun `ORA-01403: no data found` qaytardi. Eksport vaqtincha bo‘sh bo‘lsa, ko‘pi bilan 3 marta o‘qiladi. Import takrorlanmaydi.
- [x] Uskuna sozlamasi avvalgi `N` holatiga qaytdi. Tekshiruvda yaratilgan, ishlatilmagan mahalliy kassa yozuvlari №12189 va №12190 olib tashlandi. Qoldiq 0 ta. Boshqa sintetik QA ma’lumotlari va hujjatlari filialda qoladi.
- [x] ERP litsenziyasi `162430` har ishga tushirishda vaqtincha `23020157` hisobiga o‘tdi va `23024892` hisobiga qaytdi. Yakuniy alohida tekshiruvda yagona egasi `23024892` edi.

### Modullar bo‘yicha yakuniy natija

| Metod testlari | Funksiyalar | Metod va fayl soni | Testlar | O‘tdi | O‘tmadi | Sharoit yo‘q |
|---|---|---:|---:|---:|---:|---:|
| [Buyurtma va qaytarim](../tests/api/integrations/smartup/contracts/orders) | [orders.py](../tests/api/integrations/smartup/methods/orders.py) | 9 | 13 | 9 | 3 | 1 |
| [Tashrif](../tests/api/integrations/smartup/contracts/visits) | [visits.py](../tests/api/integrations/smartup/methods/visits.py) | 7 | 7 | 6 | 1 | 0 |
| [Ombor va xarid](../tests/api/integrations/smartup/contracts/warehouse) | [warehouse.py](../tests/api/integrations/smartup/methods/warehouse.py) | 23 | 30 | 28 | 1 | 1 |
| [To‘lov, kassa va bank](../tests/api/integrations/smartup/contracts/finance) | [finance.py](../tests/api/integrations/smartup/methods/finance.py) | 8 | 10 | 10 | 0 | 0 |
| [Uskuna](../tests/api/integrations/smartup/contracts/equipment) | [equipment.py](../tests/api/integrations/smartup/methods/equipment.py) | 7 | 11 | 11 | 0 | 0 |
| [Logistika](../tests/api/integrations/smartup/contracts/logistics) | [logistics.py](../tests/api/integrations/smartup/methods/logistics.py) | 4 | 7 | 5 | 0 | 2 |
| [Boshlang‘ich qoldiq va ish haqi](../tests/api/integrations/smartup/contracts/accounting) | [accounting.py](../tests/api/integrations/smartup/methods/accounting.py) | 2 | 4 | 4 | 0 | 0 |
| [Tovar va narx](../tests/api/integrations/smartup/contracts/products) | [products.py](../tests/api/integrations/smartup/methods/products.py) | 13 | 17 | 17 | 0 | 0 |
| [Kontragent, zona va shtat](../tests/api/integrations/smartup/contracts/partners) | [partners.py](../tests/api/integrations/smartup/methods/partners.py) | 14 | 17 | 14 | 3 | 0 |
| [V2 ro‘yxatlari](../tests/api/integrations/smartup/contracts/lists) | [lists.py](../tests/api/integrations/smartup/methods/lists.py) | 9 | 9 | 9 | 0 | 0 |
| [Aksiya](../tests/api/integrations/smartup/contracts/campaigns) | [campaigns.py](../tests/api/integrations/smartup/methods/campaigns.py) | 1 | 1 | 1 | 0 | 0 |
| **Jami** | **11 modul** | **97** | **126** | 114 | 8 | 4 |

### Ishga tushirish tarixi

Birinchi qator barcha 109 ta dastlabki testni qamraydi. Keyingi qatorlarda yangi, tuzatilgan yoki qayta tekshirilgan testlar bor. Qatorlar qo‘shilmaydi. JUnit havolalari test bajarilgan kompyuterdagi mahalliy natijalarni ochadi.

| JUnit | Testlar | O‘tdi | O‘tmadi | Tayyorlovda xato | Sharoit yo‘q |
|---|---:|---:|---:|---:|---:|
| [methods](../test-results/api/contracts-1612/methods/results.xml) | 109 | 88 | 19 | 2 | 0 |
| [retry1](../test-results/api/contracts-1612/retry1/results.xml) | 39 | 15 | 20 | 2 | 2 |
| [retry2](../test-results/api/contracts-1612/retry2/results.xml) | 13 | 2 | 11 | 0 | 0 |
| [retry3](../test-results/api/contracts-1612/retry3/results.xml) | 12 | 6 | 6 | 0 | 0 |
| [retry4](../test-results/api/contracts-1612/retry4/results.xml) | 6 | 4 | 2 | 0 | 0 |
| [retry5](../test-results/api/contracts-1612/retry5/results.xml) | 5 | 2 | 3 | 0 | 0 |
| [retry6](../test-results/api/contracts-1612/retry6/results.xml) | 7 | 5 | 0 | 0 | 2 |

<details>
<summary>126 ta test bo‘yicha dastlabki va oxirgi natijalar</summary>

Har bir qatordagi havola test fayliga olib boradi. Oxirgi ustunda shu test oxirgi marta qaysi bosqichda bajarilgani yozilgan.

| Test | Tekshiruv | Birinchi 109 | Oxirgi natija | Bosqich |
|---|---|---|---|---|
| [order_import_draft](../tests/api/integrations/smartup/contracts/orders/test_order_import.py) | Qoralama importi bitta ID qaytaradi | O‘tdi | O‘tdi | methods |
| [order_import_unknown_product](../tests/api/integrations/smartup/contracts/orders/test_order_import.py) | Noma’lum mahsulot bilan buyurtma saqlanmaydi | O‘tdi | O‘tdi | methods |
| [order_export_by_id](../tests/api/integrations/smartup/contracts/orders/test_order_export.py) | ID filtri aynan bitta sotuvni qaytaradi | O‘tdi | O‘tdi | methods |
| [order_export_unknown_id](../tests/api/integrations/smartup/contracts/orders/test_order_export.py) | Noma’lum tashqi ID bo‘yicha bo‘sh ro‘yxat | O‘tdi | O‘tdi | methods |
| [order_change_status](../tests/api/integrations/smartup/contracts/orders/test_order_change_status.py) | Qoralamadan yangi holatga o‘tish | O‘tdi | O‘tdi | methods |
| [order_attach_data_unknown_vehicle](../tests/api/integrations/smartup/contracts/orders/test_order_attach_data.py) | Noma’lum transportni biriktirish rad etiladi | O‘tdi | O‘tdi | methods |
| [order_attach_data_note](../tests/api/integrations/smartup/contracts/orders/test_order_attach_data.py) | Izoh saqlanganda buyurtma summasi va statusi saqlanadi | O‘tdi | O‘tdi | methods |
| [order_attach_marking_codes](../tests/api/integrations/smartup/contracts/orders/test_order_attach_marking_codes.py) | Mavjud bo‘lmagan buyurtmaga markirovka biriktirilmaydi | O‘tmadi | O‘tmadi | retry5 |
| [order_attach_marking_codes_attach](../tests/api/integrations/smartup/contracts/orders/test_order_attach_marking_codes.py) | Aynan shu buyurtma qatoriga bitta QA kodi yoziladi | Yangi | Sharoit yo‘q | retry1 |
| [marking_code_export](../tests/api/integrations/smartup/contracts/orders/test_marking_code_export.py) | Markirovkasiz tovar kodlar ro‘yxatini bo‘sh qaytaradi | O‘tmadi | O‘tmadi | retry1 |
| [return_import](../tests/api/integrations/smartup/contracts/orders/test_return_import.py) | Bitta qaytarim qoralamasini yozish | O‘tdi | O‘tdi | methods |
| [return_export](../tests/api/integrations/smartup/contracts/orders/test_return_export.py) | Qaytarim asl sotuvga bog‘liq | O‘tdi | O‘tdi | methods |
| [visit_export](../tests/api/integrations/smartup/contracts/visits/test_visit_export.py) | Tashriflar bugungi sanaga tegishli | O‘tdi | O‘tdi | methods |
| [visit_aggregated_export](../tests/api/integrations/smartup/contracts/visits/test_visit_aggregated_export.py) | Filialdagi tashriflarning umumiy va yangi soni | O‘tmadi | O‘tmadi | retry1 |
| [branch_movement_import](../tests/api/integrations/smartup/contracts/warehouse/test_branch_movement_import.py) | Qoralamani boshqa filialga yaratish | O‘tdi | O‘tdi | methods |
| [branch_movement_export](../tests/api/integrations/smartup/contracts/warehouse/test_branch_movement_export.py) | Ikki filial va hujjat ID si mos | O‘tdi | O‘tdi | methods |
| [branch_movement_change_status](../tests/api/integrations/smartup/contracts/warehouse/test_branch_movement_change_status.py) | Qoralama bekor qilinadi | O‘tdi | O‘tdi | methods |
| [movement_import_zero_quantity](../tests/api/integrations/smartup/contracts/warehouse/test_movement_import.py) | Nol miqdorli ichki ko‘chirish rad etiladi | O‘tdi | O‘tdi | methods |
| [movement_import_complete](../tests/api/integrations/smartup/contracts/warehouse/test_movement_import.py) | Yakunlangan ko‘chirish 10 donani 6 va 4 ga ajratadi | O‘tdi | O‘tdi | methods |
| [movement_export](../tests/api/integrations/smartup/contracts/warehouse/test_movement_export.py) | Ichki ko‘chirishning qatorlari va omborlari mos | O‘tdi | O‘tdi | methods |
| [stocktaking_import_ambiguous_quantity](../tests/api/integrations/smartup/contracts/warehouse/test_stocktaking_import.py) | Sanoqda ikkita miqdor birga yuborilmaydi | O‘tdi | O‘tdi | methods |
| [stocktaking_import_shortage](../tests/api/integrations/smartup/contracts/warehouse/test_stocktaking_import.py) | Sanoq hujjati ombor qoldig‘ini 10 dan 9 ga tushiradi | O‘tdi | O‘tdi | methods |
| [stocktaking_export](../tests/api/integrations/smartup/contracts/warehouse/test_stocktaking_export.py) | Sanoq qoldiqdan bir dona farqni ko‘rsatadi | O‘tdi | O‘tdi | methods |
| [writeoff_import](../tests/api/integrations/smartup/contracts/warehouse/test_writeoff_import.py) | Chiqim 2 donaga kamaytiradi | O‘tdi | O‘tdi | methods |
| [writeoff_export](../tests/api/integrations/smartup/contracts/warehouse/test_writeoff_export.py) | Eksportdagi chiqim raqami va qatori | O‘tdi | O‘tdi | methods |
| [supplier_return_import](../tests/api/integrations/smartup/contracts/warehouse/test_supplier_return_import.py) | Yetkazib beruvchiga qaytarish qoralamasi | O‘tdi | O‘tdi | methods |
| [supplier_return_export](../tests/api/integrations/smartup/contracts/warehouse/test_supplier_return_export.py) | Yetkazib beruvchi va xaridga bog‘langan qaytarim | O‘tdi | O‘tdi | methods |
| [input_import_partial](../tests/api/integrations/smartup/contracts/warehouse/test_input_import.py) | Xaridning 6 donasini kirim qilish | O‘tdi | O‘tdi | methods |
| [input_import_invalid_status](../tests/api/integrations/smartup/contracts/warehouse/test_input_import.py) | X statusi omborni o‘zgartirmaydi | O‘tdi | O‘tdi | methods |
| [input_export](../tests/api/integrations/smartup/contracts/warehouse/test_input_export.py) | Kirim bilan xarid qatorini bog‘lash | O‘tdi | O‘tdi | methods |
| [purchase_import_no_input](../tests/api/integrations/smartup/contracts/warehouse/test_purchase_import.py) | Xarid omborsiz yuborilganda kirim bo‘lmaydi | O‘tdi | O‘tdi | methods |
| [purchase_import_bad_status](../tests/api/integrations/smartup/contracts/warehouse/test_purchase_import.py) | Noma’lum xarid statusi rad etiladi | O‘tdi | O‘tdi | methods |
| [purchase_export](../tests/api/integrations/smartup/contracts/warehouse/test_purchase_export.py) | Xarid ID si va narxni qayta o‘qish | O‘tdi | O‘tdi | methods |
| [extra_cost_import](../tests/api/integrations/smartup/contracts/warehouse/test_extra_cost_import.py) | Xarajatga bir marta ruxsat beriladi | O‘tdi | O‘tdi | methods |
| [extra_cost_export](../tests/api/integrations/smartup/contracts/warehouse/test_extra_cost_export.py) | Xarajatning summasi va tovar qatori | O‘tdi | O‘tdi | methods |
| [warehouse_import](../tests/api/integrations/smartup/contracts/warehouse/test_warehouse_import.py) | Alohida QA omborini bir zonaga bog‘lash | O‘tdi | O‘tdi | methods |
| [warehouse_export](../tests/api/integrations/smartup/contracts/warehouse/test_warehouse_export.py) | Asosiy omborni ID orqali topish | O‘tdi | O‘tdi | methods |
| [marking_disaggregation](../tests/api/integrations/smartup/contracts/warehouse/test_marking_disaggregation.py) | Noma’lum markirovkani ajratish rad etiladi | O‘tmadi | O‘tmadi | retry1 |
| [marking_disaggregation_new_lot](../tests/api/integrations/smartup/contracts/warehouse/test_marking_disaggregation.py) | Faqat yangi kirimdagi bir martalik QA kodini ajratish | Yangi | Sharoit yo‘q | retry1 |
| [cashin_import](../tests/api/integrations/smartup/contracts/finance/test_cashin_import.py) | To‘lov summasi mijoz qarzini kamaytiradi | O‘tdi | O‘tdi | methods |
| [cashin_export](../tests/api/integrations/smartup/contracts/finance/test_cashin_export.py) | To‘lov kodi bo‘yicha mijoz va summa | O‘tdi | O‘tdi | methods |
| [cashin_offsetting_cancel](../tests/api/integrations/smartup/contracts/finance/test_cashin_offsetting_cancel.py) | To‘lov bog‘lanishini ikkinchi marta bekor qilib bo‘lmaydi | O‘tdi | O‘tdi | methods |
| [cash_operation_import_invalid_amount](../tests/api/integrations/smartup/contracts/finance/test_cash_operation_import.py) | Yaroqsiz summa jurnalni o‘zgartirmaydi | O‘tdi | O‘tdi | methods |
| [cash_operation_import_income](../tests/api/integrations/smartup/contracts/finance/test_cash_operation_import.py) | Kassa jurnalida kirim bir marta ko‘rinadi | O‘tdi | O‘tdi | methods |
| [cash_operation_export](../tests/api/integrations/smartup/contracts/finance/test_cash_operation_export.py) | Operatsiyaning ID si va summasi mos | O‘tdi | O‘tdi | methods |
| [bank_operation_import_invalid_amount](../tests/api/integrations/smartup/contracts/finance/test_bank_operation_import.py) | Yaroqsiz summa jurnalni o‘zgartirmaydi | O‘tdi | O‘tdi | methods |
| [bank_operation_import_income](../tests/api/integrations/smartup/contracts/finance/test_bank_operation_import.py) | Bank jurnalida kirim bir marta ko‘rinadi | O‘tdi | O‘tdi | methods |
| [bank_operation_export](../tests/api/integrations/smartup/contracts/finance/test_bank_operation_export.py) | Operatsiyaning ID si va summasi mos | O‘tdi | O‘tdi | methods |
| [equipment_movement_import](../tests/api/integrations/smartup/contracts/equipment/test_equipment_movement_import.py) | Noma’lum uskuna hujjati rad etiladi | O‘tmadi | O‘tdi | retry1 |
| [equipment_movement_import_create](../tests/api/integrations/smartup/contracts/equipment/test_equipment_movement_import.py) | Uskuna ko‘chirish hujjati yangi holatda saqlanadi | Yangi | O‘tdi | retry6 |
| [equipment_movement_export](../tests/api/integrations/smartup/contracts/equipment/test_equipment_movement_export.py) | Sana oralig‘i va takrorlanmagan ID lar | O‘tdi | O‘tdi | methods |
| [equipment_movement_change_status](../tests/api/integrations/smartup/contracts/equipment/test_equipment_movement_change_status.py) | Noma’lum ID statusni o‘zgartirmaydi | O‘tdi | O‘tdi | retry1 |
| [equipment_movement_change_status_cancel](../tests/api/integrations/smartup/contracts/equipment/test_equipment_movement_change_status.py) | Uskuna ko‘chirish hujjati bekor qilinadi | Yangi | O‘tdi | retry6 |
| [equipment_request_import](../tests/api/integrations/smartup/contracts/equipment/test_equipment_request_import.py) | Noma’lum uskuna hujjati rad etiladi | O‘tmadi | O‘tdi | retry1 |
| [equipment_request_import_create](../tests/api/integrations/smartup/contracts/equipment/test_equipment_request_import.py) | O‘rnatish arizasi yangi holatda saqlanadi | Yangi | O‘tdi | retry6 |
| [equipment_request_export](../tests/api/integrations/smartup/contracts/equipment/test_equipment_request_export.py) | Sana oralig‘i va takrorlanmagan ID lar | O‘tdi | O‘tdi | methods |
| [equipment_balance_export](../tests/api/integrations/smartup/contracts/equipment/test_equipment_balance_export.py) | Uskuna qoldig‘i bitta seriya va egasi bilan qaytadi | O‘tdi | O‘tdi | retry6 |
| [equipment_request_change_status](../tests/api/integrations/smartup/contracts/equipment/test_equipment_request_change_status.py) | Noma’lum ID statusni o‘zgartirmaydi | O‘tmadi | O‘tdi | retry1 |
| [equipment_request_change_status_cancel](../tests/api/integrations/smartup/contracts/equipment/test_equipment_request_change_status.py) | O‘rnatish arizasi bekor qilinadi | Yangi | O‘tdi | retry6 |
| [logistics_import](../tests/api/integrations/smartup/contracts/logistics/test_logistics_import.py) | Noma’lum transportga buyurtma biriktirilmaydi | O‘tdi | O‘tdi | methods |
| [logistics_import_new_order](../tests/api/integrations/smartup/contracts/logistics/test_logistics_import.py) | Yangi buyurtmani shu filialdagi ekspeditor marshrutiga bog‘lash | Yangi | O‘tdi | retry1 |
| [logistics_export](../tests/api/integrations/smartup/contracts/logistics/test_logistics_export.py) | Yetkazish sanasi bo‘yicha logistika hujjatlari | O‘tdi | O‘tdi | methods |
| [logistics_attach_cash_register](../tests/api/integrations/smartup/contracts/logistics/test_logistics_attach_cash_register.py) | Mavjud bo‘lmagan transport ID si rad etiladi | O‘tdi | O‘tdi | methods |
| [logistics_attach_cash_register_qa_van](../tests/api/integrations/smartup/contracts/logistics/test_logistics_attach_cash_register.py) | Alohida QA furgoniga kassani ulash | Yangi | Sharoit yo‘q | retry6 |
| [logistics_detach_cash_register](../tests/api/integrations/smartup/contracts/logistics/test_logistics_detach_cash_register.py) | Mavjud bo‘lmagan transport ID si rad etiladi | O‘tdi | O‘tdi | methods |
| [logistics_detach_cash_register_qa_van](../tests/api/integrations/smartup/contracts/logistics/test_logistics_detach_cash_register.py) | Alohida QA furgoniga kassani ulab ajratish | Yangi | Sharoit yo‘q | retry6 |
| [init_manufacture_balance_import](../tests/api/integrations/smartup/contracts/accounting/test_init_manufacture_balance_import.py) | Mavjud bo‘lmagan omborga boshlang‘ich qoldiq yozilmaydi | O‘tdi | O‘tdi | methods |
| [init_manufacture_balance_import_draft](../tests/api/integrations/smartup/contracts/accounting/test_init_manufacture_balance_import.py) | Ishlab chiqarish qoralamasi o‘sha ID bilan yangilanadi | Yangi | O‘tdi | retry1 |
| [payroll_book_import](../tests/api/integrations/smartup/contracts/accounting/test_payroll_book_import.py) | Noma’lum xodim hisobiga ish haqi yozilmaydi | O‘tmadi | O‘tdi | retry3 |
| [payroll_book_import_save](../tests/api/integrations/smartup/contracts/accounting/test_payroll_book_import.py) | Alohida QA xodimiga bitta ish haqi hujjati yoziladi | Yangi | O‘tdi | retry3 |
| [inventory_import](../tests/api/integrations/smartup/contracts/products/test_inventory_import.py) | Noma’lum o‘lchov birligi rad etiladi | O‘tmadi | O‘tdi | retry1 |
| [inventory_import_save](../tests/api/integrations/smartup/contracts/products/test_inventory_import.py) | Tovar o‘z o‘lchov birligida saqlanadi | Yangi | O‘tdi | retry1 |
| [inventory_export](../tests/api/integrations/smartup/contracts/products/test_inventory_export.py) | Kod bo‘yicha aynan tayyorlangan mahsulot topiladi | O‘tdi | O‘tdi | methods |
| [product_price_import_unknown_item](../tests/api/integrations/smartup/contracts/products/test_product_price_import.py) | Mavjud bo‘lmagan mahsulotga narx yozilmaydi | O‘tmadi | O‘tdi | retry5 |
| [product_price_import_save](../tests/api/integrations/smartup/contracts/products/test_product_price_import.py) | Yangi mahsulot narxi eksportda mos keladi | O‘tmadi | O‘tdi | retry5 |
| [product_price_export](../tests/api/integrations/smartup/contracts/products/test_product_price_export.py) | So‘mdagi narx turi va 7 000 so‘mlik katalog narxi | O‘tdi | O‘tdi | methods |
| [price_type_import](../tests/api/integrations/smartup/contracts/products/test_price_type_import.py) | Yangi sotuv narxi turi so‘mda saqlanadi | O‘tdi | O‘tdi | methods |
| [price_type_export](../tests/api/integrations/smartup/contracts/products/test_price_type_export.py) | Narx turlari sahifasida tanlangan ustunlar qaytadi | O‘tdi | O‘tdi | methods |
| [service_import](../tests/api/integrations/smartup/contracts/products/test_service_import.py) | Noma’lum o‘lchov birligi rad etiladi | O‘tmadi | O‘tdi | retry1 |
| [service_import_save](../tests/api/integrations/smartup/contracts/products/test_service_import.py) | Xizmat o‘z o‘lchov birligida saqlanadi | Yangi | O‘tdi | retry4 |
| [service_export](../tests/api/integrations/smartup/contracts/products/test_service_export.py) | Begona xizmat kodi bilan barcha xizmatlar qaytib ketmaydi | O‘tdi | O‘tdi | methods |
| [product_group_import](../tests/api/integrations/smartup/contracts/products/test_product_group_import.py) | Mahsulot guruhi ichki turi bilan saqlanadi | O‘tdi | O‘tdi | methods |
| [product_group_export](../tests/api/integrations/smartup/contracts/products/test_product_group_export.py) | Mahsulot guruhi kod bilan topiladi | O‘tdi | O‘tdi | methods |
| [producer_import](../tests/api/integrations/smartup/contracts/products/test_producer_import.py) | Alohida yuridik shaxs ishlab chiqaruvchi sifatida saqlanadi | O‘tdi | O‘tdi | methods |
| [producer_export](../tests/api/integrations/smartup/contracts/products/test_producer_export.py) | Ishlab chiqaruvchi aynan kontragent kodi bilan topiladi | O‘tdi | O‘tdi | methods |
| [product_photo_import](../tests/api/integrations/smartup/contracts/products/test_product_photo_import.py) | Mavjud bo‘lmagan mahsulotga surat biriktirilmaydi | O‘tdi | O‘tdi | methods |
| [product_photo_import_save](../tests/api/integrations/smartup/contracts/products/test_product_photo_import.py) | Yuklangan rasm faqat yangi QA mahsulotiga birikadi | Yangi | O‘tdi | retry4 |
| [legal_person_import](../tests/api/integrations/smartup/contracts/partners/test_legal_person_import.py) | Yuridik shaxs yangi kod bilan saqlanadi | O‘tdi | O‘tdi | methods |
| [legal_person_export](../tests/api/integrations/smartup/contracts/partners/test_legal_person_export.py) | Yuridik shaxs kodi bo‘yicha yagona ID topiladi | O‘tdi | O‘tdi | methods |
| [natural_person_import](../tests/api/integrations/smartup/contracts/partners/test_natural_person_import.py) | Jismoniy shaxs yangi kod bilan saqlanadi | O‘tdi | O‘tdi | methods |
| [natural_person_export](../tests/api/integrations/smartup/contracts/partners/test_natural_person_export.py) | Jismoniy shaxs kodi bo‘yicha yagona ID topiladi | O‘tdi | O‘tdi | methods |
| [person_group_import](../tests/api/integrations/smartup/contracts/partners/test_person_group_import.py) | Mijoz guruhi ichki turi bilan saqlanadi | O‘tmadi | O‘tmadi | retry1 |
| [person_group_export](../tests/api/integrations/smartup/contracts/partners/test_person_group_export.py) | Mijoz guruhi kod bilan topiladi | O‘tmadi | O‘tdi | retry2 |
| [room_import](../tests/api/integrations/smartup/contracts/partners/test_room_import.py) | Yangi savdo zonasi saqlanadi | O‘tdi | O‘tdi | methods |
| [room_export](../tests/api/integrations/smartup/contracts/partners/test_room_export.py) | Zona uchun kod va ID mos | O‘tdi | O‘tdi | methods |
| [robot_import](../tests/api/integrations/smartup/contracts/partners/test_robot_import.py) | Noma’lum zona bilan shtat ochilmaydi | O‘tdi | O‘tdi | methods |
| [robot_import_with_room](../tests/api/integrations/smartup/contracts/partners/test_robot_import.py) | Yangi shtat faqat berilgan QA zonasiga birikadi | Yangi | O‘tdi | retry1 |
| [robot_export](../tests/api/integrations/smartup/contracts/partners/test_robot_export.py) | Shtat uchun kod va ID mos | O‘tmadi | O‘tmadi | retry1 |
| [robot_export_by_id](../tests/api/integrations/smartup/contracts/partners/test_robot_export.py) | ID bo‘yicha aynan tayyorlangan shtat qaytadi | Yangi | O‘tdi | retry1 |
| [contract_import](../tests/api/integrations/smartup/contracts/partners/test_contract_import.py) | Noma’lum kontragentga shartnoma ochilmaydi | O‘tmadi | O‘tdi | retry1 |
| [contract_import_save](../tests/api/integrations/smartup/contracts/partners/test_contract_import.py) | Yangi mijozga shartnoma yoziladi va kod bilan topiladi | Yangi | O‘tdi | retry1 |
| [contract_export](../tests/api/integrations/smartup/contracts/partners/test_contract_export.py) | Shartnomalar berilgan sanadan tashqariga chiqmaydi | O‘tdi | O‘tdi | methods |
| [return_reason_import](../tests/api/integrations/smartup/contracts/partners/test_return_reason_import.py) | Yangi qaytarish sababi qabul qilinadi | O‘tdi | O‘tdi | methods |
| [return_reason_export](../tests/api/integrations/smartup/contracts/partners/test_return_reason_export.py) | Qaytarish sababi kodi va nomi mos | O‘tmadi | O‘tmadi | retry1 |
| [displays_export](../tests/api/integrations/smartup/contracts/visits/test_displays_export.py) | Vitrinalar tanlangan kun bilan cheklanadi | O‘tdi | O‘tdi | methods |
| [planned_visits_export](../tests/api/integrations/smartup/contracts/visits/test_planned_visits_export.py) | Rejali tashriflar tanlangan kun bilan cheklanadi | O‘tdi | O‘tdi | methods |
| [planograms_export](../tests/api/integrations/smartup/contracts/visits/test_planograms_export.py) | Planogrammalar tanlangan kun bilan cheklanadi | O‘tdi | O‘tdi | methods |
| [price_tags_export](../tests/api/integrations/smartup/contracts/visits/test_price_tags_export.py) | Narx yorliqlari tanlangan kun bilan cheklanadi | O‘tdi | O‘tdi | methods |
| [shelf_shares_export](../tests/api/integrations/smartup/contracts/visits/test_shelf_shares_export.py) | Tokcha ulushlari tanlangan kun bilan cheklanadi | O‘tdi | O‘tdi | methods |
| [balance_export_stock](../tests/api/integrations/smartup/contracts/warehouse/test_balance_export.py) | O‘nta mahsulotdan to‘rttasi sotilgach oltita qoladi | O‘tdi | O‘tdi | methods |
| [balance_export_date_limit](../tests/api/integrations/smartup/contracts/warehouse/test_balance_export.py) | 31 kundan uzun oraliq rad etiladi | O‘tdi | O‘tdi | methods |
| [balance_export_two_stock](../tests/api/integrations/smartup/contracts/warehouse/test_balance_export_two.py) | O‘nta mahsulotdan to‘rttasi sotilgach oltita qoladi | O‘tdi | O‘tdi | methods |
| [balance_export_two_date_limit](../tests/api/integrations/smartup/contracts/warehouse/test_balance_export_two.py) | 31 kundan uzun oraliq rad etiladi | O‘tdi | O‘tdi | methods |
| [order_list](../tests/api/integrations/smartup/contracts/lists/test_order_list.py) | ID bo‘yicha buyurtmaning egasi va holati mos | O‘tdi | O‘tdi | methods |
| [order_products_list](../tests/api/integrations/smartup/contracts/lists/test_order_products_list.py) | Buyurtma ID bo‘yicha faqat o‘z mahsuloti chiqadi | O‘tdi | O‘tdi | methods |
| [inventory_list](../tests/api/integrations/smartup/contracts/lists/test_inventory_list.py) | Mahsulot ID bo‘yicha yagona faol qator qaytadi | O‘tdi | O‘tdi | methods |
| [legal_person_list](../tests/api/integrations/smartup/contracts/lists/test_legal_person_list.py) | Yuridik shaxs ID bo‘yicha yagona faol qator qaytadi | O‘tdi | O‘tdi | methods |
| [natural_person_list](../tests/api/integrations/smartup/contracts/lists/test_natural_person_list.py) | Jismoniy shaxs ID bo‘yicha yagona faol qator qaytadi | O‘tdi | O‘tdi | methods |
| [person_group_list](../tests/api/integrations/smartup/contracts/lists/test_person_group_list.py) | Mijoz guruhi ID bo‘yicha topiladi | Tayyorlovda xato | O‘tdi | retry2 |
| [person_type_list](../tests/api/integrations/smartup/contracts/lists/test_person_type_list.py) | Mijoz turi o‘z guruhiga bog‘langan | Tayyorlovda xato | O‘tdi | retry3 |
| [product_group_list](../tests/api/integrations/smartup/contracts/lists/test_product_group_list.py) | Mahsulot guruhi ID bo‘yicha topiladi | O‘tdi | O‘tdi | methods |
| [product_type_list](../tests/api/integrations/smartup/contracts/lists/test_product_type_list.py) | Mahsulot turi o‘z guruhiga bog‘langan | O‘tdi | O‘tdi | methods |
| [action_export](../tests/api/integrations/smartup/contracts/campaigns/test_action_export.py) | Aksiyalar soni va birinchi sahifa mos | O‘tmadi | O‘tdi | retry1 |
| [reconciliation_acts_export](../tests/api/integrations/smartup/contracts/finance/test_reconciliation_acts_export.py) | To‘lovsiz sotuvdan so‘ng yakuniy qarz 28 000 so‘m | O‘tdi | O‘tdi | methods |
| [inventory_balance_export](../tests/api/integrations/smartup/contracts/warehouse/test_inventory_balance_export.py) | Sotuvdan keyin ombordagi erkin qoldiq oltita | O‘tdi | O‘tdi | methods |
| [order_v3_export_by_id](../tests/api/integrations/smartup/contracts/orders/test_order_v3_export.py) | ID filtri aynan bitta sotuvni qaytaradi | O‘tmadi | O‘tmadi | retry1 |

</details>

### Loyiha bo‘yicha reja

- [x] [Umumiy API klienti](../tests/api/integrations/smartup/client.py) mavjud `BaseAPI` orqali avtorizatsiya, HTTP, JSON, biznes xatosi va javobdagi qatorlarni tekshiradi.
- [x] [11 ta modul](../tests/api/integrations/smartup/methods) ichida har bir manzilga nomlangan funksiya yozildi. Metod testi ham, biznes ssenariysi ham shu funksiyaga murojaat qiladi.
- [x] [Metod testlari](../tests/api/integrations/smartup/contracts) va [tayyorlov funksiyalari](../tests/api/integrations/smartup/contracts/conftest.py) ajratildi. Test o‘ziga kerakli hujjatni tayyorlaydi. Masalan, eksport testi avval import testini ishga tushirishni talab qilmaydi.
- [x] [Katalog](https://api.greenwhite.uz/#/) bilan 97 ta manzil, funksiya va test fayli solishtirildi. Sintaksis, importlar, funksiya argumentlari va takroriy manzillar statik tekshirildi.
- [x] Smartup Online’da dastlabki 109 ta test bajarildi. O‘tmagan 21 tasi qayta tekshirildi. Yangi 17 ta holat ham ishga tushirildi.
- [ ] Yuqoridagi 8 ta muvaffaqiyatsiz testni javoblar va ruxsatlar aniqlashtirilgach qayta tekshirish.
- [ ] Markirovka va Arca uchun sharoit yaratilgach 4 ta ijobiy holatni yakunlash.
- [ ] API-01–25 dan 01, 02 va 14–25 qayta bajarildi. API-14 da 403. API-03–13 bu sinovga kirmadi.
- [ ] API-26–52 dagi 27 ta ssenariydan 7 tasi yozildi. Yana 20 tasi rejalashtirilgan.

### Alohida ishga tushirish

Lokal `.env` faylida tanlangan server va QA kompaniyasi [ruxsat etilgan juftlikka](../tests/api/qa_environment.py) mos kelishi kerak.

| Muhit | COMPANY_URL | COMPANY_CODE |
|---|---|---|
| Xtrade | `https://app3.greenwhite.uz/xtrade` | `red_test` |
| Smartup Online | `https://smartup.online` | `autotest` |

Serverni almashtirganda loyiha ildizida avval [API setup](../tests/api/setup/test_0_setup_runner.py)ni bajaring. U yangi QA filiali, foydalanuvchi va bank hisobini tayyorlaydi. Shu muhit uchun muvaffaqiyatli setup saqlangan bo‘lsa, keyingi ishga tushirishda ikkinchi buyruq yetarli. Filial kodi va foydalanuvchi ID si setup natijasidan olinadi. API-25 litsenziyani vaqtincha B filialidagi foydalanuvchiga o‘tkazib, oxirida A ga qaytaradi.

```bash
./run_tests.sh api-setup

# 18.12.2026 dagi 150 ta faol test. UI regressiyasi ishga tushmaydi.
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/integrations/smartup \
  -m 'not skipif' -k 'not cash_register_qa_van and not marking_disaggregation_new_lot and not order_attach_marking_codes_attach'
```

Joriy tanlovda vaqtincha to‘xtatilgan testlar, maxsus fiskal kassa va bir martalik markirovka kodlari talab qilinadigan holatlar chiqarib tashlangan. Muayyan metod yoki ssenariy uchun quyidagilardan birini tanlang.

```bash
# Faqat buyurtma importi
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/integrations/smartup/contracts/orders/test_order_import.py -x

# Faqat 97 ta metodga yozilgan testlar
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/integrations/smartup/contracts

# Faqat API-03
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/integrations/smartup/test_smartup_runner.py::test_api_03 -x

# Faqat 32 ta biznes ssenariysi
./.venv/bin/python -m pytest -c tests/api/pytest.ini tests/api/integrations/smartup/test_smartup_runner.py
```

Bitta test bir nechta HTTP so‘rovi yuborishi mumkin. [Buyurtma importi](../tests/api/integrations/smartup/contracts/orders/test_order_import.py) yangi mahsulot va mijoz tayyorlaydi, qoralama yuboradi va o‘sha ID bo‘yicha summani tekshiradi. Ikkinchi holatda noma’lum mahsulot rad etilishi va qoldiq band bo‘lmasligi kerak. Yozuvchi testlar QA bazasida hujjat qoldiradi. Umumiy sozlamalar sababli sinovlarni ketma-ket bajaring.

### Qamrov chegaralari

- [Qaytarish sababi eksporti](https://api.greenwhite.uz/#/references/return-reason-export) sessiya talab qiladi. Test veb-sessiyani HTTP orqali oladi. Aksiya eksporti va uskuna talabnomasi statusi uchun ushbu hisobdagi `trade` loyihasi ishlatiladi.
- Tashriflar bo‘sh bo‘lsa, ularning haqiqiy qatorlari tekshirilmaydi. Sinovda ruxsat yetishmasligi yoki kerakli sozlama o‘chiqligi muvaffaqiyat hisoblanmaydi.
- API-08, API-10 va API-13 da eksport va mijozning umumiy qarzi tekshiriladi. Muayyan buyurtma bo‘yicha hisob-kitob taqsimoti va alohida avans web kartasidan tasdiqlanmaydi.
- API-14 da V3 uchun avval 403 qaytgan. API-18 va bank metodlari uchun Smartup Online `autotest` kompaniyasidagi yangi A filialiga [API setup](../tests/api/setup/test_01_legal_person.py) alohida so‘m hisobini yaratadi. Eski setupda oldindan yaratilgan QA hisobi kerak. API-23 xarajat qatori va bir donaga hisoblangan ulushni tekshiradi. Ombordagi yakuniy tannarx alohida tasdiqlanmaydi.
- API-25 uchun B filial tayyor bo‘lishi kerak. Qabul qilish endi API orqali yozilgan. B filialdagi qoldiqni tekshirish uchun litsenziya vaqtincha B ga o‘tadi va A ga qaytarilishi tekshiriladi.

---

## Avvalgi API va UI birgalikda ishlagan sinovlar tarixi

Quyidagi 24 ta o‘tgan natija va API-14 dagi ruxsat xatosi oldingi kodga tegishli. Keyingi bo‘limlardagi web tekshiruvlari tarixiy dalil yoki alohida UI sinovi uchun tavsiyadir. Ular yuqoridagi API buyruqlariga kirmaydi.

**2-bosqich · 7 ta o‘tdi.** [Natijalar](#api-step-2-results) · [API-19–25 checklisti](#api-step-2)

**Maqsad.** Smartup’ga boshqa dasturdan yuborilgan hujjat to‘g‘ri saqlanishini, qoldiq, tannarx va pul hisobotlari unga mos o‘zgarishini tekshiramiz. API setup sinov uchun filial, profil va asosiy ma’lumotlarni tayyorlaydi. Har bir biznes testi o‘z hujjatini yuboradi va natijani eksport, karta yoki hisobot bilan solishtiradi.

**1-bosqich · 5 ta o‘tdi, 1 tasi ruxsatda to‘xtadi, 0 ta tashlab ketildi.** [Olti natija](#api-step-1-results) · [Qadamlar va checklist](#api-step-1) · [6 bosqichli reja](#api-83).

API-14 da ikkala buyurtma va uchala tovar qatori tasdiqlandi. 8-qadamda «Заказы(v3)» eksportiga kirish huquqi yetishmadi. [API-14 natijasi](../test-results/api/smartup-14/result.xml). Ruxsat ochilgach shu testning o‘zini qayta ishga tushiring.

**API-04–12 yakunlandi. 9 ta o‘tdi, 0 ta yiqildi, 0 ta tashlab ketildi.** Sakkiztasi birinchi urinishda, API-12 testdagi tekshiruv tuzatilgach ikkinchi urinishda o‘tdi. Smartup’da ushbu to‘qqiz ssenariy bo‘yicha yangi xato tasdiqlanmadi.

**Muhit** · Smartup Online, `autotest`, `filial-pw378418` (23020156), Admin (23020157). Har bir test alohida ishga tushirildi. To‘liq regression ishga tushirilmadi. API-01–03 avvalgi bosqichda o‘tgan va `784682a7` commitida saqlangan. Umumiy yordamchi funksiyalar o‘zgargach, bu uchta test qayta ishlatilmadi.

## Ish jurnali

- [x] Avvalgi API-04–12 va 83 amal rejasi `a01a8233` commitida saqlandi. API-13–18 bittadan yozilib, [runner](../tests/api/integrations/smartup/test_smartup_runner.py) orqali Smartup Online’da alohida ishga tushirildi. API-01–12 va to‘liq regression bu safar ishga tushirilmadi.
- [x] JUnit va Allure bo‘yicha 6 ta yakuniy natija mos. Oxirgi urinishlarning jami 15 daqiqa 44,52 soniya. Oldingi urinishlar tegishli katalogda `attempt-*.xml` sifatida saqlandi.
- [x] Asosiy kassa 102904, ombor 140988 va xarid statusi 11095 boshlang‘ich holatida. Ishlatilmagan QA5710378418 turi nofaol qilindi. ERP 162430 avvalgi egasiga qaytdi. Sinov oldidan 23024892, sinovda 23020157, yakunda faqat 23024892.
- [x] Alohida QA transporti 171560, kassa 102940, bank hisobi 425684 va 6820 uchun QA operatsiya turi kelgusi ishga tushirishlarga qoldi. QA hujjatlari saqlandi. Oxirgi tekshiruvda QA kassa jurnalida 4 ta yozuv va 24 000 so‘m, bank jurnalida 2 ta yozuv va 80 000 so‘m bor. Balans har bir hisobning so‘mdagi o‘tkazilgan kirimlari va chiqimlaridan hisoblandi.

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

## 1. Avvalgi sinovda setup va web tekshiruvi qanday ishlagan?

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

### B. Avvalgi API va web tekshiruvi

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

## 6. Avvalgi sinovlarni ishga tushirish tartibi

Tasdiqlangan Smartup Online QA muhiti, Admin uchun faol ERP o‘rni va ish zonasiga biriktirilgan kodli ombor kerak. API-01 kodli omborda musbat qoldiqni, API-11 ikkita kodli omborni talab qiladi. Sinovlar litsenziyani o‘zlari ko‘chirmaydi. Vaqtincha kodlarni ishlatadigan sinovlarni bir vaqtda bitta filialda parallel ishlatmang.

Loyiha ildizida bitta ssenariyning ikki xonali raqamini tanlang. Quyidagi misol faqat API-14 ni ishlatadi. Boshqa ssenariy uchun `N` ni 01 dan 18 gacha almashtiring.

```bash
N=14
caffeinate -i ./.venv/bin/python -m pytest -c tests/api/pytest.ini \
  "tests/api/integrations/smartup/test_smartup_runner.py::test_api_${N}" -s -x \
  --alluredir="test-results/api/smartup-${N}/allure-results" \
  --junitxml="test-results/api/smartup-${N}/result.xml"
```

**Qayta ishga tushirish.** API-02–18 har safar yangi QA hujjatlari yaratadi. Uzilishdan keyin hisobotdagi ID larni tekshiring. Avvalgi hujjatlar sinov filialida qoladi. API-17 va API-18 o‘z QA hisobini topadi yoki yaratadi. Har safar yangi kontragent bilan boshlang‘ich balansga nisbatan o‘zgarish tekshiriladi. XML havolalari mahalliy natijalarni ochadi.

## 7. Bajarilgan ishlar va qolgan integratsiya

1. API-01 bilan Admin kirishi va qoldiqni o‘qish tekshirildi.
2. API-02 bitta xaridga ikkita kirim bog‘langanini tasdiqladi.
3. API-03 sotuv, ikki to‘lov va mijoz qarzining yopilishini tasdiqladi.
4. API-04–12 qo‘shildi va bittadan ishga tushirildi. Ularni umumiy buyruq va reliz oldi guruhiga ulash alohida vazifa sifatida ochiq qoldi.

**Chegara.** Faqat yuqorida natijasi qayd etilgan ssenariylar va QA filiali tekshirilgan.

<a id="api-83"></a>

## 8. Dastlabki 12 ta biznes ssenariysidan keyin qolgan 83 amal rejasi

**16.12.2026.** API-13–52 bo‘yicha 40 ta ssenariy rejalashtirilgan. Birinchi va ikkinchi bosqichlarda bajarilgan qadamlar va ochiq sabablar har bir bandning «Natija» satrida berilgan.

**Birinchi bosqich maqsadi.** Qaytgan mahsulotning ombor qoldig‘i va mijoz hisobida aks etishini, buyurtma qatorlari hamkorga to‘liq yetib borishini va pul harakati ikki marta yozilmasligini tekshirish.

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

Avvalgi aralash sinovda **39/97** ta alohida amal tekshirildi. Avvalgi 24 ta amalga 2-bosqichdagi 14 ta amal va API-24 da ishlatilgan 1 ta ishlab chiqaruvchi importi qo‘shildi. Bu import jadvalda 3-bosqichga tegishli va ikkinchi marta sanalmaydi. **58 ta amal ochiq.** Ulardan 1 tasi API-14 dagi V3 eksporti (403), 57 tasi keyingi bosqichlarga tegishli. Jadvalning oxirgi ustuni bosqichlar to‘liq tugagandagi rejani ko‘rsatadi.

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

**Tayyorlov.** Har bir ssenariy bir xil QA filialida mustaqil bajariladi. API-13 uchun qaytarim sababi, API-14 uchun V2 va V3 ruxsatlari, API-15 uchun QA transporti kerak. API-17 va API-18 faqat QA kassasi va hisobida ishlaydi.

- [x] **API-13 · Mijoz to‘langan buyurtmadan bir dona qaytaradi**
  - **Qadamlar.** 10 donadan 4 tasini 7 000 so‘mdan soting. Mijozdan to‘liq 28 000 so‘m to‘lov oling. Asl buyurtma ID si, partiya va mavjud sabab bilan 1 donani avval qoralama, keyin arxiv holatida qaytaring.
  - **Kutilgan natija.** Qoralamada omborda 6 dona qoladi. Arxivda 7 dona, qaytarim 7 000 so‘m, qarz 0 va avans 7 000 so‘m. Eksport va webda bitta qaytarim asl sotuvga bog‘langan.
  - **Qo‘shimcha tekshiruv.** Noma’lum sababni boshqa raqam bilan yuboring. Qoldiq va avans o‘zgarmasin. SCN-038 dagi to‘lanmagan variantda shu sozlamalar bilan buyurtma qarzi 28 000 so‘m va avans 7 000 so‘mni alohida tekshiring.
  - [x] [Qaytarish · Import](https://api.greenwhite.uz/#/documents-sale/return-import) · `/b/anor/mxsx/mdeal/return$import`
  - [x] [Qaytarish · Eksport](https://api.greenwhite.uz/#/documents-sale/return-export) · `/b/anor/mxsx/mdeal/return$export`
  - **Natija · O‘TDI** Ikkinchi urinishda 1/1 o‘tdi (435,71 s). №314331546 → №314331644 va №314333443 → №314333459. Har ikki holatda qoldiq 6 → 7, avans 0 → 7 000, qarz mos ravishda 0 va 28 000 so‘m. Noma’lum sabab rad etildi. Birinchi urinishda testning ishora kutuvi tuzatildi. Eksport −7 000, kartada 7 000 so‘m. [JUnit](../test-results/api/smartup-13/result.xml)

- [ ] **API-14 · Hamkor ikkita buyurtmani qatorlari bilan to‘liq oladi**
  - **Qadamlar.** Birinchi buyurtmaga 2 × 7 000 va 1 × 5 000, ikkinchisiga 1 × 7 000 kiriting. V2 da ikki ID ni bir qatordan sahifalab oling. V3 va klassik eksportda shu ID larni tekshiring.
  - **Kutilgan natija.** 2 ta buyurtma va 3 ta alohida tovar qatori bor. Hisoblangan summalar 19 000 va 7 000 so‘m. V3 summasi, statusi, mijoz va web kartasi mos.
  - **Qo‘shimcha tekshiruv.** Har bir ro‘yxat uchun alohida cursor yuriting. Faqat bitta ID bilan takrorlang. Ikkinchi buyurtma qatorlari aralashmasin.
  - [x] [Buyurtma · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/order-list) · `/b/anor/api/v2/mdeal/order$list`
  - [x] [Buyurtma mahsulotlari · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/order-products-list) · `/b/anor/api/v2/mdeal/order$list_products`
  - [ ] [Buyurtma v3 · Eksport](https://api.greenwhite.uz/#/api-v2-sale/order-v3-export) · `/b/trade/api/v3/tdeal/order$export`
  - **Natija · OCHIQ** №314335578 va №314335580. Klassik eksport va ikkala karta 19 000 va 7 000 so‘m. V2 da 2 buyurtma / 3 qator, bitta ID da 1 / 2. Birinchi urinishda yangi sotuvlar V2 da darhol chiqmagan, keyin ayni ID lar ham tasdiqlandi. Ikkinchi urinishda 8-qadamda V3 `403 · Нет доступа к форме Заказы(v3)` qaytardi (123,18 s). «Админ → Формы → Внешние системы»da 99 biriktirilgan forma ichida V3 yo‘q, «Доступные» bo‘sh. V3 ruxsatidan keyin qayta ishga tushirish kerak. [JUnit](../test-results/api/smartup-14/result.xml)

- [x] **API-15 · Buyurtmani qaytadan yaratmasdan yetkazish ma’lumotini yangilash**
  - **Qadamlar.** Yetkazish raqami va transporti bor buyurtmaga faqat izoh yuboring. Keyin mijozning o‘zi olib ketishini belgilang.
  - **Kutilgan natija.** Birinchi amalda raqam va transport saqlanadi, izoh o‘zgaradi. Ikkinchisida transport tozalanadi. Eksport va kartada ID, summa, band miqdor o‘zgarishsiz.
  - **Qo‘shimcha tekshiruv.** Noma’lum transport kodi bilan alohida yetkazish so‘rovini yuboring. Rad javobidan keyin avvalgi to‘g‘ri qiymatlar qolsin.
  - [x] [Buyurtmaga ma’lumot biriktirish](https://api.greenwhite.uz/#/documents-sale/order-attach-data) · `/b/trade/txs/tdeal/order$attach_data`
  - **Natija · O‘TDI** 1/1 o‘tdi (90,48 s). №314337346, TTN QA5c397daca5f1. Izoh o‘zgarganda QA378418 saqlandi. Noto‘g‘ri transport rad etildi. O‘zi olib ketishda transport tozalandi. 28 000 so‘m, 4 dona band, 6 dona erkin. Birinchi urinishda boshqa o‘qish bilan ustma-ust kelgan eksport `A01-00002` qaytardi. №314337084 avvalgi urinishdan saqlanib qoldi. [JUnit](../test-results/api/smartup-15/result.xml)

- [x] **API-16 · Yetkazib beruvchiga xaridning bir qismini qaytarish**
  - **Qadamlar.** 10 × 5 000 so‘mlik kirimdan 2 donani o‘sha yetkazib beruvchiga qaytaring. Qoralama va yakunlangan hujjatni alohida o‘qing. Asosiy variantda QQS 0.
  - **Kutilgan natija.** Omborda 10 → 8 dona. Qaytarilgan summa 10 000 so‘m. Xarid ID si va yetkazib beruvchi mos. Yakuniy eksportda 2 dona chiqim, material hisobotida 8 dona.
  - **Qo‘shimcha tekshiruv.** Qoralama eksportida hali chiqarilmagan qatorlar bo‘lmasligi mumkin. Noto‘g‘ri statusda ikkinchi chiqim bo‘lmasin. QQSli variantda bir kod javobning ikkala ro‘yxatida chiqsa, saqlangan holatni tekshiring.
  - [x] [Yetkazib beruvchiga qaytarish · Import](https://api.greenwhite.uz/#/documents-warehouse/return-to-suppliers-import) · `/b/anor/mxsx/mkw/return$import`
  - [x] [Yetkazib beruvchiga qaytarish · Eksport](https://api.greenwhite.uz/#/documents-warehouse/return-to-suppliers-export) · `/b/anor/mxsx/mkw/return$export`
  - **Natija · O‘TDI** QQSsiz variant o‘tdi (123,91 s), QQSli variant qo‘shilgach ikkalasi ham o‘tdi (144,92 s). Xarid 2749408 → kirim 2579641 → qaytarim 417085. Qoralama eksportida 0 qator. Yakuniy eksportda 2 × 5 000 so‘m. Material hisobotida 8 dona. Noto‘g‘ri statusdagi 417086 saqlanmadi. Alohida 2749415 xariddan 417087 qaytarim 11 200 so‘m, QQS 1 200, 8 dona qoldi. Bir kod bir vaqtda ikki ro‘yxatga tushmadi. Excel uslubi haqida openpyxl ogohlantirdi, raqamlar o‘qildi. [JUnit](../test-results/api/smartup-16/result.xml)

- [x] **API-17 · Kassaga kirim va chiqimni to‘g‘ri yozish**
  - **Qadamlar.** Boshlang‘ich balansni oling. Alohida raqamlar bilan 20 000 so‘m kirim va 6 000 so‘m chiqim o‘tkazing. Chiqimni o‘sha ID bilan 8 000 ga yangilang.
  - **Kutilgan natija.** Kassa balansi avval 14 000, keyin 12 000 so‘mga oshadi. Kassa eksporti va webda ikki operatsiya bor. Oldingi 6 000 qayta ayrilmaydi.
  - **Qo‘shimcha tekshiruv.** Nol summani rad etishi kerak. Mijozga to‘lov bog‘lamang. Nazorat uchun API-09–10 dagi kassa eksportidan foydalaning.
  - [x] [Kassa operatsiyalari · Import](https://api.greenwhite.uz/#/documents-finance/cash-operations-import) · `/b/anor/mxsx/mkcs/cash_operation$import`
  - **Natija · O‘TDI** Ikki marta o‘tdi. 102940 kassada avval 109975433 va 109975441 bilan 0 → 14 000 → 12 000 so‘m (51,63 s). Umumiy tekshiruv bilan 109975519 va 109975521 bo‘yicha 12 000 → 26 000 → 24 000 (67,85 s). Har safar ikkita yangi ID, 0 so‘m `A02-24-032` bilan rad etildi. Dastlab tayyorlovdagi `ref_type` tuzatildi, 5710 da yetarli mablag‘ bo‘lmagani uchun alohida yuridik kontragent va 6820 tanlandi. Mijozga to‘lov bog‘lanmadi. [JUnit](../test-results/api/smartup-17/result.xml)

- [x] **API-18 · Bank ko‘chirmasini qayta yuklashda pulni ikki marta hisoblamaslik**
  - **Qadamlar.** Sinov bank hisobiga yuridik kontragentdan 100 000 so‘m kirim va 30 000 so‘m chiqim yozing. Chiqimni o‘sha ID bilan 20 000 ga yangilang.
  - **Kutilgan natija.** Hisobdagi o‘zgarish +70 000 dan +80 000 so‘mga o‘tadi. Eksport va bank jurnalida ikki hujjat. Kontragent va valyuta mos.
  - **Qo‘shimcha tekshiruv.** Manfiy summani rad eting. Eksportdagi ichki hisob identifikatorlarini importga yuborilgan kodlar bilan tegishli ma’lumotnoma orqali solishtiring.
  - [x] [Bank ko’chirmalari · Import](https://api.greenwhite.uz/#/documents-finance/bank-statements-import) · `/b/anor/mxsx/mkcs/bank_operation$import`
  - [x] [Bank ko’chirmalari · Eksport](https://api.greenwhite.uz/#/documents-finance/bank-statements-export) · `/b/anor/mxsx/mkcs/bank_operation$export`
  - **Natija · O‘TDI** Birinchi urinishda o‘tdi (82,37 s). QA bank hisobi 425684. 23748195 kirim 100 000, 23748198 chiqim 30 000 → 20 000 so‘m. Balans 0 → 70 000 → 80 000. Kontragent kodi va 1010 ichki ID si, valyuta, operatsiya raqami va ikkala hujjat jurnalda mos. −1 so‘m `A02-24-032` bilan rad etildi, uchinchi hujjat saqlanmadi. [JUnit](../test-results/api/smartup-18/result.xml)

**Bosqichni yopish mezoni.** Buyurtma ID si, tovar, qarz, avans va pul harakati sinovdan oldin ham, keyin ham mos. Takroriy yozuvlar yo‘q. [Reja jadvaliga qaytish](#api-83)

<a id="api-step-2"></a>

#### 2-bosqich. Ombor, tannarx va filiallar

**P0 · 7 ta ssenariy · 14 ta yangi amal.** Bir martalik xato ko‘chirish yoki noto‘g‘ri sanoq keyingi sotuvda mavjud bo‘lmagan qoldiqni ko‘rsatishi mumkin.

**Tayyorlov.** Ikkita kodli QA ombori, alohida partiyalar va tasdiqlangan xarajat moddasi kerak. Valyuta variantiga ikki valyuta, filiallararo variantga B filiali kerak.

**Muhit** · 16.12.2026 · `autotest` · `filial-pw378418` (23020156). Har bir buyurtma va ombor hujjati alohida QA ma’lumotlari bilan tayyorlanadi. Natijalar JUnit va Allure bo‘yicha tekshiriladi. Sinovlar yakka tartibda bajariladi.

- [x] **API-19 · Omborni kerakli ish zonasiga bog‘lash**
  - **Qadamlar.** Noyob kod bilan asosiy bo‘lmagan QA ombori yarating. Uni ikkita sinov zonasiga bog‘lang, keyin shu ID bilan faqat ikkinchi zonani yuboring.
  - **Kutilgan natija.** Eksportda bir ombor, webda faqat ikkinchi zona bog‘langan. Birinchi zonadagi savdo uchun u tanlovdan chiqadi.
  - **Qo‘shimcha tekshiruv.** ID va boshqa ombor kodini birga berib, eksportda ID ustuvorligini tekshiring. Standart omborni tahrirlamang.
  - [x] [Ombor · Import](https://api.greenwhite.uz/#/documents-warehouse/warehouse-import) · `/b/anor/mxsx/mkw/warehouse$import`
  - [x] [Ombor · Eksport](https://api.greenwhite.uz/#/documents-warehouse/warehouse-export) · `/b/anor/mxsx/mkw/warehouse$export`
  - **Natija · O‘TDI** 1/1 o‘tdi (43,17 s). 141055 ombor 254162 va 254211 zonalaridan faqat 254211 da qoldi. Birinchi zonaning «Доступные» oynasida ombor ko‘rindi. Eksportda 140994 kodi bilan 141055 ID ustun keldi. Dastlab yangi zona faqat setup adminiga ko‘ringani uchun tayyorlov tuzatildi. [Ikkinchi urinishda](../test-results/api/smartup-19/attempt-2.xml) `infos` yuborilmaganda HTTP 500 qaytdi, ombor saqlanmadi. `infos: {}` bilan o‘tdi. Savdo uchun biriktirilgan omborlar ro‘yxati tekshirildi, buyurtma yaratish oynasida ombor alohida tanlanmadi. [JUnit](../test-results/api/smartup-19/result.xml)

- [x] **API-20 · Bir filialning ikki ombori orasida 4 dona ko‘chirish**
  - **Qadamlar.** A omborda 10, B da 0 dona tayyorlang. 4 dona ko‘chirishni qoralamada saqlang, keyin o‘sha hujjatni yakunlang.
  - **Kutilgan natija.** Qoralamada 10 va 0, yakunda 6 va 4 dona. Jami 10. Harakat hujjati, partiya, ikkala ombor kartasi va eksport mos.
  - **Qo‘shimcha tekshiruv.** Nol miqdorli alohida ko‘chirish rad etilsin. Ikkala qoldiqni qayta o‘qing.
  - [x] [Ichki ko’chirish · Import](https://api.greenwhite.uz/#/documents-warehouse/internal-movement-import) · `/b/anor/mxsx/mkw/movement$import`
  - [x] [Ichki ko’chirish · Eksport](https://api.greenwhite.uz/#/documents-warehouse/internal-movement-export) · `/b/anor/mxsx/mkw/movement$export`
  - **Natija · O‘TDI** 1/1 o‘tdi (242,01 s). №4276753, partiya QAd31716acf4bc, omborlar 140994 va 140995. Qoralama 10/0, yakun 6/4. Nol miqdor `A02-24-087` bilan rad etildi. Ikkala kartada jami 10 dona, ko‘chirish hisobotida 4 dona. Dastlab №4276726 da test «Кол-во» so‘zini tanimagan. Tuzatishdan so‘ng sabab kodi bo‘yicha tekshirildi. [JUnit](../test-results/api/smartup-20/result.xml)

- [x] **API-21 · Yaroqsiz tovarni hisobdan chiqarish**
  - **Qadamlar.** 10 donadan 2 tasini sabab bilan hisobdan chiqaring. O‘tkazilgan hujjatni shu ID bilan 3 donaga yangilang.
  - **Kutilgan natija.** Qoldiq 10 → 8 → 7 dona. Eksport va chiqim hisobotida aynan 3 dona. Oldingi 2 dona qayta ayrilmaydi.
  - **Qo‘shimcha tekshiruv.** Noma’lum mahsulotli yangi hujjat rad etilsin. Oldingi chiqim o‘zgarmasin.
  - [x] [Hisobdan chiqarish · Import](https://api.greenwhite.uz/#/documents-warehouse/write-off-import) · `/b/anor/mxsx/mkw/writeoff$import`
  - [x] [Hisobdan chiqarish · Eksport](https://api.greenwhite.uz/#/documents-warehouse/write-off-export) · `/b/anor/mxsx/mkw/writeoff$export`
  - **Natija · O‘TDI** 1/1 o‘tdi (135,18 s). Xarid 2749568, kirim 2579780, chiqim 622593. Tahrirdan so‘ng 10 → 8 → 7 dona. Noma’lum mahsulot `A02-24-003` bilan rad etildi. Chiqim hisobotida aynan 3, ombor kartasi va material hisobotida 7 dona. [Birinchi urinishda](../test-results/api/smartup-21/attempt-1.xml) `writeoff_date` vaqt bilan yuborilganda server `writeoff_date = trunc(writeoff_date)` qaytardi. Faqat sana yuborilganda saqlandi. [JUnit](../test-results/api/smartup-21/result.xml)

- [x] **API-22 · Inventarizatsiyada sanalgan miqdor va farqni ajratish**
  - **Qadamlar.** Uchta alohida tovarning har birida 10 donadan bo‘lsin. Birinchisida 9 dona sanang, ikkinchisiga +1 farq yuboring, uchinchisida 10 dona sanang. O‘tkazish uchun P holatini ishlating.
  - **Kutilgan natija.** Yakuniy qoldiqlar 9, 11 va 10. Eksport bo‘yicha dastlabki qoldiqqa −1, +1 va 0 farqlarni qo‘shib, web hisobotiga solishtiring.
  - **Qo‘shimcha tekshiruv.** Bir qatorda `quantity` va `balance_quantity` ni birga, keyin ikkalasini ham bermay yuboring. Ikkala xato ham qoldiqni o‘zgartirmasin.
  - [x] [Inventarizatsiya · Import](https://api.greenwhite.uz/#/documents-warehouse/stocktaking-import) · `/b/anor/mxsx/mkw/stocktaking$import`
  - [x] [Inventarizatsiya · Eksport](https://api.greenwhite.uz/#/documents-warehouse/stocktaking-export) · `/b/anor/mxsx/mkw/stocktaking$export`
  - **Natija · O‘TDI** Birinchi urinishda o‘tdi (88,11 s). 2749575 xarid bilan 3 × 10 dona. 454224 sanoq eksportida farqlar −1, +1 va 0. Omborda va material hisobotida mos ravishda 9, 11, 10. Ikkala maydon birga yoki ikkalasi ham bo‘sh yuborilganda `A02-24-114` qaytdi. Ikkala noto‘g‘ri hujjat ham saqlanmadi. [JUnit](../test-results/api/smartup-22/result.xml)

- [x] **API-23 · Transport xarajatini tannarxga bir marta qo‘shish**
  - **Qadamlar.** 10 × 5 000 so‘mlik bitta QA partiyasi uchun 10 000 so‘m QQSsiz xarajat tayyorlang. Miqdor bo‘yicha taqsimlab o‘tkazing. Eksportga filial kodini bering.
  - **Kutilgan natija.** Tannarxga ta’sir qiladigan sozlamada birlik 6 000, jami 60 000 so‘m. Miqdor 10. Eksport, xarajat kartasi va ombor hisoboti mos.
  - **Qo‘shimcha tekshiruv.** O‘tkazilgan hujjatning o‘sha ID sini qayta yuboring. Rad etilsin va xarajat ikkinchi marta qo‘shilmasin.
  - [x] [Qo’shimcha xarajat · Import](https://api.greenwhite.uz/#/documents-warehouse/extra-cost-import) · `/b/anor/mxsx/mkw/extra_cost$import`
  - [x] [Qo’shimcha xarajat · Eksport](https://api.greenwhite.uz/#/documents-warehouse/extra-cost-export) · `/b/anor/mxsx/mkw/extra_cost$export`
  - **Natija · O‘TDI** Birinchi urinishda o‘tdi (109,21 s). Xarid 2749586, xarajat 257858. Qo‘shimcha xarajat API orqali o‘tkazildi, web kirimda miqdor bo‘yicha taqsimlandi. 10 dona × (5 000 + 1 000) = 60 000 so‘m. Ikkinchi import `A02-13-010` bilan rad etildi. Material hisobotida tannarx 6 000 so‘m, qoldiq 10 dona bo‘lib qoldi. [JUnit](../test-results/api/smartup-23/result.xml)

- [x] **API-24 · Bir tovarning ikki valyutadagi qoldig‘ini ajratish**
  - **Qadamlar.** Bir omborda bir xil tovardan ikki partiya tayyorlang. 7 donani so‘mda, 3 donani USD da kirim qiling. Faqat bitta sana va shu omborni so‘rang.
  - **Kutilgan natija.** Kirim valyutalari bo‘yicha 7 va 3 dona. Klassik eksportda jami 10. Partiya, ishlab chiqaruvchi va bazaviy narxni kirim hamda karta bilan solishtiring.
  - **Qo‘shimcha tekshiruv.** Bitta ishlab chiqaruvchiga filtrlang. Boshqa ishlab chiqaruvchi qatori kelmasin. Turli valyutadagi pul qiymatlarini qo‘shmang.
  - [x] [TMQ qoldig’i · Valyuta bo’yicha eksport](https://api.greenwhite.uz/#/balance/inventory-balance-export-by-currency) · `/b/anor/mxsx/mkw/balance$export_two`
  - **Natija · O‘TDI** 1/1 o‘tdi (98,55 s). Tovar 7810452. Xarid 2749615 bo‘yicha 7 dona × 5 000 so‘m, 2749618 bo‘yicha 3 dona × 2 USD. Kurs 10 000, demak dollardagi partiyaning bir donasi 20 000 so‘m. `input_price_base` mos, `base_price` xarid va qoldiqda bo‘sh. Jami 10 dona. Kartada ikkala partiya ko‘rindi. Filtr boshqa ishlab chiqaruvchining 7810453 tovarini chiqarmadi. Tayyorlovda hudud `details.region_id` ga yozildi va yetkazib beruvchilar ishlab chiqaruvchi sifatida ro‘yxatdan o‘tkazildi. [JUnit](../test-results/api/smartup-24/result.xml)

- [x] **API-25 · A filialdan B filialga 4 dona jo‘natish**
  - **Qadamlar.** SCN-041 dagi tayyorlov bilan yangi tovarni B katalogiga bog‘lang. A da 10 dona, B da 0. Qoralama yarating, status amali bilan jo‘nating va qabulni yakunlang.
  - **Kutilgan natija.** Qoralamada miqdor o‘zgarmaydi. Yakunda A da 6, B da 4, yo‘lda 0. Bitta ko‘chirish ID si har ikki filial hujjatlari va material hisobotiga mos.
  - **Qo‘shimcha tekshiruv.** Jo‘natishni status amali bilan tekshiring. Importdagi `S` ham yakunlashga olib kelishi mumkin. Alohida qoralamada bekor qilishni sinang. B uchun vaqtincha o‘tkazilgan litsenziyani har qanday yakunda A ga qaytaring.
  - [x] [Tashkilotlararo ko’chirish · Import](https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-import) · `/b/anor/mxsx/mfm/movement$import`
  - [x] [Tashkilotlararo ko’chirish · Eksport](https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-export) · `/b/anor/mxsx/mfm/movement$export`
  - [x] [Tashkilotlararo ko’chirish statusini o’zgartirish](https://api.greenwhite.uz/#/documents-warehouse/cross-organizational-movement-status-change) · `/b/anor/mxsx/mfm/movement$change_status`
  - **Natija · O‘TDI** 1/1 o‘tdi (331,56 s). Xarid 2749638, kirim 2579846, tovar 7810459. B katalogiga bog‘langach B da 0 dona. 820994 qoralamasi bekor qilindi. 820995 qoralamasida 10 dona joyida qoldi. `$change_status` orqali jo‘natilgach A da 6, yo‘lda 4 dona. B shu ID ni webda qabul qildi. Yakuniy eksportda `C` va 28 000 so‘m. Material hisobotlari A da 6, B da 4, yo‘lda 0 donani tasdiqladi. B dagi ikkala tekshiruvdan keyin litsenziya A ga qaytdi. [Birinchi urinishda](../test-results/api/smartup-25/attempt-1.xml) ustama maydoni yetishmagani uchun qoralama rad etildi. Testga 0% qo‘shildi va 820992 nazorat hujjati bekor qilindi. [JUnit](../test-results/api/smartup-25/result.xml)

**Bosqichni yopish mezoni.** Har bir ombor kesimida dastlabki va yakuniy qoldiq, yo‘ldagi miqdor, tannarx va tegishli hisobotlar mos. [Reja jadvaliga qaytish](#api-83)

<a id="api-step-3"></a>

#### 3-bosqich. Tovar, narx va aksiya

**P1 · 8 ta ssenariy · 17 ta amal.** 1 ta import API-24 da ham tekshirildi. 16 ta amal yangi. Katalogdagi bir xato ko‘plab buyurtmalarga tarqaladi. Asosiy xavf narx o‘zgarganda eski savdo summasining ham o‘zgarishi yoki turli mahsulotlar aralashib ketishidir.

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
  - [x] [Ishlab chiqaruvchilar · Import](https://api.greenwhite.uz/#/references/producers-import) · `/b/anor/mxsx/mr/producer$import` · [API-24](../test-results/api/smartup-24/result.xml) ikkita ishlab chiqaruvchini import qilib, kodlarini va tovar bilan aloqasini tekshirdi. API-27 dagi eksport va aralash paket hali ochiq.
  - [ ] [Ishlab chiqaruvchilar · Eksport](https://api.greenwhite.uz/#/references/producers-export) · `/b/anor/mxsx/mr/producer$export`

- [x] **API-28 · Tovar, qadoq va shtrix-kodlarni yangilash**
  - **17.12.2026** · [O‘tdi](../tests/api/integrations/smartup/packaging.py). 7811657 tovarida qadoq 8 → 12. Bitta 2905781006044 kodi qoldi. Boshqa tovar kartasi o‘zgarmadi. V2 miqdori 12, 314588459 buyurtmada 84 000 so‘m, qoldiq 0. Birinchi urinishda guruh filtri 13 qator qaytardi. Qayta o‘qishda yagona guruh talab qilinadi.
  - **Qadamlar.** Ikkita shtrix-kod, guruh va 8 donalik qadoq bilan tovar yarating. Barcha maydonlarni qayta yuborib, qadoqni 12 ga o‘zgartiring. Keyin faqat bitta shtrix-kod qoldiring.
  - **Kutilgan natija.** Bir xil mahsulot ID si saqlanadi. Eksportda bitta shtrix-kod, V2 da qadoq 12 va kerakli tur. V2 dagi bitta qadoq miqdori buyurtmada 12 dona bo‘ladi. UI bu sinovga kirmaydi.
  - **Qo‘shimcha tekshiruv.** Faqat shu sinov tovarida ro‘yxat to‘liq almashtirilishini tekshiring. Yana bir tovarning kartasi va kodlari o‘zgarmasin.
  - [x] [TMQ · Import](https://api.greenwhite.uz/#/references/inventory-import) · `/b/anor/mxsx/mr/inventory$import`
  - [x] [TMQ · Eksport](https://api.greenwhite.uz/#/references/inventory-export) · `/b/anor/mxsx/mr/inventory$export`
  - [x] [TMQ · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/inventory-list) · `/b/anor/api/v2/mr/inventory$list`

- [ ] **API-29 · Narx turini bir marta yaratish va tahrirlash**
  - **Qadamlar.** Ikkita faol QA narx turini yarating. Birining nomini o‘sha kod va barcha majburiy maydonlar bilan o‘zgartiring. Eksportni kichik sahifalarda oling.
  - **Kutilgan natija.** Har bir kod bir marta uchraydi. Yangilangan nom, valyuta va kartaga bog‘liqlik web bilan mos. `count` jami yozuvlar soni bo‘lib qoladi.
  - **Qo‘shimcha tekshiruv.** Kodsiz qator va yaroqli qatorni birga yuboring. Kodsiz qator rad etilib, ikkinchisi saqlansin.
  - [ ] [Narx turi · Import](https://api.greenwhite.uz/#/references/price-type-import) · `/b/anor/api/v2/mkr/price_type$import`
  - [ ] [Narx turi · Eksport](https://api.greenwhite.uz/#/references/price-type-export) · `/b/anor/api/v2/mkr/price_type$export`

- [x] **API-30 · Yangi narx kelganda eski buyurtma summasini saqlash**
  - **17.12.2026** · [O‘tdi](../tests/api/integrations/smartup/price_history.py). 314584684 arxivda 14 000, 314584701 da 15 000 so‘m. Tavsiya narxi 8 000. Ikkinchi narx o‘chirildi. Karta kodisiz narx A02-24-188 bilan rad etildi. Birinchi urinishda 7811641 tovar eksportida eski narx chiqdi, alohida o‘qishda 7 500 tasdiqlandi. Endi faqat eksport uch martagacha o‘qiladi.
  - **Qadamlar.** Narxni 7 000, tavsiya narxini 8 000 qiling. Ikki donalik sotuvni arxivlang. Narxni 7 500 ga yangilang, tavsiya narxini yubormang. Yangi buyurtmada ikki dona tanlang.
  - **Kutilgan natija.** Eksportda narx 7 500, tavsiya narxi 8 000. Yangi buyurtmada 15 000, oldingi arxivda 14 000 so‘m.
  - **Qo‘shimcha tekshiruv.** Alohida QA narxida `price=null` bilan o‘chirishni tekshiring. Boshqa narx turi saqlansin. Kartali narxda karta kodi bo‘lmasa, rad sababini tekshiring.
  - [x] [TMQ narxi · Import](https://api.greenwhite.uz/#/references/inventory-price-import) · `/b/anor/api/v2/mkf/product_price$import`
  - [x] [TMQ narxi · Eksport](https://api.greenwhite.uz/#/references/inventory-price-export) · `/b/anor/api/v2/mkf/product_price$export`

- [x] **API-31 · Xizmatni buyurtmaga qo‘shish**
  - **17.12.2026** · [O‘tdi](../tests/api/integrations/smartup/service_sale.py). Xizmat 7811659 yangi nom bilan faol qoldi. №314589125 buyurtmada 7 000 so‘mlik tovar va 3 000 so‘mlik xizmat. Jami 10 000 so‘m. Tovar qoldig‘i 10 → 9 dona.
  - **Qadamlar.** Xizmat yarating, nomini o‘sha kod bilan yangilang. Eksportdan uni toping. Bir dona 7 000 so‘mlik tovar va 3 000 so‘mlik xizmatni bitta sotuvga kiriting.
  - **Kutilgan natija.** Jami 10 000 so‘m. Ombordan faqat bir dona tovar chiqadi. Xizmat bitta va yangi nomda.
  - **Qo‘shimcha tekshiruv.** Noma’lum xizmat kodi bilan eksport bo‘sh qaytsin. Importdagi `state` maydoni holatni o‘zgartirmasligi hujjatda ko‘rsatilgan.
  - [x] [Xizmat · Import](https://api.greenwhite.uz/#/references/service-import) · `/b/anor/mxsx/mr/service$import`
  - [x] [Xizmat · Eksport](https://api.greenwhite.uz/#/references/service-export) · `/b/anor/mxsx/mr/service$export`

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

- [x] **API-35 · Yuridik mijozning manzili va savdo zonasi**
  - **17.12.2026** · [O‘tdi](../tests/api/integrations/smartup/customer_rooms.py). 23043112 da manzil QA 1 → QA 2, zona 254265 olib tashlandi, 254263 qoldi. Koordinata 41.31,69.28 va nazorat mijozi 23043113 o‘zgarmadi. №314590728 egasi mos. Noma’lum zona rad etildi.
  - **Qadamlar.** Sinov korxonasini A va B zonalariga ulang. To‘liq yozuvni yangi manzil bilan, faqat B zonasi va oldingi koordinatani yubormagan holda yangilang.
  - **Kutilgan natija.** Bitta mijoz ID si, yangilangan manzil, saqlangan koordinata. A bog‘lanishi olib tashlangan. Filial eksporti, V2 va buyurtma kartasidagi mijoz mos.
  - **Qo‘shimcha tekshiruv.** Noma’lum ish zonasi bilan filtrni filial sessiyasida sinang. Rad javobini tekshiring. Boshqa mijoz bog‘lanishlari o‘zgarmasin.
  - [x] [Yuridik shaxs · Import](https://api.greenwhite.uz/#/references/legal-entity-import) · `/b/anor/mxsx/mr/legal_person$import`
  - [x] [Yuridik shaxs · Eksport](https://api.greenwhite.uz/#/references/legal-entity-export) · `/b/anor/mxsx/mr/legal_person$export`
  - [x] [Yuridik shaxs · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/legal-person-list) · `/b/anor/api/v2/mr/legal_person$list`

- [ ] **API-36 · Jismoniy mijozni qo‘shish va nofaol qilish**
  - **Qadamlar.** Sun’iy ma’lumotli mijozni yarating. Eksport va V2 da ID bo‘yicha toping, yangi buyurtmada tanlang. So‘ng test mijozini nofaol qiling.
  - **Kutilgan natija.** Faol holatda mijoz bir marta chiqadi. Nofaol bo‘lgach klassik eksportda yo‘q. Holatni web kartasidan tasdiqlang.
  - **Qo‘shimcha tekshiruv.** Harfli STIR bilan alohida yozuvni yuboring. Sababli rad etilsin, qo‘shimcha shaxs saqlanmasin.
  - [ ] [Jismoniy shaxslar · Import](https://api.greenwhite.uz/#/references/natural-persons-import) · `/b/anor/mxsx/mr/natural_person$import`
  - [ ] [Jismoniy shaxslar · Eksport](https://api.greenwhite.uz/#/references/natural-persons-export) · `/b/anor/mxsx/mr/natural_person$export`
  - [ ] [Jismoniy shaxs · Ro’yxat](https://api.greenwhite.uz/#/api-v2-list/natural-person-list) · `/b/anor/api/v2/mr/natural_person$list`

- [ ] **API-37 · Buyurtmani kerakli shartnomaga biriktirish**
  - **17.12.2026** · [HTTP 500](../tests/api/integrations/smartup/order_contracts.py). 314585582 buyurtmasida ikkinchi shartnoma 10304301, muddati 17.03.2027. 7-qadamda birinchi shartnomaning sonli contract_id=10304299 va ikkinchisining external_id=EQA015876ec7f1fB qiymatlari birga yuborildi. Smartup tushunarli rad javobi o‘rniga PL/SQL son formatiga o‘tkazish xatosini ikki urinishda ham qaytardi. Har ikki shartnoma saqlanib qoldi.
  - **Qadamlar.** Bir mijozga turli tashqi ID bilan ikki shartnoma yarating. Ikkinchisining muddatini yangilang va shu shartnoma bilan buyurtma yarating.
  - **Kutilgan natija.** Har ikkala shartnoma o‘z ID sini saqlaydi. Eksport va buyurtmada ikkinchi shartnoma kodi, mijoz, muddat va valyuta tegishli maydonlarda mos.
  - **Qo‘shimcha tekshiruv.** Birinchisining ichki ID si va ikkinchisining tashqi ID sini bir so‘rovda yuboring. Rad etilsin, ikkala yozuv o‘zgarmasin.
  - [ ] [Shartnoma · Import](https://api.greenwhite.uz/#/references/contract-import) · `/b/anor/mxsx/mkf/contract$import`
  - [x] [Shartnoma · Eksport](https://api.greenwhite.uz/#/references/contract-export) · `/b/anor/mxsx/mkf/contract$export`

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

- [x] **API-40 · Qaytarish sababini yaratish va sotuvda ishlatish**
  - **17.12.2026** · [Qayta tekshiruv o‘tdi](smartup-api-bosqichlar.md#qa-api40-marking). Qaytarish sababi 23866, sotuv 314626164, qaytarim 314626524. Qoldiq 6 → 7 dona, qarz 28 000 → 21 000 so‘m.
  - **Qadamlar.** Sabab yarating, shu kod bilan nomini yangilang. Eksportni ruxsatli web sessiyasi orqali oling va sinov qaytarimida uni tanlang.
  - **Kutilgan natija.** Bitta sabab ID si, yangilangan nom va qaytarimda aynan shu kod saqlanadi. Eksportning faqat sessiya bilan ishlashi alohida qayd etiladi.
  - **Qo‘shimcha tekshiruv.** Basic Auth bilan eksportga ruxsat berilmasligi kutiladi. Sessiya tayyor bo‘lmasa ijobiy tekshiruvni ochiq qoldiring. Noma’lum kod berilganda ID bo‘yicha qidiruvga o‘tishi tekshirilsin.
  - [x] [Qaytarish sababi · Import](https://api.greenwhite.uz/#/references/return-reason-import) · `/b/anor/mxsx/mdeal/return_reason$import`
  - [x] [Qaytarish sababi · Eksport](https://api.greenwhite.uz/#/references/return-reason-export) · Mavjud kod bo‘yicha nomi va ID si tasdiqlandi.
  - [x] Noma’lum kod bilan ID berilganda bitta sabab topildi. ID berilmaganda 154 ta ID filtrsiz ro‘yxatga mos keldi.

- [x] **API-41 · Marshrutdagi buyurtmalar tarkibini almashtirish**
  - **17.12.2026** · [O‘tdi](../tests/api/integrations/smartup/route_orders.py). 288599 marshrutidan №314591353 chiqarildi, №314591389 bir marta qoldi. Summalar 7 000 va 14 000 so‘m. Birinchi buyurtma kartasida QA576249 furgoni saqlanib qoldi. Alohida talab tasdiqlanmagani uchun bu kuzatuv xato sifatida sanalmadi.
  - **Qadamlar.** Bir sanaga A va B buyurtmalarni bitta furgon hamda ekspeditorga biriktiring. O‘sha logistika ID si bilan faqat B ni qayta yuboring.
  - **Kutilgan natija.** Avval ikkala ID, keyin faqat B marshrutda qoladi. A buyurtma kartasi saqlanadi va marshrutdan ajraladi. Ikkala summa ham avvalgidek.
  - **Qo‘shimcha tekshiruv.** Qatorlarni `deal_id` orqali ajrating. Ichki `deals[].external_id` logistika hujjatiga tegishli. Bir buyurtma ikkinchi marta qo‘shilmasin.
  - [x] [Logistika · Import](https://api.greenwhite.uz/#/documents-logistics/logistics-import) · `/b/trade/txs/tdeal/logistics$import`
  - [x] [Logistika · Eksport](https://api.greenwhite.uz/#/documents-logistics/logistics-export) · `/b/trade/txs/tdeal/logistics$export`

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

- [x] Dastlab bitta yangi ssenariyni alohida ishga tushirish. Xato bo‘lsa, to‘xtagan qadamni, aynan qaysi yozuv saqlanganini va sababni aniqlash.
- [ ] Umumiy yordamchi funksiya o‘zgarsa, faqat undan foydalanadigan eski va yangi ssenariylarni tanlash. Masalan, qaytarimdagi hisob-kitob o‘zgarsa API-03, API-08, API-10 va API-13 ni ko‘rib chiqish.
- [x] API-13–18 uchun Allure’dagi tashqi POST amallari va biznes tekshiruvlari qayta sanaldi. Takroriy manzillar bir marta hisoblandi.
- [x] API-19–25 alohida ishga tushirildi. API-24 da ishlatilgan ishlab chiqaruvchi importi API-27 ostida bir marta sanaldi.
- [ ] Tezkor sinov uchun avval API-13, API-14, API-20 va API-30 davomiyligini o‘lchash. Faqat mos o‘zgarishlarda kerakli bandni tanlash. Ikki soatlik to‘liq regressionni oddiy o‘zgarishlarga bog‘lamaslik.
- [ ] Reliz oldi guruhini shakllantirishdan avval ma’lumotlari mustaqil, qayta ishlashi tasdiqlangan ssenariylarni ajratish. Maxsus muhit talab qiladigan ishlarni alohida rejalashtirish.

<a id="api-step-1-results"></a>

**1-bosqich natijalari · 16.12.2026 · filial-pw378418**

| Test va kodi | Oxirgi urinish | Holat | Hujjat ID si | Natija | JUnit |
|---|---|---|---|---|---|
| [API-13](../tests/api/integrations/smartup/customer_returns.py) | 435,71 s | O‘tdi | 314331644, 314333459 | Har bir qaytarimdan keyin 7 dona va 7 000 so‘m avans. | [XML](../test-results/api/smartup-13/result.xml) |
| [API-14](../tests/api/integrations/smartup/order_lists.py) | 123,18 s | Ochiq | 314335578, 314335580 | V2, klassik eksport va kartalar mos. V3 da HTTP 403. | [XML](../test-results/api/smartup-14/result.xml) |
| [API-15](../tests/api/integrations/smartup/delivery.py) | 90,48 s | O‘tdi | 314337346 | TTN saqlandi, o‘zi olib ketishda transport tozalandi. | [XML](../test-results/api/smartup-15/result.xml) |
| [API-16](../tests/api/integrations/smartup/supplier_returns.py) | 144,92 s | O‘tdi | 417085, 417087 | Ikkala sinovda 8 dona qoldi. QQSli qaytarimda 1 200 so‘m QQS. | [XML](../test-results/api/smartup-16/result.xml) |
| [API-17](../tests/api/integrations/smartup/finance.py) | 67,85 s | O‘tdi | 109975519, 109975521 | Kassada +14 000 → +12 000 so‘m. Nol summa rad etildi. | [XML](../test-results/api/smartup-17/result.xml) |
| [API-18](../tests/api/integrations/smartup/bank.py) | 82,37 s | O‘tdi | 23748195, 23748198 | Bankda +70 000 → +80 000 so‘m. Manfiy summa rad etildi. | [XML](../test-results/api/smartup-18/result.xml) |

<a id="api-step-2-results"></a>

**2-bosqich natijalari · 16.12.2026 · filial-pw378418 va filial-pw2957269**

| Test va kodi | Oxirgi urinish | Holat | Hujjat yoki ombor ID si | Natija | JUnit |
|---|---|---|---|---|---|
| [API-19](../tests/api/integrations/smartup/warehouse_rooms.py) | 43,17 s | O‘tdi | 141055 | Ombor ikki zonadan faqat 254211 da qoldi. | [XML](../test-results/api/smartup-19/result.xml) |
| [API-20](../tests/api/integrations/smartup/warehouse_operations.py) | 242,01 s | O‘tdi | 4276753 | 10/0 → 6/4. Nol miqdor rad etildi. | [XML](../test-results/api/smartup-20/result.xml) |
| [API-21](../tests/api/integrations/smartup/warehouse_operations.py) | 135,18 s | O‘tdi | 622593 | Chiqim 2 dan 3 ga o‘zgardi. Qoldiq 7 dona. | [XML](../test-results/api/smartup-21/result.xml) |
| [API-22](../tests/api/integrations/smartup/stocktaking.py) | 88,11 s | O‘tdi | 454224 | Sanashdan keyin 9, 11 va 10 dona. Ikkala xato so‘rov ham rad etildi. | [XML](../test-results/api/smartup-22/result.xml) |
| [API-23](../tests/api/integrations/smartup/extra_cost.py) | 109,21 s | O‘tdi | 257858 | Tannarx 5 000 dan 6 000 so‘mga oshdi. Takroriy xarajat o‘tmadi. | [XML](../test-results/api/smartup-23/result.xml) |
| [API-24](../tests/api/integrations/smartup/currency_stock.py) | 98,55 s | O‘tdi | 2749615, 2749618 | 7 dona UZS, 3 dona USD. 2 USD uchun 20 000 so‘m. Jami 10 dona. | [XML](../test-results/api/smartup-24/result.xml) |
| [API-25](../tests/api/integrations/smartup/branch_transfer.py) | 331,56 s | O‘tdi | 820994, 820995 | Bekor qilish qoldiqni o‘zgartirmadi. A da 6, B da 4, yo‘lda 0 dona. | [XML](../test-results/api/smartup-25/result.xml) |

- [x] [Runner](../tests/api/integrations/smartup/test_smartup_runner.py) orqali API-19–25 bittadan bajarildi. Yakuniy 7 ta JUnit va Allure natijasi mos. 7 ta o‘tdi, 0 ta yiqildi, 0 ta tashlab ketildi. Oxirgi urinishlar jami 17 daqiqa 27,79 soniya. Bu vaqtga oldingi urinishlar kirmaydi.
- [x] 2-bosqichdagi 14 ta amal va API-27 dagi 1 ta ishlab chiqaruvchi importi tasdiqlandi. API-27 ning qolgan qadamlarini 3-bosqichda tekshiramiz.
- [x] A (23020156) va B (23019887) filiallarida Admin roli ishlatildi. ERP 162430 dastlab 23024892 da edi. Sinovda A (23020157) → B (23019889) → A o‘tishlari B ning boshlang‘ich qoldig‘i va qabuli uchun bajarildi. Yakunda litsenziya qayta o‘qildi. U faqat 23024892 ga biriktirilgan.
- [x] Ombor 140988, xarid statusi 11095, kassa 102904 kodi, kassa zonasi va valyutalari avvalgi holatda. Yaratilgan QA tovarlari, ombor va sinov hujjatlari saqlandi. API-25 da Excel kutubxonasi standart uslub haqida ogohlantirdi. Hisobot qiymatlari o‘qildi va tekshirildi.
- [x] API-01–18 ning saqlangan natijalari solishtirildi. Avvalgi testlar, SCN-041 guruhi va to‘liq regression qayta ishga tushirilmadi. SCN-041 ning qabul qilish qadamlari API-25 da ishlatildi.

**Dastlabki 25 ssenariy tarixi.** Jami 25 ta ssenariy yozildi. 24 tasi o‘tdi, API-14 da V3 uchun ruxsat yetishmadi. 40 ta qo‘shimcha ssenariyning 13 tasi yozildi, 27 tasi (API-26–52) rejada. Keyingi bosqich [tovar, narx va aksiya](#api-step-3).
