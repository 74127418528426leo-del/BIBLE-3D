from PIL import Image
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
p=Path('work_moses_4k')
W,H=1080,1920
def img(n):
 return np.asarray(Image.open(p/'base'/n).convert('RGB').resize((5*W,H),Image.Resampling.LANCZOS),dtype=np.float32)/255
front=img('front_photo.png');rear=img('rear_photo.png')
F=[front[:,i*W:(i+1)*W].copy() for i in range(5)]
R=[rear[:,i*W:(i+1)*W].copy() for i in range(5)]
def smoothstep(v):
 v=np.clip(v,0,1);return v*v*(3-2*v)
def resize(a,shape):
 return ndi.zoom(a,(shape[0]/a.shape[0],shape[1]/a.shape[1]),order=1,mode='nearest',prefilter=False)
def gray(a):return .2126*a[:,:,0]+.7152*a[:,:,1]+.0722*a[:,:,2]
def norm(g):
 g=ndi.gaussian_filter(g,.7); m=ndi.gaussian_filter(g,5);return (g-m)/np.sqrt(ndi.gaussian_filter((g-m)**2,5)+.01)
def get_flow(a,b):
 aa,bb=gray(a),gray(b);dy=dx=None
 for div in [32,16,8,4]:
  sh=(H//div,W//div)
  g=norm(resize(ndi.gaussian_filter(aa,max(1,div/3)),sh))
  q=norm(resize(ndi.gaussian_filter(bb,max(1,div/3)),sh))
  yy,xx=np.mgrid[:sh[0],:sh[1]].astype(np.float32)
  if dy is None:dy=np.zeros(sh,np.float32);dx=dy.copy()
  else:dy=resize(dy,sh)*2;dx=resize(dx,sh)*2
  limit=max(2.,68/div)
  qy,qx=np.gradient(q)
  for _ in range(12):
   c=[yy+dy,xx+dx]
   v=ndi.map_coordinates(q,c,order=1,mode='nearest',prefilter=False)
   iy=ndi.map_coordinates(qy,c,order=1,mode='nearest',prefilter=False)
   ix=ndi.map_coordinates(qx,c,order=1,mode='nearest',prefilter=False)
   e=np.clip(g-v,-.8,.8);S=lambda t:ndi.gaussian_filter(t,2.8)
   A=S(ix*ix)+.003;C=S(iy*iy)+.003;B=S(ix*iy);D=S(ix*e);E=S(iy*e);det=np.maximum(A*C-B*B,1e-6)
   dx=np.clip(ndi.gaussian_filter(dx+.75*np.clip((D*C-E*B)/det,-1.1,1.1),1.1),-limit,limit)
   dy=np.clip(ndi.gaussian_filter(dy+.75*np.clip((E*A-D*B)/det,-1.1,1.1),1.1),-limit,limit)
 return resize(dy,(H,W))*4,resize(dx,(H,W))*4
def warp(a,dy,dx):
 yy,xx=np.mgrid[:H,:W].astype(np.float32)
 return np.stack([ndi.map_coordinates(a[:,:,i],[yy+dy,xx+dx],order=1,mode='reflect',prefilter=False) for i in range(3)],2)
def merge(a,b,start,end,label):
 # Both inputs depict precisely the same 45-degree yaw sector.
 # Morph smoothly only in unoccupied overlap, and preserve original pixels at BOTH edges.
 w=smoothstep((np.arange(W)/W-start)/(end-start))
 fdy,fdx=get_flow(a,b)
 # B sampled from A coordinates, attenuate to zero at the far edge.
 wa=warp(a,-fdy*w[None,:],-fdx*w[None,:])
 wb=warp(b,fdy*(1-w[None,:]),fdx*(1-w[None,:]))
 # Match coarse luminance gently only inside feathering.
 coarse=ndi.gaussian_filter(wa-wb,(14,14,0))
 mix=(w*(1-w)*4)[None,:,None]
 wa=np.clip(wa-.25*coarse*mix,0,1);wb=np.clip(wb+.25*coarse*mix,0,1)
 out=wa*(1-w[None,:,None])+wb*w[None,:,None]
 out[:,:max(1,int(start*W))]=a[:,:max(1,int(start*W))]
 out[:,int(end*W)+1:]=b[:,int(end*W)+1:]
 print(label,'mean overlap correspondence shift',float(np.hypot(fdx,fdy).mean()))
 return out
# At yaw 90 take the front photo's close traveler and taper into rear on the unoccupied right.
# At yaw 270 take the rear's landscape, then front's basket carrier.
right=merge(F[4],R[0],.69,.96,'90 degrees')
left=merge(R[4],F[0],.03,.30,'270 degrees')
tiles=[F[2],F[3],right,R[1],R[2],R[3],left,F[1]]
strip=np.concatenate(tiles,axis=1)
base=p/'base'
def save(a,f):Image.fromarray(np.clip(np.rint(a*255),0,255).astype(np.uint8)).save(f,compress_level=3)
save(strip,base/'continuous_360_base.png')
for i,t in enumerate(tiles,1):save(t,base/f'{i:02}.png')
sheet=Image.new('RGB',(8*225,400))
for i,t in enumerate(tiles):sheet.paste(Image.fromarray(np.clip(t*255,0,255).astype(np.uint8)).resize((225,400),Image.Resampling.LANCZOS),(i*225,0))
sheet.save(base/'eight_directions_preview.jpg',quality=94)
# compact four-by-two comparison to inspect every full-sized composition
sheet=Image.new('RGB',(4*270,2*480))
for i,t in enumerate(tiles):sheet.paste(Image.fromarray(np.clip(t*255,0,255).astype(np.uint8)).resize((270,480),Image.Resampling.LANCZOS),((i%4)*270,(i//4)*480))
sheet.save(base/'eight_directions_sheet.jpg',quality=95,subsampling=0)
