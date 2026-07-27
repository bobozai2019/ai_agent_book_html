const root=document.documentElement;
const article=document.querySelector('#article');
const headings=[...article.querySelectorAll('h2,h3')];
const toc=document.querySelector('#toc');
const toast=document.querySelector('#toast');
const concepts={
  llm:'<strong>LLM 是决策内核。</strong>它负责理解目标、分解任务、选择下一步，并判断结果是否满足要求。',
  context:'<strong>上下文决定 Agent 此刻能看见什么。</strong>环境、历史、记忆、知识和任务进度都会改变模型的判断。',
  tools:'<strong>工具把语言变成行动。</strong>搜索、代码执行、文件操作、浏览器和外部 API 让 Agent 真正影响环境。'
};
const anatomyScenarios={
  research:{label:'研究报告',request:'调研 AI Agent 的发展趋势，并输出有来源的结论。',context:['用户目标','已有对话','领域资料','当前进度'],llm:['拆分研究问题','判断来源质量','发现证据缺口','组织最终结论'],tools:['网页搜索','页面阅读','数据计算','报告写入'],result:'一份结构化、可追溯的研究报告'},
  coding:{label:'修复代码',request:'定位登录接口报错的根因，修复后运行测试。',context:['代码仓库','错误日志','项目规范','测试状态'],llm:['阅读调用链','提出根因假设','规划最小修改','检查回归风险'],tools:['读取文件','编辑代码','运行测试','查看终端'],result:'通过测试且解释清楚的代码修复'},
  travel:{label:'规划旅行',request:'规划三天城市旅行，兼顾天气、预算和兴趣。',context:['旅行日期','预算范围','个人偏好','历史选择'],llm:['识别约束条件','比较候选路线','安排时间顺序','处理计划冲突'],tools:['地图查询','天气查询','价格搜索','日程创建'],result:'一份符合个人约束的可执行行程'}
};

function notify(message){
  toast.textContent=message;toast.classList.add('show');
  clearTimeout(notify.timer);notify.timer=setTimeout(()=>toast.classList.remove('show'),1800);
}

function decorateArticle(){
  [...article.querySelectorAll('h3')].filter(h=>h.textContent.trim().startsWith('实验')).forEach(heading=>{
    const section=document.createElement('section');section.className='experiment-section';
    const badge=document.createElement('span');badge.className='experiment-badge';badge.textContent='HANDS-ON LAB';
    heading.parentNode.insertBefore(section,heading);section.append(badge,heading);
    let node=section.nextSibling;
    while(node&&!(node.nodeType===1&&['H2','H3'].includes(node.tagName))){const next=node.nextSibling;section.append(node);node=next}
  });
  article.querySelectorAll('img').forEach(image=>{image.loading='lazy';image.decoding='async'});
}

function setupToc(){
  const fragment=document.createDocumentFragment();
  headings.forEach(heading=>{
    const link=document.createElement('a');link.href=`#${heading.id}`;
    link.textContent=heading.textContent.replace('#','').trim();link.className=`level-${heading.tagName.slice(1)}`;link.dataset.target=heading.id;fragment.append(link);
  });
  toc.append(fragment);
}

