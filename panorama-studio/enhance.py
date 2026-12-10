#!/usr/bin/env python3
"""Enhance a verified 5+1 manual-swipe panorama as one continuous strip."""
import argparse, hashlib, io, json, zipfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

def digest(a):
    return hashlib.sha256(a.tobytes()).hexdigest()

def blur_wrap(a, sigma):
    pad=int(np.ceil(sigma*4))
    b=np.pad(a,((0,0),(pad,pad)),mode='wrap')
    return cv2.GaussianBlur(b,(0,0),sigmaX=sigma,sigmaY=sigma)[:,pad:-pad]

def enhance(strip,strength=1.):
    lab=cv2.cvtColor(strip.astype(np.float32)/255,cv2.COLOR_RGB2LAB)
    l=lab[:,:,0].copy()
    a,b=lab[:,:,1],lab[:,:,2]
    chroma=np.hypot(a,b)
    gain=1+strength*.16*np.clip(1-chroma/110,0,1)
    a*=gain; b*=gain
    tone=l+strength*(2.4*np.sin(np.pi*l/100)-1.25*np.sin(2*np.pi*l/100))
    detail=tone-blur_wrap(tone,1.2)
    micro=tone-blur_wrap(tone,4.2)
    lab[:,:,0]=np.clip(tone+strength*(.70*np.clip(detail,-5,5)+.16*np.clip(micro,-8,8)),0,100)
    graded=np.clip(cv2.cvtColor(lab,cv2.COLOR_LAB2RGB),0,1)*255
    # Taper the enhancement at the existing wrap seam, preserving source geometry.
    n=48
    w=.5-.5*np.cos(np.linspace(0,np.pi,n,dtype=np.float32))
    graded[:,:n]=strip[:,:n]+(graded[:,:n]-strip[:,:n])*w[None,:,None]
    graded[:,-n:]=strip[:,-n:]+(graded[:,-n:]-strip[:,-n:])*w[None,::-1,None]
    return np.rint(graded).astype(np.uint8)

def edge_stats(a,w):
    x=a.astype(np.int16)
    return [round(float(np.abs(x[:,i]-x[:,i-1]).mean()),3) for i in range(0,a.shape[1],w)]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source_zip');p.add_argument('--output',default='panorama-hd');p.add_argument('--strength',type=float,default=1.)
    args=p.parse_args();out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    if not 0<=args.strength<=1.5:raise ValueError('Strength must be 0–1.5')
    with zipfile.ZipFile(args.source_zip) as z:
        names=sorted(n for n in z.namelist() if n.lower().endswith('.png'))
        if len(names)!=6:raise ValueError('Six PNG slides required')
        imgs=[np.asarray(Image.open(io.BytesIO(z.read(n))).convert('RGB')) for n in names]
    if any(a.shape!=(1920,1080,3) for a in imgs):raise ValueError('All slides must be 1080×1920 RGB')
    if len({digest(a) for a in imgs[:5]})!=5 or not np.array_equal(imgs[0],imgs[-1]):raise ValueError('Input uniqueness or closing slide failed')
    original=np.concatenate(imgs[:5],axis=1)
    result=enhance(original,args.strength)
    slices=[result[:,i*1080:(i+1)*1080].copy() for i in range(5)]
    slices.append(slices[0].copy())
    if len({digest(a) for a in slices[:5]})!=5 or not np.array_equal(slices[0],slices[-1]):raise RuntimeError('Output uniqueness failed')
    if not np.array_equal(np.concatenate(slices[:5],axis=1),result):raise RuntimeError('Output reconstruction failed')
    manifest=[]
    with zipfile.ZipFile(out/'TikTok_360_HD.zip','w',zipfile.ZIP_STORED) as z:
        for i,a in enumerate(slices):
            name=f'{i+1:02d}.png'; b=io.BytesIO();Image.fromarray(a).save(b,format='PNG',compress_level=4); raw=b.getvalue()
            z.writestr(name,raw);manifest.append({'file':name,'sha256':hashlib.sha256(raw).hexdigest()})
    if manifest[0]['sha256']!=manifest[-1]['sha256']:raise RuntimeError('Closing PNG differs')
    with zipfile.ZipFile(out/'TikTok_360_HD.zip') as z:
        if z.testzip() is not None:raise RuntimeError('ZIP CRC failure')
        if any(hashlib.sha256(z.read(m['file'])).hexdigest()!=m['sha256'] for m in manifest):raise RuntimeError('ZIP hash failure')
    report={'slides':6,'unique_slides':5,'swipes':5,'dimensions':[1080,1920],'strength':args.strength,'geometry':'unchanged; no generation, warping, resizing or overlap of full-resolution slides','exact_reconstruction':True,'closing_byte_identical':True,'boundary_mean_absolute_rgb_difference_before':edge_stats(original,1080),'boundary_mean_absolute_rgb_difference_after':edge_stats(result,1080),'boundary_order':'wrap,1→2,2→3,3→4,4→5','native_detail':'source-limited; sharpening and color grading do not invent detail','manifest':manifest}
    (out/'report.json').write_text(json.dumps(report,indent=2))
    Image.fromarray(result).resize((2700,960),Image.Resampling.LANCZOS).save(out/'panorama.jpg',quality=96,subsampling=0)
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
