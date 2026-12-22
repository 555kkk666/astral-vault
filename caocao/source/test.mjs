import test from 'node:test'
import assert from 'node:assert/strict'
import {start, events, advance, people, plan, reply} from './world.ts'
test('完整年表与终局',()=>{
 const s=start()
 assert.equal(events[0].year,207)
 assert.ok(events.length>=15)
 for(const e of events) assert.ok(advance(s,e.a))
 assert.equal(s.log.length,events.length)
 assert.equal(s.end,true)
 assert.equal(people(s).some(p=>p.name==='荀彧'),false)
})
test('自订策略、复合命令与人物记忆',()=>{
 const s=start()
 assert.equal(plan(s,'制造核武器').ok,false)
 assert.ok(advance(s,'屯田并训练水军'))
 assert.ok(s.r.navy>12)
 assert.ok(reply(s,'荀彧','如何南征？'))
 assert.ok(s.memory['荀彧'].length)
 const copy=JSON.parse(JSON.stringify(s))
 assert.deepEqual(copy,s)
})
test('赤壁分支影响后续事件',()=>{
 const a=start(), b=start()
 for(let i=0;i<3;i++){advance(a,events[i].a);advance(b,events[i].a)}
 assert.ok(advance(a,'进军'))
 assert.ok(advance(b,'议和'))
 assert.notEqual(a.south,b.south)
})