function setupAgentAnatomy(){
  const anchor=article.querySelector('#agent-llm');if(!anchor)return;
  const lab=document.createElement('section');lab.className='anatomy-lab';
  lab.innerHTML=`
    <div class="anatomy-head"><div><span class="anatomy-kicker">INTERACTIVE MODEL</span><h3>拆开一个 Agent，看看信息如何流动</h3><p>选择任务场景，再点击组件查看它在任务中的具体职责。</p></div><div class="scenario-tabs"><button class="active" data-scenario="research">研究报告</button><button data-scenario="coding">修复代码</button><button data-scenario="travel">规划旅行</button></div></div>
    <div class="request-strip"><span>USER REQUEST</span><strong id="anatomyRequest"></strong></div>
    <div class="anatomy-board">
      <svg class="anatomy-links" viewBox="0 0 760 360" preserveAspectRatio="none" aria-hidden="true"><path class="link-context" d="M190 180 C250 180 260 180 315 180"/><path class="link-tools" d="M445 180 C500 180 510 180 570 180"/><path class="link-result" d="M380 245 C380 275 380 285 380 318"/><circle class="flow-dot dot-context" r="5"/><circle class="flow-dot dot-tools" r="5"/><circle class="flow-dot dot-result" r="5"/></svg>
      <button class="anatomy-node anatomy-context" data-part="context"><span class="node-glyph">◉</span><small>01 · PERCEPTION</small><strong>上下文</strong><em>Agent 看见的一切</em><b>眼睛</b></button>
      <button class="anatomy-node anatomy-llm active" data-part="llm"><span class="node-glyph">◎</span><small>02 · REASONING</small><strong>LLM</strong><em>理解、规划与判断</em><b>大脑</b></button>
      <button class="anatomy-node anatomy-tools" data-part="tools"><span class="node-glyph">↗</span><small>03 · ACTION</small><strong>工具</strong><em>对环境采取行动</em><b>手脚</b></button>
      <div class="anatomy-result"><small>RESULT</small><strong id="anatomyResult"></strong></div>
    </div>
    <div class="anatomy-bottom"><div class="part-inspector"><span id="partRole">大脑 · 决策内核</span><h4 id="partTitle">LLM 在当前任务中做什么？</h4><div class="part-chips" id="partChips"></div><p id="partExplanation">LLM 不保存全部事实，也不亲自操作外部系统；它根据上下文决定下一步调用哪个工具。</p></div><div class="trace-panel"><div class="trace-head"><span>执行轨迹</span><button id="runAnatomy">▶ 播放任务</button></div><ol id="anatomyTrace"><li data-part="context"><b>1</b><span>读取任务与环境</span></li><li data-part="llm"><b>2</b><span>规划下一步行动</span></li><li data-part="tools"><b>3</b><span>调用工具改变环境</span></li><li data-part="llm"><b>4</b><span>观察结果并形成答案</span></li></ol></div></div>
    <div class="rl-map"><span>切换成 RL 视角</span><div><button data-part="context"><small>STATE / OBSERVATION</small><strong>上下文</strong></button><i>→</i><button data-part="llm"><small>POLICY</small><strong>LLM</strong></button><i>→</i><button data-part="tools"><small>ACTION</small><strong>工具</strong></button></div></div>`;
  anchor.insertAdjacentElement('afterend',lab);
  const descriptions={
    context:{role:'眼睛 · 状态与观察',title:'上下文让 Agent 看到了什么？',text:'上下文把任务目标、环境状态、记忆和知识组织成模型当前可见的信息。'},
    llm:{role:'大脑 · 决策内核',title:'LLM 在当前任务中做什么？',text:'LLM 根据上下文进行判断和规划，决定下一步使用哪个工具以及何时结束任务。'},
    tools:{role:'手脚 · 行动空间',title:'工具让 Agent 能做什么？',text:'工具把决策转化为搜索、读取、计算、编辑或调用外部系统等实际动作。'}
  };
  let scenario='research',running=false;
  const activatePart=part=>{
    const data=anatomyScenarios[scenario],description=descriptions[part];
    lab.querySelectorAll('.anatomy-node[data-part],.rl-map [data-part]').forEach(node=>node.classList.toggle('active',node.dataset.part===part));
    lab.querySelector('#partRole').textContent=description.role;lab.querySelector('#partTitle').textContent=description.title;lab.querySelector('#partExplanation').textContent=description.text;
    lab.querySelector('#partChips').innerHTML=data[part].map(item=>`<span>${item}</span>`).join('');
  };
  const activateScenario=name=>{
    scenario=name;const data=anatomyScenarios[name];
    lab.querySelectorAll('[data-scenario]').forEach(button=>button.classList.toggle('active',button.dataset.scenario===name));
    lab.querySelector('#anatomyRequest').textContent=data.request;lab.querySelector('#anatomyResult').textContent=data.result;
    lab.querySelectorAll('#anatomyTrace li').forEach(item=>item.classList.remove('active','done'));activatePart('llm');
  };
  lab.addEventListener('click',event=>{const part=event.target.closest('[data-part]');const tab=event.target.closest('[data-scenario]');if(part)activatePart(part.dataset.part);if(tab)activateScenario(tab.dataset.scenario)});
  lab.querySelector('#runAnatomy').addEventListener('click',async event=>{
    if(running)return;const button=event.currentTarget;running=true;lab.classList.add('running');button.textContent='运行中…';
    const steps=[...lab.querySelectorAll('#anatomyTrace li')];steps.forEach(step=>step.classList.remove('active','done'));
    for(const step of steps){activatePart(step.dataset.part);step.classList.add('active');await new Promise(resolve=>setTimeout(resolve,900));step.classList.remove('active');step.classList.add('done')}
    lab.classList.remove('running');button.textContent='↻ 再次播放';running=false;
  });
  activateScenario('research');
}

