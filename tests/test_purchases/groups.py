"""Purchase groups and their runner paths."""
from tests.shared.group_index import GroupIndex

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

CATEGORIES = {
    "receipts": ("Purchase + ombor kirimi", ("purchase_receipts", "purchase_request")),
    "returns_writeoffs": (
        "Purchase + qaytarish va hisobdan chiqarish", ("supplier_return", "purchase_writeoff"),
    ),
    "payments": ("Purchase + yetkazib beruvchiga to‘lov", ("supplier_payment",)),
    "expenses": ("Purchase + qo‘shimcha xarajat va tannarx", ("landed_cost", "purchase_draft")),
}
_index = GroupIndex("tests/test_purchases", FLOW_CATALOG, CATEGORIES)
CATEGORY_BY_GROUP = _index.category_by_group
FEATURES = _index.features
purchase_epic = _index.epic
RUNNERS = {group: _index.runner_path(group) for group in FEATURES}
