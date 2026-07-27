from pathlib import Path
from bs4 import BeautifulSoup

COURSE_DIR=Path(__file__).resolve().parent
HTML=COURSE_DIR/'index.html'

CONFIG=[
('课程导言','多模态 Agent 在实时世界中解决什么问题？','建立语音、视觉、GUI 与机器人行动的全章地图','区分感知、推理、表达和行动四层','实时助理同时听用户、看屏幕并操作应用时，信息如何同步？',['多模态不是简单增加输入类型','实时交互要求持续感知与低延迟决策','行动结果必须重新进入观察循环']),
('语音接口','为什么语音会改变 Agent 的交互方式？','从轮次、延迟和打断理解语音接口','解释语音交互与文本交互的关键差异','用户说到一半改变需求时，Agent 应该何时停止说话？',['语音具有时间性和不可回看性','延迟会直接影响自然感','打断、停顿和语气都是信息']),
('架构地图','三种语音架构分别牺牲了什么？','比较级联、Omni 与全双工范式','根据场景解释三种架构取舍','客服、陪伴和会议助手应选择同一种架构吗？',['级联可控但链路长','Omni 统一但可解释性下降','全双工强调持续交互与并行']),
('级联流水线','误差和延迟如何沿 STT→LLM→TTS 传播？','逐步运行级联语音流水线','识别链路延迟与误差累积位置','一个专有名词在 STT 阶段识别错误后，后续会发生什么？',['模块可替换且容易调试','每层延迟相加','上游错误会污染后续决策']),
('全模态模型','统一 Token 空间带来了什么？','观察语音与文本联合建模的能力和代价','说明 Omni 模型的统一表示优势','如果模型直接理解语音情绪，还需要单独的情感识别器吗？',['统一表示减少中间信息损失','端到端延迟可能更低','控制、审计和模块替换更困难']),
('全双工交互','Agent 如何一边听、一边想、一边说？','模拟打断、重叠和反馈信号','解释全双工的并行状态机','用户插话时，Agent 应暂停、停止还是继续？',['监听与表达同时进行','需要细粒度轮次管理','错误打断和抢话会破坏体验']),
('架构决策','如何根据业务约束选择语音架构？','用决策矩阵平衡自然度、延迟、控制和成本','完成语音系统架构选型','高合规金融客服和陪伴型助手的权重有何不同？',['不存在通用最优架构','风险越高越需要可控性','自然度、延迟与成本相互制约']),
('语音合成','声音为什么会影响 Agent 的可信感？','调节速度、停顿、情绪与韵律','识别自然 TTS 的关键控制维度','同一句风险提示应该用怎样的速度和情绪表达？',['文本正确不等于表达自然','停顿和重音承载结构','声音风格需要匹配任务风险']),
('GUI 自动化','Computer Use 如何在不稳定界面中行动？','运行观察—计划—点击—验证循环','解释 GUI Agent 的闭环和脆弱点','按钮位置变化或弹窗出现时，Agent 如何恢复？',['截图是环境观察而非结构化真相','每次行动后都要验证状态','坐标漂移、遮挡和权限是常见失败点']),
('机器人操作','机器人 Agent 如何连接高层目标与实时控制？','调节感知、规划和控制频率','区分高层规划与低层闭环控制','“把杯子递给我”如何分解成安全动作？',['高层语言模型不应直接输出电机信号','控制频率远高于语言推理频率','仿真、示教与安全约束共同决定泛化']),
('知识整合','把多模态实时 Agent 压缩成一张地图','连接语音、GUI 和机器人中的共同闭环','迁移全章的实时交互原则','不同载体背后有哪些相同的观察—行动—反馈结构？',['实时系统都需要持续观察','延迟预算必须按链路分配','行动后验证与安全边界不可缺失']),
('迁移练习','你能为新的实时交互任务选择架构吗？','通过情境题检验架构判断','解释选择并指出代价','如果只能优化延迟、自然度或可控性之一，你如何决定？',['先判断任务风险和交互节奏','再选择模型与流水线边界','最后设计失败恢复和人工接管'])]

