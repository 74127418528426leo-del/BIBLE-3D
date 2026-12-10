#!/usr/bin/env python3
"""Five unique cylindrical views and one exact closing slide, with shared pixels."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

def render(source, pitch=-8, yaw=0):
    h,w=source.shape[:2]
    if abs(w/h-2)>.02: raise ValueError("Expected a 2:1 panorama")
    width,height,step,n=1080,1920,864,5
    full=n*step; f=full/(2*np.pi)
    lat=np.arctan(np.tan(np.deg2rad(pitch))+(height/2-(np.arange(height)+.5))/f)
    lon=(np.arange(full)+.5-width/2)*360/full+yaw
    u=((lon/360+.5)*w-.5)%w
    v=np.clip((.5-lat/np.pi)*h-.5,0,h-1)
    mx,my=np.meshgrid(u.astype("float32"),v.astype("float32"))
    whole=cv2.remap(source,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    ext=np.concatenate((whole,whole[:,:width-step]),axis=1)
    frames=[ext[:,i*step:i*step+width].copy() for i in range(n)]
    frames.append(frames[0].copy())
    return whole,frames

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source");p.add_argument("--output",default="output-continuous")
    p.add_argument("--pitch",type=float,default=-8);p.add_argument("--yaw",type=float,default=0)
    args=p.parse_args()
    if not -45<=args.pitch<=45: raise ValueError("Pitch must be within 45 degrees")
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    source=np.asarray(Image.open(args.source).convert("RGB"))
    whole,frames=render(source,args.pitch,args.yaw)
    checks=[bool(np.array_equal(a[:,864:],b[:,:216])) for a,b in zip(frames,frames[1:])]
    hashes=[hashlib.sha256(a.tobytes()).hexdigest() for a in frames]
    if not all(checks) or len(set(hashes[:-1]))!=5 or hashes[0]!=hashes[-1]:
        raise RuntimeError("Continuity or uniqueness gate failed")
    manifest=[]
    with zipfile.ZipFile(out/"tiktok-slides.zip","w",zipfile.ZIP_STORED) as z:
        for i,frame in enumerate(frames):
            name=f"{i+1:02d}_{i*72:03d}deg.png"
            b=io.BytesIO();Image.fromarray(frame).save(b,format="PNG");raw=b.getvalue()
            z.writestr(name,raw);manifest.append({"file":name,"sha256":hashlib.sha256(raw).hexdigest()})
    report={"projection":"single cylindrical strip","source_size":list(source.shape[:2][::-1]),
            "output_size":[1080,1920],"unique_slides":5,"total_slides":6,"swipes":5,
            "yaw_step_deg":72,"horizontal_span_deg":90,"shared_columns":216,
            "pixel_exact_adjacent_overlaps":checks,"closing_exact":hashes[0]==hashes[-1],
            "manifest":manifest,"visual_review":"Required: source seam, framing, and native resolution."}
    (out/"report.json").write_text(json.dumps(report,indent=2))
    sheet=Image.new("RGB",(1080,320))
    for i,frame in enumerate(frames):
        sheet.paste(Image.fromarray(frame).resize((180,320),Image.Resampling.LANCZOS),(i*180,0))
    sheet.save(out/"contact-sheet.jpg",quality=94)
    Image.fromarray(whole).save(out/"continuous-strip.png")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
