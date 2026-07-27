from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path(__file__).resolve().parent
SOURCE = ROOT / "book" / "chapter10.md"
SKILL = Path(r"C:\Users\MECHREVO\.codex\skills\interactive-learning-html")
SCAFFOLD = SKILL / "scripts" / "scaffold_course.py"

MODULES = [
    {
        "goal": "建立多 Agent 协作的整体图景，理解群体智能不是 Agent 数量的简单相加。",
        "guide": ["单 Agent 受能力边界和上下文窗口限制", "群体收益来自分工、并行与新信息", "协调机制决定集体能力能否涌现", "增加成员也会同步增加成本与冲突"],
        "case": "贯穿案例：让一组 Agent 为一家机器人公司完成市场研究、产品方案、实现审查和发布决策。",
        "question": "增加 Agent 数量时，为什么系统质量可能先升后降？",
        "lab": "assembly",
        "title": "群体智能装配台",
        "desc": "改变成员数量、专业差异和协调强度，观察集体收益与协作开销。",
        "takeaway": "多 Agent 的价值来自互补信息与有效组织；人数本身既不是能力，也不是质量保证。",
    },
    {
        "goal": "用上下文共享方式与协作拓扑两个维度，对多 Agent 架构进行分类。",
        "guide": ["共享上下文依靠轨迹继承进行隐式协调", "不共享上下文依靠文件、消息或参数显式通信", "工作流、管理者和去中心化是不同拓扑", "两个维度组合后才能得到完整架构"],
        "case": "研究、实现、审查三个角色需要决定看同一份完整记录，还是只交换结构化交付物。",
        "question": "信息连续性、隔离性和扩展性之间如何取舍？",
        "lab": "taxonomy",
        "title": "双维架构分类器",
        "desc": "组合上下文模式与协作拓扑，查看协调方式、优势和主要风险。",
        "takeaway": "先决定信息如何流动，再决定权力和任务如何组织；不要只用 Agent 数量描述架构。",
    },
    {
        "goal": "判断何时多 Agent 真正优于单 Agent，并把性能收益与成本放在同一张账上。",
        "guide": ["纯文本内部辩论未必引入新信息", "并行搜索、独立工具和真实环境反馈更可能产生增益", "协调成本会吞噬简单任务的收益", "预算意识比盲目增加步骤更重要"],
        "case": "团队在单专家深入研究与多个专家并行调查之间选择执行方案。",
        "question": "这个任务是否允许不同执行者获得彼此原先不知道的新证据？",
        "lab": "choice",
        "title": "单 Agent / 多 Agent 选择器",
        "desc": "调节任务复杂度、新信息、并行度和协调成本，比较两种方案。",
        "takeaway": "多 Agent 的核心优势是并行获得新信息和隔离不同工作流，而不是重复同一种推理。",
    },
    {
        "goal": "理解共享上下文下的多阶段角色转换，以及完整记忆带来的连续性与干扰。",
        "guide": ["阶段切换会改变系统提示词、工具集和职责", "完整轨迹让后续角色保留细节", "角色边界可成为质量门控点", "过长历史会引入注意力稀释和角色惯性"],
        "case": "同一会话依次扮演需求分析师、开发者和审查员，完成产品功能交付。",
        "question": "继承全部记忆时，怎样避免前一角色的思维惯性污染后一角色？",
        "lab": "shared",
        "title": "共享轨迹角色接力",
        "desc": "逐阶段推进工作流，注入历史噪声并观察上下文负载和角色专注度。",
        "takeaway": "共享上下文适合强连续任务，但需要阶段摘要、角色重置和上下文预算控制。",
    },
    {
        "goal": "掌握不共享上下文时的文件、结构化参数和消息总线通信机制。",
        "guide": ["独立上下文提高隔离性和模块化", "显式接口决定信息是否完整可解析", "共享文件适合大型持久产物", "消息总线适合异步并行与动态协调"],
        "case": "研究 Agent、代码 Agent 与审查 Agent 在不同会话中交换规格、文件和状态事件。",
        "question": "当 Agent 看不到彼此思考过程时，交付物需要包含哪些契约信息？",
        "lab": "isolated",
        "title": "显式通信路由器",
        "desc": "切换通信通道、数据契约和重试策略，观察交付质量与耦合程度。",
        "takeaway": "不共享上下文不是少传信息，而是把隐式记忆改造成可验证、可版本化的接口。",
    },
    {
        "goal": "识别共享文件并发冲突与错误级联放大，并用防护机制切断传播路径。",
        "guide": ["并发写入会产生覆盖和语义冲突", "上游错误可能被多个下游 Agent 同时放大", "锁、版本、验证和停止信号作用在不同环节", "失败演练应显示错误如何传播"],
        "case": "多个 Agent 同时修改发布计划，其中一个错误结论开始向下游任务扩散。",
        "question": "系统应在写入、传播、执行还是汇总阶段阻断错误？",
        "lab": "failure",
        "title": "协作故障注入器",
        "desc": "注入并发冲突或级联错误，再启用锁、验证器与熔断器观察恢复。",
        "takeaway": "多 Agent 把局部错误变成系统性风险；必须设计冲突检测、验证门和可撤销传播。",
    },
    {
        "goal": "理解记忆、反思、计划与通信如何形成 Agent 社会中的涌现行为。",
        "guide": ["个体记忆让经历跨时间积累", "反思把事件压缩为可迁移经验", "计划让行为围绕长期目标组织", "通信与激励决定合作、竞争和信息扩散"],
        "case": "一座小镇中的研究者、商家、工程师和居民围绕机器人展会形成协作网络。",
        "question": "哪些局部规则会促进合作，哪些规则会制造回音室或投机行为？",
        "lab": "society",
        "title": "Agent 社会沙盘",
        "desc": "调节记忆、通信密度和激励一致性，观察合作率、创新和极化。",
        "takeaway": "Agent 社会的宏观秩序来自个体记忆、信息网络与激励规则的共同作用。",
    },
    {
        "goal": "把本章概念压缩为一套可执行的多 Agent 系统设计检查表。",
        "guide": ["先验证任务是否需要多个 Agent", "再选择上下文与拓扑", "明确通信契约、预算和停止条件", "最后用失败注入与成本评估验收"],
        "case": "为机器人公司组装最终协作架构，并在上线前完成风险审查。",
        "question": "你的设计是否解释了信息、任务、权力、成本和错误如何流动？",
        "lab": "summary",
        "title": "多 Agent 架构组装器",
        "desc": "选择任务、上下文、拓扑、通信和护栏，生成设计评审摘要。",
        "takeaway": "架构设计的重点不是“用了几个 Agent”，而是让新信息可靠地产生、传递、验证和停止。",
    },
    {
        "goal": "把分类、选型、通信与安全原则迁移到陌生场景，并解释决策依据。",
        "guide": ["先判断是否存在可并行的新信息来源", "再评估上下文连续性与隔离需求", "识别最可能的协调失败", "答案需要包含验证和停止机制"],
        "case": "面对软件排障、医疗研究、内容审查和市场协商等新任务，选择合适协作方案。",
        "question": "你能否不依赖章节术语提示，重建完整决策链？",
        "lab": "quiz",
        "title": "迁移决策挑战",
        "desc": "完成情境题，系统按架构依据、风险识别和护栏设计给出反馈。",
        "takeaway": "真正掌握多 Agent，是能从任务的信息结构推导组织结构，而不是套用固定框架。",
    },
]

