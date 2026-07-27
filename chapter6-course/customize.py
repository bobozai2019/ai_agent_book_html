from pathlib import Path
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parent
HTML=ROOT/'index.html'
ROWS=[
('评估总览','为什么 Agent 改进必须从评估开始','区分模型瓶颈与 Harness 缺陷，把直觉调参变成可复现决策。','用模型替换与组件消融定位主要瓶颈',['评估模型与 Harness 的组合体','模型替换区分两类瓶颈','消融测量组件真实贡献','升级前检查任务内回归'],'成功率下降时，应先换模型还是检查工具与反馈循环？','先定位瓶颈，再决定换模型还是改 Harness。','diagnosis'),
('完整样例','从任务到结论：跑通一次可复现评估','沿航班改签任务观察环境、执行、验证和轨迹分析。','复述自动评估的完整执行链路',['从一致初始状态开始','记录观察、行动和工具结果','验证状态与沟通要求','失败轨迹必须可回放'],'改签成功但未告知差价和确认号，应该判成功吗？','同时验证最终状态与沟通要求。','run'),
('评估环境','为工具调用与人机交互搭建可信环境','比较业务状态、工具反馈与渐进式用户模拟。','为不同任务选择合适环境形态',['状态任务需要重置隔离','工具参数需要 Schema 校验','错误反馈必须可操作','用户信息应渐进透露'],'改签需要数据库修改和用户逐步表达偏好，应有哪些组件？','环境要兼顾真实、可控、可验证与可调试。','environment'),
('任务数据集','设计能测出真实能力的任务分布','调节难度、可验证性、覆盖度和泄漏风险。','审查任务描述、分布与质量控制',['描述约束来源时间格式','难度应分层覆盖','成功条件可机器验证','参数化降低泄漏风险'],'若九成都是简单查询，高分能代表复杂改签能力吗？','数据分布决定评估结论能代表什么。','dataset'),
('指标体系','用多层指标拆解成功率背后的原因','调整成功、可靠、效率和安全权重，观察排名变化。','建立结果、过程与成本结合的指标树',['成功率衡量最终结果','过程指标解释成败','Pass@k 与 Pass^k 不同','成本时延安全决定可用性'],'高成功率但多次重试且偶尔越权，适合上线吗？','指标选择就是价值选择。','metrics'),
('自动裁判','让 LLM-as-a-Judge 更稳定、更可校准','比较量表、配对与总分，注入位置和长度偏差。','识别并降低自动评分偏差',['量表拆成可观察维度','配对比绝对评分稳定','顺序和长度会污染判断','人工样本用于校准'],'怎样减少 Judge 因文风或顺序产生的偏差？','Judge 是需要校准的测量仪器。','judge'),
('模型选型','在质量、成本与延迟之间做模型选择','设置业务约束，比较单模型与难度路由方案。','用任务内评估完成模型选型',['公开榜单不能替代自有数据','Token 工具重试共同构成成本','关注尾延迟与回归','路由改善帕累托前沿'],'强模型超预算时，应降级全部还是只路由复杂任务？','最强模型不一定是最优产品方案。','selection'),
('统计显著性','区分真实提升与随机波动','改变样本量和提升幅度，观察置信区间与决策。','判断分数上涨是否足以支持发布',['小样本变化可能是噪声','配对样本控制任务差异','置信区间描述不确定性','统计显著不等于业务显著'],'五十个任务上从 80% 到 84%，足以证明新版更好吗？','把效应、样本与业务价值一起判断。','stats'),
('可观测性','从总分下钻到单条失败轨迹','回放工具链，用轨迹、延迟和 Token 定位根因。','从聚合指标追踪到可行动根因',['总分提示问题存在','轨迹显示问题位置','错误分组发现系统模式','日志遵循隐私最小化'],'失败是规划错误、工具超时，还是修改后没有验证？','观测要缩短从异常到根因的路径。','trace'),
('改进闭环','把 Benchmark 报告转化为改进路线图','从失败簇提出假设、选择改动并检查回归。','把结果转化为可验证工程假设',['先按失败模式分簇','改动对应可证伪假设','优先高影响低成本项','提升后检查其他切片'],'四成失败来自漏问偏好，应改提示词、工具还是模拟器？','报告必须变成假设、实验与回归检查。','roadmap'),
('生产基础设施','用消融、A/B 与特性开关测量贡献','组合内部与外部开关，区分机制指标和目标指标。','设计安全在线实验基础设施',['消融测量边际贡献','A/B 检查业务目标','双层开关解耦能力与行为','保留灰度与回滚'],'记忆提高召回却降低满意度，应如何判断是否保留？','特性工作不等于用户结果更好。','flags'),
('仿真训练','在保真度、覆盖度与成本之间设计仿真','调节用户真实性、随机化与噪声，观察迁移差距。','解释仿真如何连接评估与后训练',['保留决策相关结构','随机化提高覆盖','过度噪声会降低信号','防止奖励投机'],'模拟用户永远配合，上线后会怎样？','用适度保真与随机化提高真实迁移。','simulation'),
('知识整合','把评估体系连接成一个工程闭环','点击环境、数据、裁判、分析与迭代，回顾证据链。','完整描述评估系统闭环',['环境决定在哪里测','数据决定测什么','指标决定怎么判','分析决定如何改'],'若只能补一块设施，优先解决不可复现还是不可解释？','任何一层薄弱都会让最终决策失真。','system'),
('迁移练习','你能为新的 Agent 评估问题做决策吗？','用情境题迁移本章方法。','解释评估决策的依据与代价',['定位证据链缺口','用受控变量判断因果','检查质量成本与风险','把答案转成下一次实验'],'分数上涨但线上投诉增加，你会先验证什么？','能构造可信证据，才算掌握评估。','quiz')]

