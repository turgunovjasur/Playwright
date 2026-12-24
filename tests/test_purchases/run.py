"""Run the purchases groups."""
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from tests.runners.module_cli import main

    raise SystemExit(main(module_suite="purchases"))
