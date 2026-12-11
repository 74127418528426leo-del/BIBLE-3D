#!/usr/bin/env python3
"""Verify and optionally package a non-overlapping TikTok 360-style panorama.
Numeric integrity checks supplement, not replace, full-size visual review.
"""
from pathlib import Path
from PIL import Image
import argparse, hashlib, json, re, zipfile
import numpy as np

def sha_file(p):
    with open(p,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def verify(folder, unique=8, width=2160, height=3840, master=None, lock_cols=27):
    folder=Path(folder)
    names=[f'{i:02}.png' for i in range(1,unique+2)]
    actual={p.name for p in folder.iterdir() if p.is_file() and re.fullmatch(r'\d{2}\.png',p.name)}
    if actual != set(names):
        raise ValueError(f'Unexpected/missing numbered slides: actual {sorted(actual)}, expected {names}')
    master_array=None
    if master:
        master=Path(master)
        master_array=np.load(master,mmap_mode='r') if master.suffix=='.npy' else np.asarray(Image.open(master).convert('RGB'))
        if master_array.shape!=(height,unique*width,3):raise ValueError('Incorrect master shape')
    files=[];first_cols=[];last_cols=[]
    for i,name in enumerate(names):
        p=folder/name
        with Image.open(p) as im:im.verify()
        with Image.open(p) as im:
            if im.format!='PNG' or im.mode!='RGB' or im.size!=(width,height):
                raise ValueError(f'{name}: expected RGB PNG {width}x{height}, got {im.format} {im.mode} {im.size}')
            a=np.asarray(im)
            if i<unique:
                first_cols.append(a[:,0].copy());last_cols.append(a[:,-1].copy())
                if master_array is not None:
                    s=master_array[:,i*width:(i+1)*width]
                    if not np.array_equal(a[:,:lock_cols],s[:,:lock_cols]) or not np.array_equal(a[:,-lock_cols:],s[:,-lock_cols:]):
                        raise ValueError(f'{name}: edge lock mismatch')
            files.append({'file':name,'bytes':p.stat().st_size,'sha256':sha_file(p),'pixel_sha256':hashlib.sha256(a.tobytes()).hexdigest()})
    if len({x['sha256'] for x in files[:-1]})!=unique or len({x['pixel_sha256'] for x in files[:-1]})!=unique:
        raise ValueError('Duplicate unique-direction slide (bytes or pixels)')
    if files[0]['sha256']!=files[-1]['sha256'] or (folder/names[0]).read_bytes()!=(folder/names[-1]).read_bytes():
        raise ValueError('Closing PNG not byte-identical to 01')
    joins=[round(float(np.abs(last_cols[i].astype(np.int16)-first_cols[(i+1)%unique].astype(np.int16)).mean()),4) for i in range(unique)]
    return {'format':'TikTok manual-swipe artistic panorama','slides':unique+1,'unique':unique,'dimensions':[width,height],
            'intended_yaw_step_deg':360/unique,'closing_byte_identical':True,'unique_pixel_hashes':True,
            'edge_lock_verified':master_array is not None,'lock_columns_each_side':lock_cols if master_array is not None else None,
            'join_mean_absolute_RGB_difference':joins,'files':files,
            'visual_review_required':'Inspect all joins, true rear/side directions, anatomy and detail; this audit does not prove spherical geometry, perceptual uniqueness or native 4K.'}

def package(folder, report, dest):
    folder=Path(folder);dest=Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():raise FileExistsError(f'Refusing to overwrite {dest}')
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_STORED) as z:
        for f in report['files']:z.write(folder/f['file'],f['file'])
    with zipfile.ZipFile(dest) as z:
        if z.testzip() is not None:raise ValueError('ZIP CRC failure')
        if z.namelist()!=[x['file'] for x in report['files']]:raise ValueError('ZIP order mismatch')
        for f in report['files']:
            with z.open(f['file']) as src:
                if hashlib.file_digest(src,'sha256').hexdigest()!=f['sha256']:
                    raise ValueError('ZIP member hash mismatch')
    report['zip']={'file':dest.name,'bytes':dest.stat().st_size,'sha256':sha_file(dest),'crc_verified':True}

def preview(folder,report,dest):
    folder=Path(folder);dest=Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():raise FileExistsError(f'Refusing to overwrite {dest}')
    w=240;h=round(w*report['dimensions'][1]/report['dimensions'][0])
    sheet=Image.new('RGB',(w*len(report['files']),h))
    for i,f in enumerate(report['files']):
        with Image.open(folder/f['file']) as im:
            sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(i*w,0))
    sheet.save(dest,quality=96,subsampling=0)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('folder',type=Path)
    p.add_argument('--unique',type=int,default=8);p.add_argument('--width',type=int,default=2160);p.add_argument('--height',type=int,default=3840)
    p.add_argument('--master',type=Path);p.add_argument('--lock-cols',type=int,default=27)
    p.add_argument('--zip',type=Path);p.add_argument('--preview',type=Path);p.add_argument('--report',type=Path)
    a=p.parse_args()
    if a.unique<2 or min(a.width,a.height)<1 or not 1<=a.lock_cols<=a.width//2:raise ValueError('Invalid dimensions/count')
    report=verify(a.folder,a.unique,a.width,a.height,a.master,a.lock_cols)
    if a.zip:package(a.folder,report,a.zip)
    if a.preview:preview(a.folder,report,a.preview)
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True)
        if a.report.exists():raise FileExistsError(f'Refusing to overwrite {a.report}')
        a.report.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
