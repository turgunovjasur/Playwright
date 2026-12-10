"""SCN-045. Eski Заказы, admin va qaytarim ombori."""
import allure
import pytest

from tests.regression.helpers.runtime import order_page_context
from tests.regression.test_orders.groups import GROUP_FEATURES, order_epic
from tests.regression.test_orders.helpers.reporting import order_report_case
from tests.regression.test_orders.test_editing.business_cases.exchange_warehouse import run_exchange_warehouse

GROUP = "exchange_warehouse"
pytestmark = [
    pytest.mark.regression, pytest.mark.order_positive, pytest.mark.order_group(GROUP),
    allure.epic(order_epic(GROUP)), allure.feature(GROUP_FEATURES[GROUP]),
]


@order_report_case
@pytest.mark.order_requires()
def test_01_exchange_warehouse(session_browser, api_business_baseline, regression_case_dir, request):
    with order_page_context(session_browser, request.node) as page:
        run_exchange_warehouse(page, api_business_baseline, regression_case_dir)
