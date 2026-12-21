"""Smartup API metodlari. Har bir tekshiruv mustaqil bajariladi."""
import pytest

# Buxgalteriya
from .accounting import test_01_init_manufacture_balance_import as init_manufacture_balance_import
from .accounting import test_02_init_manufacture_balance_import_draft as init_manufacture_balance_import_draft
from .accounting import test_03_payroll_book_import as payroll_book_import
from .accounting import test_04_payroll_book_import_save as payroll_book_import_save

# Aksiyalar
from .campaigns import test_05_action_export as action_export

# Uskunalar
from .equipment import test_06_equipment_balance_export as equipment_balance_export
from .equipment import test_07_equipment_movement_change_status as equipment_movement_change_status
from .equipment import test_08_equipment_movement_change_status_cancel as equipment_movement_change_status_cancel
from .equipment import test_09_equipment_movement_export as equipment_movement_export
from .equipment import test_10_equipment_movement_import as equipment_movement_import
from .equipment import test_11_equipment_movement_import_create as equipment_movement_import_create
from .equipment import test_12_equipment_request_change_status as equipment_request_change_status
from .equipment import test_13_equipment_request_change_status_cancel as equipment_request_change_status_cancel
from .equipment import test_14_equipment_request_export as equipment_request_export
from .equipment import test_15_equipment_request_import as equipment_request_import
from .equipment import test_16_equipment_request_import_create as equipment_request_import_create

# Moliya
from .finance import test_17_bank_operation_export as bank_operation_export
from .finance import test_18_bank_operation_import_invalid_amount as bank_operation_import_invalid_amount
from .finance import test_19_bank_operation_import_income as bank_operation_import_income
from .finance import test_20_cash_operation_export as cash_operation_export
from .finance import test_21_cash_operation_import_invalid_amount as cash_operation_import_invalid_amount
from .finance import test_22_cash_operation_import_income as cash_operation_import_income
from .finance import test_23_cashin_export as cashin_export
from .finance import test_24_cashin_import as cashin_import
from .finance import test_25_cashin_offsetting_cancel as cashin_offsetting_cancel
from .finance import test_26_reconciliation_acts_export as reconciliation_acts_export

# Ro‘yxatlar
from .lists import test_27_inventory_list as inventory_list
from .lists import test_28_legal_person_list as legal_person_list
from .lists import test_29_natural_person_list as natural_person_list
from .lists import test_30_order_list as order_list
from .lists import test_31_order_products_list as order_products_list
from .lists import test_32_person_group_list as person_group_list
from .lists import test_33_person_type_list as person_type_list
from .lists import test_34_product_group_list as product_group_list
from .lists import test_35_product_type_list as product_type_list

# Logistika
from .logistics import test_36_logistics_attach_cash_register as logistics_attach_cash_register
from .logistics import test_37_logistics_attach_cash_register_unknown_courier as logistics_attach_cash_register_unknown_courier
from .logistics import test_38_logistics_attach_cash_register_qa_van as logistics_attach_cash_register_qa_van
from .logistics import test_39_logistics_detach_cash_register as logistics_detach_cash_register
from .logistics import test_40_logistics_detach_cash_register_qa_van as logistics_detach_cash_register_qa_van
from .logistics import test_41_logistics_export as logistics_export
from .logistics import test_42_logistics_import as logistics_import
from .logistics import test_43_logistics_import_new_order as logistics_import_new_order

# Buyurtmalar
from .orders import test_44_marking_code_export as marking_code_export
from .orders import test_45_marking_code_export_unknown_order as marking_code_export_unknown_order
from .orders import test_46_order_attach_data_unknown_vehicle as order_attach_data_unknown_vehicle
from .orders import test_47_order_attach_data_note as order_attach_data_note
from .orders import test_48_order_attach_marking_codes as order_attach_marking_codes
from .orders import test_49_order_attach_marking_codes_unknown_line as order_attach_marking_codes_unknown_line
from .orders import test_50_order_attach_marking_codes_attach as order_attach_marking_codes_attach
from .orders import test_51_order_change_status as order_change_status
from .orders import test_52_order_export_by_id as order_export_by_id
from .orders import test_53_order_export_unknown_id as order_export_unknown_id
from .orders import test_54_order_import_draft as order_import_draft
from .orders import test_55_order_import_unknown_product as order_import_unknown_product
from .orders import test_56_order_v3_export_by_id as order_v3_export_by_id
from .orders import test_57_return_export as return_export
from .orders import test_58_return_import as return_import

