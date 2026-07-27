from pathlib import Path

from bs4 import BeautifulSoup

COURSE_DIR = Path(__file__).resolve().parent
HTML = COURSE_DIR / "index.html"
MODULES = []
DEMO_ORDER = ["capability", "router", "design", "mcp", "perception", "execution", "collaboration", "async", "integration", "transfer"]
MODULES += []
MODULES += [
    ("课程导言", "工具为何决定 Agent 能否真正行动", "工具是 Agent 的感官、手脚、协作接口与事件入口。", "解释工具系统如何扩展能力边界，并识别工具选择与异步事件两类挑战", ["工具连接语言决策与数字世界", "能力取决于数量、组织与选择", "持续运行必须处理事件和中断"], "完成发现客诉、核实订单、退款并通知用户，需要哪些能力同时在线？", "capability", "工具决定 Agent 能否感知、行动、协作并被事件唤醒。"),
    ("能力分类", "用调用方向与作用对象识别五类工具", "五类工具代表不同交互角色：谁发起、作用于什么、是否改变世界。", "根据调用方向和作用对象，为真实动作选择正确的工具类型", ["四类工具通常由 Agent 主动调用", "事件触发由外部世界发起", "只读与有副作用调用需要不同控制"], "收到邮件和读取邮件正文，为什么属于不同类别？", "router", "先判断发起方和作用对象，再决定缓存、并行、授权和审计策略。"),
]
MODULES += [
    ("本章整合", "把工具、生态与事件机制装配成可靠系统", "分类定义能力，设计保证接口，发现组织生态，事件机制支撑持续运行。", "诊断工具系统缺失的层，并按风险优先级提出改进", ["能力层解决能做什么", "接口与发现层解决可靠选择", "事件与状态层解决中断和恢复"], "经常选错工具、重复退款并漏掉紧急消息，应该先修哪一层？", "integration", "可靠 Agent 需要能力、接口、发现、安全与事件恢复共同成立。"),
    ("迁移练习", "用新场景检验工具系统设计判断", "把分类、设计、MCP、感知、执行、协作与异步原则迁移到新任务。", "在新场景中选择方案，并用风险、成本和失败模式解释理由", ["先判断问题所属层次", "说出答案的失败条件", "关注副作用、敏感上下文和紧急事件"], "面对医疗预约、代码发布或财务对账，能否复用同一框架？", "transfer", "掌握工具系统，是能识别能力边界、控制副作用并设计恢复路径。"),
]


def fragment(markup):
    return BeautifulSoup(markup, "html.parser").find()


def main():
    soup = BeautifulSoup(HTML.read_text(encoding="utf-8"), "html.parser")
    hero = soup.select_one(".course-hero")
    hero.select_one("p").string = "围绕一个持续升级的智能运营 Agent，学习工具分类、接口设计、MCP 发现、感知执行协作，以及可中断的事件驱动架构。"
    hero.select_one(".hero-kicker").string = "TOOL SYSTEMS · INTERACTIVE COURSE"
    system_map = """<div class="hero-system tool-system-map"><div class="system-map-title"><small>AGENT TOOL SYSTEM</small><strong>从外部事件到可验证行动</strong></div><div class="system-map-flow"><div><span>事件入口</span><b>邮件 · 用户 · 定时器</b></div><i>→</i><div><span>Agent 决策</span><b>选择 · 编排 · 中断</b></div><i>→</i><div><span>工具能力</span><b>感知 · 执行 · 协作</b></div></div><div class="system-map-loop"><span>工具结果 / 用户反馈</span><i>↺</i><b>验证、恢复并继续决策</b></div></div>"""
    hero.select_one(".hero-system").replace_with(fragment(system_map))
    ordered_modules = sorted(MODULES, key=lambda item: DEMO_ORDER.index(item[6]))
    for index, item in enumerate(ordered_modules, 1):
        eyebrow, title, summary, goal, points, question, demo, takeaway = item
        module = soup.find(id=f"module-{index}")
        module.attrs.update({"data-title": title, "data-short": eyebrow, "data-description": summary})
        heading = module.select_one(".module-heading")
        heading.select_one("span").string = eyebrow
        heading.select_one("h2").string = title
        heading.select_one("p").string = summary
        heading.select_one(".learning-goal strong").string = goal
        items = "".join(f"<li>{point}</li>" for point in points)
        guide = f'''<div class="lesson-introduction reading-guide"><article class="concept-brief"><span>01 · 阅读导引</span><h3>阅读时重点建立这三个判断</h3><ul>{items}</ul></article><aside class="case-brief"><span>贯穿案例 · 智能运营 Agent</span><p>{question}</p><div><small>阅读任务</small><strong>先在原文中寻找依据，再进入实验改变条件。</strong></div></aside></div>'''
        module.select_one(".reading-guide").replace_with(fragment(guide))
        lab = module.select_one(".demo-block")
        lab.clear()
        lab["data-demo"] = demo
        lab.attrs.pop("data-demo-placeholder", None)
        lab.append(fragment(f'<div class="lab-identity"><span>LIVE EXPERIMENT</span><b>{index:02d}</b><small>改变条件，观察过程、指标、失败与解释</small></div>'))
        fallback = '<div class="lab-mount"><p>正在装载章节实验…</p><button type="button">切换状态</button><button type="button" class="secondary">注入失败</button><button type="button" class="ghost">重置实验</button><output>启用 JavaScript 后可观察过程、指标和因果解释。</output></div>'
        lab.append(fragment(fallback))
        transfer = f'<aside class="module-takeaway"><small>MODULE {index:02d} · TRANSFER</small><strong>读完与演示后的结论</strong><p>{takeaway}</p></aside>'
        module.select_one(".module-takeaway").replace_with(fragment(transfer))
    if not soup.find("link", href="chapter4.css"):
        soup.head.append(soup.new_tag("link", rel="stylesheet", href="chapter4.css"))
    if not soup.find("script", src="chapter4.js"):
        script = soup.new_tag("script", src="chapter4.js")
        soup.body.append(script)
    HTML.write_text(str(soup), encoding="utf-8")
    print(f"Customized {HTML} with {len(ordered_modules)} modules")


