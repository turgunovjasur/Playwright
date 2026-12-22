"""Majburiy aksiya guruhi: alohida narx turlari va ikkita aniq bonus.

API faqat tayyorlovda. UI biznes natijasi consumer testlarda tekshiriladi.
Har run o'z narx turlarini oladi: retained majburiy aksiyalar keyingi running
bazaviy narx turida ishlamaydi. Shared setup narxlari almashtirilmaydi.
"""
from copy import deepcopy
from decimal import Decimal
import json
from tests.regression.helpers.retry.state import stable_uuid as uuid4

import allure
import pytest

from tests.api.core.client import APIError, positive_id, require_fields
from tests.api.helpers.prices import create_price_type, prices_by_card, room_price_ids, save_price, verify_price_type
from tests.api.helpers.promotion import promotion_id, save_promotion, verify_promotion, verify_promotion_scope
from tests.api.helpers.rooms import room_rows
from tests.regression.test_orders.helpers.preparations.resources import resource_ready, resource_status
from tests.regression.test_orders.helpers.auth_recovery import RegressionSetupState

pytestmark = [pytest.mark.regression, pytest.mark.order_positive, allure.feature('Majburiy aksiyalar')]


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
    state = RegressionSetupState(directory / 'state.json', deepcopy(baseline))
    try:
        api = state.user()
        with allure.step('1 - Xonadagi to‘lov turlari va mavjud narxlarni tekshirish'):
            payments = room_rows(api, baseline['room_id'], 'payment_type')
            data['payments'] = {}
            for key, name in (('bank', 'Перечисление'), ('terminal', 'Терминал')):
                found = [row for row in payments if row['name'] == name]
                if len(found) != 1:
                    raise APIError(f'Xonada yagona {name} to‘lov turi kerak')
                data['payments'][key] = {'id': positive_id(found[0]['payment_type_id']), 'name': name}
            old_prices = prices_by_card(api, baseline['product_id'])
            before_ids = room_price_ids(api, baseline['room_id'])
            _persist(data, directory)
        for key in ('bank', 'terminal'):
            with allure.step(f'2 - {key} aksiya uchun alohida UZS narx turini yaratish'):
                name = f'Order {key} UZS-pw{state.code}-{data["run_id"]}'
                identity = create_price_type(api, state, name=name, code=f'og-{key}-{data["run_id"]}')
                data['prices'][key] = {'id': identity, 'name': name, 'unit_price': '7000'}
                _persist(data, directory)
                verify_price_type(api, identity, name=name, price_type_kind_name='Цена продажи')
            with allure.step(f'3 - {key} yangi narx turiga 7 000 qo‘yish va qayta o‘qish'):
                save_price(api, baseline['product_id'], identity, 7000)
                actual = prices_by_card(api, baseline['product_id'])
                if actual.get((identity, '-1')) != Decimal('7000') or any(actual.get(k) != v for k, v in old_prices.items()):
                    raise APIError('Yangi narx saqlanmagan yoki mavjud narx o‘zgargan')
                old_prices = actual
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
    state = RegressionSetupState(directory / 'state.json', deepcopy(baseline))
    try:
        api = state.user()
        with allure.step(f'1 - {kind}: mos payment va narx uchun A10 → B1 majburiy aksiya'):
            payload = state.payload('quantity_bonus')
            payload.update(name=f'Order mandatory {kind}-pw{state.code}-{data["run_id"]}', code=f'ogb-{kind}-{data["run_id"]}', forced='Y', price_type_id=[data['prices'][kind]['id']], payment_type_id=[data['payments'][kind]['id']])
            payload['conditions'][0]['rules'][0]['main_value'] = '10'
            reward = payload['conditions'][0]['bonuses'][0]['products'][0]
            reward.update(product_id=str(baseline['product_id_usa']), value='1')
            data['actions'][kind] = {'name': payload['name'], 'price_type_id': payload['price_type_id'][0], 'payment_type_id': payload['payment_type_id'][0], 'forced': 'Y'}
            _persist(data, directory)
            save_promotion(api, 'quantity_bonus', payload)
            identity = promotion_id(api, payload['name'])
            data['actions'][kind]['action_id'] = identity
            _persist(data, directory)
        with allure.step('2 - Saqlangan aksiya shartlari va izolyatsiyasini qayta o‘qish'):
            model = verify_promotion(api, identity, payload)
            require_fields(model, forced='Y', condition_operator=payload['condition_operator'])
            verify_promotion_scope(model, payload, label='Majburiy aksiya')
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
