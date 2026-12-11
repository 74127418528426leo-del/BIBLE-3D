from pathlib import Path
import json,sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import restore_4k as r
P=Path('work_moses_4k')
patches=json.loads((P/'refs/patches.json').read_text())
for n,box in patches.items():
    x0,y0,x1,y1=box;pw=x1-x0;ph=y1-y0
    im=Image.open(P/'final'/f'{n}.png').convert('RGB')
    out=np.array(im);a=out[y0:y1,x0:x1].astype(np.float32)/255
    ref=Image.open(P/'refs'/f'patch_{n}_detail.png').convert('RGB')
    b=np.array(ref,np.float32)/255
    # Alignment at a moderate resolution, direct native-detail resampling into the 4K crop.
    r.W=max(128,round(pw/2/32)*32);r.H=max(128,round(ph/2/32)*32)
    aw=np.array(Image.fromarray(np.rint(a*255).astype(np.uint8)).resize((r.W,r.H),Image.Resampling.LANCZOS),np.float32)/255
    bw=np.array(ref.resize((r.W,r.H),Image.Resampling.LANCZOS),np.float32)/255
    fy,fx=r.flow(aw,bw)
    fyh=r.resize_float(fy,(ph,pw))*ph/r.H;fxh=r.resize_float(fx,(ph,pw))*pw/r.W
    b=r.sample_native(b,fyh,fxh,ph,pw);np.clip(b,0,1,out=b)
    # Strong original tonal/structural lock: transfer local texture, not a new person.
    correction=ndi.gaussian_filter(a-b,(20,20,0));bc=np.clip(b+.88*correction,0,1)
    err=ndi.gaussian_filter(np.mean(np.abs(ndi.gaussian_filter(a,(4,4,0))-ndi.gaussian_filter(bc,(4,4,0))),axis=2),8)
    confidence=np.clip(1-(err-.012)/.12,.25,1)
    detail_a=a-ndi.gaussian_filter(a,(2.2,2.2,0));detail_b=bc-ndi.gaussian_filter(bc,(2.2,2.2,0))
    proposal=np.clip(a+.88*(detail_b-detail_a),0,1)
    proposal+=(bc-proposal)*(.42*confidence[:,:,None])
    yy,xx=np.mgrid[:ph,:pw]
    dist=np.minimum(np.minimum(xx,pw-1-xx),np.minimum(yy,ph-1-yy))
    edge=r.smoothstep((dist-32)/145).astype(np.float32)
    fixed=np.clip(a+(proposal-a)*edge[:,:,None],0,1)
    out[y0:y1,x0:x1]=np.clip(np.rint(fixed*255),0,255).astype(np.uint8)
    # Preserve the locked edges even if the crop begins at the edge of the full image.
    base=np.load(P/'base/base_uhd.npy',mmap_mode='r');idx=int(n)-1
    assert np.array_equal(out[:,:27],base[:,idx*2160:idx*2160+27])
    assert np.array_equal(out[:,-27:],base[:,(idx+1)*2160-27:(idx+1)*2160])
    # Non-destructive candidate file; final replacement only in the private working area.
    dst=P/'final'/f'{n}_refined.png'
    Image.fromarray(out).save(dst,compress_level=3)
    Image.fromarray(out[y0:y1,x0:x1]).save(P/'refs'/f'patch_{n}_applied.png',compress_level=3)
    report={'native_patch_size':list(ref.size),'target_region':[pw,ph],'mean_flow_px':float(np.hypot(fxh,fyh).mean()),'mean_lowpass_difference':float(err.mean()),'all_edges_locked':True}
    (P/'refs'/f'patch_{n}_report.json').write_text(json.dumps(report,indent=2))
    print(n,report,flush=True)
