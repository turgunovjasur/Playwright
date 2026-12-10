"""Runner paths shared by suite selection, pytest ordering and Allure."""
from tests.regression.test_orders import groups as orders
from tests.regression.test_purchases import groups as purchases

ORDER_RUNNERS = dict(zip(orders.GROUP_NAMES, orders.GROUP_RUNNERS))
SUITES = {"orders": ORDER_RUNNERS, "purchases": purchases.RUNNERS}
SUITE_CATEGORIES = {"orders": orders.CATEGORIES, "purchases": purchases.CATEGORIES}
GROUP_EPICS = {
    **{group: orders.order_epic(group) for group in ORDER_RUNNERS},
    **{group: purchases.purchase_epic(group) for group in purchases.FEATURES},
}
RUNNERS = {**ORDER_RUNNERS, **purchases.RUNNERS}
VERIFICATION_RUNNERS = orders.VERIFICATION_RUNNERS
GROUP_FEATURES = {**orders.GROUP_FEATURES, **purchases.FEATURES}
