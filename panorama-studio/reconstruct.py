#!/usr/bin/env python3
"""Register five AI-generated detail references to an approved six-slide strip."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

W,H=1080,1920
def read(raw):
    return np.asarray(Image.open(io.BytesIO(raw)).convert('RGB'))
def gray(x):
    g=cv2.cvtColor(cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2GRAY)
    return cv2.GaussianBlur(g,(5,5),1)
def reconstruct(a,b):
    b=cv2.resize(b,(W,H),interpolation=cv2.INTER_LANCZOS4)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(0);dis.setVariationalRefinementIterations(8)
    f=cv2.resize(dis.calc(gray(a),gray(b),None),(W,H),interpolation=cv2.INTER_LINEAR)*2
    f=cv2.GaussianBlur(f,(0,0),3)
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    b=cv2.remap(b,X+f[:,:,0],Y+f[:,:,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    aa=a.astype(np.float32);bb=b.astype(np.float32)
    bb=np.clip(bb+.55*(cv2.GaussianBlur(aa,(0,0),24)-cv2.GaussianBlur(bb,(0,0),24)),0,255)
    t=np.clip((np.minimum(X,W-1-X)-6)/110,0,1);t=t*t*(3-2*t)
    result=np.clip(np.rint(aa+(bb-aa)*t[:,:,None]),0,255).astype(np.uint8)
    assert np.array_equal(result[:,:7],a[:,:7]) and np.array_equal(result[:,-7:],a[:,-7:])
    return result,{"mean_flow_pixels":float(np.linalg.norm(f,axis=2).mean()),"max_flow_pixels":float(np.linalg.norm(f,axis=2).max())}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved_zip");p.add_argument("references",nargs=5,help="AI detail reference images in exact slide order")
    p.add_argument("--output",default="reconstructed");args=p.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.approved_zip) as z:
        names=sorted(n for n in z.namelist() if n.lower().endswith(".png"))
        if len(names)!=6:raise ValueError("Expected six PNGs")
        base=[read(z.read(n)) for n in names]
    if any(x.shape!=(H,W,3) for x in base) or not np.array_equal(base[0],base[5]):
        raise ValueError("Invalid approved slide sequence")
    frames=[];stats=[]
    for a,ref in zip(base,args.references):
        b=np.asarray(Image.open(ref).convert("RGB"))
        frame,s=reconstruct(a,b);frames.append(frame);stats.append(s)
    if len({hashlib.sha256(a.tobytes()).digest() for a in frames})!=5:
        raise ValueError("Repeated directional slide")
    frames.append(frames[0])
    raws=[]
    for a in frames[:5]:
        b=io.BytesIO();Image.fromarray(a).save(b,format="PNG");raws.append(b.getvalue())
    raws.append(raws[0])
    with zipfile.ZipFile(out/"TikTok_360_reconstructed.zip","w",zipfile.ZIP_STORED) as z:
        for i,b in enumerate(raws,1):z.writestr(f"{i:02}.png",b)
    with zipfile.ZipFile(out/"TikTok_360_reconstructed.zip") as z:
        if z.testzip() is not None or z.read("01.png")!=z.read("06.png"):raise RuntimeError("Export failed")
    joined=np.concatenate([cv2.resize(a,(270,480),interpolation=cv2.INTER_AREA) for a in frames[:5]],axis=1)
    Image.fromarray(joined).save(out/"joined-preview.jpg",quality=95)
    (out/"report.json").write_text(json.dumps({"unique_slides":5,"total_slides":6,"dimensions":[W,H],"closing_byte_identical":True,"original_edge_columns_preserved":7,"registration":stats,"visual_review":"Required: generated interiors may alter local objects, and the original wrap seam remains."},indent=2))
if __name__=="__main__":main()
