from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path(__file__).resolve().parent
SOURCE = ROOT / "book" / "chapter7.md"
SKILL = Path(r"C:\Users\MECHREVO\.codex\skills\interactive-learning-html")
SCAFFOLD = SKILL / "scripts" / "scaffold_course.py"

MODULES = [
    {
        "goal": "建立后训练的总地图，并能解释数据、环境、评估与优化之间的依赖关系。",
        "guide": ["后训练优化的是 Agent 的决策内核", "评估定义目标，环境提供练习场", "SFT 与 RL 是互补阶段，不是二选一", "真正的瓶颈往往先出现在数据和环境"],
        "case": "贯穿案例：训练一个能检索资料、调用计算器并提交研究结论的“研究助理 Agent”。",
        "question": "如果格式、任务成功率或泛化能力不足，应该先调整哪一环？",
        "lab": "pipeline",
        "lab_title": "后训练系统装配台",
        "lab_desc": "调节基础能力、数据、环境与奖励可验证性，观察训练是否具备启动条件。",
        "takeaway": "后训练不是单一算法按钮，而是由基模、数据、环境、评估和优化共同构成的系统工程。",
    },
    {
        "goal": "区分预训练、SFT 与 RL 的训练信号、目标和能力产物。",
        "guide": ["三个阶段都更新模型参数，但监督信号不同", "预训练获得知识表征，SFT 固化可解析行为", "RL 通过结果信号探索可迁移策略", "先 SFT 后 RL 的关键是先建立可打分输出"],
        "case": "研究助理先学会语言与知识，再学会稳定输出工具调用，最后优化完整任务成功率。",
        "question": "当前失败来自“不知道”“不会按格式做”还是“策略不够好”？",
        "lab": "stages",
        "lab_title": "三阶段训练信号显微镜",
        "lab_desc": "切换训练阶段并改变输出格式稳定性，查看损失、可解析率和泛化能力。",
        "takeaway": "预训练奠基、SFT 立形、RL 求神；阶段顺序来自训练信号能否被可靠计算。",
    },
    {
        "goal": "把经典 RL 的状态—动作—奖励循环映射到现代 LLM Agent。",
        "guide": ["轨迹记录多步状态、动作和奖励", "策略决定动作，价值函数估计长期回报", "环境边界由 Agent 无法任意改变的部分定义", "LLM Agent 的动作空间通常是 token 与工具调用"],
        "case": "研究助理在网页、工具返回和中间笔记构成的环境中逐步行动。",
        "question": "一次错误搜索为何可能在若干步后才暴露代价？",
        "lab": "rl-loop",
        "lab_title": "Agent—环境轨迹播放器",
        "lab_desc": "逐步推进任务、注入延迟奖励，观察即时奖励与长期价值的差异。",
        "takeaway": "现代 Agent 仍遵循观察—行动—反馈循环，只是状态和动作变成了语言与工具交互。",
    },
    {
        "goal": "理解预训练规模、数据质量与计算预算如何共同决定后训练天花板。",
        "guide": ["后训练只能在既有表征空间内优化", "模型、数据、算力存在配比关系", "数据重复和低质量会提前耗尽收益", "基础模型不足时，后训练无法凭空创造知识"],
        "case": "研究助理需要领域知识、长文本理解与基本工具语法作为后训练起点。",
        "question": "增加训练轮次能否弥补基模从未见过的领域知识？",
        "lab": "scaling",
        "lab_title": "预训练资源配比实验",
        "lab_desc": "分配模型容量、数据质量和算力，找出限制后训练效果的短板。",
        "takeaway": "后训练是方向盘，不是发动机；基础表征和知识覆盖决定了可优化空间。",
    },
    {
        "goal": "识别 SFT 适合固化的行为，并判断示范数据质量对结果的影响。",
        "guide": ["SFT 学习输入到输出的稳定映射", "格式、协议和风格是典型 SFT 目标", "示范一致性比盲目堆量更重要", "全参微调与 LoRA 在成本和遗忘风险上不同"],
        "case": "用示范教研究助理稳定生成 JSON 工具调用和带引用的最终报告。",
        "question": "示范互相冲突时，增加数量为何可能让模型更不稳定？",
        "lab": "sft",
        "lab_title": "SFT 数据配方台",
        "lab_desc": "调节示范数量、一致性和任务多样性，观察格式稳定、记忆与遗忘风险。",
        "takeaway": "SFT 的优势是高效固化可示范行为；其上限由示范覆盖和一致性决定。",
    },
    {
        "goal": "根据任务可示范性、可验证性和分布变化选择 SFT、RL 或混合方案。",
        "guide": ["能写出高质量标准答案时优先考虑 SFT", "结果可自动验证且路径多样时 RL 更有价值", "输出尚不可解析时不能直接依赖 RL", "真实项目通常采用 SFT 冷启动加 RL 优化"],
        "case": "为研究助理的工具格式、事实正确性和多步检索策略分别选择训练方式。",
        "question": "同一个 Agent 的不同能力是否应该使用同一种训练方法？",
        "lab": "choice",
        "lab_title": "SFT / RL 决策顾问",
        "lab_desc": "设定示范成本、验证器质量和环境漂移，获得训练路线与风险解释。",
        "takeaway": "选择方法要看监督信号结构，而不是追逐算法名称；不同子能力可以采用不同路线。",
    },
    {
        "goal": "通过分布漂移实验理解 SFT 记忆映射与 RL 学习策略的差别。",
        "guide": ["训练集表现高不等于真正泛化", "SFT 容易复现训练分布中的固定映射", "RL 可在奖励约束下探索多条有效路径", "泛化收益伴随更高样本成本与训练不稳定性"],
        "case": "训练时研究任务参数固定，测试时预算、工具价格与资料结构发生变化。",
        "question": "环境参数变化后，模型是在套旧答案还是重新求解？",
        "lab": "generalization",
        "lab_title": "记忆与泛化对照赛",
        "lab_desc": "改变测试分布偏移幅度，同步比较 SFT 与 RL 的成功率和成本。",
        "takeaway": "SFT 擅长复现已见模式，RL 更可能学到可迁移策略，但泛化不是免费获得的。",
    },
    {
        "goal": "理解偏好数据、奖励模型和策略优化构成的 RLHF 链路。",
        "guide": ["人类偏好把难以写成规则的质量转成比较信号", "奖励模型学习偏好代理而非绝对真理", "标注噪声和分布外样本会扭曲奖励", "策略可能利用奖励模型漏洞产生 reward hacking"],
        "case": "标注者比较研究助理的两份报告，训练奖励模型评估帮助性与可信度。",
        "question": "奖励模型分数升高时，真实用户体验是否一定同步提升？",
        "lab": "rlhf",
        "lab_title": "偏好标注与奖励模型实验",
        "lab_desc": "选择偏好样本并调节标注噪声，观察奖励模型准确率与投机风险。",
        "takeaway": "RLHF 把人类偏好变成可优化信号，但奖励模型始终是代理，需要持续校准和审计。",
    },
    {
        "goal": "比较常见后训练算法在成本、稳定性、在线采样和适用任务上的权衡。",
        "guide": ["算法差异常体现在数据来源与更新约束", "在线 RL 能适应当前策略但采样昂贵", "离线偏好优化更简单但受数据覆盖限制", "选择算法前应先确认环境和验证器是否成熟"],
        "case": "在有限 GPU 预算下，为研究助理选择偏好对齐或在线工具策略优化方案。",
        "question": "预算、环境并行度和奖励噪声变化时，算法推荐为何会改变？",
        "lab": "algorithms",
        "lab_title": "强化学习算法竞技场",
        "lab_desc": "设置预算、在线环境与奖励噪声，对 PPO、GRPO 和 DPO 做动态评分。",
        "takeaway": "不存在普适最优算法；约束条件、数据形态和验证信号共同决定工程选择。",
    },
    {
        "goal": "建立环境保真度、数据质量、基模能力优先于算法微调的工程判断。",
        "guide": ["环境必须让成功与失败可重复测量", "高质量数据覆盖关键状态和失败边界", "算法无法修复系统性错误奖励", "先排查环境和数据，再讨论优化器细节"],
        "case": "研究助理训练环境需稳定复现网页、工具故障、权限限制和事实核验。",
        "question": "训练曲线不升时，如何定位是环境、数据还是算法问题？",
        "lab": "foundations",
        "lab_title": "训练瓶颈诊断台",
        "lab_desc": "分配改进预算并模拟环境偏差、数据污染和算法不足，查看边际收益。",
        "takeaway": "算法通常是最后一公里；环境和数据的错误会把优化引向稳定但错误的方向。",
    },
    {
        "goal": "理解多轮任务中的信用分配、奖励密度与路径约束。",
        "guide": ["终局奖励难以指出哪一步造成成败", "过程奖励提供密集指导但可能限制探索", "结果奖励允许多路径却更难学习", "RLVP 等方法奖励结果，同时惩罚不可验证路径"],
        "case": "研究助理经历规划、检索、计算、核验和写作，多步后才知道报告是否合格。",
        "question": "一次最终失败应把责任分配给哪一步，依据是什么？",
        "lab": "credit",
        "lab_title": "多轮信用分配实验",
        "lab_desc": "切换结果奖励、过程奖励与路径约束，观察学习速度、探索度和投机行为。",
        "takeaway": "奖励设计决定 Agent 学会什么路径；多轮任务要在可学性、探索空间和可验证性之间平衡。",
    },
    {
        "goal": "理解工具调用训练中的动作空间、格式约束、环境反馈与失败恢复。",
        "guide": ["工具名、参数和调用时机构成复合动作", "语法正确只是最低门槛，工具选择也要正确", "工具返回会改变后续上下文和决策", "训练环境必须覆盖超时、空结果与权限错误"],
        "case": "研究助理选择搜索、计算器或直接回答，并处理工具返回与异常。",
        "question": "一个格式合法但时机错误的工具调用应该得到什么反馈？",
        "lab": "tools",
        "lab_title": "工具调用策略调试器",
        "lab_desc": "执行多步工具轨迹，注入参数错误、空结果与恢复动作，查看奖励变化。",
        "takeaway": "工具学习是策略学习：要同时优化调用格式、工具选择、时机和错误恢复。",
    },
    {
        "goal": "理解 On-Policy Distillation 等方法如何在样本效率与策略适配间折中。",
        "guide": ["在线采样贴近当前策略但成本高", "教师信号可提高每条轨迹的信息密度", "纯蒸馏可能继承教师盲区", "混合比例应随任务难度和预算变化"],
        "case": "让强教师模型指导研究助理当前策略产生的真实失败轨迹。",
        "question": "更多教师指导为何可能降低自主探索和超越教师的机会？",
        "lab": "efficiency",
        "lab_title": "样本效率配方实验",
        "lab_desc": "调节在线采样、教师反馈和探索比例，比较成本、质量与教师依赖。",
        "takeaway": "样本效率来自更高信息密度，而不是简单减少数据；必须保留足够的策略内探索。",
    },
    {
        "goal": "把本章方法组装成一条可执行的后训练项目路线。",
        "guide": ["先定义目标与验证器，再准备环境和数据", "用 SFT 建立可解析基线", "仅在可验证收益明确时加入 RL", "持续评估泛化、成本、安全与回归"],
        "case": "为研究助理制定从基线评估到 SFT、RL、灰度部署和回归监控的路线图。",
        "question": "在给定预算和风险等级下，哪些阶段必须做，哪些可以延后？",
        "lab": "roadmap",
        "lab_title": "后训练路线规划器",
        "lab_desc": "输入任务周期、验证器成熟度、预算与风险，生成分阶段训练计划。",
        "takeaway": "可靠路线从测量开始，以回归监控结束；算法阶段必须建立在可验证基线之上。",
    },
    {
        "goal": "通过依赖消融复述全章关键关系，而不是只记住术语。",
        "guide": ["SFT 与 RL 的先后关系来自可解析性", "泛化能力、样本效率和稳定性互有代价", "奖励是目标代理，环境决定训练现实", "系统薄弱环节会限制整体效果"],
        "case": "对研究助理的完整后训练系统进行上线前依赖检查。",
        "question": "移除任一关键组件后，会出现什么可观察的失败模式？",
        "lab": "recap",
        "lab_title": "完整系统依赖消融",
        "lab_desc": "关闭基模、SFT、验证器、环境或回归评估，观察系统能力如何坍塌。",
        "takeaway": "后训练能力来自完整闭环；局部指标提升不能替代端到端任务与回归验证。",
    },
    {
        "goal": "把本章知识迁移到新的 Agent 训练问题，并为选择给出因果解释。",
        "guide": ["先判断问题属于知识、格式、策略还是评估", "再检查是否有示范、验证器和环境", "最后选择最低成本的有效干预", "回答必须包含失败风险与验证方法"],
        "case": "面对三个新项目场景，为团队选择训练方案并解释为何不选其他路线。",
        "question": "你能否在没有章节提示词的情况下重建决策框架？",
        "lab": "transfer",
        "lab_title": "迁移决策挑战",
        "lab_desc": "为陌生任务选择干预方式，系统按依据、风险和验证方案给出反馈。",
        "takeaway": "真正掌握不是记住 SFT 或 RL，而是能从监督信号与系统约束推导训练方案。",
    },
]


