import test from 'node:test';
import assert from 'node:assert/strict';
import { createConversationState, DEMO_PREPARATION_MS, REACTION_MS, TYPING_IDLE_MS } from '../src/conversation-state.ts';
function fixture() {
  let now = 0, id = 0;
  const queue = new Map(), history = []; let replies = 0, cancels = 0;
  const machine = createConversationState({
    schedule(fn, delay) { const key = ++id; queue.set(key, { fn, at: now + delay }); return () => queue.delete(key); },
    onPose: pose => history.push(pose), onReply: () => replies++, onCancel: () => cancels++
  });
  function advance(ms) {
    const until = now + ms;
    while (true) {
      const next = [...queue.entries()].filter(([, job]) => job.at <= until).sort((a,b) => a[1].at-b[1].at)[0];
      if (!next) break;
      now = next[1].at; queue.delete(next[0]); next[1].fn();
    }
    now = until;
  }
  return { machine, history, advance, queue, get replies() { return replies; }, get cancels() { return cancels; } };
}
test('idle sleeps, typing is curious, and inactivity returns to sleep', () => {
  const f = fixture(); f.machine.setVisible(true); assert.equal(f.machine.pose, 'sleeping');
  f.machine.input('Oi'); assert.equal(f.machine.pose, 'curious');
  f.advance(TYPING_IDLE_MS - 1); assert.equal(f.machine.pose, 'curious');
  f.machine.input('Oi Bebel'); f.advance(TYPING_IDLE_MS - 1); assert.equal(f.machine.pose, 'curious');
  f.advance(1); assert.equal(f.machine.pose, 'sleeping');
});
test('keystrokes within the same state do not restart pose transitions', () => {
  const f = fixture(); f.machine.setVisible(true); f.machine.input('O'); f.machine.input('Oi'); f.machine.input('Oi!');
  assert.deepEqual(f.history, ['curious']);
});
test('empty/whitespace drafts and blur do not keep Bebel awake', () => {
  const f = fixture(); f.machine.setVisible(true); f.machine.input('   '); assert.equal(f.machine.pose, 'sleeping');
  f.machine.input('teste'); f.machine.blur(); assert.equal(f.machine.pose, 'sleeping'); assert.equal(f.queue.size, 0);
});
test('submit is guarded; preparation, reaction and rest follow the demo lifecycle', () => {
  const f = fixture(); assert.equal(f.machine.submit('Oi'), false); f.machine.setVisible(true);
  assert.equal(f.machine.submit(' '), false); assert.equal(f.machine.submit('Oi'), true);
  assert.equal(f.machine.pose, 'thinking'); assert.equal(f.machine.submit('duplicado'), false);
  f.advance(DEMO_PREPARATION_MS); assert.equal(f.replies, 1); assert.equal(f.machine.pose, 'happy');
  f.advance(REACTION_MS); assert.equal(f.machine.pose, 'sleeping');
});
test('a new draft takes priority over the response reaction', () => {
  const f = fixture(); f.machine.setVisible(true); f.machine.submit('Oi'); f.machine.input('Próxima pergunta');
  assert.equal(f.machine.pose, 'thinking'); f.advance(DEMO_PREPARATION_MS);
  assert.equal(f.machine.pose, 'curious'); f.advance(REACTION_MS); assert.equal(f.machine.pose, 'curious');
});
test('leaving mid-preparation cancels the reply and invalidates pending reactions', () => {
  const f = fixture(); f.machine.setVisible(true); f.machine.submit('Oi'); f.machine.setVisible(false);
  assert.equal(f.machine.pose, 'sleeping'); assert.equal(f.cancels, 1); assert.equal(f.queue.size, 0);
  f.advance(10000); assert.equal(f.replies, 0); f.machine.setVisible(true); assert.equal(f.machine.pose, 'sleeping');
});
test('dispose clears pending work and prevents future callbacks', () => {
  const f = fixture(); f.machine.setVisible(true); f.machine.submit('Oi'); f.machine.dispose();
  f.advance(10000); assert.equal(f.replies, 0); assert.equal(f.queue.size, 0);
  assert.equal(f.machine.submit('depois'), false);
});
test('a stale queued preparation cannot publish after leaving and starting again', () => {
  const callbacks = []; let replies = 0;
  const machine = createConversationState({ onPose() {}, onReply() { replies++; }, onCancel() {}, schedule(fn) { callbacks.push(fn); return () => {}; } });
  machine.setVisible(true); machine.submit('antiga'); machine.setVisible(false);
  machine.setVisible(true); machine.submit('nova'); callbacks[0]();
  assert.equal(replies, 0); assert.equal(machine.pose, 'thinking');
  callbacks[1](); assert.equal(replies, 1); assert.equal(machine.pose, 'happy'); machine.dispose();
});
test('leaving after a reply clears celebration without replaying it on return', () => {
  const f = fixture(); f.machine.setVisible(true); f.machine.submit('Oi'); f.advance(DEMO_PREPARATION_MS);
  assert.equal(f.machine.pose, 'happy'); f.machine.setVisible(false); assert.equal(f.queue.size, 0);
  f.machine.setVisible(true); assert.equal(f.machine.pose, 'sleeping'); assert.equal(f.cancels, 0);
});
