import test from 'node:test'
import assert from 'node:assert/strict'
import { selectContractWorker, prepareContractWorker } from './cct_worker_pool.js'
test('finite cohorts cannot be reclaimed by maintenance', async () => {
 const killed=[]
 const ns={cloud:{getServerNames:()=>['cloud']},scan:()=>[],hasRootAccess:()=>true,getServerMaxRam:()=>4096,getServerUsedRam:()=>4000,ps:()=>[{filename:'scripts/weaken.js',args:['target','once'],pid:7}],kill:p=>killed.push(p)}
 assert.equal(selectContractWorker(ns,200),null)
 assert.equal((await prepareContractWorker(ns,{host:'cloud',cloud:true},200)).ok,false)
 assert.deepEqual(killed,[])
})
test('free capacity does not preempt legacy loops', async () => {
 const killed=[]
 const ns={ps:()=>[{filename:'scripts/weaken.js',args:['target'],pid:7}],getServerMaxRam:()=>4096,getServerUsedRam:()=>100,kill:p=>killed.push(p)}
 assert.equal((await prepareContractWorker(ns,{host:'cloud',cloud:true},200)).ok,true)
 assert.deepEqual(killed,[])
})
test('free capacity beside a finite cohort hosts contract work without touching it', async () => {
 const killed=[]
 const ns={cloud:{getServerNames:()=>[]},scan:h=>h==='home'?['worker']:[],hasRootAccess:()=>true,getServerMaxRam:()=>64,getServerUsedRam:()=>40,ps:()=>[{filename:'scripts/grow.js',args:['target','once'],pid:7}],kill:p=>{killed.push(p);return true},sleep:async()=>{}}
 const candidate=selectContractWorker(ns,8)
 assert.equal(candidate.host,'worker')
 assert.equal((await prepareContractWorker(ns,candidate,8)).ok,true)
 assert.equal(selectContractWorker(ns,32),null)
 assert.deepEqual(killed,[])
})
test('free RAM beside the XP filler hosts contract work; a full filler host does not', async () => {
 const killed=[]
 const used={full:64,spare:40}
 const ns={cloud:{getServerNames:()=>['full','spare']},scan:()=>[],hasRootAccess:()=>true,getServerMaxRam:()=>64,getServerUsedRam:h=>used[h],ps:()=>[{filename:'scripts/xp_weaken.js',args:['joesguns'],pid:7}],kill:p=>{killed.push(p);return true},sleep:async()=>{}}
 const candidate=selectContractWorker(ns,8)
 assert.equal(candidate.host,'spare')
 assert.equal((await prepareContractWorker(ns,candidate,8)).ok,true)
 assert.equal(selectContractWorker(ns,32),null)
 assert.equal((await prepareContractWorker(ns,{host:'full',cloud:true},8)).ok,false)
 assert.deepEqual(killed,[])
})
test('a hacknet server is never a contract worker; without one the pick is unchanged (BN9)', () => {
 const fake=hosts=>({cloud:{getServerNames:()=>[]},scan:h=>h==='home'?hosts:[],hasRootAccess:()=>true,getServerMaxRam:h=>h.startsWith('hacknet')?1024:64,getServerUsedRam:()=>0,ps:()=>[]})
 assert.equal(selectContractWorker(fake(['hacknet-server-0']),8),null)
 assert.equal(selectContractWorker(fake(['hacknet-server-0','worker']),8).host,'worker')
 assert.equal(selectContractWorker(fake(['worker']),8).host,'worker')
})