def lab_shell(index: int, item: dict) -> str:
    return f'''<div class="lab-identity"><span>LIVE EXPERIMENT</span><b>{index:02d}</b><div><strong>{item["lab_title"]}</strong><small>{item["lab_desc"]}</small></div></div>
<div class="chapter7-lab" data-lab="{item["lab"]}">
  <div class="lab-workspace" data-workspace><div class="lab-actions"><button type="button">运行实验</button><button type="button">重置</button></div></div>
  <div class="lab-feedback" aria-live="polite"><span>实验反馈</span><strong data-verdict>等待操作</strong><p data-explanation>改变参数后，这里会解释结果为什么变化。</p><div class="metric-row" data-metrics></div></div>
</div>'''


def replace_inner(tag, html: str) -> None:
    tag.clear()
    fragment = BeautifulSoup(html, "html.parser")
    for child in list(fragment.contents):
        tag.append(child)


def customize() -> None:
    html_path = OUTPUT / "index.html"
    soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "html.parser")
    modules = soup.select(".course-module")
    if len(modules) != len(MODULES):
        raise RuntimeError(f"Expected {len(MODULES)} modules, found {len(modules)}")

    css_link = soup.new_tag("link", rel="stylesheet", href="chapter7.css")
    soup.head.append(css_link)
    script = soup.new_tag("script", src="chapter7.js")
    soup.body.append(script)

    hero_map = soup.select_one(".hero-system")
    replace_inner(hero_map, '''<div class="evolution-title"><small>POST-TRAINING SYSTEM</small><strong>能力形成链路</strong></div>
<div class="training-map"><div><b>01</b><strong>基模</strong><span>知识与表征</span></div><i>→</i><div><b>02</b><strong>SFT</strong><span>格式与协议</span></div><i>→</i><div><b>03</b><strong>RL</strong><span>策略与泛化</span></div><i>→</i><div><b>04</b><strong>评估</strong><span>回归与迭代</span></div></div>
<div class="system-foundation"><span>共同地基</span><strong>高质量数据 · 高保真环境 · 可验证奖励</strong></div>''')

    for index, (module, item) in enumerate(zip(modules, MODULES), 1):
        module["data-short"] = item["goal"][:18]
        goal = module.select_one(".learning-goal strong")
        goal.string = item["goal"]
        concept = module.select_one(".concept-brief")
        guide_items = "".join(f"<li>{point}</li>" for point in item["guide"])
        replace_inner(concept, f'<span>01 · 阅读导引</span><h3>先建立判断框架，再阅读细节</h3><p>{item["goal"]}</p><ul>{guide_items}</ul>')
        case = module.select_one(".case-brief")
        replace_inner(case, f'<span>贯穿案例</span><p>{item["case"]}</p><div><small>阅读时重点思考</small><strong>{item["question"]}</strong></div>')
        demo = module.select_one(".demo-block")
        demo.attrs.pop("data-demo-placeholder", None)
        replace_inner(demo, lab_shell(index, item))
        takeaway = module.select_one(".module-takeaway")
        replace_inner(takeaway, f'<small>TRANSFER TAKEAWAY</small><strong>迁移结论</strong><p>{item["takeaway"]}</p>')

    html_path.write_text(str(soup), encoding="utf-8")


def scaffold() -> None:
    command = [
        sys.executable, str(SCAFFOLD), str(SOURCE), "--output", str(OUTPUT),
        "--title", "Chapter 7 · 模型后训练",
        "--course-label", "AI Agent 交互课程 · Chapter 7",
        "--hero-title", "让模型从“会回答”走向",
        "--hero-emphasis", "会行动、会优化",
        "--description", "从预训练、SFT 到强化学习，理解数据、环境、奖励与算法如何共同塑造现代 Agent。",
        "--sidebar-title", "模型后训练",
        "--sidebar-description", "正文优先 · 实验验证 · 迁移复盘",
    ]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    scaffold()
    customize()
    print(f"Customized {OUTPUT / 'index.html'} with {len(MODULES)} chapter-specific labs")

