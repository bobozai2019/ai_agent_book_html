from pathlib import Path

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parent
CHAPTERS = {
    1: ("AI Agent \u5165\u95e8", "chapter1-course/chapter1-course.html"),
    2: ("\u4e0a\u4e0b\u6587\u5de5\u7a0b", "chapter2-course/index.html"),
    3: ("\u7528\u6237\u8bb0\u5fc6\u4e0e\u77e5\u8bc6\u5e93", "chapter3-course/index.html"),
    4: ("\u5de5\u5177", "chapter4-course/index.html"),
    5: ("Coding Agent \u4e0e\u4ee3\u7801\u751f\u6210", "chapter5-course/index.html"),
    6: ("Agent \u7684\u8bc4\u4f30", "chapter6-course/index.html"),
    7: ("\u6a21\u578b\u540e\u8bad\u7ec3", "chapter7-course/index.html"),
    8: ("Agent \u7684\u81ea\u6211\u8fdb\u5316", "chapter8-course/index.html"),
    9: ("\u591a\u6a21\u6001\u4e0e\u5b9e\u65f6\u4ea4\u4e92", "chapter9-course/index.html"),
    10: ("\u591a Agent \u534f\u4f5c", "chapter10-course/index.html"),
}


def count_first(soup, selectors):
    for selector in selectors:
        items = soup.select(selector)
        if items:
            return len(items)
    return 0


def chapter_card(number, title, relative_path):
    page = ROOT / relative_path
    if not page.exists():
        return f'<article class="card pending"><span>CHAPTER {number:02d}</span><h2>{title}</h2><p>\u6b63\u5728\u751f\u6210\u8bfe\u7a0b\u2026\u2026</p></article>'
    soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
    modules = count_first(soup, (".course-module", "section[id^='module-']"))
    labs = count_first(soup, (".demo-block", ".module-lab", ".experiment-card", "[data-lab]", "[class$='-lab']"))
    controls = len(soup.select(".demo-block button,.demo-block input,.demo-block select,.demo-block textarea"))
    if not controls:
        controls = len(soup.select("button,input,select,textarea"))
    preview = page.parent / "preview-unified.png"
    image = f'<img src="{preview.relative_to(ROOT).as_posix()}" alt="\u7b2c {number} \u7ae0\u8bfe\u7a0b\u9884\u89c8">' if preview.exists() else '<div class="placeholder">INTERACTIVE COURSE</div>'
    return f'<a class="card" href="{relative_path}">{image}<div><span>CHAPTER {number:02d}</span><h2>{title}</h2><p>{modules} \u4e2a\u6a21\u5757 \u00b7 {labs} \u4e2a\u5b9e\u9a8c \u00b7 {controls} \u4e2a\u63a7\u4ef6</p><b>\u8fdb\u5165\u8bfe\u7a0b \u2192</b></div></a>'


def main():
    cards = "\n".join(chapter_card(number, title, path) for number, (title, path) in CHAPTERS.items())
    page = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Agent \u4ea4\u4e92\u5f0f\u5b66\u4e60\u8bfe\u7a0b</title><style>
:root{--bg:#06100d;--panel:#10231d;--text:#eef8f2;--muted:#91aaa0;--line:#c9ffe41c;--accent:#83efae}*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 75% 0,#39b97216,transparent 35rem),var(--bg);color:var(--text);font-family:Inter,system-ui,"Microsoft YaHei",sans-serif}header{max-width:1220px;margin:auto;padding:80px 28px 45px}header span,.card span{color:var(--accent);font:800 10px monospace;letter-spacing:.14em}h1{max-width:850px;margin:15px 0;font:clamp(48px,7vw,90px)/1 Georgia,"Microsoft YaHei",serif}header p{max-width:760px;color:var(--muted);font-size:17px;line-height:1.8}main{max-width:1220px;margin:auto;padding:0 28px 90px;display:grid;grid-template-columns:repeat(2,1fr);gap:18px}.card{min-height:360px;overflow:hidden;border:1px solid var(--line);border-radius:12px;color:inherit;background:var(--panel);text-decoration:none;transition:.25s}.card:hover{border-color:var(--accent);transform:translateY(-4px)}.card img,.placeholder{width:100%;height:235px;object-fit:cover;object-position:top;border-bottom:1px solid var(--line)}.placeholder{display:grid;place-items:center;color:var(--muted);font:800 12px monospace;background:#07120f}.card>div,.card:not(a){padding:22px}.card h2{margin:8px 0;font:28px Georgia,"Microsoft YaHei",serif}.card p{color:var(--muted)}.card b{color:var(--accent);font-size:12px}.pending{opacity:.55}@media(max-width:760px){main{grid-template-columns:1fr}header{padding-top:50px}}
</style></head><body><header><span>AGENT LEARNING LAB \u00b7 COMPLETE SERIES</span><h1>AI Agent \u4ea4\u4e92\u5f0f\u5b66\u4e60\u8bfe\u7a0b</h1><p>\u5341\u4e2a\u7ae0\u8282\u91c7\u7528\u7edf\u4e00\u89c6\u89c9\u7cfb\u7edf\uff1a\u5148\u9605\u8bfb\u5b8c\u6574\u539f\u6587\uff0c\u518d\u901a\u8fc7\u4e92\u52a8\u5b9e\u9a8c\u3001\u5931\u8d25\u6a21\u5f0f\u3001\u52a8\u6001\u6307\u6807\u4e0e\u5373\u65f6\u89e3\u91ca\u5f3a\u5316\u7406\u89e3\u3002</p></header><main>__CARDS__</main></body></html>""".replace("__CARDS__", cards)
    target = ROOT / "course-series.html"
    target.write_text(page, encoding="utf-8")
    print(f"Built {target}")


if __name__ == "__main__":
    main()
