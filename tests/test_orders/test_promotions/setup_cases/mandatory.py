"""Majburiy aksiya guruhi: alohida narx turlari va ikkita aniq bonus.

API faqat tayyorlovda. UI biznes natijasi consumer testlarda tekshiriladi.
Har run o'z narx turlarini oladi: retained majburiy aksiyalar keyingi running
bazaviy narx turida ishlamaydi. Shared setup narxlari almashtirilmaydi.
"""
from copy import deepcopy
import json
from tests.test_orders.helpers.preparations.promotion_prices import (
    create_promotion_price,
    prepare_reward,
    prices_after_update,
    read_room_payments,
    save_action,
    set_product_price,
    verify_action,
    verify_promotion_price,
)
from tests.runners.helpers.retry.state import stable_uuid as uuid4

import allure
import pytest

from tests.api.core.client import APIError
from tests.api.helpers.prices import prices_by_card, room_price_ids
from tests.test_orders.helpers.preparations.resources import resource_ready, resource_status
from tests.test_orders.helpers.auth_recovery import ModuleSetupState

pytestmark = [pytest.mark.orders, pytest.mark.order_positive, allure.feature('Majburiy aksiyalar')]


def _persist(data, directory):
    path = directory / 'mandatory-setup.json'
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    temporary.replace(path)


def run_prepare_prices(baseline, data, directory):
    """1. Xona payment/price bog'lanishlarini o'qish.
    2. Ikkita yangi UZS narx turi yaratish va xonaga ulanganini tekshirish.
    3. Faqat yangi narx turlariga 7 000 narx qo'yish; eski narxlar saqlanadi.
    """
    data.update(status='process', run_id=uuid4("mandatory_setup").hex[:12], url=baseline['url'], filial_id=str(baseline['filial_id']), retention='retained')
    data.setdefault('prices', {})
    data.setdefault('actions', {})
    resource_status(data, 'prices', 'process')
    state = ModuleSetupState(directory / 'state.json', deepcopy(baseline))
    try:
        api = state.user()
        with allure.step('1 - Xonadagi to‘lov turlari va mavjud narxlarni tekshirish'):
            data["payments"] = read_room_payments(api, baseline["room_id"], {
                "bank": "Перечисление", "terminal": "Терминал",
            })
            old_prices = prices_by_card(api, baseline['product_id'])
            before_ids = room_price_ids(api, baseline['room_id'])
            _persist(data, directory)
        for key in ('bank', 'terminal'):
            with allure.step(f'2 - {key} aksiya uchun alohida UZS narx turini yaratish'):
                name = f'Order {key} UZS-pw{state.code}-{data["run_id"]}'
                price = create_promotion_price(
                    api, state, name=name, code=f'og-{key}-{data["run_id"]}', unit_price=7000,
                )
                data["prices"][key] = price
                _persist(data, directory)
                verify_promotion_price(api, price, price_type_kind_name="Цена продажи")
            with allure.step(f"3 - {key} yangi narx turiga 7 000 qo‘yish va qayta o‘qish"):
                set_product_price(api, baseline["product_id"], price)
                old_prices = prices_after_update(api, baseline["product_id"], price, old_prices)
        expected_ids = before_ids | {row['id'] for row in data['prices'].values()}
        if room_price_ids(api, baseline['room_id']) != expected_ids:
            raise APIError('Xona narx bog‘lanishlari eski ro‘yxat + ikkita yangi narxga teng emas')
        data['status'] = 'prices_ready'
        resource_status(data, 'prices', 'passed')
    except Exception as error:
        data.update(status='failed', error_type=type(error).__name__)
        resource_status(data, 'prices', 'failed')
        raise
    finally:
        _persist(data, directory)
        allure.attach(json.dumps(data, ensure_ascii=False), 'Majburiy aksiya tayyorlovi', allure.attachment_type.JSON)
        state.close()


def run_prepare_action(baseline, data, directory, kind):
    """1. Yangi narx va to'lov juftligiga A10→B1 majburiy aksiya yaratish.
    2. Saved qoida, bonus, forced va price/payment/room identitylarini tekshirish.
    """
    if kind not in {'bank', 'terminal'}:
        raise ValueError('Noma’lum majburiy aksiya turi')
    if not resource_ready(data, 'prices'):
        raise APIError('Majburiy aksiya uchun narx/to‘lov tayyorlovi yakunlanmagan')
    resource_status(data, kind + '_action', 'process')
    state = ModuleSetupState(directory / 'state.json', deepcopy(baseline))
    try:
        api = state.user()
        with allure.step(f'1 - {kind}: mos payment va narx uchun A10 → B1 majburiy aksiya'):
            payload = state.payload('quantity_bonus')
            payload.update(name=f'Order mandatory {kind}-pw{state.code}-{data["run_id"]}', code=f'ogb-{kind}-{data["run_id"]}', forced='Y', price_type_id=[data['prices'][kind]['id']], payment_type_id=[data['payments'][kind]['id']])
            prepare_reward(payload, str(baseline["product_id_usa"]), threshold="10", reward="1")
            data['actions'][kind] = {'name': payload['name'], 'price_type_id': payload['price_type_id'][0], 'payment_type_id': payload['payment_type_id'][0], 'forced': 'Y'}
            _persist(data, directory)
            identity = save_action(api, "quantity_bonus", payload)
            data['actions'][kind]['action_id'] = identity
            _persist(data, directory)
        with allure.step('2 - Saqlangan aksiya shartlari va izolyatsiyasini qayta o‘qish'):
            verify_action(api, identity, payload, forced="Y", label="Majburiy aksiya")
            resource_status(data, kind + '_action', 'passed')
            data['status'] = 'passed' if all(resource_ready(data, key + '_action') for key in ('bank', 'terminal')) else 'actions_partial'
    except Exception as error:
        data.update(status='failed', error_type=type(error).__name__)
        resource_status(data, kind + '_action', 'failed')
        raise
    finally:
        _persist(data, directory)
        allure.attach(json.dumps(data, ensure_ascii=False), 'Majburiy aksiya tayyorlovi', allure.attachment_type.JSON)
        state.close()
