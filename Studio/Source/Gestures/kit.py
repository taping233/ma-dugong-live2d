import numpy as np,sys,json,itertools
from pathlib import Path
from PIL import Image
from mesh import build
import os
os.chdir(Path(__file__).resolve().parent)
root=Path('../../Dugong')
if not root.exists():root=Path('../../Dugong')
(root/'Dugong.2048').mkdir(parents=True,exist_ok=True)
atlas=Image.new('RGBA',(2048,2048))
sheet=Image.open('sheet.png').convert('RGBA');atlas.paste(sheet,(0,0))
for i,s in enumerate('LR'):
 pic=Image.open('arm'+s+'.png')
 atlas.paste(pic.crop((210 if i==0 else 734,955,404 if i==0 else 928,1148)),(1350+230*i,20))
# Each detached eye keeps its own source pixels. Restore the underlying face
# with a local shade continuation and preserve the far cheek contour.
eyes=[]
for n,(cx,cy,rx,ry,tilt) in enumerate([(94,283,31.3,26.1,-51),(189,241,33.4,30.5,-30)]):
 l,t=cx-42,cy-42
 src=np.array(sheet.crop((l,t,l+84,t+84)))
 yy,xx=np.mgrid[t:t+84,l:l+84]
 a=np.deg2rad(tilt);dx=xx-cx+.5;dy=yy-cy+.5
 rr=np.sqrt(((dx*np.cos(a)+dy*np.sin(a))/rx)**2+((dy*np.cos(a)-dx*np.sin(a))/ry)**2)
 m=np.clip((1.115-rr)*20,0,1)
 # Recover the gray fur and pale muzzle behind the eye.
 tone=np.clip((yy-295+(xx-119)*.43)/7+.5,0,1)
 c=np.array([129,126,132])+tone[:,:,None]*np.array([84,79,77])
 contour=64.6+.0038*(yy-319)**2
 edge=xx-contour
 c=c+(np.array([48,26,22])-c)*np.clip(4.2-edge,0,1)[:,:,None]
 base=np.dstack([c,255*np.clip(edge+.5,0,1)])
 atlas.paste(Image.fromarray(np.clip(src*(1-m[:,:,None])+base*m[:,:,None],0,255).astype('uint8')),(l,t))
 src[:,:,3]=(src[:,:,3]*np.clip((1.09-rr)*24,0,1)).astype('uint8')
 tx=1390+120*n
 atlas.paste(Image.fromarray(src),(tx,360))
 eyes.append((n,cx,cy,tx))

# Resting lid shape, sampled from the dark outer contour.
y,x=np.mgrid[-15:15,-33:33]
alpha=np.clip((2.8-np.abs(y-3+.009*x*x))*.96,0,1)*np.clip((24-np.abs(x))*.36,0,1)
lid=np.zeros((30,66,4),np.uint8)
lid[:,:,:3]=[31,18,15]
lid[:,:,3]=(alpha*255).astype('uint8')
atlas.paste(Image.fromarray(lid),(1650,360))
atlas.save(root/'Dugong.2048/texture_01.png')
items=[]
def mesh(name,box,params,fn,order=0,nx=10,ny=10):
 l,t,r,b=box
 x,y=np.meshgrid(np.linspace(l,r,nx+1),np.linspace(t,b,ny+1))
 pts=np.stack([x.ravel(),y.ravel()],axis=1)
 indices=[]
 for j in range(ny):
  for i in range(nx):
   a=j*(nx+1)+i;c=a+nx+1;indices.extend([a,a+1,c+1,a,c+1,c])
 forms=[fn(pts.copy(),*v[::-1]) for v in itertools.product(*list(params.values())[::-1])]
 item=dict(name=name,params={'Param'+k:v for k,v in params.items()},forms=forms,uv=pts/2048,indices=indices)
 if order:item['order']=order
 items.append(item)
def rotated(p,angle):
 c=np.cos(np.deg2rad(angle));s=np.sin(np.deg2rad(angle))
 return p@np.array([[c,s],[-s,c]])
g=[0,.036,.039,.08,.25,.2501,.45,.65,.83,1]
desk=[0,.4999,.5,1]
def seated_elbow(side,v,h):
 sign=-1 if side=='L' else 1
 q=np.clip(v,0,1)
 base=np.array([764.5+sign*313,1357])
 return base*(1-q)+q*elbow(side,1,h)+np.array([sign*6,-15])*(4*q*(1-q))*(1-h)
