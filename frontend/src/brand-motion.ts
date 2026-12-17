import type { AnimationItem } from 'lottie-web';
import type { ConversationPose } from './conversation-state';

const segments: Record<ConversationPose, [number, number]> = {
  sleeping: [0, 60], curious: [60, 120], thinking: [120, 180], happy: [180, 240]
};
/** Optional decoration: semantic text and original images are always available. */
export function createBrandMotion(portal: HTMLElement, aura: HTMLElement, transitionHost: HTMLElement) {
  let disposed = false, paused = true, homeVisible = false, chatVisible = false;
  let pose: ConversationPose = 'sleeping';
  let portalItem: AnimationItem | undefined, auraItem: AnimationItem | undefined;
  let transitionItem: AnimationItem | undefined;
  let transitionReady = false;
  let portalReady = false, auraReady = false;
  function sync(restartAura = false) {
    if (disposed) return;
    const active = !paused && !document.hidden;
    if (transitionReady && transitionItem && (!active || !homeVisible)) transitionItem.pause();
    else if (transitionReady && transitionItem && transitionItem.currentFrame > 0 && transitionItem.currentFrame < 59) transitionItem.play();
    if (portalReady && portalItem) {
      if (homeVisible && active) portalItem.play(); else portalItem.pause();
      if (paused) portalItem.goToAndStop(0, true);
    }
    if (auraReady && auraItem) {
      if (restartAura) {
        auraItem.loop = pose !== 'happy';
        if (chatVisible && active) auraItem.playSegments(segments[pose], true);
        else { auraItem.setSegment(...segments[pose]); auraItem.goToAndStop(0, true); }
      } else if (chatVisible && active) auraItem.play(); else auraItem.pause();
      if (paused) { auraItem.setSegment(...segments[pose]); auraItem.goToAndStop(0, true); }
    }
  }
  void import('lottie-web/build/player/lottie_light').then(({ default: lottie }) => {
    if (disposed) return;
    function mount(container: HTMLElement, path: string) {
      const item = lottie.loadAnimation({ container, renderer: 'svg', loop: true, autoplay: false, path, rendererSettings: { progressiveLoad: false, preserveAspectRatio: 'xMidYMid meet' } });
      item.addEventListener('data_failed', () => { container.dataset.motionError = 'true'; });
      return item;
    }
    portalItem = mount(portal, '/projects/bebel/scene-1/lottie.json');
    transitionItem = mount(transitionHost, '/projects/bebel/scene-3/lottie.json');
    transitionItem.loop = false;
    transitionItem.addEventListener('DOMLoaded', () => { transitionReady = true; });
    auraItem = mount(aura, '/projects/bebel/scene-2/lottie.json');
    portalItem.addEventListener('DOMLoaded', () => { portalReady = true; portal.dataset.motionReady = 'true'; sync(); });
    auraItem.addEventListener('DOMLoaded', () => { auraReady = true; aura.dataset.motionReady = 'true'; sync(true); });
  }).catch(() => { portal.dataset.motionError = 'true'; aura.dataset.motionError = 'true'; });
  const onVisibility = () => sync();
  document.addEventListener('visibilitychange', onVisibility);
  return {
    transition() { if (transitionReady && !paused && homeVisible && !document.hidden) transitionItem?.goToAndPlay(0, true); },
    setPaused(value: boolean) { if (paused === value) return; paused = value; sync(); },
    setView(home: boolean, chat: boolean) {
      if (homeVisible === home && chatVisible === chat) return;
      homeVisible = home; chatVisible = chat; sync();
    },
    setPose(value: ConversationPose) { if (pose === value) return; pose = value; sync(true); },
    dispose() { disposed = true; document.removeEventListener('visibilitychange', onVisibility); portalItem?.destroy(); auraItem?.destroy(); transitionItem?.destroy(); }
  };
}
