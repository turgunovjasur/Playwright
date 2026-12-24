"""Order Allure taqdimoti: natija va dalillarni o'zgartirmay tushunarli ko'rsatish.

Faqat positive Order runnerlariga tegishli. API, UI va shared kod o'zgarmaydi.
Raw JSON birinchi tahrirdan oldin alohida zaxiralanadi. Faqat taqdimot maydonlari
va attachment havolalari o'zgaradi; status, vaqt, UUID va biznes qadamlar saqlanadi.
"""
import allure
import argparse
import ast
from functools import lru_cache
from importlib import import_module
from collections import Counter, defaultdict
from copy import deepcopy
from html import escape, unescape
import json
import shutil
import re
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from tests.runners.groups import (
    FLOW_CODES, GROUP_FEATURES, RUNNERS, VERIFICATION_RUNNERS,
    flow_title, legacy_scenario_code, section_title,
)
from tests.runners.helpers.failure_source import failure_locations
from utils.report_safety import safe_payload, safe_text

VERSION = "order-qa-report-v2"
# Keep archived result prefixes alongside the current runner registry.
PREFIX = ("tests.test_orders.runners.", "tests.test_orders.verification.",
          "tests.test_purchases.runners.") + tuple(
    runner.removesuffix(".py").replace("/", ".") + "#"
    for runner in (*RUNNERS.values(), *VERIFICATION_RUNNERS.values())
)
# Retired steps can still occur in saved reports.
_ARCHIVE_SPECS = {}
for _key in (
    ("product_limit", "test_000_catalog"),
    ("service_status", "test_000_catalog"),
    ("exchange_warehouse", "test_000_catalog"),
):
    _ARCHIVE_SPECS[_key] = (
        "Alohida mahsulot tayyorlash",
        "Tayyorlov",
        "Alohida mahsulot tayyorlash: mavjudini tekshirish yoki yetishmagan qismini tayyorlash.",
        "Exact kod bo‘yicha yagona faol mahsulot; ID va nom mos. Mavjud entity qayta yaratilmaydi.",
    )
for _key in (
    ("product_limit", "test_001_prices"),
    ("service_status", "test_001_prices"),
    ("interorg_transfer", "test_001_prices"),
    ("exchange_warehouse", "test_001_prices"),
    ("purchase_receipts", "test_001_prices"),
    ("supplier_return", "test_001_prices"),
    ("supplier_payment", "test_001_prices"),
    ("landed_cost", "test_001_prices"),
    ("purchase_writeoff", "test_001_prices"),
    ("purchase_draft", "test_001_prices"),
):
    _ARCHIVE_SPECS[_key] = (
        "Mahsulot narxini 7 000 so‘m qilib belgilash",
        "Tayyorlov",
        "Mahsulot narxini 7 000 so‘m qilib belgilash: mavjudini tekshirish yoki yetishmagan qismini tayyorlash.",
        "Own mahsulotlarga 7000 so‘mlik saved narx. Boshqa guruh narxi o‘zgarmaydi.",
    )
for _key in (
    ("product_limit", "test_002_stock"),
    ("service_status", "test_002_stock"),
    ("purchase_to_return", "test_002_stock"),
    ("unpaid_return", "test_002_stock"),
    ("exchange_warehouse", "test_002_stock"),
    ("purchase_receipts", "test_002_stock"),
    ("supplier_return", "test_002_stock"),
    ("supplier_payment", "test_002_stock"),
    ("purchase_request", "test_002_stock"),
    ("landed_cost", "test_002_stock"),
    ("purchase_writeoff", "test_002_stock"),
    ("purchase_draft", "test_002_stock"),
):
    _ARCHIVE_SPECS[_key] = (
        "Ombor qoldig‘ini tayyorlash va tekshirish",
        "Tayyorlov",
        "Ombor qoldig‘ini tayyorlash va tekshirish: mavjudini tekshirish yoki yetishmagan qismini tayyorlash.",
        "Own kirimlar posted; UI’dagi fizik qoldiq, rezerv va erkin qoldiq guruh talabiga mos.",
    )


def _walk(value):
    if isinstance(value, dict):
        yield value
        for key in ("steps", "befores", "afters"):
            for child in value.get(key, []):
                yield from _walk(child)


