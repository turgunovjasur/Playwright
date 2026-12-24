"""Each receipt flow has its own catalog, supplier and documents."""
from contextlib import contextmanager

import pytest

from tests.runners import configure_business_plugins
from tests.runners.helpers.group_runtime import _context


def pytest_configure(config):
    configure_business_plugins(config)


@pytest.fixture
def purchase_case(order_user_page, business_baseline, catalog_data, workflow_data, module_case_dir, request):
    @contextmanager
    def for_flow(flow):
        product = catalog_data[flow]["goods"]
        baseline = {**business_baseline, "product_id": product["id"], "product_name": product["name"]}
        workflow = workflow_data.setdefault(flow, {})
        with _context(order_user_page, baseline, {}, module_case_dir, request.node, client=workflow.get("client")) as case:
            case.workflow = workflow
            yield case
    return for_flow