DEMOS=[
'''<div class="demo-block modality-lab"><div class="modality-grid"><button data-modality="voice">语音</button><button data-modality="vision">视觉</button><button data-modality="gui">GUI</button><button data-modality="robot">机器人</button></div><div class="modality-detail"><h3 id="modalityTitle"></h3><p id="modalityText"></p><div id="modalityFlow"></div><output id="modalityOutput"></output></div></div>''',
'''<div class="demo-block voice-budget-lab"><label>识别延迟<input id="sttLatency" type="range" min="80" max="900" value="260"><b id="sttLatencyValue"></b></label><label>推理延迟<input id="llmLatency" type="range" min="100" max="1600" value="520"><b id="llmLatencyValue"></b></label><label>合成延迟<input id="ttsLatency" type="range" min="80" max="900" value="240"><b id="ttsLatencyValue"></b></label><label><input id="bargeIn" type="checkbox" checked> 支持用户打断</label><div class="latency-result"><strong id="voiceLatencyTotal"></strong><span id="voiceNaturalness"></span><p id="voiceBudgetExplain"></p></div></div>''',
'''<div class="demo-block paradigm-lab"><div class="paradigm-buttons"><button data-paradigm="cascade">级联</button><button data-paradigm="omni">Omni</button><button data-paradigm="duplex">全双工</button></div><div class="paradigm-stage"><h3 id="paradigmName"></h3><div id="paradigmPipeline"></div><div class="metric-grid" id="paradigmMetrics"></div><output id="paradigmExplain"></output></div></div>''',
'''<div class="demo-block cascade-lab"><div class="cascade-toolbar"><button id="cascadeNext">执行下一层</button><button id="cascadeReset">重置</button><label><input id="sttError" type="checkbox"> 注入识别错误</label></div><div id="cascadePipeline" class="pipeline"></div><pre id="cascadePayload"></pre><output id="cascadeExplain"></output></div>''',
'''<div class="demo-block omni-lab"><div class="omni-controls"><label><input data-omni="words" type="checkbox" checked> 词义</label><label><input data-omni="tone" type="checkbox" checked> 语气</label><label><input data-omni="emotion" type="checkbox"> 情绪</label><label><input data-omni="noise" type="checkbox"> 环境声</label></div><div id="omniTokens" class="token-cloud"></div><div class="metric-grid"><div><strong id="omniContext"></strong><span>可用信号</span></div><div><strong id="omniControl"></strong><span>可控性</span></div></div><output id="omniExplain"></output></div>''',
'''<div class="demo-block duplex-lab"><div class="duplex-controls"><button data-duplex="normal">正常轮次</button><button data-duplex="interrupt">用户插话</button><button data-duplex="overlap">双方重叠</button><button data-duplex="backchannel">简短反馈</button></div><div class="duplex-timeline" id="duplexTimeline"></div><h3 id="duplexAction"></h3><output id="duplexExplain"></output></div>''',
'''<div class="demo-block decision-lab"><label>可控性<input id="needControl" type="range" min="1" max="5" value="4"></label><label>自然度<input id="needNatural" type="range" min="1" max="5" value="3"></label><label>低延迟<input id="needLatency" type="range" min="1" max="5" value="4"></label><label>成本敏感<input id="needCost" type="range" min="1" max="5" value="3"></label><div class="decision-result"><small>RECOMMENDATION</small><h3 id="voiceArchitecture"></h3><p id="voiceArchitectureReason"></p><div id="architectureScores"></div></div></div>''',
'''<div class="demo-block tts-lab"><label>语速<input id="speechRate" type="range" min="60" max="150" value="100"><b id="speechRateValue"></b></label><label>停顿<input id="pauseLength" type="range" min="0" max="800" value="280"><b id="pauseLengthValue"></b></label><div class="tts-emotions"><button data-emotion="neutral">中性</button><button data-emotion="warm">温暖</button><button data-emotion="urgent">紧急</button></div><div id="waveform" class="waveform"></div><output id="ttsExplain"></output></div>''',
'''<div class="demo-block gui-lab"><div class="gui-toolbar"><button id="guiNext">下一步</button><button id="guiReset">重置</button><label><input id="guiPopup" type="checkbox"> 注入弹窗</label></div><div class="gui-stage"><div id="guiScreen" class="fake-screen"></div><ol id="guiTrace"></ol></div><output id="guiExplain"></output></div>''',
'''<div class="demo-block robot-lab"><label>感知频率<input id="perceptionHz" type="range" min="1" max="30" value="10"><b id="perceptionHzValue"></b></label><label>规划频率<input id="planningHz" type="range" min="1" max="10" value="3"><b id="planningHzValue"></b></label><label>控制频率<input id="controlHz" type="range" min="20" max="200" value="100"><b id="controlHzValue"></b></label><label><input id="robotSafety" type="checkbox" checked> 碰撞与力限制</label><div class="robot-stack" id="robotStack"></div><output id="robotExplain"></output></div>''',
'''<div class="demo-block concept-lab"><div class="concept-buttons"><button data-concept="observe">持续观察</button><button data-concept="latency">延迟预算</button><button data-concept="turn">轮次管理</button><button data-concept="verify">行动验证</button><button data-concept="safety">安全接管</button></div><div class="concept-detail"><small id="conceptProblem"></small><h3 id="conceptTitle"></h3><p id="conceptMethod"></p><output id="conceptWarning"></output></div></div>''',
'''<div class="demo-block quiz-lab"><div id="quizProgress"></div><h3 id="quizQuestion"></h3><div id="quizOptions" class="quiz-options"></div><output id="quizFeedback"></output><button id="quizNext">下一题</button></div>''']

