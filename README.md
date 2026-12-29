# Smartup ERP testlari

[Joriy ish rejasi, bajarilgan ssenariylar va keyingi vazifalar](ROADMAP.md)

Playwright va pytest testlari modul bo‘yicha ajratilgan. Har bir modulni alohida ishga tushirish, Allure hisobotini ko‘rish va xatoni trace orqali tahlil qilish mumkin.

Yangi autotestlar [Smartup QA bo‘limining yo‘l xaritasi](skills/project-guide/references/autotest-roadmap.md) asosida rejalashtiriladi. [Batafsil reja (PDF)](docs/plans/smartup-qa-batafsil-roadmap.pdf) · [Word nusxasi](docs/plans/smartup-qa-batafsil-roadmap.docx)

### Hujjatlar va test natijalari

| Papka | Nima saqlanadi |
|---|---|
| [docs/plans/](docs/plans/) | API, UI va biznes test rejalari, yo‘l xaritalari |
| [docs/reports/](docs/reports/) | API qamrovi va A2 migratsiyasi hisobotlari |
| [docs/archive/](docs/archive/) | Oldingi regression rejasi, reliz jurnali va eski Excel shabloni |
| `test-results/` | Runnerlar yaratadigan API setup maʼlumotlari, Allure natijalari, tarix va trace fayllari |

`docs/plans/local/` va `docs/reports/local/` ichidagi ishchi hujjatlar GitHub’ga yuborilmaydi.
Saqlangan PDF hisobotlar `docs/reports/local/pdf/` ichida. Eski jurnallardagi ayrim havolalar faqat tegishli sinov natijalari saqlangan kompyuterda ochiladi.

---

## Mundarija

