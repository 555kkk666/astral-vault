export const stages=['北方已定','南征天下','天下三分','关中风云','汉中争夺','樊城危局','一代枭雄']
export const places=['议事厅','丞相府','书房','军营','许都街道','战略地图','战场','宫廷']
export const source='https://zh.wikisource.org/wiki/三國志/卷01'
export const events=[
[207,2,0,'白狼山后','曹操北征乌桓，袁尚、袁熙逃往辽东，后被公孙康所杀。','屯田','募兵'],
[207,3,0,'筹议南方','北征回师，为次年南下提供了条件。','训练水军','整饬朝纲'],
[208,2,1,'荆州易主','刘表卒，刘琮继位并降曹，刘备南撤。','安抚荆州','进军'],
[208,3,1,'长江对峙','孙权与刘备联合，曹军在赤壁失利，并因疫病等因素撤退。','议和','进军'],
[209,3,2,'江陵去留','孙刘联军攻取江陵，曹仁撤退。','修筑工事','议和'],
[210,0,2,'求贤之令','曹操下令广求人才，强调举贤不拘一格。','求贤','屯田'],
[211,0,2,'关中疑兵','曹操遣钟繇等西进，引发关中诸将疑惧。','安抚关中','募兵'],
[211,2,3,'潼关对阵','马超、韩遂等与曹操对阵，后为曹操击败。','离间关中','进军'],
[212,3,3,'荀彧进谏','荀彧反对进爵国公、加九锡，卒于寿春。其死因在不同记载中有异。','整饬朝纲','扩张权位'],
[213,1,3,'魏公之议','曹操受封魏公并加九锡。','扩张权位','整饬朝纲'],
[214,3,4,'益州易主','刘备取得益州，刘璋出降。','修筑工事','求贤'],
[215,2,4,'汉中门户','曹操进兵汉中，张鲁最终归降。','进军','安抚汉中'],
[216,1,4,'魏王之议','汉帝进曹操爵为魏王。','扩张权位','整饬朝纲'],
[217,3,4,'世子之议','曹丕被立为魏太子。','立曹丕','立曹植'],
[218,2,5,'汉中相持','刘备军进攻汉中，曹操由邺赴长安。','修筑工事','募兵'],
[219,0,5,'定军山','刘备军在定军山击杀夏侯渊，曹操随后撤出汉中。','撤守','进军'],
[219,2,5,'汉水暴涨','汉水暴涨，于禁所部被淹，关羽围樊城。','援救樊城','议和'],
[219,3,5,'樊城解围','徐晃解樊城之围，孙权袭取荆州，关羽败亡。','联吴','援救樊城'],
[220,0,6,'洛阳遗令','曹操于建安二十五年正月卒于洛阳。','整饬朝纲','立曹丕']
].map(([year,season,stage,title,fact,a,b])=>({year:Number(year),season:Number(season),stage:Number(stage),title:String(title),fact:String(fact),a:String(a),b:String(b)}))
const roster=[
['荀彧','尚书令',163,212,0,'维护汉室名分','朱砂'],
['贾诩','谋士',147,223,0,'审时避险','墨紫'],
['程昱','谋臣',141,220,1,'节粮固守','茶褐'],
['曹仁','宗室将领',null,223,3,'守住城池','铁青'],
['夏侯惇','宗室将领',null,220,3,'稳定军心','赭石'],
['夏侯渊','将领',null,219,6,'争取主动','土黄'],
['张辽','将领',169,222,6,'善用机动','松绿'],
['徐晃','将领',null,227,3,'严整军纪','靛蓝'],
['许褚','近卫',null,999,1,'护卫主公','玄黑'],
['曹丕','曹操之子',187,226,7,'谋求继承','绀青'],
['曹植','曹操之子',192,232,2,'才学与声望','月白'],
['刘晔','谋士',null,234,2,'察敌谋势','黛绿'],
['商贾','许都商人',null,999,4,'减轻关税','米黄'],
['屯田户','许都百姓',null,999,4,'安心收成','草绿'],
['军使','传令官',null,999,5,'传递前线情报','暗红']
].map(([name,role,born,death,place,goal,color])=>({name:String(name),role:String(role),born:born===null?null:Number(born),death:Number(death),place:Number(place),goal:String(goal),color:String(color)}))
export function start(){
 return {v:1,i:0,loc:0,end:false,south:'未定',heir:'未定',seed:207,
 r:{grain:110,money:85,navy:12,army:72,morale:68,training:44,court:66,prestige:58,stability:63,farms:46,trade:43,talent:35,wu:42,liu:34,health:84},
 log:[] as {title:string;year:number;order:string;result:string}[],
 trust:{} as Record<string,number>,memory:{} as Record<string,{question:string;answer:string}[]>}
}
export type World=ReturnType<typeof start>
export const current=(s:World)=>events[Math.min(s.i,events.length-1)]
export const people=(s:World)=>roster.filter(p=>!(p.name==='荀彧'&&s.i>8)&&!(p.name==='夏侯渊'&&s.i>15&&s.log[15]?.result.includes('阵亡'))&&current(s).year<=p.death&&(s.trust[p.name]??65)>15)
type Stat=keyof World['r']
type Action={name:string;match:RegExp;cost:number;grain:number;effects:Partial<Record<Stat,number>>;staff:string;risk:string}
const orders:Action[]=[
{name:'屯田',match:/屯田|农业|休养|减税/,cost:4,grain:0,effects:{farms:8,stability:5},staff:'程昱',risk:'短期占用国库'},
{name:'训练水军',match:/训练水军|练水军|水军|造船/,cost:9,grain:5,effects:{navy:17,training:5},staff:'刘晔',risk:'训练耗时，船只尚需保养'},
{name:'议和',match:/议和|外交|使者|停战|联吴|结盟|联盟/,cost:4,grain:0,effects:{wu:15,stability:3},staff:'贾诩',risk:'孙权会评估自身利益'},
{name:'进军',match:/进军|出兵|南征|攻打|发动战争/,cost:6,grain:12,effects:{prestige:5,morale:-3},staff:'张辽',risk:'补给、疾疫和敌方合作影响胜败'},
{name:'安抚',match:/安抚|离间/,cost:5,grain:3,effects:{stability:7,liu:5},staff:'贾诩',risk:'地方豪强可能保留兵权'},
{name:'求贤',match:/求贤|任用|举荐/,cost:5,grain:0,effects:{talent:10,court:3},staff:'程昱',risk:'旧臣可能反对新进人才'},
{name:'整饬朝纲',match:/整饬|保汉|朝廷/,cost:3,grain:0,effects:{court:9,stability:4},staff:'刘晔',risk:'军功集团晋升放缓'},
{name:'扩张权位',match:/权位|魏王|九锡/,cost:3,grain:0,effects:{prestige:12,court:-13},staff:'曹丕',risk:'汉臣可能公开反对'},
{name:'募兵',match:/募兵|征兵/,cost:8,grain:5,effects:{army:10,stability:-3},staff:'夏侯惇',risk:'征募挤压农时'},
{name:'修筑工事',match:/修筑|撤守|固守/,cost:4,grain:4,effects:{morale:8,training:5},staff:'曹仁',risk:'让出部分战略主动'},
{name:'援救樊城',match:/援救|增援|驰援/,cost:6,grain:9,effects:{morale:5,prestige:6},staff:'徐晃',risk:'洪水和补给延误救援'},
{name:'立曹丕',match:/立曹丕|曹丕继承/,cost:0,grain:0,effects:{stability:7},staff:'曹丕',risk:'曹植一系失势'},
{name:'立曹植',match:/立曹植|曹植继承/,cost:0,grain:0,effects:{talent:6,stability:-4},staff:'曹植',risk:'曹丕一系可能反对'}
]
export function plan(s:World,input:string){
 const clauses=input.split(/[，。；、并]/)
 const actions=orders.filter(a=>clauses.some(c=>a.match.test(c)&&!/不对|不发|暂缓|取消|停止|不攻|不出|不南征/.test(c)))
 const cost=actions.reduce((sum,a)=>sum+a.cost,0),grain=actions.reduce((sum,a)=>sum+a.grain,0)
 const has=(name:string)=>actions.some(a=>a.name===name)
 const reason=s.end?'曹操篇已终局。':!actions.length||/核武|飞机|瞬移|火箭/.test(input)?'未能形成时代允许的军政命令。可尝试屯田、遣使议和或训练水军。':has('立曹丕')&&has('立曹植')?'同一时点只能指定一名继承人。':(has('立曹丕')||has('立曹植'))&&current(s).year<213?'魏国尚未建立，可先求贤或整饬朝纲。':cost>s.r.money||grain>s.r.grain?'钱粮不足。可先屯田或减少同批行动。':''
 return {ok:!reason,reason,actions,cost,grain}
}
export function advance(s:World,input:string){
 const p=plan(s,input)
 if(!p.ok)return false
 const e=current(s), before={...s.r}
 s.r.money-=p.cost;s.r.grain-=p.grain
 const has=(name:string)=>p.actions.some(a=>a.name===name)
 for(const a of p.actions){
  for(const [key,n] of Object.entries(a.effects))s.r[key as Stat]+=n
  s.trust[a.staff]=Math.min(100,(s.trust[a.staff]??65)+5)
 }
 if(has('扩张权位'))s.trust['荀彧']=(s.trust['荀彧']??65)-25
 if(has('立曹丕')||has('立曹植')){
  s.heir=has('立曹丕')?'曹丕':'曹植'
  const rival=s.heir==='曹丕'?'曹植':'曹丕'
  s.trust[rival]=(s.trust[rival]??65)-20
 }
 s.seed=(Math.imul(s.seed,1664525)+1013904223)>>>0
 let result='诏令已下。'
 if(s.i===3){
  const readiness=s.r.navy+s.r.training*.5+s.r.morale*.3+s.r.grain*.16+s.r.wu*.14+s.seed%12
  if(has('进军')){
   s.south=readiness>=112?'渡江占优':'赤壁退兵'
   if(readiness<112){s.r.army-=18;s.r.morale-=12}
   result=s.south+'，水军、训练、士气、粮运及敌情合计战力 '+Math.round(readiness)+'／112。'
  }else{
   s.south=s.r.wu>=65?'与吴议定停战':'隔江对峙'
   result=s.south+'，本轮未发生赤壁决战。'
  }
 }
 if(s.i===4){
  result=s.south==='渡江占优'?'江陵获得渡江军队支援。':s.south==='与吴议定停战'?'吴军暂缓进攻江陵。':'江陵守军承受来自南方的压力。'
  s.r.stability+=s.south==='渡江占优'||s.south==='与吴议定停战'?5:-5
 }
 if(s.i===15)result=/撤守/.test(input)?'夏侯渊奉命退守，仍在军中。':s.r.training>=65?'汉中相持，夏侯渊脱离战线。':'定军山战线失利，夏侯渊阵亡。'
 if(s.i===18){s.r.health=0;s.end=true;result='曹操卒于洛阳。'+(s.heir==='未定'?'继承安排悬而未决。':s.heir+'承接本次分支中的权力。')}
 else s.r.health=Math.max(1,s.r.health-(s.i>=14?8:2))
 s.r.grain+=Math.floor(s.r.farms/9)
 s.r.money+=Math.floor(s.r.trade/8)+2
 for(const key of Object.keys(s.r) as Stat[])s.r[key]=Math.max(0,Math.min(key==='grain'||key==='money'?999:100,s.r[key]))
 const changes=(Object.keys(s.r) as Stat[]).filter(k=>s.r[k]!==before[k]).map(k=>labels[k]+' '+(s.r[k]>before[k]?'+':'')+(s.r[k]-before[k]))
 s.log.push({title:e.title,year:e.year,order:input,result:result+' '+changes.join('、')})
 s.i++
 return true
}
export const labels={grain:'粮草',money:'国库',navy:'水军',army:'兵力',morale:'士气',training:'训练',court:'朝廷关系',prestige:'威望',stability:'稳定',farms:'农业',trade:'商业',talent:'人才',wu:'孙权关系',liu:'刘备关系',health:'健康'}
export interface AIAdapter { reply(state:World, name:string, question:string):string }
export function reply(s:World,name:string,question:string){
 const npc=people(s).find(p=>p.name===name)
 if(!npc||s.end||!question.trim())return ''
 const memories=s.memory[name]??=[]
 const previous=memories.at(-1)
 const e=current(s)
 const loyalty=s.trust[name]??65
 const stance=/战|征|水军|赤壁/.test(question)?(name==='荀彧'?'南下之前宜先安北方，确认粮运。':name==='张辽'?'可用精锐探明虚实，勿使全军久留。':'若行军，当先核士气与军粮。'): /立|继承|汉室/.test(question)?(name==='荀彧'?'汉室名分是号令诸郡的凭依。':name==='曹植'?'愿以才学见用，继承仍需朝议。':'名分须与群臣所能接受的安排相合。'):'依我之见，眼下应先'+npc.goal+'。'
 const answer='【合理推演】'+(loyalty<40?'此议我有所保留。':'主公，')+e.year+'年在'+places[s.loc]+'议'+e.title+'。'+stance+' 现有粮草'+s.r.grain+'、朝廷关系'+s.r.court+'。'+(s.log.length?'上次政令为「'+s.log.at(-1)?.order+'」。':'')+(s.south!=='未定'?'南线现为'+s.south+'。':'')+(previous?'方才还议及「'+previous.question+'」。':'')
 memories.push({question,answer})
 return answer
}
export const offlineAdapter:AIAdapter={reply}