def elbow(side,v,h):
 f=max(0,(v-.08)/.92)
 sign=-1 if side=='L' else 1
 return np.array([764.5+sign*(297+f*(55-91*h)),1326+f*(-24+81*h)])
def upper(p,v,h,d):
 h=min(1,h/.07)
 x0=1350+230*i
 p=p-[x0,20]+[406 if i==0 else 930,1145]
 t=np.clip((p[:,1]-1210)/112,0,1)
 cap=np.clip((p[:,1]-1278)/60,0,1)**2
 side=1 if i else -1
 center=764.5+side*(257+36*t)
 spread=p[:,0]-center
 w=t*v*(1-h)
 p[:,1]+=spread*side*(-.53)*w*(1-.55*cap)-cap*9
 p[:,0]+=spread*(-.1*w-.14*t*h*v-.37*cap)+side*cap*5
 if d>=.5:
  p+=t[:,None]*(seated_elbow(s,v,h)-elbow(s,0,h))
  return 1.,p
 p+=t[:,None]*(elbow(s,v,h)-elbow(s,0,h))
 return float(v>=.039),p
for i,s in enumerate('LR'):
 x0=1350+230*i
 mesh('Upper'+s,(x0,20,x0+194,213),{'Gesture'+s:g,'Cuddle':[0,.07,1],'Desk':desk},upper,24+i,12,24)
def smooth(u):
 t=np.clip(u,0,1)
 return t*t*(3-2*t)
def seal(p,v,nod,tail,pat):
 # The head rotates as a unit. Spread the bend over the neck rather than the eyes.
 x=p[:,0].copy();y=p[:,1].copy()
 wn=1-smooth((x-225)/225)
 wt=smooth((x-406)/171)
 p+=wn[:,None]*(rotated(p-[316,328],-9*nod)+[316,328]-p)
 p+=wt[:,None]*(rotated(p-[492,396],26*tail)+[492,396]-p)
 p=(p-[365,352])*.88
 p[:,1]+=15*pat*np.exp(-((x-472)/123)**2)*smooth((483-y)/143)
 p=rotated(p,-7*(1-v)+nod*1.25)+[765,1245+np.interp(v,[0,.12,.47,.77,1],[740,569,182,65,0])+2*nod]
 return min(1,v/.12),p
sealparams={'Seal':[0,.12,.47,.77,1],'SealNod':[-1,0,1],'SealTail':[-1,0,1],'Pat':[0,1]}
mesh('Seal',(43,142,696,561),sealparams,seal,0,38,26)
def blink(p,v,nod,b):
 # Close perpendicular to the inclined eye axis. The compressed eye keeps a
 # curved lower edge; the upper lid meets it at the last key.
 u=rotated(p-[tx+42,402],24)
 u[:,1]=u[:,1]*(1-.966*b)+b*(8-.010*u[:,0]**2)
 u[:,0]*=1-.22*b
 q=rotated(u,-24)+[cx,cy]
 opacity,pts=seal(q,v,nod,0,0)
 return opacity*(1-smooth((b-.69)/.25)),pts
def lidpose(p,v,nod,b):
 q=rotated(p-[1683,375],-24)+[cx+2,cy+5]
 opacity,pts=seal(q,v,nod,0,0)
 return opacity*smooth((b-.66)/.25),pts
for n,cx,cy,tx in eyes:
 mesh('SealEye'+str(n+1),(tx,360,tx+84,444),{'Seal':sealparams['Seal'],'SealNod':[-1,0,1],'SealBlink':[0,.55,.7,.83,.94,1]},blink,0,12,10)
 mesh('SealLid'+str(n+1),(1650,360,1716,390),{'Seal':sealparams['Seal'],'SealNod':[-1,0,1],'SealBlink':[0,.55,.7,.83,.94,1]},lidpose,0,8,3)
