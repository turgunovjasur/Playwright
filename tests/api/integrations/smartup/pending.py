"""Temporary Smartup Online skips. Set SMARTUP_RETEST_BLOCKED=1 for a targeted retest."""
import os

import pytest


def _pending(reason):
    return pytest.mark.skipif(os.getenv("SMARTUP_RETEST_BLOCKED") != "1", reason=reason)


# Remove each mark and its definition after verifying the fix on Smartup Online.
visit_counts = _pending("trade #7184 · Tashriflar eksporti · AGGREGATED_EXPORT e’lon qilinmagan")
new_person_group = _pending("anor #12410 · Yangi mijoz guruhi · is_required qiymati bo‘sh")
robot_code = _pending("anor #12411 · Shtat eksporti · matnli kod son sifatida o‘qiladi")
missing_order = _pending("anor #12412 · Mavjud bo‘lmagan buyurtma · Gmap:code not found")
contract_external_id = _pending("anor #12413 · Harfli external_id bilan shartnoma importida HTTP 500")

# Only the QA cases blocked by these permissions. Other HTTP 403 responses must still fail.
order_v3_export = _pending("HTTP 403 · «Заказы(v3)» eksportiga ruxsat kerak")
marking_export = _pending("HTTP 403 · Buyurtma markirovka kodlari eksportiga ruxsat kerak")
marking_disaggregation = _pending("HTTP 403 · «Дезагрегация» amaliga ruxsat kerak")
