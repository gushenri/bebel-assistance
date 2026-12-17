"""Author Bebel's transparent overlay scenes for the official Skia/Skottie player."""
from pathlib import Path
import json, math, sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/bebel-lottie-player/public/projects/bebel')
pink=[1,.263,.557,1];cyan=[.522,.89,.867,1]
def prop(v):return {'a':0,'k':v}
def keys(values,linear=False):
 x1,y1,x2,y2=(0,0,1,1) if linear else (.2,.75,.34,.94)
 return {'a':1,'k':[{'t':t,'s':v if isinstance(v,list) else [v],'o':{'x':[x1],'y':[y1]},'i':{'x':[x2],'y':[y2]}} for t,v in values]}
def ellipse(w,h):return {'ty':'el','p':prop([0,0]),'s':prop([w,h]),'d':1,'nm':'Orbit geometry'}
def stroke(c,width=1,opacity=65,slot=None):
 color=prop(c)
 if slot:color['sid']=slot
 return {'ty':'st','c':color,'o':prop(opacity),'w':prop(width),'lc':2,'lj':2,'nm':'Brand stroke'}
def fill(c):return {'ty':'fl','c':prop(c),'o':prop(100),'r':1}
def layer(name,index,shapes,start,end,position=None,rotation=None,scale=None,opacity=None):
 return {'ddd':0,'ind':index,'ty':4,'nm':name,'sr':1,'ks':{'o':opacity or prop(100),'r':rotation or prop(0),'p':position or prop([256,256,0]),'a':prop([0,0,0]),'s':scale or prop([100,100,100])},'ao':0,'shapes':shapes,'ip':start,'op':end,'st':0,'bm':0}
def doc(name,frames,layers):return {'v':'5.12.2','fr':30,'ip':0,'op':frames,'w':512,'h':512,'nm':name,'ddd':0,'assets':[],'slots':{'accentColor':{'p':prop(pink)},'secondaryColor':{'p':prop(cyan)}},'layers':layers,'markers':[]}
portal=[]
portal.append(layer('Outer elliptical orbit',1,[ellipse(440,380),stroke(cyan,1,25,'secondaryColor')],0,180,rotation=prop(-24)))
portal.append(layer('Inner luminous arc',2,[ellipse(400,400),stroke(pink,1.5,65,'accentColor'),{'ty':'tm','s':prop(12),'e':prop(77),'o':prop(0),'m':1}],0,180,rotation=keys([(0,0),(180,360)],True)))
portal.append(layer('Counter orbit',3,[ellipse(420,312),stroke(cyan,1.2,55,'secondaryColor'),{'ty':'tm','s':prop(38),'e':prop(90),'o':prop(0),'m':1}],0,180,rotation=keys([(0,40),(180,-320)],True)))
for i in range(28):
 angle=i*math.tau/28;x,y=215*math.cos(angle),190*math.sin(angle)
 shape={'ty':'el','p':prop([x,y]),'s':prop([3 if i%7 else 5,3 if i%7 else 5]),'d':1}
 portal.append(layer(f'Orbital dust {i+1}',i+4,[shape,fill(cyan if i%3 else pink)],0,180,rotation=keys([(0,-24),(180,336)],True),opacity=prop(25 if i%7 else 85)))
aura=[];idx=1
for state,start in [('sleeping',0),('curious',60),('thinking',120),('happy',180)]:
 end=start+60
 aura.append(layer(state+' / resting contour',idx,[ellipse(392,392),stroke(cyan if state in ('thinking','happy') else pink,1,23)],start,end));idx+=1
 if state=='sleeping':
  aura.append(layer('Rest / breath',idx,[ellipse(366,366),stroke(pink,1.5,42,'accentColor')],start,end,scale=keys([(start,[98,98,100]),(start+30,[102,102,100]),(end,[98,98,100])])));idx+=1
 elif state in ('curious','thinking'):
  for j in range(1 if state=='curious' else 3):
   aura.append(layer(state+f' / orbit {j}',idx,[ellipse(374-j*16,374-j*16),stroke(cyan if j%2 else pink,2,65,'secondaryColor' if j%2 else 'accentColor'),{'ty':'tm','s':prop(0),'e':prop(30 if state=='thinking' else 70),'o':prop(0),'m':1}],start,end,rotation=keys([(start,j*120),(end,360+j*120)],True)));idx+=1
 else:
  for j in range(12):
   a=j*math.tau/12;points=[[0,-7],[0,7]]
   path={'ty':'sh','ks':prop({'i':[[0,0],[0,0]],'o':[[0,0],[0,0]],'v':points,'c':False})}
   aura.append(layer(f'Joy / ray {j+1}',idx,[path,stroke(pink if j%2 else cyan,2.5,85)],start,end,position=keys([(start,[256+170*math.cos(a),256+170*math.sin(a),0]),(start+24,[256+220*math.cos(a),256+220*math.sin(a),0]),(end,[256+220*math.cos(a),256+220*math.sin(a),0])]),rotation=prop(j*30+90),opacity=keys([(start,0),(start+8,90),(start+35,0),(end,0)])));idx+=1
 for j in range(6):
  a=j*math.tau/6
  aura.append(layer(state+f' / satellite {j+1}',idx,[{'ty':'el','p':prop([186*math.cos(a),186*math.sin(a)]),'s':prop([4,4]),'d':1},fill(cyan if j%2 else pink)],start,end,rotation=keys([(start,0),(end,0 if state in ('sleeping','happy') else 360)],True),opacity=prop(40)));idx+=1
for i,animation in enumerate([doc('Bebel · Presence portal',180,portal),doc('Bebel · Conversation aura',240,aura)],1):
 p=root/f'scene-{i}'/'lottie.json';p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  current=json.loads(p.read_text())
  if not current.get('nm','').startswith('Bebel ·'):raise RuntimeError('Refusing to replace an unrelated scene')
 p.write_text(json.dumps(animation,separators=(',',':'))+'\n')
 (p.parent/'controls.json').write_text(json.dumps({'controls':[{'sid':'accentColor','label':'Rosa Bebel'},{'sid':'secondaryColor','label':'Ciano Bebel'}]},indent=2)+'\n')
 print(p, 'frames',animation['op'],'layers',len(animation['layers']))