def fore(p,v,h,d,pat=0):
 if d>=.5:
  h=min(1,h/.07)
  left=s=='L'
  pos=seated_elbow(s,v,h)
  sign=-1 if left else 1
  if hold:
   p=(p-[1107,951])*(.575+.045*v)
   if left:p[:,0]*=-1
   angle=sign*((-18 if left else -20)*(1-v)+v*((10 if not left else -4) if h else 98))
   if not left and h:angle+=pat*25*v;pos[1]-=pat*10*v
   return float(h or v<=.25),rotated(p,angle)+pos
  if left:
   p=(p-[417,1101])*.64
   angle=np.interp(v,[.25,.45,.65,.83,1],[123,99,65,34,17])
   wrist=np.array([-67,-85])
   bend=smooth((np.linalg.norm(p,axis=1)-66)/88)
   p+=bend[:,None]*(rotated(p-wrist,pat*15*v)+wrist-p)
   angle+=pat*11*v
  else:
   p=(p-[951,528])*.71
   angle=np.interp(v,[.25,.45,.65,.83,1],[-79,-60,-34,-9,8])
  p*=np.interp(v,[.25,.55,1],[.81,1,1])
  return float(v>.25 and h==0),rotated(p,angle)+pos
 h=min(1,h/.07)
 f=max(0,(v-.08)/.92)
 pos=elbow(s,v,int(hold))
 sign=-1 if s=='L' else 1
 if hold:
  p=(p-[1107,951])*.62
  if s=='L':p[:,0]*=-1
  angle=sign*(-77*(1-f)+f*(10 if s=='R' else -4))
  if s=='R':angle+=pat*25;pos[1]-=pat*10
 elif s=='L':
  p=(p-[417,1101])*.64;angle=-124*(1-f)+f*14
  # The elbow follows first, the wrist rotates further around its own hinge.
  wrist=np.array([-67,-85])
  bend=smooth((np.linalg.norm(p,axis=1)-66)/88)
  p+=bend[:,None]*(rotated(p-wrist,pat*15*f)+wrist-p)
  angle+=(pat*11+3)*f
 else:
  p=(p-[951,528])*.71;angle=159*(1-f)+f*8
 # Shorten the first few degrees to match the relaxed hand at the switch.
 p*=1-(.1 if s=='L' else .24)*max(0,1-f/.45)
 return float(v>=.039)*(h if hold else 1-h),rotated(p,angle)+pos
for s in 'LR':
 for hold in [False,True]:
  name=('Hug'+s) if hold else ('Palm' if s=='L' else 'Point')
  box=(660,845,1210,1060) if hold else ((60,745,513,1205) if s=='L' else (825,78,1066,622))
  mesh(name,box,{'Gesture'+s:g,'Cuddle':[0,.07,1],'Desk':desk,**({'Pat':[0,1]} if name=='HugR' else {'Wave':[-1,0,1]} if name=='Palm' else {})},fore,0,18,16)
# The camera is 3072 x 1728. With the original character origin retained,
# y=1330 is 1325 pixels below the top, matching texture row 589.
def rectangle(x,y,w,h):
 return np.array([[x,y],[x+w,y],[x+w,y+h],[x,y+h]],float)
def plane(name,order,tex,uv,params,forms):
 items.append(dict(name=name,order=order,parent=-1,texture=tex,uv=uv/2048,
                   params=params,forms=forms,indices=[0,1,2,0,2,3]))
backdrops=Image.new('RGBA',(2048,2048))
for j in range(3):
 image=Image.open('desk%d.png'%j).convert('RGBA')
 tx=16
 ty=[1260,16,800][j]
 dest=atlas if j==0 else backdrops
 dest.paste(image,(tx,ty))
 for front in [False,True]:
  y=1330 if front else 5
  height=1733-y
  uv=rectangle(tx+.5,ty+(589 if front else .5),1343,178.5 if front else 767)
  xy=rectangle(-768,y,3072,height)
  plane(('Desk' if front else 'Backdrop')+str(j),(143 if front else 3)+j,1 if j==0 else 2,
        uv,{'ParamScene':[0,1,2]},[(float(k>=j),xy) for k in range(3)])
# Soft contact and cast shadows, bound to arm elevation, not the background.
sy,sx=np.mgrid[-1:1:192j,-1:1:512j]
shade=np.zeros((192,512,4),'uint8')
shade[:,:,:3]=[46,24,30]
shade[:,:,3]=np.clip(116*np.exp(-4*(sx*sx+sy*sy))-2,0,255).astype('uint8')
backdrops.paste(Image.fromarray(shade),(16,1632))
uv=rectangle(16,1632,512,192)
plane('BodyShadow',146,2,uv,{'ParamDesk':desk},[(.65,rectangle(120,1330,1280,170)) for _ in desk])
for j,s in enumerate('LR'):
 forms=[]
 sign=2*j-1
 for h in [0,.07,1]:
  for v in g:
   lift=smooth(v/.52)*(1-int(h>0))
   center=764+sign*(207+85*lift)
   xy=rectangle(center-232,1353-20*lift,464,178+45*lift)
   xy[:,1]-=(xy[:,0]-center)*sign*.087
   forms.append((.8-.68*lift,xy))
 plane('ArmShadow'+s,147+j,2,uv,{'ParamGesture'+s:g,'ParamCuddle':[0,.07,1]},forms)
