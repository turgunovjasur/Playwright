"""Each method test creates its own records, without depending on test execution order."""
from uuid import uuid4

import allure
import pytest

from tests.api.core.endpoints import partners, products, warehouse
from tests.api.core.public_client import exported, now
from tests.api.helpers.branch_transfer import transfer_data
from tests.api.helpers.catalog import read_group, save_group, seed_person_group
from tests.api.helpers.currency_stock import producer_people
from tests.api.helpers.customer_returns import return_data, return_reason
from tests.api.helpers.payments import archived_order
from tests.api.helpers.receipts import prepare, purchase, receive_purchase
from tests.api.helpers.reservations import stocked_sale
from tests.api.helpers.sale import payment_box, record_payment
from tests.api.helpers.supplier_returns import supplier_document
from tests.api.helpers.warehouse_operations import prepare_movement
from tests.api.helpers.warehouse_rooms import ensure_warehouses


@pytest.fixture
def qa_code():
    return "QA" + uuid4().hex[:12]


@pytest.fixture
def qa_purchase(smartup):
    with allure.step("Tayyorlov · 10 dona alohida xarid"):
        prepared = prepare(smartup)
        ref, supplier, goods, _ = prepared
        return prepared, purchase(smartup, ref, supplier, goods)


@pytest.fixture
def qa_order(smartup):
    with allure.step("Tayyorlov · yangi mijozga 4 dona sotish"):
        prepared, sale = stocked_sale(smartup)
        identity = archived_order(smartup[1], prepared, sale, prepared[0], 4)
        return prepared, sale, identity


@pytest.fixture
def qa_payment(smartup, qa_order):
    state, api, setup = smartup
    prepared, sale, identity = qa_order
    number = prepared[0] + "P"
    with allure.step("Tayyorlov · buyurtmaga 10 000 so‘m to‘lov"), payment_box(state, setup) as box:
        payment = record_payment(api, sale, identity, number, box, 10000)
    return payment, number, sale["client"]


@pytest.fixture
def qa_producer(smartup, qa_code):
    state, _, setup = smartup
    producer_people(state, setup, [qa_code])
    return qa_code


@pytest.fixture
def qa_product_group(api, qa_code):
    save_group(api, products.product_group_import, "product", qa_code)
    return read_group(api, products.product_group_export, "product", qa_code)


@pytest.fixture
def qa_person_group(api, api_state, qa_code):
    seed_person_group(api, api_state.user(), qa_code)
    return read_group(api, partners.person_group_export, "person", qa_code)


@pytest.fixture
def qa_transfer(smartup):
    prepared, sale = stocked_sale(smartup)
    return transfer_data(smartup[0], prepared, sale, prepared[0], 1)


@pytest.fixture
def qa_movement(smartup):
    return prepare_movement(smartup)


@pytest.fixture
def qa_supplier_return(smartup):
    prepared = prepare(smartup)
    receive_purchase(smartup, prepared, (10,))
    receipt = exported(smartup[1], warehouse.input_export, "input", prepared[0] + "R1")
    return prepared, supplier_document(prepared, receipt, prepared[0] + "S", "D")


@pytest.fixture
def qa_return(smartup, qa_order):
    prepared, sale, order = qa_order
    return return_data(prepared, sale, order, return_reason(smartup[2]), prepared[0] + "R")


@pytest.fixture
def qa_equipment(smartup, qa_code):
    state, _, setup = smartup
    source = ensure_warehouses(smartup)[0]
    item = {"external_id": qa_code, "robot_code": state.payload("robot")["code"],
            "warehouse_code": source["code"],
            "items": [{"equipment_code": qa_code, "serial_number": qa_code}]}
    stamp = now().strftime("%d.%m.%Y %H:%M:%S")
    return item, stamp, state.payload("room")["code"], state.payload("natural_client")["code"]
