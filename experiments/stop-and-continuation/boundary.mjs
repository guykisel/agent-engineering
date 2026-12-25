// Controlled interleaving in a disposable Pi Durable harness. No bundled dependencies.
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
const lib = path => import(pathToFileURL(resolve(process.argv[2],path)).href);
const {BACKGROUND_CONTEXT:C}=await lib('chord/dist/context/index.js');
const {createModels}=await lib('pi-ai/dist/models.js');
const {fauxProvider,fauxAssistantMessage:reply}=await lib('pi-ai/dist/providers/faux.js');
const {Harness,MemoryStorage,createRegistry,defineExtension,GenerationTask,hook}=await lib('pi-durable/dist/index.js');
const {inputDraft,inputAuthor}=await lib('pi-roam/dist/plugins/harness/contract.js');
assert.equal(process.permission.has('net'),false);
for(const timing of ['queued','late'])for(const withdraw of [false,true]){
 const registry=createRegistry(),models=createModels(),f=fauxProvider(),m=f.getModel();models.setProvider(f.provider);
 const sent=Promise.withResolvers(),delay=Promise.withResolvers(),hold=Promise.withResolvers(),busy=Promise.withResolvers();
 const seen=[],tag='GOAL_REMINDER';let job,root,harness;
 const draft=inputDraft({kind:'plugin',plugin:'examples.test',name:'Synthetic'},tag,[]);
 assert.equal(inputAuthor(draft.entry)?.kind,'plugin');
 if(withdraw)draft.onAbort='withdraw';
 async function dispatch(){
  await delay.promise;
  const id=await harness.commit(tx=>root.admit(tx,{...draft,whenBusy:'followUp',requestId:'test:1'},C),C);
  sent.resolve(id);
 }
 registry.install(defineExtension({name:'probe',hooks:[hook(GenerationTask,{
  afterResponse(msg){if(!job&&msg.stopReason==='stop')job=dispatch().catch(sent.reject)}
 })]}));
 harness=await Harness.open(new MemoryStorage(),{models,registry,settings:{followUpMode:'all'}},C);
 try{
  root=await harness.root(C,{agent:{model:{provider:m.provider,modelId:m.id}}});
  f.setResponses([0,1,2,3].map(i=>async (ctx,options)=>{
   seen.push(JSON.stringify(ctx.messages).includes(tag));
   if(i===1){options.signal.addEventListener('abort',hold.resolve,{once:true});busy.resolve();await hold.promise}
   return reply('scripted');
  }));
  const ask=content=>root.submit({type:'input',content},C);
  assert.equal((await (await ask('First goal')).wait(C)).status,'done');assert.ok(job);
  const next=await ask('Change topic');await busy.promise;
  if(timing==='queued'){delay.resolve();await sent.promise}
  const result=await root.abort(C);
  assert.notEqual((await next.wait(C)).status,'done');assert.equal(seen.length,2);
  if(timing==='late'){delay.resolve();await sent.promise}
  const id=await sent.promise;
  const status=async()=> (await harness.commit(tx=>tx.submission(id),C)).status;
  const atStop=timing==='queued'?await status():'not yet admitted at Stop';
  if(timing==='queued')assert.equal((await (await ask('New request')).wait(C)).status,'done');
  else for(let i=0;i<100 && (await status())!=='done';i++)await new Promise(r=>setTimeout(r,5));
  const final=await status();
  console.log(JSON.stringify({timing,onAbort:draft.onAbort,withdrawn:result.withdrawn.length,atStop,final,seen}));
  assert.deepEqual(seen,[false,false,timing==='late'||!withdraw]);
  assert.equal(final,timing==='queued'&&withdraw?'unanswered':'done');
 }finally{await harness.close(C)}
}
