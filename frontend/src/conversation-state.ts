/** Local demo lifecycle. None of these states implies an AI request. */
export type ConversationPose = 'sleeping' | 'curious' | 'thinking' | 'happy';
export type Schedule = (callback: () => void, delayMs: number) => () => void;
export const DEMO_PREPARATION_MS = 900;
export const TYPING_IDLE_MS = 4500;
export const REACTION_MS = 2400;

interface Options {
  onPose: (pose: ConversationPose) => void;
  onReply: () => void;
  onCancel: () => void;
  schedule?: Schedule;
}

export function createConversationState(options: Options) {
  const schedule: Schedule = options.schedule ?? ((callback, delay) => {
    const id = setTimeout(callback, delay);
    return () => clearTimeout(id);
  });
  let visible = false, disposed = false, preparing = false, typing = false, reacted = false;
  let pose: ConversationPose = 'sleeping';
  let cancelPreparation: (() => void) | undefined;
  let cancelTyping: (() => void) | undefined;
  let cancelReaction: (() => void) | undefined;
  // Generation guards also protect against already-queued callbacks after cancellation.
  let preparationVersion = 0, typingVersion = 0, reactionVersion = 0;
  function publish() {
    if (disposed) return;
    const next = !visible ? 'sleeping' : preparing ? 'thinking' : typing ? 'curious' : reacted ? 'happy' : 'sleeping';
    if (next === pose) return;
    pose = next; options.onPose(pose);
  }
  function stopTyping(notify = true) {
    typingVersion++; cancelTyping?.(); cancelTyping = undefined; typing = false; if (notify) publish();
  }
  function clearReaction() {
    reactionVersion++; cancelReaction?.(); cancelReaction = undefined; reacted = false;
  }
  return {
    get pose() { return pose; },
    get busy() { return preparing; },
    input(text: string) {
      if (disposed || !visible) return;
      stopTyping(false);
      typing = text.trim().length > 0;
      if (typing) {
        const version = typingVersion;
        cancelTyping = schedule(() => {
          if (disposed || !visible || version !== typingVersion) return;
          cancelTyping = undefined; typing = false; publish();
        }, TYPING_IDLE_MS);
      }
      publish();
    },
    blur: () => stopTyping(),
    submit(text: string) {
      if (disposed || !visible || preparing || !text.trim()) return false;
      stopTyping(false); clearReaction(); preparing = true; publish();
      const version = ++preparationVersion;
      cancelPreparation = schedule(() => {
        if (disposed || !visible || version !== preparationVersion) return;
        cancelPreparation = undefined; preparing = false;
        options.onReply(); reacted = true; publish();
        const reaction = ++reactionVersion;
        cancelReaction = schedule(() => {
          if (disposed || !visible || reaction !== reactionVersion) return;
          cancelReaction = undefined; reacted = false; publish();
        }, REACTION_MS);
      }, DEMO_PREPARATION_MS);
      return true;
    },
    setVisible(value: boolean) {
      if (disposed || value === visible) return;
      visible = value;
      if (!value) {
        preparationVersion++; cancelPreparation?.(); cancelPreparation = undefined;
        const interrupted = preparing;
        preparing = false; stopTyping(false); clearReaction();
        if (interrupted) options.onCancel();
      }
      publish();
    },
    dispose() {
      disposed = true; preparationVersion++; typingVersion++; reactionVersion++;
      cancelPreparation?.(); cancelTyping?.(); cancelReaction?.();
    }
  };
}
