"""Restore AI-generated detail against one geometry-locked cyclic panorama.
All final files are exact non-overlapping 45-degree parts of the registered strip.
"""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
import json,os,time,sys
P=Path('work_moses_4k'); W,H=1080,1920; FW,FH=2160,3840
def resize_float(a,shape,order=1):
    f=(shape[0]/a.shape[0],shape[1]/a.shape[1])+( (1,) if a.ndim==3 else () )
    return ndi.zoom(a,f,order=order,mode='nearest',prefilter=False)
def gray(x):return .2126*x[:,:,0]+.7152*x[:,:,1]+.0722*x[:,:,2]
def norm_gray(g):
 g=ndi.gaussian_filter(g,.65);mean=ndi.gaussian_filter(g,5)
 return (g-mean)/np.sqrt(np.maximum(ndi.gaussian_filter((g-mean)**2,5),0)+.007)
def flow(a,b):
 aa=gray(a);bb=gray(b);dy=dx=None
 for div in [32,16,8,4]:
    shape=(H//div,W//div)
    g=norm_gray(resize_float(ndi.gaussian_filter(aa,max(.8,div/3)),shape))
    q=norm_gray(resize_float(ndi.gaussian_filter(bb,max(.8,div/3)),shape))
    yy,xx=np.mgrid[:shape[0],:shape[1]].astype(np.float32)
    if dy is None:dy=np.zeros(shape,np.float32);dx=dy.copy()
    else:dy=resize_float(dy,shape)*2;dx=resize_float(dx,shape)*2
    limit=max(1.,32/div)
    qy,qx=np.gradient(q)
    for _ in range(9):
        coords=[yy+dy,xx+dx]
        v=ndi.map_coordinates(q,coords,order=1,mode='nearest',prefilter=False)
        iy=ndi.map_coordinates(qy,coords,order=1,mode='nearest',prefilter=False)
        ix=ndi.map_coordinates(qx,coords,order=1,mode='nearest',prefilter=False)
        e=np.clip(g-v,-.7,.7);smooth=lambda t:ndi.gaussian_filter(t,2.5)
        A=smooth(ix*ix)+.003;C=smooth(iy*iy)+.003;B=smooth(ix*iy)
        D=smooth(ix*e);E=smooth(iy*e);det=np.maximum(A*C-B*B,1e-7)
        ddx=np.clip((D*C-E*B)/det,-.90,.90);ddy=np.clip((E*A-D*B)/det,-.90,.90)
        dx=np.clip(ndi.gaussian_filter(dx+.75*ddx,.95),-limit,limit)
        dy=np.clip(ndi.gaussian_filter(dy+.75*ddy,.95),-limit,limit)
 # Optical flow is used ONLY for gentle registration, never texture deformation.
 # Smooth the dense correspondence and cap its Jacobian; otherwise folds in cloth
 # and foamy water can be stretched into artificial swirls by local matching.
 fy=ndi.gaussian_filter(resize_float(dy,(H,W))*4,9.0)
 fx=ndi.gaussian_filter(resize_float(dx,(H,W))*4,9.0)
 mag=np.hypot(fy,fx)
 fac=np.minimum(1.,16./np.maximum(mag,1e-6))
 fy*=fac;fx*=fac
 dyy,dyx=np.gradient(fy);dxy,dxx=np.gradient(fx)
 g=float(np.sqrt(dyy*dyy+dyx*dyx+dxy*dxy+dxx*dxx).max())
 k=min(1.,.16/max(g,1e-6))
 return fy*k,fx*k
def sample_native(native,fy,fx,oh,ow):
 # Exactly one resampling of the native-detail photo at the specified camera geometry.
 nh,nw=native.shape[:2]
 yy,xx=np.mgrid[:oh,:ow].astype(np.float32)
 sy=(yy+fy+.5)*(nh/oh)-.5;sx=(xx+fx+.5)*(nw/ow)-.5
 return np.stack([ndi.map_coordinates(native[:,:,i],[sy,sx],order=3,mode='reflect',prefilter=True) for i in range(3)],2).astype(np.float32)
def smoothstep(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def prep():
 base=np.array(Image.open(P/'base/continuous_360_base.png').convert('RGB'))
 assert base.shape==(H,W*8,3)
 # Wrap-aware single resize prevents independent per-tile scaling from making edge discontinuities.
 pad=10
 ext=np.concatenate((base[:,-pad:],base,base[:,:pad]),axis=1)
 out=np.array(Image.fromarray(ext).resize((FW*8+pad*4,FH),Image.Resampling.LANCZOS))[:,pad*2:-pad*2]
 assert out.shape==(FH,FW*8,3)
 np.save(P/'base/base_uhd.npy',out)
 print('Prepared exact 17,280 x 3,840 cyclic base.')
def process(n):
 t=time.time()
 n=int(n);name=f'{n:02}'
 a=np.asarray(Image.open(P/'base'/f'{name}.png').convert('RGB'),np.float32)/255
 im=Image.open(P/'refs'/f'{name}.png').convert('RGB');native=np.asarray(im,np.float32)/255
 b=np.asarray(im.resize((W,H),Image.Resampling.LANCZOS),np.float32)/255
 fy,fx=flow(a,b)
 low_warp=sample_native(native,fy,fx,H,W)
 low_warp=np.clip(low_warp,0,1)
 correction=ndi.gaussian_filter(a-low_warp,(13,13,0))
 low_correct=np.clip(low_warp+.70*correction,0,1)
 err=ndi.gaussian_filter(np.mean(np.abs(ndi.gaussian_filter(a,(3,3,0))-ndi.gaussian_filter(low_correct,(3,3,0))),axis=2),7)
 confidence=np.clip(1-(err-.017)/.145,.48,1).astype(np.float32)
 # Obtain exact UHD base from globally-resampled continuous strip (not isolated frame).
 base=np.load(P/'base/base_uhd.npy',mmap_mode='r')
 a4=np.asarray(base[:,(n-1)*FW:n*FW],np.float32)/255
 fy4=resize_float(fy,(FH,FW))*2;fx4=resize_float(fx,(FH,FW))*2
 b4=sample_native(native,fy4,fx4,FH,FW)
 del fy4,fx4
 b4+=.70*resize_float(correction,(FH,FW));np.clip(b4,0,1,out=b4)
 # Transfer native high-frequency information even in low-confidence patches; larger
 # geometric changes are suppressed. Use actual synthesized texture, not random noise.
 hf4=b4-ndi.gaussian_filter(b4,(4.2,4.2,0),mode='reflect')
 hf4-=a4-ndi.gaussian_filter(a4,(4.2,4.2,0),mode='reflect')
 hf4+=a4;np.clip(hf4,0,1,out=hf4)
 conf4=resize_float(confidence,(FH,FW))
 hf4+=(b4-hf4)*conf4[:,:,None]
 del b4,conf4
 # All edge columns stay locked to the exact same original continuous master.
 x=np.arange(FW);edge=smoothstep((np.minimum(x,FW-1-x)-26)/220).astype(np.float32)
 a4+=(hf4-a4)*edge[None,:,None]
 out=np.clip(np.rint(a4*255),0,255).astype(np.uint8)
 assert np.array_equal(out[:,:27],base[:,(n-1)*FW:(n-1)*FW+27])
 assert np.array_equal(out[:,-27:],base[:,n*FW-27:n*FW])
 Image.fromarray(out).save(P/'final'/f'{name}.png',compress_level=3)
 stats={'source_native':list(im.size),'final_dimensions':[FW,FH],'mean_flow_px_at_1080':float(np.hypot(fx,fy).mean()),'max_flow_px_at_1080':float(np.hypot(fx,fy).max()),'mean_lowpass_difference':float(err.mean()),'locked_columns_each_side':27,'seconds':time.time()-t}
 (P/'final'/f'{name}-report.json').write_text(json.dumps(stats,indent=2));print(name,json.dumps(stats),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='prepare':prep()
 else:process(sys.argv[1])
