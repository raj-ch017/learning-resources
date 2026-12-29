"""Save the images that these pages load from GitHub into images/, and point the pages at the saved copies.

Run from anywhere:  python tools/save_images.py
Safe to run again: images that fail keep their original link and are retried.
"""
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"
PATTERN = re.compile(
    r"https://(?:user-images\.githubusercontent\.com/96816530/[\w-]+\.\w+"
    r"|github\.com/raj-ch017/academic-notebook/assets/96816530/[\w-]+)"
)
SIGNATURES = {b"\x89PNG": ".png", b"\xff\xd8\xff": ".jpg", b"GIF8": ".gif"}


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read()
    for start, extension in SIGNATURES.items():
        if data.startswith(start):
            return data, extension
    raise ValueError("the reply was not an image")


def main():
    pages = {p: p.read_text(encoding="utf-8") for p in ROOT.rglob("*.md")}
    urls = sorted({u for text in pages.values() for u in PATTERN.findall(text)})
    IMAGES.mkdir(exist_ok=True)
    saved, failed = {}, []
    for url in urls:
        try:
            data, extension = download(url)
        except Exception as error:
            failed.append(url)
            print(f"FAILED  {url}\n        {error}")
            continue
        target = IMAGES / (Path(url).stem + extension)
        target.write_bytes(data)
        saved[url] = target
        print(f"saved   {target.name}")

    for page, text in pages.items():
        new = PATTERN.sub(
            lambda m: Path(os.path.relpath(saved[m.group()], page.parent)).as_posix()
            if m.group() in saved else m.group(),
            text,
        )
        if new != text:
            with open(page, "w", encoding="utf-8", newline="\n") as file:
                file.write(new)

    print(f"\n{len(saved)} saved, {len(failed)} failed")
    if failed:
        print("Do not delete the old repositories until every image is saved.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
