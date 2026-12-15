"""Purchase regression groups and their runner paths."""

GROUP = "purchase_receipts"
FEATURE = "SCN-030 · Avtomatik va qisman ombor kirimi"
FLOW_CATALOG = {
    GROUP: ("S14-F1", FEATURE),
    "supplier_return": ("S15-F1", "SCN-031 · Yetkazib beruvchiga qaytarish"),
    "supplier_payment": ("S16-F1", "SCN-032 · Yetkazib beruvchiga qisman va to‘liq to‘lov"),
    "purchase_request": ("S14-F2", "SCN-033 · Xarid so‘rovidan sotuvgacha"),
    "landed_cost": ("S17-F1", "SCN-034 · Kirim tannarxiga qo‘shimcha xarajat"),
    "purchase_writeoff": ("S15-F2", "SCN-035 · Bojxonadagi xarid bo‘yicha hisobdan chiqarish"),
    "purchase_draft": ("S17-F2", "SCN-036 · Xarid qoralamasida xarajatni saqlash va qayta taqsimlash"),
}
FEATURES = {group: title for group, (_, title) in FLOW_CATALOG.items()}
CATEGORIES = {
    "receipts": ("Purchase + ombor kirimi", ("purchase_receipts", "purchase_request")),
    "returns_writeoffs": (
        "Purchase + qaytarish va hisobdan chiqarish", ("supplier_return", "purchase_writeoff"),
    ),
    "payments": ("Purchase + yetkazib beruvchiga to‘lov", ("supplier_payment",)),
    "expenses": ("Purchase + qo‘shimcha xarajat va tannarx", ("landed_cost", "purchase_draft")),
}
CATEGORY_BY_GROUP = {group: key for key, (_, groups) in CATEGORIES.items() for group in groups}


def purchase_epic(group):
    return CATEGORIES[CATEGORY_BY_GROUP[group]][0]


RUNNERS = {
    group: f"tests/regression/test_purchases/test_{CATEGORY_BY_GROUP[group]}/runners/test_{group}_runner.py"
    for group in FEATURES
}
