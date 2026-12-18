"""Use the same method hierarchy and case numbers for a single node or a full run."""
import re

import allure


MODULES = {
    "accounting": "Buxgalteriya", "campaigns": "Aksiyalar", "equipment": "Uskunalar",
    "finance": "Moliya", "lists": "Ro‘yxatlar", "logistics": "Logistika", "orders": "Buyurtmalar",
    "partners": "Hamkorlar va shtatlar", "products": "Tovarlar", "visits": "Tashriflar",
    "warehouse": "Ombor",
}

# Deliberate rejection / unknown-resource cases, including empty successful exports.
# The classification describes the input, never the HTTP status or test outcome.
NEGATIVE = {
    "init_manufacture_balance_import", "payroll_book_import",
    "equipment_movement_change_status", "equipment_movement_import",
    "equipment_request_change_status", "equipment_request_import",
    "bank_operation_import_invalid_amount", "cash_operation_import_invalid_amount",
    "cashin_offsetting_cancel", "logistics_attach_cash_register",
    "logistics_attach_cash_register_unknown_courier", "logistics_detach_cash_register",
    "logistics_import", "marking_code_export_unknown_order", "order_attach_data_unknown_vehicle",
    "order_attach_marking_codes", "order_attach_marking_codes_unknown_line", "order_export_unknown_id",
    "order_import_unknown_product", "contract_import", "contract_import_numeric_conflict",
    "robot_import", "inventory_import", "product_photo_import", "product_price_import_unknown_item",
    "service_export", "service_import", "balance_export_date_limit", "balance_export_two_date_limit",
    "input_import_invalid_status", "marking_disaggregation", "movement_import_zero_quantity",
    "purchase_import_bad_status", "stocktaking_import_ambiguous_quantity",
}


def describe_case(item, title):
    if not item.get_closest_marker("api_contract"):
        allure.dynamic.tag("Business flow")
        allure.dynamic.link("https://api.greenwhite.uz/#/", name="Smartup API hujjatlari")
        return
    name = item.originalname or item.name
    negative = name.removeprefix("test_") in NEGATIVE
    peers = [key for key, fn in vars(item.module).items()
             if key.startswith("test_") and callable(fn) and
             (key.removeprefix("test_") in NEGATIVE) == negative]
    code = "NEG" if negative else "POS"
    case = title.split(" · ", 1)[-1]
    allure.dynamic.title(f"{code}-{peers.index(name) + 1:02d} · {case}")
    allure.dynamic.tag("Negative" if negative else "Positive")
    module = item.path.parent.name
    allure.dynamic.feature(MODULES.get(module, module))
    doc = re.search(r"https://api\.greenwhite\.uz/#/\S+", item.module.__doc__ or "")
    if doc:
        allure.dynamic.link(doc[0], name="Metod hujjati")