function setupAgentComposition(){
  const anchor=article.querySelector('#agent-llm');if(!anchor)return;
  const lab=document.createElement('section');lab.className='composition-lab';lab.dataset.view='compose';
  lab.innerHTML=`
    <div class="composition-head"><div><span class="composition-kicker">SYSTEM COMPOSITION</span><h3>Agent 不是一个中心，而是三个组件组成的系统</h3><p>先看组成关系，再切换到运行关系，观察三个组件如何协作。</p></div><div class="composition-controls"><div class="view-switch"><button class="active" data-view="compose">组成关系</button><button data-view="runtime">运行关系</button></div><div class="scenario-tabs"><button class="active" data-scenario="research">研究报告</button><button data-scenario="coding">修复代码</button><button data-scenario="travel">规划旅行</button></div></div></div>
    <div class="request-strip"><span>USER REQUEST</span><strong id="compositionRequest"></strong></div>
    <div class="agent-system-shell">
      <div class="system-shell-head"><div><span>AGENT SYSTEM</span><small>一个完整 Agent 的系统边界</small></div><button id="assembleAgent">↻ 演示组装</button></div>
      <div class="system-formula">
        <button class="system-module module-context" data-part="context"><span class="module-order">01</span><span class="module-icon">◉</span><small>PERCEPTION</small><strong>上下文</strong><em>环境 · 记忆 · 知识 · 状态</em><b>眼睛</b></button>
        <span class="formula-operator operator-plus">+</span><span class="runtime-arrow arrow-one">→</span>
        <button class="system-module module-llm active" data-part="llm"><span class="module-order">02</span><span class="module-icon">◎</span><small>REASONING</small><strong>LLM</strong><em>理解 · 规划 · 判断 · 决策</em><b>大脑</b></button>
        <span class="formula-operator operator-plus">+</span><span class="runtime-arrow arrow-two">→</span>
        <button class="system-module module-tools" data-part="tools"><span class="module-order">03</span><span class="module-icon">↗</span><small>ACTION</small><strong>工具</strong><em>搜索 · 计算 · 编辑 · 调用</em><b>手脚</b></button>
      </div>
      <div class="composition-summary"><span>三个等权组件</span><i>共同组成</i><strong>一个可以感知、决策并行动的 Agent</strong></div>
      <div class="runtime-feedback"><span>OBSERVATION</span><i>工具执行结果重新进入上下文，驱动下一轮决策</i><b>↩</b></div>
      <div class="system-output"><small>当前场景的最终产物</small><strong id="compositionResult"></strong></div>
    </div>
    <div class="composition-bottom">
      <div class="part-inspector"><span id="compositionRole">大脑 · 决策内核</span><h4 id="compositionTitle">LLM 在当前任务中做什么？</h4><div class="part-chips" id="compositionChips"></div><p id="compositionExplanation"></p></div>
      <div class="trace-panel"><div class="trace-head"><span>运行轨迹</span><button id="runComposition">▶ 播放运行过程</button></div><ol id="compositionTrace"><li data-step-part="context"><b>1</b><span>读取任务、记忆和环境状态</span></li><li data-step-part="llm"><b>2</b><span>理解目标并规划下一步</span></li><li data-step-part="tools"><b>3</b><span>调用工具对环境采取行动</span></li><li data-step-part="context"><b>4</b><span>工具结果写回新的上下文</span></li><li data-step-part="llm"><b>5</b><span>判断是否继续或输出答案</span></li></ol></div>
    </div>
    <div class="rl-map"><span>对应到强化学习中的概念</span><div><button data-part="context"><small>STATE / OBSERVATION</small><strong>上下文</strong></button><i>→</i><button data-part="llm"><small>POLICY</small><strong>LLM</strong></button><i>→</i><button data-part="tools"><small>ACTION</small><strong>工具</strong></button></div></div>`;
  anchor.insertAdjacentElement('afterend',lab);
  const descriptions={
    context:{role:'眼睛 · 状态与观察',title:'上下文让 Agent 看到了什么？',text:'上下文负责保存和组织当前决策所需的信息。工具产生的新结果，也会进入上下文并成为下一轮决策的依据。'},
    llm:{role:'大脑 · 决策内核',title:'LLM 在当前任务中做什么？',text:'LLM 读取上下文，理解目标并决定下一步行动。它负责选择工具和判断任务是否已经完成。'},
    tools:{role:'手脚 · 行动空间',title:'工具让 Agent 能做什么？',text:'工具把模型的决策转化为实际动作，例如搜索、读取、计算、编辑代码或调用外部服务。'}
  };
  let scenario='research',running=false;
  const activatePart=part=>{
    const data=anatomyScenarios[scenario],description=descriptions[part];
    lab.querySelectorAll('.system-module[data-part],.rl-map [data-part]').forEach(node=>node.classList.toggle('active',node.dataset.part===part));
    lab.querySelector('#compositionRole').textContent=description.role;lab.querySelector('#compositionTitle').textContent=description.title;lab.querySelector('#compositionExplanation').textContent=description.text;
    lab.querySelector('#compositionChips').innerHTML=data[part].map(item=>`<span>${item}</span>`).join('');
  };
  const assemble=()=>{lab.classList.remove('assembling');void lab.offsetWidth;lab.classList.add('assembling');setTimeout(()=>lab.classList.remove('assembling'),900)};
  const setView=view=>{
    lab.dataset.view=view;lab.querySelectorAll('[data-view]').forEach(button=>button.classList.toggle('active',button.dataset.view===view));
    if(view==='compose')assemble();
  };
  const activateScenario=name=>{
    scenario=name;const data=anatomyScenarios[name];
    lab.querySelectorAll('[data-scenario]').forEach(button=>button.classList.toggle('active',button.dataset.scenario===name));
    lab.querySelector('#compositionRequest').textContent=data.request;lab.querySelector('#compositionResult').textContent=data.result;
    lab.querySelectorAll('#compositionTrace li').forEach(item=>item.classList.remove('active','done'));activatePart('llm');
  };
  lab.addEventListener('click',event=>{const part=event.target.closest('[data-part]');const tab=event.target.closest('[data-scenario]');const view=event.target.closest('[data-view]');if(part)activatePart(part.dataset.part);if(tab)activateScenario(tab.dataset.scenario);if(view)setView(view.dataset.view)});
  lab.querySelector('#assembleAgent').addEventListener('click',()=>{setView('compose');assemble()});
  lab.querySelector('#runComposition').addEventListener('click',async event=>{
    if(running)return;const button=event.currentTarget;running=true;setView('runtime');lab.classList.add('running');button.textContent='运行中…';
    const steps=[...lab.querySelectorAll('#compositionTrace li')];steps.forEach(step=>step.classList.remove('active','done'));
    for(const step of steps){activatePart(step.dataset.stepPart);step.classList.add('active');await new Promise(resolve=>setTimeout(resolve,780));step.classList.remove('active');step.classList.add('done')}
    lab.classList.remove('running');button.textContent='↻ 再次播放';running=false;
  });
  activateScenario('research');assemble();
}

