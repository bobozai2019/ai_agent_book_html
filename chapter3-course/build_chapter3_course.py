import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / "book" / "chapter3.md"
SCAFFOLD = Path.home() / ".codex/skills/interactive-learning-html/scripts/scaffold_course.py"
MODULES = [
    ("从对话历史到长期记忆", 2, 73, "记忆目标与能力标尺", "区分临时上下文、用户记忆与共享知识库，并用三层次框架判断真实能力。", "记忆不是保存全部对话|基础回忆、多会话检索、主动服务逐层提高要求|评估必须覆盖冲突、时间与跨会话关联", "第一次认识林川：判断靠窗、素食和常旅客号中哪些值得长期保留。", "记住事实是否等于能主动使用？", "评估记忆不能只问能否复述，还要验证跨会话组合证据和主动行动。", "memory-level"),
    ("记忆放哪里、怎么存", 74, 119, "层次与存储格式", "解释轨迹、会话与用户级记忆的职责，并选择合适存储格式。", "轨迹服务当前运行|会话摘要压缩一次任务|用户记忆跨会话积累|冲突更新需要来源、时间与置信度", "林川改口偏好过道座位，系统要决定更新、并存还是请求确认。", "冲突事实应在哪一层保留证据和结论？", "分层解决生命周期，格式解决表达与访问；两者必须共同设计。", "memory-stack"),
    ("从文本记忆到参数化记忆", 120, 187, "表示能力连续谱", "比较文本、代码、局部参数与多模态记忆的权衡。", "外部表示容易修改与迁移|代码表达规则但带来安全边界|参数化记忆紧凑却难审查|感知信息不能总被无损翻译", "助手还要识别护照照片、常用行程规则和隐含选择模式。", "记忆越靠近模型内部会获得和失去什么？", "内部表示调用自然，外部表示容易治理，工程上通常需要组合。", "representation"),
    ("记忆如何形成、整理与保护", 188, 264, "认知类型与生命周期", "映射情景、语义、程序记忆，并设计压缩、遗忘与脱敏。", "不同记忆类型支撑不同问题|记忆需要合并压缩与去重|遗忘是主动治理|脱敏要覆盖日志和长期存储", "把单次行程整理为稳定偏好，同时删除过期计划并隐藏证件号码。", "压缩提高后为何更快却更容易丢例外？", "高质量记忆来自持续整理，不是无限追加。", "lifecycle"),
    ("RAG 管道与文档分块", 265, 329, "检索增强生成基础", "运行提问、分块、检索和生成流程，观察分块策略的影响。", "RAG 放入外部知识|检索质量决定上限|分块过小丢语境|分块过大引入噪声", "从最新政策中查找素食餐最晚修改时间。", "同一文档为何因分块不同产生不同答案？", "分块定义系统可检索的最小知识单元。", "rag-pipeline"),
    ("稠密嵌入与语义空间", 330, 375, "从词汇到语境", "理解语义相似，并观察上下文如何改变歧义查询。", "向量距离表达相关性|词级表示难处理一词多义|上下文改变查询向量|相似不等于正确或最新", "用户说需要 lounge，助手要分辨机场贵宾室和酒店休息区。", "加入上下文后为何错误结果会被推远？", "稠密检索擅长找意思相近，但仍需上下文、时效与精确标识。", "dense-space"),
    ("稀疏检索、混合召回与重排", 376, 456, "精确匹配与语义召回", "调节检索权重，理解召回、精度、延迟和成本的取舍。", "BM25 擅长精确标识|稠密检索擅长同义表达|融合扩大候选池|重排提高精度但增加成本", "既要找到 MU510，也要理解随行动物政策的同义表达。", "为什么固定权重不能适合所有查询？", "检索策略应由查询形态驱动，复杂任务再用重排收口。", "hybrid-retrieval"),
    ("多模态、结构化索引与知识治理", 457, 565, "超越扁平文本", "为图表、层次文档、实体关系和时效知识选择方案。", "多模态有三种处理路线|RAPTOR 擅长层级概括|GraphRAG 擅长关系推理|版本和有效期决定可信度", "同时读取机场地图、签证规则树、航线关系图和最新入境政策。", "索引应匹配文档结构还是问题结构？", "索引编码系统如何理解知识，治理决定知识何时还能被相信。", "knowledge-architecture"),
    ("智能体化 RAG 与双层记忆", 566, 693, "主动检索与上下文感知", "让 Agent 自主迭代检索，并组合常驻概览与按需细节。", "检索成为可反复调用的工具|元认知决定何时承认不知道|上下文感知分块补回语境|概览与细节支撑主动服务", "订票前主动发现护照将过期，并检索最新入境要求。", "模型不知道自己不知道时为何不会检索？", "关键是停止、反思、补证据和拒绝过期信息的决策循环。", "agentic-rag"),
    ("整合：设计可信的长期知识系统", 694, None, "复盘与迁移挑战", "综合记忆、检索、索引和治理，为新场景配置可信系统。", "记忆与知识库共享检索和压缩|同时提供概览与证据细节|处理冲突过期隐私与误检索|用指标验证", "为医疗随访、企业客服或个人旅行配置完整系统。", "准确性、隐私、成本和主动性冲突时优先什么？", "长期知识系统是一组围绕证据、生命周期和责任协同工作的机制。", "design-challenge"),
]

