import type { ShaderMount } from '@paper-design/shaders';

/** Decorative metal surface; the original SVG stays available until rendering succeeds. */
export function createLiquidSymbol(host: HTMLElement, source: string) {
  let mount: ShaderMount | undefined;
  let disposed = false, paused = true, visible = true;
  const events = new AbortController();
  let moodSpeed = .24;
  let moodTint = [1, .82, .91, .17];
  let viewportWidth = innerWidth;
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)');
  window.addEventListener('resize', () => { viewportWidth = innerWidth; }, { signal: events.signal });
  window.addEventListener('pointermove', event => {
    if (paused || !visible || document.hidden || !finePointer.matches || event.pointerType === 'touch') return;
    mount?.setUniforms({ u_angle: 35 + (event.clientX / viewportWidth - .5) * 42 });
  }, { passive: true, signal: events.signal });
  let objectUrl: string | undefined;
  function sync() { mount?.setSpeed(paused || !visible || document.hidden ? 0 : moodSpeed); }
  function fallback() {
    host.dataset.ready = 'false';
    mount?.dispose(); mount = undefined;
    host.querySelectorAll('canvas').forEach(canvas => canvas.remove());
  }
  void (async () => {
    try {
      const { ShaderMount, liquidMetalFragmentShader, toProcessedLiquidMetal } = await import('@paper-design/shaders');
      if (disposed) return;
      const { pngBlob } = await toProcessedLiquidMetal(source);
      if (disposed) return;
      objectUrl = URL.createObjectURL(pngBlob);
      const image = new Image(); image.src = objectUrl;
      await image.decode();
      if (disposed) return;
      mount = new ShaderMount(host, liquidMetalFragmentShader, {
        u_image: image, u_isImage: true, u_shape: 0,
        u_colorBack: [0, 0, 0, 0], u_colorTint: moodTint,
        u_repetition: 2.3, u_softness: .22, u_shiftRed: .12, u_shiftBlue: .12,
        u_distortion: .16, u_contour: .38, u_angle: 35,
        u_fit: 1, u_scale: 1, u_rotation: 0, u_originX: .5, u_originY: .5,
        u_offsetX: 0, u_offsetY: 0, u_worldWidth: 620, u_worldHeight: 280,
      }, { alpha: true }, 0, 18, 1.5, 500_000);
      host.querySelector('canvas')?.addEventListener('webglcontextlost', event => {
        event.preventDefault(); fallback();
      }, { signal: events.signal });
      host.dataset.ready = 'true'; sync();
    } catch { if (!disposed) fallback(); }
    finally { if (objectUrl) { URL.revokeObjectURL(objectUrl); objectUrl = undefined; } }
  })();
  document.addEventListener('visibilitychange', sync, { signal: events.signal });
  return {
    setMood(value: 'presence' | 'affection' | 'rest') {
      moodSpeed = value === 'rest' ? .08 : value === 'affection' ? .36 : .24;
      moodTint = value === 'affection' ? [1, .63, .8, .3] : [1, .82, .91, .17];
      mount?.setUniforms({ u_colorTint: moodTint });
      sync();
    },
    setPaused(value: boolean) { paused = value; sync(); },
    setVisible(value: boolean) { visible = value; sync(); },
    dispose() { disposed = true; events.abort(); fallback(); if (objectUrl) URL.revokeObjectURL(objectUrl); },
  };
}
