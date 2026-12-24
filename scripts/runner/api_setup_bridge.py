"""Verify standalone API evidence or the selected setup of a single run plan."""

import ast
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from xml.etree import ElementTree
from scripts.atomic_files import write_atomic, write_json_atomic
from utils.helper_utils import setup_license_policy_disabled, verified_setup_company


REQUIRED_KEYS = (
    "code", "url", "company_code", "filial_id", "filial_name", "user_id",
    "product_id", "product_id_usa", "client_person_id", "warehouse_id",
    "price_type_id_uzb", "price_type_id_usa",
)


# Only the known pre-refactor setup is compatible. Do not accept arbitrary
# supersets or rewrite old success evidence to match the new runner.
LEGACY_PROMOTION_STEPS = frozenset({
    "test_25_quantity_discount", "test_26_quantity_bonus",
    "test_27_amount_discount", "test_28_amount_bonus", "test_29_cyclic_bonus",
})


def _paths(root):
    directory = Path(root) / "test-results/api"
    return directory / "data_store.json", directory / "setup-success.json"


def _read_baseline(root, env):
    path, _ = _paths(root)
    data = json.loads(path.read_text(encoding="utf-8"))
    _validate_data(data, env, "api_setup")
    return path, data


def _validate_data(data, env, suite):
    if not isinstance(data, dict):
        raise ValueError("Setup natijasi JSON object bo‘lishi kerak")
    missing = [key for key in REQUIRED_KEYS if data.get(key) in (None, "", {})]
    if missing:
        raise ValueError("Setup to‘liq emas, yetishmaydi: " + ", ".join(missing))
    if data.get("suite") != suite:
        raise ValueError(f"{suite} ma’lumotlari kutilgan")
    if data["url"].rstrip("/") != env["COMPANY_URL"].rstrip("/"):
        raise ValueError("Setup boshqa serverga tegishli")
    if str(data["company_code"]) != env["COMPANY_CODE"]:
        raise ValueError("Setup boshqa kompaniyaga tegishli")
    if data["filial_name"] != f"filial-pw{data['code']}":
        raise ValueError("Setup kodi va filial nomi mos emas")


def _expected_steps(root, env, *, ui=False):
    runner = root / ("tests/test_setup" if ui else "tests/api/setup") / "test_0_setup_runner.py"
    tree = ast.parse(runner.read_text(encoding="utf-8"))
    expected = {node.name for node in tree.body if isinstance(node, ast.FunctionDef)
                and node.name.startswith("test_")}
    if env["COMPANY_CODE"] != "1":
        expected.discard("test_00_company")
    return runner, expected


def _verify_steps(root, env, junit, started_at, *, ui=False):
    if junit.stat().st_mtime < started_at:
        raise ValueError("Setup JUnit natijasi joriy runniki emas")
    runner, expected = _expected_steps(root, env, ui=ui)
    try:
        results = ElementTree.parse(junit).findall(".//testcase")
    except ElementTree.ParseError as error:
        raise ValueError("Setup JUnit fayli o‘qilmaydi") from error
    names = [row.attrib.get("name") for row in results]
    if len(names) != len(expected) or set(names) != expected:
        raise ValueError("Setup to‘liq bajarilmagan")
    host = (urlparse(env["COMPANY_URL"]).hostname or "").lower()
    for row in results:
        name = row.attrib["name"]
        if row.find("failure") is not None or row.find("error") is not None:
            raise ValueError(f"Setup muvaffaqiyatsiz: {name}")
        if row.find("skipped") is not None:
            allowed = name == "test_10_buy_license" and (
                host == "smartup.online" or host.endswith(".smartup.online"))
            if not allowed:
                raise ValueError(f"Majburiy setup qadami bajarilmagan: {name}")
    return runner, expected


