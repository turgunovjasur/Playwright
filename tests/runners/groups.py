"""Runner paths shared by suite selection, pytest ordering and Allure."""
from tests.test_orders import groups as orders
from tests.test_purchases import groups as purchases

ORDER_RUNNERS = dict(zip(orders.GROUP_NAMES, orders.GROUP_RUNNERS))
SUITES = {"orders": ORDER_RUNNERS, "purchases": purchases.RUNNERS}
SUITE_CATEGORIES = {"orders": orders.CATEGORIES, "purchases": purchases.CATEGORIES}
GROUP_EPICS = {
    **{group: orders.order_epic(group) for group in ORDER_RUNNERS},
    **{group: purchases.purchase_epic(group) for group in purchases.FEATURES},
    "recovery": "Order · Retry",
}
RUNNERS = {**ORDER_RUNNERS, **purchases.RUNNERS}
VERIFICATION_RUNNERS = orders.VERIFICATION_RUNNERS
GROUP_FEATURES = {**orders.GROUP_FEATURES, **purchases.FEATURES}
FLOW_CODES = {group: code for catalog in (orders.FLOW_CATALOG, purchases.FLOW_CATALOG)
              for group, (code, _) in catalog.items()}


def legacy_scenario_code(group):
    return GROUP_FEATURES[group].partition(" · ")[0]


def flow_title(group):
    return f"{FLOW_CODES[group]} · {GROUP_FEATURES[group].partition(' · ')[2]}"


def section_code(group):
    return FLOW_CODES[group].partition("-")[0]


def section_title(group):
    return f"{section_code(group)} · {GROUP_EPICS.get(group, 'Modul')}"


def find_category(name, suites):
    for suite in suites:
        for key, (_, members) in SUITE_CATEGORIES[suite].items():
            if name == key or name.upper() == section_code(members[0]):
                return suite, key, members
    return None


def find_flow(code, groups):
    return next((group for group in groups
                 if code.upper() in (FLOW_CODES[group], legacy_scenario_code(group))), None)
