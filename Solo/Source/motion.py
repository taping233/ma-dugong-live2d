import json,numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
root=Path('../Dugong')
stats=json.load(open('params.json'))
F=60
def make(name,dur,keys,blinks,syllables=(),loop=False):
 global P
 n=int(dur*F);t=np.arange(n+1)/F
 def interp(data):
  x,y=zip(*data)
  return PchipInterpolator(x,y)(np.clip(t,x[0],x[-1]))
 def lag(y,d):return np.interp(t-d,t,y)
 def smooth(v,d):return gaussian_filter1d(v,d*F,mode='nearest')
 def follow(v,d):
  z=smooth(lag(v,d),d*.68)
  return z+.16*(z-lag(z,d*1.4))
 a=np.array(keys).T
 x,y,z,l,r,sm,lean=[smooth(interp(list(zip(a[0],i))),.035) for i in a[1:]]
 breath=interp([(0,0),(.14*dur,.88),(.36*dur,.03),(.47*dur,.68),(.63*dur,.09),(.76*dur,.96),(dur,0)])
 if dur<4:breath*=.26
 if dur>=5:
  y+=.85*breath;z+=.42*(lag(breath,.17)-breath)
 bx=follow(x,.13)*.25;by=follow(y,.105)*.25;bz=follow(z,.18)*.38
 roll=follow(lean,.10)
 P=dict(AngleX=x,AngleY=y,AngleZ=z,BodyAngleX=bx,BodyAngleY=by,BodyAngleZ=bz,BodyLean=roll,Breath=breath,BrowLY=l,BrowRY=r,BrowLAngle=.54*l-.17*r,BrowRAngle=.54*r-.17*l,BrowLForm=.4*l,BrowRForm=.4*r,MouthForm=sm,MouthCornerL=.46*sm+.13*l,MouthCornerR=.42*sm+.2*r,MouthX=.15*(r-l))
 for side,delay in [('L',0),('R',.012)]:
  op=1-.12*np.maximum(sm,0)
  for mid,length in blinks:
   m=mid+delay
   op=np.minimum(op,interp([(m-.083,1),(m-.047,.63),(m,0),(m+length,0),(m+length+.064,.64),(m+length+.15,1)]))
  P['Eye'+side+'Open']=op
 if syllables:
  opening=np.zeros(n+1);width=opening.copy();shift=opening.copy()
  for mid,secs,amp,wide in syllables:
   u=(t-mid)/secs
   pulse=np.cos(np.clip(np.where(u<0,u/0.43,u/0.57),-1,1)*np.pi/2)**2
   opening+=amp*pulse;width+=wide*pulse;shift+=amp*np.roll(pulse,2)
  P.update(MouthOpenY=smooth(opening,.016),MouthPuckerWiden=smooth(width,.03),JawOpen=smooth(shift,.042)*.54)
  P['AngleY']-=.7*smooth(shift,.07)
 if name!='blink':
  inertia=follow(bx,.13)-bx
  P.update(ArmLSwing=.13*inertia-.052*roll-.09*by,ArmRSwing=.14*lag(inertia,.036)-.05*roll+.078*by,HairFront11=.055*(follow(x,.091)-x)+.055*(follow(z,.075)-z),BustX=.1*inertia+.034*bx,BustY=.15*breath+.08*(follow(by,.1)-by),BrowLSpring=.55*(follow(l,.053)-l),BrowRSpring=.55*(follow(r,.053)-r))
  if name in ('demo','talk'):
   P['ArmLSwing']-=smooth(interp([(0,0),(2.25,0),(2.75,.55),(3.1,.49),(3.4,.78),(3.95,.52),(4.42,0),(5.23,0),(5.58,.29),(5.87,0)]),.075)
   P['ArmRSwing']+=smooth(interp([(0,0),(1.12,0),(1.42,.32),(1.93,0),(5.32,0),(5.62,.38),(5.96,0),(6.57,0),(6.95,.72),(7.52,.45),(8.1,0)]),.074)
 else:P={k:v for k,v in P.items() if 'Eye' in k}
 if name=='idle':
  P={k:v for k,v in P.items() if not k.startswith('Mouth')}
 def line(*keys):return interp(keys)
 if name in ('demo','talk','present','point','hug','pat','sealidle'):
  if name in ('present','point','hug','pat','sealidle'): P={}
  if name in ('demo','talk','present'):
   P['GestureL']=line((0,0),(.43,0),(.54,.18),(.87,1),(1.12,.89),(1.37,.99),(1.78,.87),(2.21,.05),(2.25,0))
  if name in ('demo','talk','point'):
   shift=0 if name=='point' else 2.16
   P['GestureR']=interp([(x+shift,y) for x,y in [(0,0),(.19,0),(.27,.18),(.63,1),(.88,.91),(1.16,1),(1.34,.94),(1.67,.92),(2.08,.09),(2.14,0)]])
  if name in ('demo','hug'):
   t0=4.8 if name=='demo' else 0
   def H(*pairs):return interp([(u+t0,z) for u,z in pairs])
   P['Cuddle']=H((0,0),(.16,1),(4.98,1),(5.09,0))
   P['Seal']=H((0,0),(.28,0),(.46,.33),(.82,1),(1.02,.937),(1.39,.986),(2.12,.967),(2.58,.99),(3.55,.98),(4.27,.986),(4.61,.55),(4.86,0))
   for hand,delay in [('GestureL',.035),('GestureR',0)]:
    P[hand]=P.get(hand,0)+H((.21+delay,0),(.34+delay,.28),(.56+delay,.81),(.87+delay,1),(1.14+delay,.95),(1.55,.997),(4.26,.99),(4.5+delay,.74),(4.89+delay,0))
  if name in ('demo','hug','pat','sealidle'):
   if name=='sealidle':
    P.update(SealTail=line((0,0),(.36,-.47),(.78,.51),(1.18,-.31),(1.59,.1),(2.3,0),(2.63,-.7),(2.96,.68),(3.39,-.16),(4,0)),SealNod=line((0,0),(.54,.42),(.86,-.12),(1.36,.19),(1.9,0),(2.9,-.36),(3.67,.28),(4,0)))
   else:
    t0={'demo':6.2,'hug':1.4,'pat':0}[name]
    def G(*pairs):return interp([(u+t0,z) for u,z in pairs])
    P['Pat']=G((0,0),(.39,1),(.64,.26),(.89,.84),(1.14,.25),(1.57,.97),(1.95,.07),(2.18,0))
    P['SealNod']=G((0,0),(.47,-.6),(.7,.9),(.97,-.42),(1.19,.81),(1.49,-.45),(1.97,.67),(2.28,-.1),(2.55,0))
    P['SealTail']=G((0,0),(.48,-.84),(.73,.9),(.91,-.56),(1.2,.84),(1.45,-.84),(1.73,.31),(2.12,-.67),(2.44,.31),(2.69,0))
   if name=='demo':
    P['AngleY']-=line((0,0),(4.92,0),(5.49,3),(5.88,0),(6.41,0),(6.98,8),(7.63,6),(8.1,0))
    P['AngleX']-=line((0,0),(4.92,0),(5.62,6),(6.06,1),(6.3,2),(6.89,23),(7.49,19),(8.12,0))
    P['MouthForm']+=line((0,0),(5.05,0),(5.73,.55),(7.9,.23),(8.34,0))
 curves=[];frames=[{} for _ in range(n)];count=0
 for key,v in P.items():
  k='Param'+key
  assert k in stats,k
  v=np.clip(v,stats[k]['min'],stats[k]['max'])
  # vanish residual inertia before the seam
  fade=np.clip((dur-t)/min(.26,dur/5),0,1)
  v=v[0]+(v-v[0])*fade**2*(3-2*fade)
  if np.ptp(v)<.001:continue
  v=np.round(v,5)
  for i in range(n):frames[i][k]=v[i]
  seg=[0,v[0]]
  for j in range(1,n+1):
   if j<n and v[j-1]==v[j]==v[j+1]:continue
   seg.extend([0,round(j/F,7),v[j]]);count+=1
  curves.append(dict(Target='Parameter',Id=k,Segments=seg,FadeInTime=.12,FadeOutTime=.2))
 meta=dict(Duration=dur,Fps=F,Loop=loop,AreBeziersRestricted=True,CurveCount=len(curves),TotalSegmentCount=count,TotalPointCount=count+len(curves),UserDataCount=0,TotalUserDataSize=0)
 (root/('Dugong.'+name+'.motion3.json')).write_text(json.dumps(dict(Version=3,Meta=meta,Curves=curves),separators=(',',':')))
 if name=='demo':json.dump(frames,open('poses.json','w'))