function setupConcepts(){
  const detail=document.querySelector('#conceptDetail');
  const activate=name=>{
    detail.innerHTML=concepts[name];
    document.querySelectorAll('.concept-card').forEach(card=>card.classList.toggle('active',card.dataset.concept===name));
  };
  document.querySelectorAll('[data-concept]').forEach(control=>control.addEventListener('click',()=>{
    activate(control.dataset.concept);
    if(control.classList.contains('orbit-node'))document.querySelector('#conceptStage').scrollIntoView({behavior:'smooth'});
  }));
  activate('llm');
}

function updateReading(){
  const height=document.documentElement.scrollHeight-innerHeight;
  const ratio=height>0?Math.min(1,Math.max(0,scrollY/height)):0;
  const percent=Math.round(ratio*100);
  document.querySelector('#progressBar').style.width=`${percent}%`;
  document.querySelector('#sidebarProgress').style.width=`${percent}%`;
  document.querySelector('#progressText').textContent=`${percent}%`;
  localStorage.setItem('agent-chapter-progress',String(scrollY));
  let active=headings[0];for(const heading of headings)if(heading.getBoundingClientRect().top<=150)active=heading;
  if(!active)return;
  toc.querySelectorAll('a').forEach(link=>link.classList.toggle('active',link.dataset.target===active.id));
  document.querySelector('#currentSection').textContent=active.textContent.replace('#','').trim();
  document.querySelector('#currentHint').textContent=active.tagName==='H3'?'正在深入一个关键概念。':'正在进入新的知识模块。';
}

