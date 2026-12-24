"""Local Markdown links shared by both standalone skills validators."""
import re
from pathlib import Path
from urllib.parse import unquote


MARKDOWN_LINK = re.compile(r"!?\[[^\]]*]\(([^)]+)\)")


def missing_local_links(path: Path, text: str):
    for match in MARKDOWN_LINK.finditer(text):
        raw_target = match.group(1).strip().strip("<>")
        if raw_target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = unquote(raw_target.split("#", 1)[0])
        if target and not (path.parent / target).resolve().exists():
            yield raw_target