# Hamkorlar va shtatlar
from .partners import test_59_contract_export as contract_export
from .partners import test_60_contract_import as contract_import
from .partners import test_61_contract_import_save as contract_import_save
from .partners import test_62_contract_import_numeric_conflict as contract_import_numeric_conflict
from .partners import test_63_legal_person_export as legal_person_export
from .partners import test_64_legal_person_import as legal_person_import
from .partners import test_65_natural_person_export as natural_person_export
from .partners import test_66_natural_person_import as natural_person_import
from .partners import test_67_person_group_export as person_group_export
from .partners import test_68_person_group_import as person_group_import
from .partners import test_69_person_group_import_update as person_group_import_update
from .partners import test_70_return_reason_export as return_reason_export
from .partners import test_71_return_reason_import as return_reason_import
from .partners import test_72_robot_export as robot_export
from .partners import test_73_robot_export_by_id as robot_export_by_id
from .partners import test_74_robot_export_by_modified_date as robot_export_by_modified_date
from .partners import test_75_robot_import as robot_import
from .partners import test_76_robot_import_with_room as robot_import_with_room
from .partners import test_77_room_export as room_export
from .partners import test_78_room_import as room_import

# Tovarlar
from .products import test_79_inventory_export as inventory_export
from .products import test_80_inventory_import as inventory_import
from .products import test_81_inventory_import_save as inventory_import_save
from .products import test_82_price_type_export as price_type_export
from .products import test_83_price_type_import as price_type_import
from .products import test_84_producer_export as producer_export
from .products import test_85_producer_import as producer_import
from .products import test_86_product_group_export as product_group_export
from .products import test_87_product_group_import as product_group_import
from .products import test_88_product_photo_import as product_photo_import
from .products import test_89_product_photo_import_save as product_photo_import_save
from .products import test_90_product_price_export as product_price_export
from .products import test_91_product_price_import_unknown_item as product_price_import_unknown_item
from .products import test_92_product_price_import_save as product_price_import_save
from .products import test_93_service_export as service_export
from .products import test_94_service_import as service_import
from .products import test_95_service_import_save as service_import_save

# Tashriflar
from .visits import test_96_displays_export as displays_export
from .visits import test_97_planned_visits_export as planned_visits_export
from .visits import test_98_planograms_export as planograms_export
from .visits import test_99_price_tags_export as price_tags_export
from .visits import test_100_shelf_shares_export as shelf_shares_export
from .visits import test_101_visit_aggregated_export as visit_aggregated_export
from .visits import test_102_visit_export as visit_export

# Ombor
from .warehouse import test_103_balance_export_stock as balance_export_stock
from .warehouse import test_104_balance_export_date_limit as balance_export_date_limit
from .warehouse import test_105_balance_export_two_stock as balance_export_two_stock
from .warehouse import test_106_balance_export_two_date_limit as balance_export_two_date_limit
from .warehouse import test_107_branch_movement_change_status as branch_movement_change_status
from .warehouse import test_108_branch_movement_export as branch_movement_export
from .warehouse import test_109_branch_movement_import as branch_movement_import
from .warehouse import test_110_extra_cost_export as extra_cost_export
from .warehouse import test_111_extra_cost_import as extra_cost_import
from .warehouse import test_112_input_export as input_export
from .warehouse import test_113_input_import_partial as input_import_partial
from .warehouse import test_114_input_import_invalid_status as input_import_invalid_status
from .warehouse import test_115_inventory_balance_export as inventory_balance_export
from .warehouse import test_116_marking_disaggregation as marking_disaggregation
from .warehouse import test_117_marking_disaggregation_new_lot as marking_disaggregation_new_lot
from .warehouse import test_118_movement_export as movement_export
from .warehouse import test_119_movement_import_zero_quantity as movement_import_zero_quantity
from .warehouse import test_120_movement_import_complete as movement_import_complete
from .warehouse import test_121_purchase_export as purchase_export
from .warehouse import test_122_purchase_import_no_input as purchase_import_no_input
from .warehouse import test_123_purchase_import_bad_status as purchase_import_bad_status
from .warehouse import test_124_stocktaking_export as stocktaking_export
from .warehouse import test_125_stocktaking_import_ambiguous_quantity as stocktaking_import_ambiguous_quantity
from .warehouse import test_126_stocktaking_import_shortage as stocktaking_import_shortage
from .warehouse import test_127_supplier_return_export as supplier_return_export
from .warehouse import test_128_supplier_return_import as supplier_return_import
from .warehouse import test_129_warehouse_export as warehouse_export
from .warehouse import test_130_warehouse_import as warehouse_import
from .warehouse import test_131_writeoff_export as writeoff_export
from .warehouse import test_132_writeoff_import as writeoff_import


