import test from 'node:test';
import assert from 'node:assert/strict';
import '../src/simulation.js';
const G=globalThis.Chibi;
test('unrecognised and impossible plans do not spend a turn',()=>{
 const s=G.newGame(),before=JSON.stringify(s);
 assert.equal(G.decide(s,'变出一千架飞机').ok,false);
 assert.equal(G.decide(s,'今天星星很好看').ok,false);
 assert.equal(JSON.stringify(s),before);
});
test('compound plan recognises negotiation and training without mistaking suspended attack for attack',()=>{
 const p=G.parsePlan('不要进攻，先训练水军，再派使者谈判');
 assert.equal(p.ok,true);assert.deepEqual(p.actions,['train','diplomacy']);
});
test('resource shortage rejects an unaffordable order without mutating the state',()=>{
 const s=G.newGame();s.stats.supply=2;const b=JSON.stringify(s);
 assert.equal(G.decide(s,'训练水军').ok,false);assert.equal(JSON.stringify(s),b);
});
test('choices advance time and conserve history while producing distinct outcomes',()=>{
 const a=G.newGame(),b=G.newGame();
 assert.equal(G.decide(a,'train').ok,true);assert.equal(G.decide(b,'attack').ok,true);
 assert.equal(a.step,1);assert.equal(a.log.length,1);
 assert.ok(a.stats.navy>b.stats.navy);assert.ok(b.stats.health<a.stats.health);
 assert.ok(G.npcReply(a,'medic','之前发生了什么').includes(a.log[0].title));
});
test('six strategic decisions yield an ending, no further turn may be taken',()=>{
 const s=G.newGame();for(const x of ['rest','supply','govern','diplomacy','succession','legacy']) assert.equal(G.decide(s,x).ok,true);
 assert.equal(s.step,6);assert.equal(G.decide(s,'rest').ok,false);
 assert.equal(G.ending(s).timeline.length,4);assert.ok(G.ending(s).title);
 const b=G.newGame();b.stats={supply:10,morale:10,health:10,navy:10,trust:10,order:10};
 assert.notEqual(G.ending(s).title,G.ending(b).title);
});
test('save restore rejects malformed state and restores independent playable data',()=>{
 const s=G.newGame();G.decide(s,'rest');const r=G.hydrate(JSON.stringify(s));
 assert.equal(r.step,1);r.stats.health=1;assert.notEqual(r.stats.health,s.stats.health);
 assert.equal(G.hydrate('{oops'),null);assert.equal(G.hydrate('{"version":1,"step":999}'),null);
});
test('four playable decision paths produce four genuinely different endings',()=>{
 const paths=[['rest','supply','govern','diplomacy','succession','legacy'],['train','supply','govern','train','succession','legacy'],['rest','supply','supply','diplomacy','succession','succession'],['attack','supply','supply','attack','succession','legacy']];
 const types=paths.map(path=>{const s=G.newGame();for(const action of path)assert.equal(G.decide(s,action).ok,true);return G.ending(s).type;});
 assert.deepEqual(types,['renewal','frontier','balance','fracture']);
});
test('corrupted delayed consequences cannot enter a restored game',()=>{
 const s=G.newGame();s.delayed=[{due:1,effects:{supply:'bad'},text:'broken'}];assert.equal(G.hydrate(JSON.stringify(s)),null);
});
