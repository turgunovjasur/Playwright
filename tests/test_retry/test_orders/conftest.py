"""Reuse only the Order fixtures needed for the recovery scenarios."""
from tests.runners import configure_business_plugins
from tests.test_orders.helpers import order_fixtures

catalog_order = order_fixtures.catalog_order
order_user_page = order_fixtures.order_user_page
ordinary_order = order_fixtures.ordinary_order
ordinary_payment_order = order_fixtures.ordinary_payment_order
payment_clients = order_fixtures.payment_clients


def pytest_configure(config):
    configure_business_plugins(config)
