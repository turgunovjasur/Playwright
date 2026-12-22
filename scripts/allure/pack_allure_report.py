"""Build the publishable HTML from Allure's disk report without buffering all attachments."""
import argparse
import base64
import html
import json
import re
import subprocess
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def write_base64(source, output):
    with source.open("rb") as reader:
        # A multiple of three keeps the intermediate blocks free of padding.
        while chunk := reader.read(3 * 64 * 1024):
            output.write(base64.b64encode(chunk))


def inline_json(value):
    # Keep report strings and file names inert inside inline scripts.
    return json.dumps(value, ensure_ascii=True).replace("<", "\\u003c").encode("ascii")


def alternate_views(root, temporary):
    views = [name for name in ("classic", "dashboard", "allure2") if (root / name / "index.html").is_file()]
    if not views:
        return None
    bundle = temporary / "allure-views.zip"
    with ZipFile(bundle, "w", ZIP_DEFLATED, compresslevel=3) as archive:
        links = [f'<li><a href="{name}/index.html">{name}</a></li>' for name in views]
        archive.writestr("index.html", '<meta charset="utf-8"><title>Allure</title><ul>' + "".join(links) + "</ul>")
        for name in views:
            for path in sorted((root / name).rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(root))
    return bundle


def pack(root, destination):
    report = root / "awesome" if (root / "awesome/index.html").is_file() else root
    index = (report / "index.html").read_text(encoding="utf-8")
    match = re.search(r"window\.allureReportOptions\s*=\s*", index)
    if not match or not (report / "widgets/statistic.json").is_file():
        raise ValueError("Expected an Allure Awesome disk report")
    options, _ = json.JSONDecoder().raw_decode(index[match.end():])
    options.pop("overviewHref", None)
    main = re.search(r'<script\s+src="([\w.-]+\.js)"', index)
    if not main:
        raise ValueError("Allure Awesome main script missing")
    with TemporaryDirectory() as work, destination.open("wb") as output:
        temporary = Path(work)
        bundle = alternate_views(root, temporary)
        files = {path.relative_to(report).as_posix(): path for directory in ("data", "widgets")
                 for path in (report / directory).rglob("*") if path.is_file()}
        if bundle:
            globals_path = "widgets/globals.json"
            widget = json.loads(files[globals_path].read_bytes())
            identifier = uuid4().hex
            attachment = dict(id=identifier, name=bundle.name, originalFileName=bundle.name,
                              ext=".zip", contentType="application/zip", contentLength=bundle.stat().st_size,
                              missed=False, used=True, environment="default")
            widget["attachments"].append(attachment)
            widget.setdefault("attachmentsByEnv", {}).setdefault("default", []).append(attachment)
            files[globals_path] = temporary / "globals.json"
            files[globals_path].write_bytes(inline_json(widget))
            files[f"data/attachments/{identifier}.zip"] = bundle
        title = html.escape(options["reportName"]).encode("utf-8")
        output.write(b'<!doctype html><html><head><meta charset="utf-8">')
        output.write(b'<meta name="viewport" content="width=device-width, initial-scale=1"><title>' + title + b'</title>')
        output.write((ROOT / "telegram_bot/deploy/report-preferences.html").read_bytes())
        for stylesheet in re.findall(r'<link[^>]+href="([\w.-]+\.css)"', index):
            output.write(b'<link rel="stylesheet" href="data:text/css;base64,')
            write_base64(report / stylesheet, output)
            output.write(b'">')
        output.write(b'</head><body><div id="app"></div><script>window.allure={};window.allureReportOptions=')
        output.write(inline_json(options))
        output.write(b';window.allureReportData=Object.create(null);</script>\n')
        for name, path in sorted(files.items()):
            output.write(b'<script>window.allureReportData[' + inline_json(name) + b']="')
            write_base64(path, output)
            output.write(b'";</script>\n')
        output.write(b'<script>window.allureReportDataReady=true;</script>')
        output.flush()
        subprocess.run(["node", str(ROOT / "scripts/allure/pack_allure_assets.mjs"), str(report), main[1]],
                       stdout=output, check=True)
        output.write(b'</body></html>\n')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    pack(args.report, args.destination)
