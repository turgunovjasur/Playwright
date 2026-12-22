"""Mavjud ERP litsenziyasini berish, olish yoki boshqa foydalanuvchiga o‘tkazish."""
import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(ROOT))

from scripts.runner.api_setup_bridge import validate_api_baseline
from scripts.runner.smoke_environment import CREATED_COMPANY_PASSWORD, check_requiremants
from tests.api.helpers.license import license_admin, run_change_license
from tests.shared.config import load_local_dotenv


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="LICENSE_FROM_USER_ID egasini, LICENSE_TO_USER_ID oluvchini belgilaydi.",
    )
    parser.parse_args()
    load_local_dotenv()
    source = os.environ.get("LICENSE_FROM_USER_ID") or None
    target = os.environ.get("LICENSE_TO_USER_ID") or None
    if not source and not target:
        parser.error("LICENSE_FROM_USER_ID yoki LICENSE_TO_USER_ID kerak")

    os.environ["COMPANY_URL"] = os.environ.get("COMPANY_URL") or os.getenv("URL", "")
    try:
        check_requiremants()
        baseline = validate_api_baseline(ROOT, os.environ)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if os.environ["COMPANY_CODE"] == "1":
        os.environ["COMPANY_PASSWORD"] = CREATED_COMPANY_PASSWORD
    with license_admin(baseline) as (api, license_id):
        run_change_license(api, license_id, source=source, target=target)
    print("ERP litsenziyasining so‘ralgan holati tasdiqlandi.")


if __name__ == "__main__":
    main()
