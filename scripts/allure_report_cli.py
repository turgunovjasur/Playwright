"""Project-local Allure Report 3 CLI entrypoint and shared subprocess helper."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Mapping, Sequence

if __package__:
    from .allure_identity import prepare_report_results
else:
    from allure_identity import prepare_report_results


ROOT = Path(__file__).resolve().parents[1]


class AllureCliNotInstalled(FileNotFoundError):
    """The locked project-local Allure CLI has not been installed."""


@dataclass(frozen=True)
class AllureCommandResult:
    """Allure subprocess outcome exposed to runner, pytest, and CI callers."""

    command: tuple[str, ...]
    returncode: int


def _absolute_path(path: Path, project_root: Path) -> Path:
    return path.resolve() if path.is_absolute() else (project_root / path).resolve()


def resolve_allure_executable(project_root: Path = ROOT) -> Path:
    """Resolve only the project-local Allure executable for this platform."""
    executable_name = "allure.cmd" if os.name == "nt" else "allure"
    executable = project_root.resolve() / "node_modules" / ".bin" / executable_name
    if executable.is_file():
        return executable
    raise AllureCliNotInstalled(
        "Project-local Allure 3 CLI topilmadi. Repo rootida `npm ci` "
        "buyrug'ini bajaring."
    )


def build_generate_command(
    results_dir: Path,
    output_dir: Path,
    config_path: Path,
    *,
    project_root: Path = ROOT,
) -> tuple[str, ...]:
    """Build an explicit Allure 3 report generation command."""
    project_root = project_root.resolve()
    resolve_allure_executable(project_root)
    node = shutil.which("node")
    if not node:
        raise AllureCliNotInstalled("Allure hisoboti uchun Node.js kerak.")
    return (
        node,
        str(project_root / "scripts" / "generate_allure.mjs"),
        str(_absolute_path(results_dir, project_root)),
        str(_absolute_path(output_dir, project_root)),
        str(_absolute_path(config_path, project_root)),
    )


def generate_report(
    results_dir: Path,
    output_dir: Path,
    config_path: Path,
    *,
    project_root: Path = ROOT,
    env: Mapping[str, str] | None = None,
    clean_output: bool = True,
    dry_run: bool = False,
) -> AllureCommandResult:
    """Generate an Allure 3 report and return both command and exit code."""
    project_root = project_root.resolve()
    output_dir = _absolute_path(output_dir, project_root)
    command = build_generate_command(
        results_dir,
        output_dir,
        config_path,
        project_root=project_root,
    )
    if dry_run:
        return AllureCommandResult(command=command, returncode=0)

    inputs = _absolute_path(results_dir, project_root)
    if output_dir == project_root or output_dir in project_root.parents or (
        inputs == output_dir or inputs in output_dir.parents or output_dir in inputs.parents
    ):
        raise ValueError(f"Unsafe Allure output directory: {output_dir}")
    changed, backup = prepare_report_results(inputs)
    if changed:
        print(f"[ALLURE] Results updated for display: {changed}; backup: {backup}")

    environment = {**(os.environ if env is None else env), "SMARTUP_ALLURE_VIEWS": "1", "ALLURE_NO_ANALYTICS": "true"}
    if not clean_output:
        completed = subprocess.run(command, cwd=project_root, env=environment, check=False)
        return AllureCommandResult(command=command, returncode=completed.returncode)

    output_dir.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output_dir.parent, prefix=".allure-build-") as work:
        staging = Path(work) / "report"
        stage_command = build_generate_command(inputs, staging, config_path, project_root=project_root)
        completed = subprocess.run(stage_command, cwd=project_root, env=environment, check=False)
        if completed.returncode in (0, 4) and (staging / "index.html").is_file():
            previous = Path(work) / "previous"
            if output_dir.exists():
                output_dir.rename(previous)
            try:
                staging.rename(output_dir)
            except OSError:
                if previous.exists():
                    previous.rename(output_dir)
                raise
        return AllureCommandResult(command=command, returncode=completed.returncode)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Locked project-local Allure Report 3 CLI wrapper."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    generate = subparsers.add_parser("generate", help="Allure 3 HTML report yaratish")
    generate.add_argument("results_dir", type=Path)
    generate.add_argument("--output", "-o", required=True, type=Path)
    generate.add_argument("--config", "-c", required=True, type=Path)
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        result = generate_report(
            args.results_dir,
            args.output,
            args.config,
        )
    except (AllureCliNotInstalled, OSError, ValueError) as error:
        print(f"[ALLURE] {error}", file=sys.stderr)
        return 2
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
