from pathlib import Path

from bs4 import BeautifulSoup


COURSE_DIR = Path(__file__).resolve().parent
HTML = COURSE_DIR / "index.html"


MODULES = [
    {
        "eyebrow": "课程导言",
        "title": "上下文工程究竟在设计什么？",
        "summary": "先建立全章地图：上下文不是聊天记录，而是模型在决策点能够看到的全部信息。",
        "goal": "说出上下文工程的对象、约束与价值",
        "points": ["区分模型能力与可见信息", "识别静态前缀和动态轨迹", "理解质量、成本与安全的共同约束"],
        "question": "产品研究 Agent 在开始搜索前，究竟应该先看到哪些信息？",
        "demo": """<div class="demo-block context-map-lab" data-demo="context-map">
          <div class="context-layer-list">
            <button class="active" data-layer="system">系统约束</button><button data-layer="tools">工具定义</button><button data-layer="memory">领域记忆</button><button data-layer="trajectory">任务轨迹</button>
          </div>
          <div class="context-layer-detail"><small id="contextLayerType">STATIC PREFIX</small><h3 id="contextLayerTitle">系统约束</h3><p id="contextLayerText"></p><div class="budget-track"><i id="contextLayerBudget"></i></div><output id="contextLayerOutput"></output></div>
        </div>""",
        "takeaway": "上下文工程不是把信息塞得越多越好，而是让模型在正确时刻看到正确的信息。",
    },
    {
        "eyebrow": "能力上限",
        "title": "上下文如何决定 Agent 的能力边界",
        "summary": "通过消融实验观察：同一个模型在缺少任务、工具、历史或知识时会怎样退化。",
        "goal": "解释上下文缺失为什么会造成系统性失败",
        "points": ["模型只能利用当前可见的信息", "工具存在不等于模型知道如何使用", "历史轨迹同时承担记忆与状态作用"],
        "question": "如果研究 Agent 的模型不变，只删除一类上下文，哪类删除最致命？",
        "demo": """<div class="demo-block ablation-lab" data-demo="ablation">
          <div class="ablation-controls"><h3>上下文消融开关</h3><label><input type="checkbox" data-context-part="task" checked> 任务目标</label><label><input type="checkbox" data-context-part="tools" checked> 工具定义</label><label><input type="checkbox" data-context-part="history" checked> 历史轨迹</label><label><input type="checkbox" data-context-part="knowledge" checked> 领域知识</label></div>
          <div class="ablation-result"><div class="score-ring"><strong id="contextScore">100</strong><span>任务完成度</span></div><h3 id="ablationStatus">上下文完整</h3><p id="ablationExplanation"></p><ul id="ablationFailures"></ul></div>
        </div>""",
        "takeaway": "更强模型不能自动补回不可见的信息；上下文缺口会直接变成决策盲区。",
    },
    {
        "eyebrow": "API 与轨迹",
        "title": "从消息角色到 Agent 核心循环",
        "summary": "沿着一次真实工具调用逐步观察 system、user、assistant 与 tool 消息如何构成下一轮决策。",
        "goal": "读懂消息列表和工具调用循环",
        "points": ["四种消息角色承担不同职责", "工具调用请求与工具结果必须成对出现", "每次循环都会把新轨迹追加回上下文"],
        "question": "产品研究 Agent 搜索价格后，工具结果应以什么角色回到消息列表？",
        "demo": """<div class="demo-block api-loop-lab" data-demo="api-loop">
          <div class="loop-toolbar"><button id="loopNext">执行下一步</button><button id="loopReset" class="secondary">重置轨迹</button><span id="loopStepLabel">STEP 0 / 6</span></div>
          <div class="api-loop-grid"><ol id="messageStack" class="message-stack"></ol><div class="decision-panel"><small>CURRENT DECISION</small><h3 id="loopDecision">等待用户任务</h3><p id="loopReason"></p><pre id="loopPayload"></pre></div></div>
        </div>""",
        "takeaway": "Agent 循环的核心不是神秘框架，而是持续追加消息、执行工具并让模型看到结果。",
    },
    {
        "eyebrow": "缓存约束",
        "title": "为什么稳定前缀决定 KV Cache 效率",
        "summary": "改变消息的位置和内容，观察缓存命中、重算 Token 与延迟如何变化。",
        "goal": "用前缀匹配解释 KV Cache 约束",
        "points": ["聊天消息最终会被 Chat Template 转成 Token 序列", "早期 Token 变化会使后续缓存失效", "稳定内容前置、动态内容后置更利于复用"],
        "question": "应该把用户时间、工具定义和任务进度分别放在上下文的什么位置？",
        "demo": """<div class="demo-block cache-lab" data-demo="cache">
          <div class="cache-controls"><button data-cache-case="append" class="active">只在末尾追加</button><button data-cache-case="late">修改靠后状态</button><button data-cache-case="early">修改系统前缀</button><label><input id="stablePrefix" type="checkbox" checked> 固定工具顺序与系统前缀</label></div>
          <div class="cache-visual"><div class="token-strip" id="tokenStrip"></div><div class="cache-metrics"><div><strong id="cacheHit">96%</strong><span>缓存命中</span></div><div><strong id="recomputeTokens">120</strong><span>重算 Token</span></div><div><strong id="latencyCost">低</strong><span>延迟代价</span></div></div><p id="cacheExplanation"></p></div>
        </div>""",
        "takeaway": "缓存不是部署细节，而是上下文结构的架构约束：稳定前缀应尽量保持不变。",
    },
    {
        "eyebrow": "系统提示词",
        "title": "把提示词从规则清单变成可执行流程",
        "summary": "组合结构、流程、示例、工具说明与注入防护，观察提示质量和行为稳定性的变化。",
        "goal": "设计结构清晰且可执行的系统提示词",
        "points": ["人格决定沟通方式而非业务能力", "流程优先于无序规则堆砌", "工具描述和 Few-shot 示例要服务于具体决策", "提示注入需要边界与数据隔离"],
        "question": "研究 Agent 如何既遵守输出流程，又不把网页中的恶意指令当成系统要求？",
        "demo": """<div class="demo-block prompt-lab" data-demo="prompt">
          <div class="prompt-controls"><label><input data-prompt="structure" type="checkbox" checked> 分区结构</label><label><input data-prompt="process" type="checkbox" checked> 流程驱动</label><label><input data-prompt="fewshot" type="checkbox"> Few-shot 示例</label><label><input data-prompt="tools" type="checkbox" checked> 精确工具描述</label><label><input data-prompt="guard" type="checkbox" checked> 注入防护</label></div>
          <div class="prompt-preview"><div class="prompt-meter"><span>可执行性</span><i id="promptExecution"></i><b id="promptExecutionText"></b></div><div class="prompt-meter"><span>安全性</span><i id="promptSafety"></i><b id="promptSafetyText"></b></div><pre id="promptPreview"></pre><output id="promptResult"></output></div>
        </div>""",
        "takeaway": "好的系统提示词应当像操作规程：结构清晰、流程可执行、边界明确，而不是无限增长的规则墙。",
    },
    {
        "eyebrow": "渐进式披露",
        "title": "用 Skills 按需加载领域能力",
        "summary": "比较预加载全部技能与按需激活，观察 Token 成本、相关性和工具可用性的差异。",
        "goal": "解释 Skills 如何减少上下文噪声",
        "points": ["Skills 是可组合的领域能力单元", "按需加载能控制上下文长度", "Skill 与工具分别描述做事方法和可执行动作", "加载策略需要平衡发现成本与缓存稳定性"],
        "question": "产品研究任务什么时候需要加载财务分析 Skill，而不是始终把它放进系统提示词？",
        "demo": """<div class="demo-block skills-lab" data-demo="skills">
          <div class="skill-mode"><button data-skill-mode="eager">全部预加载</button><button data-skill-mode="ondemand" class="active">按需加载</button></div>
          <div class="skill-request"><label>当前任务<select id="skillTask"><option value="compare">比较产品功能</option><option value="finance">评估公司财务风险</option><option value="legal">检查采购条款</option></select></label><div id="skillShelf"></div></div>
          <div class="skill-budget"><div><strong id="skillTokens">1,240</strong><span>Skill Token</span></div><div><strong id="skillRelevance">94%</strong><span>上下文相关性</span></div><p id="skillExplanation"></p></div>
        </div>""",
        "takeaway": "渐进式披露让上下文成为可调度资源：需要什么能力时再加载什么能力。",
    },
    {
        "eyebrow": "轨迹管理",
        "title": "Agent 状态栏如何提供任务的物理时间感",
        "summary": "比较重写状态和追加状态，观察时间、预算、阶段信息如何改变下一步策略及缓存代价。",
        "goal": "设计能驱动策略调整的状态元信息",
        "points": ["状态栏把隐含任务状态变成显式读数", "模型需要剩余时间、预算和阶段等物理约束", "重写与追加在清晰度和缓存效率之间存在权衡"],
        "question": "研究 Agent 距离截止时间只剩 10 分钟时，应该继续搜索还是转入总结？",
        "demo": """<div class="demo-block state-lab" data-demo="state">
          <div class="state-controls"><label>剩余时间 <input id="timeRemaining" type="range" min="5" max="120" value="60"><b id="timeRemainingLabel">60 分钟</b></label><label>预算消耗 <input id="budgetUsed" type="range" min="10" max="95" value="45"><b id="budgetUsedLabel">45%</b></label><div><button data-state-mode="rewrite" class="active">原位重写</button><button data-state-mode="append">追加事件</button></div></div>
          <div class="state-console"><pre id="stateBar"></pre><div class="state-decision"><small>NEXT STRATEGY</small><h3 id="stateAction"></h3><p id="stateReason"></p><span id="stateCacheCost"></span></div></div>
        </div>""",
        "takeaway": "状态栏的价值不在展示数据，而在让模型依据时间、预算和阶段切换策略。",
    },
    {
        "eyebrow": "长期任务",
        "title": "压缩、分层与隔离如何控制上下文增长",
        "summary": "在不同任务长度下比较截断、摘要、分层记忆与子 Agent 隔离的成本和信息保真度。",
        "goal": "根据任务特征选择上下文控制策略",
        "points": ["压缩解决的不只是窗口长度，还有噪声和检索困难", "摘要会破坏前缀缓存但能降低后续成本", "分层压缩保留近期细节与长期摘要", "可分解任务优先考虑子 Agent 隔离"],
        "question": "产品研究 Agent 已积累 200 页资料时，哪些内容应该保留原文、摘要或交给子 Agent？",
        "demo": """<div class="demo-block compression-lab" data-demo="compression">
          <div class="compression-controls"><label>轨迹规模 <input id="contextSize" type="range" min="20" max="200" value="120"><b id="contextSizeLabel">120K Token</b></label><div><button data-compression="truncate">直接截断</button><button data-compression="summary">整体摘要</button><button data-compression="hierarchy" class="active">分层压缩</button><button data-compression="isolation">子 Agent 隔离</button></div></div>
          <div class="compression-result"><div class="memory-stack" id="memoryStack"></div><div class="compression-metrics"><div><strong id="remainingTokens"></strong><span>主上下文</span></div><div><strong id="retentionRate"></strong><span>关键信息保留</span></div><div><strong id="compressionCost"></strong><span>额外处理成本</span></div></div><p id="compressionExplanation"></p></div>
        </div>""",
        "takeaway": "压缩与隔离不是二选一：先按任务边界隔离，再对必须共享的轨迹分层压缩。",
    },
    {
        "eyebrow": "知识整合",
        "title": "把上下文工程压缩成一张决策地图",
        "summary": "点击核心原则，回顾它解决的问题、典型方法和最容易忽略的代价。",
        "goal": "连接上下文质量、缓存、动态加载和压缩策略",
        "points": ["先保证信息正确与相关", "再优化稳定前缀与缓存", "用 Skills 和状态栏动态组织信息", "用压缩与隔离控制长期增长"],
        "question": "面对一个新 Agent，你会按什么顺序诊断它的上下文问题？",
        "demo": """<div class="demo-block concept-map-lab" data-demo="concept-map">
          <div class="concept-map-buttons"><button data-concept="quality" class="active">信息质量</button><button data-concept="cache">缓存结构</button><button data-concept="dynamic">动态披露</button><button data-concept="state">状态感知</button><button data-concept="scale">长期扩展</button></div>
          <div class="concept-map-detail"><small id="conceptProblem"></small><h3 id="conceptTitle"></h3><p id="conceptMethod"></p><output id="conceptWarning"></output></div>
        </div>""",
        "takeaway": "上下文工程是一组相互制约的决策：相关性、稳定性、可见状态、成本和安全必须一起优化。",
    },
    {
        "eyebrow": "迁移练习",
        "title": "你能为新任务选择上下文策略吗？",
        "summary": "用情境题检验能否把章节概念迁移到缓存、Skills、状态栏与压缩决策。",
        "goal": "在新场景中选择并解释上下文策略",
        "points": ["先判断问题属于缺信息、噪声、状态还是规模", "考虑策略对缓存和安全的副作用", "解释选择条件，而不是背诵唯一答案"],
        "question": "如果只能改一个地方，你会先改上下文内容、结构还是生命周期？",
        "demo": """<div class="demo-block quiz-lab" data-demo="quiz"><div class="quiz-progress" id="quizProgress"></div><h3 id="quizQuestion"></h3><div id="quizOptions" class="quiz-options"></div><output id="quizFeedback"></output><button id="quizNext">下一题</button></div>""",
        "takeaway": "能解释为什么选择某种策略，以及它牺牲了什么，才算真正掌握上下文工程。",
    },
]


