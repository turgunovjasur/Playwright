"""Inventory resources used in API setup, retry reconciliation and UI readback."""

INVENTORY_TABLE = "anor/mr/product/inventory_list:table"
INVENTORY_VIEW = "anor/mr/product/inventory_view"
SECTOR_PRODUCT_LIST = "anor/mr/sector_product_list"
SECTOR_INVENTORIES = SECTOR_PRODUCT_LIST + ":inventories"


def read_product(api, product_id):
    return api.model(INVENTORY_VIEW, product_id=product_id)