pytestmark = pytest.mark.api_external


@init_manufacture_balance_import.case
def test_01_init_manufacture_balance_import(api, api_state, qa_code):
    init_manufacture_balance_import.run_init_manufacture_balance_import(api, api_state, qa_code)


@init_manufacture_balance_import_draft.case
def test_02_init_manufacture_balance_import_draft(api, api_state, qa_code, smartup):
    init_manufacture_balance_import_draft.run_init_manufacture_balance_import_draft(api, api_state, qa_code, smartup)


@payroll_book_import.case
def test_03_payroll_book_import(api, smartup, qa_code):
    payroll_book_import.run_payroll_book_import(api, smartup, qa_code)


@payroll_book_import_save.case
def test_04_payroll_book_import_save(api, smartup, qa_code):
    payroll_book_import_save.run_payroll_book_import_save(api, smartup, qa_code)


@action_export.case
def test_05_action_export(api):
    action_export.run_action_export(api)


@equipment_balance_export.case
def test_06_equipment_balance_export(api, smartup, qa_code):
    equipment_balance_export.run_equipment_balance_export(api, smartup, qa_code)


@equipment_movement_change_status.case
def test_07_equipment_movement_change_status(api):
    equipment_movement_change_status.run_equipment_movement_change_status(api)


@equipment_movement_change_status_cancel.case
def test_08_equipment_movement_change_status_cancel(api, smartup, qa_code):
    equipment_movement_change_status_cancel.run_equipment_movement_change_status_cancel(api, smartup, qa_code)


@equipment_movement_export.case
def test_09_equipment_movement_export(api):
    equipment_movement_export.run_equipment_movement_export(api)


@equipment_movement_import.case
def test_10_equipment_movement_import(api, qa_equipment):
    equipment_movement_import.run_equipment_movement_import(api, qa_equipment)


@equipment_movement_import_create.case
def test_11_equipment_movement_import_create(api, smartup, qa_code):
    equipment_movement_import_create.run_equipment_movement_import_create(api, smartup, qa_code)


@equipment_request_change_status.case
def test_12_equipment_request_change_status(api):
    equipment_request_change_status.run_equipment_request_change_status(api)


@equipment_request_change_status_cancel.case
def test_13_equipment_request_change_status_cancel(api, smartup, qa_code):
    equipment_request_change_status_cancel.run_equipment_request_change_status_cancel(api, smartup, qa_code)


@equipment_request_export.case
def test_14_equipment_request_export(api):
    equipment_request_export.run_equipment_request_export(api)


@equipment_request_import.case
def test_15_equipment_request_import(api, qa_equipment):
    equipment_request_import.run_equipment_request_import(api, qa_equipment)


@equipment_request_import_create.case
def test_16_equipment_request_import_create(api, smartup, qa_code):
    equipment_request_import_create.run_equipment_request_import_create(api, smartup, qa_code)


@bank_operation_export.case
def test_17_bank_operation_export(api, smartup, qa_code):
    bank_operation_export.run_bank_operation_export(api, smartup, qa_code)


@bank_operation_import_invalid_amount.case
def test_18_bank_operation_import_invalid_amount(api, smartup, qa_code):
    bank_operation_import_invalid_amount.run_bank_operation_import_invalid_amount(api, smartup, qa_code)


@bank_operation_import_income.case
def test_19_bank_operation_import_income(api, smartup, qa_code):
    bank_operation_import_income.run_bank_operation_import_income(api, smartup, qa_code)


@cash_operation_export.case
def test_20_cash_operation_export(api, smartup, qa_code):
    cash_operation_export.run_cash_operation_export(api, smartup, qa_code)


