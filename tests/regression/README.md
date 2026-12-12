# Regression: qayerdan boshlash kerak?

**Joriy Order guruhlarining asosiy runneri — [run.py](run.py).**
Guruhlar ro‘yxati va tartibi [groups.py](test_orders/groups.py)dagi
`GROUP_RUNNERS` va `GROUP_NAMES`da. Har bir guruhdagi testlar soni [runnerlar jadvalida](test_orders/runners/README.md) ko‘rsatilgan.

```text
regression/
├── run.py                        ← ASOSIY RUNNER: barcha Order guruhlari
├── conftest.py                   ← umumiy pytest fixture va hooklar
├── test_orders/
│   ├── runners/                  ← GURUH RUNNERLARI: tartib + dependency
│   ├── setup_cases/              ← TESTLAR: katalog, narx, qoldiq, klient, aksiya
│   ├── business_cases/           ← TESTLAR: to‘lov, status, qaytarish, limit...
│   ├── helpers/                  ← YORDAMCHILAR: flow, login, model, hisobot
│   ├── verification/             ← mexanizmni tekshiruvchi alohida runner
│   └── conftest.py               ← Order fixturelari va retry/dependency hooklari
├── helpers/                      ← umumiy runtime, retry, readiness, sessiya
└── legacy/                       ← ESKI suite; asosiy suite tarkibiga kirmaydi
```

## Men nimani ochaman?

| Maqsad | Fayl yoki papka |
|---|---|
| Barcha joriy guruhlarni boshlash | [run.py](run.py) |
| Guruhni tanlash, uning testlarini ko‘rish | [runners/](test_orders/runners/README.md) |
| Test kimga bog‘liqligini ko‘rish | Runnerdagi test tepasidagi `@pytest.mark.order_requires(...)` |
| Setupning qadamlarini o‘zgartirish | [setup_cases/](test_orders/setup_cases/) |
| Biznes testining qadam va expected natijasini o‘zgartirish | [business_cases/](test_orders/business_cases/) |
| Takror ishlatiladigan UI amallarini topish | [helpers/flows/](test_orders/helpers/flows/) |
| Login/context/fixturelarni tushunish | [Order conftest.py](test_orders/conftest.py), [group_auth.py](test_orders/helpers/group_auth.py) |
| Retry qarorini ko‘rish | [immediate.py](helpers/retry/immediate.py) |
| Guruhlar kodi va tartibi, qadamlar bog‘liqligi | [Guruhlar](test_orders/groups.py) · [Bog‘liqlik tekshiruvi](test_orders/helpers/ordering.py) |
| Allure ko‘rinishini boshqarish | [reporting.py](test_orders/helpers/reporting.py), [run_overview.py](test_orders/helpers/run_overview.py) |
| Oldingi regression suite | [legacy/](legacy/README.md) |

## Runner, test va helper farqi

**Runner** testlar tartibini belgilaydi. Uning `test_*` funksiyasi dependency va
hisobot nomiga ega. SCN-001 ning beshta testi va buyurtma statuslari bo‘yicha biznes qadamlari [bitta faylda](test_orders/runners/test_statuses_runner.py).

**Testcase** — setup yoki biznes tekshiruvining qadamlari va kutilgan natijasi.
Ular `setup_cases/` va `business_cases/` ichida. Bu yerdagi `run_*` funksiyalarni
runner chaqiradi; ishga tushiriladigan `test_*` funksiyalar `runners/` ichida.

**Helper** — testlar qayta ishlatadigan kod. Uni alohida test sifatida Run qilish
kerak emas. `conftest.py`ni pytest o‘zi yuklaydi.

Misol: [to‘lov runneri](test_orders/runners/test_payments_runner.py) →
[to‘lov testcase’i](test_orders/business_cases/payments/partial_full_payment.py) →
[hisob-kitob amallari](test_orders/helpers/flows/settlement.py).

## Ishga tushirish yo‘llari

Buyruqlar repo ildizidan bajariladi. Bu qo‘llanma; faylni o‘qish testni boshlamaydi.

```sh
# Joriy barcha Order guruhlari
./.venv/bin/python tests/regression/run.py

# Guruh kodlari, biznes nomlari va fayl yo‘llarini ko‘rish
./.venv/bin/python tests/regression/run.py --list-groups

# Faqat SCN-001 — Order statuslari
./.venv/bin/python tests/regression/run.py --group SCN-001
```

Butun `tests/regression/` papkasini birga Run qilmang: ichida joriy suite, eski
suite va verification bor. Ular bitta target emas. API baseline avval tayyor
bo‘lishi kerak; `run.py` uni yashirincha yaratmaydi.

### SCN-041 · A filialidan B filialiga 4 dona jo‘natish

API setupning 25-qadami B filialini va operatorini tayyorlaydi. SCN-041
ularni tasdiqlangan `data_store.json` faylining `receiver` bo‘limidan oladi.
Shundan keyin guruhni `./.venv/bin/python tests/regression/run.py --group SCN-041` bilan ishga tushiring.
Har safar yangi tovarni jo‘natishdan oldin B filialining «Наборы ТМЦ» to‘plamiga bog‘laydi.
B operatori ishlatayotgan litsenziya qabul tekshiruvi tugaganda A operatoriga qaytariladi.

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

Har bir Order regression testida birinchi xatodan keyin keyingi test boshlanishidan
oldin bir marta qayta urinish mumkin. `--order-retries=0` uni o‘chiradi.
Retry birinchi urinishdagi TTN yoki kirim raqamini qayta ishlatadi. Serverda
saqlanishi noaniq hujjatni qayta yuborish bloklanadi. Ikkala urinishning
natijasi va dalillari Allure’da bitta test ostida saqlanadi.
`--maxfail=0` mustaqil testlarni davom ettiradi; boshqa qiymat yakuniy xatolar limitidir.
Bu hujjat PASS hisoboti emas; runtime tekshiruvi alohida bajariladi.

Ko‘chirish source hashni o‘zgartiradi. Eski retry/resume dalillari qayta
yozilmaydi; moslik tekshiruvlari saqlanadi.