LABS = {
"assembly": '''<div class="control-grid"><label>Agent 数量 <output id="agentCountValue">4</output><input id="agentCount" type="range" min="1" max="10" value="4"></label><label>专业差异 <output id="diversityValue">70%</output><input id="diversity" type="range" min="0" max="100" value="70"></label><label>协调强度 <output id="coordinationValue">65%</output><input id="coordination" type="range" min="0" max="100" value="65"></label><label class="check"><input id="externalEvidence" type="checkbox" checked> 可访问独立外部证据</label></div><div class="assembly-stage" id="assemblyAgents"></div><div class="metric-grid" id="assemblyMetrics"></div><p class="causal" id="assemblyExplain"></p><button type="button" id="assemblyReset">重置配置</button>''',
"taxonomy": '''<div class="choice-row"><button type="button" data-context="shared">共享上下文</button><button type="button" data-context="isolated">不共享上下文</button></div><div class="choice-row"><button type="button" data-topology="workflow">顺序工作流</button><button type="button" data-topology="manager">管理者模式</button><button type="button" data-topology="peer">去中心化</button></div><div class="architecture-card"><small id="taxonomyCode"></small><h3 id="taxonomyName"></h3><div class="flow-map" id="taxonomyFlow"></div><div class="metric-grid" id="taxonomyMetrics"></div><p id="taxonomyExplain"></p><p class="warning" id="taxonomyRisk"></p></div>''',
"choice": '''<div class="control-grid"><label>任务复杂度 <output id="complexityValue"></output><input id="complexity" type="range" min="1" max="10" value="7"></label><label>新信息潜力 <output id="noveltyValue"></output><input id="novelty" type="range" min="0" max="100" value="75"></label><label>可并行程度 <output id="parallelValue"></output><input id="parallel" type="range" min="0" max="100" value="70"></label><label>协调成本 <output id="overheadValue"></output><input id="overhead" type="range" min="0" max="100" value="35"></label></div><div class="compare-board"><div><small>SINGLE AGENT</small><strong id="singleScore"></strong><i id="singleBar"></i></div><div><small>MULTI AGENT</small><strong id="multiScore"></strong><i id="multiBar"></i></div></div><div class="decision-card"><small>系统建议</small><h3 id="choiceVerdict"></h3><p id="choiceExplain"></p><p class="warning" id="choiceCost"></p></div>''',
"shared": '''<div class="lab-actions"><button type="button" id="sharedNext">推进阶段</button><button type="button" id="sharedReplay">自动重放</button><button type="button" id="sharedReset">重置</button><label><input id="sharedNoise" type="checkbox"> 注入历史噪声</label><label><input id="sharedSummary" type="checkbox" checked> 阶段摘要压缩</label></div><div class="role-pipeline" id="sharedPipeline"></div><div class="context-meter"><span>上下文负载</span><i id="contextLoad"></i><strong id="contextValue"></strong></div><div class="trace-panel"><ol id="sharedTrace"></ol><p id="sharedExplain"></p></div>''',
"isolated": '''<div class="choice-row"><button type="button" data-channel="params">结构化参数</button><button type="button" data-channel="files">共享文件</button><button type="button" data-channel="bus">消息总线</button></div><div class="control-grid compact"><label class="check"><input id="schemaContract" type="checkbox" checked> 强制 Schema 契约</label><label class="check"><input id="retryPolicy" type="checkbox" checked> 启用确认与重试</label><label class="check"><input id="messageLoss" type="checkbox"> 模拟消息丢失</label></div><button type="button" id="sendHandoff">发送交付物</button><button type="button" id="clearHandoff">清空日志</button><div class="message-route" id="messageRoute"></div><div class="trace-panel"><ol id="messageLog"></ol><p id="isolatedExplain"></p></div>''',
"failure": '''<div class="choice-row"><button type="button" data-failure="conflict">并发写入冲突</button><button type="button" data-failure="cascade">错误级联放大</button></div><div class="control-grid compact"><label class="check"><input id="versionGuard" type="checkbox"> 乐观锁 / 版本检查</label><label class="check"><input id="qualityGate" type="checkbox"> 下游质量验证</label><label class="check"><input id="circuitBreaker" type="checkbox"> 熔断与全员停止</label></div><div class="lab-actions"><button type="button" id="injectFailure">注入故障</button><button type="button" id="failureReset">恢复初始状态</button></div><div class="failure-map" id="failureMap"></div><div class="metric-grid" id="failureMetrics"></div><p class="causal" id="failureExplain"></p>''',
"society": '''<div class="control-grid"><label>记忆深度 <output id="memoryValue"></output><input id="memoryDepth" type="range" min="0" max="100" value="70"></label><label>通信密度 <output id="communicationValue"></output><input id="communicationDensity" type="range" min="0" max="100" value="60"></label><label>激励一致性 <output id="incentiveValue"></output><input id="incentiveAlignment" type="range" min="0" max="100" value="65"></label><label class="check"><input id="reflectionEnabled" type="checkbox" checked> 启用反思压缩</label></div><div class="society-grid" id="societyGrid"></div><div class="metric-grid" id="societyMetrics"></div><div class="lab-actions"><button type="button" id="societyTick">推进一天</button><button type="button" id="societyAuto">模拟一周</button><button type="button" id="societyReset">重置社会</button></div><p class="causal" id="societyExplain"></p>''',
"summary": '''<div class="builder-grid"><label>任务类型<select id="builderTask"><option value="research">并行研究</option><option value="delivery">连续交付</option><option value="negotiation">多方协商</option></select></label><label>上下文<select id="builderContext"><option value="isolated">独立上下文</option><option value="shared">共享上下文</option></select></label><label>拓扑<select id="builderTopology"><option value="manager">管理者</option><option value="workflow">工作流</option><option value="peer">去中心化</option></select></label><label>通信<select id="builderChannel"><option value="bus">消息总线</option><option value="file">共享文件</option><option value="trajectory">完整轨迹</option></select></label></div><div class="choice-row guard-row"><button type="button" data-guard="schema">Schema 验证</button><button type="button" data-guard="version">版本控制</button><button type="button" data-guard="budget">预算分配</button><button type="button" data-guard="stop">停止信号</button></div><div class="architecture-card"><small>DESIGN REVIEW</small><h3 id="builderTitle"></h3><div class="flow-map" id="builderFlow"></div><ul id="builderChecklist"></ul><p class="warning" id="builderRisk"></p></div>''',
"quiz": '''<div class="quiz-head"><span id="quizProgress"></span><strong id="quizScore"></strong></div><h3 id="quizQuestion"></h3><div class="quiz-options" id="quizOptions"></div><p class="causal" id="quizFeedback">先独立判断，再查看因果解释。</p><div class="lab-actions"><button type="button" id="quizNext">下一题</button><button type="button" id="quizReset">重新挑战</button></div>''',
}