def frag(markup): return BeautifulSoup(markup,'html.parser').find()

def main():
 soup=BeautifulSoup(HTML.read_text(encoding='utf-8'),'html.parser')
 soup.select_one('.hero-system .evolution-title strong').string='实时 Agent 如何连接感知、推理与行动'
 steps=soup.select('.hero-system .evolution-step')
 for step,(title,text) in zip(steps,[('感知输入','语音、视觉与环境状态'),('实时推理','低延迟理解与策略更新'),('自然表达','语音、界面与动作反馈'),('行动闭环','GUI、机器人与结果验证')]):
  step.select_one('strong').string=title;step.select_one('span').string=text
 soup.select_one('.hero-system .evolution-result strong').string='实时多模态 Agent'
 for index,(module,config,demo) in enumerate(zip(soup.select('.course-module'),CONFIG,DEMOS),1):
  eyebrow,title,summary,goal,question,points=config
  module['data-title']=title;module['data-short']=eyebrow;module['data-description']=summary
  heading=module.select_one('.module-heading');heading.select_one('span').string=eyebrow;heading.select_one('h2').string=title;heading.select_one('p').string=summary;heading.select_one('.learning-goal strong').string=goal
  guide=frag(f'''<div class="reading-guide"><div><div class="reading-guide-kicker">01 · 阅读导引</div><strong>阅读前先抓住这些重点</strong><ul>{''.join(f'<li>{p}</li>' for p in points)}</ul></div><aside><small>贯穿案例 · 实时助理 Agent</small><p>{question}</p></aside></div>''');module.select_one('.reading-guide').replace_with(guide)
  lab=frag(demo);lab.insert(0,frag(f'<div class="lab-identity"><span>LIVE EXPERIMENT</span><b>{index:02d}</b><small>改变条件，观察实时状态、结果和解释</small></div>'));module.select_one('.demo-block').replace_with(lab)
  module.select_one('.module-takeaway p').string=points[-1]
 if not soup.find('link',href='chapter9.css'): soup.head.append(soup.new_tag('link',rel='stylesheet',href='chapter9.css'))
 if not soup.find('script',src='chapter9.js'): soup.body.append(soup.new_tag('script',src='chapter9.js'))
 HTML.write_text(str(soup),encoding='utf-8');print('Customized',HTML)

if __name__=='__main__': main()
