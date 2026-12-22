(()=>{
 const labels={supply:'粮草',morale:'士气',health:'军中健康',navy:'水战能力',trust:'民心',order:'政局稳定'};
 const actions={
 attack:{title:'挥师渡江',cost:18,desc:'争取军事主动，但水战训练与伤病状况决定风险。',effects:{morale:4,health:-12,trust:-6},words:/进攻|攻打|渡江|出兵|开战|南征|征讨/},
 rest:{title:'暂缓进军，休养军士',cost:9,desc:'换取恢复与整顿的时间，对手也能借机备战。',effects:{health:18,morale:5,navy:2},words:/休养|休整|休息|疗养|暂缓|撤军|退兵|治疗|军医|伤兵|防疫|隔离|饮水/},
 train:{title:'操练水军，整备舟师',cost:14,desc:'积累水战经验，训练期间持续消耗粮草。',effects:{navy:24,health:3},words:/训练|操练|水军|水师|造船|战船/},
 diplomacy:{title:'遣使交涉，争取缓冲',cost:8,desc:'缓和敌意，盟约能否持久仍取决于利益。',effects:{trust:11,order:6,morale:-3},words:/外交|谈判|谈和|议和|使者|遣使|结盟|联姻|孙权|联盟/},
 supply:{title:'整顿运输，补充军粮',cost:0,desc:'补足军需，也会增加征运与地方负担。',effects:{supply:35,trust:-5,morale:3},words:/补给|粮草|运输|军粮|屯田|粮食|后勤|筹粮/},
 govern:{title:'安置流民，减轻征役',cost:10,desc:'修复地方秩序；短期收入和可征调人数会减少。',effects:{trust:17,order:9,health:3},words:/安民|流民|减税|民生|百姓|治理|减轻|征役|安置|赈济/},
 succession:{title:'明确继承，约束派系',cost:6,desc:'减少权力交接的不确定性，也触动既有利益。',effects:{order:20,morale:-4,trust:3},words:/继承|继位|接班|储君|派系|世子/},
 legacy:{title:'修制度，留书与人',cost:8,desc:'将个人经验变为制度，为后继者留下余地。',effects:{order:10,trust:10,morale:2},words:/制度|教育|学堂|人才|书|文化|传承|史官|遗产/}
 };
 const chapters=[
 {year:208,season:'建安十三年 · 深秋',title:'江风未定',lead:'北方军士走到了陌生的江边。对岸灯火连成一线，战报上的优势，能否变成水上的胜势？',question:'今夜，你准备如何部署？',choices:['attack','rest','train'],hint:'与军医、水军校尉交谈，比较“兵多”与“能战”的区别。'},
 {year:209,season:'架空纪年 · 次年春',title:'远征的代价',lead:'胜败的消息散去，粮车仍要上路。长江两岸开始为你的决定付账。',question:'有限的资源，先投向哪里？',choices:['supply','rest','diplomacy'],hint:'向军需官询问补给，了解等待也有代价。'},
 {year:211,season:'架空纪年 · 三年后',title:'土地与人心',lead:'军队能够占据城池，人心却不会随军令迁移。地方士人与流民带着不同的诉求来到营中。',question:'如何让秩序在战后扎根？',choices:['govern','supply','legacy'],hint:'与江边居民交谈，从百姓的立场再看同一场战争。'},
 {year:215,season:'架空纪年 · 七年后',title:'天下的边界',lead:'诸方都在重新衡量彼此。旧日的盟约与仇怨，成为今天谈判的筹码。',question:'下一步，是扩张，还是稳固？',choices:['diplomacy','attack','train'],hint:'打开见闻手册，回顾你留下的军力与民心。'},
 {year:218,season:'架空纪年 · 十年后',title:'身后的权柄',lead:'你已年长。能够在你面前保持沉默的人，未必会在你离开后相安无事。',question:'如何安排身后的权力？',choices:['succession','govern','legacy'],hint:'稳定来自规则与认可，单纯的威望无法传给下一代。'},
 {year:220,season:'架空纪年 · 人生暮年',title:'留给后来的人',lead:'又一个秋夜，江水仍流向东边。你最后能留下的，不只是版图。',question:'将最后的资源投入何处？',choices:['legacy','govern','succession'],hint:'最后一次决策与此前所有选择共同决定结局。'}
 ];
 const npcs=[
 {id:'advisor',name:'季衡',role:'随军谋士',at:[-4,-6],color:0x656d67,intro:'丞相，兵势可以算，人的心思却不能只看军报。先听几个人的话，再下决断也不迟。',note:'谋士提醒：兵力、补给、训练和政治关系共同决定行动空间。',topic:'局势'},
 {id:'navy',name:'沈砚',role:'水军校尉',at:[10,-2],color:0x435a68,intro:'岸上的阵法搬到船上，未必还管用。军士得先学会在风浪中站稳，再谈迎敌。',note:'水军校尉：陆战经验不能直接转化为水战能力。',topic:'水战'},
 {id:'medic',name:'许芷',role:'军中医者',at:[-13,-1],color:0x90866e,intro:'夜里又送来几名发热的军士。劳顿、饮水和拥挤，都需要处置。请给我一点时间与物资。',note:'军医：长途行军与伤病会削弱军队实际战斗力。具体病因在史料中并不完全明确。',topic:'伤病'},
 {id:'supply',name:'杜平',role:'军需官',at:[-12,10],color:0x8e7053,intro:'粮在账上，和粮到了军士碗里，是两回事。转运、看守和损耗，样样要人。',note:'军需官：延长驻军时间同样消耗粮草，休养不是免费的选择。',topic:'粮草'},
 {id:'civilian',name:'阿禾',role:'江边居民',at:[8,10],color:0x8c6852,intro:'大人，若再征走这批粮，村里过冬就难了。我们只盼船能出江，田还能种。',note:'江边居民：军需征发可能损害地方生计，军事与民生之间存在张力。',topic:'民生'},
 {id:'soldier',name:'赵石',role:'北地军士',at:[1,-16],color:0x69635c,intro:'我们跟着走了很远。弟兄们想立功，也怕船摇起来时，手里的刀都握不稳。',note:'普通军士：士气与身体状况不同，愿意战斗不代表具备作战条件。',topic:'士气'}
 ];
 function newGame(){return {version:1,step:0,stats:{supply:68,morale:66,health:43,navy:28,trust:45,order:60},log:[],notes:[],met:[],memories:{},delayed:[],position:[3,17],yaw:0.12,pitch:-.05};}
 function parsePlan(text){
  const raw=String(text||'').trim();if(!raw)return {ok:false,reason:'请写下你准备采取的行动。'};
  if(raw.length>400)return {ok:false,reason:'请将计划控制在 400 字以内。'};
  if(actions[raw])return {ok:true,actions:[raw]};
  if(/飞机|核弹|坦克|导弹|机枪|穿越时空|复活|凭空|变出|瞬移|无敌|无限|互联网/.test(raw))return {ok:false,reason:'现有技术、材料与组织条件无法执行这项计划。你可以尝试水军训练、补给或外交等行动。'};
  const clean=raw.replace(/(?:不要|不再|不能|禁止|不|停止|放弃|避免|暂不|暂缓)(?:立即|继续|立刻|再)?(?:进攻|攻打|渡江|出兵|开战|南征|征讨)/g,'');
  const found=Object.entries(actions).filter(([,v])=>v.words.test(clean)).map(([k])=>k);
  if(!found.length)return {ok:false,reason:'本地演示暂时无法理解这项计划。可写“训练水军”“补充粮草”“休养军士”或“派使者谈判”，也可组合两项行动。'};
  if(found.length>2)return {ok:false,reason:'一轮最多组织两项行动。请先确定当前最重要的两件事，其余留到下一阶段。'};
  if(found.includes('attack')&&found.includes('diplomacy'))return {ok:false,reason:'同时进攻与议和的具体先后不明确。请先选择本阶段的主行动，避免军令相互冲突。'};
  return {ok:true,actions:found};
 }
 function decide(s,text){
  if(s.step>=chapters.length)return {ok:false,reason:'这一生已经结束，请开启新的穿越。'};
  const p=parsePlan(text);if(!p.ok)return p;
  const cost=p.actions.reduce((n,k)=>n+actions[k].cost,0);
  if(cost>s.stats.supply)return {ok:false,reason:`计划需要 ${cost} 点粮草，当前只有 ${s.stats.supply} 点。先整顿运输、补充军粮，再组织行动。`};
  const before={...s.stats},details=[],delayedNotes=[],delta={supply:-cost-4};
  for(const event of s.delayed.filter(e=>e.due<=s.step)){for(const [k,v] of Object.entries(event.effects))delta[k]=(delta[k]||0)+v;delayedNotes.push(event.text);}
  s.delayed=s.delayed.filter(e=>e.due>s.step);
  let battle=null;
  for(const k of p.actions){
   const a=actions[k];for(const [key,v] of Object.entries(a.effects))delta[key]=(delta[key]||0)+v;
   if(k==='attack'){
    const ready=s.stats.navy*.45+s.stats.health*.3+s.stats.morale*.15+s.stats.supply*.1;
    battle=ready>=58?'advance':'retreat';
    if(battle==='retreat'){delta.health=(delta.health||0)-15;delta.morale=(delta.morale||0)-19;delta.order=(delta.order||0)-10;details.push('舟师协同不足，疲惫与伤病放大了损失。渡江行动受挫，你下令撤回。此处为规则推演，不是对真实战役过程的复刻。');}
    else{delta.order=(delta.order||0)+9;delta.morale=(delta.morale||0)+7;details.push('训练与后勤使部队保住了行动能力，你取得一处江岸据点。但敌方主力仍在，局部推进没有自动变成统一。');}
   }else if(k==='rest'){details.push('你缩减行军与操练，安排军士轮休和清理饮水点。伤病有所缓解；对岸也获得了加固防线的时间。');s.delayed.push({due:s.step+1,effects:{order:-3},text:'先前休养带来的时间窗口也被对手利用，边境压力略有上升。'});}
   else if(k==='train'){details.push('军士分批练习操舟、协同与登岸。水战能力开始改善，训练并未免除实际作战的风险。');s.delayed.push({due:s.step+1,effects:{morale:5},text:'上一阶段的操练形成经验，军士对舟上作战更有把握。'});}
   else if(k==='diplomacy'){details.push('使者带着可谈判的条件渡江。各方暂时降低敌意，换来了缓冲；军中也有人担心错过战机。');}
   else if(k==='supply'){details.push('你重整粮道、仓储和护运。粮草回到营中，沿途增加的征运却使地方不满。');}
   else if(k==='govern'){details.push('你减少征役，拨粮安置流民，并让地方参与恢复秩序。百姓开始愿意留下，但军府要承担眼前开支。');s.delayed.push({due:s.step+1,effects:{supply:8},text:'先前安置的人口开始恢复生产，地方供给有了小幅回升。'});}
   else if(k==='succession'){details.push('你公开继承与议事规则，限制私下结党。权力交接更可预期，部分旧部对受约束感到不满。');}
   else if(k==='legacy'){details.push('你将经验写入制度，留出培养人才和整理典籍的资源。成果无法立刻兑现，却能减少后继者对个人威望的依赖。');}
  }
  for(const k of Object.keys(labels))s.stats[k]=Math.max(0,Math.min(100,s.stats[k]+(delta[k]||0)));
  if(s.stats.supply<15){s.stats.morale=Math.max(0,s.stats.morale-7);details.push('粮草已接近警戒线，军中开始缩减口粮。下一阶段应优先筹粮。');}
  const title=p.actions.map(k=>actions[k].title).join('，并');
  const entry={year:chapters[s.step].year,title,actions:p.actions,details,delayedNotes,battle,changes:Object.keys(labels).map(k=>({key:k,label:labels[k],value:s.stats[k]-before[k]})).filter(x=>x.value),raw:String(text).slice(0,400)};
  s.log.push(entry);s.step++;return {ok:true,...entry};
 }
 function ending(s){
  const st=s.stats;let type='balance',title='江山未定，人间有序',body='你接受了天下尚未归一的现实，把一部分力量留给了恢复与交接。边界依然存在，更多人获得了喘息的机会。';
  if(st.health<28||st.order<30||st.supply<10){type='fracture';title='雄心之后，裂痕犹在';body='持续的压力侵蚀了军队与统治基础。你的个人威望一度遮住裂痕，身后的权力交接却更为艰难。';}
  else if(st.navy>=65&&st.order>=65&&st.morale>=50){type='frontier';title='江上立足，天下待续';body='你用准备与治理支撑军事行动，在江上取得了更稳固的位置。新的边界仍需协商，胜利并没有终结政治。';}
  else if(st.trust>=70&&st.order>=65){type='renewal';title='止戈养民，余荫渐长';body='你把恢复生产、安置人口与制度建设放在重要位置。军事扩张放缓，地方秩序与继承基础却更稳固。';}
  const deathYear=st.health>=70?224:220;
  const timelines={
   fracture:['权力交接可能激化派系冲突，地方势力争取更大自主权。','若修复失败，财政与人口损耗可能促成新一轮分裂；也可能有继任者重新整合。','多中心格局可能延续，区域文化发展更分散。无法据此确定王朝名称或疆界。'],
   frontier:['江岸据点可能改善贸易与军需，也带来更长的边境。','统一进程可能提前，也可能陷于长期对峙，关键在财政与地方认同。','南北交通和人口流动的方向可能改变，但不能推断必然形成某个帝国。'],
   renewal:['恢复生产的地方可能更愿意接受交接，制度是否持续仍取决于继任者。','较低的征役负担可能推动人口与贸易恢复，也可能被新的战争打断。','教育与地方治理的积累可能留下长远影响，其范围无法确定。'],
   balance:['较平稳的交接可能延续现有秩序，外交关系仍需重新谈判。','各方可能形成长期均衡，也可能因继承与资源争端再度开战。','多方交流可能形成不同的制度与文化路径，具体走向存在很大不确定性。']
  };
  return {type,title,body,deathYear,timeline:[...timelines[type].map((text,i)=>({year:deathYear+[10,50,200][i],span:['十年后','五十年后','二百年后'][i],text})),{year:deathYear+1000,span:'千年之后',text:'高度不确定的架空想象：你的选择也许通过制度、迁徙与记忆留下间接影响。千年之间还有无数人的选择，无法从本局准确预测。'}]};
 }
 function hydrate(raw){try{const s=JSON.parse(raw);if(s.version!==1||!Number.isInteger(s.step)||s.step<0||s.step>6||!s.stats||!Object.keys(labels).every(k=>Number.isFinite(s.stats[k])&&s.stats[k]>=0&&s.stats[k]<=100)||!Array.isArray(s.log)||s.log.length!==s.step||!Array.isArray(s.met)||!Array.isArray(s.notes)||!Array.isArray(s.delayed)||typeof s.memories!=='object'||!s.memories)return null;if(!s.log.every(l=>typeof l.title==='string'&&Array.isArray(l.actions)&&Array.isArray(l.details)&&Array.isArray(l.changes)&&Array.isArray(l.delayedNotes)))return null;if(!s.delayed.every(e=>Number.isInteger(e.due)&&e.due>=0&&e.due<=6&&typeof e.text==='string'&&e.effects&&Object.entries(e.effects).every(([k,v])=>k in labels&&Number.isFinite(v)&&Math.abs(v)<=100)))return null;if(!s.notes.every(n=>n&&typeof n.text==='string'&&typeof n.source==='string')||!s.met.every(id=>npcs.some(n=>n.id===id)))return null;if(!Object.entries(s.memories).every(([k,a])=>npcs.some(n=>n.id===k)&&Array.isArray(a)&&a.length<=12&&a.every(m=>typeof m.q==='string'&&typeof m.a==='string')))return null;const base=newGame();s.position=Array.isArray(s.position)&&s.position.length===2&&s.position.every(Number.isFinite)?s.position:base.position;s.yaw=Number.isFinite(s.yaw)?s.yaw:0;s.pitch=Number.isFinite(s.pitch)?s.pitch:0;return s;}catch{return null;}}
 function npcReply(s,id,q){
  const npc=npcs.find(n=>n.id===id);if(!npc)return '此人已离开营地。';
  const text=String(q||'').trim();const prev=s.memories[id]?.length||0;
  const last=s.log.at(-1),memory=last?`你此前下令“${last.title}”。`:'今夜的部署尚未落定。';
  let answer='';
  if(/之前|决定|命令|后来|发生|结果|记得/.test(text))answer=memory+(last?last.details[0]:'请先听军中各方的消息。');
  else if(/未来|赤壁.*(输|赢)|谁赢|结局|三国鼎立/.test(text))answer='我只能说眼前所见，往后的胜败，谁敢断言？军报也会有偏差。';
  else if(/粮|补给|运输|军需/.test(text))answer=`军粮状况是 ${s.stats.supply}/100。${s.stats.supply<30?'眼前已紧，继续耗下去恐怕军心不稳。':'眼下尚能支撑，但停一天、练一天，都要吃饭。'}这些数值是演示中的相对指标，并非史料中的实数。`;
  else if(/病|医|健康|饮水|休养|疲/.test(text))answer=`军中健康为 ${s.stats.health}/100。${s.stats.health<55?'发热与劳顿正在影响行动。清理饮水、分开安置病者、减少劳顿，至少能缓解眼前的压力。':'前期照料已有作用，但驻军密集，仍需留心伤病。'}具体病因不能只凭传闻断定。`;
  else if(/水|船|训练|渡江/.test(text))answer=`水战能力为 ${s.stats.navy}/100。${s.stats.navy<55?'许多北地军士还不适应舟楫。人数多，也不等于能在水上协同。':'操练已有积累，仍要看风浪、补给与对手的应对。'}`;
  else if(/百姓|民生|民心|征|治理/.test(text))answer=`地方认同为 ${s.stats.trust}/100。${s.stats.trust<55?'征粮征役压在人身上。请留些余粮，让流民有地方安顿。':'先前减轻负担让地方有所恢复，别让新的征发抵消了这份信任。'}`;
  else if(/继承|身后|制度|派系/.test(text))answer=`政局稳定为 ${s.stats.order}/100。威望可以让人一时服从，交接还需要被承认的规则。不同派系需要知道自己的位置。`;
  else if(/士气|军心|弟兄/.test(text))answer=`士气为 ${s.stats.morale}/100。${s.stats.morale>60?'弟兄们还有信心，但人会累，也会害怕。':'军中有些消沉，口粮、休息和可理解的命令比空话更有用。'}`;
  else if(/建议|局势|如何|怎么办|消息|情况/.test(text))answer=npc.intro+' '+memory;
  else if(/你好|您好|是谁|介绍/.test(text))answer=`在下${npc.name}，${npc.role}。${npc.intro}`;
  else return '本地演示暂时无法回答这个问题。可以询问粮草、水战、伤病、民生、继承，或“之前的决定”。正式 AI 对话尚未接入。';
  if(!s.met.includes(id)){s.met.push(id);s.notes.push({id,text:npc.note,source:npc.name+' · '+npc.role});}
  s.memories[id]??=[];s.memories[id].push({q:text.slice(0,400),a:answer});s.memories[id]=s.memories[id].slice(-12);
  return (prev&&/局势|建议/.test(text)?'我们先前谈过这些事。':'')+answer;
 }
 globalThis.Chibi={labels,actions,chapters,npcs,newGame,parsePlan,decide,ending,hydrate,npcReply};
})();