def source_html(lines, start, end):
    text = "\n".join(lines[start - 1:end]).strip()
    rendered = markdown.markdown(text, extensions=["extra", "fenced_code", "tables", "sane_lists"])
    def image(match):
        src = (SOURCE.parent / html.unescape(match.group(1))).resolve()
        if src.exists():
            target = OUT / "assets" / src.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            return f'src="assets/{src.name}"'
        return match.group(0)
    return re.sub(r'src="([^"]+)"', image, rendered)

def section(module, index, body):
    title, start, end, short, goal, guide, case, question, takeaway, lab = module
    items = "".join(f"<li>{html.escape(item)}</li>" for item in guide.split("|"))
    return f'''    <section class="course-module" id="module-{index}" data-title="{title}" data-short="{short}" data-description="{goal}">
  <div class="module-number">MODULE {index:02d}</div>
  <header class="module-heading"><div><span>概念与实践</span><h2>{title}</h2><p>{short}</p></div><div class="learning-goal"><small>学习目标</small><strong>{goal}</strong></div></header>
  <div class="lesson-introduction reading-guide"><article class="concept-brief"><span>01 · 阅读导引</span><h3>先建立问题框架，再阅读原文</h3><p>重点观察概念、因果关系与失败条件：</p><ul>{items}</ul></article><aside class="case-brief"><span>贯穿案例 · 跨会话旅行助手</span><p>{case}</p><div><small>阅读时重点思考</small><strong>{question}</strong></div></aside></div>
  <article class="source-article"><div class="source-article-label">文章原文 · 完整讲解</div><div class="source-article-content">{body}</div></article>
  <div class="demo-divider"><span>02 · 阅读后演示</span><strong>INTERACTIVE LAB {index:02d}</strong><i>用操作验证刚刚读到的概念 ↓</i></div>
  <div class="demo-block chapter3-lab" data-demo-placeholder="false" data-lab="{lab}"><div class="lab-identity"><span>LIVE EXPERIMENT</span><b>{index:02d}</b><small>改变条件，观察状态、指标、失败模式与解释同步变化</small></div><div class="lab-mount" id="lab-{index}"><button type="button" disabled>正在加载实验</button><button type="button" disabled>重置实验</button></div></div>
  <aside class="module-takeaway"><small>MODULE {index:02d} · TRANSFER</small><strong>迁移结论</strong><p>{takeaway}</p></aside>
</section>'''

def main():
    subprocess.run([sys.executable, str(SCAFFOLD), str(SOURCE), "--output", str(OUT), "--title", "Chapter 3 · 用户记忆和知识库", "--course-label", "AI Agent 学习实验室 · Chapter 3", "--hero-title", "让 Agent 跨越会话", "--hero-emphasis", "记住用户，也能找到知识", "--description", "从用户记忆到 RAG 与主动知识探索。先阅读完整原文，再通过实验观察设计选择如何改变系统行为。", "--sidebar-title", "第三章 · 学习地图", "--sidebar-description", "10 个模块，从持久化记忆走向主动知识系统。"], check=True)
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    sections = "\n".join(section(m, i, source_html(lines, m[1], m[2])) for i, m in enumerate(MODULES, 1))
    path = OUT / "index.html"
    page = path.read_text(encoding="utf-8")
    page = page.replace('<link rel="stylesheet" href="course.css">', '<link rel="stylesheet" href="course.css">\n  <link rel="stylesheet" href="chapter3.css">')
    page = page.replace('<script src="course.js"></script>', '<script src="course.js"></script>\n  <script src="chapter3.js"></script>')
    page = re.sub(r'<div class="hero-outcomes">.*?</div></div>', '<div class="hero-outcomes"><div><b>10</b><span>教学模块</span></div><div><b>10</b><span>互动实验</span></div><div><b>1</b><span>贯穿案例</span></div></div></div>', page, count=1, flags=re.S)
    page = page.replace("6 个模块，逐步建立《Chapter 3 · 用户记忆和知识库》的知识模型", "10 个模块，从用户记忆走向可信的主动知识系统")
    page = re.sub(r'    <section class="course-module".*?(?=    <footer class="course-footer")', sections + "\n", page, count=1, flags=re.S)
    path.write_text(page, encoding="utf-8")
    print(f"Built {path} with {len(MODULES)} modules")

if __name__ == "__main__":
    main()
