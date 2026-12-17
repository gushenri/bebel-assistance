/** Decorative canvas only. No application or agent state is inferred here. */
export function createAmbientMotion(canvas: HTMLCanvasElement, graphics: HTMLElement[]) {
  const context = canvas.getContext('2d', { alpha: true });
  if (!context) return { setPaused(_value: boolean) {}, setMode(_mode: string) {}, dispose() {} };
  const ctx = context;
  const fine = matchMedia('(hover: hover) and (pointer: fine)');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const events = new AbortController();
  const on = { signal: events.signal };
  let width=1, height=1, frame=0, last=0, elapsed=0, paused=false, disposed=false, mode='companion';
  let pointer={x:-1000,y:-1000,active:false};
  // A physical spring preserves velocity when the pointer changes direction.
  const spring={x:0,y:0,vx:0,vy:0};
  const trail: {x:number;y:number;life:number}[]=[];
  type Particle={x:number;y:number;ox:number;oy:number;vx:number;vy:number;depth:number;phase:number;color:number};
  let particles:Particle[]=[];
  const colors=['#bfc5cf','#ff438e','#85e3dd'];
  const sprites=colors.map(color=>{
    const sprite=document.createElement('canvas');sprite.width=sprite.height=48;
    const c=sprite.getContext('2d')!;
    const g=c.createRadialGradient(24,24,0,24,24,24);g.addColorStop(0,color);g.addColorStop(.12,color);g.addColorStop(.35,color+'55');g.addColorStop(1,color+'00');c.fillStyle=g;c.fillRect(0,0,48,48);return sprite;
  });
  function resize(){
    const rect=canvas.getBoundingClientRect();width=Math.max(1,rect.width);height=Math.max(1,rect.height);
    const ratio=Math.min(devicePixelRatio||1,1.5);canvas.width=Math.round(width*ratio);canvas.height=Math.round(height*ratio);ctx.setTransform(ratio,0,0,ratio,0,0);
    const count=width<760?480:1500;
    particles=Array.from({length:count},(_,i)=>({x:Math.random()*width,y:Math.random()*height,ox:0,oy:0,vx:0,vy:0,depth:i%10<7?.25:i%10<9?.6:1,phase:Math.random()*Math.PI*2,color:i%7===0?2:i%3===0?1:0}));
    trail.length=0;draw(0);sync();
  }
  function resetPointer(){pointer.active=false;trail.length=0;spring.vx=spring.vy=0;spring.x=spring.y=0;graphics.forEach(g=>g.style.transform='');}
  function draw(dt:number){
    ctx.clearRect(0,0,width,height);
    const active=pointer.active&&!paused&&!reduced.matches&&mode!=='focus'&&mode!=='chat';
    const density=mode==='focus'?.18:mode==='chat'?.3:1;
    for(let i=0;i<particles.length*density;i++){
      const p=particles[i];
      if(dt){
        p.x+=Math.sin(elapsed*.12+p.phase)*p.depth*dt*3;p.y-=dt*(2+p.depth*7);
        if(p.y< -15)p.y=height+15;if(p.x< -15)p.x=width+15;if(p.x>width+15)p.x=-15;
        const dx=p.x+p.ox-pointer.x,dy=p.y+p.oy-pointer.y,d=Math.hypot(dx,dy),radius=145;
        if(active&&d<radius){const force=(1-d/radius)*280*p.depth;p.vx+=(dx/(d||1)*force-dy/(d||1)*force*.3)*dt;p.vy+=(dy/(d||1)*force+dx/(d||1)*force*.3)*dt;}
        p.vx+=(-p.ox*8-p.vx*5)*dt;p.vy+=(-p.oy*8-p.vy*5)*dt;p.ox+=p.vx*dt;p.oy+=p.vy*dt;
      }
      const x=p.x+p.ox,y=p.y+p.oy;
      // Negative space remains quieter around the mascot and reading surfaces.
      const central=Math.abs(x-width*.5)<width*.16&&y>height*.15&&y<height*.65;
      const alpha=(.32+.22*Math.sin(elapsed*.65+p.phase))*(central?.35:1);
      ctx.globalAlpha=Math.max(.08,alpha);
      const size=p.depth===1?9:p.depth===.6?4:2.4;
      ctx.drawImage(sprites[p.color],x-size/2,y-size/2,size,size);
    }
    if(active){
      if(dt){trail.push({x:pointer.x,y:pointer.y,life:1});if(trail.length>28)trail.shift();}
      for(let i=trail.length-1;i>=0;i--){const t=trail[i];t.life-=dt*2.2;if(t.life<=0){trail.splice(i,1);continue;}ctx.globalAlpha=t.life*.28;ctx.drawImage(sprites[1],t.x-16,t.y-16,32,32);}
      ctx.globalAlpha=.45;ctx.strokeStyle=colors[1];ctx.lineWidth=.8;ctx.beginPath();ctx.arc(pointer.x+spring.x*.1,pointer.y+spring.y*.1,18,0,Math.PI*2);ctx.stroke();
    }
    ctx.globalAlpha=1;
  }
  function tick(time:number){
    if(disposed)return;
    const dt=Math.min((time-(last||time))/1000,.035);last=time;elapsed+=dt;
    const tx=pointer.active?(pointer.x/width-.5)*2:0,ty=pointer.active?(pointer.y/height-.5)*2:0;
    spring.vx+=((tx-spring.x)*100-spring.vx*10)*dt;spring.vy+=((ty-spring.y)*100-spring.vy*10)*dt;spring.x+=spring.vx*dt;spring.y+=spring.vy*dt;
    graphics.forEach((g,i)=>{const depth=Number(g.dataset.motionDepth)||10;g.style.transform=`translate3d(${spring.x*depth}px,${spring.y*depth}px,0) rotate(${spring.x*(i%2?2:-2)}deg)`;});
    draw(dt);frame=requestAnimationFrame(tick);
  }
  function sync(){cancelAnimationFrame(frame);last=0;if(!disposed&&!paused&&!reduced.matches&&!document.hidden)frame=requestAnimationFrame(tick);else{resetPointer();draw(0);}}
  window.addEventListener('pointermove',event=>{if(!fine.matches||paused||reduced.matches||event.pointerType==='touch')return;const target=event.target as HTMLElement;pointer={x:event.clientX,y:event.clientY,active:!target.closest('button,textarea,input,select,.spatial-panel,dialog')};}, {...on,passive:true});
  document.addEventListener('pointerleave',resetPointer,on);window.addEventListener('blur',resetPointer,on);
  document.addEventListener('visibilitychange',sync,on);fine.addEventListener('change',()=>{resetPointer();sync();},on);reduced.addEventListener('change',sync,on);
  const observer=new ResizeObserver(resize);observer.observe(canvas);resize();
  return {
    setPaused(value:boolean){paused=value;sync();},
    setMode(value:string){mode=value;if(value==='focus'||value==='chat')resetPointer();draw(0);},
    dispose(){disposed=true;cancelAnimationFrame(frame);events.abort();observer.disconnect();resetPointer();ctx.clearRect(0,0,width,height);}
  };
}