def _read_attachment(directory, attachment):
    name = attachment.get("source", "")
    if not name or Path(name).name != name:
        return None
    try:
        return json.loads((directory / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _metadata(directory, scopes):
    case, phase, preparation = {}, {}, {}
    prep_names = {
        "Возврат narxi — ID va bog'lanishlar": "return_price",
        "Tayyor 10% skidka — ID va bog'lanishlar": "margin",
        "Tayyor 17% skidka — ID va bog'lanishlar": "margin",
    }
    for scope in scopes:
        for node in _walk(scope):
            for attachment in node.get("attachments", []):
                name = attachment.get("name", "")
                if (name in {"Order, klient va to'lov IDlari", "Order fazalari natijasi", "Order biznes setup ma'lumotlari"}
                        or name.startswith(("Payment klient —", "Bonus limiti klienti —",
                                            "Qaytarish klienti —", "Ikki order klienti —", "Chegirmalar klienti —"))
                        or name in {"Majburiy aksiya tayyorlovi", "Umumiy bonus limiti tayyorlovi", "Umumiy bonus limiti zanjiri"}
                        or name in prep_names):
                    data = _read_attachment(directory, attachment)
                    if not isinstance(data, dict):
                        continue
                    if name == "Order, klient va to'lov IDlari": case = data
                    elif name == "Order fazalari natijasi": phase = data
                    elif name in prep_names:
                        # Name belongs to a price/discount, never to a client.
                        preparation = {**data, "preparation_kind": prep_names[name]}
                    else: preparation = data
    return case, phase, preparation


def _text(value):
    if isinstance(value, (dict, list)):
        value = json.dumps(safe_payload(value), ensure_ascii=False, sort_keys=True)
    return escape(safe_text(str(value)), quote=True)


def _table(headers, rows):
    return "<table><thead><tr>" + "".join(f"<th>{_text(h)}</th>" for h in headers) + "</tr></thead><tbody>" + "".join(
        "<tr>" + "".join(f"<td>{_text(v)}</td>" for v in row) + "</tr>" for row in rows
    ) + "</tbody></table>"


def _links(case, preparation):
    server = case.get("server") or preparation.get("url", "")
    parsed = urlsplit(server)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname or parsed.username or parsed.password:
        return []
    base = f"{parsed.scheme}://{parsed.netloc}{parsed.path.rstrip('/')}"
    if base.endswith("/a2"): base = base[:-3]
    links = []
    targets = [("Order", i, "trade/tdeal/order/order_view", "deal_id") for i in case.get("order_ids", [])]
    targets += [("To‘lov", p.get("id"), "trade/tcs/cashin_view", "cashin_id") for p in case.get("payments", [])]
    targets += [("Qaytarish", p.get("id"), "anor/mdeal/return/return_view", "deal_id") for p in case.get("returns", [])]
    client_id = case.get("client", {}).get("person_id") or preparation.get("person_id")
    targets.append(("Klient", client_id, "anor/mr/person/natural_person_view", "person_id"))
    for label, identity, route, key in targets:
        if identity is not None and str(identity).isdigit():
            links.append({"name": f"{label} №{identity}", "url": f"{base}/a2/{route}?{urlencode({key: str(identity)})}", "type": "link"})
    return links


def _description(result, spec, case, phase, preparation, api_count):
    title, kind, purpose, expected = spec
    status = result.get("status", "unknown")
    status_name = {"passed": "PASS — test o‘tdi", "failed": "FAIL — tekshiruvdan o‘tmadi",
                   "broken": "ERROR — test yakunlanmadi", "skipped": "BAJARILMADI"}.get(status, status)
    blocks = [f'<!-- {VERSION} -->', f"<h3>{_text(status_name)}</h3>",
              f"<p><b>Turi:</b> {_text(kind)}. <b>Maqsad:</b> {_text(purpose)}</p>"]
    if status == "skipped" and phase.get("planned_skip"):
        reason = phase["phases"]["setup"]["message"]
        blocks.append(f"<p><b>Vaqtincha o‘tkazib yuborildi.</b> {_text(reason)}</p>")
    elif status in {"failed", "broken", "skipped"}:
        failed = next((s for s in result.get("steps", []) if s.get("status") in {"failed", "broken"}), None)
        failed_phase = next(((name, data) for name, data in phase.get("phases", {}).items()
                             if data.get("outcome") in {"failed", "skipped"}), None)
        if phase.get("blocked_by"):
            blocks.append(f"<p><b>Sabab:</b> bloklagan tayyorlov yoki test: {_text(phase['blocked_by'])}.</p>")
        elif failed_phase or failed:
            stage = failed.get("name") if failed else {"setup": "Testga tayyorlanish", "teardown": "Dalillarni saqlash / testni yakunlash"}.get(failed_phase[0], "Test bajarilishi")
            blocks.append(f"<p><b>To‘xtagan bosqich:</b> {_text(stage)}.</p>")
        message = (failed_phase[1].get("message", "") if failed_phase else "") or result.get("statusDetails", {}).get("message", "")
        blocks.append(f"<p><b>Kuzatilgan xabar:</b> {_text(message[:1200] or 'Batafsil sabab texnik dalillarda ko‘rsatilgan.')}</p>")
        blocks.append("<p>Muammo mahsulotda yoki testda ekanligi tekshirilishi kerak. Keyingi bajarilmagan qadamlar PASS hisoblanmaydi; screenshot va trace ilovalarda.</p>")
    blocks += ["<h3>Kutiladigan biznes natija</h3>", f"<p>{_text(expected)}</p>"]
    rows = []
    for label, value in (("Server", case.get("server") or preparation.get("url")),
                         ("Filial ID", case.get("filial_id") or preparation.get("filial_id")),
                         ("Klient", case.get("client", {}).get("name") or (preparation.get("name") if not preparation.get("preparation_kind") else None))):
        if value: rows.append((label, value))
    for key, label in (("product", "Sotuv mahsuloti"), ("bonus_product", "Bonus mahsuloti"), ("room", "Xona"), ("price_type", "Narx turi")):
        data = case.get("fixtures", {}).get(key, {})
        if data: rows.append((label, f"{data.get('name', '')} (ID {data.get('id', '')})"))
    if case.get("fixtures", {}).get("staff_name"): rows.append(("Shtat", case["fixtures"]["staff_name"]))
    if case.get("fixtures", {}).get("warehouse_id"): rows.append(("Ombor ID", case["fixtures"]["warehouse_id"]))
    if preparation.get("product_name"): rows.append(("Sotuv mahsuloti", preparation["product_name"]))
    if preparation.get("bonus_product_name"): rows.append(("Bonus mahsuloti", preparation["bonus_product_name"]))
    if preparation.get("preparation_kind") in {"return_price", "margin"}:
        caption = "Qaytarish narx turi" if preparation["preparation_kind"] == "return_price" else "Tayyor chegirma"
        rows.append((caption, preparation.get("name", "")))
        for key, label in (("id", "ID"), ("room_id", "Ish zonasi ID"),
                           ("percent", "Chegirma foizi"), ("stage", "Oxirgi qayd etilgan bosqich")):
            if preparation.get(key) is not None:
                rows.append((label, preparation[key]))
        state = preparation.get("status")
        if state:
            rows.append(("Tayyorlov natijasi", {"passed": "Tekshirildi", "failed": "Yakunlanmadi", "process": "Jarayonda"}.get(state, state)))
    if rows: blocks += ["<h3>Test ma’lumotlari</h3>", _table(["Maydon", "Qiymat"], rows)]
    observations = case.get("observations", [])
    if observations:
        blocks += ["<h3>Kutilgan va amaldagi qiymatlar</h3>", _table(
            ["Tekshiruv", "Kutilgan", "Amaldagi", "Natija"],
            [(r.get("label"), r.get("expected"), r.get("actual"), str(r.get("status", "")).upper()) for r in observations])]
    elif kind == "Biznes testi":
        blocks.append("<p><b>Ushbu natijada:</b> amaldagi qiymatlar jadvali mavjud emas (oldingi format yoki bosqich bajarilmagan). Quyida original qadam natijalari va saqlangan yozuvlar ko‘rsatilgan; qiymatlar PASS belgisidan taxmin qilib to‘ldirilmagan.</p>")
    if case.get("allocations"):
        blocks += ["<h3>Qarzga ajratish dalillari</h3>", _table(["Order ID", "Ajratilgan summa", "Qayd etilgan natija"],
            [(a.get("order_id"), a.get("amount"), "Order qarzi va klient balansi bilan tasdiqlangan" if a.get("state") == "verified_by_order_debt_and_balance" else "Boshlangan; yakuniy tasdiq yo‘q") for a in case["allocations"]])]
    steps = [(s.get("name"), {"passed":"PASS", "failed":"FAIL", "broken":"ERROR", "skipped":"BAJARILMADI"}.get(s.get("status"), "TUGALLANMAGAN")) for s in result.get("steps", [])]
    if steps: blocks += ["<h3>Bajarilgan biznes qadamlar</h3>", _table(["Qadam", "Natija"], steps)]
    if api_count:
        blocks.append(f"<p><b>API dalillari:</b> {api_count} ta chaqiruv bitta «API so‘rovlar jurnali» ilovasida. HTTP 200 biznes natijasi to‘g‘riligini o‘zi isbotlamaydi.</p>")
    blocks.append("<p><b>Qamrov:</b> ushbu case va yuqoridagi tekshiruvlar. Tayyorlov testi biznes testi soniga qo‘shib talqin qilinmaydi. Yaratilgan test yozuvlari saqlanadi.</p>")
    return "\n".join(blocks)


def _markdown(html):
    """Allure native Markdown uchun jadval va izohlarni tayyorlash."""
    def table(match):
        rows = []
        for row in re.findall(r"<tr>(.*?)</tr>", match[0], re.S):
            cells = re.findall(r"<t[hd]>(.*?)</t[hd]>", row, re.S)
            rows.append("| " + " | ".join(c.replace("|", r"\|").replace("\n", " ") for c in cells) + " |")
        if rows:
            columns = len(re.findall(r"<th>", match[0]))
            rows.insert(1, "| " + " | ".join(["---"] * columns) + " |")
        return "\n\n" + "\n".join(rows) + "\n\n"
    html = re.sub(r"<table>.*?</table>", table, html, flags=re.S)
    html = re.sub(r"<h3>(.*?)</h3>", r"\n\n### \1\n\n", html)
    html = html.replace("<b>", "**").replace("</b>", "**")
    html = html.replace("<p>", "\n\n").replace("</p>", "\n\n")
    return html.strip()


def _backup_write(path, data, backup):
    backup.mkdir(parents=True, exist_ok=True)
    target = backup / path.name
    if not target.exists(): target.write_bytes(path.read_bytes())
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def prepare_presentation(source, target, *, started_at_ms=None):
    """Faqat shu run Order natijalarini va ularga bog‘langan ilovalarni nusxalash."""
    source, target = Path(source).resolve(), Path(target).resolve()
    if source == target:
        raise ValueError("Allure taqdimot nusxasi asl natijalardan alohida bo‘lishi kerak")
    target.mkdir(parents=True, exist_ok=True)
    selected = []
    for path in source.glob("*-result.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not data.get("fullName", "").startswith(PREFIX): continue
        if started_at_ms is not None and data.get("start", 0) < started_at_ms: continue
        selected.append((path, data))
    context = None
    if target.name != "allure-results":
        # Retain every attempt. A blocked retry must not hide the original FAIL.
        context = _run_context(source, (data for _, data in selected))
    identities = {data["uuid"] for _, data in selected}
    for path in source.glob("*-container.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        if identities.intersection(data.get("children", [])):
            data["children"] = [child for child in data["children"] if child in identities]
            selected.append((path, data))
    copied_attachments = set()
    for path, data in selected:
        (target / path.name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for node in _walk(data):
            for attachment in node.get("attachments", []):
                name = attachment.get("source", "")
                if name and Path(name).name == name and (source / name).is_file():
                    if not (target / name).exists():
                        copied_attachments.add(name)
                    shutil.copy2(source / name, target / name)
    for name in ("environment.properties", "executor.json", "categories.json"):
        if (source / name).is_file(): shutil.copy2(source / name, target / name)
    # The standalone runner first snapshots raw attempts, then builds its combined report.
    if target.name != "allure-results":
        from tests.test_orders.helpers.run_overview import reconcile_results
        reconcile_results(target, target.parent)
        # Refresh statuses after ledger reconciliation, retaining both attempts.
        reconciled = [json.loads(p.read_text(encoding="utf-8")) for p in target.glob("*-result.json")]
        current_attempts, current_impact = _run_context(target, reconciled)
        attempts, impact = context
        for name, states in current_attempts.items():
            attempts[name].update(states)
        impact.update(current_impact)
        enrich_results(target, context=(attempts, impact))
        # Prune only files newly copied by this call and no longer referenced.
        # Raw sources, existing target files, and generated summary files stay intact.
        referenced = set()
        for pattern in ("*-result.json", "*-container.json"):
            for path in target.glob(pattern):
                for node in _walk(json.loads(path.read_text(encoding="utf-8"))):
                    referenced.update(a.get("source") for a in node.get("attachments", []))
        for name in copied_attachments - referenced:
            (target / name).unlink(missing_ok=True)
    return target


STATUS_NAMES = {"passed": "o‘tdi", "failed": "yiqildi", "broken": "xato bilan to‘xtadi", "skipped": "bajarilmadi", "interrupted": "to‘xtatildi", "not_run": "boshlanmadi"}
TECHNICAL_STEP = "Texnik tafsilotlar"
DEPENDENCY_LABEL = "Bog‘liq test"


def order_dependency_labels(group, names):
    """Capture direct prerequisites using the same titles as their runner tests."""
    values = [order_report_title(group, name) for name in names]
    return [{"name": DEPENDENCY_LABEL, "value": value}
            for value in (values or ["Boshqa testga bog‘liq emas"])]


def _dependency_summary(result):
    values = [label["value"] for label in result.get("labels", [])
              if label.get("name") == DEPENDENCY_LABEL]
    return "\n".join(sorted(values)) if values else "Bu run uchun dependency ma’lumoti qayd etilmagan."


def _recorded_steps(result, related):
    """Render only recorded Allure steps, preserving phase and nested order."""
    rows = []

    def visit(steps, phase, prefix=""):
        for index, step in enumerate(steps, 1):
            if step.get("name") == TECHNICAL_STEP:
                continue
            number = f"{prefix}{index}"
            start, stop = step.get("start"), step.get("stop")
            duration = (f"{(stop - start) / 1000:.3f} s"
                        if isinstance(start, (int, float)) and isinstance(stop, (int, float))
                        and stop >= start else "Qayd etilmagan")
            status = {"passed": "PASS", "failed": "FAIL", "broken": "ERROR",
                      "skipped": "BAJARILMADI"}.get(step.get("status"), "TUGALLANMAGAN")
            rows.append((phase, number, step.get("name", "Nomsiz qadam"), status, duration))
            visit(step.get("steps", []), phase, number + ".")

    def fixture_steps(key):
        stages = [stage for container in related.values() for stage in container.get(key, [])]
        # Unknown starts follow timed entries; never invent their chronology.
        return sorted(stages, key=lambda stage: (
            not isinstance(stage.get("start"), (int, float)),
            stage["start"] if isinstance(stage.get("start"), (int, float)) else 0,
        ))

    visit(fixture_steps("befores"), "Setup")
    visit(result.get("steps", []), "Test")
    visit(fixture_steps("afters"), "Teardown")
    return rows


def _identity(full_name):
    module, _, test = full_name.partition("#")
    group = next((g for g in GROUP_FEATURES if module.endswith(f"test_{g}_runner")), None)
    return group, test



def order_report_section(kind):
    if kind == "Tayyorlov":
        return "Setup"
    if kind == "Mexanizm tekshiruvi":
        return "Mexanizm tekshiruvi"
    return "Biznes flow"


@lru_cache(maxsize=None)
def group_test_numbers(group):
    """Number tests in runner source order without importing or executing them."""
    relative = RUNNERS[group] if group in RUNNERS else VERIFICATION_RUNNERS[group]
    runner = Path(__file__).resolve().parents[3] / relative
    functions = (
        node.name for node in ast.parse(runner.read_text(encoding="utf-8")).body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name.startswith("test_")
    )
    return {name: number for number, name in enumerate(functions, 1)}


def order_report_title(group, test, *, rerun=False, title=None):
    if title is None:
        title = case_spec(group, test)[0]
    title = re.sub(r" · [A-Z][A-Z0-9-]*-[0-9]+[A-Z]?$", "", title)
    scenario = FLOW_CODES[group]
    number = group_test_numbers(group).get(test)
    if number is None:
        return title
    if group in {"auto_offset", "prepayment_first"} and test == "test_002_stock":
        title = "Ombor qoldig‘ini tekshirish (2 dona mahsulot)"
    retry = " ↻" if rerun else ""
    return f"{scenario}-T{number:02d} · {title}{retry}"


def scenario_tags(group, test):
    scenario_groups = {
        "interorg_transfer": ("S13 Tashkilotlararo ko‘chirish", "G2 Qabul" if test in {"test_01_receiver", "test_04_receive"} else "G1 Jo‘natish"),
        "purchase_to_return": ("S9 Mijoz qaytarishi", "G1 To‘langan sotuvdan qaytarish"),
        "unpaid_return": ("S9 Mijoz qaytarishi", "G2 Qarzi ochiq sotuvdan qaytarish"),
        "stock_transfer": ("S11 Boshqa ombordan sotuv", "G2 Sotuv omboridan sotish" if test == "test_04_sell" else "G1 Sotuv omboriga kirim"),
        "stocktaking": ("S12 Inventarizatsiya va hisobdan chiqarish", "G1 Qoldiqni sanash"),
        "payments": ("S8 Mijoz to‘lovi", "G1 Qisman va to‘liq to‘lov"),
        "multi_payments": ("S8 Mijoz to‘lovi", "G2 To‘lovni ikkita buyurtmaga ajratish"),
        "prepayment_first": ("S8 Mijoz to‘lovi", "G3 Oldindan to‘lov"),
        "supplier_return": ("S10 Yetkazib beruvchi bilan hisob-kitob", "G1 Yetkazib beruvchiga qaytarish"),
        "supplier_payment": ("S10 Yetkazib beruvchi bilan hisob-kitob", "G2 Yetkazib beruvchiga to‘lash"),
        "purchase_writeoff": ("S12 Inventarizatsiya va hisobdan chiqarish", "G2 Hisobdan chiqarish"),
        "delivery_address": ("S5 Buyurtma olish", "G1 Bevosita buyurtma"),
        "order_request": ("S5 Buyurtma olish", "G2 Arizadan buyurtma"),
        "landed_cost": ("S4 Qo‘shimcha xarajat va tannarx", "G1 Kirim tannarxi"),
        "purchase_draft": ("S4 Qo‘shimcha xarajat va tannarx", "G2 Qoralama xarid"),
        "excel_import_promotion": ("S6 Aksiya, chegirma va limit", "G1 Aksiya va bonus"),
        "manual_discounts": ("S6 Aksiya, chegirma va limit", "G2 Chegirmali buyurtma"),
        "product_limit": ("S6 Aksiya, chegirma va limit", "G3 Limit ichida sotuv"),
        "statuses": ("S7 Rezerv va jo‘natish", "G1 Bitta ombor"),
        "two_warehouses": ("S7 Rezerv va jo‘natish", "G2 Ikki ombor"),
    }
    if group == "purchase_request":
        scenario = "S3 Xarid so‘rovidan sotuvgacha"
        sale = test in {"test_001_prices", "test_00_prepare_client", "test_03_sell_received_lot"}
        subgroup = "G2 Partiyadan sotuv" if sale else "G1 So‘rovdan kirimgacha"
    elif group == "purchase_receipts":
        scenario = "S2 Xarid va kirim"
        subgroup = {"test_02_automatic_receipt": "G1 Avtomatik kirim",
                    "test_03_partial_receipts": "G2 Qisman kirim"}.get(test, "G1–G2 Umumiy tayyorlov")
    elif group in scenario_groups:
        scenario, subgroup = scenario_groups[group]
    else:
        return ()
    return scenario, subgroup


def order_hierarchy(group, kind):
    section = order_report_section(kind) if kind else "Test"
    if group in FLOW_CODES:
        category = section_title(group)
        scenario = flow_title(group)
        section = f"{FLOW_CODES[group]} · {section}"
    else:
        category, scenario = "Modul", "Order"
    return {"epic": category, "feature": scenario, "story": section,
            "parentSuite": category, "suite": scenario, "subSuite": section}


def order_result_labels(result, group, test, kind):
    hierarchy = order_hierarchy(group, kind)
    labels = [label for label in result.get("labels", []) if label["name"] not in hierarchy]
    labels = [{**label, "value": current_case_title(group, label["value"])}
              if label["name"] == DEPENDENCY_LABEL else label for label in labels]
    existing_tags = {label["value"] for label in labels if label["name"] == "tag"}
    labels.extend({"name": "tag", "value": tag} for tag in case_tags(group, test)
                  if tag not in existing_tags)
    labels.extend({"name": key, "value": value} for key, value in hierarchy.items())
    return labels


def current_case_title(group, title):
    legacy = legacy_scenario_code(group)
    if title.startswith(legacy + "-T"):
        return FLOW_CODES[group] + title[len(legacy):]
    return title


def case_tags(group, test):
    return (legacy_scenario_code(group), *scenario_tags(group, test))


def case_spec(group, test):
    """Read the same runner declaration during pytest and standalone report generation."""
    path = RUNNERS.get(group) or VERIFICATION_RUNNERS.get(group)
    if path and test in group_test_numbers(group):
        runner = import_module(path.removesuffix(".py").replace("/", "."))
        return getattr(getattr(runner, test, None), "order_case_spec", None)
    return _ARCHIVE_SPECS.get((group, test))


def order_report_case(title, *, kind, purpose, expected):
    """Declare one case at its test, for both execution ordering and reporting."""
    if kind not in {"Tayyorlov", "Biznes testi", "Mexanizm tekshiruvi"}:
        raise ValueError(f"Noma’lum test turi: {kind}")

    def decorate(function):
        group, test = _identity(f"{function.__module__}#{function.__name__}")
        function.order_case_spec = (title, kind, purpose, expected)
        allure.title(order_report_title(group, test, title=title))(function)
        for label, name in order_hierarchy(group, kind).items():
            allure.label(label, name)(function)
        allure.tag(*case_tags(group, test))(function)
        declaration = next((mark for mark in getattr(function, "pytestmark", [])
                            if mark.name == "order_requires"), None)
        if declaration is not None:
            for label in order_dependency_labels(group, declaration.args):
                allure.label(label["name"], label["value"])(function)
        return function

    return decorate


catalog_setup_case = order_report_case(
    "Alohida mahsulot tayyorlash", kind="Tayyorlov",
    purpose="Alohida mahsulot tayyorlash: mavjudini tekshirish yoki yetishmagan qismini tayyorlash.",
    expected="Exact kod bo‘yicha yagona faol mahsulot; ID va nom mos. Mavjud entity qayta yaratilmaydi.",
)

price_setup_case = order_report_case(
    "Mahsulot narxini 7 000 so‘m qilib belgilash", kind="Tayyorlov",
    purpose="Mahsulot narxini 7 000 so‘m qilib belgilash: mavjudini tekshirish yoki yetishmagan qismini tayyorlash.",
    expected="Own mahsulotlarga 7000 so‘mlik saved narx. Boshqa guruh narxi o‘zgarmaydi.",
)

stock_setup_case = order_report_case(
    "Ombor qoldig‘ini tayyorlash va tekshirish", kind="Tayyorlov",
    purpose="Ombor qoldig‘ini tayyorlash va tekshirish: mavjudini tekshirish yoki yetishmagan qismini tayyorlash.",
    expected="Own kirimlar posted; UI’dagi fizik qoldiq, rezerv va erkin qoldiq guruh talabiga mos.",
)


def _attempt_number(result):
    value = next((str(p.get("value", "")) for p in result.get("parameters", [])
                  if p.get("name") == "Urinish"), "")
    return 2 if value.strip("'\" ").startswith("2") else 1


def _phase_evidence(directory, result):
    attachment = next((a for a in result.get("attachments", [])
                       if a.get("name") == "Order fazalari natijasi"), {})
    return _read_attachment(directory, attachment) or {}


def _run_context(directory, results):
    attempts, impact = defaultdict(dict), defaultdict(Counter)
    for result in results:
        name = result.get("fullName", "")
        number = _attempt_number(result)
        phase = _phase_evidence(directory, result)
        state = phase.get("status") or result.get("status")
        attempts[name][number] = STATUS_NAMES.get(state, "noma’lum")
        if result.get("status") != "skipped":
            continue
        phase = _phase_evidence(directory, result)
        kind = (case_spec(*_identity(name)) or (None, "Test"))[1]
        for root in set(phase.get("blocked_by", "").split("; ")):
            if "::" in root:
                impact[(root, number)][kind] += 1
    return attempts, impact


def _readable_blocker(root):
    if "::" in root:
        module, test = root.split("::", 1)
        group, test = _identity(module.removesuffix(".py").replace("/", ".") + "#" + test)
        if case_spec(group, test):
            return order_report_title(group, test)
    return safe_text(root)[:240]


def _actual(result, case, phase):
    status = result.get("status")
    blocked_by = phase.get("blocked_by", "")
    if status == "skipped" and blocked_by:
        return "Bajarishga to‘sqinlik qilgan qadam: " + ", ".join(
            _readable_blocker(root) for root in blocked_by.split("; "))
    failed = status in {"failed", "broken"}
    observations = case.get("observations", [])
    if failed:
        observations = [row for row in observations if row.get("status") == "failed"]
    if observations:
        return " · ".join(f"{r.get('label')}: {r.get('actual')}" for r in observations[-3:])
    message = result.get("statusDetails", {}).get("message", "")
    if "TypeError:" in message and ("required positional argument" in message or "unexpected keyword argument" in message):
        if _identity(result["fullName"]) == ("mandatory", "test_00_prepare_prices") and "run_prepare_prices()" in message and "'group'" in message:
            return "Avtotest narx tayyorlash funksiyasini noto‘g‘ri chaqirdi. Ikkita narx turini yaratish boshlanmadi."
        return "Avtotest funksiyani unga mos kelmaydigan parametr bilan chaqirdi."
    if status == "passed":
        return "Test barcha tekshiruvlardan o‘tdi."
    lines = safe_text(message).strip().splitlines()
    stage = next((step.get("name") for step in result.get("steps", [])
                  if step.get("status") in {"broken", "failed"}), None)
    return " ".join(part for part in ((stage + ".") if stage else "", lines[0][:320] if lines else
                    STATUS_NAMES.get(status, "Natija noma’lum")) if part)


def _failed_step(scope):
    """Keep the enclosing business action together with its failed inner step."""
    for step in scope.get("steps", []):
        if step.get("status") in {"broken", "failed"}:
            return " → ".join(filter(None, (step.get("name"), _failed_step(step))))
    return ""


def _qa_summary(result, spec, case, phase, attempts, impact, preparation, related):
    name = result["fullName"]
    status = phase.get("status") if phase.get("status") in {"interrupted", "not_run"} else result.get("status")
    failed = status in {"failed", "broken", "interrupted"}
    observations = case.get("observations", [])
    failures = [row for row in observations if row.get("status") == "failed"] if failed else []
    expected = " · ".join(f"{row.get('label')}: {row.get('expected')}" for row in failures) if failures else spec[3]
    actual = "Test bajarilishi to‘xtatildi; yakuniy muvaffaqiyat tasdiqlanmagan." if status == "interrupted" else _actual(result, case, phase)
    if status == "not_run":
        actual = "Ushbu test boshlanmagan; amaldagi natija yo‘q."
    phases = phase.get("phases", {})
    failed_phase = next((key for key in ("setup", "call", "teardown")
                         if phases.get(key, {}).get("outcome") == "failed"), None)
    phase_data = phases.get(failed_phase, {})
    lines = [("Holat", STATUS_NAMES.get(status, "noma’lum"))]
    if failed:
        scope = result
        if failed_phase in {"setup", "teardown"}:
            fixture_key = "befores" if failed_phase == "setup" else "afters"
            scope = {"steps": [step for fixture in related.values() for step in fixture.get(fixture_key, [])
                               if step.get("status") in {"broken", "failed"}]}
        stage = _failed_step(scope) or {"setup": "Tayyorlanish", "teardown": "Yakunlash"}.get(failed_phase)
        lines.append(("Xato qayd etilgan qadam", stage or (failures[-1]["label"] if failures else spec[0])))
        if not failures and status != "interrupted":
            message = safe_text(phase_data.get("message") or result.get("statusDetails", {}).get("message", ""))
            wanted = re.search(r"(?im)^\s*(?:Expected(?: (?:value|string))?[ \t]*:[ \t]*|(?:AssertionError:[ \t]*)?Locator expected to )([^\n]+)", message)
            observed = re.search(r"(?im)^\s*(?:Actual|Received)(?: (?:value|string))?[ \t]*:[ \t]*([^\n]+)", message)
            if wanted:
                expected = wanted[1].strip()
                value_match = re.fullmatch(r"have (?:value|text) (.+)", expected, re.I)
                if value_match:
                    expected = value_match[1]
            if observed:
                actual = observed[1].strip()
                if actual == "None" and "element(s) not found" in message:
                    actual = "Element topilmadi"
            elif message.strip():
                actual = message.strip().splitlines()[0][:500]
    lines.extend([("Kutilgan", expected), ("Amalda", actual)])
    if failed:
        locations, source_links = failure_locations(result, phase_data)
        lines.extend(locations)
        links = result.setdefault("links", [])
        links.extend(link for link in source_links if link not in links)
    lines.extend([("Turi", spec[1]), ("Nima tekshiriladi", spec[2])])
    lines.append(("Bevosita bog‘liq testlar", _dependency_summary(result)))
    if phase.get("blocked_by"):
        lines.append(("Testni bloklagan sabab / test", phase["blocked_by"]))
    lines.append(("Allure qadamlari", "Execution bo‘limida; to‘liq ro‘yxat «Allure qadamlari» ilovasida. Faqat qayd etilgan qadamlar ko‘rsatiladi."))
    timing = []
    for key, label in (("setup", "Tayyorlanish"), ("call", "Test bajarilishi"), ("teardown", "Yakunlash")):
        duration = phases.get(key, {}).get("duration_seconds")
        if isinstance(duration, (int, float)):
            timing.append(f"{label}: {duration:.2f} s")
    if timing:
        lines.append(("Vaqt", " · ".join(timing)))
    identities = []
    for label, values in (("Order", case.get("order_ids", [])),
                          ("To‘lov", [row.get("id") for row in case.get("payments", [])]),
                          ("Qaytarish", [row.get("id") for row in case.get("returns", [])]),
                          ("Klient", [case.get("client", {}).get("person_id") or preparation.get("person_id")])):
        values = [str(value) for value in values if value is not None and str(value).isdigit()]
        if values:
            identities.append(f"{label}: {', '.join(values)}")
    for key, label in (("product", "Mahsulot"), ("bonus_product", "Bonus mahsuloti"), ("room", "Xona"), ("price_type", "Narx turi")):
        identity = case.get("fixtures", {}).get(key, {}).get("id")
        if identity is not None:
            identities.append(f"{label}: {identity}")
    if preparation.get("preparation_kind") and preparation.get("id") is not None:
        identities.append(f"Tayyorlov yozuvi: {preparation['id']}")
    if identities:
        lines.append(("Test yozuvlari IDlari", " · ".join(identities)))
    if failed:
        if phases.get("call", {}).get("outcome") == "passed":
            remaining = "Asosiy test qismi o‘tgan; yakunlash to‘liq muvaffaqiyatli tugamagan."
        elif failed_phase == "setup":
            remaining = "Tayyorlanish tugamagan; asosiy test qismi boshlanmagan."
        else:
            remaining = "Faqat qayd etilgan qadamlar baholanadi; keyingi qadamlarning bajarilishi tasdiqlanmagan."
        lines.append(("Bajarilmagan qamrov", remaining))
    attempt_states = attempts.get(name, {})
    if attempt_states:
        lines.append(("Urinishlar", " · ".join(
            ("Birinchi urinish" if num == 1 else "Qayta urinish") + " — " + state
            for num, state in sorted(attempt_states.items()))))
    counts = impact.get((phase.get("nodeid"), _attempt_number(result)), {})
    if counts:
        counts_text = ", ".join(f"{count} ta {kind.lower()}" for kind, count in counts.items())
        lines.append(("Shu urinishda bajarilmagan", counts_text))
    if observations:
        lines.append(("Barcha tekshirilgan qiymatlar", f"{len(observations)} ta tekshiruvning kutilgan/amaldagi qiymatlari «Texnik tafsilotlar → Qadamlar va tekshiruv dalillari» ichida."))
    return "\n\n".join(f"**{label}** — {_text(value)}" for label, value in lines)


def _technical_details(directory, result, summary, related, *, keep_failure_evidence):
    # Failure screenshot/trace stay directly accessible; logs remain collapsed.
    sources, attachments, evidence = set(), [], []
    for scope in [result, *related.values()]:
        for node in _walk(scope):
            for attachment in node.get("attachments", []):
                source = attachment.get("source")
                if source and source not in sources:
                    kind = attachment.get("type", "")
                    is_visual = kind.startswith(("image/", "video/")) or (kind == "application/zip" and "trace" in attachment.get("name", "").lower())
                    is_reference = attachment.get("name") == "trace-reference"
                    if is_visual:
                        if keep_failure_evidence:
                            evidence.append(attachment)
                    elif not is_reference or keep_failure_evidence:
                        attachments.append(attachment)
                    sources.add(source)
            node.pop("attachments", None)
    filename = result["uuid"] + "-details.txt"
    trace = result.get("statusDetails", {}).pop("trace", "")
    (directory / filename).write_text(summary + ("\n\n" + safe_text(trace) if trace else ""), encoding="utf-8")
    attachments.insert(0, {"name": "Qadamlar va tekshiruv dalillari", "source": filename, "type": "text/plain"})
    if evidence:
        result["attachments"] = evidence
    result.setdefault("steps", []).append({"name": TECHNICAL_STEP, "attachments": attachments})


def enrich_results(directory, *, started_at_ms=None, context=None):
    """Tugagan Order natijalarini taqdimot uchun boyitish; idempotent, test run emas."""
    directory = Path(directory).resolve()
    containers = {}
    for path in directory.glob("*-container.json"):
        containers[path] = json.loads(path.read_text(encoding="utf-8"))
    backup = directory.parent / f".{directory.name}-order-originals"
    changed, api_total = 0, 0
    originals = {p: json.loads(p.read_text(encoding="utf-8")) for p in directory.glob("*-result.json")}
    originals = {p: r for p, r in originals.items() if r.get("fullName", "").startswith(PREFIX)
                 and (started_at_ms is None or r.get("start", 0) >= started_at_ms)}
    attempts, impact = context or _run_context(directory, originals.values())
    for path, original in originals.items():
        group, test = _identity(original["fullName"])
        spec = case_spec(group, test)
        if spec is None:
            continue
        labels = order_result_labels(original, group, test, spec[1])
        if any(step.get("name") == TECHNICAL_STEP for step in original.get("steps", [])):
            title = current_case_title(group, original["name"])
            if original.get("labels") != labels or original["name"] != title:
                _backup_write(path, {**original, "name": title, "labels": labels}, backup)
                changed += 1
            continue
        result = deepcopy(original)
        result["labels"] = labels
        related = {p: c for p, c in containers.items() if result["uuid"] in c.get("children", [])}
        scopes = [result, *related.values()]
        case, phase, preparation = _metadata(directory, scopes)
        phase = _phase_evidence(directory, result) or phase
        journal = []
        for scope in scopes:
            for node in _walk(scope):
                for a in node.get("attachments", []):
                    if a.get("name") == "API response" or a.get("name", "").startswith("API request / response · "):
                        data = _read_attachment(directory, a)
                        if isinstance(data, dict):
                            journal.append({"step": safe_text(node.get("name", "Tayyorlov")),
                                            **{k: safe_payload(data.get(k)) for k in ("method", "endpoint", "status")}})
        # API ilovalari faqat o‘qilganidan so‘ng taqdimotdan olinadi; diskdagi dalil qoladi.
        for scope_path, scope in [(path, result), *related.items()]:
            edited = False
            for node in _walk(scope):
                details = node.get("statusDetails", {})
                for key in ("message", "trace"):
                    if key in details:
                        safe = safe_text(details[key])
                        if safe != details[key]:
                            details[key] = safe
                            edited = True
                attachments = node.get("attachments", [])
                kept = [a for a in attachments if a.get("name") != "API response" or not isinstance(_read_attachment(directory, a), dict)]
                if kept != attachments:
                    node["attachments"] = kept
                    edited = True
            if edited and scope_path != path: _backup_write(scope_path, scope, backup)
        if journal:
            filename = f"{result['uuid']}-order-api-journal.json"
            (directory / filename).write_text(json.dumps(journal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            result.setdefault("attachments", []).insert(0, {"name": f"API so‘rovlar jurnali ({len(journal)} ta)", "source": filename, "type": "application/json"})
        # Runtime retains original traces only for failures or interrupted execution.
        keep_failure_evidence = result.get("status") in {"failed", "broken"} or phase.get("status") == "interrupted"
        for scope in scopes if keep_failure_evidence else []:
            for node in _walk(scope):
                for attachment in list(node.get("attachments", [])):
                    if attachment.get("name") != "trace-reference": continue
                    reference = _read_attachment(directory, attachment)
                    if not isinstance(reference, dict): continue
                    root = Path(__file__).resolve().parents[3]
                    trace = (root / reference.get("path", "")).resolve()
                    if not trace.is_relative_to(root / "test-results/runs") or trace.suffix != ".zip" or not trace.is_file(): continue
                    filename = f"{result['uuid']}-order-trace.zip"
                    if not (directory / filename).exists(): shutil.copy2(trace, directory / filename)
                    attachments = result.setdefault("attachments", [])
                    if not any(a.get("source") == filename for a in attachments):
                        attachments.append({"name": "Playwright trace — UI qadamlar dalili", "source": filename, "type": "application/zip"})
        rerun = _attempt_number(result) == 2 and "call" in phase.get("phases", {})
        result["name"] = order_report_title(group, test, rerun=rerun)
        result.pop("descriptionHtml", None)
        detail = _markdown(_description(result, spec, case, phase, preparation, len(journal)))
        result["description"] = _qa_summary(result, spec, case, phase, attempts, impact, preparation, related)
        recorded_steps = _recorded_steps(result, related)
        # Containers may be shared by several attempts: keep their evidence available
        # until every test has collected its own technical details.
        _technical_details(directory, result, detail, deepcopy(related), keep_failure_evidence=keep_failure_evidence)
        steps_file = f"{result['uuid']}-allure-steps.txt"
        steps_text = "\n".join(
            f"{stage} {number} | {status} | {duration} | {safe_text(str(name))}"
            for stage, number, name, status, duration in recorded_steps
        ) or "Bu test uchun bajarilgan Allure qadamlari qayd etilmagan."
        (directory / steps_file).write_text(
            "Qayd etilgan Allure qadamlari\nIchki qadam vaqti ota qadam vaqtiga kiradi.\n"
            "Umumiy fixture bir nechta testga tegishli bo‘lishi mumkin; bu qayta bajarilganini anglatmaydi.\n"
            "Boshlanish vaqti yo‘q fixturelar faza oxirida; ularning vaqt bo‘yicha tartibi noma’lum.\n\n"
            + steps_text + "\n", encoding="utf-8")
        result.setdefault("attachments", []).append({
            "name": "Allure qadamlari", "source": steps_file, "type": "text/plain",
        })
        # Native plain-text fallback also works where Description's blob iframe does not render.
        summary_file = f"{result['uuid']}-qa-summary.txt"
        (directory / summary_file).write_text(unescape(result["description"].replace("**", "")) + "\n", encoding="utf-8")
        result.setdefault("attachments", []).insert(0, {
            "name": "Qisqa QA natijasi", "source": summary_file, "type": "text/plain",
        })
        links = result.setdefault("links", [])
        for link in _links(case, preparation):
            if not any(existing.get("url") == link["url"] for existing in links): links.append(link)
        _backup_write(path, result, backup)
        changed += 1
        api_total += len(journal)
    # All fixture attachments have been copied to their matching attempts above.
    # Keep the native step tree, but do not re-expose PASS screenshots/traces.
    presented = {r["uuid"] for r in originals.values() if case_spec(*_identity(r["fullName"]))}
    for path, container in containers.items():
        if set(container.get("children", [])) <= presented:
            edited = False
            for stage in _walk(container):
                if "attachments" in stage:
                    stage.pop("attachments")
                    edited = True
            if edited:
                _backup_write(path, container, backup)
    return {"updated_tests": changed, "grouped_api_attachments": api_total, "backup": str(backup)}


def main():
    parser = argparse.ArgumentParser(description="Tayyor Order Allure natijalarini tushunarli ko‘rinishga keltirish; test ishlatmaydi")
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    print(json.dumps(enrich_results(args.results), ensure_ascii=False))


if __name__ == "__main__":
    main()