- [O‘rnatish](#tezkor-boshlash)
- [Modul tanlash](#targetlar)
- [Test qamrovi](#test-qamrovi)
- [Order va Purchase guruhlari](tests/runners/README.md)
- [Test natijalari](#test-natijalari)
- [Allure hisoboti](#allure-hisoboti)
- [Trace Viewer](#trace-viewer)
- [Codegen](#codegen)

## <a id="tezkor-boshlash"></a>🚀 Tezkor boshlash — gitdan klon qilgandan hisobot olgungacha

Loyihani yangi olgan odam quyidagi qadamlarni **ketma-ket** bajaradi. Buyruqlar **macOS, Linux va Windows** uchun alohida berilgan — o'z tizimingizdagi varianti bo'yicha yuring. Oxirida testlar ishga tushadi va Allure hisoboti brauzerda ochiladi.

### <a id="loyihani-klon-qilish"></a>1. Loyihani klon qilish

Barcha tizimlarda bir xil:

```bash
git clone https://github.com/turgunovjasur/Playwright.git
cd Playwright
```

### <a id="tizim-talablarini-tekshirish"></a>2. Tizim talablarini tekshirish

**macOS / Linux:**
```bash
python3 --version      # 3.11+ bo'lishi kerak
node --version
npm --version
```

**Windows (PowerShell):**
```powershell
python --version       # 3.11+ bo'lishi kerak
node --version
npm --version
```

Allure Report 3 CLI repo ichida `package-lock.json` bilan pin qilingan. Global
Allure CLI va Java o'rnatilmaydi; Node.js va npm yetarli.

> Python yo'q bo'lsa → https://www.python.org/downloads/ (Windowsda o'rnatishda **"Add Python to PATH"** ni belgilang).

### <a id="virtual-muhit"></a>3. Virtual muhit yaratish va aktivlashtirish

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

> Windows PowerShell'da script ishga tushmasa (execution policy xatosi), bir marta:
> `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`

### <a id="python-paketlari"></a>4. Python paketlarini o'rnatish

Virtual muhit aktiv bo'lgach, barcha tizimda bir xil:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
npm ci
```

### <a id="chromium"></a>5. Chromium brauzerini o'rnatish

```bash
python -m playwright install chromium
```

> Linuxda birinchi marta tizim kutubxonalari yetishmasa: `python -m playwright install-deps chromium` (sudo so'rashi mumkin).

### <a id="test-credentiallari"></a>6. Test credentiallarini tayyorlash

Server va kirish ma’lumotlari lokal `.env`dan olinadi. U bo‘lmasa CLI yoki muhit
qiymatlari ishlatiladi. Server manzilini `COMPANY_URL` yoki `--url <server_url>` orqali bering.
`URL` environment nomi ham alias sifatida qabul qilinadi; `COMPANY_URL` ustun.

User yaratish, uning parolini tasdiqlash va web/mobile user loginlari bitta
`USER_PASSWORD` qiymatidan foydalanadi. Uni lokal `.env` yoki shell environmentda
bering. `check_requiremants()` barcha runlar boshida, jumladan Forms/Report
uchun ham, bu parolni va ish rejimiga mos credentiallarni tekshiradi.
Mavjud setup userini ishlatganda uning haqiqiy parolini bering.

Server URL bo‘sh joysiz va oxirida `/`siz yoziladi. Ijro sozlamalari
[run_config.toml](run_config.toml) ichida. Eski `.env`dagi ijro kalitlari e’tiborga olinmaydi.

Mavjud company bilan ishlaganda:

```bash
--company-code <company_code> --company-password <company_password>
```

Bu login pagega `admin@<company_code>` va `<company_password>` bilan kiradi.

Yangi company yaratganda:

```bash
--company-code 1 --head-email <head_email> --head-password <head_password>
```

Bu avval head profilga kiradi, keyin company code ni `autotest<test_code>` ko'rinishida test ichida yaratadi. Yangi company admin paroli test ichidagi default qiymat.

### <a id="testlarni-ishga-tushirish"></a>7. Modulni ishga tushirish

[run_config.toml](run_config.toml) ichida ishlaydigan qatorlarga `1`, qolganlariga `0` qo‘ying.
`[setup]` ichida `ui` va `api`dan faqat bittasini yoqing. `ui = 1` brauzerda, `api = 1` HTTP orqali tayyorlaydi.
Server va loginlar `.env`da qoladi. Reja mavjud kompaniya uchun ishlaydi.

```bash
./run_tests.sh --dry-run   # Sozlamalar va tartibni tekshirish
./run_tests.sh
# Windows
python scripts/run_tests.py
```

| Sozlama | Vazifasi |
|---|---|
| `setup.new_code` | `1` yangi Setup bajaradi, `0` avval tasdiqlangan Setup ma’lumotlarini ishlatadi |
| `setup.disable_license_policy` | Mavjud kompaniyada `0` qoldiring. Alohida yangi kompaniya yaratishda `1` litsenziya siyosatini o‘chiradi |
| `execution.headless` | `1` brauzerni yashiradi, `0` oynada ko‘rsatadi |
| `report.open_report` | `1` yakuniy Allure hisobotini ochadi |
| `report.show_trace` | `1` oxirgi Playwright trace’ni ochadi |
| `ai.enabled`, `ai.max_cases`, `ai.model` | Yiqilgan testlar tahlili, musbat sonli limit va Gemini modeli. `GEMINI_API_KEY` faqat `.env` yoki CI secret’da saqlanadi |

Yangi Setup ERP litsenziyasini yangi QA foydalanuvchisiga o‘tkazishi mumkin.
`setup.new_code = 0` bo‘lsa, runner tanlangan UI yoki API Setup turi, server, kompaniya va
modullar uchun zarur ma’lumotlarni tekshiradi. UI nusxasini yaratish uchun avval
shu modullar bilan UI rejasini `setup.new_code = 1` holatida muvaffaqiyatli yakunlang.
Tasdiq yetishmasa runner to‘xtaydi. Barcha modullar o‘chiq bo‘lsa faqat Setup yoki uning tekshiruvi bajariladi.

| Bo‘lim | Tanlanadigan modullar |
|---|---|
| `[business]` | `orders`, `purchases`, `visit`, `action`, `suppliers`, `reports` |
| `[api]` | `business` va `methods` mustaqil API testlari |
| `[forms]` | `enabled` barcha Forms testlarini boshqaradi |
| `[retry]` | `orders` SCN-015 tekshiruvlarini tanlaydi. Oddiy testlardagi avtomatik qayta urinish o‘zgarmaydi |

Modullar jadvaldagi tartibda bajariladi. UI tayyorlovida kerakli IDlar API orqali tekshiriladi.
Orders yoki API testlari uchun qabul qiluvchi filial ham tayyorlanadi.
Har rejaning Allure natijalari `test-results/plans/<id>/allure-results/`da to‘planadi.
Yakuniy hisobot `test-results/allure-report/`da ochiladi.

Boshqa reja uchun `./run_tests.sh --config boshqa.toml` ishlating.
Aniq modul nomi berilganda faqat shu modul bajariladi. Ijro sozlamalarini alohida
modul, PyCharm va pytest ham o‘qiydi. CLI flaglari va bevosita shell yoki CI orqali
berilgan qiymatlar TOML sozlamalaridan ustun. `--dry-run` joriy qiymatlarni ko‘rsatadi.

```bash
./run_tests.sh forms --open-report
```

## <a id="targetlar"></a>Modullar

| Buyruq argumenti | Testlar | Ishga tushirish sharti |
|---|---|---|
| `api-setup` | [API tayyorlovi](tests/api/README.md) | Order va Purchase uchun ma’lumot va tasdiq faylini yaratadi |
| `api-business`, `api-methods` | [API biznes ssenariylari va metodlari](tests/api/README.md) | Ruxsat etilgan QA muhiti va tasdiqlangan API tayyorlovi |
| `setup` | [UI tayyorlovi](tests/test_setup/test_0_setup_runner.py) | Yangi yoki mavjud kompaniya |
| `company` | UI tayyorlovining kompaniya yaratish qadami | `COMPANY_CODE=1` |
| `visit` | [Mobil tashriflar](tests/test_visit/test_0_visit_runner.py) | Shu server va kompaniyaga mos tayyor ma’lumot |
| `reports` | [Integratsiya hisobotlari](tests/test_reports/test_0_reports_runner.py) | Admin. CisLink uchun shu server va kompaniyada tayyorlangan filial va UZS narx turi ham kerak |
| `forms` | [Formalar](tests/test_forms/test_0_forms_runner.py) | Mavjud kompaniya va admin |
| `action` | [Aksiya](tests/test_action/) | UI tayyorlovi |
| `suppliers` | [Yetkazib beruvchilar](tests/test_suppliers/) | UI tayyorlovi |
| `bugfix` | [Tuzatilgan xatolar](tests/test_bugfix/) | UI tayyorlovi. `ui-regression`da oxirgi bosqich |
| `orders` | [Buyurtmalar](tests/test_orders/run.py) | Tasdiqlangan API tayyorlovi |
| `purchases` | [Xaridlar](tests/test_purchases/run.py) | Tasdiqlangan API tayyorlovi |
| `retry-orders` | [Order Retry](tests/test_retry/test_orders/test_recovery_runner.py) | Tasdiqlangan API tayyorlovi |

Mahalliy ishga tushirishda ma’lumotlar avvaldan tayyor bo‘lsa, faqat kerakli modulni tanlang.
Order va Purchase o‘z `run.py` fayliga ega. Ikkalasida ham `--list-groups`,
`--group`, `--category` va `--locate` parametrlari mavjud.
[SCN-059](tests/test_orders/test_payments/runners/test_client_offset_runner.py)
buyurtma yaratish, arxivlash, kirim va mijoz qarzini avans bilan yopishni tekshiradi.

```bash
./run_tests.sh orders --group SCN-059
./run_tests.sh purchases --category receipts
./run_tests.sh orders --locate S1-F1-T07
```

UI testining fayli yoki `fayl.py::test_nomi` ham tanlanishi mumkin. Bog‘liq biznes
qadamlarini tegishli guruh orqali bajaring. `--dry-run` buyruqni ko‘rsatadi.
UI hisobotini yangidan boshlash uchun `--new-report`, oxirgi trace uchun
`--show-trace` ishlating. AI xulosasi uchun `[ai]` bo‘limida `enabled = 1` qo‘ying
va `GEMINI_API_KEY`ni sozlang.

[GitHub Actions](.github/workflows/run-module.yml) ichida `configured` tanlansa, tanlangan branchdagi
`run_config.toml` ishlaydi. Bu rejim Telegram xabarisiz bajariladi.
Toza CI muhitida saqlangan Setup yo‘q, shuning uchun `setup.new_code = 1` kerak.
GitHub Actions’da brauzer yashirin ishlaydi, hisobot va trace oynasi ochilmaydi.
Quyidagi qoidalar alohida modul tanlanganda ishlaydi.
Toza CI muhitida `orders` yoki `purchases` uchun avval `api-setup`, `visit`,
`action` yoki `suppliers` uchun `setup` bajariladi. `reports` uchun admin sessiyasida
faqat CisLink talab qiladigan yuridik shaxs, filial, ish zonasi va UZS narx turi
tayyorlanadi (UI setup 01, 02, 03 va 13). ERP litsenziyasi o‘zgarmaydi.
Kompaniya yaratish qadami lokal tanlanadi.

[Telegram bot](telegram_bot/README.md)da `/run` orqali Online yoki Xtrade serverini
tanlab, parolni yuboring. `ui-regression` [bot rejasini](telegram_bot/ui_regression.toml)
ishga tushiradi. UI Setup bir marta bajariladi, keyin Orders, Purchases va oxirida tuzatilgan
xatolar testlari (`bugfix`) shu ma’lumotlarni ishlatadi. Barcha bosqichlar uchun bitta Allure hisoboti yaratiladi.

### Skriptlarni qayerdan topish mumkin?

Asosiy kirish fayli [scripts/run_tests.py](scripts/run_tests.py). Yordamchi skriptlar vazifasiga qarab ajratilgan.

| Papka | Vazifasi |
|---|---|
| [runner/](scripts/runner/) | TOML rejasini o‘qish, test muhitini sozlash va Setup ma’lumotlarini tekshirish |
| [allure/](scripts/allure/) | Natijalarni yig‘ish, Allure hisobotini yaratish, ochish va CI orqali e’lon qilish |
| [analysis/](scripts/analysis/) | Xatolarni tahlil qilish va natijalar xulosasini tayyorlash |
| [validation/](scripts/validation/) | Sahifalar orasidagi o‘tishlar va sahifa obyektlarini kod bo‘yicha tekshirish |
| [maintenance/](scripts/maintenance/) | Eski natijalarni tozalash va mavjud litsenziyani boshqarish |

## <a id="test-qamrovi"></a>Test qamrovi

`tests/test_setup/test_0_setup_runner.py` — user setup testlari **bitta browser sessiyasida** ketma-ket ishlaydi.

Visit va Report runnerlarining har biri alohida brauzer sessiyasida ishlaydi. Har bir tekshiruv pytest va Allure’da alohida test hisoblanadi.

### <a id="setup-runner"></a>Setup runner

| # | Test nomi              | Nima tekshiriladi                                     |
|---|------------------------|-------------------------------------------------------|
| 00 | Company               | `--company-code 1` bilan company yaratish va code saqlash |
| 01 | Legal Person          | Admin login, yuridik shaxs yaratish va qidirish       |
| 02 | Filial                | Organizatsiya yaratish, valyuta va yuridik shaxs bog'lash |
| 03 | Room                  | Ish zonasi yaratish                                   |
| 04 | Robot                 | Shtat birligini yaratish                              |
| 05 | Natural Person        | Jismoniy shaxs yaratish                               |
| 06 | User                  | Foydalanuvchi yaratish va robot/jismoniy shaxs bog'lash |
| 07 | User Attach Form      | Foydalanuvchiga formalar biriktirish                  |
| 08 | Role                  | Admin roliga barcha ruxsatlar berish                  |
| 09 | Role Attach Form      | Rolga barcha formlarga kirish ruxsatini berish        |
| 10 | Buy License           | Litsenziya sotib olish                                |
| 11 | Attach License        | Foydalanuvchiga litsenziya biriktirish                |
| 12 | Change Password       | Yangi foydalanuvchi parolini o'zgartirish             |
| 13 | Price Type UZB        | UZB narx turini yaratish                              |
| 14 | Price Type USA        | USA narx turini yaratish                              |
| 15 | Currency              | Valyuta yaratish                                      |
| 16 | Payment Type          | To'lov turini yaratish                                |
| 17 | Sector                | TMT to'plami (Набор ТМЦ) yaratish                     |
| 18 | Product               | TMT (mahsulot) yaratish                               |
| 19 | Natural Person For Client 1 | Qo'shimcha client uchun jismoniy shaxs yaratish |
| 20 | Room Attachment       | Ish zonasiga kerakli bog'lanishlarni biriktirish      |
| 21 | Init Balance          | Boshlang'ich qoldiq uchun hujjat yaratish             |
| 22 | Balance               | Qoldiq/harakatlar hayot siklini tekshirish            |

### <a id="group-runnerlar"></a>Group runnerlar

| Group | Runner buyrug'i | Nima tekshiriladi |
|-------|-----------------|-------------------|
| Visit | `visit` | Mobil tashrif va buyurtma bilan tashrif |
| Report | `reports` | CisLink, Integration Three, SalesWork, Optimum, Spot 2d, Integration Two — har biri mustaqil |

[Report-06](tests/test_reports/test_06_integration_two.py) boshida `INTEGRATION_TWO_DEMO` va
`INTEGRATION_TWO_XML_URL` sozlanadi. `1` bilan test namuna URLni saqlaydi va Monolith
so‘rovlariga lokal XML javob beradi. `0` bilan test Smartup’da saqlangan manzilga
tayanadi. Haqiqiy rejimdan oldin u yerda to‘g‘ri manzil turganini tekshiring.

> **Eslatma:** Report group testlari `independent=True` — biri yiqilsa
> qolganlari davom etadi.

### <a id="alohida-ui-testlari"></a>Alohida UI testlari

[Beshta aksiya testi](tests/test_action/) chegirma va bonus aksiyalarini yaratish va saqlashni,
[supplier testi](tests/test_suppliers/) esa yetkazib beruvchi kartasidagi `Закупки` tabini tekshiradi.

Tanlangan server va kompaniya uchun setup ma’lumotlari tayyor bo‘lgach, kerakli papkani alohida ishga tushiring.

```sh
./.venv/bin/python -m pytest tests/test_action/
./.venv/bin/python -m pytest tests/test_suppliers/
```

---

## Umumiy infratuzilma

[tests/conftest.py](tests/conftest.py) umumiy fixture va hisobotlarni boshqaradi.
[tests/shared/](tests/shared/) brauzer, login va diagnostika funksiyalarini saqlaydi.
[UI plagini](tests/runners/ui_plugin.py) setup va UI guruhlarining tartibini kuzatadi.
[Order va Purchase plagini](tests/runners/module_plugin.py) biznes guruhlarining
dalillarini saqlaydi. [Runnerlar qo‘llanmasi](tests/runners/README.md) guruhlar,
bog‘liqliklar va qayta urinish tartibini tushuntiradi.

## <a id="test-natijalari"></a>Test natijalari strukturasi

```
test-results/
├── api/                     # API tayyorlovi, tasdiq fayli, JUnit va Allure
├── runs/<run_id>/           # Orders yoki Purchases natijalari
│   ├── run.json
│   ├── suite-outcome.json   # odatiy modul ijrosi
│   └── allure-presentation-results/
├── allure-results/          # pytest tomonidan yoziladigan xom natijalar
│   ├── environment.properties
│   └── executor.json
├── allure-report/           # Allure 3 tomonidan render qilingan Awesome HTML
├── allure-history/
│   └── history.jsonl        # Allure 3 trend/status-transition tarixi
├── data/                    # Runnerlar orasida ishlatiladigan saqlangan code va test ma'lumotlari
│   └── data_store.json
├── playwright/              # pytest-playwright output papkasi
├── traces/                  # Playwright trace fayllari (.zip)
│   ├── setup_trace.zip      # session_page ishlatgan testlar (to'liq sessiya)
│   └── *.zip                # group/page fixture ishlatgan testlar uchun alohida
├── logs/                    # Muvaffaqiyatsiz testlar uchun log fayllar
│   └── *.log
├── system-summary.md/json   # Har doim yoziladigan tizim xulosasi
└── ai-summary.md/json       # ai.enabled=1 va yiqilgan test bo‘lsa AI holati/xulosasi
```

Allure 2'dagi `allure-report/history → allure-results/history` papka copy
lifecycle'i ishlatilmaydi. Allure 3 history migratsiyadan keyingi birinchi
generationdan `allure-history/history.jsonl`da boshlanadi; eski Allure 2
history avtomatik convert qilinmaydi.

---

## <a id="allure-hisoboti"></a>Allure hisoboti

### <a id="allure-yaratish-ochish"></a>Yaratish va ochish

```bash
# Natijalardan hisobot yaratish
python scripts/allure/allure_report_cli.py generate \
  test-results/allure-results \
  --output test-results/allure-report \
  --config allurerc.mjs

# Hisobotni brauzerda ochish; report tabini yopganda server ham to'xtaydi
python scripts/allure/open_allure_report.py
```

### <a id="allure-serve"></a>Tayyor reportni qayta ochish

```bash
python scripts/allure/open_allure_report.py test-results/allure-report
```

---

## <a id="trace-viewer"></a>Trace Viewer

Test xato bo'lganda Playwright avtomatik `.zip` trace saqlaydi.

### <a id="eng-oxirgi-trace"></a>Eng oxirgi traceni ochish

```bash
playwright show-trace $(ls -t test-results/traces/*.zip | head -1)
```

### <a id="muayyan-trace"></a>Muayyan test traceni ochish

```bash
# Fayl nomini ko'rish
ls test-results/traces/

# Kerakli traceni ochish
playwright show-trace test-results/traces/setup_trace.zip
```

### <a id="trace-imkoniyatlari"></a>Trace viewer imkoniyatlari

- **Timeline** — har bir action vaqt bo'yicha
- **Screenshots** — har bir qadam skrinshotlari
- **Network** — barcha tarmoq so'rovlari
- **Console** — brauzer konsol xabarlari
- **Source** — test kodi qaysi qatorda ekanligini ko'rsatadi

---

## <a id="codegen"></a>Codegen — locator yozishda yordam

Playwright Codegen brauzerda harakatlarni yozib, avtomatik test kodi generatsiya qiladi. Yangi locator topishda ishlatiladi.

### <a id="codegen-ishga-tushirish"></a>Ishga tushirish

```bash
# URL ga o'tib codegen ochish
playwright codegen <server_url>

# Login sahifasidan boshlash
playwright codegen <server_url>/login.html
```

### <a id="codegen-foydalanish"></a>Foydalanish tartibi

1. `playwright codegen <url>` buyrug'ini terminalda ishga tushiring
2. Brauzerda kerakli sahifaga o'ting va amallarni bajaring
3. Hosil bo'lgan kodni o'ng oynadan nusxa olib test fayliga qo'ying
4. Kerak bo'lmagan qatorlarni olib tashlang

> Codegen yozgan locatorlarni to'g'ridan-to'g'ri ishlatmasdan, mavjud `flow_navigate.py`, `flow_authorization.py` patterlariga mos tarzda adaptatsiya qiling.

---

## <a id="foydali-buyruqlar"></a>Foydali buyruqlar

```bash
# Testlarni headless rejimda ishlatish
python scripts/run_tests.py forms --url <server_url> --company-code <company_code> --company-password <company_password> --headless

# Faqat muvaffaqiyatsiz testlarni qayta ishlatish
python scripts/run_tests.py forms --url <server_url> --company-code <company_code> --company-password <company_password> --lf

# Xato bo'lganda darhol to'xtatish
python scripts/run_tests.py forms --url <server_url> --company-code <company_code> --company-password <company_password> -x

# Verbose + to'liq xato traceback
python scripts/run_tests.py forms --url <server_url> --company-code <company_code> --company-password <company_password> --tb=long
```
