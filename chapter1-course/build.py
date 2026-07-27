import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output"
SOURCE = ROOT / "book" / "chapter1.md"


def main():
    source = SOURCE.read_text(encoding="utf-8")
    source = re.sub(r"\]\(images/", "](assets/", source)
    article = markdown.markdown(
        source,
        extensions=["extra", "fenced_code", "tables", "footnotes", "sane_lists", "toc"],
        extension_configs={"toc": {"permalink": "#", "permalink_class": "heading-anchor"}},
    )
    assets = OUTPUT / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    original = SOURCE.read_text(encoding="utf-8")
    for name in re.findall(r"!\[[^\]]*\]\(images/([^)]+)\)", original):
        image = ROOT / "book" / "images" / name
        if image.exists():
            shutil.copy2(image, assets / image.name)
    template = (OUTPUT / "template.html").read_text(encoding="utf-8")
    page = template.replace("{{ARTICLE}}", article)
    (OUTPUT / "index.html").write_text(page, encoding="utf-8")
    print(f"Built {OUTPUT / 'index.html'}")


if __name__ == "__main__":
    main()
