"""Check a finished default post, including existing ZIP vs final standalone files."""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

from PIL import Image

from verify_post import sha_file, verify


def check_caption(text):
    tags = re.findall(r"(?<!\w)#(\w+)", text)
    if len(tags) != 5 or len(set(map(str.casefold, tags))) != 5:
        raise ValueError("Include exactly five distinct hashtags")
    if not re.search(r"\b\d+:\d+\b", text):
        raise ValueError("Missing chapter and verse")
    if not re.search(r"\b(KJV|RVR ?1909)\b", text, re.I):
        raise ValueError("Identify the default Bible translation")
    if not re.search(r"\b(swipe|desliza|deslice)\b", text, re.I):
        raise ValueError("Missing swipe invitation")
    return tags


def check_zip(path, files):
    with zipfile.ZipFile(path) as zf:
        if zf.namelist() != [entry["file"] for entry in files]:
            raise ValueError("ZIP order, names or count differ from final files")
        for entry in files:
            # Reading to EOF also makes ZipFile verify the CRC for each member.
            with zf.open(entry["file"]) as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != entry["sha256"]:
                    raise ValueError(f"Outdated or different ZIP member {entry['file']}")
    return sha_file(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("folder", "archive", "preview", "caption"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    tags = check_caption(args.caption.read_text(encoding="utf-8"))
    with Image.open(args.preview) as preview:
        preview.load()
    report = verify(args.folder)
    report["zip_sha256"] = check_zip(args.archive, report["files"])
    report["hashtags"] = tags
    report["preview_sha256"] = sha_file(args.preview)
    report["caption_sha256"] = sha_file(args.caption)
    report["manual_checks"] = ("Review anatomy at full size, all eight joins, preview "
                               "revision, exact verse, and final download destinations.")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
