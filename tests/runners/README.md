# Test modullari va runnerlar

[Universal runner](../../scripts/runner/run_plan.py) uchun [run_config.toml](../../run_config.toml)ni
sozlang va repo ildizida `./run_tests.sh --dry-run` bilan tanlovni ko‘ring.
`./run_tests.sh` tanlangan UI yoki API tayyorlovini `setup.new_code = 1` bo‘lsa
bir marta bajaradi. `0` bo‘lsa saqlangan tayyorlovni tekshiradi.
Mavjud kompaniyada `setup.disable_license_policy = 0` bo‘lishi kerak.
Har modul va uning qayta urinishlari shu tayyorlovning tekshirilgan nusxasini oladi.

[Order](../test_orders/run.py) va [Purchase](../test_purchases/run.py) alohida ishlaydi.
[groups.py](groups.py) ikkala modulning katalogini pytest, Allure va Telegram uchun birlashtiradi.
[module_cli.py](module_cli.py) tanlangan modulning parametrlarini o‘qiydi.

```text
tests/
├── conftest.py                   ← umumiy pytest fixture va hooklar
├── runners/                      ← plaginlar, modul tanlovi, retry va sessiya
├── shared/                       ← brauzer, login, diagnostika
├── api/                          ← HTTP testlari va tayyorlov
├── test_setup/                    ← UI tayyorlovi
├── test_visit/                    ← mobil tashriflar
├── test_reports/                  ← integratsiya hisobotlari
├── test_forms/                    ← formalar
├── test_action/                   ← aksiyalar
├── test_suppliers/                ← yetkazib beruvchilar
├── test_bugfix/                   ← tuzatilgan xatolar (regressiondan keyin)
├── test_retry/test_orders/        ← SCN-015, Order uzilishlarini tekshirish
├── test_orders/
│   ├── run.py                    ← faqat Order
│   ├── test_<guruh>/             ← aksiya, limit, chegirma va boshqa biznes guruhlari
│   │   ├── runners/              ← SCN runnerlari, setup va biznes testlari
│   │   ├── setup_cases/          ← guruhga xos tayyorlov qadamlari mavjud bo‘lsa
│   │   └── business_cases/       ← guruhga xos biznes qadamlari
│   ├── runners/                  ← SCN-029
│   ├── setup_cases/              ← guruhlararo tayyorlov
│   ├── business_cases/           ← SCN-029
│   ├── helpers/                  ← YORDAMCHILAR: flow, login, model, hisobot
│   └── conftest.py               ← Order fixturelari va retry/dependency hooklari
└── test_purchases/run.py         ← faqat Purchase
```

## Men nimani ochaman?