@cash_operation_import_invalid_amount.case
def test_21_cash_operation_import_invalid_amount(api, smartup, qa_code):
    cash_operation_import_invalid_amount.run_cash_operation_import_invalid_amount(api, smartup, qa_code)


@cash_operation_import_income.case
def test_22_cash_operation_import_income(api, smartup, qa_code):
    cash_operation_import_income.run_cash_operation_import_income(api, smartup, qa_code)


@cashin_export.case
def test_23_cashin_export(api, qa_payment):
    cashin_export.run_cashin_export(api, qa_payment)


@cashin_import.case
def test_24_cashin_import(api, qa_order, smartup):
    cashin_import.run_cashin_import(api, qa_order, smartup)


@cashin_offsetting_cancel.case
def test_25_cashin_offsetting_cancel(api, qa_payment):
    cashin_offsetting_cancel.run_cashin_offsetting_cancel(api, qa_payment)


@reconciliation_acts_export.case
def test_26_reconciliation_acts_export(api, qa_order):
    reconciliation_acts_export.run_reconciliation_acts_export(api, qa_order)


@inventory_list.case
def test_27_inventory_list(api, api_state):
    inventory_list.run_inventory_list(api, api_state)


@legal_person_list.case
def test_28_legal_person_list(api, api_state):
    legal_person_list.run_legal_person_list(api, api_state)


@natural_person_list.case
def test_29_natural_person_list(api, api_state):
    natural_person_list.run_natural_person_list(api, api_state)


@order_list.case
def test_30_order_list(api, qa_order):
    order_list.run_order_list(api, qa_order)


@order_products_list.case
def test_31_order_products_list(api, qa_order):
    order_products_list.run_order_products_list(api, qa_order)


@person_group_list.case
def test_32_person_group_list(api, qa_person_group, qa_code):
    person_group_list.run_person_group_list(api, qa_person_group, qa_code)


@person_type_list.case
def test_33_person_type_list(api, qa_person_group, qa_code):
    person_type_list.run_person_type_list(api, qa_person_group, qa_code)


@product_group_list.case
def test_34_product_group_list(api, qa_product_group, qa_code):
    product_group_list.run_product_group_list(api, qa_product_group, qa_code)


@product_type_list.case
def test_35_product_type_list(api, qa_product_group, qa_code):
    product_type_list.run_product_type_list(api, qa_product_group, qa_code)


@logistics_attach_cash_register.case
def test_36_logistics_attach_cash_register(api, qa_code):
    logistics_attach_cash_register.run_logistics_attach_cash_register(api, qa_code)


@logistics_attach_cash_register_unknown_courier.case
def test_37_logistics_attach_cash_register_unknown_courier(api, smartup, qa_code):
    logistics_attach_cash_register_unknown_courier.run_logistics_attach_cash_register_unknown_courier(api, smartup, qa_code)


@logistics_attach_cash_register_qa_van.case
def test_38_logistics_attach_cash_register_qa_van(api, smartup, qa_code):
    logistics_attach_cash_register_qa_van.run_logistics_attach_cash_register_qa_van(api, smartup, qa_code)


@logistics_detach_cash_register.case
def test_39_logistics_detach_cash_register(api):
    logistics_detach_cash_register.run_logistics_detach_cash_register(api)


@logistics_detach_cash_register_qa_van.case
def test_40_logistics_detach_cash_register_qa_van(api, smartup, qa_code):
    logistics_detach_cash_register_qa_van.run_logistics_detach_cash_register_qa_van(api, smartup, qa_code)


@logistics_export.case
def test_41_logistics_export(api):
    logistics_export.run_logistics_export(api)


@logistics_import.case
def test_42_logistics_import(api, qa_code):
    logistics_import.run_logistics_import(api, qa_code)


@logistics_import_new_order.case
def test_43_logistics_import_new_order(api, smartup, qa_code):
    logistics_import_new_order.run_logistics_import_new_order(api, smartup, qa_code)


@marking_code_export.case
def test_44_marking_code_export(api, qa_order):
    marking_code_export.run_marking_code_export(api, qa_order)


@marking_code_export_unknown_order.case
def test_45_marking_code_export_unknown_order(api):
    marking_code_export_unknown_order.run_marking_code_export_unknown_order(api)


@order_attach_data_unknown_vehicle.case
def test_46_order_attach_data_unknown_vehicle(api, smartup, qa_code):
    order_attach_data_unknown_vehicle.run_order_attach_data_unknown_vehicle(api, smartup, qa_code)


