#!/usr/bin/env python3
"""Fixed-origin 360 panorama renderer, seam audit, swipe viewer and TikTok export."""
import argparse, base64, hashlib, io, json, math, zipfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps, ImageDraw

def seam(a):
    z=a.astype(np.float32)
    return float(np.abs(z[:,0]-z[:,-1]).mean())

def repair(a, fraction=.035):
    # Gradual symmetric color correction only near the wrap, not mirroring.
    x=a.astype(np.float32).copy()
    n=max(2,min(x.shape[1]//4,round(x.shape[1]*fraction)))
    delta=(x[:,0]-x[:,-1])/2
    for i in range(n):
        w=.5+.5*math.cos(math.pi*i/(n-1))
        x[:,i]-=w*delta
        x[:,-1-i]+=w*delta
    return np.clip(np.rint(x),0,255).astype(np.uint8)

def calibrate(source, scale):
    """Globally rescale spherical angular distances about the front direction.

    This is an optional artistic correction for generated panoramas, not 3D
    reconstruction. Scale 1 leaves the panorama unchanged. Larger values make
    front subjects smaller in angle and expand the opposite direction.
    """
    if scale == 1: return source
    h,w=source.shape[:2]
    lon,lat=np.meshgrid((np.arange(w,dtype=np.float32)+.5)/w*2*np.pi-np.pi,
                        np.pi/2-(np.arange(h,dtype=np.float32)+.5)/h*np.pi)
    x=np.cos(lat)*np.sin(lon); y=np.sin(lat); z=np.cos(lat)*np.cos(lon)
    theta=np.arctan2(np.hypot(x,y),z)
    corrected=2*np.arctan(scale*np.tan(theta/2))
    f=np.sin(corrected)/np.maximum(np.hypot(x,y),1e-8)
    X=x*f; Y=y*f; Z=np.cos(corrected)
    u=(np.arctan2(X,Z)/(2*np.pi)+.5)*w-.5
    v=(.5-np.arctan2(Y,np.hypot(X,Z))/np.pi)*h-.5
    return cv2.remap(source,(u%w).astype(np.float32),np.clip(v,0,h-1).astype(np.float32),
                     cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)

class Camera:
    def __init__(self, width, height, hfov, pitch):
        f=width/2/math.tan(math.radians(hfov/2))
        x,y=np.meshgrid((np.arange(width,dtype=np.float32)+.5-width/2)/f,
                        (height/2-np.arange(height,dtype=np.float32)-.5)/f)
        p=math.radians(pitch)
        yy=y*math.cos(p)+math.sin(p)
        z=math.cos(p)-y*math.sin(p)
        self.u=np.arctan2(x,z)/(2*np.pi)+.5
        self.v=.5-np.arctan2(yy,np.sqrt(x*x+z*z))/np.pi
    def render(self, source, yaw):
        h,w=source.shape[:2]
        mx=((self.u+(yaw%360)/360)*w-.5)%w
        my=np.clip(self.v*h-.5,0,h-1)
        return cv2.remap(source,mx.astype(np.float32),my.astype(np.float32),
                         cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)

def jpg(a, quality=94):
    b=io.BytesIO()
    Image.fromarray(a).save(b,format="JPEG",quality=quality,subsampling=0)
    return b.getvalue()

def viewer(frames, manifest):
    # Self-contained preview: no network, no libraries; touch or mouse drag.
    data=json.dumps(["data:image/jpeg;base64,"+base64.b64encode(x).decode() for x in frames])
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Panorama Studio • swipe preview</title><style>
*{box-sizing:border-box}body{margin:0;background:#101417;color:#f3f3f3;font:15px system-ui;text-align:center}main{max-width:560px;margin:auto;padding:12px}h1{font-size:20px;margin:6px}p{color:#aab5bd;margin:8px}#view{width:min(100%,45vh);aspect-ratio:9/16;object-fit:cover;border-radius:14px;touch-action:none;user-select:none;background:#222}button{padding:10px 20px;border:1px solid #52636c;border-radius:10px;background:#23313a;color:white;font:inherit}input{width:90%;accent-color:#7fdbca}#angle{font-variant-numeric:tabular-nums}</style><main><h1>Panorama Studio</h1><p>Swipe left to look right. Your position stays fixed.</p><img id="view" draggable="false" alt="Current panorama direction"><p id="angle" aria-live="polite"></p><input id="range" type="range" min="0" value="0" aria-label="Direction"><p><button id="prev">← Left</button> <button id="next">Right →</button></p><p>Full 360° • fixed camera • offline preview</p></main><script>
const frames=DATA,view=document.querySelector('#view'),range=document.querySelector('#range'),angle=document.querySelector('#angle');let i=0,last=null,acc=0;
range.max=frames.length-1;function show(n){i=Math.max(0,Math.min(frames.length-1,n));view.src=frames[i];range.value=i;angle.textContent=(i*360/(frames.length-1)).toFixed(1)+'° · '+(i+1)+' / '+frames.length;}
view.addEventListener('pointerdown',e=>{last=e.clientX;acc=0;view.setPointerCapture(e.pointerId)});view.addEventListener('pointermove',e=>{if(last===null)return;acc+=last-e.clientX;last=e.clientX;while(Math.abs(acc)>=22){let d=Math.sign(acc);show(i+d);acc-=d*22}});for(const n of ['pointerup','pointercancel','lostpointercapture'])view.addEventListener(n,()=>last=null);range.oninput=()=>show(+range.value);document.querySelector('#prev').onclick=()=>show(i-1);document.querySelector('#next').onclick=()=>show(i+1);document.addEventListener('keydown',e=>{if(e.key==='ArrowRight')show(i+1);if(e.key==='ArrowLeft')show(i-1)});show(0);
</script></html>""".replace("DATA",data)

def run(args):
    if not 4<=args.frames<=34 or not 20<=args.hfov<=125 or not -45<=args.pitch<=45 or not 1<=args.source_zoom<=2.5:
        raise ValueError("unique directions 4–34, horizontal FOV 20–125, pitch ±45, source zoom 1–2.5 required")
    source=np.asarray(ImageOps.exif_transpose(Image.open(args.input)).convert("RGB"))
    h,w=source.shape[:2]
    if abs(w/h-2)>.02: raise ValueError("Source must be 2:1 equirectangular, not a collage or normal photograph.")
    out=Path(args.output); out.mkdir(parents=True,exist_ok=True)
    before=seam(source)
    fixed=repair(source) if args.repair else source
    fixed=calibrate(fixed,args.source_zoom)
    if args.repair: fixed=repair(fixed)
    after=seam(fixed)
    Image.fromarray(fixed).save(out/"panorama.png")
    cam=Camera(1080,1920,args.hfov,args.pitch)
    small=Camera(360,640,args.hfov,args.pitch)
    start=args.yaw
    loop=bool(np.array_equal(cam.render(fixed,start),cam.render(fixed,start+360)))
    frames=[]; previews=[]; manifest=[]
    for i in range(args.frames):
        angle=360*i/args.frames
        frame=cam.render(fixed,start+angle)
        name=f"{i+1:02d}_{angle:06.2f}deg.jpg"
        raw=jpg(frame)
        frames.append((name,raw)); previews.append(jpg(small.render(fixed,start+angle),85))
        manifest.append({"file":name,"relative_yaw_deg":angle,"absolute_yaw_deg":(start+angle)%360,"sha256":hashlib.sha256(raw).hexdigest()})
    step=360/args.frames
    if args.hfov <= step:
        raise ValueError("Adjacent views must overlap; increase view count or horizontal FOV.")
    unique_hashes={m["sha256"] for m in manifest}
    if len(unique_hashes)!=args.frames:
        raise ValueError("Duplicate directional slides detected; export rejected.")
    # The closing image is intentionally a byte-identical copy of slide one.
    name=f"{args.frames+1:02d}_360.00deg.jpg"
    frames.append((name,frames[0][1]))
    previews.append(previews[0])
    manifest.append({**manifest[0],"file":name,"relative_yaw_deg":360.0})
    report={"source_size":[w,h],"output_size":[1080,1920],"frames":len(frames),"unique_views":args.frames,"swipes":args.frames,"closing_matches_first":True,"all_directional_views_unique":True,
            "step_deg":step,"horizontal_fov_deg":args.hfov,"pitch_deg":args.pitch,"start_yaw_deg":start,
            "fixed_camera":True,"source_zoom":args.source_zoom,"loop_pixel_exact":loop,"seam_mae_before":before,"seam_mae_after":after,
            "angular_overlap_deg":args.hfov-step,"source_angular_samples_per_degree":w/360,
            "quality_gate":{"wrap_math":loop,"edge_color_continuity":after<=2,"angular_overlap":args.hfov>step,
                            "source_resolution_8k":w>=7680,"visual_review":"REQUIRED: seam structure, subject framing, geometry, and generated details are not certified by pixel checks."},
            "manifest":manifest}
    (out/"report.json").write_text(json.dumps(report,indent=2))
    (out/"preview.html").write_text(viewer(previews,manifest))
    with zipfile.ZipFile(out/"tiktok-frames.zip","w",zipfile.ZIP_STORED) as z:
        for name,raw in frames:z.writestr(name,raw)
        z.write(out/"report.json","report.json")
    cols=min(6,len(frames)); rows=math.ceil(len(frames)/cols)
    sheet=Image.new("RGB",(cols*180,rows*344),"#13191d")
    d=ImageDraw.Draw(sheet)
    for i,(name,raw) in enumerate(frames):
        im=Image.open(io.BytesIO(raw)); im.thumbnail((180,320))
        x=i%cols*180;y=i//cols*344
        sheet.paste(im,(x,y));d.text((x+7,y+323),f"{i+1:02d}  {i*step:.1f}°",fill="white")
    sheet.save(out/"contact-sheet.jpg",quality=90)
    print(json.dumps({k:v for k,v in report.items() if k!="manifest"},indent=2))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input");p.add_argument("--output",default="output")
    p.add_argument("--frames",type=int,default=5,help="Unique directions; one matching closing slide is appended.");p.add_argument("--hfov",type=float,default=90)
    p.add_argument("--pitch",type=float,default=-10);p.add_argument("--yaw",type=float,default=0)
    p.add_argument("--source-zoom",type=float,default=1.0,help="Optional global angular calibration, not 3D reconstruction.")
    p.add_argument("--repair",action="store_true",help="Apply mild wrap-edge color correction; review the seam visually.")
    run(p.parse_args())
