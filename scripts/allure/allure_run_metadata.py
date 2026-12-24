"""Run-level Allure diagnostics, separate from individual pytest failures."""
import json
import os
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.atomic_files import write_json_atomic


def record_phase(results_dir, phase, exit_code, *, problem=None):
    if not results_dir:
        return
    directory = Path(results_dir)
    directory.mkdir(parents=True, exist_ok=True)
    reasons = {
        2: "Ijro to‘xtadi yoki testlarni yig‘ishda xato chiqdi",
        3: "Pytest ichki xatosi",
        4: "Pytest buyruq parametrlari yoki konfiguratsiyasi xato",
        5: "Bajarish uchun test topilmadi",
    }
    if not problem and exit_code not in (0, 1):
        problem = reasons.get(exit_code, "Test jarayoni kutilmaganda to‘xtadi")
    errors = [{"message": f"{phase} · {problem} (exit {exit_code})"}] if problem else []
    path = directory / f"smartup-{phase.lower().replace(' ', '-')}-globals.json"
    write_json_atomic(path, {"errors": errors}, indent=None, newline=False)


def record_module(results_dir, directory, run, exit_code):
    reasons = []
    if run["status"] == "interrupted":
        reasons.append("Modul ijrosi muddatidan oldin to‘xtadi")
    if run.get("artifact_errors"):
        reasons.append("Run natijalarining bir qismini o‘qib bo‘lmadi")
    if (directory / "retry-error.json").is_file():
        reasons.append("Qayta urinishni ishga tushirishda xato chiqdi")
    outcome = directory / "suite-outcome.json"
    if outcome.is_file():
        missing = json.loads(outcome.read_text(encoding="utf-8")).get("not_run", [])
        if missing:
            reasons.append(f"Rejadagi {len(missing)} ta test bajarilmadi")
    record_phase(results_dir, run["suite"].title(), exit_code, problem=". ".join(reasons))
    pointer = os.environ.get("SMARTUP_PLAN_RESULT_FILE")
    if pointer:
        Path(pointer).write_text(str(Path(results_dir).resolve()), encoding="utf-8")


if __name__ == "__main__":
    # A runner can stop before pytest creates any files. Preserve that CI evidence.
    directory = Path(sys.argv[1])
    directory.mkdir(parents=True, exist_ok=True)
    if os.getenv("BROWSER_STATUS") == "failure":
        record_phase(directory, "Chromium", 1, problem="CI brauzerni o‘rnata olmadi")
    for phase, key in (("API", "API_STATUS"), (os.environ["TEST_TARGET"].title(), "MODULE_STATUS"), ("Pytest", "SUITE_STATUS")):
        if os.getenv(key) == "failure" and not (directory / f"smartup-{phase.lower()}-globals.json").exists():
            record_phase(directory, phase, 1, problem="CI bosqichi pytest yakuniy holatini yozmasdan to‘xtadi")