def frag(x): return BeautifulSoup(x,'html.parser').find()
def main():
    soup=BeautifulSoup(HTML.read_text(encoding='utf-8'),'html.parser');mods=soup.select('.course-module')
    if len(mods)!=len(ROWS): raise SystemExit('模块数量与脚手架不一致')
    hero=soup.select_one('.hero-system');hero.clear();hero.append(frag('<div class="eval-hero"><small>EVALUATION FLYWHEEL</small><h3>证据如何推动 Agent 演化</h3><div><b>环境</b><i>→</i><b>任务</b><i>→</i><b>测量</b><i>→</i><b>分析</b><i>→</i><b>改进</b></div><p>贯穿案例：为航空客服 Agent 建立从离线任务到生产迭代的评估体系。</p></div>'))
    for no,(m,row) in enumerate(zip(mods,ROWS),1):
        eyebrow,title,summary,goal,points,question,takeaway,kind=row;m['data-title']=title;m['data-short']=eyebrow;m['data-description']=summary
        h=m.select_one('.module-heading');h.select_one('span').string=eyebrow;h.select_one('h2').string=title;h.select_one('p').string=summary;h.select_one('.learning-goal strong').string=goal
        guide=f'<div class="lesson-introduction reading-guide"><article class="concept-brief"><span>01 · 阅读导引</span><h3>先带着四个线索阅读</h3><ul>{"".join(f"<li>{p}</li>" for p in points)}</ul></article><aside class="case-brief"><span>贯穿案例 · 航空客服 Agent</span><p>{question}</p><div><small>阅读时重点思考</small><strong>哪一项证据能把猜测变成结论？</strong></div></aside></div>'
        m.select_one('.reading-guide').replace_with(frag(guide))
        lab=f'<div class="demo-block chapter6-lab" data-lab="{kind}"><div class="lab-identity"><span>LIVE EXPERIMENT</span><b>{no:02d}</b><small>改变条件，观察过程、指标、失败模式与解释</small></div><div class="lab-workspace"><div class="lab-loading">正在装配本节专属实验…</div></div><div class="lab-fallback"><button>运行实验</button><button>注入失败</button><button>重置</button><input type="range" min="0" max="100" value="50" aria-label="实验参数"></div></div>'
        m.select_one('.demo-block').replace_with(frag(lab));m.select_one('.module-takeaway').replace_with(frag(f'<aside class="module-takeaway"><strong>读完与演示后的迁移结论</strong><p>{takeaway}</p></aside>'))
    if not soup.find('link',href='chapter6.css'):soup.head.append(soup.new_tag('link',rel='stylesheet',href='chapter6.css'))
    if not soup.find('script',src='chapter6.js'):soup.body.append(soup.new_tag('script',src='chapter6.js'))
    HTML.write_text(str(soup),encoding='utf-8');print(f'Customized {len(ROWS)} modules')
if __name__=='__main__':main()