function setupReact(){
  const button=document.querySelector('#runReact');const steps=[...document.querySelectorAll('#reactSteps li')];let running=false;
  button.addEventListener('click',async()=>{
    if(running)return;running=true;button.firstChild.textContent='运行中 ';steps.forEach(step=>step.classList.remove('active','done'));
    for(const step of steps){step.classList.add('active');await new Promise(resolve=>setTimeout(resolve,750));step.classList.remove('active');step.classList.add('done')}
    button.firstChild.textContent='再次运行 ';running=false;
  });
}

function setupControls(){
  root.dataset.theme=localStorage.getItem('agent-theme')||'dark';
  const theme=document.querySelector('#themeToggle');const sync=()=>theme.textContent=root.dataset.theme==='dark'?'☀':'☾';sync();
  theme.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';localStorage.setItem('agent-theme',root.dataset.theme);sync()});
  let size=Number(localStorage.getItem('agent-font-size')||17);
  const applySize=()=>{size=Math.min(22,Math.max(14,size));root.style.setProperty('--article-size',`${size}px`);localStorage.setItem('agent-font-size',String(size))};applySize();
  document.querySelector('#fontIncrease').onclick=()=>{size++;applySize()};document.querySelector('#fontDecrease').onclick=()=>{size--;applySize()};
  document.querySelector('#focusToggle').onclick=()=>{document.body.classList.toggle('focus-mode');notify(document.body.classList.contains('focus-mode')?'已进入专注模式':'已退出专注模式')};
  const sidebar=document.querySelector('#sidebar');document.querySelector('#mobileMenu').onclick=()=>sidebar.classList.add('open');document.querySelector('#sidebarClose').onclick=()=>sidebar.classList.remove('open');toc.onclick=()=>sidebar.classList.remove('open');
  document.querySelector('#resumeButton').onclick=()=>{const saved=Number(localStorage.getItem('agent-chapter-progress')||0);scrollTo({top:saved||article.offsetTop,behavior:'smooth'})};
  document.querySelector('#backToTop').onclick=()=>scrollTo({top:0,behavior:'smooth'});
}

function setupQuiz(){
  document.querySelector('#quizOptions').addEventListener('click',event=>{
    const option=event.target.closest('button');if(!option)return;
    document.querySelectorAll('#quizOptions button').forEach(button=>button.classList.remove('correct','wrong'));
    const correct=option.dataset.correct==='true';option.classList.add(correct?'correct':'wrong');
    document.querySelector('#quizResult').textContent=correct?'回答正确：模型负责决策，上下文提供信息，工具执行行动。':'再想一想：Agent 需要能思考、能看见，也能采取行动。';
  });
}

decorateArticle();setupToc();setupAgentComposition();setupConcepts();setupReact();setupControls();setupQuiz();updateReading();
addEventListener('scroll',updateReading,{passive:true});addEventListener('resize',updateReading);
if(location.hash){const target=document.getElementById(decodeURIComponent(location.hash.slice(1)));target?.scrollIntoView();setTimeout(()=>target?.scrollIntoView(),150)}
