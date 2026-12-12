import os,json
import numpy as np
from scipy.interpolate import PchipInterpolator
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
D=Path('../Dugong')
def load(n):return json.loads((D/('Dugong.'+n+'.json')).read_text('utf8'))
def save(n,v):(D/('Dugong.'+n+'.json')).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def sample(n,t):
 data=load(n+'.motion3')
 curves={}
 for c in data['Curves']:
  a=c['Segments'];curves[c['Id'][5:]]=np.interp(t,[0]+a[3::3],[a[1]]+a[4::3])
 return curves
def emit(n,ps,loop=False):
 num=len(next(iter(ps.values())))-1
 curves=[];count=0
 for k,values in ps.items():
  v=np.round(values,5)
  if np.ptp(v)<1e-5 and v[0]==0:continue
  s=[0,v[0]]
  for j in range(1,num+1):
   if j<num and v[j-1]==v[j]==v[j+1]:continue
   s.extend([0,round(j/60,7),v[j]]);count+=1
  curves.append(dict(Target='Parameter',Id='Param'+k,Segments=s,FadeInTime=.13,FadeOutTime=.15))
 meta=dict(Duration=round(num/60,7),Fps=60,Loop=loop,AreBeziersRestricted=True,CurveCount=len(curves),TotalSegmentCount=count,TotalPointCount=count+len(curves),UserDataCount=0,UserDataSize=0,TotalUserDataSize=0)
 save(n+'.motion3',dict(Version=3,Meta=meta,Curves=curves))
def lin(*xy):
 a,b=zip(*xy);return PchipInterpolator(a,b)(np.clip(t,a[0],a[-1]))
def blink(*times):
 return np.maximum.reduce([lin((u-.089,0),(u,1),(u+.066,1),(u+.20,0)) for u in times])
for n,dur,bb in [('demo',10,[5.86,6.96,8.52]),('hug',5.4,[.98,2.38,3.85]),('pat',3,[.48,1.52]),('sealidle',4,[1.23,3.12])]:
 t=np.arange(round(dur*60)+1)/60
 p=sample(n,t);p['SealBlink']=blink(*bb)
 if n=='demo':p['Wave']=lin((0,0),(.7,.13),(1,.98),(1.28,.24),(1.57,.89),(1.99,0))
 emit(n,p,n in ['demo','sealidle'])
t=np.arange(181)/60
wave=lin((0,0),(.42,.22),(.75,.97),(1.02,.17),(1.32,1),(1.61,.25),(1.92,.96),(2.23,.5),(2.64,0))
emit('wave',dict(GestureL=lin((0,0),(.16,.1),(.55,.98),(.83,.92),(1.28,.98),(2,.96),(2.27,.93),(2.79,0)),Wave=wave,MouthForm=.85*wave,AngleZ=3.1*wave,AngleX=-5*wave,BrowLY=.32*wave,BrowRY=.21*wave))
t=np.arange(61)/60
emit('sealblink',dict(SealBlink=blink(.33)))
m=load('model3');ref=m['FileReferences']
for key in ['Wave','SealBlink']:ref['Motions'][key]=[dict(File='Dugong.'+key.lower()+'.motion3.json')]
for key,label,pairs in [('desk','桌前坐姿',{'Desk':1}),('hello','抬手问好',{'GestureL':1,'GestureR':0,'Cuddle':0,'Wave':.86}),('sleep','海豹打盹',{'SealBlink':1,'SealNod':.68,'SealTail':.4})]:
 save(key+'.exp3',dict(Type='Live2D Expression',FadeInTime=.1 if key=='desk' else .35,FadeOutTime=.2,Parameters=[dict(Id='Param'+k,Value=v,Blend='Overwrite') for k,v in pairs.items()]))
 if not any(q['Name']==label for q in ref['Expressions']):ref['Expressions'].append(dict(Name=label,File='Dugong.'+key+'.exp3.json'))
save('model3',m)