# Per-scene spill and soft shadows on the tabletop
plane('SealShadow',149,2,uv,{'ParamSeal':sealparams['Seal']},[(q*.9,rectangle(240,1340,1056,164)) for q in sealparams['Seal']])
for j,(lit,dim) in enumerate([([255,164,78],[24,44,106]),([30,57,112],[255,192,101]),([99,182,231],[252,245,212])]):
 xg,yg=np.meshgrid(np.linspace(0,1,352),np.linspace(0,1,200))
 grad=np.empty((200,352,4),'uint8')
 grad[:,:,:3]=(np.array(lit)*(1-xg[...,None])+xg[...,None]*np.array(dim))
 grad[:,:,3]=np.uint8((.28+.72*abs(xg-.5)*2)*[34,24,22][j])
 ox=603+376*j
 backdrops.paste(Image.fromarray(grad),(ox,1660))
 plane('Ambient'+str(j),300+j,2,rectangle(ox+.5,1660.5,351,199),{'ParamScene':[0,1,2]},[(float(j==k),rectangle(-768,5,3072,1728)) for k in range(3)])
atlas.save(root/'Dugong.2048/texture_01.png')
backdrops.save(root/'Dugong.2048/texture_02.png')
build(items,root/'Dugong.moc3',g,desk)
def save(name,o):(root/('Dugong.'+name+'.json')).write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding='utf8')
def old(name):return json.loads((Path('.')/('Dugong.'+name+'.json')).read_text('utf8'))
m=old('model3');ref=m['FileReferences'];ref['Textures'].append('Dugong.2048/texture_01.png')
ref['Textures'].append('Dugong.2048/texture_02.png')
d=old('cdi3')
d['Parameters'].append(dict(Id='ParamScene',GroupId='',Name='场景切换'))
for k,n in zip(['GestureL','GestureR','Cuddle','Seal','SealNod','SealTail','Pat','SealBlink','Wave','Desk'],['摊开手掌','举起食指','环抱手势','海豹出场','海豹点头','海豹摆尾','摸海豹','海豹闭眼','挥手问好','桌前坐姿']):
 d['Parameters'].append(dict(Id='Param'+k,GroupId='',Name=n))
for item in items:d['Drawables'].append(dict(Id='ArtMesh'+item['name'],Name=item['name']))
save('cdi3',d)
for key,title,v in [('present','摊手讲解',[1,0,0,0]),('point','举手强调',[0,1,0,0]),('hug','抱海豹',[1,1,1,1]),('show','海豹探头',[0,0,0,1])]:
 save(key+'.exp3',dict(Type='Live2D Expression',FadeInTime=.38,FadeOutTime=.38,Parameters=[dict(Id='Param'+k,Value=x,Blend='Overwrite') for k,x in zip(['GestureL','GestureR','Cuddle','Seal'],v)]))
 ref['Expressions'].append(dict(Name=title,File='Dugong.'+key+'.exp3.json'))
for n in ['Present','Point','Hug','Pat','SealIdle']:ref['Motions'][n]=[dict(File='Dugong.'+n.lower()+'.motion3.json')]
for j,title in enumerate(['夜景直播间','桥梁建设现场','海岸灯塔']):
 key='scene%d.exp3'%j
 save(key,dict(Type='Live2D Expression',FadeInTime=.18,FadeOutTime=.18,Parameters=[dict(Id='ParamScene',Value=j,Blend='Overwrite')]))
 ref['Expressions'].append(dict(Name=title,File='Dugong.'+key+'.json'))
# Preserve later presentation assets, including new motions and hotkeys.
existing=root/'Dugong.model3.json'
if existing.exists():
 old_model=json.loads(existing.read_text(encoding='utf-8-sig'))
 prior=old_model.get('FileReferences',{})
 ref['Motions'].update(prior.get('Motions',{}))
 files={e['File'] for e in ref['Expressions']}
 ref['Expressions'].extend(e for e in prior.get('Expressions',[]) if e['File'] not in files)
 for k,v in old_model.items():
  if k!='FileReferences':m[k]=v
save('model3',m)

