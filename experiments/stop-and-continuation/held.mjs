// Same reminder, this time decided while the originating run is still open.
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
const lib=path=>import(pathToFileURL(resolve(process.argv[2],path)).href);
const {BACKGROUND_CONTEXT:C}=await lib('chord/dist/context/index.js');
const {createModels}=await lib('pi-ai/dist/models.js');
const {fauxProvider,fauxAssistantMessage:reply}=await lib('pi-ai/dist/providers/faux.js');
const {Harness,MemoryStorage,createRegistry,defineExtension,GenerationTask,hook}=await lib('pi-durable/dist/index.js');
const {inputDraft}=await lib('pi-roam/dist/plugins/harness/contract.js');
assert.equal(process.permission.has('net'),false);
for(const action of ['no interruption','queue','steer','abort while deciding']){
 const registry=createRegistry(),models=createModels(),f=fauxProvider(),m=f.getModel();models.setProvider(f.provider);
 const ready=Promise.withResolvers(),gate=Promise.withResolvers(),seen=[];let offered=false;
 const reminder=inputDraft({kind:'plugin',plugin:'examples.test',name:'Synthetic'},'GOAL_REMINDER: no new authority',[]).content;
 registry.install(defineExtension({name:'probe',hooks:[hook(GenerationTask,{
  async onYield(_,api,ctx){
   if(offered)return;offered=true;
   ready.resolve(ctx.abortSignal);await gate.promise;
   return {kind:'continue',continue:reminder};
  }
 })]}));
 const harness=await Harness.open(new MemoryStorage(),{models,registry,settings:{followUpMode:'all',steeringMode:'all'}},C);
 try{
  const root=await harness.root(C,{agent:{model:{provider:m.provider,modelId:m.id}}});
  f.setResponses([0,1,2].map(()=>ctx=>{
   const all=JSON.stringify(ctx.messages); const auto=all.includes('GOAL_REMINDER');
   if(auto)assert.ok(ctx.messages.at(-1).content[0].text.includes('kind="plugin"'));
   seen.push(auto?'reminder':all.includes('new question')?'person':'first');return reply('Finished step');
  }));
  const initial=await root.submit({type:'input',content:'First'},C); const signal=await ready.promise;
  const ask=whenBusy=>root.submit({type:'input',content:'new question',whenBusy},C);
  let next;
  if(action==='abort while deciding'){
   const aborted=Promise.withResolvers();signal.addEventListener('abort',aborted.resolve,{once:true});
   const stopping=root.abort(C);await aborted.promise;gate.resolve();await stopping;
   assert.equal(seen.length,1);next=await ask('followUp');
  }else{
   if(action!=='no interruption')next=await ask(action==='queue'?'followUp':'steer');
   gate.resolve();
  }
  const first=(await initial.wait(C)).status;
  if(next)assert.equal((await next.wait(C)).status,'done');
  console.log(JSON.stringify({action,first,seen}));assert.equal(first,action==='abort while deciding'?'unanswered':'done');
  assert.deepEqual(seen,['first',action==='no interruption'?'reminder':'person']);
 }finally{await harness.close(C)}
}
