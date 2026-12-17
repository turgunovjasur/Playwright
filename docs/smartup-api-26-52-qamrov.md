# Smartup Online · API-26–52 bo‘yicha qamrov

17.12.2026 · [Bosqichlar va ochiq ishlar](smartup-api-bosqichlar.md) · [Dastlabki 27 ssenariy va metodlar](smartup-api-biznes-reja.md#api-step-3)

**Birinchi 7 ta ssenariydan 6 tasi o‘tdi.** [API-40 qayta tekshirildi](smartup-api-bosqichlar.md#qa-api40-marking). [API-37](smartup-api-bosqichlar.md#qa-retest) da harf qatnashgan tashqi ID bilan HTTP 500 takrorlandi. Qolgan 20 tasi keyingi ishlar ro‘yxatida.

Quyidagi baho kodni o‘qish asosida berildi. “Mavjud” ustuni yozilgan tekshiruvni bildiradi. Keyingi jonli tekshiruvlar [checklistning 4-bosqichida](smartup-api-bosqichlar.md#natija-4) berilgan. Havolalar qayta ishlatish mumkin bo‘lgan kodga olib boradi.

## 1. Birinchi navbatdagi 7 ta jarayon

| ID va natija | Dastlabki qamrov | Qo‘shilgan tekshiruv |
|---|---|---|
| API-30 · O‘tdi | [Narx importi](../tests/api/integrations/smartup/contracts/products/test_product_price_import.py) yangi qiymatni eksportda topadi. [Buyurtma](../tests/api/integrations/smartup/sale.py) narxni 7 000 qilib yuboradi. | Bitta tovarda 2 × 7 000 arxivlanadi. Narx 7 500 ga o‘zgargach yangi buyurtma 15 000, avvalgisi 14 000 qoladi. Tavsiya narxi 8 000. |
| API-37 · HTTP 500 | [Shartnoma importi](../tests/api/integrations/smartup/contracts/partners/test_contract_import.py) mijoz va valyutani bitta shartnomada tekshiradi. | Bir mijozga ikkita shartnoma ochish. Ikkinchisining muddatini o‘zgartirish. Buyurtma ikkinchisiga bog‘langanini va birinchi hujjat o‘zgarmaganini qayta o‘qish. |
| API-40 · O‘tdi | [Sabab eksporti](../tests/api/integrations/smartup/contracts/partners/test_return_reason_export.py) sababni yaratib topadi. [Qaytarim](../tests/api/integrations/smartup/customer_returns.py) mavjud sababni tanlaydi. | Shu testda yangi sabab yaratish, nomini yangilash va ID saqlanishini ko‘rish. Aynan shu kodni yangi sotuvning qaytarimida tekshirish. |
| API-28 · O‘tdi | [Tovar importida](../tests/api/integrations/smartup/contracts/products/test_inventory_import.py) o‘lchov birligi tekshiriladi. | Bir ID dagi qadoqni 12 donaga yangilash. Shtrix-kod takrorlanmasligi, V2 va buyurtma miqdori mosligini tekshirish. |
| API-31 · O‘tdi | [Xizmat](../tests/api/integrations/smartup/contracts/products/test_service_import.py) alohida saqlanadi. | Bitta buyurtmaga 7 000 so‘mlik tovar va 3 000 so‘mlik xizmat qo‘shish. Yakuniy summa 10 000. Ombordan faqat bir dona tovar chiqishi kerak. |
| API-35 · O‘tdi | [Yuridik mijoz](../tests/api/integrations/smartup/contracts/partners/test_legal_person_import.py) kod bilan yaratiladi. | Bir ID ni saqlagan holda manzil va zonani A dan B ga yangilash. Koordinata saqlanganini, A bog‘lanishi uzilganini va buyurtma egasi mosligini tekshirish. |
| API-41 · O‘tdi | [Logistika importi](../tests/api/integrations/smartup/contracts/logistics/test_logistics_import.py) bitta buyurtmani marshrutga bog‘laydi. | Bitta marshrutga A va B ni biriktirish. Xuddi shu ID bilan faqat B ni qoldirish. A saqlanadi, ikkala summa o‘zgarmaydi. |

### Birinchi uchta test uchun muhim shartlar

- [ ] **API-30.** Narx berilmaganida buyurtma importi katalog narxini o‘zi oladimi, aniqlash. Majburiy narx kerak bo‘lsa katalogdan o‘qilgan narx yuboriladi. Bunda tekshiruv eski hujjat summasi saqlanishini isbotlaydi. Avtomatik narx tanlash alohida qoladi.
- [ ] **API-37.** Ikkala shartnomada ham mijoz bir xil bo‘lsin. Shartnomalar ID si va kodi har xil bo‘lsin. Javobda shartnoma ID si yoki kodi tekshirilsin. Faqat mijoz mosligi yetarli emas.
- [x] **API-40.** API serverida sessiya ochish, yangi sabab yaratish, nomini o‘zgartirish, sotuv va qaytarimdan keyin qoldiq bilan qarzni solishtirish.
- [x] **API-40.** Noma’lum kod va mavjud ID bilan bitta sabab topildi. ID berilmaganda barcha ID lar filtrsiz ro‘yxatga mos keldi.

## 2. Mavjud sinovlardan foydalaniladigan 8 ta holat

| ID | Mavjud | Yetishmayotgan tekshiruv |
|---|---|---|
| API-26 | [Mahsulot guruhi](../tests/api/integrations/smartup/contracts/products/test_product_group_import.py) ichki tur bilan saqlanadi. | Yangilashda ikkala tur saqlanadi. V2 da guruh ID si mos. Tovarda B turi qoladi. |
| API-27 | [Ishlab chiqaruvchi](../tests/api/integrations/smartup/contracts/products/test_producer_import.py) alohida kontragent bilan yaratiladi. | Bir xil kod qayta yuborilganda ID o‘zgarmaydi. Ikkinchi tashkilot yaratilmaydi. Tovar shu ishlab chiqaruvchiga bog‘lanadi. |
| API-29 | [Narx turi](../tests/api/integrations/smartup/contracts/products/test_price_type_import.py) so‘mda saqlanadi. | Shu kod bilan nomini o‘zgartirish. ID, valyuta, karta va sahifalardagi noyob yozuvlar soni mosligini tekshirish. |
| API-33 | [Mahsulot surati](../tests/api/integrations/smartup/contracts/products/test_product_photo_import.py) biriktiriladi. | Ikki xil QA faylida asosiy va qo‘shimcha suratni ajratish. Boshqa tovarning rasmlari o‘zgarmaydi. |
| API-36 | [Jismoniy mijoz](../tests/api/integrations/smartup/contracts/partners/test_natural_person_import.py) kod bilan saqlanadi. | Mijozni buyurtmada ishlatib, keyin nofaol qilish. Eksportdan yo‘qolganini va ID bo‘yicha holatini alohida tekshirish. |
| API-38 | [Savdo zonasi](../tests/api/integrations/smartup/contracts/partners/test_room_import.py) yaratiladi. | Kod harflari registrini almashtirib yangilash. Bitta zona, oldingi ID, yangi nom va mijoz bog‘lanishini tekshirish. |
| API-51 | [Ishlab chiqarish qoralamasi](../tests/api/integrations/smartup/contracts/accounting/test_init_manufacture_balance_import.py) o‘sha ID bilan yangilanadi va o‘tkazilmagan holatda qoladi. | Yangi kodlar ro‘yxati saqlanganini, markirovka holatini va o‘tkazilgan qoldiq o‘zgarmaganini o‘qish. |
| API-52 | [Ish haqi](../tests/api/integrations/smartup/contracts/accounting/test_payroll_book_import.py) alohida xodimga yoziladi. Hujjat raqami qayta o‘qiladi. | Sinov xodimi, oy, hisoblash stavkasi, ushlanma va yaxlitlash asosida sof summani hisoblash. O‘sha oy uchun hujjat bittaligini tekshirish. |

## 3. Sozlama yoki maxsus ma’lumot talab qiladigan 12 ta holat

| ID | Mavjud | Sinov uchun nima kerak va nima tekshiriladi |
|---|---|---|
| API-32 | [Aksiya eksporti](../tests/api/integrations/smartup/contracts/campaigns/test_action_export.py) son va sahifani solishtiradi. | Faol, kelajakdagi va nofaol QA aksiyalari. To‘g‘ri filialda bir donaga sovg‘a yo‘q, ikki donaga bitta sovg‘a. |
| API-34 | [Mijoz guruhini yangilash](../tests/api/integrations/smartup/contracts/partners/test_person_group_import.py) bor. | Yangi guruh yaratishdagi ochiq muammoni hisobga olish. Ikki guruh va tur tayyorlash. Nom o‘zgarishi faqat tanlangan guruhga ta’sir qilishi kerak. |
| API-39 | [Shtat importi](../tests/api/integrations/smartup/contracts/partners/test_robot_import.py) bitta zona bilan ishlaydi. | Ikkita QA zona va alohida shtat. A bog‘lanishini olib tashlaganda B va avvalgi rollar saqlansin. Matnli kod eksportidagi muammoni ID bo‘yicha tekshiruvdan ajratish. |
| API-42 | [Tashriflar jamlanmasi](../tests/api/integrations/smartup/contracts/visits/test_visit_aggregated_export.py) uchun test bor. | Jamlanma metodi ishlashi, bitta yakunlangan tashrif va bitta qoralama kerak. Bir xil filial va davr bo‘yicha son faqat bittaga oshishi lozim. |
| API-43 | [Displeylar](../tests/api/integrations/smartup/contracts/visits/test_displays_export.py) va planogramma sanasi tekshiriladi. | Bitta tashrif, ikki displey, surat va sabab. Reja 10, amalda 8, farq 2. Uskuna va rasm shu tashrifniki bo‘lsin. |
| API-44 | [Narx yorliqlari](../tests/api/integrations/smartup/contracts/visits/test_price_tags_export.py) sana bilan olinadi. | Bir tovar, ikki tashrif, narxlar 7 200 va 7 400. Birgalikdagi eksport ikkala tashrifni saqlaydi. Katalog narxi o‘zgarmaydi. |
| API-45 | [Javon ulushi](../tests/api/integrations/smartup/contracts/visits/test_shelf_shares_export.py) sanasi tekshiriladi. | Alohida tashrifga o‘z mahsulotimizdan 6 dona, raqibnikidan 4 dona. Tovarlar aralashmaganini va ulush 60% ekanini hisoblash. |
| API-46 | [Uskuna arizasi](../tests/api/integrations/smartup/contracts/equipment/test_equipment_request_import.py) ochiladi, bekor qilish alohida tekshiriladi. | Uskuna moduli va sinov shartnomasi kerak. Shartnomasiz rad etilgach, o‘sha arizani shartnoma bilan yakunlash. |
| API-47 | [Ko‘chirish](../tests/api/integrations/smartup/contracts/equipment/test_equipment_movement_import.py) va seriya qoldig‘i alohida tekshiriladi. | Ikki mijoz va bitta noyob seriya. Barcha bosqichlarda hujjat ID si o‘zgarmasligi, oxirida uskuna faqat B da qolishi kerak. |
| API-48 | [Kassani ulash va ajratish](../tests/api/integrations/smartup/contracts/logistics/test_logistics_detach_cash_register.py) yozilgan. | Sinov Arca kassasi va `uz` moduli kerak. Bor testga ikkinchi furgon o‘zgarmagani va logistika eksporti bo‘yicha tekshiruv qo‘shish. |
| API-49 | [Bitta markirovka kodi](../tests/api/integrations/smartup/contracts/orders/test_order_attach_marking_codes.py) uchun test bor. | Marking ruxsati, ikki dona va ikki erkin QA kodi. Bitta kod bilan urinishda qisman yozuv qolmasin. Ikki kod bilan arxiv tarixigacha solishtirish. |
| API-50 | [Qutini ajratish](../tests/api/integrations/smartup/contracts/warehouse/test_marking_disaggregation.py) va takroriy rad javobi yozilgan. | Ichki kodli alohida QA qutisi, ruxsat va harakatlar jurnali kerak. Quti arxivini, ichki kodlar holatini va jurnalga bitta harakat tushganini tekshirish. |

Har bir test o‘zining QA yozuvlarini tayyorlaydi. Tasdiqlangan API setupdan umumiy filial va profil olinadi. Boshqa test yangi hujjat yaratib berishini kutish yoki UI testini ishga tushirish talab qilinmaydi. Natijani HTTP orqali o‘qish imkoni tasdiqlanmagan holat ochiq qoladi.
