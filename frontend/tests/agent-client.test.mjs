import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {stripTypeScriptTypes} from 'node:module';
const source=stripTypeScriptTypes(readFileSync(new URL('../src/agent-client.ts',import.meta.url),'utf8'));
const {sendMessage}=await import(`data:text/javascript;base64,${Buffer.from(source).toString('base64')}`);
test('API boundary sends only the text and distinguishes offline from real reply',async()=>{const original=globalThis.fetch;try{let body;globalThis.fetch=async(url,init)=>{assert.equal(url,'/api/messages');body=JSON.parse(init.body);return Response.json({status:'received',detail:'IA desligada',ai_enabled:false});};const result=await sendMessage('<script>literal</script>',new AbortController().signal);assert.deepEqual(body,{message:'<script>literal</script>'});assert.equal(result.ai_enabled,false);globalThis.fetch=async()=>Response.json({status:'replied',reply:'Olá',model:'local',ai_enabled:true});assert.equal((await sendMessage('Oi',new AbortController().signal)).reply,'Olá');}finally{globalThis.fetch=original;}});
test('incompatible and failed responses never become success',async()=>{const original=globalThis.fetch;try{globalThis.fetch=async()=>Response.json({status:'replied',reply:42});await assert.rejects(sendMessage('Oi',new AbortController().signal),/incompatível/);globalThis.fetch=async()=>new Response('',{status:503});await assert.rejects(sendMessage('Oi',new AbortController().signal),/indisponível/);}finally{globalThis.fetch=original;}});
