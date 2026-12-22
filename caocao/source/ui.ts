import {start,events,advance,people,plan,offlineAdapter,current,places,labels,stages,source,type World} from './world.ts'
const byId=(id:string)=>document.getElementById(id)!
const modal=byId('modal') as HTMLDialogElement
const panel=byId('panel')
const canvas=byId('field') as HTMLCanvasElement
const ctx=canvas.getContext('2d')!
const keys=new Set<string>()
let x=450,y=420,tx=x,ty=y
let s=read('auto')??start()
function read(slot:string):World|null{
 try{
  const data=JSON.parse(localStorage.getItem('cao-v1-'+slot)??'null')
  return data?.v===1&&Number.isInteger(data.i)&&data.i>=0&&data.i<=events.length&&places[data.loc]&&data.r&&Array.isArray(data.log)&&data.memory&&data.trust?data:null
 }catch{return null}
}
function save(slot:string){
 try{localStorage.setItem('cao-v1-'+slot,JSON.stringify(s));return true}
 catch{byId('feedback').textContent='本地存档写入失败，请检查浏览器设置。';return false}
}
function node(tag:string,text:string,parent:HTMLElement){
 const el=document.createElement(tag)
 el.textContent=text
 parent.append(el)
 return el
}
function button(parent:HTMLElement,text:string,fn:()=>void){
 const el=document.createElement('button');el.textContent=text;el.onclick=fn;parent.append(el);return el
}
function show(title:string){
 panel.replaceChildren();node('h2',title,panel);if(!modal.open)modal.showModal()
}
function fieldPeople(){
 return people(s).filter(p=>p.place===s.loc).map((p,i)=>({...p,x:210+i*158,y:315+(i%2)*32}))
}
function refresh(){
 const e=current(s)
 byId('date').textContent=e.year+'年 · '+['春','夏','秋','冬'][e.season]+' · '+(s.loc===1&&e.year===207?'司空府':places[s.loc])
 const task=byId('task');task.replaceChildren()
 node('small','第 '+(e.stage+1)+' 章',task);node('h2',stages[e.stage],task)
 node('p',s.end?'洛阳终局':e.title,task)
 node('p','曹操 · '+(e.year-155)+'岁（按年份估算）',task)
 node('small','已决 '+s.i+'／'+events.length+' 议',task)
 const stats=byId('stats');stats.replaceChildren();node('h3','天下形势',stats)
 for(const [k,label] of Object.entries(labels)){
  const row=node('div','',stats);row.className='stat';node('span',label,row);node('strong',String(s.r[k as keyof World['r']]),row)
 }
 const travel=byId('travel');travel.replaceChildren()
 places.forEach((p,i)=>{const b=button(travel,i===1&&e.year===207?'司空府':p,()=>{s.loc=i;x=tx=450;y=ty=420;refresh();save('auto')});b.setAttribute('aria-pressed',String(s.loc===i))})
 const npc=byId('npc');npc.replaceChildren()
 if(!s.end)for(const p of fieldPeople())button(npc,'交谈 · '+p.name,()=>talk(p.name))
 byId('council').textContent=s.end?'查看终局':'召集议事 · '+e.title
}
function form(placeholder:string,label:string,fn:(value:string)=>void){
 const f=document.createElement('form'), input=document.createElement('input')
 input.placeholder=placeholder;input.setAttribute('aria-label',placeholder);input.required=true;input.maxLength=240
 f.append(input);const submit=document.createElement('button');submit.textContent=label;f.append(submit);panel.append(f)
 f.onsubmit=e=>{e.preventDefault();if(input.value.trim()){const v=input.value.trim();input.value='';fn(v)}}
}
function talk(name:string){
 if(s.end)return
 const p=people(s).find(n=>n.name===name)
 if(!p)return
 show(name+' · '+p.role)
 node('p','【合理推演】立场 '+p.goal+' · 忠诚 '+(s.trust[name]??65)+' · 年龄 '+(p.born===null?'生年未详':current(s).year-p.born),panel)
 const history=node('div','',panel)
 const redraw=()=>{
  history.replaceChildren()
  for(const m of (s.memory[name]??[]).slice(-6)){
   node('p','曹操　'+m.question,history);node('p',m.answer,history)
  }
 }
 redraw();form('向'+name+'提问，可连续追问','交谈',v=>{offlineAdapter.reply(s,name,v);save('auto');redraw()})
}
function council(){
 if(s.end){ending();return}
 const e=current(s)
 show(e.title)
 node('small',e.year+'年 · '+stages[e.stage],panel)
 node('p','【合理推演】请为当下局势拟定政令。确认后执行行动并推进到下一个议题。',panel)
 const choices=node('nav','',panel)
 button(choices,'甲 · '+e.a,()=>preview(e.a))
 button(choices,'乙 · '+e.b,()=>preview(e.b))
 form('自订策略，例如遣使议和，同时训练水军','拟令',preview)
 const review=node('div','',panel)
 function preview(order:string){
  review.replaceChildren()
  const p=plan(s,order)
  if(!p.ok){node('p',p.reason,review);return}
  node('h3','政令预览',review)
  node('p',order+' · 国库 '+p.cost+' · 粮草 '+p.grain+' · 本议题内结算',review)
  for(const a of p.actions)node('p',a.name+' · 经办 '+a.staff+' · 风险 '+a.risk+' · 预期 '+Object.entries(a.effects).map(([k,v])=>labels[k as keyof World['r']]+' '+(v>0?'+':'')+v).join('、'),review)
  button(review,'确认执行',()=>{
   if(!advance(s,order))return
   modal.close();refresh();byId('feedback').textContent=s.log.at(-1)?.result??'';save('auto');if(s.end)ending()
  }).className='primary'
 }
}
function log(){
 for(const entry of s.log)node('div','【架空历史】'+entry.year+'年 '+entry.title+'\n'+entry.order+' · '+entry.result,panel).className='entry'
}
function ending(){
 show('一代枭雄 · 人生终局')
 node('p','【史实】曹操字孟德，沛国谯人。由汉臣起家，统一北方大部，晚年封魏王，220年卒于洛阳。',panel)
 node('p','【架空历史】继承安排：'+s.heir+'。南线：'+s.south+'。威望 '+s.r.prestige+'，稳定 '+s.r.stability+'，兵力 '+s.r.army+'，国库 '+s.r.money+'。',panel)
 node('p','【架空历史】'+rosterSummary(),panel)
 node('p','【史实】220年曹丕继魏王，随后受禅建魏。221年刘备在成都称帝，229年孙权称帝。',panel)
 node('p','【合理推演】'+(s.heir==='曹丕'?'曹丕可借既有官僚网络维持交接。':s.heir==='曹植'?'曹植须争取宗室与地方军队承认。':'交接悬而未决，群臣可能各寻拥立对象。')+(s.south==='与吴议定停战'?' 孙权暂有维持江上停战的利益。':' 长江沿线仍可能重新开战。'),panel)
 log()
}
function rosterSummary(){
 return people(s).filter(p=>p.born!==null||p.death<999).map(p=>p.name+'（忠诚 '+(s.trust[p.name]??65)+'）').join('、')+'。荀彧已于212年退出。'+(s.log[15]?.result.includes('阵亡')?'夏侯渊阵亡。':'夏侯渊在定军山节点幸存。')
}
byId('close').onclick=()=>modal.close()
byId('council').onclick=council
byId('archive').onclick=()=>{
 show('史实档案')
 const link=document.createElement('a');link.href=source;link.textContent='陈寿《三国志》卷一《武帝纪》';link.target='_blank';link.rel='noopener';panel.append(link)
 for(const [i,e] of events.entries()){
  node('div','【史实】'+e.year+'年 '+e.title+' · '+e.fact,panel).className='entry'
  if(s.log[i])node('small','【架空历史】'+s.log[i].result,panel)
 }
}
byId('journal').onclick=()=>{show('政令簿');if(!s.log.length)node('p','尚无已执行政令。',panel);log()}
byId('save').onclick=()=>{
 show('存档与重开')
 for(const slot of ['auto','1','2','3']){
  const d=read(slot),row=node('div','',panel);row.className='entry'
  node('p',(slot==='auto'?'自动存档':'手动槽 '+slot)+' · '+(d?current(d).year+'年／'+d.i+'议':'空'),row)
  if(slot!=='auto')button(row,'保存',()=>{if((!d||confirm('覆盖存档 '+slot+'？'))&&save(slot))byId('save').click()})
  if(d)button(row,'读取',()=>{s=d;save('auto');modal.close();refresh()})
 }
 button(panel,'重新开始',()=>{if(confirm('从207年重新开始并覆盖自动存档？')){s=start();save('auto');modal.close();refresh()}})
}
window.addEventListener('keydown',e=>{if(!modal.open&&e.key.startsWith('Arrow')&&document.activeElement?.tagName!=='INPUT'){keys.add(e.key);e.preventDefault()}})
window.addEventListener('keyup',e=>keys.delete(e.key))
window.addEventListener('blur',()=>keys.clear())
canvas.onclick=e=>{
 if(s.end)return
 const rect=canvas.getBoundingClientRect(),px=(e.clientX-rect.left)*900/rect.width,py=(e.clientY-rect.top)*520/rect.height
 const npc=fieldPeople().find(p=>Math.abs(p.x-px)<28&&py>p.y-64&&py<p.y+18)
 if(npc){talk(npc.name);return}
 tx=Math.max(35,Math.min(865,px));ty=Math.max(267,Math.min(485,py))
}
const colors=['#983f35','#5f564b','#3e6765','#655d41','#56423a','#456859','#805649','#733b38']
function drawPerson(px:number,py:number,color:string,name:string,walk=false){
 const step=walk?Math.sin(performance.now()/75)*5:0
 ctx.fillStyle='#0b1514a0';ctx.beginPath();ctx.ellipse(px,py,22,7,0,0,7);ctx.fill()
 ctx.strokeStyle='#161818';ctx.lineWidth=7
 for(const side of [-1,1]){ctx.beginPath();ctx.moveTo(px+side*6,py-12);ctx.lineTo(px+side*(7+step),py);ctx.stroke()}
 ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(px-12,py-39);ctx.lineTo(px+12,py-39);ctx.lineTo(px+19,py-9);ctx.lineTo(px-19,py-9);ctx.fill()
 ctx.fillStyle='#d4b089';ctx.fillRect(px-8,py-53,16,15)
 ctx.fillStyle='#1d2422';ctx.fillRect(px-11,py-57,22,7);ctx.fillRect(px-4,py-64,8,9)
 ctx.fillStyle='#f5e6c5';ctx.font='17px SimSun';ctx.textAlign='center';ctx.fillText(name,px,py+19)
}
function draw(){
 const area=s.loc, color=colors[area]
 const bg=ctx.createLinearGradient(0,0,0,520);bg.addColorStop(0,'#152727');bg.addColorStop(.48,color);bg.addColorStop(1,'#1e2923')
 ctx.fillStyle=bg;ctx.fillRect(0,0,900,520)
 ctx.fillStyle='#e6be7d';ctx.beginPath();ctx.arc(725,93,31,0,7);ctx.fill()
 for(let layer=0;layer<3;layer++){
  ctx.fillStyle=['#263f3c','#314844','#364c43'][layer];ctx.beginPath();ctx.moveTo(0,255)
  for(let i=0;i<=18;i++)ctx.lineTo(i*50,176+layer*20+Math.sin(i*1.44+layer)*36+Math.cos(i*.58)*22)
  ctx.lineTo(900,280);ctx.lineTo(0,280);ctx.fill()
 }
 ctx.fillStyle='#232d25';ctx.fillRect(0,263,900,257)
 if([0,1,2,4,7].includes(area)){
  for(const cx of area===4?[90,300,580,810]:[190,450,710]){
   ctx.fillStyle=color;ctx.fillRect(cx-83,177,166,82)
   ctx.fillStyle='#202928';ctx.beginPath();ctx.moveTo(cx-111,181);ctx.lineTo(cx-67,133);ctx.lineTo(cx+67,133);ctx.lineTo(cx+111,181);ctx.fill()
   ctx.fillStyle='#bd9261';ctx.fillRect(cx-32,191,12,21);ctx.fillRect(cx+21,191,12,21)
   ctx.fillStyle='#141d1b';ctx.fillRect(cx-14,208,28,51)
  }
 }else{
  for(let i=0;i<7;i++){const cx=66+i*128;ctx.fillStyle=color;ctx.beginPath();ctx.moveTo(cx-48,258);ctx.lineTo(cx,190-(i%3)*10);ctx.lineTo(cx+48,258);ctx.fill()}
 }
 ctx.strokeStyle='#8b806244';ctx.lineWidth=1
 for(let i=0;i<10;i++){const j=275+i*i*3;ctx.beginPath();ctx.moveTo(0,j);ctx.lineTo(900,j);ctx.stroke()}
 for(let i=0;i<14;i++){ctx.beginPath();ctx.moveTo(450+(i-7)*44,263);ctx.lineTo(450+(i-7)*130,520);ctx.stroke()}
 ctx.textAlign='left';ctx.font='25px SimSun';ctx.fillStyle='#e8c98c';ctx.fillText(area===1&&current(s).year===207?'司空府':places[area],24,42)
 if(!modal.open&&!s.end){
  if(keys.size){tx=Math.max(35,Math.min(865,x+4*(Number(keys.has('ArrowRight'))-Number(keys.has('ArrowLeft')))));ty=Math.max(267,Math.min(485,y+4*(Number(keys.has('ArrowDown'))-Number(keys.has('ArrowUp')))))}
  const d=Math.hypot(tx-x,ty-y)
  if(d>0){x+=(tx-x)*Math.min(1,3/d);y+=(ty-y)*Math.min(1,3/d)}
 }
 const sprites=s.end?[]:[...fieldPeople().map((p,i)=>({...p,color:colors[(area+i+2)%colors.length]})),{x,y,name:'曹操',color:'#9e463b'}]
 sprites.sort((a,b)=>a.y-b.y).forEach(p=>drawPerson(p.x,p.y,p.color,p.name,p.name==='曹操'&&Math.hypot(tx-x,ty-y)>2))
 requestAnimationFrame(draw)
}
refresh();draw()