@order_attach_data_note.case
def test_47_order_attach_data_note(api, smartup, qa_code):
    order_attach_data_note.run_order_attach_data_note(api, smartup, qa_code)


@order_attach_marking_codes.case
def test_48_order_attach_marking_codes(api, qa_code):
    order_attach_marking_codes.run_order_attach_marking_codes(api, qa_code)


@order_attach_marking_codes_unknown_line.case
def test_49_order_attach_marking_codes_unknown_line(api, smartup, qa_code):
    order_attach_marking_codes_unknown_line.run_order_attach_marking_codes_unknown_line(api, smartup, qa_code)


@order_attach_marking_codes_attach.case
def test_50_order_attach_marking_codes_attach(api, smartup):
    order_attach_marking_codes_attach.run_order_attach_marking_codes_attach(api, smartup)


@order_change_status.case
def test_51_order_change_status(api, smartup):
    order_change_status.run_order_change_status(api, smartup)


@order_export_by_id.case
def test_52_order_export_by_id(api, qa_order):
    order_export_by_id.run_order_export_by_id(api, qa_order)


@order_export_unknown_id.case
def test_53_order_export_unknown_id(api, qa_code):
    order_export_unknown_id.run_order_export_unknown_id(api, qa_code)


@order_import_draft.case
def test_54_order_import_draft(api, smartup):
    order_import_draft.run_order_import_draft(api, smartup)


@order_import_unknown_product.case
def test_55_order_import_unknown_product(api, smartup, qa_code):
    order_import_unknown_product.run_order_import_unknown_product(api, smartup, qa_code)


@order_v3_export_by_id.case
def test_56_order_v3_export_by_id(api, qa_order):
    order_v3_export_by_id.run_order_v3_export_by_id(api, qa_order)


@return_export.case
def test_57_return_export(api, qa_return):
    return_export.run_return_export(api, qa_return)


@return_import.case
def test_58_return_import(api, qa_return):
    return_import.run_return_import(api, qa_return)


@contract_export.case
def test_59_contract_export(api):
    contract_export.run_contract_export(api)


@contract_import.case
def test_60_contract_import(api, qa_code):
    contract_import.run_contract_import(api, qa_code)


@contract_import_save.case
def test_61_contract_import_save(api, smartup, qa_code):
    contract_import_save.run_contract_import_save(api, smartup, qa_code)


@contract_import_numeric_conflict.case
def test_62_contract_import_numeric_conflict(smartup, qa_code):
    contract_import_numeric_conflict.run_contract_import_numeric_conflict(smartup, qa_code)


@legal_person_export.case
def test_63_legal_person_export(api, api_state):
    legal_person_export.run_legal_person_export(api, api_state)


@legal_person_import.case
def test_64_legal_person_import(api, qa_code):
    legal_person_import.run_legal_person_import(api, qa_code)


@natural_person_export.case
def test_65_natural_person_export(api, api_state):
    natural_person_export.run_natural_person_export(api, api_state)


@natural_person_import.case
def test_66_natural_person_import(api, qa_code):
    natural_person_import.run_natural_person_import(api, qa_code)


@person_group_export.case
def test_67_person_group_export(api, api_state, qa_code):
    person_group_export.run_person_group_export(api, api_state, qa_code)


@person_group_import.case
def test_68_person_group_import(api, qa_code):
    person_group_import.run_person_group_import(api, qa_code)


@person_group_import_update.case
def test_69_person_group_import_update(api, api_state, qa_code):
    person_group_import_update.run_person_group_import_update(api, api_state, qa_code)


@return_reason_export.case
def test_70_return_reason_export(api, qa_code):
    return_reason_export.run_return_reason_export(api, qa_code)


@return_reason_import.case
def test_71_return_reason_import(api, qa_code):
    return_reason_import.run_return_reason_import(api, qa_code)


@robot_export.case
def test_72_robot_export(api, api_state):
    robot_export.run_robot_export(api, api_state)


@robot_export_by_id.case
def test_73_robot_export_by_id(api, api_state):
    robot_export_by_id.run_robot_export_by_id(api, api_state)


@robot_export_by_modified_date.case
def test_74_robot_export_by_modified_date(api, api_state, qa_code):
    robot_export_by_modified_date.run_robot_export_by_modified_date(api, api_state, qa_code)


