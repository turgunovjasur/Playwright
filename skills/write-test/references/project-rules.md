# Test Yozish — Batafsil Loyiha Qoidalari

Bu reference `write-test` uchun setup, group, Forms suite, fixture, authorization
va migratsiya detallarini saqlaydi. Faqat vazifaga tegishli bo'limni o'qi.

## Mundarija

- [Loyiha strukturasini tushun](#1-loyiha-strukturasini-tushun)
- [Test fayl shabloni](#2-test-fayl-shabloni-run_--test_-ikki-funksiya)
- [Asosiy qoidalar](#3-asosiy-qoidalar)
- [Runnerga qo'shish](#4-runnerga-qoshish)
- [Loyiha xususiyatlari](#5-loyiha-xususiyatlari)
- [Ish tartibi](#6-ish-tartibi)

Quyidagi qoidalarga qat'iy rioya qil:

## 1. Loyiha strukturasini tushun

[Loyiha xaritasi](../../project-guide/references/project-context.md)dan oqimni tanla.
Quyidagi leaf va setup wrapper shablonlari UI Smoke uchun. Order va Purchase
regressionda [guruh va qadamlar](../SKILL.md#majburiy-invariantlar) qoidasini ishlat.
Umumiy fixturelar `tests/conftest.py`da, Smoke hooklari `tests/smoke/conftest.py`da.

## 2. Test fayl shabloni (`run_` + `test_` ikki funksiya)

Har bir test fayl IKKI funksiyadan iborat (test_legal_person / test_filial / test_room / test_robot real namunalari):

- **`run_<nomi>(page, code, ...)`** — qayta ishlatiladigan biznes logika; setup/group runner zanjiri shuni chaqiradi. Odatda `page` ni **allaqachon login qilingan** deb qabul qiladi. Istisno: setupning birinchi umumiy itemi `run_legal_person` create/existing modega mos admin loginni o'zi bajaradi. Raqamlangan docstring testcase + `with allure.step("N - ...")` bloklari.
- **`test_<nomi>(page, code, ...)`** — `@allure.title(...)` bilan pytest entry; alohida/debug run uchun. `authorization(...)` (+ forma faqat filialda ko'rinsa `base.switch_filial(...)`) qilib, so'ng `run_<nomi>(...)` ni chaqiradi. `page`, `code`, kerak bo'lsa `logger` fixture sifatida keladi; `save_data`/`load_data` esa `utils.data_store`dan import qilinadigan funksiyalar.

```python
import allure
from playwright.sync_api import expect            # faqat kerak bo‘lsa
from tests.shared.authorization import authorization
from utils.base_pages.auto_base_page import AutoBasePage

pytestmark = [allure.epic("Smoke"), allure.feature("<Feature>"), allure.story("<Story>")]

# ----------------------------------------------------------------------------------------------------------------------

def run_<nomi>(page, code):
    """Testcase: <maqsad>.

    1. <Tab> -> <Menyu> ro'yxatini ochish.
    2. "Создать" -> majburiy maydonlarni to'ldirish.
    3. Saqlab, ro'yxatda nom/kod/status ko'rinishini tekshirish.
    """
    entity_name = f"<entity>-pw{code}"
    entity_code = f"c_<short_entity>_pw{code}"
    base = AutoBasePage(page)

    with allure.step("1 - <Entity> ro'yxatiga o'tish"):
        base.navigate_to(tab="<Tab>", name="<Menyu>")
        base.expect_page(heading="<Ro'yxat heading>")

    with allure.step("2 - Yangi <entity> formasini to'ldirish"):
        base.click(name="Создать")
        base.expect_page(heading="<Create heading>")
        base.input(label="Код", value=entity_code)
        base.input(label="Название", value=entity_name)
        base.checkbox(label="Статус", expect_checked=True)

    with allure.step("3 - Saqlash va ro'yxatda tekshirish"):
        base.click(name="Сохранить", exact=True)
        base.expect_page(heading="<Ro'yxat heading>")
        base.grid(entity_name, entity_code, "Активный")

    # Setup baseline kerak bo'lsa modul boshida utils.data_store.save_data import qilinadi.
    # Oxirgi step:
    #     save_data("<key>", entity_code)

# ----------------------------------------------------------------------------------------------------------------------

@allure.title("<Inson o'qiydigan test nomi>")
def test_<nomi>(page, code):
    authorization(page, who='admin')
    base = AutoBasePage(page)
    # base.switch_filial(name=f"filial-pw{code}")   # forma faqat o'sha filialda ko'rinsa
    run_<nomi>(page, code)
```

### `run_` / `test_` konvensiyasi qoidalari

- **Maksimal base funksiya**: `base = BasePage(page)` qilib olinadi va `base.navigate_to/expect_page/switch_filial/click/text/form_view/input/b_input/multiselect/checkbox/grid_controller/grid_setting/grid/grid_cell/confirm_biruni/close_biruni_alert/wait_for_loader` ishlatiladi. Raw `page.get_by_role/locator` faqat mos base funksiya yo'q joyda (masalan murakkab scoped filter yoki upload elementi). Grid qatorini bosish kerak bo'lsa alohida wrapper emas, `base.grid(..., click=True)` ishlatiladi; qaytgan rowning aniq ustunini tekshirish yoki o'qish uchun raw `.tbl-cell.nth(...)` emas, `base.grid_cell(row, index, ...)` ishlatiladi.
- **allure.step raqamlari docstring qadamlari bilan mantiqan mos** kelsin; step nomi qisqa va professional.
- **Test data** — `run_` boshida lokal `f"...{code}"` o'zgaruvchilar; faqat
  setup baseline'ni group testlarga uzatish kerak bo'lsa oxirgi stepda
  `save_data(...)`. Group testcase boshqa group testcase uchun data saqlamaydi.
- **Entity name/code patterni** — yangi yoki refactor qilinayotgan setup entitylarda `entity_name = f"<entity>-pw{code}"`, `entity_code = f"c_<qisqa_entity_alias>_pw{code}"` ishlatilsin (masalan Natural Person `c_n_p_pw{code}`); code qiymati uzun entity nomini takrorlamasin. Oldindan downstream bog'liqligi tasdiqlangan biznes hujjat formatlari alohida saqlanadi.
- **`run_` odatda auth qilmaydi** (page login qilingan deb keladi).
  Istisnolar: setup chainning birinchi umumiy itemi `run_legal_person`
  `authorization(who="admin")` qiladi; rol almashtiradigan flowlar ham
  `run_` ichida kiradi (masalan `run_room_attachment` userga o'tadi).
- **Takroriy `switch_filial` qo'yma**: setup zanjiri bitta `session_page` ni bo'lishadi, shuning uchun filial konteksti `run_` lar orasida saqlanadi. Zanjirda filialga BIR MARTA o'tiladi (birinchi kerak bo'lgan `run_` — masalan `run_room` filial-pw{code} ga o'tadi), keyingi `run_` lar (robot, natural_person, ...) o'sha filialni meros qilib oladi va QAYTA `switch_filial` qilmaydi (ortiqcha kod). Standalone/debug run uchun `switch_filial` ni `test_` wrapper'ga qo'y (run_ ichiga emas) — shunda zanjirda takrorlanmaydi, alohida run'da esa default filialdan to'g'ri filialga o'tadi.
- **Verifikatsiya zanjiri**: save → `base.expect_page(list heading)` → (ro'yxatda topish uchun kerak bo'lsa) `grid_controller(search=...)` → `grid(code, name, "Активный")`.
- **Lokal helper** faqat haqiqiy biznes/flow murakkabligini yashirsa va shu faylda ishlatilsa faylda `_` prefiksi bilan qoladi; bir nechta testda kerak bo'lsa `flows/` yoki `BasePage` ga chiqariladi. 1 qatorlik wrapper yozilmaydi.
- **Soni aniq biznes qadamlari loopga yashirilmaydi**: bitta testdagi alohida Allure step va alohida ma'noga ega bo'lgan kam sonli bo'limlar (masalan room attachment'dagi `Типы оплат`, `Склады`, `Кассы`) `list + tuple` va umumiy loopga yig'ilmasin; har biri ochiq `with allure.step(...)` blokida yozilsin. Loop faqat haqiqiy batch/matrix ko'rinishidagi ko'p bir xil elementlar uchun ishlatiladi.
- Fayl boshida module-level `pytestmark = [allure.epic, allure.feature, allure.story]` va funksiyalar orasida `# ---...---` separator.

### Funksiya parametrlarini formatlash

Tags: test, style, function, parameters
Status: user-reported
Verified: 2026-08-03
Source: user

- Qoida: yangi yoki o'zgartirilayotgan test, flow va helperlarda funksiya definition hamda chaqiruv parametrlari bitta fizik qatorda yoziladi; line uzunligi sabab ularni avtomatik ko'p qatorga bo'lib yuborilmaydi.
- Testda ishlatish: `base.expect_page(...)`, `base.grid_cell(...)`, `base.form_view(...)` va boshqa chaqiruvlarning argumentlarini bir qatorda saqla.

## 3. Asosiy qoidalar

- **Fixtures** — conftest.py dan keladi, import qilma:
  - `page` — yakka test uchun fresh page; `session_page` — setup chain; `group_user_page` — group chain (login qilingan)
  - `code` — sessionning 6 xonali qiymati; `logger` — test loggeri
- **Data-store funksiyalari** — `save_data` / `load_data` fixture emas;
  `utils.data_store`dan keraklisini import qil.
- Smoke testida sarlavha `@allure.title()` bilan, biznes qadamlari `with allure.step()` bilan beriladi.
- **Locator**: `page.locator()` ishlatilsin, `page.find_element()` EMAS
- **Assert**: `expect(locator).to_be_visible()` ishlatilsin, Python `assert` EMAS
- **Project helper first**: sahifa ochilishi, heading, semantic click, grid row/cell, form input, checkbox/switch, b-input/multiselect va loader kutish uchun avval mavjud loyiha helperlarini ishlat (`base.expect_page(...)`, `base.click(...)`, `base.grid(...)`, `base.grid_cell(...)`, `base.input(...)`, `base.checkbox(...)`, `base.wait_for_loader(...)`). `utils/base_pages/base_page.py` ichida mos method bor bo'lsa raw `page.locator(...)`, raw `page.get_by_role(...)` yoki yangi local helper yozilmaydi; raw `expect(...)` faqat mos helper yo'q bo'lsa yoki yangi reusable helper yozishdan oldin lokal tekshiruv uchun ishlatiladi.
- **b-input API bir xilligi**: single-select uchun `base.b_input(label=..., value=..., expect_value=..., return_value=...)`, multi-select uchun ham shu uslubdagi `base.multiselect(label=..., value=..., expect_value=..., return_value=..., clear=...)` ishlatiladi. Auto-selected chipni tekshirish uchun `expect_value`, tanlash uchun `value` beriladi.
- **Label-first form API**: `input`, `b_input`, `checkbox` va boshqa forma helperlarida avval ko'rinadigan `label=` ishlatiladi. `ng_model=` faqat label yo'q yoki live DOM/trace bilan label resolver noto'g'ri fieldni target qilishi tasdiqlangan legacy forma uchun hujjatlashtirilgan fallback; A2 migratsiya uchun yangi test contracti `ng_model`ga bog'lanmaydi.
- **BasePage va AngularBasePage parity**: `utils/base_pages/base_page.py` yoki `utils/base_pages/angular_base_page.py`dagi umumiy UI primitive/public API o'zgarsa, shu taskning o'zida ikkinchi page-objectdagi ekvivalent method ham bir xil nom, parametr, default, tanlash/assert/clear/search/timeout semantikasi bilan yangilanadi. Legacy va A2 DOM locatorlari turlicha bo'lishi mumkin (`BasePage.b_input()` ↔ `AngularBasePage.b_input()`), lekin tashqi behavior contract doim bir xil saqlanadi; test forma A2'ga migratsiya bo'lganda test body o'zgarmasdan faqat import va `base = AngularBasePage(page)` almashtirilishi kerak. Parity `./.venv/bin/python scripts/validation/validate_page_object_parity.py` bilan tekshiriladi; ekvivalent komponent bo'lmasa farq kod va canonical qoidada ochiq hujjatlanadi, jim API mismatch qoldirilmaydi.
- **BasePage scope**: `utils/base_pages/base_page.py` ga hamma yoki ko'p testlar ishlatadigan umumiy UI primitive'lar yoziladi. Faqat bitta testga kerak bo'lgan biznes/helper logika test faylida `_helper_name(...)` local helper bo'lib qoladi.
- **Umumiy pure helperlar joyi**: DOM/UI action bajarmaydigan, bir nechta modul ishlatadigan kichik umumiy helperlar `utils/helper_utils.py` ichida saqlanadi; har biri uchun alohida `*_utils.py` fayl ochilmaydi. UI interaction esa tegishli `BasePage`/`AngularBasePage` methodida qoladi.
- **Navigation wrapper ishlatilmaydi**: `navigate_to`, `expect_page`, `switch_filial` flow helper sifatida import qilinmaydi; test/flow ichida `base = BasePage(page)` qilib, to'g'ridan-to'g'ri `base.navigate_to(...)`, `base.expect_page(...)`, `base.switch_filial(...)` ishlatiladi.
- **Page ready check**: `base.expect_page(..., heading=...)` heading visible bo'lishi bilan birga Smartup loader (`.block-ui-overlay:visible`) yo'qolganini ham kutadi. Loader yo'q bo'lsa 2 sekund kutmaydi; darhol davom etadi. Bu route/page state check uchun yetarli; lekin keyingi action aynan grid/form ichki async reloadga bog'liq bo'lsa `base.wait_for_loader()` alohida qoladi.
- **Save transition ochiq yoziladi**: `base.click(name="Сохранить", exact=True)` → confirm majburiy bo'lsa `base.confirm_biruni(...)` → `base.expect_page(heading=..., url=...)`. `expect_page(heading=...)` loader overlay yo'qolishini ham kutgani uchun yangi list/view sahifasiga o'tishda alohida `wait_for_loader()` yozilmaydi. Order wizard ikonkalı save tugmasida partial match default bo'lgani uchun faqat `base.click(name="Сохранить")` yoziladi.
- **Timeout**: DEFAULT_TIMEOUT (10s) yetarli; kerak bo'lsa `page.wait_for_timeout()` emas, `expect(...).to_be_visible()` kutish
- **Session data**: `save_data("key", value)` va `load_data("key")` setup
  baseline → group yo'nalishida ishlatiladi; group testcase'lar o'zaro data
  almashmaydi. `load_data("key")` defaultda missing/bo'sh key uchun aniq
  dependency xatosi ko'taradi; faqat optional key
  `load_data("key", allow_missing=True)` bilan `None` qaytarishi mumkin.
- **`code`**: session-scoped identifikator; shu sessiyadagi testlar bir qiymatni ulashadi. Testcase nomlarini o'z prefixi bilan ajrating.

## 4. Runnerga qo'shish

Yangi user setup testi yozilgandan keyin `tests/smoke/test_setup/test_0_setup_runner.py` ga import va `@allure.title` bilan qo'sh:

```python
from tests.smoke.test_setup.test_XX_<nomi> import run_<nomi>

@allure.title("XX - <Nomi>")
def test_XX_<nomi>(session_page: Page, code):
    run_<nomi>(session_page, code)
```

## 5. Loyiha Xususiyatlari

### Runner config va dinamik qiymatlar

[Login va kompaniya rejimi](../../smartup-guide/references/testing-debug.md#company-mode-va-birinchi-authorization)
hamda [UI code fixture](../../smartup-guide/references/testing-debug.md#code-fixture)ga qarang.
Test kodni fixture’dan oladi. Dinamik login kabi qiymatlarda joriy kompaniya
kodidan foydalaning, masalan `f"user-pw{code}@{active_company_code}"`.

### Tanlov holatini tekshirish
- Radio, checkbox yoki select option uchun faqat label/matn ko'rinishini emas, tanlangan holatini ham (`expect(...).to_be_checked()` yoki mos value assert) tekshir.

### Test ichidagi Allure step va helper uslubi
- Bitta testga xos create/view/security kabi ketma-ket UI qadamlari local helperga
  ajratilmaydi; ular `run_*` ichidagi tegishli `with allure.step(...)` blokida
  ochiq yoziladi. Project helper chaqiruvining parametrlari bitta qatorda yoziladi;
  alohida helper faqat qayta ishlatiladigan yoki haqiqatan murakkab flow uchun qoladi.
- Label qabul qiladigan project helper chaqiruvlarida qiymat positional berilmaydi;
  aniq `label="..."` keyword parametri bilan yoziladi.
- Accessible button/tab nomini qabul qiladigan project helperlarda ham qiymat
  positional berilmaydi; aniq `name="..."` keyword parametri bilan yoziladi.
- Project helperning default parametr qiymati testda qayta yozilmaydi; parametr
  faqat default xatti-harakatni o'zgartirish kerak bo'lsa beriladi.

#### Yangi page/form/modal uchun Allure step chegarasi
Status: code-confirmed
Verified: 2026-07-31
Source: user; `skills/write-test/SKILL.md:33`; `skills/write-test/references/project-rules.md:175`
- Qoida: har bir yangi page, forma yoki modal ochilishi alohida raqamlangan
  `with allure.step(...)` blokiga ega bo'ladi. Transition actioni va shu yangi
  state'ni tasdiqlovchi `base.expect_page(heading=...)` bir blokda turadi.
- Bir Allure step ichida ketma-ket bir nechta yangi sahifa ochib, bir nechta
  `base.expect_page(...)` yozilmaydi; har bir keyingi transition yangi stepga
  ajratiladi.
- `allure.setup` ishlatilmaydi; loyiha API'si `allure.step`.

### `expect_page` heading scope
- Heading aniq konteyner ichida tekshirilishi kerak bo'lsa `base.expect_page(heading=..., root="<selector>")` ishlat; `root` berilmasa heading butun sahifadan qidiriladi, loader esa har ikki holatda global tekshiriladi.

### `grid` holatini tekshirish
- Bo'sh gridni majburiy tasdiqlash uchun `base.grid(state="empty", root="<grid selector>")` ishlat; helper ko'rinadigan grid ichidagi aniq `нет данных` matnini auto-retry bilan kutadi.
- Grid holati bo'yicha branch qilish uchun `base.grid(state="empty", return_bool=True, root="<grid selector>")` ishlat; u bo'sh grid uchun `True`, ma'lumotli grid uchun `False` qaytaradi.
- Ma'lum grid qatori mavjudligini majburiy tasdiqlash uchun `base.grid("row text", root="<grid selector>")` ishlat. Branch kerak bo'lsa raw `.tbl-row.filter(...).is_visible()` yozma; `base.grid("row text", return_bool=True, root="<grid selector>")` qator ko'rinsa `True`, topilmasa `False` qaytaradi.
- `return_bool=True` bir martalik tekshiruv; assertion rejimi targetni retry qiladi, lekin oldingi state ham targetga mos bo'lishi mumkin. Tab yoki filter gridni almashtirsa har ikki rejimdan oldin `base.wait_for_loader()` chaqir.

### authorization (rolga qarab login)
- Yagona funksiya: `authorization(page, *, who="admin"|"user"|"head", code=None)`. `who` majburiy keyword-only parametr: har bir chaqiruv login rolini ochiq yozishi shart. **Eski `authorization_user` OLIB TASHLANGAN — ishlatma.**
- `who="user"` → `user-pw{code}@{company}` + `USER_PASSWORD`. Avvalgi `authorization_user(page, code)` o'rniga `authorization(page, who="user", code=code)` yoz.
- `who="admin"` → `admin@{company}` + `COMPANY_PASSWORD`.
- `who="head"` → `HEAD_ADMIN_EMAIL`/`HEAD_ADMIN_PASSWORD` (company yaratish uchun).
- `who="user"` chaqiruvida fixture bergan `code`ni uzat. `tests/shared/authorization.py`
  shu qiymatdan login yasaydi. Oxirida `dashboard(page)` dashboard URLini tekshiradi.
- Credentiallar tashqaridan uzatilmaydi; `authorization` ularni faqat `who` qiymatiga qarab o'zi tanlaydi.

### Selenium migratsiya source fayli
- Foydalanuvchi Selenium test kodini rootdagi `for_migratsiya.py` fayliga qo'yadi;
  migratsiya so'ralganda shu fayldan o'qib Playwright + pytest smoke testga
  o'tkaz. UI/smoke runni faqat user aynan `run qil` deganda bajar.
- Migratsiya qilingan Playwright kodni ham `for_migratsiya.py` faylining davomiga yoz; runnerga yoki test flowga avtomatik qo'shma, foydalanuvchi tekshirib o'zi ko'chiradi.
- Migratsiyada foydalanuvchi `run_tests.sh` oldin run qilinganini aytsa, user setup tayyor deb hisobla; user bilan login qil va `code` qiymatini `test-results/data/data_store.json` dan ol.
- Agar foydalanuvchi Playwright codegen pytest kodini bersa, Seleniumdan taxminiy migratsiya qilma; codegen kodini asos qilib olib loyiha fixture, Allure step, `code`, `authorization(who="user", code=code)`, helper flow va locator patternlariga moslab ber.
- Codegen kodini moslashda har bir ochilgan sahifa, forma yoki view uchun `expect(...)` bilan ochilganini tasdiqla; mavjud login/navbar flowlari bo'lsa, codegen qatorlari o'rniga o'shalarni ishlat.
- Codegen hardcode to'liq URLlarini saqlama. Login uchun `authorization(...)`,
  menu flow uchun page-object navigatsiyasini ishlat. Direct URL zarur bo'lsa
  bazani `os.environ["COMPANY_URL"].rstrip("/")`dan ol;
  `flow_authorization`da `company_url()` funksiyasi yo'q.
- Umumiy test ma'lumotlarini ajratish uchun random ishlatma, `code` fixture qiymatini ishlat; bu test boshida generatsiya bo'ladi va butun sessiya davomida saqlanadi.
- `code` fixture umumiy entity nomlari va testlarni ajratish uchun ishlatiladi;
  agar formaning o'z `code`/`number` maydoni setup baseline sifatida group
  testlarga kerak bo'lsa, alohida `contract_code_{random_son}` kabi qiymat
  generatsiya qil, listda aynan shu qiymat bilan recordni top va setup
  muvaffaqiyatli tugaganda `save_data` orqali saqla. Group testcase bu usul
  bilan sibling consumer yaratmaydi.
- Contract add formasida generated `contract_code_{random_son}` qiymati `Код` inputiga yoziladi; `Номер` inputi bilan almashtirib yuborma.
- Dinamik test qiymatlarini test boshida alohida o'zgaruvchiga yig'ib olma; kerakli joyida `f"...{code}"` ko'rinishida yoz.
- Barcha testlarda qayta ishlatiladigan umumiy helperlar, masalan `b-input` tanlash, local test helper emas `utils/base_pages/base_page.py` ichidagi `BasePage` methodi bo'lsin.
- `input[ng-model=...]` kabi Angularga bog'langan locatorlardan iloji boricha foydalanma; label/role/text asosidagi `BasePage.fill_textbox_by_label`, `BasePage.select_b_input`, `page.get_by_role(...)` kabi locatorlarni afzal ko'r.
- Smoke UI testlarda form inputlarini to'ldirish, switch/radio/checkbox/button bosish uchun `page.evaluate()` ishlatma; real user action bo'lgan `locator.click()`, `locator.fill()`, `locator.press()` va `expect(...)` ishlat. `page.evaluate()` faqat o'qish/diagnostika yoki haqiqiy user flowga ta'sir qilmaydigan yordamchi holatlarda ishlatiladi.
- Test nomi, Allure title va step nomlari professional, sodda va test maqsadini darhol tushuntiradigan bo'lsin.
- Har bir test boshida docstringda testcase qadamlarini yoz; docstringdagi qadamlar test ichidagi `with allure.step(...)` bo'limlari bilan mantiqan mos kelsin.
- Add form testlarida birinchi navbatda `Код` inputini qidir va recordni listda code bo'yicha top; agar `Код` inputi bo'lmasa keyin nom/name bo'yicha yur.
- Add formadagi barcha majburiy `*` inputlarni albatta to'ldir.
- Test add qilgan har bir element list formada ham, view formada ham ko'ringanini tekshirishi shart.
- Agar qo'shilgan elementni list formadan topish uchun kerakli ustun yoki search yo'q bo'lsa, grid settingdan kerakli ustunni va shu ustun bo'yicha searchni yoq; Smartup listlarida bu umumiy pattern.
- Grid setting uchun form-specific `#deal_id` yoki raw drag/click locator yozma;
  `base.grid_setting(menu_name="Настройка таблицы", field_name="...", search_name="...")`
  ishlat. `search_name` ixtiyoriy, return qiymat esa saqlangandan keyingi grid
  ustun indeksi bo'lib `base.grid_cell(...)`ga beriladi.
- Add formaga kiritiladigan nom, kompaniya, shaxs, manzil kabi biznes qiymatlarni mantiqan `Faker` bilan generatsiya qil; testda qidirish/bog'lash oson bo'lishi uchun kerakli joyda `code` yoki saqlangan entity code qo'shimchasini saqla.
- Smartup test yozish jarayonida yangi formaga kirilganda yoki URL/form state o'zgarganda screenshotni `skills/smartup-guide/references/forms/screenshots/<form-slug>/` ichiga saqla; `test-results/screens/smartup/` forma arxivi uchun ishlatilmasin.
- Natural Person alohida entity flow/test hisoblanadi; boshqa testcase jismoniy
  shaxs yaratishi kerak bo'lsa `flow_natural_person` reusable oqimini ishlatadi,
  locator/fill/assert logikasini dublikat qilmaydi.

### Group testcase mustaqilligi, flow chegarasi va BasePage-first

Status: user-reported
Verified: pending
Source: user; 2026-07-31 current group/flow code audit

Bu bo‘lim mustaqil Smoke testlariga tegishli. [Group-0](../../smartup-guide/references/order-settlement-scenarios.md#group-0-testlar-kesimidagi-coverage)
bitta buyurtmadagi ketma-ket amallarni tekshiradi. Regression guruhlari uchun
[bog‘liqlik deklaratsiyasi](order-test-coverage.md#yangi-order-biznes-oqimini-suitega-qoshish)ni ishlating.

#### API va Web testcase chegarasi

Status: code-confirmed
Verified: 2026-09-03
Source: user; `tests/smoke/test_groups/test_visit_grup/flow_visit/base_api.py`;
`tests/smoke/test_groups/test_visit_grup/flow_visit/flow_mobile_authorization.py`;
`tests/smoke/test_groups/test_visit_grup/flow_visit/flow_visit_sync.py`;
`tests/smoke/test_groups/test_visit_grup/test_01_mobile_visit.py`;
`tests/smoke/test_groups/test_visit_grup/test_02_mobile_order_visit.py`;
`tests/smoke/test_groups/test_visit_grup/test_0_visit_runner.py`

- API test arxitekturasi Web testlar kabi
  `BaseAPI -> reusable flow -> scenario-specific run bosqichi -> runner`
  qatlamlariga bo'linadi. `BaseAPI` umumiy HTTP primitive'larini, flow esa
  bir nechta testda takrorlanadigan mobile authorization va Visit sync
  choreography'ni egallaydi.
- Har bir Visit leaf `run_*` funksiyasi bitta to'liq biznes scenariyni saqlaydi:
  mobile login, Visit sync, Web login va Web verification. Shu scenariyning
  barcha `allure.step`lari leaf ichida turadi. Katta scenario API va Web
  mas'uliyatlariga ajratilsa, funksiyalar mos ravishda `api_*` va `web_*`
  prefiksini oladi, `run_*` esa ularning natijasini bevosita uzatadi.
- Visit runner Allure/pytestda faqat ikkita scenario beradi: ordersiz minimal
  Visit va orderli Visit. Har scenario mobile login, bitta Visit sync endpoint
  bosqichi, Web login va Web verificationni ketma-ket chaqiradi.
- Runner wrapper faqat mos leaf `run_*` funksiyasini chaqiradi; unda
  `allure.step`, payload, API response parseri, authorization yoki UI locator
  bo'lmaydi.
- Bitta kichik vazifani takroriy thin wrapper bilan ikki qatlamga ajratma:
  umumiy mobile authorization bevosita `authorize_mobile` flowida, Visit sync
  esa bevosita `sync_visit` flowida bajariladi.
- Minimal va orderli pytest testcase orasida `data_store` consumer dependency
  yaratilmaydi.
- Bu kompozitsiya bir biznes testcase'ning qatlamlarini yig'ish uchun istisno;
  boshqa group testcase yaratgan state'ga tayanishga ruxsat bermaydi.

#### Group testcase mustaqilligi

- Har bir group testcase `user_setup` muvaffaqiyatli tugagan fresh holatdan
  mustaqil ishlashi kerak.
- Bitta group case boshqa case yaratgan order, contract, action, project,
  setting yoki `data_store` keyni o'qimaydi. Mustaqil testlar tartibi
  hisobotda ko‘rsatish uchun ishlatiladi.
- Testga feature-specific precondition kerak bo'lsa, u shu testcase'ning
  Arrange qismida idempotent yaratiladi/sozlanadi yoki tasdiqlangan shared setup
  baseline'dan olinadi.
- Group case natijasi keyingi case uchun `save_data` qilinmaydi. `save_data`
  faqat tashqi report/debug artefakti uchun zarur bo'lsa case-prefiksli key
  bilan ishlatilishi mumkin; consumer dependency yaratmaydi.
- Bir-biridan mustaqil Smoke testlari uchun `independent=True` belgilang.
  [Setup va guruh xatosi ta’siri](../../smartup-guide/references/smoke-runner.md#runner-qoidasi)ni tekshiring.
- Cleanup faqat testcase o'zi yaratgan yoki o'z unique `code`/case IDsi bilan
  aniq topgan dataga ishlaydi; boshqa testcase datasi cancel/edit qilinmaydi.

#### Testcase ichki tuzilishi

- `run_<case>(...)` ichida Arrange → Act → Assert biznes oqimi ko'rinib turadi.
  Boshqa `run_*` testcase chaqirilmaydi va testcase ichiga boshqa testcase
  yashirilmaydi.
- Har leaf faylda bitta biznes testcase bo'ladi. Standalone `test_*` wrapper va
  runner wrapper shu bitta `run_*` funksiyani chaqiradi.
- Docstring qadamlari, `allure.step` raqamlari va real UI transitionlar bir
  ma'noda bo'ladi; duplicate step raqami yoki boshqa testcase title'i
  ishlatilmaydi.
- Save'dan keyin `print(...)` diagnostika assertion o'rnini bosmaydi: list va
  viewdagi biznes qiymatlar `BasePage` orqali tekshiriladi.

#### Setup, group va Forms runner/leaf fayllarini tartib bilan nomlash

Status: code-confirmed
Verified: 2026-12-15
Source: `scripts/run_tests.py::TARGETS`, `tests/smoke/test_setup/test_0_setup_runner.py`, `tests/smoke/test_forms/test_0_forms_runner.py`

- Setup runner doim `test_0_setup_runner.py` deb nomlanadi; setup leaf fayli wrapper raqamiga mos `test_00_<case>.py`, `test_01_<case>.py`, ... prefixini oladi.
- Mustaqil setup biznes amallari alohida pytest wrapper va alohida leaf fayl oladi; masalan UZB price type `test_13_price_type_uzb.py`, USA price type `test_14_price_type_usa.py`, Currency esa `test_15_currency.py`.
- Group-0 va Report uchun `test_0_group_runner.py`, Visit uchun `test_0_visit_runner.py` ishlatiladi.
- Har bir group leaf test fayli runnerdagi o'rniga mos ikki xonali prefix bilan nomlanadi: `test_01_<case>.py`, `test_02_<case>.py`, ....
- Setup va guruh wrapperlarini leaf tartibiga mos nomlang. Forms uchun
  [navbar runner](navbar-form-suite.md#forms-runner) har formani alohida parametr qiladi.

#### Unit test qo'shmaslik va run qilmaslik

Status: user-reported
Verified: 2026-08-04
Source: user

- Foydalanuvchi aynan unit test yozish yoki o'zgartirishni so'ramasa, smoke,
  infra, reporting, runner yoki boshqa kod o'zgarishi uchun yangi unit test
  qo'shilmaydi va mavjud unit test fixture/expectationlari o'zgartirilmaydi.
- `Tuzat`, `o'zgartir`, `amalga oshir` yoki umumiy verification so'rovi unit test
  artefaktini yaratish/o'zgartirishga ruxsat bermaydi; unit test uchun alohida
  explicit buyruq kerak.
- Test commandini ishga tushirish authoritysi bu yerda takrorlanmaydi; yagona
  manba — `run-smoke` skillidagi `User-reported Execution Qoidasi`. Default
  tekshiruv shu qoidaga muvofiq read-only/statik inspection, syntax/config
  parse, linter va `git diff --check` bilan cheklanadi; test yozilmagani va run
  qilinmagani handoffda aniq aytiladi.

#### Flow admission gate

Yangi `flow_*` faqat quyidagilardan kamida bittasi rost bo'lsa yaratiladi:

1. Ko'pchilik shu domain testlari o'tishga majbur bo'lgan umumiy gateway
   (`flow_order_list` kabi).
2. Kamida uchta mustaqil leaf testda aynan bir xil ko'p qadamli UI choreography
   takrorlanadi va uni ajratish test maqsadini yashirmaydi.
3. Popup/download/modal kabi texnik state machine bir nechta testda bir xil
   retry/cleanup talab qiladi.

Flowga quyidagilar kiritilmaydi:

- testcase-specific product/quantity/payment/status/expected amount;
- contract/action/project kabi biznes preconditionni yaratib, butun scenarioni
  final stepgacha tayyorlash;
- `check_form`, `save`, `next_page` kabi ko'p branchli parametrlar orqali bir
  funksiyani bir nechta testcasega aylantirish;
- testga xos business assertion, `save_data/load_data` yoki Allure testcase
  step'lari.

Bir yoki ikki testda ishlatiladigan qadam leaf testda `BasePage` bilan ochiq
qoladi. Takrorlanish real paydo bo'lmaguncha oldindan abstraksiya yaratilmaydi.

#### BasePage-first

- Page state, input, b-input, select, checkbox/radio, grid, view value, save,
  confirm, alert va loader uchun avval mavjud `BasePage`/`AngularBasePage`
  funksiyasi ishlatiladi.
- Mos base method bor joyda raw locator, local one-line wrapper yoki yangi flow
  yozilmaydi.
- Raw Playwright faqat BasePage qamramagan maxsus interaction uchun leaf testda
  minimal scope bilan ishlatiladi. Shu interaction uch yoki undan ko'p testda
  takrorlansa avval BasePage primitive sifatida umumlashtirish ko'rib chiqiladi.
- Flow BasePage'ni almashtirmaydi; flow ichida ham mavjud BasePage primitive'lari
  ishlatiladi.

### Setup va Group test execution modeli

- Har bir Smoke case alohida pytest item bo‘lsin. Setup uchun `pytest.mark.user_setup`,
  guruh uchun `pytest.mark.smoke_group` ishlatiladi. Yangi guruhni
  `scripts/run_tests.py::GROUP_RUNNER_PATHS` va kerakli `TARGETS`ga kiriting.
- Wrapper faqat tegishli `run_*`ni chaqiradi. `@allure.title` bilan nomlang.
  Progress hooklari nom va markerni o‘qiydi. Test ichida `progress_step`ni takrorlamang.
  Wrapper argumentlari bir qatorda yoziladi.
- Yangi bazada kerakli sozlamani tekshiring va zarur bo‘lsa yoqing.
  [Setup va guruh tartibi](../../smartup-guide/references/smoke-runner.md#runner-qoidasi)
  va [fixture chegaralari](../../smartup-guide/references/testing-debug.md#admin-only-runnerda-ortiqcha-code-dependency)ga amal qiling.
- [Group-0](../../smartup-guide/references/smoke-runner.md#group-0--base-order)
  yaratgan buyurtmani boshqa guruhga tayyorlov sifatida uzatmang.
- Fixture nomidan uning lifecycle scope'i, runnerda ulashilishi va login roli
  tushunarli bo'lsin; yangi noaniq `group`/`session` kombinatsiyalari qo'shilmasin.
- Group ichidagi `run_*` funksiyalari `login` parametrini qabul qilmaydi. User grouplarida loginni `group_user_page` fixture bir marta bajaradi; fresh `page` ishlatadigan standalone pytest wrapper esa `run_*` dan oldin `authorization(...)` qiladi. Admin rolidan boshlanishi testning o'z preconditioni bo'lgan caselar `authorization(who="admin")` ni parametrsiz va ochiq bajaradi.
- Bitta testga xos local yordamchi funksiyalar shu test faylida qolsin; helper/flow alohida faylga faqat funksiya bir nechta testda qayta ishlatilsa yoki haqiqiy umumiy flow bo'lsa chiqariladi.
- Bitta test ichidagi 1 qatorlik wrapper/helper yoki constant-getter funksiyalar yozilmasin; oddiy test data va `f"..."` kabi expressionlar test/run flow boshida local variable bo'lib tursin. Helper faqat takrorlanadigan UI harakati, conditional/retry, download/file validation yoki o'qishni aniq yengillashtiradigan blok uchun ishlatilsin.
- Download tekshiradigan testlar Windows, Linux va macOSda ishlashi kerak: contextlarda `accept_downloads=True` bo'lsin, fayl `download.save_as()` bilan `test-results/downloads/` ichiga OS-safe filename qilib saqlansin, va timeout bo'lsa Allurega URL/error/screenshot diagnostikasi yozilsin.
- Group test cleanup'i faqat shu testcase yaratgan unique recordga tegishli
  bo'lsin; boshqa testlarning oldingi recordlarini umumiy client bo'yicha
  cancel qilish mustaqillikni buzadi.
- Yangi test yozishda u setup bosqichigami yoki qaysi mustaqil groupga tegishli ekanini aniq ajrat.
- `tests/smoke/test_setup/test_0_setup_runner.py` ichidagi testlar umumiy
  baseline hisoblanadi. Yangi entity faqat kamida uchta mustaqil group
  testcasega bir xil ko'rinishda kerakligi tasdiqlansa setupga qo'shiladi;
  feature-specific variantlar testcase Arrange qismida yaratiladi.
- Test, funksiya va fayl nomi faqat testning o'zida bajariladigan biznes amalni
  ifodalaydi; boshqa testcase maqsadi nomga qo'shilmaydi. Group papka, marker
  va runner orqali ma'lum bo'lsa, `run_create_contract` va
  `test_create_contract` kabi sodda nom ishlatiladi.
- Order formasidagi `Договор` maydoni contract code emas, contract name bilan
  tanlanadi. Contract testcase-specific bo'lsa aynan shu case Arrange qismida
  yaratiladi; shared baseline bo'lsa setup keydan olinadi.
- Order testlari ko'p yozilishi kutiladi; yangi case avval BasePage va
  tasdiqlangan `flow_order_list`dan foydalanadi. Boshqa order flowi faqat
  yuqoridagi Flow admission gate'dan o'tsa saqlanadi/yaratiladi.
- Test yozish, migratsiya yoki debug paytida xato testcase, noto'g'ri flow, ortiqcha murakkablik yoki dublikat kod ko'rinsa, foydalanuvchiga alohida xabar ber va tavsiya qilingan tuzatishni qisqa tushuntir.
- Contract testlari alohida fayllarda, self-contained yoziladi; Contract add/list/view qadamlari `flow_contract` ga chiqarilmaydi. Har fayl o'z `run_*` va standalone `test_*` funksiyasiga ega bo'ladi.
- Order leaf testlarida page state va assertionlar uchun
  `BasePage.expect_page`, `text`, `grid`, `input`, `b_input`, `form_view`,
  `close_biruni_alert`, `click` va `confirm_biruni` ishlatiladi. Umumiy list
  gateway `flow_order_list`da qoladi; boshqa wizard flowlar faqat Flow
  admission gate'dan o'tsa saqlanadi.
- Contract to‘lov turi uchun tarixiy case va valyuta almashtirish bo‘yicha
  ochiq savol [contract reference](../../smartup-guide/references/contracts.md)da.

### Form-opening smoke suite arxitekturasi
Status: code-confirmed
Verified: 2026-08-11
Source: user; `tests/smoke/test_forms/test_0_forms_runner.py`; `tests/smoke/test_forms/monitoring/suite_runner.py`; `tests/smoke/test_forms/inventory/`; `tests/smoke/test_forms/test_01_glavnoe_forms.py`; `tests/smoke/test_forms/test_02_prodaja_forms.py`; `tests/smoke/test_forms/test_03_sklad_forms.py`; `tests/smoke/test_forms/test_04_finansy_forms.py`; `tests/smoke/test_forms/test_05_spravochniki_forms.py`; `tests/smoke/test_forms/test_a2_angular_forms.py`; `tests/smoke/test_forms/monitoring/checks/`

- Barcha forma-opening testlar `tests/smoke/test_forms/` ichida saqlanadi.
  `Главное`, `Продажа`, `Склад`, `Финансы`, `Справочники` va keyingi har bir
  oddiy navbar tab uchun
  alohida `test_XX_<tab>_forms.py` leaf modul bo'ladi. Cross-navbar
  A2 inventari raqamsiz `test_a2_angular_forms.py`da alohida saqlanadi.
- `tests/smoke/test_forms/` rootida faqat runner, user o'qiydigan leaf testlar
  va package `__init__.py` turadi. Deklarativ ro'yxatlar hamda umumiy
  `skipped_forms.py` registry'si `inventory/`da, FormMonitor texnik infrasi esa
  `monitoring/`da saqlanadi.
- Har forma oddiy `list[dict]` inventarda turadi. Majburiy minimum:
  `menu_column`, `menu_item`, `path`; kerak bo'lsa `navbar_tab`, `title`,
  `action`, `page_links`, `ready`, `screenshot_mask`.
  `label` optional va berilmasa `menu_item/action/page_links/add_icon`dan
  avtomatik yaratiladi.
- Oddiy navbarlarning legacy va A2 forma definitionlari markaziy
  `tests/smoke/test_forms/inventory/` package'ida navbar modullari bo'yicha
  saqlanadi. Legacy leaf `run_legal_person` patternida uchta ochiq qadamni
  saqlaydi: admin authorization, `get_legacy_form_buckets(NAVBAR_TAB)` va
  `run_legacy_form_monitoring(...)`. `A2Angular` migratsiya suite'i bu
  façade'ga qo'shilmaydi va o'z cross-navbar inventarini alohida saqlaydi.
  Har definition o'z `shell`ini belgilashi mumkin; `menu_column` pytest
  parametr emas, test ichidagi hisobot guruhi xolos.
- Legacy leafda `try/except`, filial/menu loopi, skip reporting va
  `FormMonitor.finish()` yozilmaydi. Operatsion filialni aniqlash, kerakli
  filialga o'tish va menu guruhlarini bajarish `monitoring/suite_runner.py`dagi
  `run_legacy_form_monitoring(...)`da bir marta turadi. A2'ning `legacy → A2`
  tayyorlovi faqat A2 leaf testida qoladi.
- `monitoring/suite_runner.py` umumiy inventory normalizatsiyasi va legacy navbar
  monitoring orchestrationini saqlaydi; `OPERATIONAL_PLACEHOLDER` markaziy
  inventory package'idan compatibility uchun re-export qilinadi.
  `monitoring/navigation.py` faqat navigatsiya primitive'larini,
  `monitoring/cases.py` case normalizatsiyasini, `monitoring/reporting.py`
  result/schema/reportni saqlaydi.
- [Asosiy Forms runner](navbar-form-suite.md#forms-runner) inventardan har forma
  uchun alohida pytest item yaratadi. Quyidagi umumiy monitoring jarayoni
  mustaqil ishga tushiriladigan navbar leaf’iga tegishli.
- `run_legacy_form_monitoring(...)` har legacy leafga tegishli barcha formalar
  uchun bitta `FormMonitor` lifecycle'ini boshqaradi. Monitor `menu_column` bo'yicha
  hisobot guruhini, uning ichida `menu_item`/form natijalarini ko'rsatadi;
  `menu_column` kesimida yangi `FormMonitor` yaratilmaydi.
- `FormMonitor` precondition actionini bajarmaydi va callback qabul qilmaydi.
  Legacy leaf admin authorizationni `run_legal_person` kabi oddiy Allure stepda
  bajaradi. Filialni aniqlash/almashtirish xatosini façade
  `record_precondition_failure(...)` orqali monitorga yozadi; tegishli case
  `TEST_BLOCKED`, qolgan planned caselar `NOT_CHECKED` bo'ladi.
- Hard-check implementatsiyalari `monitoring/checks/` package'ida qat'iy
  `url → loader → application_error → content_ready → title` tartibida turadi.
  `core.py` status, konfiguratsiya, snapshot evaluator va failure priorityni,
  `__init__.py` esa FormMonitor hamda boshqa consumerlar uchun public import
  yuzasini saqlaydi; rootda parallel `form_*_check.py` fayllari yaratilmaydi.
### User-reported: form CRUD coverage smoke testlarda kengaytiriladi
Status: user-reported
Verified: 2026-09-28
Source: user

- Alohida universal `test_crud_forms` mexanizmi yoki CRUD FormMonitor
  subsystemi yaratilmaydi: bu mavjud business smoke testlarning vazifasini
  takrorlaydi.
- CRUD coverage kerak bo'lgan forma uchun mavjud smoke testcase kengaytiriladi
  yoki alohida form-specific smoke testcase yoziladi. Test boshqa setup, group,
  Forms yoki smoke testcase yaratgan record IDsi va `data_store` qiymatiga
  bog'lanmaydi; kerakli recordni o'z lifecycle'i ichida yaratadi.
- Form-specific smoke lifecycle real user trace orqali
  `list -> add + save -> listda yaratilgan record -> view -> list -> edit +
  save -> list -> yakuniy view` ketma-ketligini bajaradi.
- `_add` uchun menu qatoridagi `+` ikonka va `_list` ichidagi `Создать` tugmasi
  bir xil formani ochadi. Smoke coverage'da asosiy user trace sifatida
  listdagi `Создать` tugmasi afzal; `+` ikonka secondary navigation
  hisoblanadi.
- Migratsiya tekshiruvining birligi bitta mantiqiy forma guruhi: list,
  add, view va edit bir lifecycle ichida tekshiriladi. Faqat listning
  ochilishi guruhning funksional `passed` natijasi emas.
- Har guruhda majburiy checklist: add'dagi input/select/switch va zarur
  elementlarni aniqlash; qiymat kiritib save; yaratilgan yozuvni listda
  tekshirish; view qiymatlarini solishtirish; edit + save va qayta o'qish;
  tanlangan row uchun ko'ringan barcha biznes actionlarini ishlatish;
  search va filter; single va multiple selection actionlari; delete.
- Action natijasi faqat tugma bosilgani bilan tasdiqlanmaydi: destination,
  saqlangan qiymat, status o'zgarishi, attachment yoki yozuv yo'qolishi kabi
  kutilgan natija tekshiriladi. Single/multiple amallar uchun testcase o'zi
  yetarli test record yaratadi; delete faqat shu testcase yaratgan recordlarda.
- Formada mavjud bo'lmagan amal `N/A` sababi bilan, precondition yoki ruxsat
  yetishmagan amal `blocked`, bajarilmagan qadam `not_run` deb ajratiladi.
  Bajarilgan testcase, actual result, dalil va xatolar ichki hisobda saqlanadi;
  avtotest yozilgani bilan uning run natijasi alohida qayd qilinadi.
- A2 migratsiya ishida umumiy Google Sheets statuslari ishning eng oxiridagi
  reviewdan so'ng yangilanadi. Ichki natijalar tekshiruv davomida yuritiladi;
  tashqi jadvalga yozishdan oldin joriy path/status qayta o'qilib, boshqalarning
  o'zgarishi bilan konflikt bo'lsa o'sha katak yozilmaydi.

### Navbar tartibi va qamrovi

- Yangi leaf raqami Smartup menyusidagi tartib bilan mos bo‘lsin.
  `NAVBAR_SUITES`dagi raqam va nom bilan solishtiring.
- [Navbar, filial va A2 qamrovi](navbar-form-suite.md#coverage-chegaralari)
  hamda [runnerga ulash](navbar-form-suite.md#forms-runner) uchun bitta qo‘llanma bor.
- Markaziy package'dagi har legacy tab inventari oddiy `list` + `dict/tuple`
  bilan deklarativ yoziladi; dataclass, classifier yoki katta universal
  framework qurilmaydi.
- Normal test check/diagnostika argumentlarini yozmaydi — `None` barchasini
  yoqadi. Test darajasida `checks=[]` hard checklarni o'chirib natijani
  `OBSERVED_ONLY` qiladi; `diagnostics=[]` observation signal collectionini
  o'chiradi. Tanlangan nomlar `list[str]` bilan beriladi, per-form override yo'q.

### Ko'p-elementli (batch) smoke testlarda natija hisoboti
- Bitta test ichida ko'plab element ketma-ket tekshirilsa (masalan a2 formalarni navbat bilan ochish), kodni SODDA saqla:
  **NamedTuple/dataclass/type hint ishlatma** (bu loyihada yo'q, user ularni yozmaydi). Formalar ro'yxatini oddiy
  `list` + `tuple` (masalan `(tab, path, name)`) yoki oddiy `dict` bilan ber; natijalarni ham `(filial, path, name, ok, detail)` tuple ro'yxatiga yig'.
- Har elementni bitta aniq nomli **flow/helper chaqiruvi** bilan och (masalan `navigate_to_a2(page, tab, path)`), ochilishni `expect(...)` bilan tasdiqla. Test o'zi qisqa loop bo'lsin, "framework" bo'lmasin (JS `evaluate`, klassifikator, mode-dispatcher yozma — bu tushunarsiz bo'ladi).
- Xatoda to'xtamaslik kerak bo'lsa: har elementni `try/except (AssertionError, PlaywrightTimeoutError)` bilan o'rab natija yig', muammoда screenshot attach qil.
- Yakuniy hisobotni alohida sodda funksiyaga chiqar: filial/guruh bo'yicha `✅`/`⚠` + nom + path qatorlari, tepada `Jami/OK/Muammo`. Ortiqcha bezak (box-drawing ramka va h.k.) SHART EMAS — sodda o'qiladigan matn yetarli.

## 6. Ish tartibi

1. Avval `$ARGUMENTS` bo'yicha kerakli fayllarni o'qi
2. Mavjud o'xshash testni o'rganib shablon chiqar
3. Yangi test yoz
4. Agar bu Selenium migratsiyasi bo'lsa, migrated kodni `for_migratsiya.py` davomiga yoz va runnerga avtomatik qo'shma
5. Oddiy yangi test bo'lsa, runner ga qo'sh
6. Foydalanuvchiga qaysi fayllarga nima qo'shilganini ko'rsat
