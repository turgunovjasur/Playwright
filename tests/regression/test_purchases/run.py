"""Run the purchases regression groups."""
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from tests.regression.run import main

    raise SystemExit(main(module_suite="purchases"))
