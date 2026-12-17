import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {stripTypeScriptTypes} from 'node:module';
const source=stripTypeScriptTypes(readFileSync(new URL('../src/companion-state.ts',import.meta.url),'utf8'));
const {createCompanionState,stateLabels}=await import(`data:text/javascript;base64,${Buffer.from(source).toString('base64')}`);
test('state changes only on explicit events and does not restart the same pose',()=>{const seen=[];const state=createCompanionState(s=>seen.push(s));state.set('curious');state.set('curious');state.set('thinking');state.set('offline');assert.equal(state.current,'offline');assert.deepEqual(seen,['curious','thinking','offline']);});
test('all twelve visual states have an accessible label',()=>assert.equal(Object.keys(stateLabels).length,12));
