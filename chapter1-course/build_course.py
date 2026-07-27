import re
import shutil
from pathlib import Path

import markdown
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output"
SOURCE = ROOT / "book" / "chapter1.md"
COURSE = OUTPUT / "chapter1-course.html"


def find_heading(lines, heading):
    return next(index for index, line in enumerate(lines) if line.strip() == heading)


def extract(lines, start_heading=None, end_heading=None, start_at=0):
    start = find_heading(lines, start_heading) + 1 if start_heading else start_at
    end = find_heading(lines, end_heading) if end_heading else len(lines)
    return "\n".join(lines[start:end]).strip()


def render_markdown(text):
    text = re.sub(r"\]\(images/", "](assets/", text)
    return markdown.markdown(
        text,
        extensions=["extra", "fenced_code", "tables", "footnotes", "sane_lists"],
    )


def build_sections(lines):
    first_section = find_heading(lines, "## 现代 Agent = LLM + 上下文 + 工具")
    return {
        "module-1": extract(lines, end_heading="## 现代 Agent = LLM + 上下文 + 工具", start_at=1),
        "module-2": extract(lines, "## 现代 Agent = LLM + 上下文 + 工具", "### 工具：Agent 的手脚"),
        "module-3": extract(lines, "### LLM：Agent 的大脑", "### 上下文：Agent 的眼睛"),
        "module-4": extract(lines, "### 上下文：Agent 的眼睛", "### ReAct 循环"),
        "module-5": "\n\n".join([
            extract(lines, "### 工具：Agent 的手脚", "### LLM：Agent 的大脑"),
            extract(lines, "### ReAct 循环", "## Harness 工程：模型之外的竞争力"),
        ]),
        "module-6": extract(lines, "## Harness 工程：模型之外的竞争力", "### 如何选择模型"),
        "module-7": extract(lines, "### 如何选择模型", "### 护栏与安全性"),
        "module-8": extract(lines, "### 护栏与安全性", "### 本书作为 Harness 工程的实践指南"),
        "module-9": extract(lines, "### 本书作为 Harness 工程的实践指南"),
    }


def copy_images():
    assets = OUTPUT / "assets"
    assets.mkdir(exist_ok=True)
    for image in (ROOT / "book" / "images").iterdir():
        if image.name.startswith("fig1-") or image.name == "n8n-workflow.png":
            shutil.copy2(image, assets / image.name)


def main():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    sections = build_sections(lines)
    soup = BeautifulSoup(COURSE.read_text(encoding="utf-8"), "html.parser")
    for generated in soup.select(".source-article"):
        generated.decompose()
    for module_id, source in sections.items():
        module = soup.find(id=module_id)
        heading = module.select_one(".module-heading")
        article = soup.new_tag("div", attrs={"class": "source-article"})
        label = soup.new_tag("div", attrs={"class": "source-article-label"})
        label.string = "文章原文 · 完整讲解"
        content = soup.new_tag("div", attrs={"class": "source-article-content"})
        fragment = BeautifulSoup(render_markdown(source), "html.parser")
        for child in list(fragment.contents):
            content.append(child)
        article.append(label)
        article.append(content)
        heading.insert_after(article)
    copy_images()
    COURSE.write_text(str(soup), encoding="utf-8")
    print(f"Built source text into {COURSE}")


if __name__ == "__main__":
    main()