MODULES += [
    ("协作工具", "把任务委托出去，而不是把上下文全部复制出去", "协作要控制任务分解、上下文、并行度、隐私与结果聚合。", "根据任务复杂度与敏感度选择子 Agent 数量和上下文策略", ["最小上下文降低噪声但可能造成盲目执行", "自动摘要更灵活也可能遗漏", "并行提速却增加协调成本"], "风控 Agent 需要完整记录，还是只需订单、原因和风险信号？", "collaboration", "协作应传递最小充分信息，并显式管理协调和隐私代价。"),
    ("异步架构", "让 Agent 在长任务中接收事件、被打断并恢复", "事件驱动通过队列、优先级、打断和状态栏提供异步行为。", "操作事件队列，比较排队、立即打断和并行策略", ["事件来自用户、工具、定时器和系统", "立即打断响应快但破坏轨迹", "恢复依赖显式状态和检查点"], "生成报告时收到立即停止退款，应该排队、打断还是并行？", "async", "异步能力来自队列、优先级、检查点和显式状态的组合。"),
]
MODULES += [
    ("感知工具", "让 Agent 看得够多，但不被信息淹没", "感知工具需要控制粒度、分页、截断可见性和多模态输出。", "为不同信息规模和模态选择返回格式、读取策略与并行方式", ["候选列表应先于全文读取", "截断要说明范围和继续方式", "只读调用适合缓存与并行"], "面对 200 页政策 PDF，应该全文、摘要还是按游标检索？", "perception", "目标不是返回最多内容，而是让关键证据可见、范围可追踪。"),
    ("执行工具", "把有副作用的行动变成可验证闭环", "执行工具会改变世界，需要授权、校验、幂等、验证与恢复。", "配置执行流程，并定位授权、重复执行和验证缺失造成的失败", ["高风险操作需要显式授权", "成功响应不等于业务结果正确", "幂等、验证和回滚支撑恢复"], "退款 API 返回 200 后，还需要验证什么才能通知用户？", "execution", "执行工具必须形成执行、验证、反馈闭环，并支持重复调用和失败恢复。"),
]

MODULES += [
    ("设计原则", "在表达形式、粒度与参数保真之间权衡", "专用工具、Skill、粒度、描述和参数结构共同影响准确率与可靠性。", "调节设计参数，并解释准确率、上下文成本、可调试性与安全性的变化", ["高频能力适合专用工具，长尾流程适合 Skill", "过粗隐藏过程，过细增加编排负担", "清晰描述与保真参数减少猜测"], "退款能力应该是一个工具，还是拆成查询、校验、退款、通知？", "design", "好的接口让模型少猜、系统可验证，并保留演进空间。"),
    ("工具生态", "MCP 统一连接之后，如何解决工具选择爆炸", "MCP 降低连接成本，却不会自动解决上千工具的发现、信任与冲突。", "比较全量注入、分层目录、语义搜索与 Skills 按需加载", ["标准化连接不等于解决选择", "工具定义会占用上下文并制造干扰", "发现还要考虑来源可信度和行为差异"], "接入 20 个 MCP 服务器后，怎样只暴露当前任务所需工具？", "mcp", "MCP 让工具可连接；发现与信任策略才让工具真正可选择。"),
]