@robot_import.case
def test_75_robot_import(api, qa_code):
    robot_import.run_robot_import(api, qa_code)


@robot_import_with_room.case
def test_76_robot_import_with_room(api, api_state, qa_code):
    robot_import_with_room.run_robot_import_with_room(api, api_state, qa_code)


@room_export.case
def test_77_room_export(api, api_state):
    room_export.run_room_export(api, api_state)


@room_import.case
def test_78_room_import(api, qa_code):
    room_import.run_room_import(api, qa_code)


@inventory_export.case
def test_79_inventory_export(api, api_state):
    inventory_export.run_inventory_export(api, api_state)


@inventory_import.case
def test_80_inventory_import(api, api_state, qa_code):
    inventory_import.run_inventory_import(api, api_state, qa_code)


@inventory_import_save.case
def test_81_inventory_import_save(api, smartup, qa_code):
    inventory_import_save.run_inventory_import_save(api, smartup, qa_code)


@price_type_export.case
def test_82_price_type_export(api):
    price_type_export.run_price_type_export(api)


@price_type_import.case
def test_83_price_type_import(api, qa_code):
    price_type_import.run_price_type_import(api, qa_code)


@producer_export.case
def test_84_producer_export(api, qa_producer):
    producer_export.run_producer_export(api, qa_producer)


@producer_import.case
def test_85_producer_import(api, qa_producer):
    producer_import.run_producer_import(api, qa_producer)


@product_group_export.case
def test_86_product_group_export(api, qa_code):
    product_group_export.run_product_group_export(api, qa_code)


@product_group_import.case
def test_87_product_group_import(api, qa_code):
    product_group_import.run_product_group_import(api, qa_code)


@product_photo_import.case
def test_88_product_photo_import(api, qa_code):
    product_photo_import.run_product_photo_import(api, qa_code)


@product_photo_import_save.case
def test_89_product_photo_import_save(api, smartup):
    product_photo_import_save.run_product_photo_import_save(api, smartup)


@product_price_export.case
def test_90_product_price_export(api, api_state):
    product_price_export.run_product_price_export(api, api_state)


@product_price_import_unknown_item.case
def test_91_product_price_import_unknown_item(api, smartup, qa_code):
    product_price_import_unknown_item.run_product_price_import_unknown_item(api, smartup, qa_code)


@product_price_import_save.case
def test_92_product_price_import_save(api, smartup):
    product_price_import_save.run_product_price_import_save(api, smartup)


@service_export.case
def test_93_service_export(api, qa_code):
    service_export.run_service_export(api, qa_code)


@service_import.case
def test_94_service_import(api, qa_code):
    service_import.run_service_import(api, qa_code)


@service_import_save.case
def test_95_service_import_save(api, smartup, qa_code):
    service_import_save.run_service_import_save(api, smartup, qa_code)


@displays_export.case
def test_96_displays_export(api):
    displays_export.run_displays_export(api)


@planned_visits_export.case
def test_97_planned_visits_export(api):
    planned_visits_export.run_planned_visits_export(api)


@planograms_export.case
def test_98_planograms_export(api):
    planograms_export.run_planograms_export(api)


@price_tags_export.case
def test_99_price_tags_export(api):
    price_tags_export.run_price_tags_export(api)


@shelf_shares_export.case
def test_100_shelf_shares_export(api):
    shelf_shares_export.run_shelf_shares_export(api)


@visit_aggregated_export.case
def test_101_visit_aggregated_export(api, api_state):
    visit_aggregated_export.run_visit_aggregated_export(api, api_state)


@visit_export.case
def test_102_visit_export(api):
    visit_export.run_visit_export(api)


@balance_export_stock.case
def test_103_balance_export_stock(api, api_state, qa_order):
    balance_export_stock.run_balance_export_stock(api, api_state, qa_order)


@balance_export_date_limit.case
def test_104_balance_export_date_limit(api, api_state):
    balance_export_date_limit.run_balance_export_date_limit(api, api_state)


@balance_export_two_stock.case
def test_105_balance_export_two_stock(api, api_state, qa_order):
    balance_export_two_stock.run_balance_export_two_stock(api, api_state, qa_order)


