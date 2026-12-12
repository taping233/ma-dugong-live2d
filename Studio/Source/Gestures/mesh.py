from pathlib import Path
import numpy as np,struct
import reader as r
def build(items,outpath,g,desk):
 a={i:getattr(r,n) for i,n in r.d.items()}
 c=r.COUNT_INFO.copy()
 groups={4:[*range(29,49),107],5:[*range(49,58),102,103,104,114,115,116],9:[68,69,70,141,142],10:[71],11:[72],12:[73,74],13:[75,76],14:[77],15:[78],16:[79],19:[86,87,88],23:[108,109,110],24:[111,112,113]}
 m={i:a[i][:c[j]].tolist() for j,s in groups.items() for i in s}
 def add(group,values):
  idx=int(c[group])
  for i in groups[group]:m[i].append(values.get(i,0))
  c[group]+=1;return idx
 def extend(group,i,data):
  idx=len(m[i]);m[i].extend(data);c[group]=len(m[i]);return idx
 bindings={}
 def binding(params):
  slots=[]
  for name,keys in params.items():
   keys=list(map(float,keys)); assert sorted(set(keys))==keys and 0 in keys and len(keys)>1
   if name not in bindings:
    assert name.encode() not in m[50] and len(name)<64
    start=extend(14,77,keys);slot=add(13,{75:start,76:len(keys)})
    add(5,{50:name.encode(),51:keys[-1],52:keys[0],53:int(name=="ParamDesk"),55:3,56:slot,57:1,103:start,104:len(keys)})
    bindings[name]=(slot,keys)
   slot,k=bindings[name];assert keys==k
   slots.append(slot)
  return add(12,{73:extend(11,72,slots),74:len(slots)}) if slots else 0
 def form(op,order,offset):
  row=add(23,{108:1,109:1,110:1});add(24,{})
  return add(9,{68:op,69:order,70:offset,141:row,142:row})
 for i,side in [(13,'L'),(12,'R')]:
  base=m[35][i]
  m[34][i]=binding({'ParamGesture'+side:g,'ParamDesk':desk})
  m[36][i]=len(g)*len(desk);m[107][i]=int(c[23]);m[35][i]=int(c[9])
  for d in desk:
   for v in g:form(float(v<=.036 and d<.5),m[69][base],m[70][base])
 root=r.WARP_KEYFORM_INDEX[4]
 lo=r.KEYFORM_POSITION_VALUES[root:root+2];hi=r.KEYFORM_POSITION_VALUES[root+388:root+390]
 order=140
 for item in items:
  order+=10
  name=item['name'];name=name if name.startswith('ArtMesh') else 'ArtMesh'+name
  assert name.encode() not in m[33] and len(name)<64
  uv=np.asarray(item['uv']).reshape(-1,2)
  idx=np.asarray(item['indices']).ravel()
  assert idx.max()<len(uv) and idx.min()>=0 and len(idx)%3==0
  params=item['params'];forms=item['forms']
  assert len(forms)==np.prod([len(k) for k in params.values()])
  mesh=add(4,{33:name.encode(),34:binding(params),35:int(c[9]),36:len(forms),37:1,38:1,39:6,40:item.get("parent",2),41:item.get("texture",1),42:4,43:len(uv),44:extend(15,78,uv.ravel()),45:extend(16,79,idx),46:len(idx),107:int(c[23])})
  add(19,{87:mesh})
  for op,xy in forms:
   xy=np.asarray(xy).reshape(-1,2)
   assert xy.shape==uv.shape
   points=(((xy-[768,870])/1536-lo)/(hi-lo)).ravel().tolist()
   if item.get('parent')==-1:points=((xy-[768,870])/1536).ravel().tolist()
   points.extend([0]*((-len(points))%16))
   form(op,item.get('order',order),extend(10,71,points))
 canvas=r.CANVAS.copy()
 canvas[1:5]=[1536,865,3072,1728]
 change={0:c.tobytes(),1:canvas.tobytes(),**{i:np.asarray(v,dtype=a[i].dtype).tobytes() for i,v in m.items()}}
 for i,value in [(82,c[4]),(83,c[4]),(84,max(order,302)),(85,3)]:
  data=a[i].copy();data[0]=value;change[i]=data.tobytes()
 buf=r.b[:1984]
 for i in range(152):
  struct.pack_into('<I',buf,64+i*4,len(buf))
  buf.extend(change.get(i,r.b[r.o[i]:r.o[i+1] if i<151 else len(r.b)]))
  if i not in [2,10,32,49]:buf.extend(bytes((-len(buf))%64))
 Path(outpath).write_bytes(buf)
