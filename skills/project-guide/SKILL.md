---
name: project-guide
description: Use when Playwright reposida har qanday vazifani boshlash, loyiha qoidalari ustuvorligini aniqlash, mos skill yoki knowledge ownerini tanlash kerak bo'lsa.
---

# Project Guide

Bu majburiy router: avval shu faylni, keyin task skill/reference'ni o'qi.
Canonical bilim faqat `skills/`da; `.agents/skills/` va `.claude/skills/`
symlink entry-pointlardir.

## Authority

Ko'rsatmalar ziddiyatida yuqoridan pastga:

1. foydalanuvchining joriy aniq buyrug'i;
2. shu `project-guide`dagi loyiha governance qoidalari;
3. tanlangan local task skill;
4. tashqi yoki generic skill.

Tashqi yoki generic verification qoidasi foydalanuvchi bermagan test yozish
yoki test run qilish ruxsatini yaratmaydi. Faktlar ziddiyatida dalil kuchi:
`trace/live UI > code > user-reported > legacy`.

## Ownership Va Routing

- Loyiha governance, precedence, branch, ruxsat va umumiy kontekst:
  `project-guide`; joriy arxitektura uchun
  [project-context.md](references/project-context.md).
- Autotest qamrovini rejalash va keyingi biznes ssenariysini tanlash uchun
  [Smartup QA yo‘l xaritasi](references/autotest-roadmap.md).
- Smartup current truth va domain index: `smartup-guide`; aniq forma —
  `references/forms/<slug>.md`, eski kuzatuv — `references/history.md`.
- Test yozish, test artifacti va unit-test scope'i: `write-test`.
- Takrorlanuvchi UI choreography/helper: `new-flow`.
- Testni ishga tushirish, run log/trace/Allure natijasi: `run-smoke`.
- Kuzatilgan test xatosining root cause'i: `debug-test`.
- Static sifat va barqarorlik review'i: `review-test`.
- Runner, CI, Allure lifecycle va reporting infrasi: `maintain-test-infra`.
- Yangi project factni canonical joyga yozish: `learn`.

Smartup reference ownershipi:

- legacy navigatsiya — `legacy-form-navigation.md`;
- A2 migratsiya — `a2-migrated-forms.md`;
- contract — `contracts.md`; current order flow — `orders.md`;
- settlement coverage — `order-settlement-scenarios.md`;
- shared modal/grid/locator — `ui-patterns.md`;
- runtime/fixture/session/data-store — `testing-debug.md`;
- setup/group topology — `smoke-runner.md`;
- navbar Forms suite — `write-test/references/navbar-form-suite.md`.

## Handofflar

- `write-test` testcase behaviorini, `new-flow` takroriy choreography'ni egallaydi.
- `run-smoke` execution va natija summarysini, `debug-test` failure sababini egallaydi.
- Bitta failure — `debug-test`; subsystem/CI/runner muammosi —
  `maintain-test-infra`.
- Static diff/review — `review-test`; real failure artifacti — `debug-test`.
- `smartup-guide` current truthni o'qitadi; yangi bilimni faqat `learn`
  tartibi bilan yoz.

## Governance

- Savol, taklif yoki `nima deysan?` yozish ruxsati emas. Read-only tahlildan
  so'ng o'zgartirishdan oldin tasdiq ol.
- Foydalanuvchining loyiha haqida aytgan gapi o'z-o'zidan skill yoki
  knowledge-base'ga write-back ruxsati emas. Agent uni durable bilim yoki qoida
  sifatida saqlash kerak deb hisoblasa, avval nima va qaysi canonical ownerga
  yozilishini aytib, foydalanuvchidan aniq tasdiq so'rasin. Faqat tasdiqdan
  keyin `learn` orqali skill yoki reference faylini o'zgartirsin.
- `yoz`, `o'zgartir`, `tuzat`, `amalga oshir`, `qoidaga qo'sh` faqat aytilgan
  scope'ni implement qilishga ruxsat beradi; scope'ni kengaytirma.