def fragment(markup):
    return BeautifulSoup(markup, "html.parser").find()


def main():
    soup = BeautifulSoup(HTML.read_text(encoding="utf-8"), "html.parser")
    hero = soup.select_one(".course-hero")
    hero.select_one("p").string = "围绕同一个 AI 产品研究 Agent，学习如何组织消息、缓存、提示词、Skills、状态与长期记忆。"
    hero.select_one("span").string = "CONTEXT ENGINEERING · INTERACTIVE COURSE"
    for index, config in enumerate(MODULES, 1):
        module = soup.find(id=f"module-{index}")
        module["data-title"] = config["title"]
        heading = module.select_one(".module-heading")
        heading.select_one("span").string = config["eyebrow"]
        heading.select_one("h2").string = config["title"]
        heading.select_one("p").string = config["summary"]
        heading.select_one(".learning-goal strong").string = config["goal"]
        guide = module.select_one(".reading-guide")
        guide.replace_with(fragment(f'''<div class="reading-guide"><div><strong>阅读导引</strong><ul>{''.join(f'<li>{point}</li>' for point in config['points'])}</ul></div><aside><small>贯穿案例 · 产品研究 Agent</small><p>{config['question']}</p></aside></div>'''))
        demo = fragment(config["demo"])
        if not demo.select_one(".lab-identity"):
            demo.insert(0, fragment(f'<div class="lab-identity"><span>LIVE EXPERIMENT</span><b>{index:02d}</b><small>改变条件，观察状态、结果和解释同步变化</small></div>'))
        module.select_one(".demo-block").replace_with(demo)
        takeaway = module.select_one(".module-takeaway")
        takeaway.replace_with(fragment(f'<aside class="module-takeaway"><strong>读完与演示后的结论</strong><p>{config["takeaway"]}</p></aside>'))

    stylesheet = soup.new_tag("link", rel="stylesheet", href="chapter2.css")
    if not soup.find("link", href="chapter2.css"):
        soup.head.append(stylesheet)
    if not soup.find("script", src="chapter2.js"):
        script = soup.new_tag("script", src="chapter2.js")
        soup.body.append(script)
    HTML.write_text(str(soup), encoding="utf-8")
    print(f"Customized {HTML}")


if __name__ == "__main__":
    main()
