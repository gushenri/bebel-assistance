import * as THREE from 'three';

/** Decorative local scene. No data or API access. */
export function createScene(canvas: HTMLCanvasElement, mascot: HTMLElement, halo: HTMLElement, layers: readonly HTMLElement[] = []) {
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2('#110f12', 0.043);
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 60);
  camera.position.z = 8.5;
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)');
  const compact = innerWidth < 700;
  const count = compact ? 1800 : 4200;
  const positions = new Float32Array(count * 3);
  const origins = new Float32Array(count * 3);
  const speeds = new Float32Array(count * 2);
  const colors = new Float32Array(count * 3);
  const sizes = new Float32Array(count);
  const energies = new Float32Array(count);
  const seeds = new Float32Array(count * 2);
  for (let i = 0; i < count; i++) {
    const k = i * 3;
    // Far dust, middle field, near bokeh: different scales reveal camera motion.
    const layer = i % 10;
    seeds[i * 2] = Math.random();
    seeds[i * 2 + 1] = Math.random();
    origins[k + 2] = layer < 5 ? -4 - Math.random() * 9 : layer < 9 ? Math.random() * 5 - 3 : 4 + Math.random();
    // Size in camera space is assigned on resize: visible dust at every depth.
    sizes[i] = layer === 9 ? 16 + Math.random() * 20 : layer < 5 ? 1.3 + Math.random() * 2 : 2.6 + Math.random() * 3.2;
    const color = new THREE.Color(i % 4 === 0 ? '#ff438e' : i % 3 === 0 ? '#85e3dd' : '#bfc5cf');
    colors.set([color.r, color.g, color.b], k);
  }
  positions.set(origins);
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  const projectedSizes = new Float32Array(count);
  geometry.setAttribute('size', new THREE.BufferAttribute(projectedSizes, 1));
  geometry.setAttribute('energy', new THREE.BufferAttribute(energies, 1));
  const material = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexColors: true,
    uniforms: { pixelRatio: { value: renderer.getPixelRatio() }, time: { value: 0 } },
    vertexShader: `attribute float size; attribute float energy; varying vec3 vColor; varying float vEnergy; varying float vNear; varying float vTwinkle; uniform float pixelRatio; uniform float time;
      void main(){vec4 p=modelViewMatrix*vec4(position,1.); vColor=color; vEnergy=energy; vTwinkle=.8+.2*sin(time*.8+position.x*2.+position.y); vNear=(1.-smoothstep(2.8,5.,-p.z));
      gl_PointSize=clamp(size/-p.z,1.,44.)*pixelRatio*(1.+energy*1.2); gl_Position=projectionMatrix*p;}`,
    fragmentShader: `varying vec3 vColor; varying float vEnergy; varying float vNear; varying float vTwinkle;
      void main(){float d=length(gl_PointCoord-.5); float soft=exp(-d*d*18.)*(1.-smoothstep(.32,.5,d));
      float core=exp(-d*d*150.); float a=mix(soft*.6+core*.4,soft*.3,vNear);
      gl_FragColor=vec4(mix(vColor,vec3(.72,1.,.96),vEnergy*.6),a*(.9+vEnergy*1.2)*vTwinkle);}`
  });
  scene.add(new THREE.Points(geometry, material));

  const atmosphereMaterial = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { time: { value: 0 }, pointer: { value: new THREE.Vector2() }, mood: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `varying vec2 vUv; uniform float time; uniform vec2 pointer; uniform float mood;
      float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);}
      void main(){vec2 uv=vUv+pointer*.018;float n=noise(uv*5.+vec2(time*.025,-time*.018))*.65+noise(uv*11.-time*.015)*.35;
      float cyan=exp(-length((uv-vec2(.75,.68))*vec2(2.4,2.))*3.);
      float pink=exp(-length((uv-vec2(.25,.35))*vec2(2.3,3.))*3.);
      float beam=pow(max(0.,1.-abs(uv.x+uv.y*.4-.98)),13.);
      vec3 color=vec3(.08,.18,.21)*cyan+vec3(.2,.025,.1)*pink+vec3(.09,.065,.17)*beam;
      color=mix(color,vec3(.28,.04,.13)*(pink+cyan*.3)+color*.6,max(0.,mood));
      gl_FragColor=vec4(color*(.7+n),mood<0. ? .32 : .72);}`
  });
  const atmosphereGeometry = new THREE.PlaneGeometry(38, 24);
  const atmosphere = new THREE.Mesh(atmosphereGeometry, atmosphereMaterial);
  atmosphere.position.z = -10; scene.add(atmosphere);

  const pointer = new THREE.Vector2(10, 10);
  const previousPointer = new THREE.Vector2(10, 10);
  const impulse = new THREE.Vector2();
  const target = new THREE.Vector2(), current = new THREE.Vector2(), velocity = new THREE.Vector2();
  let paused = false, enabled = true, intersecting = true, frame = 0, last = 0, elapsed = 0, disposed = false, lost = false;
  let moodTarget = 0;
  let pointerActive = false, viewportWidth = 1, viewportHeight = 1;
  const observer = new IntersectionObserver(([entry]) => { intersecting = entry.isIntersecting; sync(); });
  function render() { if (!lost && !disposed) renderer.render(scene, camera); }
  function resize() {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    viewportWidth = rect.width; viewportHeight = rect.height;
    renderer.setSize(rect.width, rect.height, false);
    camera.aspect = rect.width / rect.height; camera.updateProjectionMatrix();
    const halfHeight = Math.tan(THREE.MathUtils.degToRad(21)) * 8.5;
    const columns = Math.ceil(Math.sqrt(count * camera.aspect));
    const rows = Math.ceil(count / columns);
    // Stratified screen coverage, mapped into each depth plane. No central cluster.
    for (let i = 0; i < count; i++) {
      const k = i * 3;
      const nx = ((i % columns + seeds[i * 2]) / columns * 2 - 1) * 1.22;
      const ny = ((Math.floor(i / columns) + seeds[i * 2 + 1]) / rows * 2 - 1) * 1.22;
      const depth = (8.5 - origins[k + 2]) / 8.5;
      origins[k] = nx * halfHeight * camera.aspect * depth;
      origins[k + 1] = ny * halfHeight * depth;
      projectedSizes[i] = sizes[i] * (8.5 - origins[k + 2]);
    }
    positions.set(origins); speeds.fill(0); energies.fill(0);
    geometry.attributes.position.needsUpdate = true;
    geometry.attributes.size.needsUpdate = true;
    geometry.attributes.energy.needsUpdate = true;
    render();
  }
  function move(event: PointerEvent) {
    if (!finePointer.matches || paused || !enabled || !intersecting || event.pointerType === 'touch') return;
    const x = event.clientX / viewportWidth * 2 - 1;
    const y = -(event.clientY / viewportHeight) * 2 + 1;
    if (Math.abs(x) > 1 || Math.abs(y) > 1) { leave(); return; }
    previousPointer.copy(pointer); pointer.set(x, y);
    if (pointerActive) impulse.set(THREE.MathUtils.clamp((x - previousPointer.x) * 8, -1.5, 1.5), THREE.MathUtils.clamp((y - previousPointer.y) * 8, -1.5, 1.5));
    pointerActive = true; target.copy(pointer);
  }
  function leave() { pointerActive = false; pointer.set(10, 10); target.set(0, 0); impulse.set(0, 0); }
  function tick(now: number) {
    frame = 0;
    if (paused || !enabled || !intersecting || document.hidden || disposed || lost) return;
    const dt = Math.min((now - last) / 1000 || .016, .033); last = now; elapsed += dt;
    velocity.x += ((target.x - current.x) * 100 - velocity.x * 20) * dt;
    velocity.y += ((target.y - current.y) * 100 - velocity.y * 20) * dt;
    current.addScaledVector(velocity, dt);
    const reveal = 1 - Math.exp(-elapsed * 1.6);
    camera.position.set(current.x * .35, current.y * .22, 8.5 + (1 - reveal) * .65);
    mascot.style.transform = `perspective(1200px) translate3d(${current.x * 18}px,${-current.y * 12}px,0) rotateY(${current.x * 2}deg) rotateX(${current.y * 1.2}deg)`;
    halo.style.transform = `translate3d(${-current.x * 32}px,${current.y * 24}px,0)`;
    atmosphereMaterial.uniforms.mood.value += (moodTarget - atmosphereMaterial.uniforms.mood.value) * Math.min(1, dt * 2);
    atmosphereMaterial.uniforms.time.value = elapsed;
    material.uniforms.time.value = elapsed;
    atmosphereMaterial.uniforms.pointer.value.copy(current);
    layers.forEach((layer, i) => {
      const depth = Number(layer.dataset.depth) || 0;
      const x = current.x * depth + Math.sin(elapsed * .16 + i * 2) * 6;
      const y = -current.y * depth + Math.cos(elapsed * .19 + i * 2) * 8;
      layer.style.transform = `translate3d(${x}px,${y}px,0)`;
    });
    const halfHeight = Math.tan(THREE.MathUtils.degToRad(21)) * camera.position.z;
    for (let i = 0; i < count; i++) {
      const k = i * 3, v = i * 2, z = origins[k + 2];
      const depth = (camera.position.z - z) / camera.position.z;
      const px = pointer.x * halfHeight * camera.aspect * depth + camera.position.x;
      const py = pointer.y * halfHeight * depth + camera.position.y;
      const bx = origins[k] + Math.sin(elapsed * .17 + origins[k + 1] * .65 + z) * .25 * depth;
      const by = origins[k + 1] + Math.sin(elapsed * .14 + origins[k] * .7 + z) * .3 * depth;
      const dx = positions[k] - px, dy = positions[k + 1] - py;
      const distance = Math.hypot(dx, dy);
      const radius = 2.3 * depth;
      const influence = pointerActive ? Math.max(0, 1 - distance / radius) : 0;
      const push = influence * influence * 52 * depth;
      // Restoring spring + repulsion + tangential wake; all integrate using frame time.
      speeds[v] += ((bx - positions[k]) * 7 - speeds[v] * 5.5 + dx / (distance || 1) * push - dy / (distance || 1) * push * .55 + impulse.x * influence * 18) * dt;
      speeds[v + 1] += ((by - positions[k + 1]) * 7 - speeds[v + 1] * 5.5 + dy / (distance || 1) * push + dx / (distance || 1) * push * .55 + impulse.y * influence * 18) * dt;
      positions[k] += speeds[v] * dt; positions[k + 1] += speeds[v + 1] * dt;
      energies[i] += (influence - energies[i]) * Math.min(1, dt * 9);
    }
    impulse.multiplyScalar(Math.exp(-dt * 7));
    geometry.attributes.position.needsUpdate = true;
    geometry.attributes.energy.needsUpdate = true;
    render(); frame = requestAnimationFrame(tick);
  }
  function sync() {
    cancelAnimationFrame(frame); frame = 0; last = 0;
    if (!paused && enabled && intersecting && !document.hidden && !disposed && !lost) frame = requestAnimationFrame(tick);
    else render();
  }
  function visibility() { leave(); sync(); }
  function contextLost(event: Event) {
    event.preventDefault(); lost = true; sync();
    document.querySelectorAll('.scene-status, .conversation-scene-status').forEach(node => { node.textContent = 'Cena pausada. Recarregue a página para restaurar o efeito 3D.'; });
  }
  window.addEventListener('pointermove', move, { passive: true });
  document.addEventListener('pointerleave', leave); window.addEventListener('blur', leave);
  window.addEventListener('resize', resize); document.addEventListener('visibilitychange', visibility);
  canvas.addEventListener('webglcontextlost', contextLost);
  observer.observe(canvas); resize(); sync();
  return {
    setMood(value: 'presence' | 'affection' | 'rest') {
      moodTarget = value === 'rest' ? -1 : value === 'affection' ? 1 : 0;
      if (paused) { atmosphereMaterial.uniforms.mood.value = moodTarget; render(); }
    },
    setPaused(value: boolean) {
      paused = value; leave();
      if (value) {
        current.set(0, 0); velocity.set(0, 0); speeds.fill(0); energies.fill(0); positions.set(origins);
        geometry.attributes.position.needsUpdate = true; geometry.attributes.energy.needsUpdate = true;
        mascot.style.transform = ''; halo.style.transform = ''; camera.position.set(0, 0, 8.5);
        layers.forEach(layer => { layer.style.transform = ''; }); atmosphereMaterial.uniforms.pointer.value.set(0, 0);
      }
      sync();
    },
    setVisible(value: boolean) { enabled = value; leave(); if (value) resize(); sync(); },
    dispose() {
      disposed = true; cancelAnimationFrame(frame); observer.disconnect();
      window.removeEventListener('pointermove', move); document.removeEventListener('pointerleave', leave);
      window.removeEventListener('blur', leave); window.removeEventListener('resize', resize);
      document.removeEventListener('visibilitychange', visibility); canvas.removeEventListener('webglcontextlost', contextLost);
      geometry.dispose(); material.dispose(); atmosphereGeometry.dispose(); atmosphereMaterial.dispose();
      renderer.dispose();
    }
  };
}