| Maqsad | Fayl yoki papka |
|---|---|
| Modulni ishga tushirish | `./run_tests.sh orders` yoki `./run_tests.sh purchases` |
| Order qayta urinishlarini tekshirish | `./run_tests.sh retry-orders` · [SCN-015](../test_retry/test_orders/test_recovery_runner.py) |
| Guruhni tanlash, uning testlarini ko‘rish | [runners/](../test_orders/runners/README.md) |
| Test kimga bog‘liqligini ko‘rish | Runnerdagi test tepasidagi `@pytest.mark.order_requires(...)` |
| Setupning qadamlarini o‘zgartirish | [Guruhlar](../test_orders/README.md) va [umumiy tayyorlov](../test_orders/setup_cases/) |
| Biznes testining qadam va expected natijasini o‘zgartirish | [Guruhlar bo‘yicha testcase’lar](../test_orders/README.md) |
| Takror ishlatiladigan UI amallarini topish | [helpers/flows/](../test_orders/helpers/flows/) |
| Login/context/fixturelarni tushunish | [Order conftest.py](../test_orders/conftest.py), [group_auth.py](../test_orders/helpers/group_auth.py) |
| Retry qarorini ko‘rish | [immediate.py](helpers/retry/immediate.py) |
| Guruhlar kodi va tartibi, qadamlar bog‘liqligi | [Guruhlar](../test_orders/groups.py) · [Bog‘liqlik tekshiruvi](../test_orders/helpers/ordering.py) |
| Allure ko‘rinishini boshqarish | [reporting.py](../test_orders/helpers/reporting.py), [run_overview.py](../test_orders/helpers/run_overview.py) |
| Ko‘chirilgan 18 ta ssenariyni topish | [Ssenariy va runnerlar jadvali](../test_orders/README.md#migratsiya) |

## Runner, test va helper farqi

**Runner** testlar tartibini belgilaydi. Uning `test_*` funksiyasi dependency va
hisobot nomiga ega. SCN-001 ning beshta testi va buyurtma statuslari bo‘yicha biznes qadamlari [bitta faylda](../test_orders/test_statuses/runners/test_statuses_runner.py).

**Testcase** — setup yoki biznes tekshiruvining qadamlari va kutilgan natijasi.
Ular `setup_cases/` va `business_cases/` ichida. Bu yerdagi `run_*` funksiyalarni
runner chaqiradi; ishga tushiriladigan `test_*` funksiyalar `runners/` ichida.

**Helper** — testlar qayta ishlatadigan kod. Uni alohida test sifatida Run qilish
kerak emas. `conftest.py`ni pytest o‘zi yuklaydi.

Misol: [to‘lov runneri](../test_orders/test_payments/runners/test_payments_runner.py) →
[to‘lov testcase’i](../test_orders/test_payments/business_cases/partial_full_payment.py) →
[hisob-kitob amallari](../test_orders/helpers/flows/settlement.py).

## Ishga tushirish yo‘llari

Buyruqlar repo ildizidan bajariladi. Bu qo‘llanma; faylni o‘qish testni boshlamaydi.

```sh
# Faqat Order
./.venv/bin/python tests/test_orders/run.py

# Guruh kodlari, biznes nomlari va fayl yo‘llarini ko‘rish
./.venv/bin/python tests/test_orders/run.py --list-groups

# Order + aksiya guruhidagi barcha SCNlar
./.venv/bin/python tests/test_orders/run.py --category promotions

# Faqat Purchase (SCN-030–036)
./.venv/bin/python tests/test_purchases/run.py

# Ombor kirimi guruhi (SCN-030 va SCN-033)
./.venv/bin/python tests/test_purchases/run.py --category receipts

# Faqat avtomatik va qisman ombor kirimi
./.venv/bin/python tests/test_purchases/run.py --group SCN-030

# Faqat SCN-001 — Order statuslari
./.venv/bin/python tests/test_orders/run.py --group SCN-001
```

Alohida modul buyrug‘i uchun shu server va kompaniyaga mos muvaffaqiyatli API tayyorlovi kerak.
Yangi ma’lumotlar kerak bo‘lsa, avval `./run_tests.sh api-setup`ni bajaring.
`run.py` ishga tushadigan guruhlarni [ro‘yxatdan](groups.py) oladi.
SCN-015 faqat alohida tanlanadi. Uning 5 ta tayyorlov qadami va 11 ta tekshiruvi bor.
U boshqariladigan uzilishlardan so‘ng bitta qayta urinishda buyurtma va to‘lovlar
takrorlanmasligini tekshiradi. Yakuniy natija `suite-outcome.json`da saqlanadi.

### SCN-041 · A filialidan B filialiga 4 dona jo‘natish

API setupning 25-qadami B filialini va operatorini tayyorlaydi.
UI rejasida [modul tayyorlovi](../test_setup/plan_data.py) ham shu funksiyani chaqiradi. SCN-041
ularni tasdiqlangan `data_store.json` faylining `receiver` bo‘limidan oladi.
Shundan keyin guruhni `./.venv/bin/python tests/test_orders/run.py --group SCN-041` bilan ishga tushiring.
Har safar yangi tovarni jo‘natishdan oldin B filialining «Наборы ТМЦ» to‘plamiga bog‘laydi.
B operatori ishlatayotgan litsenziya qabul tekshiruvi tugaganda A operatoriga qaytariladi.

### Purchase guruhlari

| `--category` | Allure guruhi | SCN |
|---|---|---|
| `receipts` | Purchase + ombor kirimi | 030, 033 |
| `returns_writeoffs` | Purchase + qaytarish va hisobdan chiqarish | 031, 035 |
| `payments` | Purchase + yetkazib beruvchiga to‘lov | 032 |
| `expenses` | Purchase + qo‘shimcha xarajat va tannarx | 034, 036 |

Allure’da bo‘lim, flow va test kodlari bir-biriga bog‘langan. Masalan, **S1 · Order + chegirma → S1-F1 · Tayyor va qo‘lda chegirma → S1-F1 · Biznes flow → S1-F1-T07**.
Repo ildizidan `./.venv/bin/python tests/test_orders/run.py --locate S1-F1-T07` testning fayli va funksiyasini chiqaradi. `--category S1` bo‘limni, `--group S1-F1` flow’ni tanlaydi. Avvalgi `--group SCN-009` ham shu flow’ni tanlaydi.
SCN-029 xarid, kirim, sotuv, mijoz to‘lovi va qaytarishni bog‘laydi. Bu ssenariy Order modulida bir marta bajariladi.

| Guruh | Biznes tekshiruvi |
|---|---|
| SCN-030 | Avtomatik kirim va bir xaridni ikki qismda qabul qilish. |
| SCN-031 | Qabul qilingan partiyadan yetkazib beruvchiga qaytarish, ombor qoldig‘i, qarz va avans. |
| SCN-032 | Yetkazib beruvchiga qisman va yakuniy to‘lov, avansni qarzga yopish. |
| SCN-033 | Qabul qilingan so‘rov → xarid buyurtmasi → xarid → ombor kirimi. |
| SCN-034 | Qo‘shimcha xarajatni qisman qabul qilingan partiya tannarxiga qo‘shish. «Прочие операционные расходы» uchun «Расход» ixtiyoriy: 3 000 so‘mlik hujjat analitika bo‘sh holda o‘tkaziladi va ro‘yxatdan qayta tekshiriladi. |
| SCN-035 | «На таможне» xarididan 2 dona hisobdan chiqarishni webda yaratish. Mobil ombor API orqali 2 donani tasdiqlash va 10 donalik kirimni yakunlash. Webda ikkala hujjat «Завершено», shu partiyada 8 dona mavjud, 8 dona erkin va 0 dona band. |
| SCN-036 | Uch mahsulotli xarid qoralamasidagi xarajatni miqdorga ko‘ra taqsimlash. Miqdorni tahrirlash va qayta saqlashdan keyin xarajat hujjatda qoladi. [DEV-11027](https://smartupx.atlassian.net/browse/DEV-11027). |

## Ushbu branchdagi retry chegarasi

Yiqilgan testni Allure’da oching. Tavsif boshida xato chiqqan qadam, kutilgan va kuzatilgan natija,
runner funksiyasi hamda dalilda mavjud fayl va qator ko‘rsatiladi. Shu ma’lumotlar
«Qisqa QA natijasi» ilovasida ham bor. IDE’da `fayl.py:qator` orqali kodni ochish mumkin.
GitHub Actions’da yozilgan yangi xatolarda kod havolasi run commitidagi qatorni ochadi.
Eski natijada qator raqami faqat o‘sha urinishning traceback’idan olinadi.

Allure’da testni ochganda `Bog‘liq test` maydonlari uning bevosita dependencylarini
test kodi va nomi bilan ko‘rsatadi. Bog‘liqlik bo‘lmasa bu alohida yoziladi.
Yakuniy `Qisqa QA natijasi`da dependencylar va mavjud bloklanish sababi ham chiqadi.
`Execution`da setup, test va teardownning qayd etilgan Allure steplari saqlanadi;
`Allure qadamlari` ilovasida ichki qadamlar, status va davomiylik ham bor.
Boshlanmagan qadamlar taxmin qilib qo‘shilmaydi. Eski runlarda dependency yoki
qadam dalili bo‘lmasa bu ochiq ko‘rsatiladi; eski hisobot avtomatik qayta yozilmaydi.

Har bir Order testida birinchi xatodan keyin keyingi test boshlanishidan
oldin bir marta qayta urinish mumkin. `--order-retries=0` uni o‘chiradi.
Retry birinchi urinishdagi TTN yoki kirim raqamini qayta ishlatadi. Serverda
saqlanishi noaniq hujjatni qayta yuborish bloklanadi. Ikkala urinishning
natijasi va dalillari Allure’da bitta test ostida saqlanadi.
`--maxfail=0` mustaqil testlarni davom ettiradi; boshqa qiymat yakuniy xatolar limitidir.
Bu hujjat PASS hisoboti emas; runtime tekshiruvi alohida bajariladi.

Ko‘chirish source hashni o‘zgartiradi. Eski retry/resume dalillari qayta
yozilmaydi; moslik tekshiruvlari saqlanadi.