def record_setup_success(root, env, *, started_at, junit_path=None):
    """Yangi JUnitda barcha majburiy API runner qadamlari o'tganini tasdiqlash."""
    root = Path(root)
    junit = Path(junit_path).resolve() if junit_path else root / "test-results/api/setup-runner.xml"
    runner, expected = _verify_steps(root, env, junit, started_at)
    path, _ = _read_baseline(root, env)
    if path.stat().st_mtime < started_at:
        raise ValueError("API baseline joriy setupda yangilanmagan")
    _, manifest_path = _paths(root)
    manifest = {
        "status": "passed", "completed_at": datetime.now(timezone.utc).isoformat(),
        "baseline_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "junit_sha256": hashlib.sha256(junit.read_bytes()).hexdigest(),
        "junit_path": str(junit.resolve()),
        "runner": str(runner.relative_to(root)), "steps": sorted(expected),
    }
    write_json_atomic(manifest_path, manifest, ensure_ascii=True)
    return manifest_path


def validate_api_baseline(root, env):
    """API setup muvaffaqiyati va baseline butunligini o'zgartirmasdan tekshirish."""
    root = Path(root)
    path, data = _read_baseline(root, env)
    _, manifest_path = _paths(root)
    if not manifest_path.is_file():
        raise ValueError(
            "API setup tasdiq fayli yo‘q. API runner faylini to‘liq qayta ishga tushiring: "
            "tests/api/setup/test_0_setup_runner.py. U muvaffaqiyatli tugagach "
            "modul runnerni ishga tushiring. data_store.jsonning o‘zi yetarli emas."
        )
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    runner, expected = _expected_steps(root, env)
    # Older signed baselines remain usable by groups that do not need a receiver.
    before_receiver = expected - {"test_25_interorg_receiver"}
    supported_steps = (sorted(expected), sorted(before_receiver), sorted(before_receiver | LEGACY_PROMOTION_STEPS))
    if (not isinstance(manifest, dict)
            or manifest.get("steps") not in supported_steps
            or manifest.get("runner") != str(runner.relative_to(root))):
        raise ValueError("API setup tasdig'i joriy runner qadamlariga mos emas")
    if manifest.get("status") != "passed" or manifest.get("baseline_sha256") != hashlib.sha256(path.read_bytes()).hexdigest():
        raise ValueError("API baseline uchun to'liq muvaffaqiyat tasdig'i yo'q yoki fayl o'zgargan")
    junit = Path(manifest.get("junit_path", root / "test-results/api/setup-runner.xml"))
    if manifest.get("junit_sha256") != hashlib.sha256(junit.read_bytes()).hexdigest():
        raise ValueError("API setup natijasi o'zgargan; setupni qayta tekshiring")
    return data


def _ui_setup(root, env, junit, started_at):
    # Modules overwrite data_store.json. Keep a separate copy of the complete UI setup.
    directory = root / "test-results/data"
    proof = directory / "ui-setup-success.json"
    if started_at is None:
        if not proof.is_file():
            raise ValueError("Tasdiqlangan UI Setup topilmadi. Birinchi marta setup.new_code=1 bilan bajaring.")
        record = json.loads(proof.read_text(encoding="utf-8"))
        junit = root / record["junit"]
        if not junit.resolve().is_relative_to(root / "test-results/plans"):
            raise ValueError("UI Setup JUnit yo‘li noto‘g‘ri")
        data = record["baseline"]
        contents = json.dumps(data, sort_keys=True).encode("utf-8")
        if (record["baseline_sha256"] != hashlib.sha256(contents).hexdigest()
                or record["junit_sha256"] != hashlib.sha256(junit.read_bytes()).hexdigest()):
            raise ValueError("UI Setup dalillari o‘zgargan")
    else:
        source = directory / "data_store.json"
        if source.stat().st_mtime < started_at:
            raise ValueError("Joriy UI Setup ma’lumotlari yangilanmagan")
        data = json.loads(source.read_text(encoding="utf-8"))
    # A fresh UI regression also has the Head step. Reuse must verify the same JUnit.
    creating = env["COMPANY_CODE"] == "1"
    company_step = creating if started_at is not None else record.get("company_step", False)
    if creating and not company_step:
        raise ValueError("Yangi kompaniya yaratish qadami tasdiqlanmagan")
    company = verified_setup_company(data) if company_step else env["COMPANY_CODE"]
    _verify_steps(root, dict(env, COMPANY_CODE="1") if company_step else env, junit, started_at or 0, ui=True)
    target = dict(env, COMPANY_CODE=company) if creating else env
    _validate_data(data, target, "ui_setup")
    if started_at is not None:
        record = {
            "junit": str(junit.relative_to(root)),
            "company_step": company_step,
            "baseline": data,
            "baseline_sha256": hashlib.sha256(json.dumps(data, sort_keys=True).encode("utf-8")).hexdigest(),
            "junit_sha256": hashlib.sha256(junit.read_bytes()).hexdigest(),
        }
        write_json_atomic(proof, record, indent=None, newline=False)
    return data