@balance_export_two_date_limit.case
def test_106_balance_export_two_date_limit(api, api_state):
    balance_export_two_date_limit.run_balance_export_two_date_limit(api, api_state)


@branch_movement_change_status.case
def test_107_branch_movement_change_status(api, qa_transfer):
    branch_movement_change_status.run_branch_movement_change_status(api, qa_transfer)


@branch_movement_export.case
def test_108_branch_movement_export(api, qa_transfer):
    branch_movement_export.run_branch_movement_export(api, qa_transfer)


@branch_movement_import.case
def test_109_branch_movement_import(api, qa_transfer):
    branch_movement_import.run_branch_movement_import(api, qa_transfer)


@extra_cost_export.case
def test_110_extra_cost_export(api, smartup):
    extra_cost_export.run_extra_cost_export(api, smartup)


@extra_cost_import.case
def test_111_extra_cost_import(api, smartup):
    extra_cost_import.run_extra_cost_import(api, smartup)


@input_export.case
def test_112_input_export(api, qa_purchase):
    input_export.run_input_export(api, qa_purchase)


@input_import_partial.case
def test_113_input_import_partial(api, qa_purchase):
    input_import_partial.run_input_import_partial(api, qa_purchase)


@input_import_invalid_status.case
def test_114_input_import_invalid_status(api, qa_purchase):
    input_import_invalid_status.run_input_import_invalid_status(api, qa_purchase)


@inventory_balance_export.case
def test_115_inventory_balance_export(api, qa_order):
    inventory_balance_export.run_inventory_balance_export(api, qa_order)


@marking_disaggregation.case
def test_116_marking_disaggregation(api, qa_code, smartup):
    marking_disaggregation.run_marking_disaggregation(api, qa_code, smartup)


@marking_disaggregation_new_lot.case
def test_117_marking_disaggregation_new_lot(api, smartup, qa_code):
    marking_disaggregation_new_lot.run_marking_disaggregation_new_lot(api, smartup, qa_code)


@movement_export.case
def test_118_movement_export(api, qa_movement):
    movement_export.run_movement_export(api, qa_movement)


@movement_import_zero_quantity.case
def test_119_movement_import_zero_quantity(api, qa_movement):
    movement_import_zero_quantity.run_movement_import_zero_quantity(api, qa_movement)


@movement_import_complete.case
def test_120_movement_import_complete(api, qa_movement):
    movement_import_complete.run_movement_import_complete(api, qa_movement)


@purchase_export.case
def test_121_purchase_export(api, qa_purchase):
    purchase_export.run_purchase_export(api, qa_purchase)


@purchase_import_no_input.case
def test_122_purchase_import_no_input(api, smartup):
    purchase_import_no_input.run_purchase_import_no_input(api, smartup)


@purchase_import_bad_status.case
def test_123_purchase_import_bad_status(api, smartup, qa_code):
    purchase_import_bad_status.run_purchase_import_bad_status(api, smartup, qa_code)


@stocktaking_export.case
def test_124_stocktaking_export(api, smartup):
    stocktaking_export.run_stocktaking_export(api, smartup)


@stocktaking_import_ambiguous_quantity.case
def test_125_stocktaking_import_ambiguous_quantity(api, smartup):
    stocktaking_import_ambiguous_quantity.run_stocktaking_import_ambiguous_quantity(api, smartup)


@stocktaking_import_shortage.case
def test_126_stocktaking_import_shortage(api, smartup):
    stocktaking_import_shortage.run_stocktaking_import_shortage(api, smartup)


@supplier_return_export.case
def test_127_supplier_return_export(api, qa_supplier_return):
    supplier_return_export.run_supplier_return_export(api, qa_supplier_return)


@supplier_return_import.case
def test_128_supplier_return_import(api, qa_supplier_return):
    supplier_return_import.run_supplier_return_import(api, qa_supplier_return)


@warehouse_export.case
def test_129_warehouse_export(api, api_state):
    warehouse_export.run_warehouse_export(api, api_state)


@warehouse_import.case
def test_130_warehouse_import(api, smartup):
    warehouse_import.run_warehouse_import(api, smartup)


@writeoff_export.case
def test_131_writeoff_export(api, smartup):
    writeoff_export.run_writeoff_export(api, smartup)


@writeoff_import.case
def test_132_writeoff_import(api, smartup):
    writeoff_import.run_writeoff_import(api, smartup)