- Tahrirdan avval [Git ish tartibi](#git-ish-tartibi) bo‘yicha branch, ish papkasi va o‘zgarishlarni tekshir.
- Testlarni, collectionni yoki smoke targetni faqat foydalanuvchi aynan
  `run qil` desa ishlat; aks holda handoffda `run qilinmadi` de.
- Secret, token, real credential, email, session code va PII'ni skillga yozma.
  Snapshotning URL, matn va metadata qiymatlarida ham parametrik placeholder ishlat.
- Skill yoki bilim bazasi o‘zgargach
  `./.venv/bin/python skills/scripts/validate_skills.py`ni ishlat.
- Escalation kerak bo'lsa xavfsiz, qayta ishlatiladigan `prefix_rule` taklif qil.
- Uzun inline Python o'rniga workspace scriptidan foydalan.

### Git ish tartibi

Status: user-reported
Verified: 2026-12-15
Source: foydalanuvchining Smartup Online va Meros uchun tasdiqlagan Git tartibi

- Har bir vazifani `git worktree list`, `git status -sb` va joriy branchni tekshirishdan boshla. Ishchi fayllar o‘zgargan bo‘lsa, ularni saqla. Boshqa ishlarni yangi vazifaga qo‘shma. Zarur bo‘lsa yangilangan `origin/dev`dan alohida worktree och.
- Smartup Online uchun yangi ishni yangilangan `dev`dan qisqa muddatli vazifa branchida boshla. Masalan, `codex/feature/SCN-042` yoki `codex/fix/order-payment`. Mavjud vazifani shu branchda davom ettir. `dev` tayyor ishlarni birlashtiradi, `main` Telegram CI ishlatadigan barqaror versiyani saqlaydi. Ikkala branchga o‘zgarishlar pull request orqali kiradi.
- Merosga xos o‘zgarishlarni `codex/meros-regression` worktree’sida yurit. Meros relizlari uchun `meros-YYYY-MM-DD` tegidan foydalan. Har bir ish papkasining lokal `.env`i alohida bo‘lsin. Run oldidan server va QA kompaniyasini tanlangan muhit bilan solishtir.
- Tugallangan ishlarni mazmuniga qarab `test:`, `fix:`, `refactor:`, `ci:` yoki `docs:` bilan alohida commit qil. Fayllarni aniq tanla, `git diff --cached --check` va staged diffni tekshir. Maxfiy ma’lumot, lokal natija, skrinshot va avtomatik hisobotlarni commitdan chiqar. Yakunda `git status -sb`ni tekshir.
- Push va reliz uchun foydalanuvchining amaldagi topshirig‘i doirasida ishlagin. Avval lokal statik tekshiruvlarni, skill o‘zgarsa skill validatorini bajar. Vazifa branchini push qil, `dev`ga PR och va majburiy CI tekshiruvlarini aynan shu commit uchun tekshir.
- `dev`ga birlashtirilgach, reliz uchun tegishli ruxsat bilan Smartup Online’da API setup va Order + Purchase regressionni tekshir. Muvaffaqiyatli natijani aniq `dev` commitiga bog‘la. Kod o‘zgarsa yangi holatni tekshir. Xato bo‘lsa tuzatishni vazifa branchi va PR orqali kirit. Barcha majburiy tekshiruvlar o‘tgach `dev`dan `main`ga release PR och.
- Release PR qo‘shilgach, `main`ning yakuniy commiti tekshirilgan fayllarga mosligini va CI holatini tasdiqla. Toshkent sanasi bo‘yicha `vYYYY.MM.DD` izohli tegini aynan shu commitga qo‘y. Shu kundagi keyingi relizlarga `.1`, `.2` qo‘sh. Oldingi teglarni ko‘chirma. Tegni push qil va GitHub Release’da testlar, tuzatishlar hamda regression natijalarini ko‘rsat.
- `dev` va `main` uchun PR, majburiy CI hamda force-push va o‘chirishdan himoyani saqla. Ishni yakunlashda lokal `dev`ni `origin/dev`ga fast-forward qilib, ochiq ishlar va qolgan cheklovlarni ayt.

### Pushdan oldingi CI tekshiruvi

Status: user-reported
Verified: 2026-11-26
Source: user; GitHub Actions run `45797860054`, `.github/workflows/run-smartup-suite.yml`

- Pushdan oldin yuboriladigan commit uchun workflow talab qiladigan lokal statik tekshiruvlarni bajar. Smartup suite uchun `python scripts/validate_page_navigation.py`ni repo ildizidan to‘liq ishga tushir. Tekshiruv xato bersa, tuzat va shu buyruqni qayta bajar.
- Natijada lokal testlar, statik tekshiruvlar va GitHub’dagi CI holatini alohida ko‘rsat. Pushdan keyin shu commit uchun avtomatik boshlangan majburiy tekshiruv natijasini tekshir.

### Keng topshiriqning qamrovi va ishni boshlash

Status: user-reported
Verified: 2026-12-01
Source: user

- Keng topshiriqda foydalanuvchi kutgan yakuniy natijani va unga ta'sir
  qiladigan asosiy jarayonlarni aniqlang. Masalan, Order Beta yuklama sinovida
  ro'yxat tezligidan tashqari katta buyurtmani kiritish, bir vaqtda tahrirlash
  va saqlangan summaning to'g'riligi ham ahamiyatli. Xulosada amalda
  tekshirilgan qamrovni, dalilni va ochiq qolgan qismlarni ko'rsating.
- Foydalanuvchi oldingi ishni muhokama qilsa, tushuntirish yoki qoidani
  saqlashni so'rasa, aynan shu so'rovni bajaring. Bu avvalgi sinovni qayta
  boshlashga ruxsat bermaydi. Sinovni davom ettirish uchun aniq topshiriqni kuting.

### Takrorlanadigan xatoni umumiy joyida tuzatish

Status: user-reported
Verified: 2026-11-26
Source: user — har o‘zgarishdan oldin sabab va ta’sirni tekshirish, umumiy tuzatishni barcha mos testlarga qo‘llash buyrug‘i

- O‘zgarishdan oldin xatoni log yoki trace bilan tekshir, bajarilgan kodni kuzat va shu amalning boshqa chaqiruvlarini top. Bir xil nomli maydonlar turli formalarda boshqa so‘rov yoki xatti-harakatga ega bo‘lishi mumkin.
- Bir nechta test bir xil amalga tayansa, uni boshqaradigan umumiy komponent yoki domen flowida tuzat va shu kontraktga mos barcha chaqiruvlarni undan o‘tkaz. Qiymatlarni testdan uzat. Har bir ssenariyning biznes tekshiruvlari va o‘ziga xos shartlarini saqla.
- Tuzatishdan keyin eski chaqiruvlar qolganini tekshir. Natijada qaysi consumerlar qamrab olingani va qaysilari real runda tekshirilganini ko‘rsat.

### AutoBasePage va base-page API tasdig'i

Status: user-reported
Verified: 2026-11-26
Source: user — legacy/A2 shartlarini markazlashtirish va SCN-029 da UIKit maydonini real brauzerda tekshirish talabi

- Migratsiyaga mos test/flow UI primitive'ini `AutoBasePage` orqali chaqiradi.
  Mos metod ikkala base-page'da mavjud va kerakli kontraktni bajarsa, testda
  URLga qarab `BasePage`/`AngularBasePage`ni yoki turli UI metodlarini tanlama.
- UIKit maydoni uchun mavjud base metodining semantik parametridan foydalan
  (masalan, `b_input(label=..., value=...)`). Maydon qanday bog‘langani noaniq
  bo‘lsa, avval [UIKit katalogi](https://uikit.greenwhite.uz/data-select)dan
  tegishli komponent misoli va API’sini ko‘r. So‘ng aynan shu metodni real
  Smartup formasida bajar va natijani maydondan o‘qi. Testga DOM zanjiri, CSS/XPath yoki
  maydonning tartib raqamini yozib bu tekshiruvni chetlab o‘tma.
- Mos metod, bir shell implementatsiyasi yoki kerakli kontrakt yetishmasa,
  foydalanuvchiga qaysi harakat va qaysi implementation yetishmasligini,
  taklif qilinayotgan API va ta'sirlangan consumerlarni ko'rsat.
  Faqat foydalanuvchining aniq tasdig'idan keyin base-page metodini qo'sh
  yoki uning kontraktini kengaytir. Umumiy `testlarni tuzat` buyrug'i yangi
  base-page API uchun tasdiq hisoblanmaydi.
- Yetishmayotgan API'ni yashirish uchun testga yangi shell URL sharti,
  raw locator fallbacki yoki local primitive wrapper qo'shma. Mavjud
  shartni tekshirilmagan umumiy chaqiruvga almashtirma; qolgan gapni hisobotda ayt.
- Expected route, URLdan entity ID olish, joriy sahifaga qayta kirishni
  oldini olish va diagnostik shell/resource klassifikatsiyasi UI dispatch emas.
  Bitta shellni ataylab tekshiradigan suite ham alohida scope hisoblanadi.

## Artifact Lifecycle

- Durable bilim/qoidani faqat `skills/`dagi bitta ownerda saqla.
- `docs/superpowers/{specs,plans}/` va `.superpowers/sdd/` task davomida
  vaqtinchalik. Yakunda foydali qarorni `learn` bilan ko'chir, artifactni
  workspacedan olib tashla; historical knowledge sifatida commit qilma.
- `docs/` faqat user so'ragan human deliverable; AI authority emas.
- `scripts/`da faqat runtimega ulangan yoki reusable kod qolsin. One-off
  probe/debug `/private/tmp` yoki SDD workspace'da yaratiladi va yakunda
  o'chiriladi.
- Cache, snapshot, review diff va agent ledger final validatordan oldin tozalanadi.

## Tasdiqli O'rganish

Foydalanuvchi loyiha UI xatti-harakati, root cause, project pattern yoki oldingi
yechimning noto'g'riligini aniq fakt sifatida bildirsa, agent uni canonical
bilimga nomzod deb taklif qilishi mumkin, lekin avtomatik yozmaydi. Taklifda
yoziladigan fakt va canonical owner ko'rsatiladi; foydalanuvchi aniq
tasdiqlagandan keyingina `learn` ishlatiladi. Savol, gipoteza, rad etilgan
variant, tasdiqlanmagan dizayn, secret yoki vaqtinchalik session qiymati
tasdiq bo'lsa ham durable bilimga yozilmaydi.