def replace_inner(tag, html: str) -> None:
    tag.clear()
    fragment = BeautifulSoup(html, "html.parser")
    for child in list(fragment.contents):
        tag.append(child)


def lab_shell(index: int, item: dict) -> str:
    return f'''<div class="lab-identity"><span>LIVE EXPERIMENT</span><b>{index:02d}</b><div><strong>{item["title"]}</strong><small>{item["desc"]}</small></div></div><div class="chapter10-lab" data-lab="{item["lab"]}">{LABS[item["lab"]]}</div>'''


def customize() -> None:
    path = OUTPUT / "index.html"
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    modules = soup.select(".course-module")
    if len(modules) != len(MODULES):
        raise RuntimeError(f"Expected {len(MODULES)} modules, found {len(modules)}")

    soup.head.append(soup.new_tag("link", rel="stylesheet", href="chapter10.css"))
    soup.head.append(soup.new_tag("link", rel="stylesheet", href="chapter10-hero.css"))
    soup.body.append(soup.new_tag("script", src="chapter10.js"))

    hero = soup.select_one(".hero-system")
    replace_inner(hero, '''<div class="evolution-title"><small>MULTI-AGENT SYSTEM</small><strong>协作能力形成链</strong></div><div class="agent-system-map"><div><b>01</b><strong>新信息</strong><span>独立观察与工具</span></div><i>→</i><div><b>02</b><strong>组织</strong><span>角色与拓扑</span></div><i>→</i><div><b>03</b><strong>通信</strong><span>轨迹、文件、消息</span></div><i>→</i><div><b>04</b><strong>验证</strong><span>门控、停止、恢复</span></div></div><div class="system-foundation"><span>设计目标</span><strong>群体收益 ＞ 协调成本 + 错误放大 + 计算开销</strong></div>''')

    for index, (module, item) in enumerate(zip(modules, MODULES), 1):
        module["data-short"] = item["goal"][:18]
        module.select_one(".learning-goal strong").string = item["goal"]
        guide = "".join(f"<li>{point}</li>" for point in item["guide"])
        replace_inner(module.select_one(".concept-brief"), f'<span>01 · 阅读导引</span><h3>先建立判断框架，再阅读原文</h3><p>{item["goal"]}</p><ul>{guide}</ul>')
        replace_inner(module.select_one(".case-brief"), f'<span>贯穿案例</span><p>{item["case"]}</p><div><small>阅读时重点思考</small><strong>{item["question"]}</strong></div>')
        demo = module.select_one(".demo-block")
        demo.attrs.pop("data-demo-placeholder", None)
        replace_inner(demo, lab_shell(index, item))
        replace_inner(module.select_one(".module-takeaway"), f'<small>TRANSFER TAKEAWAY</small><strong>迁移结论</strong><p>{item["takeaway"]}</p>')

    path.write_text(str(soup), encoding="utf-8")


def scaffold() -> None:
    command = [sys.executable, str(SCAFFOLD), str(SOURCE), "--output", str(OUTPUT), "--title", "Chapter 10 · 多 Agent 协作", "--course-label", "AI Agent 交互课程 · Chapter 10", "--hero-title", "从单体智能走向", "--hero-emphasis", "协作系统与 Agent 社会", "--description", "通过共享上下文、显式通信、组织拓扑、失败注入与社会模拟，建立多 Agent 系统的设计判断框架。", "--sidebar-title", "多 Agent 协作", "--sidebar-description", "正文优先 · 系统实验 · 迁移复盘"]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    scaffold()
    customize()
    print(f"Built {OUTPUT / 'index.html'} with {len(MODULES)} modules")