def _check_module_data(data, modules):
    integrations = {"api-business", "api-methods"}
    required = set()
    if modules & (integrations | {"orders", "purchases", "retry-orders"}):
        required.update(("sector_id", "measure_id", "role_id", "legal_person_id"))
        if modules & integrations or not setup_license_policy_disabled(data):
            required.add("license_id")
    if modules & (integrations | {"orders"}):
        required.add("receiver")
    if modules & integrations:
        required.add("qa_bank_account_id")
    missing = sorted(key for key in required if not data.get(key))
    if missing:
        raise ValueError("Tanlangan modullar uchun setup.new_code=1 bilan Setup kerak. Yetishmaydi: "
                         + ", ".join(missing))


def freeze_setup(root, env, work, ui_junit=None, started_at=None):
    """Pin the selected new or previously verified setup before any module starts."""
    if env["SMARTUP_PLAN_SETUP"] == "setup":
        data = _ui_setup(root, env, ui_junit, started_at)
    else:
        data = validate_api_baseline(root, env)
        source, _ = _paths(root)
        if started_at is not None and source.stat().st_mtime < started_at:
            raise ValueError("Joriy API Setup ma’lumotlari yangilanmagan")
    _check_module_data(data, set(env["SMARTUP_PLAN_MODULES"].split(",")))
    if env["COMPANY_CODE"] == "1" and env["SMARTUP_PLAN_SETUP"] == "setup":
        from tests.shared.company_admin import saved_admin_password
        company = data["company_code"]
        password = saved_admin_password(company, data["url"]) or env["COMPANY_PASSWORD"]
        env.update(COMPANY_CODE=company, COMPANY_PASSWORD=password, DISABLE_LICENSE_POLICY="0",
                   SMARTUP_PLAN_CREATED_COMPANY=company)
        env.pop("HEAD_ADMIN_EMAIL", None)
        env.pop("HEAD_ADMIN_PASSWORD", None)
    snapshot = work / "baseline.json"
    contents = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
    snapshot.write_bytes(contents)
    env.update(SMARTUP_PLAN_BASELINE=str(snapshot), SMARTUP_PLAN_DIGEST=hashlib.sha256(contents).hexdigest())


def validate_setup_baseline(root, env):
    if not env.get("SMARTUP_PLAN_STAGE"):
        return validate_api_baseline(root, env)
    contents = Path(env["SMARTUP_PLAN_BASELINE"]).read_bytes()
    if hashlib.sha256(contents).hexdigest() != env["SMARTUP_PLAN_DIGEST"]:
        raise ValueError("Joriy Setup nusxasi o‘zgargan")
    data = json.loads(contents)
    suite = {"setup": "ui_setup", "api-setup": "api_setup"}[env["SMARTUP_PLAN_SETUP"]]
    _validate_data(data, env, suite)
    return data


def select_setup_baseline(root, env, *, required_keys=()):
    """Restore a fresh working copy for the next UI module or retry."""
    root = Path(root)
    baseline = validate_setup_baseline(root, env)
    missing = sorted(key for key in required_keys if baseline.get(key) in (None, "", {}))
    if missing:
        raise ValueError("Setup ma’lumotlari yetishmaydi: " + ", ".join(missing))
    contents = json.dumps(baseline, ensure_ascii=False, indent=2).encode("utf-8")
    target = root / "test-results/data/data_store.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        backups = target.parent / "baseline-backups"
        backups.mkdir(exist_ok=True)
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        (backups / f"{digest}.json").write_bytes(target.read_bytes())
    write_atomic(target, contents)
    return target