def zero(t):return (t,0,0,0,0,0,0,0)
sy=[(.55,.30,.42,.48),(.77,.26,.69,-.47),(.98,.29,.29,.69),(1.27,.39,.8,.35),(1.52,.25,.39,-.34),(1.77,.34,.54,.58),(2.54,.26,.34,-.38),(2.77,.35,.61,.52),(3.04,.31,.49,.41),(3.32,.42,.87,-.66),(3.61,.27,.34,.24),(3.86,.38,.56,.6),(4.55,.30,.48,.45),(4.79,.32,.78,-.58),(5.03,.26,.33,.76),(5.27,.28,.45,.18),(5.56,.46,.87,.52),(6.59,.39,.49,-.55),(6.88,.32,.72,.68),(7.13,.29,.44,-.49),(7.37,.36,.67,.55),(7.69,.4,.48,-.34),(8.32,.32,.47,.75),(8.59,.42,.76,-.32),(8.9,.34,.38,.64)]
# listen, address, question, contradict, emphasize, amused close
keys=[zero(0),(.23,-3,3,1,.38,.28,.1,.12),(.57,7,1,-1,.29,.2,.23,.75),(.8,9,-4,-1.7,-.15,-.12,.1,1.3),(1.15,8,1,-1.4,.3,.21,.24,1.5),(1.39,6,-4,0,.01,-.12,.1,1.3),(1.88,4,2,.65,.12,.04,.31,.5),(2.12,3,1,.5,.05,.1,.16,.3),(2.31,1,-2,-.3,.02,.63,-.11,0),(2.73,-15,4,5,-.32,.88,-.33,-2),(3.1,-13,3,5.7,-.29,.8,-.3,-2.5),(3.41,-11,7,4.2,-.15,.91,-.18,-2.2),(3.97,-9,3,4.6,-.25,.62,-.29,-1.5),(4.2,-9,2,4.2,-.21,.51,-.33,-1.4),(4.5,6,0,-1,-.51,-.37,-.32,.8),(4.79,-4,-1,.45,-.45,-.5,-.39,.3),(5.1,3,1,-.4,-.23,-.32,-.22,.3),(5.37,1,4,-.1,.24,.17,-.1,0),(5.61,0,-9,0,-.6,-.47,-.27,-.5),(5.84,0,-3,.2,-.27,-.29,-.29,-.1),(6.21,1,-4,.2,-.17,-.12,-.14,0),(6.51,8,3,-2,.46,.27,.09,1.3),(6.95,15,1,-4,.67,.04,.35,2.1),(7.45,13,-2,-3.2,.14,.22,.4,2.4),(7.9,11,2,-2.5,.26,.31,.24,1.6),(8.13,8,3,-1,.37,.35,.36,1.1),(8.6,0,-6,.6,.12,.05,.67,.1),(8.97,-2,1,1,.44,.27,.9,-.4),(9.38,-1,.3,.8,.24,.19,.73,-.2),zero(9.94),zero(10)]
make('demo',10,keys,[(.31,.018),(2.28,.025),(4.32,.052),(6.32,.037),(8.07,.014),(9.28,.05)],sy,True)
make('talk',6.4,keys[:21]+[zero(6.4)],[(2.29,.04),(4.32,.035)],sy[:17])
make('idle',14,[zero(0),(1.56,2,.8,-.6,.06,.04,0,.4),(2.52,1.4,.2,-.3,.03,.1,0,.3),(3.12,-5,1,1,.22,.08,0,-.4),(4.8,-4.5,.3,1.3,.13,.06,0,-1),(6,-3,-.5,.4,.04,.03,0,-.7),(6.8,1,0,-.5,0,.05,0,0),(8.75,.1,-1,.4,.03,.08,0,0),(9.27,4.5,1,-1.2,.07,.24,0,.9),(11.4,3.3,.2,-.8,.06,.17,0,1.2),(12.4,.4,-.6,.3,.06,0,0,.3),zero(14)],[(2.75,.032),(6.29,.025),(9.01,.03),(12.04,.04),(12.34,.011)],loop=True)
make('nod',1.65,[zero(0),(.24,0,3,0,.22,.18,.1,0),(.5,1,-12,.6,-.36,-.34,0,.1),(.79,1,1,.55,.03,.11,.18,.2),(1.03,0,-3,.1,.02,.04,.23,0),zero(1.65)],[(.46,.04)])
make('shake',1.9,[zero(0),(.17,-3,1,0,.25,.02,-.12,0),(.48,14,-2,-2,-.24,-.21,-.23,1),(.89,-12,0,1.5,-.09,-.26,-.29,-.75),(1.22,5,-1,-.65,-.08,-.16,-.11,.13),(1.54,-1,0,.15,.06,.05,0,0),zero(1.9)],[(.28,.036)])
make('blink',.55,[zero(0),zero(.55)],[(.15,.037)])


for title,seconds in [('present',2.6),('point',2.5),('hug',5.4),('pat',3),('sealidle',4)]:
 make(title,seconds,[zero(0),zero(seconds)],[],loop=title=='sealidle')
